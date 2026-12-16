"""Idempotently refresh schemas/verified_citations_lock.json to v2.12.10 and update CT.gov v2 brief summaries.

Locks 25 net-new live-NCBI-verified peer-reviewed primary citations (including 1 published erratum
explicitly scoped to Table S1 restoration) plus anchor DOI backfills, and syncs 4 net-new plus
3 refreshed ClinicalTrials.gov v2 records (273 -> 277 CT.gov records / 302 total studies)
supporting ExploreALS v2.12.10 Living Research Log cross-links (UPD-2026-12-16-03..07).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v21210_lock_refresh_cache.json"

V21210_NEW_PMIDS: dict[str, str] = {
    # UPD-2026-12-16-03: Paralog/species selectivity & 62-node NPC/chaperone safety matrix
    "38429943": "calpain-2",           # Wang et al. 2024 Pharmacol Res Perspect (NA-184 CAPN2-selective inhibitor)
    "36163383": "cyclophilin",         # Peterson et al. 2022 Nat Chem Biol (subtype-selective CypD S2 exo-site macrocycles)
    "36059459": "scd2",                # Kanno et al. 2022 Nat Immunol (SCD2 IRF3-IRF9 type-I IFN safety)
    "24240615": "tdp-43",              # Lukavsky et al. 2013 NSMB (PDB 4BS2 TDP-43 RRM1-2 UG-RNA NMR)
    "42709471": "tdp-43",              # Chin & Ye 2026 eLife (20 nM KPT-276 TARDBP K181E organoids vs 15 uM HeLa)
    # UPD-2026-12-16-04: Axonal transport domain physics & native CSF peptidomics/metabolomics firewalls
    "31767681": "spastin",             # Han et al. 2020 Nat Struct Mol Biol (human SPAST hexamer PDB 6PEN)
    "31285604": "spastin",             # Sandate et al. 2019 Nat Struct Mol Biol (Drosophila spastin hexamer PDB 6P07)
    "32203494": "spastin",             # Sandate et al. 2020 NSMB Published Erratum (administrative Table S1 upload)
    "41739645": "spastic paraplegia",  # Mohan et al. 2026 (SPG4 C448Y/S245X organoids, GSE316534)
    "42207242": "neurofilament",       # METABALS 2026 (NfL AUC=0.86 vs metabolic/inflammatory panels)
    "42904859": "lipidome",            # 2026 plasma lipidome & adiposity PRS (13 nominal acylcarnitines, 0 FDR)
    "41787388": "amyotrophic",         # 2026 CSF metabolomics MR (Discovery 7 SNPs vs Validation 57 SNPs)
    # UPD-2026-12-16-05: HEALEY A-G platform calibration & post-ALSpire RBP essentiality
    "34115105": "g3bp1",               # Sidibe et al. 2021 Brain (TDP-43 stabilizes G3BP1 mRNA)
    "41559416": "g3bp",                # 2026 G3BP2 MRT-5702 CRBN molecular glue (PDB 9OS2)
    "30728453": "spliceosome",         # Zhang et al. 2019 (human C* spliceosome SYF2 PDB 6ID1)
    # UPD-2026-12-16-06: ANXA11 fibril-subtype specificity & non-inhibitory RBP/chaperone horizon
    "41225259": "annexin a11",         # Ghayal et al. 2025 Acta Neuropathol (FTLD-PLS 95%, FTLD-ALS 20% ANXA11)
    "36651622": "anxa11",              # Marquez et al. 2023 Ann Clin Transl Neurol (ANXA11 p.Asp40Ile OPMD myopathy)
    "41486180": "annexin a11",         # Tarutani et al. 2026 Acta Neuropathol (Type A PLS-TDP ANXA11 co-aggregation)
    "26883171": "d169g",               # Chiang et al. 2016 Sci Rep (PDB 4Y00 TARDBP D169G vs WT 4Y0F)
    "33044808": "n-terminal domain",   # Francois-Moutal et al. 2020 ACS Chem Biol (nTRD22 TDP-43 NTD allosteric modulator)
    # UPD-2026-12-16-07: Sortilin-blockade compartment trap & oral U1 snRNP 5'SS splice-glue ceiling
    "26370502": "prosaposin",          # Zhou et al. 2015 JCB (PSAP-PGRN extracellular uptake via IGF2R/LRP1, not M6PR)
    "40343270": "neuropathy",          # Krach et al. 2025 (branaplam p53/BBC3 iPSC-MN neuropathy)
    "38554107": "splicing",            # Malard et al. 2024 Nat Commun (PDB 8R62/8R63/8CF2 risdiplam/branaplam/ULR)
    "31636429": "splicing",            # Campagne et al. 2019 Nat Chem Biol (PDB 6HMO SMN-C5)
    "39389991": "splice site",         # 2024 Nat Commun (sequential 5'SS recognition and modulation)
}

V21210_ANCHOR_DOI_BACKFILL_PMIDS: dict[str, str] = {
    "30591537": "cb-5083",             # Tang et al. 2019 Mol Pharmacol (VCP D2 selectivity; 0 PDE6 mentions)
    "33931547": "phosphodiesterase-6", # 2021 JPET (CB-5083 reversible PDE6 ocular off-target inhibition)
    "40681694": "peptidomic",          # Muqaku et al. 2025 EMBO Mol Med (PXD062419 native CSF peptidomics)
    "42401536": "splicing",            # Lenkeit et al. 2026 Nat Commun (engineered U1 snRNA reprogramming)
    "42463664": "u1 snrnp",            # 2026 Nat Commun (U1C & Helix H of U1 snRNA)
    "42716044": "ripk1",               # HIMALAYA Phase 2 RIPK1 inhibitor SAR443820 futility
    "42771346": "dnl343",              # HEALEY Regimen G DNL343 JAMA Netw Open 2026
}

V21210_NCTS_TO_SYNC: list[str] = [
    "NCT03491462",  # Net-new: ORARIALS-01 arimoclomol Phase 3 ALS (COMPLETED, N=245, hasResults=True)
    "NCT03666988",  # Net-new: GSK3368715 PRMT1 Phase 1 solid tumors/DLBCL (TERMINATED, N=31, hasResults=True)
    "NCT03945279",  # Net-new: BIIB100 (KPT-350) XPO1 Phase 1 ALS (COMPLETED 2021-06-21, N=49, hasResults=False)
    "NCT05111249",  # Net-new: VIBRANT-HD branaplam Phase 2 HD (TERMINATED, N=26, hasResults=True)
    "NCT04374136",  # Refresh: INFRONT-3 AL001 FTD-GRN (TERMINATED, N=119, hasResults=True)
    "NCT04747431",  # Refresh: PBFT02 FTD-GRN (TERMINATED, N=30)
    "NCT05053035",  # Refresh: AL001 C9orf72-ALS (TERMINATED, N=5, hasResults=True)
]


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.12.10"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    all_pmids = {**V21210_NEW_PMIDS, **V21210_ANCHOR_DOI_BACKFILL_PMIDS}
    keys = [f"PMID:{p}" for p in sorted(all_pmids)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v21210",
        schema_version="2.12.10",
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
    for nct_id in sorted(V21210_NCTS_TO_SYNC):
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
    lock_obj["schema_version"] = "2.12.10"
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
