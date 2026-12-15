"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.6 and update CT.gov v2 brief summaries.

Locks 15 net-new live-verified peer-reviewed primary citations plus 2 DOI backfills on already-locked
PMIDs (Pineda 2024 PMID:38521060; Abu-Rumeileh 2025 PMID:40044663), 9 net-new interventional
ClinicalTrials.gov records (ARGX-119 Sparkle, NMD670 SYNAPSE-SMA/CMT/MG, FORTITUDE-ALS, BENEFIT-ALS,
VITALITY-ALS, Ozanezumab, Sorenson rhIGF-1), and 3 refreshed CT.gov records (ARGX-119 ReALiSe,
SAPPHIRE apitegromab, COURAGE-ALS reldesemtiv) supporting ExploreALS v2.12.6 (UPD-2026-12-15-03..04,
RUN-P4-035).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2126_lock_refresh_cache.json"

V2126_NEW_PMIDS: dict[str, str] = {
    "1271053": "chloride",       # Camerino & Bryant 1976 J Neurobiol (denervation collapses resting G_Cl -81.4%)
    "11090982": "ion channel",   # Kimura et al. 2000 Neurosci Lett (human ALS/DM1 muscle CLCN1 RT-PCR null)
    "16478798": "dystrophies",   # Bakay et al. 2006 Brain (GSE3307 human neuromuscular skeletal muscle)
    "19029516": "igf-1",         # Sorenson et al. 2008 Neurology (NCT00035815 Phase 3 SC rhIGF-1 ALS negative)
    "23469062": "skeletal",      # Bernardini et al. 2013 PLoS One (GSE41414 human ALS deltoid/quadriceps muscle)
    "26982815": "phase iib",     # Shefner et al. 2016 Amyotroph Lateral Scler (BENEFIT-ALS NCT01709149)
    "28139349": "ozanezumab",    # Meininger et al. 2017 Lancet Neurol (NCT01753076 anti-Nogo-A Phase 2 ALS)
    "31081694": "tirasemtiv",    # Shefner et al. 2019 Neurology (VITALITY-ALS NCT02496767; Erratum PMID:31304791)
    "32969758": "reldesemtiv",   # Shefner et al. 2021 JAMA Neurol (FORTITUDE-ALS NCT03160898)
    "38507469": "clc-1",         # Skov et al. 2024 Sci Transl Med (NMD670 ClC-1 inhibitor MG proof-of-concept)
    "39079071": "reversal",      # Crayle & Bedlack et al. 2024 Neurology (n=22 ALS Reversals GWAS rs4242007)
    "39651850": "clc-1",         # Ruijs et al. 2025 Clin Pharmacol Ther (NMD670 FIH myotonia at 1200-1600 mg)
    "40818473": "apitegromab",   # Crawford et al. 2025 Lancet Neurol (SAPPHIRE NCT05156320 SMA +1.8 HFMSE)
    "40944442": "igfbp7",        # Brown et al. 2026 ALSFTD (blood IGFBP7 in ALS)
    "42153453": "first-in-human",# Bragt et al. 2026 J Clin Pharmacol (ARGX-119 / adimanebart FIH)
}

V2126_ANCHOR_REFRESH_PMIDS: dict[str, str] = {
    "38521060": "motor",         # Pineda et al. 2024 Cell (DOI backfill)
    "40044663": "muscle",        # Abu-Rumeileh et al. 2025 PXD060425 ALS skeletal muscle (DOI backfill)
}

V2126_NCTS_TO_SYNC: list[str] = [
    # Net-new non-ALS NMJ comparators (4)
    "NCT07287982",  # ARGX-119 Sparkle (SMA)
    "NCT05794139",  # NMD670 SYNAPSE-SMA (SMA3)
    "NCT06482437",  # NMD670 SYNAPSE-CMT (CMT1/2)
    "NCT06414954",  # NMD670 SYNAPSE-MG (MG)
    # Net-new historical peripheral ALS monotherapy futility benchmarks (5)
    "NCT03160898",  # FORTITUDE-ALS (reldesemtiv)
    "NCT01709149",  # BENEFIT-ALS (tirasemtiv)
    "NCT02496767",  # VITALITY-ALS (tirasemtiv)
    "NCT01753076",  # Ozanezumab Phase 2 ALS
    "NCT00035815",  # Sorenson 2008 Phase 3 SC rhIGF-1 ALS
    # Refreshed existing comparators (3)
    "NCT06441682",  # ARGX-119 ReALiSe ALS (TERMINATED N=60 futility)
    "NCT05156320",  # SAPPHIRE apitegromab (SMA COMPLETED N=188)
    "NCT04944784",  # COURAGE-ALS reldesemtiv (TERMINATED N=489 hasResults=True)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.6"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V2126_NEW_PMIDS, **V2126_ANCHOR_REFRESH_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2126",
        schema_version="2.12.6",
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
        yr = int(str(rec.get("year") or rec.get("pubdate") or "0")[:4] or "0")
        if yr > 2000:
            assert str(rec.get("doi") or "").strip(), f"Post-2000 PMID:{pmid} missing DOI"

    ncts_map = dict(lock_obj.get("ncts") or {})
    bsum_obj = json.loads(BSUM_FP.read_text(encoding="utf-8"))
    summaries_map = dict(bsum_obj.get("summaries") or {})

    added_ncts: list[str] = []
    refreshed_ncts: list[str] = []
    for nct_id in sorted(V2126_NCTS_TO_SYNC):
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
    lock_obj["schema_version"] = "2.12.6"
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
