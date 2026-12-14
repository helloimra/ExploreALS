"""Idempotently refresh schemas/verified_citations_lock.json to v2.11.0 and append CT.gov v2 brief summaries.

Locks 8 net-new live-verified 2026 ALS PubMed records (6 human/translational horizon leads +
2 explicitly tagged mouse-only mechanistic benchmarks) and 5 net-new live-verified ClinicalTrials.gov
API v2 ALS trial records (expanding 233 -> 238 CT.gov records, 263 total with 25 international trials).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2110_lock_refresh_cache.json"

V2110_NEW_PMIDS: list[str] = [
    "41061670",  # Brain May 2026 (EKZ-438 selective CNS-penetrant HDAC6 inhibitor)
    "41986736",  # Nat Med Jun 2026 (CSF AcTau174 immunoassay discriminating FTLD-TDP vs FTLD-Tau)
    "42096556",  # Science May 2026 (Short RNA chaperones promoting aggregation-resistant TDP-43 conformers)
    "42335888",  # Cell Aug 2026 (Emergent disease-associated motor neuron state in SOD1-G93A mice)
    "42420559",  # Nat Neurosci Aug 2026 (Microglial TDP-43 repressing Tyrobp cryptic exon in postnatal mice)
    "42458007",  # Nat Med Jul 2026 (RAG-17 SOD1 oligonucleotide-siRNA conjugate Phase 1 trial, NCT05903690)
    "42803299",  # Brain Sep 2026 (LRSAM1 E3 ubiquitin ligase degrading TDP-43 CTFs via RRM2)
    "43155131",  # Nat Neurosci Dec 8 2026 (SFPQ repeat-containing introns & R-loops in 828 iPSC-MNs + 1,256 CNS)
]

V2110_NEW_NCTS: list[str] = [
    "NCT04745299",  # Corestemchemon Lenzumestrocel (Neuronata-R) Phase 3 ALSUMMIT (N=123, COMPLETED)
    "NCT05151471",  # Shionogi MT-1186 oral edaravone Ph3b extension (N=202, TERMINATED parent futility, hasResults=True)
    "NCT05903690",  # RAG-17 SOD1 siRNA-conjugate Early Phase 1 (N=6, COMPLETED; PMID:42458007)
    "NCT07688239",  # Tiziana BANYAN Phase 2 intranasal Foralumab anti-CD3 Treg trial (N=44, EALS-031 comparator)
    "NCT07987694",  # CuraSen CST-210 Phase 2 ALS trial (N=50, posted 2026-12-11)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.11.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2110_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2110",
        schema_version="2.11.0",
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
    ncts_map = dict(lock_obj.get("ncts") or {})
    bsum_obj = json.loads(BSUM_FP.read_text(encoding="utf-8"))
    summaries_map = dict(bsum_obj.get("summaries") or {})

    added_ncts: list[str] = []
    for nct_id in sorted(V2110_NEW_NCTS):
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
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = "2026-12-13T22:50:00Z"
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                **rcpt,
                "schema_version": lock_obj.get("schema_version"),
                "added_ncts": added_ncts,
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
                "total_brief_summaries": bsum_obj["n_trials"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
