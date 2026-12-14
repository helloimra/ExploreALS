"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.3 and update CT.gov v2 brief summaries.

Locks 19 net-new live-verified peer-reviewed primary citations and 3 ClinicalTrials.gov API v2
non-ALS AAK1-inhibitor (pilavapadin / LX9211) CNS safety comparator trials supporting ExploreALS v2.12.3
Living Research Log cross-links (UPD-2026-12-14-07, UPD-2026-12-14-08, UPD-2026-12-14-09) and targeted
monograph/card updates on EALS-030 (SARM1), EALS-002 (STMN2), and EALS-019 (Baricitinib / TYK2).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2123_lock_refresh_cache.json"

V2123_NEW_PMIDS: dict[str, str] = {
    "16618812": "scg10",      # Tararuk et al. 2006 J Cell Biol (JNK1 phosphorylation of SCG10/STMN2 S62/S73)
    "23188802": "scg10",      # Shin et al. 2012 PNAS (SCG10 is a JNK target in axonal degeneration)
    "26853940": "numb-associated",  # Sorrell et al. 2016 Structure (PDB 4W9X BMP2K+baricitinib crystal structure)
    "28334607": "sarm1",      # Essuman et al. 2017 Neuron (SARM1 TIR NADase & catalytic E642)
    "29191878": "kinase",     # Klaeger et al. 2017 Science (Kinobeads diluted-lysate target landscape)
    "30333228": "sarm1",      # Murata et al. 2018 J Biol Chem (JNK phosphorylation of SARM1 S548)
    "31104773": "ap2m1",      # Helbig et al. 2019 AJHG (AP2M1 recurrent missense DEE)
    "31439792": "tir",        # Horsefield et al. 2019 Science (TIR domain NAD+ cleavage)
    "32473600": "baricitinib",# Stebbing et al. 2020 EMBO Mol Med (Baricitinib NAK / AAK1 / BMP2K / GAK)
    "34468012": "gak",        # Sakurai et al. 2021 Int J Mol Med (GAK disruption stagnates autophagic flux)
    "34671015": "gak",        # Munson et al. 2021 Nat Commun (GAK positive regulator of PRKN-indep. mitophagy)
    "37187216": "stat1/3",    # STAT1/3 signaling suppresses axon degeneration & neuronal death
    "38314348": "motor",      # Watts et al. 2024 Front Cell Neurosci (ALS iPSC-MN ER stress phosphoproteomics)
    "38340717": "hri",        # Chakrabarty et al. 2024 Mol Cell (HRI/EIF2AK1 triggers mitophagy)
    "40140908": "stmn2",      # Wang et al. 2025 Acta Neuropathol Commun (C9 poly-PR disrupts STMN2 via SRSF7)
    "40344059": "eif2ak1",    # Singh et al. 2025 Sci Adv (Kinome screen EIF2AK1/HRI opposing mitophagy)
    "41980068": "neurotrophic",# Vargas et al. 2026 Sci Signal (WT human i3 LMN BDNF phosphoproteomics)
    "42149668": "kinase",     # J Am Soc Nephrol 2026 (Loss of GAK leads to lysosome dysfunction)
    "43138301": "compartmental", # Anderson et al. 2026 Sci Adv (mouse TDP-43^Q331K phosphoproteomics comparator)
}

V2123_NEW_NCTS: list[str] = [
    "NCT04455633",  # Lexicon RELIEF-DPN-1 Phase 2 pilavapadin (LX9211) AAK1 inhibitor DPN CNS safety comparator
    "NCT04662281",  # Lexicon RELIEF-PHN-1 Phase 2 pilavapadin (LX9211) AAK1 inhibitor PHN CNS safety comparator
    "NCT06203002",  # Lexicon PROGRESS Phase 2b pilavapadin (LX9211) AAK1 inhibitor DPN CNS safety comparator
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.3"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2123_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2123",
        schema_version="2.12.3",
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
    for pmid, expected_kw in V2123_NEW_PMIDS.items():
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
    for nct_id in sorted(V2123_NEW_NCTS):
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

    lock_obj["schema_version"] = "2.12.3"
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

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
