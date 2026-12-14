"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.5.

Locks 2 net-new live-verified PubMed records supporting RUN-P4-027 / UPD-2026-12-13-03:
  - PMID:43152665 (Brain, 2026-12-08: Phase 2 TRIALS study of icerguastat / IFB-088 in
    bulbar-onset ALS, NCT05508074, including 2 unexplained sudden deaths and exploratory
    EV-associated DNAJC7 pharmacodynamic shift)
  - PMID:36262387 (ACS Med Chem Lett 2022: ChEMBL document CHEMBL5126643 / assay
    CHEMBL5130945 establishing that ceftriaxone CHEMBL161 EC50 > 10 uM on human EAAT2
    is an acute 5-minute catalytic reuptake assay in EAAT2-overexpressing MDCK cells)
Also re-verifies existing PMID:18326497 (Lee et al. 2008, NF-kB astrocyte EAAT2 transcription)
and PMID:25297012 (Cudkowicz et al. 2014, Phase 3 ceftriaxone NCT00349622).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2105_lock_refresh_cache.json"

V2105_NEW_PMIDS: list[str] = [
    "36262387",  # ACS Med Chem Lett 2022 (CHEMBL5130945: 5-min acute MDCK EAAT2 reuptake assay)
    "43152665",  # Brain 2026-12-08 (TRIALS Phase 2 icerguastat NCT05508074 + EV-DNAJC7)
]

V2105_EXISTING_VERIFY_PMIDS: list[str] = [
    "18326497",  # Lee et al. 2008, J Neurosci (NF-kB EAAT2 transcription in primary human fetal astrocytes)
    "25297012",  # Cudkowicz et al. 2014, Lancet Neurol (Phase 3 IV ceftriaxone NCT00349622)
    "30717590",  # Rankovic 2017 retraction notice paired with flagged comparator PMID:28388050
]


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(set(V2105_NEW_PMIDS + V2105_EXISTING_VERIFY_PMIDS))]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2105",
        schema_version="2.10.5",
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
    missing = [p for p in V2105_NEW_PMIDS if p not in lock_obj.get("pmids", {})]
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
