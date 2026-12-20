"""Idempotently register ExploreALS v2.19.0:
  - 2 direct-fetch non-commercial datasets (DS_ZENODO_18931240_ZFHX3 [CC BY-NC 4.0] and
    DS_SHIBATA2026_SETD5_ESM [CC BY-NC-ND 4.0]; 70 -> 72 total datasets; never redistributed)
    in registries/datasets_manifest.csv and schemas/dataset_files_lock.json.
  - 3 net-new overlap clusters + 1 cross-matrix cluster update (19 -> 22 total clusters) in
    registries/cohort_overlap_map.csv.
  - RUN-P4-048 in registries/analysis_runs.csv.
  - 3 atomic Living Research Log entries (UPD-2026-12-20-01..03; 172 -> 175 total) in
    registries/living_evidence_updates.csv.
"""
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
OUT_DIR = ROOT / "work" / "phase4_final_synthesis" / "outputs"
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (SCRIPT_DIR, SCRIPTS_DIR, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _living_v2190_post_v2180_specs import RUN_P4_048_ROW  # noqa: E402
from _living_v2190_updates_specs import V2190_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS, DATASET_TIER_SPECS  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import sha256_path, verify_analysis_run_datasets_fk, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(
    r"\b(?:Wave\s+[0-5]|CP-[0-5]|Campaign\s+STOP[- ]ALS|STOP[- ]ALS|LB-\d+|EXT-\d+|"
    r"Serendipity|whitespace|EXP_0a|kill[- ]switch|Phase\s+2[5-9]|Bucket\s+1A|Flip[- ]Side)\b",
    re.IGNORECASE,
)


def _read_csv(fp: Path) -> tuple[list[str], list[dict[str, str]]]:
    with fp.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def _write_csv(fp: Path, cols: list[str], rows: list[dict[str, str]]) -> None:
    with fp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _size_of_path(path: Path) -> int:
    return path.stat().st_size if path.is_file() else sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def _stage_dataset_lock(lock_obj: dict, dataset_id: str, relpath: str, tier: str) -> tuple[int, str]:
    p = ROOT / relpath
    assert p.exists(), f"Missing staged dataset path for {dataset_id}: {p}"
    sz = _size_of_path(p)
    sha = sha256_path(p)
    if p.is_file():
        files_list = [{"rel": ".", "size_bytes": sz, "sha256": sha}]
    else:
        files_list = [
            {"rel": sub.relative_to(p).as_posix(), "size_bytes": sub.stat().st_size, "sha256": sha256_path(sub)}
            for sub in sorted((x for x in p.rglob("*") if x.is_file()), key=lambda x: x.relative_to(p).as_posix())
        ]
    lock_obj[dataset_id] = {
        "local_relpath": relpath,
        "is_dir": p.is_dir(),
        "tier": tier,
        "sha256": sha,
        "files": files_list,
    }
    return sz, sha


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
            s = str(v)
            assert not EMDASH_RE.search(s), f"{uid}.{k} contains disallowed em-dash"
            assert "/100" not in s, f"{uid}.{k} contains disallowed '/100' literal"
            assert "->" not in s, f"{uid}.{k} contains disallowed '->' literal"
            assert not INTERNAL_LEAK_RE.search(s), f"{uid}.{k} contains internal leak token: {INTERNAL_LEAK_RE.findall(s)}"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def register_datasets_and_overlaps() -> tuple[list[dict[str, str]], int]:
    """Idempotently register the 2 direct-fetch non-commercial datasets & 22 overlap clusters."""
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    new_ids = {"DS_ZENODO_18931240_ZFHX3", "DS_SHIBATA2026_SETD5_ESM"}
    ds_rows = [r for r in ds_rows if r["dataset_id"] not in new_ids]

    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))

    z_tier, z_url, z_lic, z_desc = DATASET_TIER_SPECS["DS_ZENODO_18931240_ZFHX3"]
    z_sz, z_sha = _stage_dataset_lock(
        lock_obj, "DS_ZENODO_18931240_ZFHX3", "data/expansion_2026_12_p27/zenodo_18931240_zfhx3", z_tier
    )
    ds_rows.append({
        "dataset_id": "DS_ZENODO_18931240_ZFHX3",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p27/zenodo_18931240_zfhx3",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "DOI:10.5281/zenodo.18931240",
        "license_or_access": str(z_lic),
        "size_bytes": str(z_sz),
        "sha256": z_sha,
        "relevant_candidates": "PORTFOLIO_WATCH",
        "description": str(z_desc),
        "redistribution_tier": z_tier,
        "canonical_fetch_url_or_instructions": z_url,
    })

    s_tier, s_url, s_lic, s_desc = DATASET_TIER_SPECS["DS_SHIBATA2026_SETD5_ESM"]
    s_sz, s_sha = _stage_dataset_lock(
        lock_obj,
        "DS_SHIBATA2026_SETD5_ESM",
        "data/expansion_2026_12_p27/shibata2026_setd5/42003_2026_11466_MOESM3_ESM.xlsx",
        s_tier,
    )
    ds_rows.append({
        "dataset_id": "DS_SHIBATA2026_SETD5_ESM",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p27/shibata2026_setd5/42003_2026_11466_MOESM3_ESM.xlsx",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "DOI:10.1038/s42003-026-11466-4",
        "license_or_access": str(s_lic),
        "size_bytes": str(s_sz),
        "sha256": s_sha,
        "relevant_candidates": "L08;PORTFOLIO_WATCH",
        "description": str(s_desc),
        "redistribution_tier": s_tier,
        "canonical_fetch_url_or_instructions": s_url,
    })

    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    ovl_fp = REG_DIR / "cohort_overlap_map.csv"
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(ovl_fp, ovl_cols, COHORT_OVERLAP_CLUSTERS)
    return ds_rows, len(COHORT_OVERLAP_CLUSTERS)


def main() -> None:
    _assert_option_c_atomicity(V2190_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 19, 0), f"Expected citation lock >= 2.19.0, got {cite_obj.get('schema_version')}"
    assert "22895718" in cite_obj.get("pmids", {}), "Missing locked PMID:22895718"
    for doi in ("10.5281/zenodo.18931240", "10.17632/stcztggnnp.3", "10.1038/s42003-026-11466-4"):
        assert doi in cite_obj.get("dois", {}), f"Missing locked DOI:{doi}"
    for nct in ("NCT04363684", "NCT05184569"):
        assert nct in cite_obj.get("ncts", {}), f"Missing locked {nct}"

    # 1. Register 2 direct-fetch non-commercial datasets & 22 overlap clusters
    ds_rows, n_ovl = register_datasets_and_overlaps()
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_048_ROW], {r["dataset_id"] for r in ds_rows})
    assert not ds_fk_errs, f"RUN-P4-048 failed datasets_used FK check: {ds_fk_errs}"

    # 2. Verify RUN-P4-048 JSON (if --pre-register passed, skip JSON check so 49b can run right after)
    pre_only = "--pre-register-datasets" in sys.argv
    if pre_only:
        print(f"PASS pre-register datasets={len(ds_rows)}, overlaps={n_ovl}")
        return

    r48_fp = OUT_DIR / "run_p4_048_v2190_noncommercial_evidence_eval.json"
    assert r48_fp.is_file(), f"Missing RUN-P4-048 JSON: {r48_fp}"
    r48_bytes = r48_fp.read_bytes()
    assert b"\r\n" not in r48_bytes, "RUN-P4-048 JSON must be LF-only"
    r48_obj = json.loads(r48_bytes.decode("utf-8"))
    assert r48_obj.get("controls_passed") is True and r48_obj.get("published_benchmark_passed") is True

    # 3. Upsert RUN-P4-048 right before RUN-P4-001 in analysis_runs.csv (strictly monotonic timestamp)
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-048"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r48 = {col: deaudit_prose(RUN_P4_048_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-047"}]
    gen_ts = str(r48_obj.get("generated_utc", "")).strip()
    cands = [r48["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r48["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r48)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 4. Upsert 3 new v2.19.0 entries in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    replace_uids = {u["update_id"] for u in V2190_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in replace_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed(V2190_LIVING_UPDATES):
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        for pk in prose_cols:
            u[pk] = sanitize_active_csv_prose(
                translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026"
            )
            for scar in ("aligns and", "with and", ",'s", " () "):
                assert scar not in u[pk], f"Grammar scar {scar!r} in {u['update_id']}.{pk}: {u[pk]!r}"
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    print(
        f"PASS 49_register_living_intake_v2190: datasets={len(ds_rows)}, overlaps={n_ovl}, "
        f"runs={len(ar_rows)}, updates={len(lu_rows)}, new_upds={len(V2190_LIVING_UPDATES)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
