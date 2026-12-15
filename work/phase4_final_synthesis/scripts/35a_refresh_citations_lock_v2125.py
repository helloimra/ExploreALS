"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.5 and update CT.gov v2 brief summaries.

Locks 9 net-new live-verified peer-reviewed primary citations plus 2 net-new (ENDEAR NCT02193074,
CHERISH NCT02292537) and 2 refreshed (VALOR NCT02623699, VALOR OLE NCT03070119) ClinicalTrials.gov
API v2 records supporting ExploreALS v2.12.5 Living Research Log cross-links (UPD-2026-12-15-01..02)
and targeted monograph/card synchronization on EALS-001, EALS-002, EALS-006, EALS-017, and EALS-030.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.public_apis import (  # noqa: E402
    normalize_ctgov_study,
    upsert_verified_citations_lock,
)

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
BSUM_FP = ROOT / "cache" / "api_snapshots" / "ctgov_brief_summaries.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2125_lock_refresh_cache.json"

V2125_NEW_PMIDS: dict[str, str] = {
    "31903607": "nusinersen",   # Kessler et al. 2020 J Neurochem (adult SMA 10-mo nusinersen CSF, Heidelberg)
    "33106369": "motor unit",   # Kariyawasam et al. 2020 JNNP (pediatric SMA MScanFit MUNE under nusinersen)
    "36894607": "munix",        # Ebersbach et al. 2023 Sci Rep (ALS MUNIX M50 precedes D50 by 13.8 mo)
    "37543540": "spinal",       # Faravelli et al. 2023 Cell Mol Life Sci (adult SMA3 22-mo nusinersen CSF, Milan)
    "38750052": "cytotoxicity", # Lu et al. 2024 Nat Commun (adult SMA2 6-mo nusinersen CSF MS/Olink, Muenster)
    "40085221": "csf",          # Cebulla et al. 2025 J Neurol (adult SMA 3.5-yr nusinersen CSF TMT/LFQ)
    "41174958": "cmap",         # Bjelica et al. 2025 Eur J Neurol (adult SMA 4.5-yr nusinersen CMAP)
    "41369146": "motor unit",   # Ros et al. 2025 Eur J Neurol (adult SMA MUNE/CMAP-scan/RNS 51% decrement)
    "42534524": "risdiplam",    # Vermeer et al. 2026 EClinicalMedicine (adult severe 5q-SMA 36-mo risdiplam RULM/ATEND)
}

V2125_ANCHOR_REFRESH_PMIDS: dict[str, str] = {
    "36129998": "tofersen",     # Miller et al. 2022 NEJM (VALOR Phase 3 tofersen; DOI backfill)
    "41661214": "tofersen",     # Miller et al. 2026 JAMA Neurol (3-yr VALOR+OLE tofersen; DOI backfill)
}

V2125_NCTS_TO_SYNC: list[str] = [
    "NCT02193074",  # New comparator: ENDEAR Phase 3 nusinersen steric 2'-MOE ASO in SMA
    "NCT02292537",  # New comparator: CHERISH Phase 3 nusinersen steric 2'-MOE ASO in SMA
    "NCT02623699",  # Refresh: VALOR Phase 3 tofersen (SOD1-ALS)
    "NCT03070119",  # Refresh: VALOR Open-Label Extension (3-yr Miller 2026)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.5"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V2125_NEW_PMIDS, **V2125_ANCHOR_REFRESH_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2125",
        schema_version="2.12.5",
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

    ncts_map = dict(lock_obj.get("ncts") or {})
    bsum_obj = json.loads(BSUM_FP.read_text(encoding="utf-8"))
    summaries_map = dict(bsum_obj.get("summaries") or {})

    added_ncts: list[str] = []
    refreshed_ncts: list[str] = []
    for nct_id in sorted(V2125_NCTS_TO_SYNC):
        raw = _fetch_ctgov_raw(nct_id)
        parsed = normalize_ctgov_study(raw, nct_id=nct_id)
        ps = raw.get("protocolSection") or {}
        ident = ps.get("identificationModule") or {}
        desc = ps.get("descriptionModule") or {}
        brief_title = (ident.get("briefTitle") or parsed["title"] or "").strip()
        official_title = (ident.get("officialTitle") or brief_title).strip()
        entry = {
            "brief_title": brief_title,
            "official_title": official_title,
            "title": parsed["title"],
            "sponsor": parsed["sponsor"],
            "status": parsed["status"],
            "overall_status": parsed["overall_status"],
            "phases": parsed["phases"],
            "enrollment": parsed["enrollment"],
            "has_results": parsed["has_results"],
            "primary_completion_date": parsed["primary_completion_date"],
            "completion_date": parsed["completion_date"],
            "last_update_post_date": parsed["last_update_post_date"],
        }
        if nct_id not in ncts_map:
            added_ncts.append(nct_id)
        else:
            refreshed_ncts.append(nct_id)
        ncts_map[nct_id] = entry
        bsum_txt = " ".join(str(desc.get("briefSummary") or "").split())
        if bsum_txt:
            summaries_map[nct_id] = bsum_txt

    lock_obj.pop("last_verified_utc", None)
    lock_obj["schema_version"] = "2.12.5"
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj.pop("generated_utc", None)
    bsum_obj.pop("n_ncts", None)
    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                **rcpt,
                "schema_version": lock_obj["schema_version"],
                "added_ncts": added_ncts,
                "refreshed_ncts": refreshed_ncts,
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
                "brief_summaries_total": len(bsum_obj["summaries"]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
