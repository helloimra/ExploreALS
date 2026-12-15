"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.8 and update CT.gov v2 brief summaries.

Locks 7 net-new live-verified peer-reviewed primary citations plus 9 DOI backfills on previously
locked PMIDs, and 6 net-new cross-disease interventional IT-ASO comparator ClinicalTrials.gov v2
records (GENERATION HD1 NCT03761849, DEVOTE NCT04089566, BIIB080 NCT03186989, Tominersen Ph1/2a
NCT02519036 & OLE NCT03342053, WVE-003 SELECT-HD NCT05032196) plus 3 refreshed ALS IT-ASO records
(ALSpire NCT04494256, WVE-004 OLE NCT05683860, FOCUS-C9 NCT04931862) supporting ExploreALS v2.12.8
Living Research Log cross-links (UPD-2026-12-15-06..07).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2128_lock_refresh_cache.json"

V2128_NEW_PMIDS: dict[str, str] = {
    "29091570": "nusinersen",    # Finkel et al. 2017 NEJM (ENDEAR infantile SMA Phase 3)
    "29443664": "nusinersen",    # Mercuri et al. 2018 NEJM (CHERISH later-onset SMA Phase 3)
    "32640130": "tofersen",      # Miller et al. 2020 NEJM (tofersen Phase 1-2 SOD1-ALS)
    "35289316": "nemo",          # Lee et al. 2022 JCI (NEMO/IKBKG Exon-5 alternative splicing)
    "37095250": "tau",           # Mummery et al. 2023 Nat Med (BIIB080 MAPTRx Phase 1b AD)
    "38055260": "tominersen",    # McColgan et al. 2023 NEJM (GENERATION HD1 tominersen)
    "41287980": "tominersen",    # Yamamoto et al. 2026 BJCP (tominersen CSF PK/PD)
}

V2128_ANCHOR_DOI_BACKFILL_PMIDS: dict[str, str] = {
    "35197626": "unc13a",        # Ma et al. 2022 Nature
    "38277467": "mis-spliced",   # Seddighi et al. 2024 Sci Transl Med
    "38278991": "biomarker",     # Irwin et al. 2024 Nat Med
    "39059407": "biib078",       # van den Berg et al. 2024 Lancet Neurol
    "40865525": "antisense",     # McEachin et al. 2025 Cell
    "41174170": "kcnq2",         # Joseph et al. 2025 Nat Neurosci
    "41634391": "nusinersen",    # Finkel et al. 2026 Nat Med (DEVOTE Phase 3)
    "41720774": "pkn1",          # Yang et al. 2026 Nat Commun
    "42026265": "nusinersen",    # Finkel et al. 2026 Nat Med Author Correction (NfL only)
}

V2128_NCTS_TO_SYNC: list[str] = [
    "NCT02519036",  # Net-new: Tominersen Phase 1/2a (HD, N=46, hasResults=True)
    "NCT03186989",  # Net-new: BIIB080 MAPTRx Phase 1b (AD, N=46, hasResults=True)
    "NCT03342053",  # Net-new: Tominersen Phase 1/2a OLE (HD, N=46, hasResults=True)
    "NCT03761849",  # Net-new: GENERATION HD1 tominersen (HD, N=899, hasResults=True)
    "NCT04089566",  # Net-new: DEVOTE 50/28 mg nusinersen (SMA, N=145, hasResults=True)
    "NCT04494256",  # Refresh: ALSpire BIIB105 ATXN2 (ALS, N=99, hasResults=True)
    "NCT04931862",  # Refresh: FOCUS-C9 WVE-004 parent (C9-ALS/FTD, N=35, hasResults=False)
    "NCT05032196",  # Net-new: WVE-003 SELECT-HD (HD, N=47, hasResults=True)
    "NCT05683860",  # Refresh: WVE-004 OLE (C9-ALS/FTD, N=8, hasResults=True)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.8"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V2128_NEW_PMIDS, **V2128_ANCHOR_DOI_BACKFILL_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2128",
        schema_version="2.12.8",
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
    for nct_id in sorted(V2128_NCTS_TO_SYNC):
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
    lock_obj["schema_version"] = "2.12.8"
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
