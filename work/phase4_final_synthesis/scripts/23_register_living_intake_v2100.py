"""Idempotently register ExploreALS v2.10.0 Living Research Log updates (UPD-2026-12-12-02..07),
RUN-P4-022, +9 disk-verified open-access datasets (56 -> 65), 3 extended cohort-overlap clusters
(19 groups preserved), +2 international KCC2 watch trials (23 -> 25), and the surgical 3-column
active-surface wording patch on permanently dropped EALS-004 (IV ceftriaxone).

Strictly preserves all 58 hypotheses (zero tier, rank, verdict, or hurdle changes) and all frozen
historical ledgers (evidence_ledger.csv, statistical_models_and_contrasts.csv,
candidate_intake_ledger.csv, phase3b_denovo_*.csv) with zero frozen-ledger diffs."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
REG_DIR = ROOT / "registries"
SCHEMA_DIR = ROOT / "schemas"
SCRIPTS_DIR = ROOT / "scripts"
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (SCRIPT_DIR, SCRIPTS_DIR, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _living_v2100_updates_specs import (  # noqa: E402
    RUN_P4_022_ROW,
    V2100_EALS004_DECISION_PATCH,
    V2100_INTL_WATCH_TRIALS,
    V2100_LIVING_UPDATES,
    V2100_NEW_DATASET_SPECS,
)
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import sha256_path, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)


def _read_csv(fp: Path) -> tuple[list[str], list[dict[str, str]]]:
    with fp.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def _write_csv(fp: Path, cols: list[str], rows: list[dict[str, str]]) -> None:
    with fp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)


def _assert_option_c_atomicity(updates: list[dict[str, str]]) -> None:
    for u in updates:
        uid = u["update_id"]
        h_words = len(u["headline"].split())
        d_words = len(u["decision_impact"].split())
        e_words = len(u["new_evidence_or_revision"].split())
        assert 1 <= h_words <= 14, f"{uid} headline word count {h_words} > 14"
        assert 1 <= d_words <= 50, f"{uid} decision_impact word count {d_words} > 50"
        assert e_words <= 260, f"{uid} new_evidence_or_revision word count {e_words} > 260"
        assert "(3)" not in u["new_evidence_or_revision"], f"{uid} exceeds 2 sub-points"
        for k, v in u.items():
            assert not EMDASH_RE.search(str(v)), f"{uid}.{k} contains disallowed em-dash"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def main() -> None:
    _assert_option_c_atomicity(V2100_LIVING_UPDATES)

    # 1. Verify schemas/verified_citations_lock.json >= 2.10.0 and key v2.10.0 citations/NCTs
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 10, 0), f"Expected citation lock >= 2.10.0, got {cite_obj.get('schema_version')}"
    req_pmids = {
        "25297012", "24771634", "18326497", "40132594", "40681694", "35680945", "35984707",
        "38478848", "40174554", "42284891", "42767393", "39913962", "43159451", "26333769",
        "30406192", "20190766", "24097188", "29216042", "29216044", "31911626", "32064760",
        "33199848", "35813195", "36889319", "34873335", "36482247", "41120751", "30003873",
        "41986690", "42551425", "36951542", "36731429", "34267353",
    }
    missing_p = req_pmids - set(cite_obj.get("pmids", {}).keys())
    assert not missing_p, f"Missing locked PMIDs: {sorted(missing_p)}"
    doi_lower = {k.lower() for k in cite_obj.get("dois", {}).keys()}
    for req_d in (
        "10.1002/jcph.412",
        "10.1101/2023.08.24.554410",
        "10.5281/zenodo.19636656",
        "10.5281/zenodo.20596585",
        "10.5281/zenodo.20596444",
    ):
        assert req_d.lower() in doi_lower, f"Missing locked DOI: {req_d}"
    for req_n in ("NCT00349622", "NCT05374278", "NCT06899230"):
        assert req_n in cite_obj.get("ncts", {}), f"Missing locked NCT: {req_n}"

    # 2. Surgical 3-column precision wording patch on C004 (EALS-004, IV Ceftriaxone; stays DROP / FALSIFIED_CLINICAL)
    dec_fp = REG_DIR / "candidate_decisions.csv"
    dec_cols, dec_rows = _read_csv(dec_fp)
    hit_c004 = False
    for r in dec_rows:
        if r["carbon_id"] == "C004":
            assert r["decision"] == "DROP" and r["epistemic_state"] == "FALSIFIED_CLINICAL", (
                f"Unexpected C004 decision/state: {r['decision']} / {r['epistemic_state']}"
            )
            for k, v in V2100_EALS004_DECISION_PATCH.items():
                r[k] = v
            hit_c004 = True
            break
    assert hit_c004, "C004 row not found in registries/candidate_decisions.csv"
    _write_csv(dec_fp, dec_cols, dec_rows)

    # 3. Register +9 disk-verified open-access datasets in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    new_ds_ids = {sp["dataset_id"] for sp in V2100_NEW_DATASET_SPECS}
    ds_rows = [r for r in ds_rows if r["dataset_id"] not in new_ds_ids]

    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_raw = json.loads(lock_fp.read_text(encoding="utf-8"))
    lock_ds = lock_raw.get("datasets", lock_raw)

    for sp in V2100_NEW_DATASET_SPECS:
        dsid = sp["dataset_id"]
        rel = sp["local_relpath"]
        p = ROOT / rel
        if p.is_dir():
            files_list = [
                {
                    "rel": sub.relative_to(p).as_posix(),
                    "size_bytes": sub.stat().st_size,
                    "sha256": sha256_path(sub),
                }
                for sub in sorted((x for x in p.rglob("*") if x.is_file()), key=lambda x: x.relative_to(p).as_posix())
            ]
            assert files_list, f"Empty staged dataset dir: {rel}"
            f_sz = sum(f["size_bytes"] for f in files_list)
            f_sha = sha256_path(p)
            lock_ds[dsid] = {
                "local_relpath": rel,
                "is_dir": True,
                "tier": sp["redistribution_tier"],
                "sha256": f_sha,
                "files": files_list,
            }
        elif p.is_file():
            f_sz = p.stat().st_size
            f_sha = sha256_path(p)
            lock_ds[dsid] = {
                "local_relpath": rel,
                "is_dir": False,
                "tier": sp["redistribution_tier"],
                "sha256": f_sha,
                "files": [{"rel": ".", "size_bytes": f_sz, "sha256": f_sha}],
            }
        else:
            # Clean-clone fallback from existing lock entry
            ex_lock = lock_ds[dsid]
            f_sha = ex_lock["sha256"]
            f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])
        row = {
            "dataset_id": dsid,
            "domain": sp["domain"],
            "local_relpath": rel,
            "upstream_explore_relpath": sp["upstream_explore_relpath"],
            "accession_or_doi": sp["accession_or_doi"],
            "license_or_access": sp["license_or_access"],
            "size_bytes": str(f_sz),
            "sha256": f_sha,
            "relevant_candidates": sp["relevant_candidates"],
            "description": sp["description"],
            "redistribution_tier": sp["redistribution_tier"],
            "canonical_fetch_url_or_instructions": sp["canonical_fetch_url_or_instructions"],
        }
        ds_rows.append(row)

    _write_csv(ds_fp, ds_cols, ds_rows)
    if "datasets" in lock_raw:
        lock_raw["datasets"] = lock_ds
        lock_fp.write_text(json.dumps(lock_raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    else:
        lock_fp.write_text(json.dumps(lock_ds, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 4. Synchronize cohort_overlap_map.csv (19 verified participant-overlap clusters with 3 extended clusters)
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(REG_DIR / "cohort_overlap_map.csv", ovl_cols, COHORT_OVERLAP_CLUSTERS)

    # 5. Upsert +2 international KCC2 watch trials in cache/api_snapshots/international_trials_ledger.json (23 -> 25)
    intl_fp = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"
    intl_obj = json.loads(intl_fp.read_text(encoding="utf-8"))
    new_intl_ids = {str(t["nct"]) for t in V2100_INTL_WATCH_TRIALS}
    intl_list = [t for t in intl_obj.get("trials", []) if str(t.get("nct")) not in new_intl_ids]
    intl_list.extend(V2100_INTL_WATCH_TRIALS)
    intl_list.sort(key=lambda t: str(t.get("nct", "")))
    intl_obj["trials"] = intl_list
    intl_obj["n_trials"] = len(intl_list)
    intl_obj["fetched_at_utc"] = "2026-12-12T15:40:00Z"
    intl_fp.write_text(json.dumps(intl_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 6. Upsert RUN-P4-022 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-022"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r22 = {col: deaudit_prose(RUN_P4_022_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-021"}]
    if p_ts:
        r22["run_timestamp_utc"] = max([r22["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r22)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 7. Upsert UPD-2026-12-12-02..07 cleanly in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2100_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V2100_LIVING_UPDATES):
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        for pk in (
            "decision_impact",
            "headline",
            "prior_state_or_assumption",
            "new_evidence_or_revision",
            "portfolio_and_gate_consequence",
        ):
            u[pk] = sanitize_active_csv_prose(
                translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026"
            )
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    print(
        f"PASS 23_register_living_intake_v2100: datasets={len(ds_rows)}, "
        f"overlap_clusters={len(COHORT_OVERLAP_CLUSTERS)}, intl_trials={len(intl_list)}, "
        f"runs={len(ar_rows)}, updates={len(lu_rows)}, lock_version={cite_obj['schema_version']}, "
        f"pmids={len(cite_obj.get('pmids', {}))}, dois={len(cite_obj.get('dois', {}))}, "
        f"ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
