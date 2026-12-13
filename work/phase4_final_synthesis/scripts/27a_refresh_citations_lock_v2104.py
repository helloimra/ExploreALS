"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.4.

Locks 8 net-new live-verified PubMed records supporting RUN-P4-026 / UPD-2026-12-13-02:
  - Newly assigned PubMed preprint PMIDs for DOIs already cited in ExploreALS
    (Bolger 2026 PMID:41542389; Peethambaran Mallika 2026 PMID:42779622)
  - Primary human TDP-43 pathology & clinical endpoint anchors (Berry 2013 CAFS PMID:23323713;
    Arseni 2022 TDP-43 filament 7PY2 PMID:34880495; Gruijs da Silva 2022 protective TDP-43
    hyperphosphorylation PMID:35112738; Wilkins 2024 cryptic-exon sensors PMID:39361759)
  - Primary ChEMBL h-cGAS SAR document anchors (PMID:35635952 for CHEMBL5174318;
    PMID:39291029 for Eli Lilly WO2024137752A1 azepino[4,5-b]indolone series)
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2104_lock_refresh_cache.json"

V2104_NEW_PMIDS: list[str] = [
    "23323713",  # Berry et al. 2013, ALS&FTD (CAFS combined assessment of function and survival)
    "34880495",  # Arseni et al. 2022, Nature (Cryo-EM structure of ALS/FTLD TDP-43 filaments, PDB 7PY2)
    "35112738",  # Gruijs da Silva et al. 2022, EMBO J (Disease-linked TDP-43 hyperphosphorylation suppresses condensation)
    "35635952",  # Eur J Med Chem 2022 (cGAS-STING small-molecule review indexing CHEMBL5174318)
    "39291029",  # ACS Med Chem Lett 2024 (Patent Highlight: Eli Lilly WO2024137752A1 azepino[4,5-b]indolone cGAS inhibitors)
    "39361759",  # Wilkins et al. 2024, Science (De novo cryptic splicing sensors for ALS/FTD precision medicine)
    "41542389",  # Bolger et al. 2026, bioRxiv preprint (crypTEs in iPSC neurons & ALS/FTD; DOI already in ExploreALS)
    "42779622",  # Peethambaran Mallika et al. 2026, bioRxiv preprint (multi-cryptic vs Unc13a-only; DOI already in ExploreALS)
]

V2104_EXISTING_VERIFY_PMIDS: list[str] = [
    "31113940",  # Lama et al. 2019, Nat Commun (G150, PDB 6MJW)
    "33031745",  # Yu et al. 2020, Cell (TDP-43 mtDNA -> cGAS/STING in ALS)
    "35197628",  # Brown et al. 2022, Nature (TDP-43 loss, UNC13A, MOESM11/13)
    "38183652",  # Guise et al. 2024, Cell Rep (single-MN postmortem ALS proteomics)
    "39691514",  # Cyr et al. 2024, ACS Med Chem Lett (Ventus Cpd 36, PDB 9MDC)
    "40121343",  # Skeldon et al. 2025, Commun Chem (human cGAS active site, PDB 9C8T)
    "41256508",  # Kozareva et al. 2025, bioRxiv preprint (human iNeuron TDP-43 KD proteomics + Table S15)
    "41809005",  # Liu et al. 2026, bioRxiv preprint (cGAS inhibition delays TDP-43 ALS pathogenesis)
    "42834122",  # Sakai et al. 2026, EMBO Rep (TBK1-STING-IFNbeta-PSMB8 monomeric TDP-43 clearance)
]


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(set(V2104_NEW_PMIDS + V2104_EXISTING_VERIFY_PMIDS))]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2104",
        schema_version="2.10.4",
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
    missing = [p for p in V2104_NEW_PMIDS if p not in lock_obj.get("pmids", {})]
    assert not missing, f"Missing locked PMIDs after upsert: {missing}"
    print(
        json.dumps(
            {
                **rcpt,
                "schema_version": lock_obj.get("schema_version"),
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
