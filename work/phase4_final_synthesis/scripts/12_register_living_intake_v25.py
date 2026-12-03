"""Idempotently register ExploreALS v2.5.0 EALS-057 (L05, CFAP410) dataset, citations version, and living-intake CSVs."""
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

from _living_v25_post_v24_specs import LIVING_CANDIDATE_L05, LIVING_V25_EVIDENCE_ROWS  # noqa: E402
from _public_taxonomy import deaudit_prose  # noqa: E402
from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS  # noqa: E402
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
    # 1. Lock schema_version in schemas/verified_citations_lock.json to 2.5.0
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    cite_obj["schema_version"] = "2.5.0"
    cite_fp.write_text(json.dumps(cite_obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    # 2. Register DS_PDB_CFAP410 in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] != "DS_PDB_CFAP410"]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    dir_rel = "data/pharmacology_structures/phase10_cfap410"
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
        lock_obj["DS_PDB_CFAP410"] = {
            "local_relpath": dir_rel,
            "is_dir": True,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": files_list,
        }
    else:
        ex_lock = lock_obj["DS_PDB_CFAP410"]
        f_sha = ex_lock["sha256"]
        f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])
    ds_rows.append({
        "dataset_id": "DS_PDB_CFAP410",
        "domain": "pharmacology_structures",
        "local_relpath": dir_rel,
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PDB:8AXR;AlphaFold_DB:AF-O43822-F1;UniProt:O43822;PMID:39255848;PMID:34873335;PMID:41917433",
        "license_or_access": "CC0 1.0 / CC BY 4.0",
        "size_bytes": str(f_sz),
        "sha256": f_sha,
        "relevant_candidates": "L05",
        "description": (
            "Experimental 1.50 \u00c5 X-ray structure of human CFAP410 C-terminal basal-body tetrameric helical "
            "bundle (PDB 8AXR, UniProt aa 213-245 construct, 60 modeled residues across chains A/B [UniProt "
            "aa 215-245; PDB author 214-244], PMID:39255848) paired with AlphaFold DB v6 full-length CFAP410 "
            "(AF-O43822-F1, UniProt O43822, 256 aa, Val58 pLDDT 94.00, global 77.62)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://files.rcsb.org/download/8AXR.cif ; https://alphafold.ebi.ac.uk/files/AF-O43822-F1-model_v6.cif",
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 3. Upsert L05 in living_evidence_candidates.csv (and synchronize L04 scAAV retirement to CpG-free ssAAV)
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    _, lc_rows = _read_csv(lc_fp) if lc_fp.exists() else (LIVING_CAND_COLS, [])
    for row in lc_rows:
        if row.get("living_id") == "L04":
            row["factual_justification"] = (
                row["factual_justification"]
                .replace(
                    "cleanly fitting ssAAV+Synapsin+WPRE and marginally fitting scAAV ~2.2 kb, vs 3,777-3,861 bp for NEK1",
                    "requiring a 4.0-4.4 kb CpG-free ssAAV cassette (~3.09 kb with regulatory elements, excluding scAAV on packaging and TLR9/snapback immunology, vs 3,777-3,861 bp for NEK1)",
                )
                .replace("as of Nov 2026", "as of Dec 2026")
            )
            row["discriminating_next_test"] = row["discriminating_next_test"].replace(
                "Benchmark intrathecal ssAAV vs scAAV 1,485-bp DNAJC7",
                "Benchmark intrathecal CpG-free ssAAV 1,485-bp DNAJC7",
            )
    lc_rows = [r for r in lc_rows if r["living_id"] != "L05"]
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L05.items()})
    _write_csv(lc_fp, LIVING_CAND_COLS, lc_rows)

    # 4. Upsert EV-LIV-009 & EV-LIV-010 in living_evidence_candidate_evidence.csv (and sync EV-LIV-007 scAAV retirement)
    lev_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    _, lev_rows = _read_csv(lev_fp) if lev_fp.exists() else (LIVING_EV_COLS, [])
    for row in lev_rows:
        if row.get("evidence_id") == "EV-LIV-007":
            row["notes"] = row["notes"].replace(
                "Compact 1,485 bp CDS fits ssAAV+Synapsin+WPRE and marginally fits scAAV (~2.2 kb, vs NEK1 3,777-3,861 bp).",
                "Compact 1,485 bp CDS fits a 4.0-4.4 kb CpG-free ssAAV cassette (~3.09 kb with regulatory elements, excluding scAAV on packaging and TLR9/snapback immunology, vs NEK1 3,777-3,861 bp).",
            )
    lev_rows = [r for r in lev_rows if r["evidence_id"] not in {"EV-LIV-009", "EV-LIV-010"}]
    lev_rows.extend({k: deaudit_prose(v) for k, v in row.items()} for row in LIVING_V25_EVIDENCE_ROWS)
    _write_csv(lev_fp, LIVING_EV_COLS, lev_rows)

    # 5. Synchronize cohort_overlap_map.csv (14 verified participant-overlap clusters)
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(REG_DIR / "cohort_overlap_map.csv", ovl_cols, COHORT_OVERLAP_CLUSTERS)

    print(
        f"PASS 12_register_living_intake_v25: datasets={len(ds_rows)}, "
        f"overlap_clusters={len(COHORT_OVERLAP_CLUSTERS)}, "
        f"living_candidates={len(lc_rows)}, living_evidence={len(lev_rows)}"
    )


if __name__ == "__main__":
    main()
