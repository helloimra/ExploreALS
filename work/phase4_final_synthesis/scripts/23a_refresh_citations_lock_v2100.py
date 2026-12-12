"""Idempotently refresh schemas/verified_citations_lock.json to v2.10.0 and append CT.gov v2 brief summaries.

Appends the Phase 19 Wave 4 (P19-B7a) live-verified bibliographic & trial delta:
  - +44 net-new PMIDs (43 primary + 1 published erratum PMID:34267353; 0 retracted -> 969 total)
  - +3 already-locked PMIDs re-synced for top-level DOI index backfill (18326497, 28888841, 30406192)
  - +2 standalone DOIs (10.1002/jcph.412, 10.1101/2023.08.24.554410 -> 841 total DOIs)
  - +2 live ClinicalTrials.gov v2 NCTs (NCT05374278, NCT06899230 -> 233 total NCTs)
"""
from __future__ import annotations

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
W4_FP = ROOT / "work" / "phase19_targetals_public_and_decoupled_targets" / "outputs" / "wave4_p19q4a_cross_wave_synthesis_and_ballot.json"
CACHE_FP = ROOT / "work" / "phase19_targetals_public_and_decoupled_targets" / "cache" / "v2100_lock_refresh_cache.json"

BACKFILL_LOCKED_PMIDS = ["18326497", "28888841", "30406192"]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.10.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    w4 = json.loads(W4_FP.read_text(encoding="utf-8"))
    delta = w4["citation_lock_delta"]
    net_new_pmids: list[str] = list(delta["net_new_pmids"])
    standalone_dois: list[str] = list(delta["net_new_standalone_dois"])
    net_new_ncts: list[str] = list(delta["net_new_ncts"])

    keys: list[str] = (
        [f"PMID:{p}" for p in sorted(set([*net_new_pmids, *BACKFILL_LOCKED_PMIDS]))]
        + [f"DOI:{d}" for d in sorted(set(standalone_dois))]
    )

    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2100",
        schema_version="2.10.0",
        cache_path=CACHE_FP,
        allow_retracted=False,
        timeout=30,
    )

    # Fetch and upsert the 2 live ClinicalTrials.gov v2 NCTs
    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    ncts_map = dict(lock_obj.get("ncts") or {})

    bsum_obj = json.loads(BSUM_FP.read_text(encoding="utf-8"))
    summaries_map = dict(bsum_obj.get("summaries") or {})

    added_ncts: list[str] = []
    for nct_id in sorted(net_new_ncts):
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
        ncts_map[nct_id] = entry

        bsum_txt = str(desc.get("briefSummary") or "").strip()
        if bsum_txt:
            summaries_map[nct_id] = bsum_txt

    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(
        json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = "2026-12-12T15:30:00Z"
    BSUM_FP.write_text(
        json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        json.dumps(
            {
                **rcpt,
                "added_ncts": added_ncts,
                "total_ncts": len(lock_obj["ncts"]),
                "total_brief_summaries": bsum_obj["n_trials"],
                "expected_pmids": delta["proposed_lock_pmids_after_ballot"],
                "expected_dois": delta["proposed_lock_dois_after_ballot"],
                "expected_ncts": delta["proposed_lock_ncts_after_ballot"],
            },
            indent=2,
        )
    )
    assert len(lock_obj["pmids"]) == delta["proposed_lock_pmids_after_ballot"], (
        f"PMID count mismatch: {len(lock_obj['pmids'])} != {delta['proposed_lock_pmids_after_ballot']}"
    )
    assert len(lock_obj["dois"]) == delta["proposed_lock_dois_after_ballot"], (
        f"DOI count mismatch: {len(lock_obj['dois'])} != {delta['proposed_lock_dois_after_ballot']}"
    )
    assert len(lock_obj["ncts"]) == delta["proposed_lock_ncts_after_ballot"], (
        f"NCT count mismatch: {len(lock_obj['ncts'])} != {delta['proposed_lock_ncts_after_ballot']}"
    )


if __name__ == "__main__":
    main()
