"""Idempotently refresh schemas/verified_citations_lock.json, ctgov_brief_summaries.json, and
gnomad_v411_portfolio_subnodes_snapshot.json to v2.14.0.

Locks 26 net-new live-NCBI-verified primary citations plus 6 net-new live-verified ClinicalTrials.gov
records (NCT00068913, NCT00690118, NCT00954642, NCT04903509, NCT05021991, NCT05122650) and refreshes
gnomAD v4.1.1 MANE constraint entries for ACTL6B, ACTL6A, and INSR supporting ExploreALS v2.14.0
Option-2 additions EALS-060 (L08, ACTL6B) and EALS-061 (L09, INSR) and Option-1 Living Research Log
entries (UPD-2026-12-17-01..04; RUN-P4-042).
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
CACHE_FP = ROOT / "work" / "phase4_final_synthesis" / "cache" / "v2140_lock_refresh_cache.json"

V2140_NEW_PMIDS: dict[str, str] = {
    # EALS-060 (L08, ACTL6B) & UPD-2026-12-17-01
    "31031012": "actl6b",            # Bell et al. 2019 AJHG (recessive DEE76 LoF + dominant-negative IDDCA missense)
    "41657245": "bcl7b",             # Sun et al. 2026 NAR (PDB 9UXC 2.74 A cryo-EM human SWI/SNF BCL7B-ARP with ACTL6A)
    # EALS-061 (L09, INSR) & UPD-2026-12-17-02
    "38521788": "insulin receptor",  # An et al. 2024 Nat Commun (PDB 8VJB 3.60 A cryo-EM human INSR-A + 4 IGF-2 chains)
    # UPD-2026-12-17-03: Orbital excitability, trophic & IGF2 LCM unmasking
    "31815672": "slo1",              # Tao & MacKinnon 2019 eLife (PDB 6V22 cryo-EM human KCNMA1/Slo1+KCNMB4 beta4 crown)
    "38514618": "kv3",               # Chi et al. 2024 Nat Commun (PDB 8QUD cryo-EM human Kv3.1/KCNC1 + AUT5)
    "40653481": "kv3",               # Marabita et al. 2025 Acta Neuropathol Commun (Kv3 agonist in ALS mouse model)
    "27180807": "igf-2",             # Allodi et al. 2016 Sci Rep (IGF-2 oculomotor IHC + SOD1 rescue)
    "26220792": "ins-igf2",          # Wernersson et al. 2015 BMC Genomics (INS-IGF2 fusion readthrough artifacts)
    "27387371": "smart-seq2",        # Nichterwitz et al. 2016 Nat Commun (GSE93939 human OMN vs SC LCM-seq)
    "32820007": "lcm-seq",           # Nichterwitz et al. 2020 PNAS (GSE115130 ALS OMN vs SC LCM-seq)
    # UPD-2026-12-17-04: EXP_0a Track B firewalls & CSF biomarkers
    "17417650": "sema3a",            # Ieda et al. 2007 Nat Med (SEMA3A cardiac arrhythmia)
    "24963029": "sema3a",            # Boczek et al. 2014 Circ Res (SEMA3A Kv4.3 Ito / Brugada)
    "22522930": "semaphorin 3a",     # Hayashi et al. 2012 Nature (SEMA3A osteoprotection / bone loss)
    "19906865": "semaphorin3a",      # Reidy et al. 2009 Development (SEMA3A podocyte glomerular dosage)
    "24633809": "mnrp1685a",         # Weekes et al. 2014 (indirect anti-NRP1 VEGF-domain MNRP1685A + bevacizumab 54% proteinuria; NCT00954642)
    "16677822": "semaphorin 3a",     # De Winter et al. 2006 Mol Cell Neurosci (SEMA3A terminal Schwann cells)
    "24918638": "semaphorin 3a",     # Venkova et al. 2014 J Neuropathol Exp Neurol (SEMA3A-NRP1 SOD1-G93A)
    "16476929": "dichloroacetate",   # Kaufmann et al. 2006 Neurology (DCA MELAS toxic neuropathy; NCT00068913)
    "32873593": "dichloroacetate",   # Squirewell et al. 2020 DMD (DCA GSTZ1 suicide inhibition)
    "25773295": "exome",             # Steinberg et al. 2015 Sci Rep (CACNA1H rare ALS LoF)
    "27331657": "cacna1h",           # Rzhepetskyy et al. 2016 Mol Brain (CACNA1H Cav3.2 ALS LoF)
    "39373311": "bi 1820237",        # Beetz et al. 2025 DOM (NPY2R agonist Phase 1; NCT04903509; 39% GI/nausea)
    "40619099": "bi 1820237",        # Augustin et al. 2025 Mol Metab (BI 1820237 preclinical synergy)
    "22715372": "pioglitazone",      # Dupuis et al. 2012 Lancet Neurol (pioglitazone ALS futility; NCT00690118)
    "38782015": "arimoclomol",       # Benatar et al. 2024 Lancet Neurol (ORARIALS-01 arimoclomol futility; NCT03491462)
    "27379008": "histocompatibility",# Nardo et al. 2016 Front Cell Neurosci (MHC-I / B2M motor neuron biology)
}

V2140_NCTS_TO_SYNC: list[str] = [
    "NCT00068913",  # DCA in MELAS Syndrome (Phase 2, N=35; toxic peripheral neuropathy)
    "NCT00690118",  # Pioglitazone in ALS (Phase 2, N=219; TERMINATED for futility; PPARGC1A benchmark)
    "NCT00954642",  # MNRP1685A + bevacizumab (Phase 1, N=24; 54% proteinuria; NRP1/SEMA3A safety)
    "NCT04903509",  # BI 1820237 NPY2R agonist (Phase 1, N=95; 39% GI/nausea/vomiting AEs)
    "NCT05021991",  # PRAX-944 (ulixacaltamide) Cav3 blocker in Essential Tremor (Phase 2, N=133)
    "NCT05122650",  # JZP385 (suvecaltamide) Cav3 blocker in Essential Tremor (Phase 2, N=420; missed primary)
]

V2140_GNOMAD_GENES: tuple[str, ...] = ("ACTL6B", "ACTL6A", "INSR")


def _fetch_ctgov_raw(nct_id: str) -> dict:
    url = f"https://clinicaltrials.gov/api/v2/studies/{nct_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "ExploreALS/2.14.0"})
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
        headers={"Content-Type": "application/json", "User-Agent": "ExploreALS/2.14.0"},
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
    keys = [f"PMID:{p}" for p in sorted(V2140_NEW_PMIDS)]
    rcpt = upsert_verified_citations_lock(
        LOCK_FP,
        keys,
        verified_via="ncbi_efetch_v2140",
        schema_version="2.14.0",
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
    for pmid, expected_kw in V2140_NEW_PMIDS.items():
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
    for nct_id in sorted(V2140_NCTS_TO_SYNC):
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
    lock_obj["schema_version"] = "2.14.0"
    lock_obj["ncts"] = dict(sorted(ncts_map.items()))
    LOCK_FP.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    bsum_obj.pop("generated_utc", None)
    bsum_obj.pop("n_ncts", None)
    bsum_obj["summaries"] = dict(sorted(summaries_map.items()))
    bsum_obj["n_trials"] = len(bsum_obj["summaries"])
    bsum_obj["fetched_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    BSUM_FP.write_text(json.dumps(bsum_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    # Refresh gnomAD v4.1.1 snapshot cleanly for ACTL6B, ACTL6A, and INSR
    gn_obj = json.loads(GNOMAD_SNAP_FP.read_text(encoding="utf-8"))
    gn_genes = dict(gn_obj.get("genes") or {})
    added_gn: list[str] = []
    for sym in V2140_GNOMAD_GENES:
        rec = _fetch_gnomad_v411_gene(sym)
        if sym not in gn_genes:
            added_gn.append(sym)
        gn_genes[sym] = rec
    gn_obj["schema_version"] = "2.14.0"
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
                "total_pmids": len(lock_obj.get("pmids", {})),
                "total_dois": len(lock_obj.get("dois", {})),
                "total_ncts": len(lock_obj.get("ncts", {})),
                "brief_summaries_total": len(bsum_obj["summaries"]),
                "gnomad_v411_added_genes": added_gn,
                "gnomad_v411_total_genes": gn_obj["n_genes"],
                "gnomad_v411_new_records": {g: gn_obj["genes"][g] for g in V2140_GNOMAD_GENES},
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
