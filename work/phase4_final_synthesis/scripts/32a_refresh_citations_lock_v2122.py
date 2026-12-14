"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.2 via live NCBI efetch.

Locks 2 net-new peer-reviewed primary mechanistic citations supporting ExploreALS v2.12.2
Living Research Log cross-links (UPD-2026-12-14-05 & UPD-2026-12-14-06):
- PMID:25998125 (Xu & Cooper, J Biol Chem 2015: CK2 phosphorylation of KCNQ2 Ankyrin-G binding motif S839/S843)
- PMID:37384704 (Zhang et al., Science 2023: AMPK-mediated inhibitory phosphorylation of human RIPK1 S416 / mouse S415)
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2122_lock_refresh_cache.json"

V2122_NEW_PMIDS: dict[str, str] = {
    "25998125": "ankyrin-g",
    "37384704": "ampk",
}


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        [f"PMID:{p}" for p in sorted(V2122_NEW_PMIDS)],
        verified_via="ncbi_efetch_v2122",
        schema_version="2.12.2",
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
    for pmid, expected_kw in V2122_NEW_PMIDS.items():
        rec = lock_obj.get("pmids", {}).get(pmid)
        assert rec, f"Missing locked PMID:{pmid}"
        title = str(rec.get("title", "")).lower()
        assert expected_kw in title, f"PMID:{pmid} title mismatch: {title!r} missing {expected_kw!r}"
        assert not rec.get("retracted", False), f"PMID:{pmid} flagged retracted"
    lock_obj["schema_version"] = "2.12.2"
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"PASS 32a_refresh_citations_lock_v2122: schema_version={lock_obj['schema_version']}, "
        f"pmids={len(lock_obj.get('pmids', {}))}, dois={len(lock_obj.get('dois', {}))}, "
        f"ncts={len(lock_obj.get('ncts', {}))}, receipt={rcpt}"
    )


if __name__ == "__main__":
    main()
