"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.0 and update CT.gov v2 brief summaries.

Locks 9 net-new live-verified 2026 ALS PubMed records (Chandran 2026 Ann Neurol CFL1 PD-vs-ALS specificity,
Zheng 2026 Neuron PGAM5 + preview, Zhou 2026 Cell TOP1 sIndels, Lee 2026 Brain HML-2 AAV9-amiRNA,
Benatar 2026 JAMA Neurol & Brain TDP-43 staging/biomarker reviews, Kasper 2026 Ann Neurol AD co-pathology,
and Grassano 2026 Ann Neurol sex-specific rare-variant burden) plus 11 net-new live-verified ClinicalTrials.gov
API v2 ALS trials (238 -> 249 CT.gov trials; 274 total including 25 international trials) and refreshes
lastUpdatePostDate timestamps on 3 external watchlist trials (NCT04856982, NCT07088159, NCT07290062).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2120_lock_refresh_cache.json"

V2120_NEW_PMIDS: list[str] = [
    "41665049",  # Grassano et al. Ann Neurol Jun 2026 (Sex-specific rare-variant burden in ALS)
    "41819100",  # Zheng et al. Neuron Jun 2026 (PGAM5-OMA1 mtISR target; TAT-PO1 & telmisartan)
    "41830063",  # Lee et al. Brain Nov 2026 (AAV9-amiRNA HML-2 env knockdown in HML-2 Env transgenic mice)
    "42112660",  # Kasper et al. Ann Neurol Jul 2026 (AD co-pathology and cognitive impairment in 192 ALS patients)
    "42309005",  # Neuron Jun 2026 Preview on PGAM5 mitochondrial ISR in ALS
    "42385702",  # Zhou et al. Cell Sep 2026 (TOP1-mediated ID4 sIndels in 469 single neurons)
    "42636000",  # Benatar et al. JAMA Neurol Oct 2026 (TDP-43 pathobiological staging review)
    "42677823",  # Chandran et al. Ann Neurol Sep 2026 (Plasma L1CAM+ EV-CFL1 PD-specific vs PSP & ALS)
    "42736600",  # Benatar et al. Brain Dec 2026 (Diagnostic biomarker PPV/NPV context-of-use review)
]

V2120_NEW_NCTS: list[str] = [
    "NCT05683860",  # Wave WVE-004 C9orf72 ASO OLE (N=8, TERMINATED, results posted 2026-09-09)
    "NCT06556394",  # Ractigen RAG-17 SOD1 siRNA Phase 1 DB-PC RCT (N=32, RECRUITING)
    "NCT06671236",  # Novabio intrathecal autologous polyclonal Treg therapy Phase 1 (N=12, RECRUITING; EALS-031)
    "NCT06973629",  # Brainstorm NurOwn ENDURANCE Phase 3b (N=200, NOT_YET_RECRUITING)
    "NCT07080801",  # Beijing Tiantan RAG-21 FUS siRNA Early Phase 1 (N=6, NOT_YET_RECRUITING)
    "NCT07095712",  # n-Lorem nL-TARD-001 personalized TARDBP ASO (N=1, COMPLETED Apr 2026)
    "NCT07138014",  # Fenghai FHND1002 Phase 2 ALS trial (N=180, NOT_YET_RECRUITING)
    "NCT07169175",  # SineuGene SNUG01 AAV9 Phase 1/2a (N=21, NOT_YET_RECRUITING)
    "NCT07294144",  # WashU Tofersen in Non-SOD1 ALS Phase 2 (N=30, RECRUITING)
    "NCT07401121",  # Celosia CTx1000 AAV9 TDP-43 gene therapy Phase 1b (N=15, RECRUITING; EALS-001/002/006/034)
    "NCT07743268",  # n-Lorem nL-TARDB-006 personalized TARDBP ASO (N=6, ENROLLING_BY_INVITATION)
]

V2120_REFRESH_NCTS: list[str] = [
    "NCT04856982",  # Biogen ATLAS Tofersen presymptomatic SOD1 (updated 2026-12-09)
    "NCT07088159",  # Spinogenix Tazbentetol EAP (updated 2026-12-07)
    "NCT07290062",  # Insmed INS1202 gene therapy (updated 2026-12-08)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2120_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2120",
        schema_version="2.12.0",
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
    refreshed_ncts: list[str] = []
    for nct_id in sorted({*V2120_NEW_NCTS, *V2120_REFRESH_NCTS}):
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
        bsum_txt = str(desc.get("briefSummary") or "").strip()
        if bsum_txt:
            summaries_map[nct_id] = bsum_txt

    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = "2026-12-14T03:45:00Z"
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                **rcpt,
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
