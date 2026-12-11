"""Idempotently register ExploreALS v2.9.0 Option 2 addition EALS-058 (L06, TBK1), DS_PDB_TBK1,
RUN-P4-019, 19 cohort overlap clusters, and 7 atomic Living Research Log entries (UPD-2026-12-11-01..07)."""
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

from _living_v290_post_v282_specs import (  # noqa: E402
    LIVING_CANDIDATE_L06,
    LIVING_V290_EVIDENCE_ROWS,
    LIVING_V290_STAT_SPECS,
    RUN_P4_019_ROW,
)
from _living_v290_updates_specs import V290_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import sha256_anchor, sha256_path  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)

LIVING_CAND_COLS = [
    "living_id", "origin_subcohort", "gene_or_drug", "candidate_type", "primary_modality_specific",
    "mechanism_summary", "causal_vs_reactive_assessment", "epistemic_state", "decision",
    "clinical_readiness_trl", "next_gate_experimental_class", "primary_evidence_basis",
    "model_prior_dependency", "unsolved_hurdle_count", "unsolved_hurdles_structured",
    "scientific_actionability_tier", "factual_justification", "discriminating_next_test",
    "supporting_living_evidence_ids", "analysis_run_id",
]
LIVING_EV_COLS = [
    "evidence_id", "carbon_id", "subnode_id", "analysis_run_id", "source_type", "source_id_or_locator",
    "cohort_and_stratum", "assay_and_contrast", "effect_direction", "effect_estimate",
    "p_value", "fdr_or_adjusted_p", "sample_size_n", "epistemic_weight", "notes",
]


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


def main() -> None:
    _assert_option_c_atomicity(V290_LIVING_UPDATES)

    # 1. Verify schemas/verified_citations_lock.json schema_version >= 2.9.0 and required Phase 16 citations
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 9, 0), f"Expected citation lock >= 2.9.0, got {cite_obj.get('schema_version')}"
    for req_p in (
        "40667039", "40672339", "40456907", "31665631", "39486415",
        "40132594", "42864685", "40562033", "40681694", "40830661",
        "40728732", "41917433", "40921788", "42716044", "42834122",
        "27620379", "30842653", "31859507", "30146158", "34363755",
    ):
        assert req_p in cite_obj.get("pmids", {}), f"PMID:{req_p} missing from citation lock"
    for req_n in ("NCT05237284", "NCT02223598", "NCT03693781", "NCT03713892"):
        assert req_n in cite_obj.get("ncts", {}), f"{req_n} missing from citation lock"

    # 2. Register DS_PDB_TBK1 in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] != "DS_PDB_TBK1"]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    dir_rel = "data/pharmacology_structures/phase16_tbk1"
    dir_fp = ROOT / dir_rel
    if dir_fp.is_dir():
        files_list = [
            {
                "rel": sub.relative_to(dir_fp).as_posix(),
                "size_bytes": sub.stat().st_size,
                "sha256": sha256_path(sub),
            }
            for sub in sorted((x for x in dir_fp.rglob("*") if x.is_file()), key=lambda x: x.relative_to(dir_fp).as_posix())
        ]
        f_sz = sum(f["size_bytes"] for f in files_list)
        f_sha = sha256_path(dir_fp)
        lock_obj["DS_PDB_TBK1"] = {
            "local_relpath": dir_rel,
            "is_dir": True,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": files_list,
        }
    else:
        ex_lock = lock_obj["DS_PDB_TBK1"]
        f_sha = ex_lock["sha256"]
        f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])
    ds_rows.append({
        "dataset_id": "DS_PDB_TBK1",
        "domain": "pharmacology_structures",
        "local_relpath": dir_rel,
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PDB:5EOA;PDB:6NT9;PDB:6RSU;UniProt:Q9UHD2;PMID:27620379;PMID:30842653;PMID:31859507",
        "license_or_access": "CC0 1.0 Public Domain",
        "size_bytes": str(f_sz),
        "sha256": f_sha,
        "relevant_candidates": "L06",
        "description": (
            "Experimental human TBK1 structural trio: OPTN E50K + TBK1 CCD2 heterotetramer X-ray "
            "(PDB 5EOA, 2.50 A, 25 polar H-bonds, 11 salt bridges, PMID:27620379), human TBK1 D135N + "
            "Gallus gallus STING cryo-EM (PDB 6NT9, 3.30 A, 12 polar H-bonds, PMID:30842653), and "
            "human TBK1 + Lefranc 2020 compound 35 KJB inhibitor X-ray (PDB 6RSU, 2.75 A, 5 polar "
            "residues / 6 pairs, distinct from authentic BAY-985 CID 145925685, PMID:31859507)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://files.rcsb.org/download/5EOA.cif ; https://files.rcsb.org/download/6NT9.cif ; "
            "https://files.rcsb.org/download/6RSU.cif"
        ),
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 3. Upsert L06 in living_evidence_candidates.csv
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    _, lc_rows = _read_csv(lc_fp) if lc_fp.exists() else (LIVING_CAND_COLS, [])
    lc_rows = [r for r in lc_rows if r["living_id"] != "L06"]
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L06.items()})
    _write_csv(lc_fp, LIVING_CAND_COLS, lc_rows)

    # 4. Upsert EV-LIV-011 & EV-LIV-012 in living_evidence_candidate_evidence.csv
    lev_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    _, lev_rows = _read_csv(lev_fp) if lev_fp.exists() else (LIVING_EV_COLS, [])
    lev_rows = [r for r in lev_rows if r["evidence_id"] not in {"EV-LIV-011", "EV-LIV-012"}]
    lev_rows.extend({k: deaudit_prose(v) for k, v in row.items()} for row in LIVING_V290_EVIDENCE_ROWS)
    _write_csv(lev_fp, LIVING_EV_COLS, lev_rows)

    # 5. Upsert EV-LIV-011 & EV-LIV-012 in statistical_models_and_contrasts.csv
    sm_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    sm_cols, sm_rows = _read_csv(sm_fp)
    prev_sha = {r["evidence_id"]: r["sha64"] for r in sm_rows}
    sm_rows = [r for r in sm_rows if r["evidence_id"] not in {"EV-LIV-011", "EV-LIV-012"}]
    for sp in LIVING_V290_STAT_SPECS:
        row = dict(sp)
        for sk in ("exact_contrast", "model_formula_or_test", "effect_metric", "effect_estimate", "missingness_or_exclusion_rule"):
            row[sk] = deaudit_prose(row[sk])
        ok, dig = sha256_anchor(ROOT / row["anchor_relpath"])
        row["sha64"] = dig if ok else prev_sha.get(row["evidence_id"], "")
        assert row["sha64"], f"Missing sha64 anchor for {row['evidence_id']}"
        sm_rows.append(row)
    _write_csv(sm_fp, sm_cols, sm_rows)

    # 6. Synchronize cohort_overlap_map.csv (19 verified participant-overlap clusters)
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(REG_DIR / "cohort_overlap_map.csv", ovl_cols, COHORT_OVERLAP_CLUSTERS)

    # 7. Upsert RUN-P4-019 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-019"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r19 = {col: deaudit_prose(RUN_P4_019_ROW[col]) for col in ar_cols}
    p_ts = [
        r["run_timestamp_utc"]
        for r in ar_rows
        if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-016", "RUN-P4-017", "RUN-P4-018"}
    ]
    if p_ts:
        r19["run_timestamp_utc"] = max([r19["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r19)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 8. Upsert UPD-2026-12-11-01..07 cleanly in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V290_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V290_LIVING_UPDATES):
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
        f"PASS 20_register_living_intake_v290: datasets={len(ds_rows)}, "
        f"overlap_clusters={len(COHORT_OVERLAP_CLUSTERS)}, "
        f"living_candidates={len(lc_rows)}, living_evidence={len(lev_rows)}, "
        f"stat_contrasts={len(sm_rows)}, runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}"
    )


if __name__ == "__main__":
    main()
