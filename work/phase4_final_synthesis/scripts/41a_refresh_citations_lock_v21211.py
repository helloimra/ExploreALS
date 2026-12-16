"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.11.

Locks 16 net-new live-NCBI-verified peer-reviewed primary tool/resource citations (including
hu.MAP 3.0 PMID:40425816 and GTEx Consortium PMID:32913098) plus 2 anchor PMID DOI backfills
(Babu 2024 PMID:38606777, Itou 2024 PMID:39731185) and 1 bioRxiv preprint DOI
(10.1101/2025.04.14.648850, C2S-Scale) supporting ExploreALS v2.12.11 Living Research Log
cross-links (UPD-2026-12-16-08..10; RUN-P4-040; 0 clinical-trial ledger additions).
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import upsert_verified_citations_lock  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v21211_lock_refresh_cache.json"

V21211_NEW_PMIDS: dict[str, str] = {
    # UPD-2026-12-16-08: Empirical complexes, curated PTMs, AlphaFill cofactors, MobiDB & 3D-Beacons
    "40425816": "hu.map3.0",                # Fischer et al. 2025 Mol Syst Biol (hu.MAP 3.0 atlas)
    "33749993": "signaling",                # Turei et al. 2021 Mol Syst Biol (OmniPath complexes & PTMs)
    "36424442": "alphafill",                # Hekkelman et al. 2023 Nat Methods (AlphaFill transplants)
    "39470701": "mobidb",                   # Piovesan et al. 2025 Nucleic Acids Res (MobiDB 2025)
    "40133787": "3d-beacons",               # Fleming et al. 2025 J Mol Biol (AFDB & 3D-Beacons)
    # UPD-2026-12-16-09: SpliceAI, OpenCRAVAT, GTEx, ENCORI CLIP-seq, Genebass, GenCC, ClinGen & IMPC
    "30661751": "splicing",                 # Jaganathan et al. 2019 Cell (SpliceAI)
    "32228266": "cancer-related variants",  # Pagel et al. 2020 JCO Clin Cancer Inform (OpenCRAVAT)
    "32913098": "gtex",                     # GTEx Consortium 2020 Science (GTEx tissue cis-QTL atlas)
    "24297251": "starbase",                 # Li et al. 2014 Nucleic Acids Res (ENCORI / starBase v2.0)
    "36778668": "gene-based",               # Karczewski et al. 2022 Cell Genom (Genebass UKB exomes)
    "35507016": "gene curation coalition",  # DiStefano et al. 2022 Genet Med (GenCC)
    "26014595": "clingen",                  # Rehm et al. 2015 N Engl J Med (ClinGen)
    "36305825": "mouse phenotyping",        # Groza et al. 2023 Nucleic Acids Res (IMPC 2023)
    # UPD-2026-12-16-10: SwissADME, Pharos & L1000FWD
    "28256516": "swissadme",                # Daina et al. 2017 Sci Rep (SwissADME BOILED-Egg & P-gp)
    "36624666": "pharos",                   # Kelleher et al. 2023 Nucleic Acids Res (Pharos 2023)
    "29420694": "l1000fwd",                 # Wang et al. 2018 Bioinformatics (L1000FWD)
}

V21211_ANCHOR_DOI_BACKFILL_PMIDS: dict[str, str] = {
    "38606777": "apilimod",                 # Babu et al. 2024 Brain (Apilimod C9orf72 CNS PK)
    "39731185": "amyotrophic",              # Itou et al. 2024 J Neuroinflammation (PBMC ALS scRNA-seq)
}

V21211_PREPRINT_DOIS: dict[str, str] = {
    "10.1101/2025.04.14.648850": "single-cell",  # Rizvi et al. 2025 bioRxiv [preprint] (C2S-Scale)
}


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V21211_NEW_PMIDS, **V21211_ANCHOR_DOI_BACKFILL_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)] + [f"DOI:{d}" for d in sorted(V21211_PREPRINT_DOIS)]

    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v21211",
        schema_version="2.12.11",
        cache_path=CACHE_FP,
        allow_retracted=False,
        timeout=30,
    )
    if CACHE_FP.is_file():
        CACHE_FP.write_text(
            CACHE_FP.read_text(encoding="utf-8").replace("\r\n", "\n"),
            encoding="utf-8",
            newline="\n",
        )

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    for pmid, expected_kw in all_pmids.items():
        rec = (lock_obj.get("pmids") or {}).get(pmid)
        assert rec, f"Missing locked PMID:{pmid}"
        title = str(rec.get("title", "")).lower()
        assert expected_kw in title, f"PMID:{pmid} title mismatch: {title!r} missing {expected_kw!r}"
        assert not rec.get("retracted", False), f"PMID:{pmid} flagged retracted"
        assert str(rec.get("doi") or "").strip(), f"PMID:{pmid} missing DOI"

    for doi, expected_kw in V21211_PREPRINT_DOIS.items():
        rec = (lock_obj.get("dois") or {}).get(doi)
        assert rec, f"Missing locked DOI:{doi}"
        title = str(rec.get("title", "")).lower()
        assert expected_kw in title, f"DOI:{doi} title mismatch: {title!r} missing {expected_kw!r}"

    # Guarantee LF-only output on lock file
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "schema_version": lock_obj.get("schema_version"),
        "pmids": len(lock_obj.get("pmids") or {}),
        "dois": len(lock_obj.get("dois") or {}),
        "ncts": len(lock_obj.get("ncts") or {}),
        "receipt": rcpt,
    }, indent=2))


if __name__ == "__main__":
    main()
