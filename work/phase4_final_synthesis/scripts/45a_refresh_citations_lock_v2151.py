"""Idempotently refresh schemas/verified_citations_lock.json, ctgov_brief_summaries.json, and
gnomad_v411_portfolio_subnodes_snapshot.json to v2.15.1.

Locks 7 net-new live-NCBI-verified primary citations plus 7 net-new (and 3 refreshed) live-verified
ClinicalTrials.gov records (NCT06411912, NCT02906020, NCT05222906, NCT03523728, NCT04221451,
NCT04963270, NCT03235752; refreshed NCT02469896, NCT05959850, NCT04562831) and refreshes
gnomAD v4.1.1 MANE constraint entries for AR, NR3C1, HDAC6, BTK, IL6ST, ADAM17, IL6R, UGCG, GBA2,
SIRT3, and SIRT1 supporting ExploreALS v2.15.1 (RUN-P4-044, UPD-2026-12-18-01..03, plus targeted
errata/upgrades on UPD-2026-12-14-13 and UPD-2026-12-04-03).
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
GNOMAD_SNAP_FP = ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json"
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2151_lock_refresh_cache.json"

V2151_NEW_PMIDS: dict[str, str] = {
    # UPD-2026-12-14-13 erratum
    "23910461": "prkg1",          # Guo et al. 2013 AJHG (PRKG1 R177Q thoracic aortic aneurysms/dissections)
    # UPD-2026-12-18-01 (Living CSF pan-ND specificity, platform flips & QC firewall)
    "32821252": "vesicle",        # Thompson et al. 2020 Clin Proteomics (CSF EV proteomics preventive quarantine)
    "38467937": "proteomics",     # Rutledge et al. 2024 Acta Neuropathol (CSF vs plasma Olink decoupling)
    "43150395": "proteomics",     # Rathore et al. 2026 Mol Neurodegener (N=1,104 AD CSF TMT + SomaLogic)
    # UPD-2026-12-18-03 (Adjacent safety & trial boundaries: UGCG/GBA2, IL6R/IL6ST, SIRT3/NOPARK)
    "39862880": "satralizumab",   # Habib et al. 2025 Lancet Neurol (LUMINESCE gMG Phase 3)
    "40454347": "sirtuin 3",      # SKLB-11A SIRT3 ACS Cent Sci 2025 (PDB 9KTK)
    "42649293": "ugcg",           # Wu et al. 2026 Nature (primate-specific UGCG Tyr196 cryo-EM 26QI/26QH/26QJ)
}

V2151_NCTS_TO_SYNC: list[str] = [
    # 7 net-new comparators
    "NCT06411912",  # NIDO-361 PIONEER KD (SBMA-only, N=54, OM[0] 1,000x unit error, 0 sALS)
    "NCT02906020",  # MOVES-PD venglustat GBA-PD (Terminated, N=273, hasResults=true)
    "NCT05222906",  # LEAP2MONO venglustat GD3 (Active not recruiting, N=43, hasResults=true)
    "NCT03523728",  # STAGED-PKD venglustat ADPKD (Terminated, N=478, hasResults=true)
    "NCT04221451",  # AMETHIST venglustat late-onset GM2 gangliosidosis (Terminated, N=75, hasResults=true)
    "NCT05206773",  # PERIDOT venglustat Fabry Phase 3 (N=122)
    "NCT04963270",  # LUMINESCE satralizumab gMG (Terminated, N=188)
    "NCT03235752",  # Olamkicept (sgp130Fc) ulcerative colitis (0 CNS trials)
    # 3 refreshed existing ALS records
    "NCT02469896",  # ALS tocilizumab (N=22, Completed, hasResults=true; link EALS-019;EALS-033)
    "NCT05959850",  # AMBALS ambroxol (Unknown, hasResults=false; link EALS-052)
    "NCT04562831",  # NO-ALS NR+pterostilbene (Completed N=394, hasResults=false as of Dec 18, 2026)
]

V2151_GNOMAD_GENES: tuple[str, ...] = (
    "AR",
    "NR3C1",
    "HDAC6",
    "BTK",
    "IL6ST",
    "ADAM17",
    "IL6R",
    "UGCG",
    "GBA2",
    "SIRT3",
    "SIRT1",
)


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.15.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_gnomad_v411_gene(symbol: str) -> dict:
    query = """
    query($sym: String!) {
      gene(gene_symbol: $sym, reference_genome: GRCh38) {
        gene_id
        symbol
        mane_select_transcript {
          ensembl_id
          ensembl_version
        }
        gnomad_constraint {
          oe_lof
          oe_lof_upper
          pli
          obs_lof
          exp_lof
          mis_z
          flags
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"sym": symbol}}).encode("utf-8")
    req = urllib.request.Request(
        "https://gnomad.broadinstitute.org/api",
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "ExploreALS/2.15.1"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    g = (data.get("data") or {}).get("gene")
    assert g and g.get("gnomad_constraint"), f"Missing gnomAD v4.1.1 constraint for {symbol}: {data}"
    ms = g.get("mane_select_transcript") or {}
    c = g["gnomad_constraint"]
    mane_base = str(ms.get("ensembl_id") or "")
    mane_ver = ms.get("ensembl_version")
    mane_sel = f"{mane_base}.{mane_ver}" if mane_base and mane_ver else mane_base
    return {
        "found": True,
        "gene_id": str(g["gene_id"]),
        "symbol": str(g["symbol"]),
        "mane_select": mane_sel,
        "mane_base": mane_base,
        "loeuf": round(float(c["oe_lof_upper"]), 4),
        "oe_lof": round(float(c["oe_lof"]), 4),
        "pli": round(float(c["pli"]), 4) if float(c["pli"]) >= 0.0001 else float(f"{float(c['pli']):.4e}"),
        "obs_lof": int(c["obs_lof"]),
        "exp_lof": round(float(c["exp_lof"]), 2),
        "mis_z": round(float(c["mis_z"]), 3),
        "flags": list(c.get("flags") or []),
    }


def main() -> None:
    CACHE_FP.parent.mkdir(parents=True, exist_ok=True)
    keys = [f"PMID:{p}" for p in sorted(V2151_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2151",
        schema_version="2.15.1",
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
    for pmid, expected_kw in V2151_NEW_PMIDS.items():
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
    nct_details: dict[str, dict] = {}
    for nct_id in sorted(V2151_NCTS_TO_SYNC):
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
        nct_details[nct_id] = {
            "status": entry["overall_status"],
            "enrollment": entry["enrollment"],
            "phases": entry["phases"],
            "has_results": entry["has_results"],
            "title": entry["brief_title"],
        }
        bsum_txt = " ".join(str(desc.get("briefSummary") or "").split())
        if bsum_txt:
            summaries_map[nct_id] = bsum_txt

    lock_obj.pop("last_verified_utc", None)
    lock_obj["schema_version"] = "2.15.1"
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj.pop("generated_utc", None)
    bsum_obj.pop("n_ncts", None)
    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    gn_obj = json.loads(GNOMAD_SNAP_FP.read_text(encoding="utf-8"))
    gn_genes = dict(gn_obj.get("genes") or {})
    added_gn: list[str] = []
    for sym in V2151_GNOMAD_GENES:
        rec = _fetch_gnomad_v411_gene(sym)
        if sym not in gn_genes:
            added_gn.append(sym)
        gn_genes[sym] = rec
    gn_obj["schema_version"] = "2.15.1"
    gn_obj["fetched_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    gn_obj["genes"] = dict(sorted(gn_genes.items()))
    gn_obj["n_genes"] = len(gn_obj["genes"])
    GNOMAD_SNAP_FP.write_text(json.dumps(gn_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        json.dumps(
            {
                **rcpt,
                "schema_version": lock_obj["schema_version"],
                "added_ncts": added_ncts,
                "refreshed_ncts": refreshed_ncts,
                "nct_details": nct_details,
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
                "brief_summaries_total": len(bsum_obj["summaries"]),
                "gnomad_v411_added_genes": added_gn,
                "gnomad_v411_total_genes": gn_obj["n_genes"],
                "gnomad_v411_new_records": {g: gn_obj["genes"][g] for g in V2151_GNOMAD_GENES},
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
