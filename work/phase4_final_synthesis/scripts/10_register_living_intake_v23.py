"""Idempotently register ExploreALS v2.3.0 EALS-056 (L04, DNAJC7) dataset, citations version, and living-intake CSVs."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
REG_DIR = ROOT / "registries"
SCHEMA_DIR = ROOT / "schemas"
SCRIPTS_DIR = ROOT / "scripts"
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (SCRIPTS_DIR, SCRIPT_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _living_v23_post_v22_specs import LIVING_CANDIDATE_L04, LIVING_V23_EVIDENCE_ROWS  # noqa: E402
from _public_taxonomy import deaudit_prose  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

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


def main() -> None:
    # 1. Bump schema_version in schemas/verified_citations_lock.json to 2.3.0
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    cite_obj["schema_version"] = "2.3.0"
    cite_fp.write_text(json.dumps(cite_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 2. Register DS_AF_Q99615 in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] != "DS_AF_Q99615"]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    cif_rel = "data/pharmacology_structures/phase8_pdb/AF-Q99615-F1-model_v6.cif"
    cif_fp = ROOT / cif_rel
    if cif_fp.is_file():
        f_sz = cif_fp.stat().st_size
        f_sha = sha256_path(cif_fp)
        lock_obj["DS_AF_Q99615"] = {
            "local_relpath": cif_rel,
            "is_dir": False,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": [{"rel": ".", "size_bytes": f_sz, "sha256": f_sha}],
        }
    else:
        ex_lock = lock_obj["DS_AF_Q99615"]
        f_sha = ex_lock["sha256"]
        f_sz = int(ex_lock["files"][0]["size_bytes"])
    ds_rows.append({
        "dataset_id": "DS_AF_Q99615",
        "domain": "pharmacology_structures",
        "local_relpath": cif_rel,
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "AlphaFold_DB:AF-Q99615-F1;UniProt:Q99615;PMID:41917433;PMID:41531269",
        "license_or_access": "CC BY 4.0 (AlphaFold DB v6)",
        "size_bytes": str(f_sz),
        "sha256": f_sha,
        "relevant_candidates": "L04",
        "description": (
            "AlphaFold DB v6 predicted 3D structure of human Hsp40/J-domain co-chaperone DNAJC7 "
            "(UniProt Q99615, 494 aa; TPR1-3 + J-domain with ALS E425K Hsp70-uncoupling residue at pLDDT 92.12)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://alphafold.ebi.ac.uk/files/AF-Q99615-F1-model_v6.cif",
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 3. Upsert L04 in living_evidence_candidates.csv (preserving L01, L02, L03 verbatim)
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    _, lc_rows = _read_csv(lc_fp) if lc_fp.exists() else (LIVING_CAND_COLS, [])
    lc_rows = [r for r in lc_rows if r["living_id"] != "L04"]
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L04.items()})
    _write_csv(lc_fp, LIVING_CAND_COLS, lc_rows)

    # 4. Upsert EV-LIV-007 & EV-LIV-008 in living_evidence_candidate_evidence.csv (preserving EV-LIV-001..006)
    lev_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    _, lev_rows = _read_csv(lev_fp) if lev_fp.exists() else (LIVING_EV_COLS, [])
    lev_rows = [r for r in lev_rows if r["evidence_id"] not in {"EV-LIV-007", "EV-LIV-008"}]
    lev_rows.extend({k: deaudit_prose(v) for k, v in row.items()} for row in LIVING_V23_EVIDENCE_ROWS)
    _write_csv(lev_fp, LIVING_EV_COLS, lev_rows)

    print(
        f"PASS 10_register_living_intake_v23: datasets={len(ds_rows)}, "
        f"living_candidates={len(lc_rows)}, living_evidence={len(lev_rows)}"
    )


if __name__ == "__main__":
    main()
