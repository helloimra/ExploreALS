"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.4 and update CT.gov v2 brief summaries.

Locks net-new live-verified peer-reviewed primary citations and 4 net-new plus 1 live-refreshed (NO-ALS
NCT04562831 COMPLETED N=394) ClinicalTrials.gov API v2 records supporting ExploreALS v2.12.4 Living
Research Log cross-links (UPD-2026-12-14-10..13) and targeted monograph/card updates on EALS-006
(KCNQ2), EALS-030 (SARM1), and EALS-053 (CGAS).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2124_lock_refresh_cache.json"

V2124_NEW_PMIDS: dict[str, str] = {
    "16307917": "chip",         # Zhang et al. 2005 Mol Cell (PDB 2C2L mouse CHIP/STUB1 coiled-coil +1 offset)
    "16928866": "bax",          # Gould et al. 2006 J Neurosci (Bax-/- soma sparing vs distal NMJ denervation)
    "25799991": "9a",           # Lee et al. 2015 Nature (PDE9A controls NO-independent pGC cGMP pools)
    "26679998": "mitochondrial",# Warne et al. 2016 J Biol Chem (JW47 mito-selective CypD inhibitor sparing PPIA)
    "30166313": "voltage",      # Wang et al. 2018 J Gen Physiol (4/4 drug-sensitive subunits for Kv7 VSD opener)
    "32710818": "neuronal",     # Lin et al. 2020 Neuron (PTBP1 / N-Bak silencing of neuronal BAK1)
    "33082318": "chip",         # Ranek et al. 2020 Nat Commun (PKG1 phosphorylates STUB1/CHIP S19)
    "33872507": "runcaciguat",  # Hahn et al. 2021 J Med Chem (Runcaciguat / BAY 1101042 discovery)
    "37532939": "tdp-43",       # Arseni et al. 2023 Nature (PDB 8CG3 FTLD-TDP Type A amyloid filaments)
    "39747662": "trim56",       # Zeng et al. 2025 EMBO Rep (HDAC6 deacetylates TRIM56 to suppress cGAS-STING)
    "39806097": "chip",         # Hao et al. 2025 EMBO J (CHIP/STUB1 polyubiquitinates PDE9A)
    "40147578": "sgc",          # Stomberg et al. 2025 Eur J Pharmacol (runcaciguat activates GC-1, antagonizes GC-2)
    "41364765": "sarm1",        # Pan et al. 2025 PNAS (SARM1 NAD+ depletion -> MCL1 -> BAX & HERC4/APAF1)
    "42665659": "bax",          # Shi et al. 2026 Nat Chem Biol (covalent C126 BAX inhibitor CBI-3)
}

V2124_NCTS_TO_SYNC: list[str] = [
    "NCT04562831",  # Refresh: NO-ALS updated to COMPLETED, N=394 ACTUAL, PCD 2026-10-19
    "NCT04722991",  # New: NEON-NPDR Phase 2 runcaciguat (BAY 1101042) posted results (non-ALS sGC comparator)
    "NCT06402123",  # New: PRIZM Phase 2b zagociguat MELAS COMPLETED N=43 (non-ALS sGC comparator)
    "NCT06961344",  # New: PRIZM OLE zagociguat MELAS TERMINATED on parent efficacy miss N=37
    "NCT07364513",  # New: IMSB301 Phase 1b direct cGAS inhibitor in Type 1 Interferonopathies (EALS-053 comparator)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.4"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2124_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2124",
        schema_version="2.12.4",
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
    for pmid, expected_kw in V2124_NEW_PMIDS.items():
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
    for nct_id in sorted(V2124_NCTS_TO_SYNC):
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

    lock_obj["schema_version"] = "2.12.4"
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
