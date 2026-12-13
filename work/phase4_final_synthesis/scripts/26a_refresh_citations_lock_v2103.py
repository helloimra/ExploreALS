"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.3.

Locks the 16 net-new live-verified PubMed records covering extraocular-muscle motor-unit
resilience, NMJ remodeling vs. maintenance, MuSK structural-vs-functional dissociation
(including Sengupta-Ghosh 2019 Corrigendum PMID:31471201), perisynaptic Schwann-cell
signaling, human CMAP-scan MUNE progression, and human iPSC-NMJ platforms (0 retractions).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2103_lock_refresh_cache.json"

V2103_NEW_PMIDS: list[str] = [
    "20007902",  # Williams et al. 2009, Science (miR-206 delays ALS progression & promotes NMJ regeneration)
    "23468993",  # Liu et al. 2013, PLOS One (23 EOM vs 10 limb samples across 7 ALS donors; S100B changes in both)
    "29460776",  # Cantor et al. 2018, eLife (MuSK agonist antibody preserves synapses in SOD1-G93A mice)
    "29773756",  # Maimon et al. 2018, J Neurosci (miR-126-5p / semaphorin signaling in ALS axon/NMJ disruption)
    "30320556",  # Martineau et al. 2018, eLife (13/19 tracked axonal arbors both lost & gained NMJs)
    "30528255",  # Sengupta-Ghosh et al. 2019, Neurobiol Dis (MuSK preserves diaphragm NMJs without functional benefit)
    "31080111",  # Allodi et al. 2019, Stem Cell Reports (Oculomotor vs spinal MN intrinsic excitotoxic resilience)
    "31471201",  # Sengupta-Ghosh et al. 2019, Neurobiol Dis Corrigendum to PMID:30528255
    "37200039",  # Behzadi et al. 2023, IOVS (Global-layer myofiber type shifts in human ALS EOMs)
    "38260655",  # Chen et al. 2024, bioRxiv / eLife Reviewed Preprint v1 (Optically-responsive human iPSC-NMJ model)
    "38661532",  # Li et al. 2024, eLife 92644 (EOM satellite-cell transcriptome GSE249484 & Cxcl12)
    "38767908",  # Vemula et al. 2024, IOVS (Developmental NMJ anatomy differences between EOM and skeletal muscle)
    "39863573",  # Ting et al. 2025, Cell Death Discov (Isogenic human iPSC-NMJ model showing MN dominance)
    "41831802",  # Li et al. 2026, Free Radic Biol Med (Aldh3a1 oxidative detoxification in mouse myotubes)
    "42095090",  # Tremblay et al. 2026, iScience (Perisynaptic Schwann-cell muscarinic signaling at ALS NMJ)
    "42434198",  # Sleutjes et al. 2026, Clin Neurophysiol Pract (CMAP-scan MUNE motor-unit loss precedes functional loss)
]
V2103_EXISTING_VERIFY_PMIDS: list[str] = [
    "41044342",  # Ionescu et al. 2025, Nat Neurosci (already locked in v2.10.1; verify DOI/retraction parity)
]


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(set(V2103_NEW_PMIDS + V2103_EXISTING_VERIFY_PMIDS))]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2103",
        schema_version="2.10.3",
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
    missing = [p for p in V2103_NEW_PMIDS if p not in lock_obj.get("pmids", {})]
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
