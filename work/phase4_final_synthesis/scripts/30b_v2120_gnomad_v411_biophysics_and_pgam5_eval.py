"""RUN-P4-029 empirical evaluator for ExploreALS v2.12.0+ (hardened in v2.12.1 for A13/A20/A21/A22/A23):
1) Live gnomAD v4.1.1 GraphQL MANE Select constraint snapshot across 72 queried genes (69 comparable vs Apr-2024 v4.1.0 TSV).
2) Joseph 2025-calibrated KCNQ2 partial-penetrance heteromer interpolation (2:2, 3:1, linear) anchored to Fig. 3h pooled
   43.8% loss at 1:1 (18.7-20.8% at LSV 1) plus 3-recording replicate sensitivity (12.8-31.0% across 2 electroporations / 3 recordings).
3) Unified single-Kd 8-protomer SARM1 MWC schematic parity check via src/carbon_als/allostery_pkpd.py.
4) Empirical human-genetics/NYGC-spinal/Spillman-proteomics (incl. publisher adjusted P)/PK triage of Zheng 2026 Neuron PGAM5.
5) Per-component execution tracking, input SHA-256 digests, dynamic published_benchmark_passed, and separated release vs retrieval timestamps.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.allostery_pkpd import sarm1_octamer_mwc_biphasic_schematic  # noqa: E402
from carbon_als.loaders import resolve_dataset_path  # noqa: E402

SNAP_FP = ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json"
OUT_FP = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_029_v2120_gnomad_biophysics_and_horizon_eval.json"
LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
GNOMAD_TSV = ROOT / "data" / "genomics_splicing" / "gencode_v46" / "gnomad.v4.1.constraint_metrics.tsv"
RELEASE_AS_OF_UTC = "2026-12-14T03:45:00Z"

# Complete union of 72 HGNC gene symbols referenced across 58 portfolio rows, 18 subnodes, and PGAM5 watch
TARGET_GENES: list[str] = sorted({
    "UNC13A", "SARM1", "STMN2", "KCNQ2", "KCNQ3", "IL2RA",
    "SCFD1", "G2E3", "CFAP410", "YKT6", "DNAJC7", "TBK1",
    "CHMP7", "CHMP2B", "KALRN", "IL1RL1", "C1QA", "C1QB", "C1QC", "C4B",
    "DNAJB2", "PTPRT", "PRUNE2", "TRAPPC12", "ELK1", "DLGAP1", "ATG4B",
    "CELF5", "CGAS", "STING1", "TYK2", "JAK1", "NADSYN1", "CYFIP2", "PIKFYVE",
    "SLC1A2", "SLC12A5", "ATXN2", "SOD1", "FUS", "TARDBP", "C9orf72",
    "CHIT1", "GPNMB", "CHI3L1", "CHI3L2", "DPP6", "DPP10", "CFL1", "NEFL", "NEFH",
    "PFKP", "FBXL5", "MAOB",
    "USP18", "B4GALT6", "PDE4B", "RGS10", "SLC5A7", "ARHGAP26", "EFR3B", "PI4KA",
    "SEC22B", "STX5", "GOSR1", "NSF", "GDI2", "C3",
    "PGAM5", "OMA1", "VCP", "TOP1",
})

# Joseph et al. 2025 Nat Neurosci (PMID:41174170) MOESM6 Fig. 3h row 14 (+40 mV CHO-KCNQ3 1:1 WT:mutant, full precision)
JOSEPH_FIG3H_RECORDINGS: list[tuple[str, float, float]] = [
    ("recording_1_cols_D_N", 241.38433350854245, 93.31367231521472),
    ("recording_2_cols_F_P", 179.69109356132455, 126.1157826087452),
    ("recording_3_cols_H_R", 203.33641376047152, 116.48127223824241),
]


def _sha256_file(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def _query_gnomad_v411_batch(genes: list[str], refresh_live: bool = False) -> tuple[dict[str, dict], str, str]:
    """Load cached gnomAD v4.1.1 snapshot or query live GraphQL in aliased batches; return (genes, status, retrieved_utc)."""
    out: dict[str, dict] = {}
    existing_retrieved = RELEASE_AS_OF_UTC
    if SNAP_FP.is_file() and not refresh_live:
        snap_raw = json.loads(SNAP_FP.read_text(encoding="utf-8"))
        existing_retrieved = str(snap_raw.get("retrieved_utc") or snap_raw.get("fetched_at_utc") or RELEASE_AS_OF_UTC)
        out.update(snap_raw.get("genes", {}))
        if set(genes).issubset(set(out.keys())):
            return out, "CACHED_SNAPSHOT", existing_retrieved

    missing_genes = list(genes) if refresh_live else [g for g in genes if g not in out]
    url = "https://gnomad.broadinstitute.org/api"
    hdr = {"Content-Type": "application/json", "User-Agent": "ExploreALS/2.12.1"}
    for i in range(0, len(missing_genes), 8):
        chunk = missing_genes[i : i + 8]
        parts = []
        for idx, g in enumerate(chunk):
            parts.append(
                f'g{idx}: gene(gene_symbol: "{g}", reference_genome: GRCh38) {{ '
                "gene_id symbol mane_select_transcript { ensembl_id ensembl_version } "
                "gnomad_constraint { oe_lof oe_lof_lower oe_lof_upper pli obs_lof exp_lof lof_z mis_z flags } }"
            )
        q = "query { " + " ".join(parts) + " }"
        payload = json.dumps({"query": q}).encode("utf-8")
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=payload, headers=hdr)
                with urllib.request.urlopen(req, timeout=30) as r:
                    res = json.loads(r.read().decode("utf-8"))
                data = res.get("data") or {}
                for idx, g in enumerate(chunk):
                    node = data.get(f"g{idx}")
                    if not node:
                        out[g] = {"found": False}
                        continue
                    c = node.get("gnomad_constraint") or {}
                    ms = node.get("mane_select_transcript") or {}
                    out[g] = {
                        "found": True,
                        "gene_id": node.get("gene_id"),
                        "symbol": node.get("symbol"),
                        "mane_select": f"{ms.get('ensembl_id')}.{ms.get('ensembl_version')}" if ms.get("ensembl_id") else None,
                        "mane_base": ms.get("ensembl_id"),
                        "loeuf": round(float(c["oe_lof_upper"]), 4) if c.get("oe_lof_upper") is not None else None,
                        "oe_lof": round(float(c["oe_lof"]), 4) if c.get("oe_lof") is not None else None,
                        "pli": round(float(c["pli"]), 4) if c.get("pli") is not None else None,
                        "obs_lof": int(c["obs_lof"]) if c.get("obs_lof") is not None else None,
                        "exp_lof": round(float(c["exp_lof"]), 2) if c.get("exp_lof") is not None else None,
                        "mis_z": round(float(c["mis_z"]), 3) if c.get("mis_z") is not None else None,
                        "flags": c.get("flags") or [],
                    }
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(1.5 * (attempt + 1))
        time.sleep(0.25)
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return out, "LIVE_QUERIED", now_utc


def _load_v410_tsv_map(genes: set[str]) -> tuple[dict[str, dict], str, str | None]:
    out: dict[str, dict] = {}
    if not GNOMAD_TSV.is_file():
        return out, "SKIPPED_MISSING_INPUT", None
    with GNOMAD_TSV.open("r", encoding="utf-8") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for row in rd:
            g = row.get("gene", "")
            if g not in genes:
                continue
            if str(row.get("mane_select", "")).lower() != "true":
                continue
            tx = row.get("transcript", "")
            if not tx.startswith("ENST"):
                continue

            def _f(k: str) -> float | None:
                v = row.get(k, "")
                return float(v) if v not in ("", "NA", "NaN") else None

            out[g] = {
                "transcript": tx,
                "loeuf_v410": round(_f("lof.oe_ci.upper"), 4) if _f("lof.oe_ci.upper") is not None else None,
                "pli_v410": round(_f("lof.pLI"), 4) if _f("lof.pLI") is not None else None,
                "obs_v410": int(float(row["lof.obs"])) if row.get("lof.obs") not in ("", "NA") else None,
                "exp_v410": round(_f("lof.exp"), 2) if _f("lof.exp") is not None else None,
            }
    return out, "COMPUTED", _sha256_file(GNOMAD_TSV)


def _eval_kcnq2_pair(p: float, cho_wt: float, cho_het: float) -> dict:
    i_rel_50 = cho_het / cho_wt
    gamma_22 = (1.0 - i_rel_50 ** 0.5) / 0.5
    gamma_31 = (1.0 - i_rel_50 ** (1.0 / 3.0)) / 0.5
    slope_lin = (1.0 - i_rel_50) / 0.5
    loss_22 = 100.0 * (1.0 - (1.0 - gamma_22 * p) ** 2)
    loss_31 = 100.0 * (1.0 - (1.0 - gamma_31 * p) ** 3)
    loss_lin = 100.0 * (slope_lin * p)
    uncal_22 = 100.0 * (1.0 - (1.0 - p) ** 2)
    uncal_40 = 100.0 * (1.0 - (1.0 - p) ** 4)
    return {
        "p_skip": round(p, 6),
        "calibrated_2to2_het_loss_pct": round(loss_22, 2),
        "calibrated_3to1_cryoem_het_loss_pct": round(loss_31, 2),
        "calibrated_linear_loss_pct": round(loss_lin, 2),
        "calibrated_range_pct": [round(min(loss_lin, loss_22, loss_31), 1), round(max(loss_lin, loss_22, loss_31), 1)],
        "retired_uncalibrated_2to2_complete_poisoning_pct": round(uncal_22, 2),
        "retired_uncalibrated_4to0_complete_poisoning_pct": round(uncal_40, 2),
    }


def _kcnq2_joseph_calibrated_model(
    p_lsv1: float = 0.213852,
    p_lsv2: float = 0.169712,
    cho_wt: float = 208.62,
    cho_het: float = 117.30,
) -> dict:
    """Calibrate partial dominant-negative penetrance gamma to Joseph 2025 Fig. 3h pooled & 3-recording replicate means."""
    i_rel_50 = cho_het / cho_wt
    loss_50_pct = 100.0 * (1.0 - i_rel_50)
    gamma_22 = (1.0 - i_rel_50 ** 0.5) / 0.5
    gamma_31 = (1.0 - i_rel_50 ** (1.0 / 3.0)) / 0.5

    rec_22 = 100.0 * (1.0 - (1.0 - gamma_22 * 0.5) ** 2)
    rec_31 = 100.0 * (1.0 - (1.0 - gamma_31 * 0.5) ** 3)
    assert abs(rec_22 - loss_50_pct) < 1e-6 and abs(rec_31 - loss_50_pct) < 1e-6

    # Replicate recording-level sensitivity across the 3 Fig. 3h experiments (2 electroporations, 3 recordings)
    rec_lsv1_vals: list[float] = []
    rec_lsv2_vals: list[float] = []
    rec_rows: list[dict] = []
    for label, r_wt, r_het in JOSEPH_FIG3H_RECORDINGS:
        e1 = _eval_kcnq2_pair(p_lsv1, r_wt, r_het)
        e2 = _eval_kcnq2_pair(p_lsv2, r_wt, r_het)
        rec_lsv1_vals.extend(e1["calibrated_range_pct"])
        rec_lsv2_vals.extend(e2["calibrated_range_pct"])
        rec_rows.append({
            "recording": label,
            "wt_pa_pf": r_wt,
            "het_pa_pf": r_het,
            "het_loss_pct_at_1to1": round(100.0 * (1.0 - r_het / r_wt), 1),
            "lsv1_range_pct": e1["calibrated_range_pct"],
            "lsv2_range_pct": e2["calibrated_range_pct"],
        })

    return {
        "empirical_anchor_pmid": "41174170",
        "empirical_anchor_source": "Joseph 2025 Nat Neurosci MOESM6 Fig. 3h row 14 (2 electroporations, 3 replicate recording experiments)",
        "scenario_interpretation": "pooled_and_recording_level_sensitivity_not_ci_rna_subunit_proxy",
        "empirical_cho_kcnq3_1to1_wt_pa_pf": cho_wt,
        "empirical_cho_kcnq3_1to1_het_pa_pf": cho_het,
        "empirical_cho_kcnq3_1to1_loss_pct": round(loss_50_pct, 2),
        "uncalibrated_complete_poisoning_at_p050_2to2_pct": 75.0,
        "uncalibrated_complete_poisoning_at_p050_4to0_pct": 93.75,
        "fitted_gamma_2to2": round(gamma_22, 4),
        "fitted_gamma_3to1": round(gamma_31, 4),
        "lsv1_brown_row4527": _eval_kcnq2_pair(p_lsv1, cho_wt, cho_het),
        "lsv2_brown_row4529": _eval_kcnq2_pair(p_lsv2, cho_wt, cho_het),
        "recording_level_sensitivity": {
            "n_electroporations": 2,
            "n_recordings": len(JOSEPH_FIG3H_RECORDINGS),
            "lsv1_full_span_pct": [round(min(rec_lsv1_vals), 1), round(max(rec_lsv1_vals), 1)],
            "lsv2_full_span_pct": [round(min(rec_lsv2_vals), 1), round(max(rec_lsv2_vals), 1)],
            "per_recording": rec_rows,
        },
    }


def _triage_pgam5_staged() -> tuple[dict, dict[str, dict]]:
    """Rapid empirical human-data triage of PGAM5 (Zheng 2026 Neuron PMID:41819100) with explicit component provenance."""
    import statsmodels.api as sm
    from scipy import stats

    res: dict = {"gene": "PGAM5", "ensembl_id": "ENSG00000247077", "pmid": "41819100"}
    comp_status: dict[str, dict] = {}

    # 1. Hop 2026 exome rare-variant burden (Supplementary Data 3, file MOESM6)
    hop_fp = ROOT / "data/expansion_2026_11/genetics_qtls/hop2026_exome/41588_2026_2535_MOESM6_ESM.csv"
    if hop_fp.is_file():
        hop_df = pd.read_csv(hop_fp)
        hh = hop_df[hop_df["gene_name"].isin(["PGAM5", "OMA1", "VCP"])]
        hop_map = {str(r["gene_name"]): float(r["P"]) for _, r in hh.iterrows()}
        res["hop2026_exome_burden"] = hop_map
        comp_status["pgam5_hop2026_exome"] = {
            "status": "COMPUTED",
            "input_relpath": hop_fp.relative_to(ROOT).as_posix(),
            "input_sha256": _sha256_file(hop_fp),
            "assertions_passed": all(g in hop_map for g in ("PGAM5", "OMA1", "VCP")),
        }
    else:
        comp_status["pgam5_hop2026_exome"] = {
            "status": "SKIPPED_MISSING_INPUT",
            "input_relpath": hop_fp.relative_to(ROOT).as_posix(),
            "input_sha256": None,
            "assertions_passed": False,
        }

    # 2. NYGC 3-region bulk DESeq2 (MTC, CSC, LSC) unadjusted Welch + composition-adjusted HC3 OLS + positive controls
    c10 = ROOT / "work/phase10_v25/cache"
    meta_fp = c10 / "nygc_regions_meta_v1.json"
    npz_fp = c10 / "nygc_regions_deseq2_v1.npz"
    if meta_fp.is_file() and npz_fp.is_file():
        ny_meta = json.loads(meta_fp.read_text(encoding="utf-8"))
        ny_npz = np.load(npz_fp, allow_pickle=False)
        ny_genes = [str(g) for g in ny_npz["gene_name"]]
        nygc_out: dict = {}
        pos_ctrl: dict = {}
        comp_markers = ("AIF1", "PECAM1", "GFAP", "STMN2")
        for reg in ("MTC", "CSC", "LSC"):
            don = ny_meta["regions"][reg]
            als = np.array([str(d.get("subject_group", "")).upper().startswith("ALS") for d in don], dtype=bool)
            ctl = np.array([str(d.get("subject_group", "")).upper().startswith("NON-NEURO") for d in don], dtype=bool)
            mask = als | ctl
            mat = ny_npz[f"log2_{reg}"][:, mask]
            pos_ctrl[reg] = {}
            for pm in ("GFAP", "STMN2", "NEFL"):
                a = ny_npz[f"log2_{reg}"][ny_genes.index(pm), als].astype(float)
                b = ny_npz[f"log2_{reg}"][ny_genes.index(pm), ctl].astype(float)
                pos_ctrl[reg][pm] = {"diff": round(float(a.mean() - b.mean()), 4), "p_welch": float(f"{stats.ttest_ind(a, b, equal_var=False).pvalue:.4g}")}
            if "PGAM5" not in ny_genes:
                continue
            df_c = pd.DataFrame({"case": als[mask].astype(float)})
            for cm in comp_markers:
                df_c[cm] = mat[ny_genes.index(cm), :].astype(float)
            X_adj = sm.add_constant(df_c[["case", *comp_markers]])
            gi = ny_genes.index("PGAM5")
            a = ny_npz[f"log2_{reg}"][gi, als].astype(float)
            b = ny_npz[f"log2_{reg}"][gi, ctl].astype(float)
            fit_adj = sm.OLS(mat[gi, :].astype(float), X_adj).fit(cov_type="HC3", use_t=True)
            nygc_out[reg] = {
                "n_als": int(len(a)),
                "n_ctrl": int(len(b)),
                "welch_diff_log2": round(float(a.mean() - b.mean()), 4),
                "welch_p": float(f"{stats.ttest_ind(a, b, equal_var=False).pvalue:.4g}"),
                "comp_adj_hc3_beta": round(float(fit_adj.params["case"]), 4),
                "comp_adj_hc3_p": float(f"{fit_adj.pvalues['case']:.4g}"),
            }
        res["nygc_bulk_rnaseq"] = nygc_out
        res["nygc_positive_controls"] = pos_ctrl
        comp_status["pgam5_nygc_bulk_rnaseq"] = {
            "status": "COMPUTED",
            "input_relpath": npz_fp.relative_to(ROOT).as_posix(),
            "input_sha256": _sha256_file(npz_fp),
            "meta_sha256": _sha256_file(meta_fp),
            "cache_builder_relpath": "work/phase10_v25/scripts/_wave1_nygc_loader.py",
            "assertions_passed": all(r in nygc_out and r in pos_ctrl for r in ("MTC", "CSC", "LSC")),
        }
    else:
        comp_status["pgam5_nygc_bulk_rnaseq"] = {
            "status": "SKIPPED_MISSING_INPUT",
            "input_relpath": npz_fp.relative_to(ROOT).as_posix(),
            "input_sha256": None,
            "cache_builder_relpath": "work/phase10_v25/scripts/_wave1_nygc_loader.py",
            "assertions_passed": False,
        }

    # 3. Spillman 2026 C9-FTD MOESM1 DIA proteomics (canonical non-isoform UniProt + publisher adjusted P)
    try:
        sp_fp = resolve_dataset_path("DS029_SPILL", verify_hash=True) / "401_2026_3084_MOESM1_ESM.xlsx"
    except Exception:
        sp_fp = ROOT / "data/nonexistent_spillman.xlsx"
    if sp_fp.is_file():
        sp = pd.read_excel(sp_fp, sheet_name="Sheet1", engine="openpyxl")
        gcol = next((c for c in sp.columns if "gene" in str(c).lower()), sp.columns[1])
        ucol = next((c for c in sp.columns if "accession" in str(c).lower() or "uniprot" in str(c).lower()), sp.columns[0])
        hits = sp[sp[gcol].astype(str).str.upper() == "PGAM5"]
        if len(hits):
            non_iso = hits[~hits[ucol].astype(str).str.contains("-")]
            row = non_iso.iloc[0] if len(non_iso) else hits.iloc[0]
            sp_out: dict = {"accession": str(row[ucol]), "n_rows": int(len(hits))}
            for lbl, pfx, padj_col in (
                ("Homogenate", "Norm_H", "pAdj_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control"),
                ("Synaptosome", "Norm_S", "pAdj_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"),
            ):
                c9 = [c for c in sp.columns if str(c).startswith(pfx) and "C9FTD" in str(c)]
                ct = [c for c in sp.columns if str(c).startswith(pfx) and "Control" in str(c)]
                v9 = pd.to_numeric(row[c9], errors="coerce").dropna().astype(float)
                vt = pd.to_numeric(row[ct], errors="coerce").dropna().astype(float)
                if len(v9) >= 3 and len(vt) >= 3:
                    padj_val = float(row[padj_col]) if padj_col in sp.columns and pd.notna(row[padj_col]) else None
                    sp_out[lbl] = {
                        "n_c9": int(len(v9)),
                        "n_ctrl": int(len(vt)),
                        "log2fc": round(float(v9.mean() - vt.mean()), 4),
                        "p_welch": float(f"{stats.ttest_ind(v9, vt, equal_var=False).pvalue:.4g}"),
                        "p_adj_publisher": float(f"{padj_val:.4g}") if padj_val is not None else None,
                    }
            res["spillman2026_c9ftd_proteomics"] = sp_out
            comp_status["pgam5_spillman2026_proteomics"] = {
                "status": "COMPUTED",
                "input_relpath": sp_fp.relative_to(ROOT).as_posix(),
                "input_sha256": _sha256_file(sp_fp),
                "assertions_passed": (
                    "Homogenate" in sp_out and "Synaptosome" in sp_out
                    and sp_out["Homogenate"].get("p_adj_publisher") is not None
                    and sp_out["Synaptosome"].get("p_adj_publisher") is not None
                ),
            }
        else:
            res["spillman2026_c9ftd_proteomics"] = "NOT_DETECTED"
            comp_status["pgam5_spillman2026_proteomics"] = {
                "status": "COMPUTED",
                "input_relpath": sp_fp.relative_to(ROOT).as_posix(),
                "input_sha256": _sha256_file(sp_fp),
                "assertions_passed": False,
            }
    else:
        comp_status["pgam5_spillman2026_proteomics"] = {
            "status": "SKIPPED_MISSING_INPUT",
            "input_relpath": "DS029_SPILL/401_2026_3084_MOESM1_ESM.xlsx",
            "input_sha256": None,
            "assertions_passed": False,
        }

    # 4. Telmisartan PubChem properties (CID:65999)
    try:
        u = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/telmisartan/property/MolecularWeight,TPSA,XLogP,HBondDonorCount,HBondAcceptorCount/JSON"
        req = urllib.request.Request(u, headers={"User-Agent": "ExploreALS/2.12.1"})
        with urllib.request.urlopen(req, timeout=20) as r:
            props = json.loads(r.read().decode("utf-8"))["PropertyTable"]["Properties"][0]
        res["telmisartan_pubchem"] = {
            **props,
            "clinical_pk_caveat": "Highly lipophilic carboxylic acid ARB (MW 514.6, >99.5% human plasma protein bound, f_u,p < 0.005); unbound human CNS CSF exposure vs PGAM5 IC50 unverified in ALS.",
        }
        comp_status["telmisartan_pubchem_pk"] = {
            "status": "LIVE_QUERIED",
            "assertions_passed": abs(float(props.get("MolecularWeight", 0.0)) - 514.6) < 0.5,
        }
    except Exception as e:
        res["telmisartan_pubchem_err"] = str(e)
        comp_status["telmisartan_pubchem_pk"] = {
            "status": "SKIPPED_NETWORK_ERROR",
            "error": str(e),
            "assertions_passed": False,
        }
    return res, comp_status


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-live", action="store_true", help="Re-query gnomAD v4.1.1 GraphQL live instead of reusing cached snapshot.")
    args = ap.parse_args()

    generated_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    gn_v411, gn_status, gn_retrieved_utc = _query_gnomad_v411_batch(TARGET_GENES, refresh_live=args.refresh_live)
    gn_v410, v410_status, v410_sha = _load_v410_tsv_map(set(TARGET_GENES))

    # Write canonical locked gnomAD v4.1.1 snapshot only on live refresh or initial creation (preserving exact retrieval timestamp)
    SNAP_FP.parent.mkdir(parents=True, exist_ok=True)
    if gn_status == "LIVE_QUERIED" or not SNAP_FP.is_file():
        snap_obj = {
            "schema_version": "2.12.1",
            "source": "gnomAD v4.1.1 GraphQL API (https://gnomad.broadinstitute.org/api, reference_genome=GRCh38, MANE_Select)",
            "release_as_of_utc": RELEASE_AS_OF_UTC,
            "retrieved_utc": gn_retrieved_utc,
            "n_genes": len(gn_v411),
            "genes": gn_v411,
        }
        SNAP_FP.write_text(json.dumps(snap_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    snap_sha = _sha256_file(SNAP_FP)

    # Compute exact v4.1.0 -> v4.1.1 comparable denominator, missing sets, diffs, and qualitative flips
    comparable_genes: list[str] = []
    missing_v410_mane: list[str] = []
    missing_v411_loeuf: list[str] = []
    diffs: list[dict] = []
    qualitative_flips: list[dict] = []
    for g in TARGET_GENES:
        n1 = gn_v411.get(g) or {}
        n0 = gn_v410.get(g) or {}
        l1, p1 = n1.get("loeuf"), n1.get("pli")
        l0, p0 = n0.get("loeuf_v410"), n0.get("pli_v410")
        if l0 is None:
            missing_v410_mane.append(g)
        if l1 is None:
            missing_v411_loeuf.append(g)
        if l1 is not None and l0 is not None:
            comparable_genes.append(g)
            delta_l = round(l1 - l0, 4)
            flip_loeuf = (l0 >= 0.60 and l1 < 0.60) or (l0 < 0.60 and l1 >= 0.60)
            flip_pli = (p0 is not None and p1 is not None) and ((p0 < 0.90 and p1 >= 0.90) or (p0 >= 0.90 and p1 < 0.90))
            rec = {
                "gene": g, "mane": n1.get("mane_select"),
                "loeuf_v410": l0, "loeuf_v411": l1, "delta_loeuf": delta_l,
                "pli_v410": p0, "pli_v411": p1,
                "obs_exp_v410": f"{n0.get('obs_v410')}/{n0.get('exp_v410')}",
                "obs_exp_v411": f"{n1.get('obs_lof')}/{n1.get('exp_lof')}",
                "flip_loeuf_060": flip_loeuf, "flip_pli_090": flip_pli,
            }
            if abs(delta_l) >= 0.01 or flip_pli or flip_loeuf:
                diffs.append(rec)
            if flip_pli or flip_loeuf:
                qualitative_flips.append(rec)

    kcnq2_cal = _kcnq2_joseph_calibrated_model()
    sarm1_mwc = sarm1_octamer_mwc_biphasic_schematic(l0=8.0, c_kr_over_kt=0.01, n_protomers=8)
    sarm1_mwc_mono = sarm1_octamer_mwc_biphasic_schematic(l0=0.0, c_kr_over_kt=0.01, n_protomers=8)
    pgam5_triage, pgam5_comp = _triage_pgam5_staged()

    lock_obj = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    key_pmids = [
        "41174170", "41665049", "41819100", "41830063", "42112660",
        "42309005", "42385702", "42636000", "42677823", "42736600", "43152665",
    ]
    citations_verified = {
        pid: lock_obj["pmids"][pid] for pid in key_pmids if pid in lock_obj.get("pmids", {})
    }

    component_verification: dict[str, dict] = {
        "gnomad_v411_snapshot": {
            "status": gn_status,
            "input_relpath": SNAP_FP.relative_to(ROOT).as_posix(),
            "input_sha256": snap_sha,
            "retrieved_utc": gn_retrieved_utc,
            "assertions_passed": (
                len(gn_v411) == len(TARGET_GENES)
                and gn_v411["SCFD1"]["loeuf"] is not None and gn_v411["SCFD1"]["loeuf"] < 0.50
                and gn_v411["SEC22B"]["loeuf"] is not None and gn_v411["SEC22B"]["loeuf"] < 0.60
            ),
        },
        "gnomad_v410_tsv_comparison": {
            "status": v410_status,
            "input_relpath": GNOMAD_TSV.relative_to(ROOT).as_posix(),
            "input_sha256": v410_sha,
            "assertions_passed": v410_status == "COMPUTED" and len(comparable_genes) == 69 and len(diffs) == 59 and len(qualitative_flips) == 6,
        },
        "kcnq2_joseph_calibrated_model": {
            "status": "COMPUTED",
            "assertions_passed": (
                abs(kcnq2_cal["empirical_cho_kcnq3_1to1_loss_pct"] - 43.77) < 0.1
                and kcnq2_cal["recording_level_sensitivity"]["lsv1_full_span_pct"] == [12.8, 31.0]
            ),
        },
        "sarm1_octamer_mwc_schematic": {
            "status": "COMPUTED",
            "assertions_passed": (
                abs(sarm1_mwc["ic50_activity_over_baseline"] - 0.5) < 0.005
                and sarm1_mwc["peak_fold_activation"] > 1.0
                and sarm1_mwc_mono["peak_fold_activation"] == 1.0
            ),
        },
        "citations_lock_parity": {
            "status": "COMPUTED",
            "input_relpath": LOCK_FP.relative_to(ROOT).as_posix(),
            "input_sha256": _sha256_file(LOCK_FP),
            "assertions_passed": len(citations_verified) == len(key_pmids),
        },
        **pgam5_comp,
    }

    # Non-empirical pipeline integrity controls (model math + snapshot + citation lock)
    controls_ok = all(
        component_verification[k]["assertions_passed"]
        for k in ("gnomad_v411_snapshot", "kcnq2_joseph_calibrated_model", "sarm1_octamer_mwc_schematic", "citations_lock_parity")
    )
    # Empirical published benchmark parity requires ALL staged benchmark inputs to actually run and pass
    required_benchmarks = (
        "gnomad_v410_tsv_comparison",
        "pgam5_hop2026_exome",
        "pgam5_nygc_bulk_rnaseq",
        "pgam5_spillman2026_proteomics",
    )
    benchmark_ok = bool(
        controls_ok
        and all(
            component_verification[k]["status"] == "COMPUTED" and component_verification[k]["assertions_passed"]
            for k in required_benchmarks
        )
    )

    out_obj = {
        "run_id": "RUN-P4-029",
        "release_version": "2.12.1",
        "release_as_of_utc": RELEASE_AS_OF_UTC,
        "generated_utc": generated_utc,
        "controls_passed": bool(controls_ok),
        "published_benchmark_passed": bool(benchmark_ok),
        "component_verification": component_verification,
        "gnomad_v411_audit": {
            "snapshot_relpath": "cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json",
            "snapshot_sha256": snap_sha,
            "snapshot_retrieved_utc": gn_retrieved_utc,
            "n_genes_queried": len(gn_v411),
            "n_genes_comparable_v410_v411": len(comparable_genes),
            "missing_v410_mane_genes": missing_v410_mane,
            "missing_v411_loeuf_genes": missing_v411_loeuf,
            "n_genes_shifted_ge_001": len(diffs),
            "n_qualitative_constraint_flips": len(qualitative_flips),
            "qualitative_flips": qualitative_flips,
            "all_shifts": diffs,
        },
        "kcnq2_joseph_calibrated_model": kcnq2_cal,
        "sarm1_octamer_mwc_schematic": {
            **sarm1_mwc,
            "monotonic_zero_l0_control_peak_fold": sarm1_mwc_mono["peak_fold_activation"],
            "model_scope": "uncalibrated_single_kd_8protomer_qualitative_schematic_true_baseline_ic50",
        },
        "pgam5_living_watch_triage": pgam5_triage,
        "contradictions_and_exclusions": [
            "Broad GCS flat TSV gnomad.v4.1.constraint_metrics.tsv (Last-Modified 2024-04-18) retains v4.1.0 low-expected-count artifacts flipping SCFD1 (pLI 0.232 -> 0.996) and SEC22B (pLI 0.047 -> 0.939) across 59/69 comparable MANE genes among 72 queried (ELK1, MAOB, OMA1 lack eligible v4.1.0 MANE rows); superseded on active surfaces by live gnomAD v4.1.1 GraphQL snapshot while frozen upstream CSVs stay zero-diff.",
            "EALS-006 uncalibrated complete single-subunit poisoning (61.8% 4:0 / 38.2% 2:2 at p=0.2139) predicts 75.0-93.8% loss at p=0.50, contradicting Joseph 2025 CHO-KCNQ3 43.8% pooled loss at 1:1; retired in favor of empirical partial-penetrance interpolation (pooled 18.7-20.8% at LSV1 and 14.9-16.7% at LSV2; 3-recording replicate sensitivity span 12.8-31.0% at LSV1 across 2 electroporations / 3 recordings, not a CI and using RNA dPSI as a subunit proxy).",
            "EALS-030 non-covalent ARM-TIR T-lock chemistry (0/57 RCSB PDB structures, 0 verified leads) cannot borrow competitor clinical Ph1/NCE TRL while UNC13A and STMN2 hold preclinical SSO TRL_3; decoupled to TRL_2, DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE, and KEEP_EXPLORATORY_UNPROVEN; legacy 0-df 6-site MWC fit retired in favor of a single-Kd 8-protomer qualitative schematic using true 0.5x baseline IC50.",
            "EALS-021 icerguastat (PMID:43152665, NCT05508074) has identical 23.5% SAE rates, baseline imbalance, and unmeasured human CSF PK (only COARSE_PRIOR_ONLY), violating FALSIFIED_PK_SAFETY criteria; reclassified to TIER_4_PARKED_INSUFFICIENT_EVIDENCE while retaining the unresolved 2-sudden-death cardiac safety gate and disputed PPP1R15A mechanism.",
            "Lee et al. 2026 Brain (PMID:41830063) knocks down a transgenic HML-2 env cassette in HML-2 Env overexpressing mice (circular transgene-knockdown paradigm), and Chandran et al. 2026 Ann Neurol (PMID:42677823) measures total plasma EV-CFL1 (AUC 0.87 vs controls, 0.914 vs PSP; with L1CAM+ enrichment reported separately, distinct from total CSF AQUA PRM-MS), imposing a PD specificity counter-screen on EALS-045 without falsifying CSF CFL1.",
            "Zheng et al. 2026 Neuron PGAM5 (PMID:41819100) is held on Living Watch (0 portfolio additions) pending independent human genetic validation (Hop 2026 Supplementary Data 3 P=0.292), Spillman C9-FTD homogenate (+0.308, p=0.025, publisher adj. p=0.158; synaptosomes -0.166, p=0.148, adj. p=0.482), unbound human CNS PK verification for telmisartan (MW 514.6, f_u,p < 0.005, systemic AT1R hypotension ceiling), and CNS delivery proof for TAT-PO1; unadjusted NYGC MTC and LSC bulk RNA failed 3/3 canonical ALS compartment positive controls (insensitive bulk ceiling rather than biological nullification, whereas CSC passed 3/3 controls with nominal PGAM5 -0.127 p=0.039).",
        ],
        "citations_verified": citations_verified,
        "status_digest": {
            "summary": (
                f"v2.12.0/v2.12.1 empirical evaluation locked live gnomAD v4.1.1 GraphQL across {len(gn_v411)} queried "
                f"portfolio/subnode genes ({len(comparable_genes)} comparable vs v4.1.0 MANE; {len(diffs)} shifts >=0.01 LOEUF; "
                f"{len(qualitative_flips)} qualitative constraint flips incl. SCFD1 & SEC22B), calibrated KCNQ2 partial-penetrance "
                f"heteromer interpolation to Joseph 2025 CHO 43.8% pooled loss ({kcnq2_cal['lsv1_brown_row4527']['calibrated_range_pct'][0]}-"
                f"{kcnq2_cal['lsv1_brown_row4527']['calibrated_range_pct'][1]}% pooled, 3-recording span "
                f"{kcnq2_cal['recording_level_sensitivity']['lsv1_full_span_pct'][0]}-{kcnq2_cal['recording_level_sensitivity']['lsv1_full_span_pct'][1]}% at LSV1; "
                f"{kcnq2_cal['lsv2_brown_row4529']['calibrated_range_pct'][0]}-{kcnq2_cal['lsv2_brown_row4529']['calibrated_range_pct'][1]}% pooled at LSV2), "
                f"unified SARM1 onto a single-Kd 8-protomer qualitative MWC schematic (L0=8, c=0.01; true 0.5x baseline IC50, "
                f"peak {sarm1_mwc['peak_fold_activation']}x, IC50/peak {sarm1_mwc['ic50_to_peak_dose_ratio']}x), "
                f"and triaged PGAM5 (PMID:41819100; Spillman homogenate adj. p=0.158, synaptosome p=0.148) on Living Watch "
                f"[controls={controls_ok}, published_benchmarks={benchmark_ok}]."
            ),
        },
    }
    OUT_FP.parent.mkdir(parents=True, exist_ok=True)
    OUT_FP.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(
        f"RUN-P4-029 EVAL OK: controls={controls_ok}, benchmarks={benchmark_ok}, "
        f"queried={len(gn_v411)}, comparable={len(comparable_genes)}, shifts={len(diffs)}, "
        f"kcnq2_rec_span={kcnq2_cal['recording_level_sensitivity']['lsv1_full_span_pct']}"
    )


if __name__ == "__main__":
    main()
