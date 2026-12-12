"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.1.

Locks the 17 net-new live-verified PubMed records surfaced by the independent
December 2026 scientific review verification (16 primary articles + 1 published
publisher correction PMID:37698628 for Aly et al. 2023; 0 retractions).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2101_lock_refresh_cache.json"

V2101_NEW_PMIDS: list[str] = [
    "8105377",   # Maselli et al. 1993, Muscle Nerve (ALS anconeus NMJ quantal content)
    "20926649",  # Mucha et al. 2010, J Neurosci (REST transcriptional control of KCNQ2/3)
    "33628204",  # Kovacs et al. 2020/2021, Front Immunol (Neuronal pentraxins & C1q)
    "34092791",  # Norman et al. 2021, Nat Methods (L1CAM not EV-associated in CSF/plasma)
    "34543184",  # Vevea et al. 2021, eLife (SYT7 axonal membrane docking)
    "36989373",  # Zhou et al. 2023, Sci Transl Med (Nptx2 regulates C1q & synapse loss)
    "37488208",  # Aly et al. 2023, Acta Neuropathol (Spinal cord synaptoneurosome proteomics)
    "37698628",  # Aly et al. 2023, Acta Neuropathol (Published Correction replacing supp data)
    "38355792",  # Hruska-Plochan et al. 2024, Nature (NPTX2 pathology in human neural networks)
    "38868956",  # Nogueras-Ortiz et al. 2024, J Extracell Vesicles (Single-EV L1CAM in blood)
    "40210837",  # Kadam et al. 2025, Mol Neurobiol (Most L1CAM not EV-associated)
    "40707625",  # Watanabe et al. 2025, EMBO J (MATR3/FUS/hnRNPA1 REST -> UNC13A)
    "40753166",  # Rothstein et al. 2025, Nat Commun (180-line sALS iPSN TDP-43 LOF)
    "41044342",  # Ionescu et al. 2025, Nat Neurosci (Muscle miR-126 axonal TDP-43 in SOD1)
    "41807755",  # Chakraborty et al. 2026, Commun Biol (PFKFB3/F2,6BP/PNKP genome repair)
    "42343570",  # Ellis et al. 2026, Brain (STMN2 translation deficits & stress granules)
    "42404435",  # Hobin et al. 2026, Brain Commun (CSF synaptic proteins in ALS, NPTX2 null)
]


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(set(V2101_NEW_PMIDS))]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2101",
        schema_version="2.10.1",
        cache_path=CACHE_FP,
        allow_retracted=False,
        timeout=30,
    )
    if CACHE_FP.is_file():
        CACHE_FP.write_text(CACHE_FP.read_text(encoding="utf-8").replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    missing = [p for p in V2101_NEW_PMIDS if p not in lock_obj.get("pmids", {})]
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
