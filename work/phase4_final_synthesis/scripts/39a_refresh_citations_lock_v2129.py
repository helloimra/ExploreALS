"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.9.

Locks 13 net-new live-verified peer-reviewed primary citations plus 4 anchor DOI backfills
supporting ExploreALS v2.12.9 Living Research Log cross-links (UPD-2026-12-15-08..09:
empirical chr14q12/chr17q11.2 human microglial, neuronal, spinal, and brain pQTL cohorts
plus bio-AI calibration benchmarks), keeping all 273 ClinicalTrials.gov records unchanged.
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2129_lock_refresh_cache.json"

V2129_NEW_PMIDS: dict[str, str] = {
    # UPD-2026-12-15-08: Empirical primary human microglial/neuronal eQTL, LeafCutter sQTL & brain pQTL cohorts
    "27668389": "schizophrenia",          # Fromer et al. 2016 Nat Neurosci (CommonMind DLPFC)
    "28869584": "xqtl",                   # Ng et al. 2017 Nat Neurosci (ROSMAP xQTL)
    "30050107": "cortex",                 # Jaffe et al. 2018 Nat Neurosci (BrainSeq)
    "34083789": "microglia",              # Young et al. 2021 Nat Genet (primary human microglia eQTL)
    "34416157": "cell-type-specific",     # Aygun et al. 2021 AJHG (primary human cortical neuron eQTL)
    "34493866": "compendium",             # Kerimov et al. 2021 Nat Genet (EBI eQTL Catalogue)
    "34992268": "microglial",             # Lopes et al. 2022 Nat Genet (MiGA 4-region microglia eQTL)
    "38514782": "genetic variation",      # Fujita et al. 2024 Nat Genet (ROSMAP N=424 cell-subtype snRNA-seq eQTL)
    # UPD-2026-12-15-09: Bio-AI calibration benchmarks (AlphaMissense, AF3, Borzoi, BBB_Martins, Pgp_Broccatelli)
    "21341745": "p-glycoprotein",         # Broccatelli et al. 2011 J Med Chem (P-gp inhibition)
    "22612593": "blood-brain barrier",    # Martins et al. 2012 J Chem Inf Model (BBB_Martins)
    "37733863": "alphamissense",          # Cheng et al. 2023 Science (AlphaMissense)
    "38718835": "alphafold 3",            # Abramson et al. 2024 Nature (AlphaFold 3)
    "39779956": "rna",                    # Linder et al. 2025 Nat Genet (Borzoi)
}

V2129_ANCHOR_DOI_BACKFILL_PMIDS: dict[str, str] = {
    "35915177": "cell-type-specific",     # Bryois et al. 2022 Nat Neurosci
    "36482247": "spinal cord",            # Humphrey et al. 2023 Nat Neurosci
    "40921788": "pqtl",                   # Wingo et al. 2025 Nat Genet (brain pQTL)
    "43045849": "microglia",              # Perez-Alcantara et al. 2026 iMGL eQTL
}


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V2129_NEW_PMIDS, **V2129_ANCHOR_DOI_BACKFILL_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2129",
        schema_version="2.12.9",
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

    lock_obj.pop("last_verified_utc", None)
    lock_obj["schema_version"] = "2.12.9"
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                **rcpt,
                "schema_version": lock_obj["schema_version"],
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
