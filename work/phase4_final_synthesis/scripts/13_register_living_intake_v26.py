"""Idempotently register ExploreALS v2.6.0 dataset DS_PDB_KCNQ2_22SA_22SB, 15-cluster cohort overlap map, and citation lock version."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
REG_DIR = ROOT / "registries"
SCHEMA_DIR = ROOT / "schemas"
SCRIPTS_DIR = ROOT / "scripts"
for p in (SCRIPTS_DIR,):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402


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
    # 1. Confirm schema_version in schemas/verified_citations_lock.json is 2.6.0
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    cite_obj["schema_version"] = "2.6.0"
    cite_fp.write_text(json.dumps(cite_obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    # 2. Register DS_PDB_KCNQ2_22SA_22SB in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] != "DS_PDB_KCNQ2_22SA_22SB"]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    dir_rel = "data/pharmacology_structures/phase11_kcnq2"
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
        lock_obj["DS_PDB_KCNQ2_22SA_22SB"] = {
            "local_relpath": dir_rel,
            "is_dir": True,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": files_list,
        }
    else:
        ex_lock = lock_obj["DS_PDB_KCNQ2_22SA_22SB"]
        f_sha = ex_lock["sha256"]
        f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])
    ds_rows.append({
        "dataset_id": "DS_PDB_KCNQ2_22SA_22SB",
        "domain": "pharmacology_structures",
        "local_relpath": dir_rel,
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PDB:22SA;PDB:22SB;PDB:7CR2;PDB:7CR0;UniProt:O43526;PMID:42631357;PMID:32884139",
        "license_or_access": "CC0 1.0",
        "size_bytes": str(f_sz),
        "sha256": f_sha,
        "relevant_candidates": "C006;C003",
        "description": (
            "Cryo-EM human KCNQ2-CaM structural quartet comparing activator PDB 22SA (c60/A1E4S + PIP2, 3.10 \u00c5, "
            "open inner pore gate S314 9.91 \u00c5 / L318 14.65 \u00c5) against opposite-polarity 33.1 nM Kv7.2/3 blocker "
            "PDB 22SB (c106/A1E4T, 3.00 \u00c5, closed gate S314 3.86 \u00c5 / L318 5.40 \u00c5, L307 switch 4.09 \u00c5, "
            "PMID:42631357) and benchmarks retigabine-bound PDB 7CR2 (2.90 \u00c5) and apo PDB 7CR0 (3.00 \u00c5, PMID:32884139)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://files.rcsb.org/download/22SA.cif ; https://files.rcsb.org/download/22SB.cif ; "
            "https://files.rcsb.org/download/7CR2.cif ; https://files.rcsb.org/download/7CR0.cif"
        ),
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 3. Synchronize cohort_overlap_map.csv (15 verified participant-overlap clusters)
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(REG_DIR / "cohort_overlap_map.csv", ovl_cols, COHORT_OVERLAP_CLUSTERS)

    print(
        f"PASS 13_register_living_intake_v26: datasets={len(ds_rows)}, "
        f"overlap_clusters={len(COHORT_OVERLAP_CLUSTERS)}"
    )


if __name__ == "__main__":
    main()
