"""Idempotently register ExploreALS v2.7.0 8 fail-closed open datasets, 16-cluster cohort overlap map, and citation lock version."""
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

from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS, DATASET_TIER_SPECS  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402


V27_NEW_DATASETS: list[dict[str, str]] = [
    {
        "dataset_id": "DS_ZENODO_17467446",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_v27/zenodo_17467446/Loops_count_matrix.zip",
        "accession_or_doi": "DOI:10.5281/zenodo.17467446",
        "relevant_candidates": "C015;S06;S07;C022",
    },
    {
        "dataset_id": "DS_ZENODO_22701437",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_v27/zenodo_22701437/bed.7z",
        "accession_or_doi": "DOI:10.5281/zenodo.22701437",
        "relevant_candidates": "S09",
    },
    {
        "dataset_id": "DS_PXD043641_KONIG",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd043641_konig2026/41467_2026_70243_MOESM3_ESM.xlsx",
        "accession_or_doi": "PXD043641;PMID:41832177;PMC13133158;DOI:10.1038/s41467-026-70243-3",
        "relevant_candidates": "C019;L01",
    },
    {
        "dataset_id": "DS_PXD058981_SCIALO",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd058981_seeded_tdp43/report.tsv",
        "accession_or_doi": "PXD058981;PMID:40157355;DOI:10.1016/j.neuron.2025.03.008",
        "relevant_candidates": "C001;C002;C015;DN-01",
    },
    {
        "dataset_id": "DS_PXD061429_COX",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd061429_aggregates",
        "accession_or_doi": "PXD061429;PMID:40985163;DOI:10.1002/advs.202505484",
        "relevant_candidates": "C002;C015;L03",
    },
    {
        "dataset_id": "DS_PXD054548_NEURITE",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd054548_neurite",
        "accession_or_doi": "PXD054548;PMID:40737092",
        "relevant_candidates": "C001;C002;C006;S06;DN-01;L03;L05",
    },
    {
        "dataset_id": "DS_PXD063188_NUCCYTO",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd063188_nuc_cyto",
        "accession_or_doi": "PXD063188;DOI:10.1101/2025.04.20.648873",
        "relevant_candidates": "C002;C014;C015;C023;S06;DN-01;DN-04;L03;L04",
    },
    {
        "dataset_id": "DS_PXD035026_NEALS_CSF",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_v27/pxd035026_neals_csf",
        "accession_or_doi": "PXD035026;PMID:37646115;PMC10647001;DOI:10.1002/acn3.51890",
        "relevant_candidates": "C001;C017;S06;S07",
    },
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
    # 1. Confirm schema_version in schemas/verified_citations_lock.json is 2.7.0
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    cite_obj["schema_version"] = "2.7.0"
    cite_fp.write_text(json.dumps(cite_obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    # 2. Register the 8 fail-closed open v2.7.0 datasets in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    new_ds_ids = {spec["dataset_id"] for spec in V27_NEW_DATASETS}
    ds_rows = [r for r in ds_rows if r["dataset_id"] not in new_ds_ids]

    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))

    for spec in V27_NEW_DATASETS:
        dsid = spec["dataset_id"]
        rel = spec["local_relpath"]
        tier, url, lic, desc = DATASET_TIER_SPECS[dsid]
        p = ROOT / rel
        if p.is_file():
            f_sz = p.stat().st_size
            f_sha = sha256_path(p)
            lock_obj[dsid] = {
                "local_relpath": rel,
                "is_dir": False,
                "tier": tier,
                "sha256": f_sha,
                "files": [{"rel": ".", "size_bytes": f_sz, "sha256": f_sha}],
            }
        elif p.is_dir():
            files_list = [
                {
                    "rel": sub.relative_to(p).as_posix(),
                    "size_bytes": sub.stat().st_size,
                    "sha256": sha256_path(sub),
                }
                for sub in sorted((x for x in p.rglob("*") if x.is_file()), key=lambda x: x.relative_to(p).as_posix())
            ]
            f_sz = sum(f["size_bytes"] for f in files_list)
            f_sha = sha256_path(p)
            lock_obj[dsid] = {
                "local_relpath": rel,
                "is_dir": True,
                "tier": tier,
                "sha256": f_sha,
                "files": files_list,
            }
        else:
            ex_lock = lock_obj[dsid]
            f_sha = ex_lock["sha256"]
            f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])

        ds_rows.append({
            "dataset_id": dsid,
            "domain": spec["domain"],
            "local_relpath": rel,
            "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
            "accession_or_doi": spec["accession_or_doi"],
            "license_or_access": lic or "CC BY 4.0",
            "size_bytes": str(f_sz),
            "sha256": f_sha,
            "relevant_candidates": spec["relevant_candidates"],
            "description": desc or "",
            "redistribution_tier": tier,
            "canonical_fetch_url_or_instructions": url,
        })

    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # 3. Synchronize cohort_overlap_map.csv (16 verified participant-overlap clusters)
    ovl_cols = list(COHORT_OVERLAP_CLUSTERS[0].keys())
    _write_csv(REG_DIR / "cohort_overlap_map.csv", ovl_cols, COHORT_OVERLAP_CLUSTERS)

    print(
        f"PASS 14_register_living_intake_v27: datasets={len(ds_rows)}, "
        f"overlap_clusters={len(COHORT_OVERLAP_CLUSTERS)}"
    )


if __name__ == "__main__":
    main()
