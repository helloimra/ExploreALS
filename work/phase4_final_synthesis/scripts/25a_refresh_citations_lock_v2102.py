"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.2.

Locks the 3 net-new live-verified PubMed records surfaced by the independent
December 2026 off-portfolio review (Moffatt 2026 human iMN neurite shTDP-43,
Shiga 2012 HP1BP3/POLDIP3 splicing prior art, and Tendulkar 2026 ALS lactate metabolism;
0 retractions).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2102_lock_refresh_cache.json"

V2102_NEW_PMIDS: list[str] = [
    "22900096",  # Shiga et al. 2012, PLOS One (POLDIP3 & HP1BP3 TDP-43 splicing prior art)
    "41398473",  # Moffatt et al. 2026, EMBO J / PMC12864922 (GSE288185 TDP-43 neurite mRNA stability)
    "41996350",  # Tendulkar et al. 2026, PLOS One / PMC13089715 (Dysregulated lactate metabolism & ALS)
]
V2102_LEGACY_DOI_BACKFILL_PMIDS: list[str] = [
    "35197628",  # Brown et al. 2022, Nature (legacy lock entry lacked DOI)
    "37646115",  # Vu & Bowser 2023, Ann Clin Transl Neurol / PXD035026 (legacy lock entry lacked DOI)
    "40737092",  # Dargan et al. 2025, Nucleic Acids Res / GSE299341 (legacy lock entry lacked DOI)
]


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(set(V2102_NEW_PMIDS + V2102_LEGACY_DOI_BACKFILL_PMIDS))]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2102",
        schema_version="2.10.2",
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
    missing = [p for p in V2102_NEW_PMIDS if p not in lock_obj.get("pmids", {})]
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
