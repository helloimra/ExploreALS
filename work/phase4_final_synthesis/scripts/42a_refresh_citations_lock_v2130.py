"""Idempotently refresh schemas/verified_citations_lock.json and ctgov_brief_summaries.json to v2.13.0.

Locks 13 net-new live-NCBI-verified peer-reviewed primary citations plus 1 net-new live-verified
ClinicalTrials.gov record (NCT01999803 sNN0029-003 ICV rhVEGF165) supporting ExploreALS v2.13.0
Option-2 exploratory intake EALS-059 (L07, KCNMA1) and Option-1 Living Research Log entries
(UPD-2026-12-16-11..12; RUN-P4-041).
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

from carbon_als.public_apis import normalize_ctgov_study, upsert_verified_citations_lock  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
BSUM_FP = ROOT / "cache" / "api_snapshots" / "ctgov_brief_summaries.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2130_lock_refresh_cache.json"

V2130_NEW_PMIDS: dict[str, str] = {
    # EALS-059 (L07, KCNMA1) & UPD-2026-12-16-11: BK channel structure, openers & BMS-204352 covalent DMPK
    "39947888": "bk",                       # Kim et al. 2025 (PDB 9JO3 cryo-EM human KCNMA1 + compound 10b A1L4E)
    "15502007": "maxipost",                 # Zhang et al. 2005 Drug Metab Dispos (human [14C] BMS-204352 covalent t1/2=259 h)
    "12814959": "maxipost",                 # Zhang et al. 2003 Drug Metab Dispos (BMS-204352 CYP ortho-quinone methide)
    "12481191": "bms-204352",               # Jensen 2002 CNS Drug Rev (BMS-204352 BK/Kv7 opener & Phase 3 stroke)
    "24951278": "ns19504",                  # Nausch et al. 2014 JPET (NS19504 hBK EC50=11 uM bladder 2-aminothiazole)
    # UPD-2026-12-16-12: Orbital Pillars 1, 3 & 4 primary bounds (LGI1/LGI3, PGC-1a, miR-23a/485, DOK7, GSE100188)
    "40601686": "lgi1",                     # Yamaguchi et al. 2025 eLife (PDB 9KZC/9KZT LGI1-ADAM22 cryo-EM)
    "38194969": "lgi3",                     # Miyazaki et al. 2024 Cell Rep (oligodendrocyte LGI3-ADAM23 juxtaparanodal Kv1)
    "22560226": "pgc-1",                    # Da Cruz et al. 2012 Cell Metab (muscle PGC-1a fails to extend ALS survival)
    "32414179": "coactivator-1",            # Varghese et al. 2020 Biomolecules (global actin-PGC-1a fails on survival)
    "23669350": "pgc-1",                    # Eschbach et al. 2013 Hum Mol Genet (male-specific brain-promoter PPARGC1A modifier)
    "41596266": "pgc-1",                    # Ryu et al. 2026 IJMS (BIORCHESTRA BMD-001S miR-485-3p/PGC-1a ASO)
    "28490573": "dok7",                     # Miyoshi et al. 2017 EMBO Mol Med (AAV-DOK7 SOD1-G93A; proximal MN death continues)
    "29618798": "microrna",                 # Si et al. 2018 (GSE100188 human ALS skeletal muscle miRNA profiling)
}

V2130_NCTS_TO_SYNC: list[str] = [
    "NCT01999803",  # sNN0029-003 Phase 1/2 ICV rhVEGF165 in ALS (TERMINATED: pump supply + unfavorable interim benefit-risk)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.13.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2130_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2130",
        schema_version="2.13.0",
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
    for pmid, expected_kw in V2130_NEW_PMIDS.items():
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
    for nct_id in sorted(V2130_NCTS_TO_SYNC):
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
    lock_obj["schema_version"] = "2.13.0"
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
