"""ExploreALS v2.10.1 (RUN-P4-023): Independent verification of the December 2026 external scientific review
claims, donor-level extensions (Spillman 2026 PXD083082 8-protein presynaptic normalization;
Trautwig 2025 CSF ALB BCSFB dilution with finite-df HC3 use_t=True), exact primary-data
se_or_ci95 uncertainty backfill (AUD-B4), and public export of the frozen v1.4 53-candidate
calibration benchmark (AUD-B3).

Zero frozen historical ledgers are modified by this script.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
from typing import Any

import numpy as np
import openpyxl
import pandas as pd
from scipy import optimize, stats
from scipy.stats.contingency import odds_ratio
import statsmodels.api as sm
import xlrd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT / "work" / "phase7_post_v21" / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "work" / "phase7_post_v21" / "scripts"))
from carbon_als.loaders import load_edinburgh_pseudobulk
from _cp4_wave3_utils import deseq2_non_mt_log2_norm
REG_DIR = ROOT / "registries"
OUT_DIR = ROOT / "work" / "phase4_final_synthesis" / "outputs"
SCHEMA_DIR = ROOT / "schemas"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _welch_ci95(a: np.ndarray, b: np.ndarray) -> dict[str, float]:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    a = a[np.isfinite(a)]
    b = b[np.isfinite(b)]
    na, nb = len(a), len(b)
    ma, mb = float(np.mean(a)), float(np.mean(b))
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    diff = ma - mb
    se = math.sqrt(va / na + vb / nb)
    df = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    tcrit = float(stats.t.ppf(0.975, df))
    t_stat, p_val = stats.ttest_ind(a, b, equal_var=False)
    return {
        "n_a": na,
        "n_b": nb,
        "diff": diff,
        "se": se,
        "df": float(df),
        "ci_lo": diff - tcrit * se,
        "ci_hi": diff + tcrit * se,
        "p_welch": float(p_val),
    }


def _paired_ci95(vals: np.ndarray) -> dict[str, float]:
    vals = np.asarray(vals, dtype=float)
    vals = vals[np.isfinite(vals)]
    n = len(vals)
    mean = float(np.mean(vals))
    sd = float(np.std(vals, ddof=1))
    se = sd / math.sqrt(n)
    tcrit = float(stats.t.ppf(0.975, n - 1))
    t_stat, p_val = stats.ttest_1samp(vals, 0.0)
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "se": se,
        "ci_lo": mean - tcrit * se,
        "ci_hi": mean + tcrit * se,
        "t_stat": float(t_stat),
        "p_val": float(p_val),
    }


def _exact_or_ci95(a: int, b: int, c: int, d: int) -> dict[str, float]:
    ct = [[a, b], [c, d]]
    orr, pval = stats.fisher_exact(ct)
    ci = odds_ratio(ct).confidence_interval()
    p1 = a / (a + b)
    p2 = c / (c + d)
    return {
        "a": a, "b": b, "c": c, "d": d,
        "frac_1": p1, "frac_2": p2,
        "detection_ratio": (p1 / p2) if p2 > 0 else float("inf"),
        "diff_pp": 100.0 * (p1 - p2),
        "or": float(orr),
        "ci_lo": float(ci.low),
        "ci_hi": float(ci.high),
        "p_fisher": float(pval),
    }


def run_brown_moesm6_check() -> dict[str, Any]:
    fp = ROOT / "data/genomics_splicing/tdp43_cryptic_sources/Brown2022_41586_2022_4436_MOESM6_ESM.xls"
    wb = xlrd.open_workbook(str(fp))
    ws = wb.sheet_by_index(0)
    regions: dict[str, Any] = {}
    for i in range(2, ws.nrows):
        diag, reg, rep_p, miss1, hit1, hit2, miss2 = ws.row_values(i)
        if diag != "ALS-TDP":
            continue
        res = _exact_or_ci95(int(hit1), int(miss1), int(hit2), int(miss2))
        assert abs(res["p_fisher"] - float(rep_p)) < 1e-6, f"Brown MOESM6 p mismatch on {reg}"
        regions[str(reg)] = res
    assert set(regions.keys()) == {
        "Cervical Spinal Cord", "Frontal Cortex", "Lumbar Spinal Cord", "Motor Cortex", "Temporal Cortex"
    }
    return {
        "source_relpath": fp.relative_to(ROOT).as_posix(),
        "source_sha256": _sha256_file(fp),
        "als_tdp_regions": regions,
    }


def run_spillman_presynaptic_check() -> dict[str, Any]:
    fp_m1 = ROOT / "data/proteomics/spillman2026_d029_d030/401_2026_3084_MOESM1_ESM.xlsx"
    fp_raw = ROOT / "data/proteomics/spillman2026_d029_d030/172_0005_02A_FRCTXonly_Report_IMSSR_ProteinQuant_Pivot.tsv"
    comparators = ["SYP", "SYN1", "SNAP25", "VAMP2", "STX1A", "STX1B", "SV2A", "SYT1"]
    targets = ["UNC13A", "SYT7", "STMN2", "KALRN", "RAP1GAP", "UNC13B", "RIMS1", "BSN", "PCLO", "DLG4", "NPTX2", "NPTX1", "NPTXR", "C1QA", "C1QB", "C1QC"]

    # Author-normalized MOESM1 (Synaptosome + Homogenate)
    df_m1 = pd.read_excel(fp_m1, sheet_name="Sheet1", engine="openpyxl")
    m1_res: dict[str, Any] = {}
    for frac_key, tag in [("Synaptosome_P2", "Norm_S"), ("Homogenate_H0", "Norm_H")]:
        c9_cols = [c for c in df_m1.columns if str(c).startswith(tag) and "C9FTD" in str(c)]
        ct_cols = [c for c in df_m1.columns if str(c).startswith(tag) and "Control" in str(c)]
        assert len(c9_cols) == 10 and len(ct_cols) == 10, f"Unexpected MOESM1 counts for {frac_key}: {len(c9_cols)} vs {len(ct_cols)}"
        if not c9_cols or not ct_cols:
            continue
        vec_map: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        for g in comparators + targets:
            m = df_m1["Gene"].fillna("").astype(str).apply(lambda s: g in [x.strip() for x in s.split(";")])
            if m.sum() >= 1:
                row = df_m1[m].iloc[0]
                vc = pd.to_numeric(row[c9_cols], errors="coerce").to_numpy(dtype=float)
                vt = pd.to_numeric(row[ct_cols], errors="coerce").to_numpy(dtype=float)
                # Author MOESM1 values are already log2-normalized (~6-18)
                vec_map[g] = (vc, vt)
        panel_c9 = np.nanmedian(np.vstack([vec_map[g][0] for g in comparators if g in vec_map]), axis=0)
        panel_ct = np.nanmedian(np.vstack([vec_map[g][1] for g in comparators if g in vec_map]), axis=0)
        syp_c9, syp_ct = vec_map["SYP"]
        per_gene: dict[str, Any] = {}
        for g in comparators + targets:
            if g not in vec_map:
                continue
            vc, vt = vec_map[g]
            if np.isfinite(vc).sum() < 2 or np.isfinite(vt).sum() < 2:
                continue
            per_gene[g] = {
                "is_panel8_comparator": g in comparators,
                "author_norm": _welch_ci95(vc, vt),
                "panel8_norm": _welch_ci95(vc - panel_c9, vt - panel_ct),
                "syp_norm": _welch_ci95(vc - syp_c9, vt - syp_ct) if g != "SYP" else {"diff": 0.0},
            }
        m1_res[frac_key] = {
            "n_c9": len(c9_cols),
            "n_ctrl": len(ct_cols),
            "panel8_median_welch": _welch_ci95(panel_c9, panel_ct),
            "genes": per_gene,
        }

    # Raw FRCTXonly Pivot check (confirming log2(target) - panel8 cancels additive loading shift)
    df_raw = pd.read_csv(fp_raw, sep="\t")
    raw_res: dict[str, Any] = {}
    for frac_key, tag in [("Synaptosome_P2", "_Synapt_"), ("Homogenate_H0", "_Homogenate_")]:
        c9_cols = [c for c in df_raw.columns if tag in c and "C9FTD" in c]
        ct_cols = [c for c in df_raw.columns if tag in c and "Control" in c]
        vec_map = {}
        for g in comparators + ["UNC13A", "STMN2", "UNC13B", "NPTX2", "NPTX1", "NPTXR", "DLG4", "STX1A", "STX1B", "BSN"]:
            m = df_raw["PG.Genes"].fillna("").astype(str).apply(lambda s: g in [x.strip() for x in s.split(";")])
            if m.sum() >= 1:
                row = df_raw[m].iloc[0]
                vc = np.log2(pd.to_numeric(row[c9_cols], errors="coerce").replace(0, np.nan).to_numpy(dtype=float))
                vt = np.log2(pd.to_numeric(row[ct_cols], errors="coerce").replace(0, np.nan).to_numpy(dtype=float))
                vec_map[g] = (vc, vt)
        panel_c9 = np.nanmedian(np.vstack([vec_map[g][0] for g in comparators if g in vec_map]), axis=0)
        panel_ct = np.nanmedian(np.vstack([vec_map[g][1] for g in comparators if g in vec_map]), axis=0)
        per_gene = {}
        for g in ["UNC13A", "STMN2", "UNC13B", "NPTX2", "NPTX1", "NPTXR", "DLG4", "STX1A", "STX1B", "BSN"]:
            if g not in vec_map:
                continue
            vc, vt = vec_map[g]
            if np.isfinite(vc).sum() < 2 or np.isfinite(vt).sum() < 2:
                continue
            per_gene[g] = {
                "raw_log2": _welch_ci95(vc, vt),
                "panel8_norm": _welch_ci95(vc - panel_c9, vt - panel_ct),
            }
        raw_res[frac_key] = {
            "n_c9": len(c9_cols),
            "n_ctrl": len(ct_cols),
            "panel8_median_welch": _welch_ci95(panel_c9, panel_ct),
            "genes": per_gene,
        }

    return {
        "source_moesm1_relpath": fp_m1.relative_to(ROOT).as_posix(),
        "source_moesm1_sha256": _sha256_file(fp_m1),
        "source_raw_pivot_relpath": fp_raw.relative_to(ROOT).as_posix(),
        "source_raw_pivot_sha256": _sha256_file(fp_raw),
        "panel8_comparators": comparators,
        "author_normalized_moesm1": m1_res,
        "raw_frctx_pivot_panel8": raw_res,
    }


def _load_trautwig_dia() -> pd.DataFrame:
    fp = ROOT / "data/proteomics/trautwig2025_d045/13024_2025_838_MOESM1_ESM.xlsx"
    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
    t_meta = wb["2-Cohort-Exp Characteristics"].iter_rows(min_row=2, values_only=True)
    hm = list(next(t_meta))
    hm[0] = "channel"
    df = pd.DataFrame(t_meta, columns=hm)
    df.index = df.channel.str.replace(r"\.2$", "", regex=True).str.replace(r"\.(\d+)$", r"-\1", regex=True)
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    t_raw = wb["5-DIA Raw Data"].iter_rows(min_row=2, values_only=True)
    hr = list(next(t_raw))
    wanted = {
        "C1QA", "C1QB", "C1QC", "C3", "C4B", "NPTX2", "NPTX1", "NPTXR", "VGF",
        "SNAP25", "NEFL", "NEFH", "ALB", "CHIT1", "CHI3L1", "CHI3L2", "GPNMB",
        "GDI2", "TF", "FTL", "CFL1", "HBB", "CA1", "PRDX2", "GFAP", "SPP1",
        "CAPG", "S100A4", "APOB", "SERPINA3", "LGALS3BP", "CD14", "MIF",
        "DPP6", "DPP10",
    }
    for row in t_raw:
        g = str(row[0]).split("|")[0].strip()
        if g in wanted and g not in df.columns:
            df[g] = pd.to_numeric(pd.Series(row[1:], index=hr[1:]).reindex(df.index), errors="coerce")
    wb.close()
    df["C1q"] = df[["C1QA", "C1QB", "C1QC"]].mean(axis=1, skipna=False)
    df["case"] = (df["SymptomStatus"] != "Control").astype(int)
    return df


def _fit_hc3_ols(df: pd.DataFrame, y: str, x: str, adj: list[str]) -> dict[str, Any]:
    u = df[[y, x] + adj].dropna().copy()
    cat_cols = [c for c in adj if c in ("TissueBank", "Batch", "Sex", "SymptomStatus")]
    cov = pd.get_dummies(u[adj], columns=cat_cols, drop_first=True, dtype=float)
    cov = sm.add_constant(cov, has_constant="add")
    sel: list[str] = []
    for c in cov.columns:
        if np.linalg.matrix_rank(cov[sel + [c]]) > len(sel):
            sel.append(c)
    cov = cov[sel]
    X = pd.concat([u[[x]], cov], axis=1).astype(float)
    fit = sm.OLS(u[y], X).fit()
    rt = fit.get_robustcov_results(cov_type="HC3", use_t=True)
    rz = fit.get_robustcov_results(cov_type="HC3", use_t=False)
    ci_t = rt.conf_int()[0]
    ci_z = rz.conf_int()[0]
    r_part = float(stats.pearsonr(sm.OLS(u[y], cov).fit().resid, sm.OLS(u[x], cov).fit().resid).statistic)
    return {
        "n": int(len(u)),
        "df_resid": int(fit.df_resid),
        "beta": float(rt.params[0]),
        "se_hc3": float(rt.bse[0]),
        "ci95_t": [float(ci_t[0]), float(ci_t[1])],
        "p_hc3_t": float(rt.pvalues[0]),
        "ci95_z": [float(ci_z[0]), float(ci_z[1])],
        "p_hc3_z": float(rz.pvalues[0]),
        "partial_r": r_part,
    }


def run_trautwig_nptx2_c1q_alb_check(df: pd.DataFrame) -> dict[str, Any]:
    fp = ROOT / "data/proteomics/trautwig2025_d045/13024_2025_838_MOESM1_ESM.xlsx"
    z = df[df["SymptomStatus"].isin(["sALS", "Control"])].copy()
    c9 = df[df["SymptomStatus"] == "C9orf72"].copy()
    sod1 = df[df["SymptomStatus"] == "SOD1"].copy()
    all_als = df[df["SymptomStatus"].isin(["sALS", "C9orf72", "SOD1"])].copy()
    base = ["Age", "Sex", "TissueBank"]

    # ALB compositional correlations
    alb_corrs: dict[str, Any] = {}
    for grp, sub in [("Control", z[z["case"] == 0]), ("sALS", z[z["case"] == 1]), ("C9orf72", c9)]:
        alb_corrs[grp] = {}
        for a, b in [("C1q", "ALB"), ("NPTX2", "ALB"), ("NPTX1", "ALB"), ("NPTXR", "ALB"), ("C1q", "NPTX2"), ("C1q", "NPTX1")]:
            u = sub[[a, b]].dropna()
            r, p = stats.pearsonr(u[a], u[b])
            alb_corrs[grp][f"{a}_vs_{b}"] = {"n": int(len(u)), "pearson_r": float(r), "p": float(p)}

    z_int = z.copy()
    z_int["interaction"] = z_int["case"] * (z_int["C1q"] - z_int["C1q"].mean())
    zc = df[df["SymptomStatus"].isin(["C9orf72", "Control"])].copy()
    zc["is_c9"] = (zc["SymptomStatus"] == "C9orf72").astype(int)
    zc["interaction"] = zc["is_c9"] * (zc["C1q"] - zc["C1q"].mean())
    zcs = df[df["SymptomStatus"].isin(["C9orf72", "sALS"])].copy()
    zcs["is_c9"] = (zcs["SymptomStatus"] == "C9orf72").astype(int)
    zcs["interaction"] = zcs["is_c9"] * (zcs["C1q"] - zcs["C1q"].mean())

    models = {
        "sALS_vs_HC_NPTX2_base": _fit_hc3_ols(z, "NPTX2", "case", base),
        "sALS_vs_HC_C1q_base": _fit_hc3_ols(z, "C1q", "case", base),
        "sALS_NPTX2_on_C1q_base": _fit_hc3_ols(z[z["case"] == 1], "NPTX2", "C1q", base),
        "sALS_NPTX2_on_C1q_plus_ALB": _fit_hc3_ols(z[z["case"] == 1], "NPTX2", "C1q", base + ["ALB"]),
        "sALS_NPTX2_on_C1q_plus_NPTX1_NPTXR": _fit_hc3_ols(z[z["case"] == 1], "NPTX2", "C1q", base + ["NPTX1", "NPTXR"]),
        "HC_NPTX2_on_C1q_base": _fit_hc3_ols(z[z["case"] == 0], "NPTX2", "C1q", base),
        "HC_NPTX2_on_C1q_plus_ALB": _fit_hc3_ols(z[z["case"] == 0], "NPTX2", "C1q", base + ["ALB"]),
        "sALS_vs_HC_interaction_base": _fit_hc3_ols(z_int, "NPTX2", "interaction", base + ["case", "C1q"]),
        "sALS_vs_HC_interaction_plus_ALB": _fit_hc3_ols(z_int, "NPTX2", "interaction", base + ["case", "C1q", "ALB"]),
        "C9orf72_NPTX2_on_C1q_base": _fit_hc3_ols(c9, "NPTX2", "C1q", base),
        "C9orf72_NPTX2_on_C1q_plus_ALB": _fit_hc3_ols(c9, "NPTX2", "C1q", base + ["ALB"]),
        "C9orf72_NPTX2_on_C1q_plus_NPTX1_NPTXR": _fit_hc3_ols(c9, "NPTX2", "C1q", base + ["NPTX1", "NPTXR"]),
        "C9orf72_vs_HC_interaction_base": _fit_hc3_ols(zc, "NPTX2", "interaction", base + ["is_c9", "C1q"]),
        "C9orf72_vs_HC_interaction_plus_ALB": _fit_hc3_ols(zc, "NPTX2", "interaction", base + ["is_c9", "C1q", "ALB"]),
        "C9orf72_vs_sALS_interaction_plus_ALB": _fit_hc3_ols(zcs, "NPTX2", "interaction", base + ["is_c9", "C1q", "ALB"]),
        "SOD1_NPTX2_on_C1q_plus_ALB": _fit_hc3_ols(sod1, "NPTX2", "C1q", base + ["ALB"]),
    }

    # Positive control compartment check: CHIT1, CHI3L1, and GPNMB strongly separate sALS vs HC in CSF DIA
    # (tryptic DIA NEFL is co-reported transparently as an assay-sensitivity ceiling vs clinical immunoassay)
    pos_ctrl = {
        "CHIT1_sALS_vs_HC": _fit_hc3_ols(z, "CHIT1", "case", base),
        "CHI3L1_sALS_vs_HC": _fit_hc3_ols(z, "CHI3L1", "case", base),
        "GPNMB_sALS_vs_HC": _fit_hc3_ols(z, "GPNMB", "case", base),
        "NEFL_sALS_vs_HC_tryptic_ceiling": _fit_hc3_ols(z, "NEFL", "case", base),
    }

    # NEFL vs NEFH DIA correlation across n=77 symptomatic ALS
    ff = all_als[["NEFH", "NEFL"]].dropna()
    r_nf, p_nf = stats.pearsonr(ff["NEFH"], ff["NEFL"])

    return {
        "source_relpath": fp.relative_to(ROOT).as_posix(),
        "source_sha256": _sha256_file(fp),
        "alb_compositional_correlations": alb_corrs,
        "hc3_finite_df_models": models,
        "compartment_positive_controls": pos_ctrl,
        "symptomatic_als_nefh_vs_nefl_dia": {"n": int(len(ff)), "pearson_r": float(r_nf), "p": float(p_nf)},
    }


def build_exact_se_ci_backfill(
    brown_res: dict[str, Any],
    traut_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute exact, point-estimate-verified se_or_ci95 intervals for primary frequentist contrasts."""
    smc = list(csv.DictReader((REG_DIR / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig")))
    ev_led = {r["evidence_id"]: r for r in csv.DictReader((REG_DIR / "evidence_ledger.csv").open(encoding="utf-8-sig"))}
    ev_p3b = {r["evidence_id"]: r for r in csv.DictReader((REG_DIR / "phase3b_denovo_evidence.csv").open(encoding="utf-8-sig"))}
    ev_all = {**ev_led, **ev_p3b}

    backfill: dict[str, dict[str, Any]] = {}

    def _ci_from_beta_t_p(beta: float, t_stat: float, p_val: float, df_fixed: float | None = None) -> tuple[float, float, float, float]:
        se = abs(beta / t_stat)
        if df_fixed is not None:
            p_chk = float(2.0 * stats.t.sf(abs(t_stat), df_fixed))
            assert abs(p_chk - p_val) / max(p_val, 1e-12) < 0.05, f"t/p/df mismatch: {t_stat}, {p_val}, {df_fixed} -> {p_chk}"
            df_use = float(df_fixed)
        else:
            df_use = float(optimize.brentq(lambda d: 2.0 * stats.t.sf(abs(t_stat), d) - p_val, 1.0, 10000.0))
        tc = float(stats.t.ppf(0.975, df_use))
        return se, df_use, beta - tc * se, beta + tc * se

    def _ci_from_beta_p_df(beta: float, p_val: float, df_fixed: float) -> tuple[float, float, float]:
        t_abs = float(stats.t.isf(p_val / 2.0, df_fixed))
        se = abs(beta) / t_abs
        tc = float(stats.t.ppf(0.975, df_fixed))
        return se, beta - tc * se, beta + tc * se

    def _ci_from_beta_p_z(beta: float, p_val: float) -> tuple[float, float, float]:
        z_abs = float(stats.norm.isf(p_val / 2.0))
        se = abs(beta) / z_abs
        return se, beta - 1.959964 * se, beta + 1.959964 * se

    def _rec(eid: str, ci_str: str, source_method: str, verified_est: float | None = None) -> None:
        assert re.match(r"^(?:SE|95%\s*CI|CI95)\b", ci_str), f"Invalid se_or_ci95 format for {eid}: {ci_str}"
        assert ci_str.count("(") == ci_str.count(")") and ci_str.count("[") == ci_str.count("]")
        # Strict point-estimate containment assertion whenever finite CI bounds and point estimate are present
        if verified_est is not None and math.isfinite(verified_est):
            m_ci = re.search(r"95%\s*CI\s*\[\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\s*\]", ci_str)
            if m_ci:
                lo_v, hi_v = float(m_ci.group(1)), float(m_ci.group(2))
                assert lo_v <= verified_est + 0.002 and verified_est <= hi_v + 0.002, (
                    f"Point-estimate containment failed for {eid}: {verified_est} not in [{lo_v}, {hi_v}]"
                )
        backfill[eid] = {
            "se_or_ci95": ci_str,
            "method": source_method,
            "verified_point_estimate": verified_est,
        }

    # 1. EV-B1-002: Brown 2022 MOESM6 Motor Cortex exact conditional OR 95% CI
    mc = brown_res["als_tdp_regions"]["Motor Cortex"]
    assert abs(mc["or"] - 3.8937) < 1e-3
    _rec(
        "EV-B1-002",
        f"95% CI [{mc['ci_lo']:.2f}, {mc['ci_hi']:.2f}] (exact OR; detection ratio {mc['detection_ratio']:.2f}x)",
        "Brown2022_MOESM6_exact_conditional_OR",
        round(mc["or"], 4),
    )

    # 2. Bye 2025 Table 12 paired donor-line survival days (41593_2025_2118_MOESM3_ESM.xlsx)
    bye_fp = ROOT / "data/pharmacology_structures/bye2025/41593_2025_2118_MOESM3_ESM.xlsx"
    wb_bye = openpyxl.load_workbook(bye_fp, read_only=True, data_only=True)
    t12 = list(wb_bye["Table 12"].iter_rows(values_only=True))
    wb_bye.close()
    # Find header row containing 'Active Ingredient'
    hdr_idx = next(i for i, r in enumerate(t12) if any(str(x).strip() == "Active Ingredient" for x in r if x is not None))
    hdr_bye = [str(x).strip() if x is not None else "" for x in t12[hdr_idx]]
    sals_idxs = [j for j, h in enumerate(hdr_bye) if h.upper().startswith("SALS")]
    dmso_rows = [r for r in t12[hdr_idx + 1 :] if r and r[0] and str(r[0]).strip().upper() == "DMSO"]
    assert len(dmso_rows) == 1, f"Expected 1 DMSO row in Bye 2025 Table 12, got {len(dmso_rows)}"
    dmso_vec = np.array([float(dmso_rows[0][j]) if dmso_rows[0][j] is not None else np.nan for j in sals_idxs], dtype=float)
    bye_by_drug: dict[str, dict[str, float]] = {}
    for r in t12[hdr_idx + 1 :]:
        if not r or not r[0] or str(r[0]).strip().upper() == "DMSO":
            continue
        dname = str(r[0]).strip().lower()
        v = np.array([
            float(r[j]) if (j < len(r) and r[j] is not None and str(r[j]).strip() not in ("", "NA", "nan")) else np.nan
            for j in sals_idxs
        ], dtype=float)
        diff = v - dmso_vec
        diff = diff[np.isfinite(diff)]
        if len(diff) >= 10:
            bye_by_drug[dname] = _paired_ci95(diff)

    # Exact 22 evidence rows already carrying se_or_ci95 prior to v2.10.1 (ensures 100% idempotency on re-runs)
    pre_v2101_populated = {
        "EV-B1-003", "EV-B1-007", "EV-B1-012", "EV-B1-016", "EV-B2-001", "EV-B2-004",
        "EV-B3-020", "EV-B4-004", "EV-B4-014", "EV-B5-002", "EV-B5-006", "EV-B5-020",
        "EV-B5-024", "EV-B6-046", "EV-B6-047", "EV-B6-049", "EV-P4-009", "EV-LIV-005",
        "EV-LIV-007", "EV-LIV-009", "EV-LIV-011", "EV-LIV-012",
    }

    # Map Bye 2025 evidence rows by matching exact mean within 0.002 days!
    bye_smc = [
        r for r in smc
        if r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE"
        and r["evidence_id"] not in pre_v2101_populated
        and "41593_2025_2118_MOESM3_ESM.xlsx" in r["anchor_relpath"]
        and r["statistical_unit"] == "paired_ipsc_donor_line"
    ]
    for r in bye_smc:
        eid = r["evidence_id"]
        if eid == "EV-B4-006":
            continue
        m_num = re.search(r"([+-]?\d+\.\d+)\s*(?:days|d\b)", r["effect_estimate"])
        if not m_num:
            continue
        est_val = float(m_num.group(1))
        n_exp = int(r["n_unique_donors_or_participants"]) if r["n_unique_donors_or_participants"].isdigit() else None
        blob_low = (r["exact_contrast"] + " " + r["effect_estimate"] + " " + ev_all.get(eid, {}).get("notes", "")).lower()
        # Find unique drug match by exact mean (+ n match if available), disambiguating by drug name if multiple drugs tie within 0.002d
        cands = [
            (dn, st) for dn, st in bye_by_drug.items()
            if abs(st["mean"] - est_val) < 0.002 and (n_exp is None or st["n"] == n_exp)
        ]
        if len(cands) > 1:
            named = [(dn, st) for dn, st in cands if dn in blob_low]
            if len(named) == 1:
                cands = named
        if len(cands) == 1:
            dn, st = cands[0]
            _rec(
                eid,
                f"SE={st['se']:.4f}; 95% CI [{st['ci_lo']:+.3f}, {st['ci_hi']:+.3f}] days (paired n={st['n']})",
                f"Bye2025_Table12_paired_t ({dn})",
                round(st["mean"], 4),
            )

    # 3. Trautwig 2025 CSF DIA sALS vs Control Welch SE & 95% CI
    z_tr = traut_df[traut_df["SymptomStatus"].isin(["sALS", "Control"])].copy()
    em_tr = z_tr[z_tr["TissueBank"] == "Emory"].copy()
    traut_genes = [c for c in z_tr.columns if c in {
        "C1QA", "C1QB", "C1QC", "C3", "C4B", "NPTX2", "NPTX1", "NPTXR", "VGF",
        "SNAP25", "NEFL", "NEFH", "ALB", "CHIT1", "CHI3L1", "CHI3L2", "GPNMB",
        "GDI2", "TF", "FTL", "CFL1", "CAPG", "S100A4", "APOB", "SERPINA3",
        "LGALS3BP", "CD14", "MIF", "GFAP", "SPP1", "DPP6", "DPP10",
    }]
    traut_welch_all: dict[str, dict[str, float]] = {}
    traut_welch_em: dict[str, dict[str, float]] = {}
    for g in traut_genes:
        a = z_tr.loc[z_tr["case"] == 1, g].dropna().to_numpy(dtype=float)
        b = z_tr.loc[z_tr["case"] == 0, g].dropna().to_numpy(dtype=float)
        if len(a) >= 5 and len(b) >= 5:
            traut_welch_all[g] = _welch_ci95(a, b)
        ae = em_tr.loc[em_tr["case"] == 1, g].dropna().to_numpy(dtype=float)
        be = em_tr.loc[em_tr["case"] == 0, g].dropna().to_numpy(dtype=float)
        if len(ae) >= 5 and len(be) >= 5:
            traut_welch_em[g] = _welch_ci95(ae, be)

    traut_smc = [
        r for r in smc
        if r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE"
        and r["evidence_id"] not in pre_v2101_populated
        and "13024_2025_838_MOESM1_ESM.xlsx" in r["anchor_relpath"]
    ]
    for r in traut_smc:
        eid = r["evidence_id"]
        if eid in {"EV-B3-005", "EV-P2-T3-001", "EV-P2-T3-004"}:
            continue
        m_num = re.search(r"=\s*([+-]?\d+\.\d+)", r["effect_estimate"])
        if not m_num:
            continue
        est_val = float(m_num.group(1))
        pool = traut_welch_em if "single-center emory" in r["exact_contrast"].lower() else traut_welch_all
        # Require gene symbol mention in contrast/effect or unique numerical match
        cands = []
        blob = (r["exact_contrast"] + " " + r["effect_estimate"] + " " + ev_all.get(eid, {}).get("notes", "")).upper()
        for g, st in pool.items():
            if abs(st["diff"] - est_val) < 0.004 and g in blob:
                cands.append((g, st))
        if len(cands) == 1:
            g, st = cands[0]
            scope = "Emory Welch" if pool is traut_welch_em else "4-center Welch"
            _rec(
                eid,
                f"SE={st['se']:.4f}; 95% CI [{st['ci_lo']:+.3f}, {st['ci_hi']:+.3f}] ({scope}, n={st['n_a']}+{st['n_b']})",
                f"Trautwig2025_DIA_{scope.replace(' ', '_')} ({g})",
                round(st["diff"], 4),
            )

    # EV-P2-T3-004: Trautwig DIA NEFL vs NEFH r=0.278 (n=77) -> Fisher z exact 95% CI
    all_als = traut_df[traut_df["SymptomStatus"].isin(["sALS", "C9orf72", "SOD1"])][["NEFH", "NEFL"]].dropna()
    r_nf = float(stats.pearsonr(all_als["NEFH"], all_als["NEFL"]).statistic)
    z_nf = math.atanh(r_nf)
    se_z = 1.0 / math.sqrt(len(all_als) - 3)
    ci_nf = (math.tanh(z_nf - 1.959964 * se_z), math.tanh(z_nf + 1.959964 * se_z))
    _rec(
        "EV-P2-T3-004",
        f"95% CI [{ci_nf[0]:+.3f}, {ci_nf[1]:+.3f}] (Fisher-z Pearson r, n={len(all_als)})",
        "Trautwig2025_DIA_NEFH_NEFL_FisherZ",
        round(r_nf, 4),
    )

    # EV-P3B-029: Emory CFL1 contamination-adjusted OLS (Age+Sex+HBB+CA1+PRDX2)
    cfl_ols = _fit_hc3_ols(em_tr, "CFL1", "case", ["Age", "Sex", "HBB", "CA1", "PRDX2"])
    if abs(cfl_ols["beta"] - 0.3392) < 0.01:
        _rec(
            "EV-P3B-029",
            f"SE={cfl_ols['se_hc3']:.4f}; 95% CI [{cfl_ols['ci95_t'][0]:+.3f}, {cfl_ols['ci95_t'][1]:+.3f}] (HC3 OLS, n={cfl_ols['n']})",
            "Trautwig2025_Emory_CFL1_deconfounded_HC3_OLS",
            round(cfl_ols["beta"], 4),
        )

    # 4. Spillman 2026 author-normalized MOESM1 Welch SE & 95% CI + Fisher 2x2 exact OR CI
    sp_m1 = pd.read_excel(ROOT / "data/proteomics/spillman2026_d029_d030/401_2026_3084_MOESM1_ESM.xlsx", sheet_name="Sheet1", engine="openpyxl")
    syn_c9 = [c for c in sp_m1.columns if str(c).startswith("Norm_S") and "C9FTD" in str(c)]
    syn_ct = [c for c in sp_m1.columns if str(c).startswith("Norm_S") and "Control" in str(c)]
    hom_c9 = [c for c in sp_m1.columns if str(c).startswith("Norm_H") and "C9FTD" in str(c)]
    hom_ct = [c for c in sp_m1.columns if str(c).startswith("Norm_H") and "Control" in str(c)]
    assert len(syn_c9) == 10 and len(syn_ct) == 10 and len(hom_c9) == 10 and len(hom_ct) == 10
    sp_smc = [
        r for r in smc
        if r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE"
        and r["evidence_id"] not in pre_v2101_populated
        and "spillman2026" in r["anchor_relpath"]
    ]
    for r in sp_smc:
        eid = r["evidence_id"]
        if eid == "EV-B1-004":
            # 6/10 C9-FTD vs 0/10 Control (exact conditional lower 95% OR bound)
            c_or = _exact_or_ci95(6, 4, 0, 10)
            _rec(
                eid,
                f"95% CI [{c_or['ci_lo']:.2f}, Inf] (exact conditional OR, 6/10 vs 0/10)",
                "Spillman2026_MOESM5_UNC13A_CE_exact_OR",
                None,
            )
            continue
        m_num = re.search(r"([+-]?\d+\.\d+)", r["effect_estimate"])
        if not m_num:
            continue
        est_val = float(m_num.group(1))
        is_hom = "homogenate" in r["exact_contrast"].lower() and "synaptosome" not in r["exact_contrast"].lower()
        c9_cols, ct_cols = (hom_c9, hom_ct) if is_hom else (syn_c9, syn_ct)
        frac_lbl = "Homogenate Welch" if is_hom else "Synaptosome P2 Welch"
        # Match gene from contrast/notes
        blob = (r["exact_contrast"] + " " + r["effect_estimate"] + " " + ev_all.get(eid, {}).get("notes", "")).upper()
        matched = []
        for idx, row in sp_m1.iterrows():
            genes = [g.strip().upper() for g in str(row["Gene"]).split(";") if g.strip()]
            if not any(re.search(rf"\b{re.escape(g)}\b", blob) for g in genes):
                continue
            vc = pd.to_numeric(row[c9_cols], errors="coerce").dropna().to_numpy(dtype=float)
            vt = pd.to_numeric(row[ct_cols], errors="coerce").dropna().to_numpy(dtype=float)
            if len(vc) < 3 or len(vt) < 3:
                continue
            st = _welch_ci95(vc, vt)
            if abs(st["diff"] - est_val) < 0.005:
                matched.append((genes[0], st))
        if len(matched) == 1:
            g, st = matched[0]
            _rec(
                eid,
                f"SE={st['se']:.4f}; 95% CI [{st['ci_lo']:+.3f}, {st['ci_hi']:+.3f}] ({frac_lbl}, n={st['n_a']}+{st['n_b']})",
                f"Spillman2026_MOESM1_{frac_lbl.replace(' ', '_')} ({g})",
                round(st["diff"], 4),
            )

    # Explicit Spillman 2026 MOESM1/MOESM3/MOESM5/FRCTX-pivot exact rows missed by generic contrast-text matching
    # EV-B6-011: MOESM1 Synaptosome DNAJB2 (-0.3818, p=0.008134, n=10+10)
    m_dnajb2 = sp_m1[sp_m1["Gene"].fillna("").astype(str).apply(lambda s: "DNAJB2" in [x.strip().upper() for x in s.split(";")])].iloc[0]
    st_dnajb2 = _welch_ci95(
        pd.to_numeric(m_dnajb2[syn_c9], errors="coerce").dropna().to_numpy(dtype=float),
        pd.to_numeric(m_dnajb2[syn_ct], errors="coerce").dropna().to_numpy(dtype=float),
    )
    assert abs(st_dnajb2["diff"] - (-0.3818)) < 0.002
    _rec(
        "EV-B6-011",
        f"SE={st_dnajb2['se']:.4f}; 95% CI [{st_dnajb2['ci_lo']:+.3f}, {st_dnajb2['ci_hi']:+.3f}] (Synaptosome P2 Welch, n={st_dnajb2['n_a']}+{st_dnajb2['n_b']})",
        "Spillman2026_MOESM1_Synaptosome_P2_Welch (DNAJB2)",
        round(st_dnajb2["diff"], 4),
    )

    # EV-B6-044 (SARM1 HOxC9FTD vs HOxCTRL) & EV-P2-T4-003 (CHMP2B PxC9FTD vs HOxC9FTD) from Spillman MOESM3 iPSC
    sp_m3 = pd.read_excel(ROOT / "data/proteomics/spillman2026_d029_d030/401_2026_3084_MOESM3_ESM.xlsx", sheet_name="Sheet1", engine="openpyxl")
    ho_c9 = [c for c in sp_m3.columns if str(c).startswith("Norm_S") and "HOxC9FTD" in str(c)]
    ho_ct = [c for c in sp_m3.columns if str(c).startswith("Norm_S") and "HOxCTRL" in str(c)]
    px_c9 = [c for c in sp_m3.columns if str(c).startswith("Norm_S") and "PxC9FTD" in str(c)]
    r_sarm1 = sp_m3[sp_m3["Gene"].astype(str).str.strip().str.upper() == "SARM1"].iloc[0]
    st_sarm1 = _welch_ci95(
        pd.to_numeric(r_sarm1[ho_c9], errors="coerce").dropna().to_numpy(dtype=float),
        pd.to_numeric(r_sarm1[ho_ct], errors="coerce").dropna().to_numpy(dtype=float),
    )
    assert abs(st_sarm1["diff"] - 0.6749) < 0.002
    _rec(
        "EV-B6-044",
        f"SE={st_sarm1['se']:.4f}; 95% CI [{st_sarm1['ci_lo']:+.3f}, {st_sarm1['ci_hi']:+.3f}] (iPSC Homogenate Welch, n={st_sarm1['n_a']}+{st_sarm1['n_b']})",
        "Spillman2026_MOESM3_iPSC_HO_Welch (SARM1)",
        round(st_sarm1["diff"], 4),
    )
    r_chmp = sp_m3[sp_m3["Gene"].astype(str).str.strip().str.upper() == "CHMP2B"].iloc[0]
    st_chmp = _welch_ci95(
        pd.to_numeric(r_chmp[px_c9], errors="coerce").dropna().to_numpy(dtype=float),
        pd.to_numeric(r_chmp[ho_c9], errors="coerce").dropna().to_numpy(dtype=float),
    )
    assert abs(st_chmp["diff"] - 0.8865) < 0.002
    _rec(
        "EV-P2-T4-003",
        f"SE={st_chmp['se']:.4f}; 95% CI [{st_chmp['ci_lo']:+.3f}, {st_chmp['ci_hi']:+.3f}] (iPSC Px vs HO C9-FTD Welch, n={st_chmp['n_a']}+{st_chmp['n_b']})",
        "Spillman2026_MOESM3_iPSC_Px_vs_HO_Welch (CHMP2B)",
        round(st_chmp["diff"], 4),
    )

    # EV-B6-048: Spillman raw FRCTX Synaptosome NEFH (-0.8949, t=-2.8286, p=0.01113, n=10+10)
    j_b6 = json.loads((ROOT / "work/phase1_batches/batch_6/outputs/part_a_b_nygc_proteomics_oneill.json").read_text(encoding="utf-8"))
    rec_nefh = next(x for x in j_b6["spillman_proteomics"] if x["assay"] == "Spillman_Synapt_FRCTX_DIA" and x["gene"] == "NEFH")
    se_nefh, df_nefh, lo_nefh, hi_nefh = _ci_from_beta_t_p(float(rec_nefh["log2fc_c9ftd_vs_ctrl"]), float(rec_nefh["t"]), float(rec_nefh["p_two"]))
    assert abs(float(rec_nefh["log2fc_c9ftd_vs_ctrl"]) - (-0.8949)) < 0.002
    _rec(
        "EV-B6-048",
        f"SE={se_nefh:.4f}; 95% CI [{lo_nefh:+.3f}, {hi_nefh:+.3f}] (Synaptosome FRCTX Welch, n={rec_nefh['n_case']}+{rec_nefh['n_ctrl']})",
        "Spillman2026_FRCTX_Synaptosome_Welch (NEFH)",
        round(float(rec_nefh["log2fc_c9ftd_vs_ctrl"]), 4),
    )

    # EV-P3B-003: Spillman KALRN CE 7/10 C9-FTD vs 0/10 Control (exact conditional OR lower bound)
    c_kalrn = _exact_or_ci95(7, 3, 0, 10)
    _rec(
        "EV-P3B-003",
        f"95% CI [{c_kalrn['ci_lo']:.2f}, Inf] (exact conditional OR, 7/10 vs 0/10)",
        "Spillman2026_MOESM5_KALRN_CE_exact_OR",
        None,
    )

    # 5. Brown 2022 MOESM12 & MOESM13 DESeq2 lfcSE + Bryce-Smith 2025 Supplementary_Table_6 DESeq2 lfcSE
    m12 = pd.read_csv(ROOT / "data/genomics_splicing/tdp43_cryptic_sources/Brown2022_41586_2022_4436_MOESM12_ESM.csv")
    m13 = pd.read_csv(ROOT / "data/genomics_splicing/tdp43_cryptic_sources/Brown2022_41586_2022_4436_MOESM13_ESM.csv")
    for eid, gene in [
        ("EV-B1-006", "STMN2"),
        ("EV-P3B-001", "ATG4B"),
        ("EV-P3B-005", "PTPRT"),
        ("EV-P4-003", "DNAJB2"),
    ]:
        sr = next((x for x in smc if x["evidence_id"] == eid), None)
        if not sr or eid in pre_v2101_populated:
            continue
        m_num = re.search(r"log2FC=([+-]?\d+\.\d+)", sr["effect_estimate"])
        if not m_num:
            continue
        est_v = float(m_num.group(1))
        for tbl_name, tbl in [("Brown2022_MOESM13_RiboSeq_DESeq2", m13), ("Brown2022_MOESM12_RNA_DESeq2", m12)]:
            sub = tbl[tbl["gene_name"].astype(str).str.upper() == gene]
            matched_rows = [row for _, row in sub.iterrows() if abs(float(row["log2FoldChange"]) - est_v) < 0.01]
            if matched_rows:
                row = matched_rows[0]
                lfc = float(row["log2FoldChange"])
                se = float(row["lfcSE"])
                _rec(
                    eid,
                    f"SE={se:.4f}; 95% CI [{lfc - 1.96 * se:+.3f}, {lfc + 1.96 * se:+.3f}] (DESeq2 Wald)",
                    f"{tbl_name} ({gene})",
                    round(lfc, 4),
                )
                break

    bs_st6 = pd.read_excel(ROOT / "data/genomics_splicing/tdp43_apa/BryceSmith2025_MOESM3.xlsx", sheet_name="Supplementary_Table_6", engine="openpyxl")
    for eid, gene, exp_lfc in [("EV-B2-005", "G2E3", -0.1261), ("EV-P3B-009", "TRAPPC12", -1.4873)]:
        sub = bs_st6[bs_st6["gene_name"].astype(str).str.upper() == gene]
        row = next(r for _, r in sub.iterrows() if abs(float(r["log2FoldChange"]) - exp_lfc) < 0.002)
        lfc, se = float(row["log2FoldChange"]), float(row["lfcSE"])
        _rec(
            eid,
            f"SE={se:.4f}; 95% CI [{lfc - 1.96 * se:+.3f}, {lfc + 1.96 * se:+.3f}] (DESeq2 Wald)",
            f"BryceSmith2025_ST6_DESeq2 ({gene})",
            round(lfc, 4),
        )

    # 6. Exact binomial Clopper-Pearson 95% CI for EV-B6-053 (41/306 cortical ALS-TE)
    lo_b, hi_b = stats.beta.ppf(0.025, 41, 306 - 41 + 1), stats.beta.ppf(0.975, 41 + 1, 306 - 41)
    _rec(
        "EV-B6-053",
        f"95% CI [{100 * lo_b:.1f}%, {100 * hi_b:.1f}%] (Clopper-Pearson exact binomial, 41/306)",
        "ONeill2025_Cortical_ALSTE_ClopperPearson",
        round(41 / 306, 4),
    )

    # 7. EV-P2-T2-003: Pineda BA4_Excitatory STMN2-NMNAT2 Pearson r=+0.9284 (n=32) -> Fisher-z 95% CI
    r_sn = 0.9284
    z_sn = math.atanh(r_sn)
    se_sn = 1.0 / math.sqrt(32 - 3)
    _rec(
        "EV-P2-T2-003",
        f"95% CI [{math.tanh(z_sn - 1.959964 * se_sn):+.3f}, {math.tanh(z_sn + 1.959964 * se_sn):+.3f}] (Fisher-z Pearson r, n=32)",
        "Pineda2024_BA4_Excitatory_FisherZ",
        r_sn,
    )

    # 8. Direct primary raw donor recomputations & verified exact-df upstream donor contrasts (Option 3 sweep)
    # 8a. O'Neill 2025 Cortex ALS-Glia vs Ctrl JAK-STAT 7-gene Z (EV-B4-010, n=38+46)
    j_b4 = json.loads((ROOT / "work/phase1_batches/batch_4/outputs/batch4_omics_subtypes_csf.json").read_text(encoding="utf-8"))
    r_jak = next(x for x in j_b4["oneill2025_nygc_donor_models"]["cortex"]["contrasts"] if x["contrast"] == "ALS_Glia_vs_Control" and x["feature"] == "JAK_STAT_7gene_z")
    se_j, df_j, lo_j, hi_j = _ci_from_beta_t_p(float(r_jak["mean_diff_log2cpm_or_z"]), float(r_jak["welch_t"]), float(r_jak["welch_p"]))
    assert abs(float(r_jak["mean_diff_log2cpm_or_z"]) - 0.4612) < 0.002
    _rec(
        "EV-B4-010",
        f"SE={se_j:.4f}; 95% CI [{lo_j:+.3f}, {hi_j:+.3f}] SD (Welch, n={r_jak['n_group1']}+{r_jak['n_group2']})",
        "ONeill2025_Cortex_JAK_STAT_7gene_Welch",
        round(float(r_jak["mean_diff_log2cpm_or_z"]), 4),
    )

    # 8b. Pineda 2024 BA9 Oligo DNAJB2 GC-adjusted OLS (EV-B6-010, n=14+15, df=26)
    df_b6gc = pd.read_csv(ROOT / "work/phase1_batches/batch_6/outputs/part_a_d003_ba9_m1_gc_audit.csv")
    r_b610 = df_b6gc[(df_b6gc["dataset"] == "D003_BA9") & (df_b6gc["cell_type"] == "Oligo") & (df_b6gc["gene"] == "DNAJB2")].iloc[0]
    b610_b, b610_se, b610_t, b610_p = float(r_b610["gc_adj_beta_log2fc"]), float(r_b610["gc_adj_se"]), float(r_b610["gc_adj_t"]), float(r_b610["gc_adj_p_two"])
    assert abs(b610_b - (-0.7451)) < 0.002
    tc_26 = float(stats.t.ppf(0.975, 26))
    assert abs(2.0 * stats.t.sf(abs(b610_t), 26) - b610_p) / b610_p < 1e-4
    _rec(
        "EV-B6-010",
        f"SE={b610_se:.4f}; 95% CI [{b610_b - tc_26 * b610_se:+.3f}, {b610_b + tc_26 * b610_se:+.3f}] (GC-adj OLS, df=26, n=14+15)",
        "Pineda2024_BA9_Oligo_DNAJB2_GC_OLS",
        round(b610_b, 4),
    )

    # 8c. Edinburgh GSE290359 direct raw pseudobulk Welch (EV-P2-T4-001, EV-P2-T4-004, EV-P3B-010) + exact-df OLS (EV-B3-003)
    c9_edin = {"SD006/17", "SD010/14"}
    ed_il = load_edinburgh_pseudobulk("Endothelial", ["IL1RL1"])["donor_df"]
    ed_il_nc9 = ed_il[~ed_il["donor_id"].isin(c9_edin)]
    st_il = _welch_ci95(ed_il_nc9.loc[ed_il_nc9["group"] == "ALS", "IL1RL1"].to_numpy(float), ed_il_nc9.loc[ed_il_nc9["group"] == "Control", "IL1RL1"].to_numpy(float))
    assert abs(st_il["diff"] - 3.1067) < 0.002
    _rec(
        "EV-P2-T4-001",
        f"SE={st_il['se']:.4f}; 95% CI [{st_il['ci_lo']:+.3f}, {st_il['ci_hi']:+.3f}] (Endothelial non-C9 Welch, n={st_il['n_a']}+{st_il['n_b']})",
        "Edinburgh_GSE290359_Endothelial_nonC9_Welch (IL1RL1)",
        round(st_il["diff"], 4),
    )
    ed_fb = load_edinburgh_pseudobulk("Microglia", ["FBXL5"])["donor_df"]
    st_fb = _welch_ci95(ed_fb.loc[ed_fb["group"] == "ALS", "FBXL5"].to_numpy(float), ed_fb.loc[ed_fb["group"] == "Control", "FBXL5"].to_numpy(float))
    assert abs(st_fb["diff"] - 0.4591) < 0.002
    _rec(
        "EV-P2-T4-004",
        f"SE={st_fb['se']:.4f}; 95% CI [{st_fb['ci_lo']:+.3f}, {st_fb['ci_hi']:+.3f}] (Microglia Welch, n={st_fb['n_a']}+{st_fb['n_b']})",
        "Edinburgh_GSE290359_Microglia_Welch (FBXL5)",
        round(st_fb["diff"], 4),
    )
    ed_elk = load_edinburgh_pseudobulk("Excitatory neuron", ["ELK1"])["donor_df"]
    ed_elk_nc9 = ed_elk[~ed_elk["donor_id"].isin(c9_edin)]
    st_elk = _welch_ci95(ed_elk_nc9.loc[ed_elk_nc9["group"] == "ALS", "ELK1"].to_numpy(float), ed_elk_nc9.loc[ed_elk_nc9["group"] == "Control", "ELK1"].to_numpy(float))
    assert abs(st_elk["diff"] - 0.6807) < 0.002
    _rec(
        "EV-P3B-010",
        f"SE={st_elk['se']:.4f}; 95% CI [{st_elk['ci_lo']:+.3f}, {st_elk['ci_hi']:+.3f}] (Excitatory non-C9 Welch, n={st_elk['n_a']}+{st_elk['n_b']})",
        "Edinburgh_GSE290359_Excitatory_nonC9_Welch (ELK1)",
        round(st_elk["diff"], 4),
    )
    df_ed3 = pd.read_csv(ROOT / "work/phase1_batches/batch_3/outputs/run_b3_003_edinburgh_de.csv")
    r_ed3 = df_ed3[(df_ed3["cell_type"] == "Endothelial") & (df_ed3["gene"] == "IL1RL1")].iloc[0]
    b_ed3, p_ed3 = float(r_ed3["ols_gc_als_vs_ctrl_beta"]), float(r_ed3["ols_gc_als_vs_ctrl_p"])
    assert abs(b_ed3 - 3.1571) < 0.002
    se_ed3, lo_ed3, hi_ed3 = _ci_from_beta_p_df(b_ed3, p_ed3, 32 - 5)  # is_als + age + C(sex) + gc_idx + const
    _rec(
        "EV-B3-003",
        f"SE={se_ed3:.4f}; 95% CI [{lo_ed3:+.3f}, {hi_ed3:+.3f}] (Age+Sex+GC OLS, df=27, n=25+7)",
        "Edinburgh_GSE290359_Endothelial_AgeSexGC_OLS (IL1RL1)",
        round(b_ed3, 4),
    )

    # 8d. Pineda 2024 BA9 Excitatory YKT6 raw recomputation (EV-P2-T2-005, n=17+16)
    d3_dir = ROOT / "data/transcriptomics/d003_pseudobulk"
    d3_rep = pd.read_csv(d3_dir / "reduce_report.csv")
    d3_rm = pd.read_csv(d3_dir / "row_metadata.tsv", sep="\t")
    d3_rm["gene_index"] = np.arange(1, len(d3_rm) + 1)
    ykt6_idx = int(d3_rm.loc[d3_rm["Gene"].astype(str).str.strip() == "YKT6", "gene_index"].iloc[0])
    exc_set = {"L2_L3", "L3_L5", "L4_L5", "L4_L6", "L5", "L5_L6", "L6"}
    ykt6_recs = []
    for _, rr in d3_rep[d3_rep["region"].astype(str) == "BA9"].iterrows():
        stem = str(rr["folder"]).strip()
        pb_f, nuc_f = d3_dir / f"{stem}.pseudobulk.tsv.gz", d3_dir / f"{stem}.nuclei.tsv"
        if not pb_f.exists() or not nuc_f.exists():
            continue
        ct_map = {i: str(ct).strip() for i, ct in enumerate(pd.read_csv(nuc_f, sep="\t")["cell_type"])}
        pb = pd.read_csv(pb_f, sep="\t")
        exc_pb = pb[pb["cell_type_index"].map(ct_map).isin(exc_set)]
        tot = float(exc_pb["sum"].sum())
        if tot < 10_000:
            continue
        gs = float(exc_pb.loc[exc_pb["gene_index"] == ykt6_idx, "sum"].sum())
        ykt6_recs.append({"donor": str(rr["donor"]), "group": str(rr["group"]), "val": float(np.log2(gs / tot * 1e6 + 1.0))})
    df_ykt6 = pd.DataFrame(ykt6_recs).groupby(["donor", "group"], as_index=False)["val"].mean()
    st_ykt6 = _welch_ci95(df_ykt6.loc[df_ykt6["group"] == "SALS", "val"].to_numpy(float), df_ykt6.loc[df_ykt6["group"] == "PN", "val"].to_numpy(float))
    assert abs(st_ykt6["diff"] - (-0.4644)) < 0.002
    _rec(
        "EV-P2-T2-005",
        f"SE={st_ykt6['se']:.4f}; 95% CI [{st_ykt6['ci_lo']:+.3f}, {st_ykt6['ci_hi']:+.3f}] (BA9 Excitatory Welch, n={st_ykt6['n_a']}+{st_ykt6['n_b']})",
        "Pineda2024_BA9_Excitatory_Welch (YKT6)",
        round(st_ykt6["diff"], 4),
    )

    # 8e. Pineda 2024 BA4_M1 Welch contrasts (EV-B5-008 Astro SLC1A2, EV-B5-010 L5 KCNQ2) + BA4 GC-OLS (EV-B1-008/013/017)
    df_b5m1 = pd.read_csv(ROOT / "work/phase1_batches/batch_5/outputs/ds003_m1_excitability_donor_de.csv")
    for eid, ct, gene, exp_v in [("EV-B5-008", "Astro", "SLC1A2", 0.0267), ("EV-B5-010", "L5", "KCNQ2", -0.4430)]:
        row = df_b5m1[(df_b5m1["region"] == "BA4_M1") & (df_b5m1["cell_type"] == ct) & (df_b5m1["gene"] == gene)].iloc[0]
        d_v, t_v, p_v = float(row["diff_log2_cpm1_sals_minus_pn"]), float(row["welch_t"]), float(row["p_welch_2s"])
        assert abs(d_v - exp_v) < 0.002
        se_v, df_v, lo_v, hi_v = _ci_from_beta_t_p(d_v, t_v, p_v)
        _rec(
            eid,
            f"SE={se_v:.4f}; 95% CI [{lo_v:+.3f}, {hi_v:+.3f}] (BA4 {ct} Welch, n={int(row['n_sals'])}+{int(row['n_pn'])})",
            f"Pineda2024_BA4_{ct}_Welch ({gene})",
            round(d_v, 4),
        )

    j_b1 = json.loads((ROOT / "work/phase1_batches/batch_1/outputs/run_b1_003_snrnaseq_consortia.json").read_text(encoding="utf-8"))
    for eid, bct, gene, exp_v in [
        ("EV-B1-008", "Deep_L5_Excitatory", "STMN2", 0.4972),
        ("EV-B1-013", "All_Excitatory", "KCNQ2", -0.3021),
        ("EV-B1-017", "All_Excitatory", "CHMP7", -0.1224),
    ]:
        rec = j_b1["d003_pineda_pseudobulk"]["BA4"][bct][gene]
        b_v, p_v = float(rec["gc_adj_log2fc"]), float(rec["gc_adj_p"])
        n_tot = int(rec["n_als"]) + int(rec["n_ctrl"])
        assert abs(b_v - exp_v) < 0.002
        se_v, lo_v, hi_v = _ci_from_beta_p_df(b_v, p_v, n_tot - 3)  # const + is_als + donor_gc_index
        _rec(
            eid,
            f"SE={se_v:.4f}; 95% CI [{lo_v:+.3f}, {hi_v:+.3f}] (GC-adj OLS, df={n_tot - 3}, n={int(rec['n_als'])}+{int(rec['n_ctrl'])})",
            f"Pineda2024_BA4_{bct}_GC_OLS ({gene})",
            round(b_v, 4),
        )

    # 8f. Prudencio 2015 paired Frontal x Cerebellum DESeq2 interaction (EV-B3-001, IL1RL1)
    j_b3d = json.loads((ROOT / "work/phase1_batches/batch_3/outputs/_detailed_inspection.json").read_text(encoding="utf-8"))
    r_pru = next(x for x in j_b3d["prudencio"]["target_results"] if x["gene"] == "IL1RL1")
    b_pru, se_pru, lo_pru, hi_pru = float(r_pru["log2FoldChange"]), float(r_pru["lfcSE"]), float(r_pru["ci95_low"]), float(r_pru["ci95_high"])
    assert abs(b_pru - (-0.3218)) < 0.002
    _rec(
        "EV-B3-001",
        f"SE={se_pru:.4f}; 95% CI [{lo_pru:+.3f}, {hi_pru:+.3f}] (DESeq2 interaction Wald, n=8+7 paired)",
        "Prudencio2015_GSE67196_DESeq2_interaction (IL1RL1)",
        round(b_pru, 4),
    )

    # 8g. NYGC donor-level OLS & HC3 contrasts (EV-B2-018, EV-B3-002/010/019, EV-B5-019/022, EV-P3B-023..026, EV-LIV-001)
    j_b2 = json.loads((ROOT / "work/phase1_batches/batch_2/outputs/b2_003_transcriptomics_gc_pseudobulk.json").read_text(encoding="utf-8"))
    r_fb2 = j_b2["nygc_bulk_d001"]["Motor_Cortex"]["FBXL5"]
    b_fb2, p_fb2 = float(r_fb2["adj_beta"]), float(r_fb2["adj_p"])
    assert abs(b_fb2 - 0.1758) < 0.002
    se_fb2, lo_fb2, hi_fb2 = _ci_from_beta_p_z(b_fb2, p_fb2)  # statsmodels HC3 default use_t=False
    _rec(
        "EV-B2-018",
        f"SE={se_fb2:.4f}; 95% CI [{lo_fb2:+.3f}, {hi_fb2:+.3f}] (HC3 OLS, n={int(r_fb2['n_als'])}+{int(r_fb2['n_ctrl'])})",
        "NYGC_MotorCortex_HC3_OLS (FBXL5)",
        round(b_fb2, 4),
    )

    df_b3ny = pd.read_csv(ROOT / "work/phase1_batches/batch_3/outputs/run_b3_002_nygc_models.csv")
    r_b302 = df_b3ny[(df_b3ny["analysis"] == "ONeill_Cortex") & (df_b3ny["gene"] == "IL1RL1")].iloc[0]
    b_302, p_302 = float(r_b302["m1_tech_beta"]), float(r_b302["m1_tech_p"])
    assert abs(b_302 - 0.2164) < 0.002
    se_302, lo_302, hi_302 = _ci_from_beta_p_df(b_302, p_302, 67 - 4)  # is_glia + RIN + gc_index + const
    _rec(
        "EV-B3-002",
        f"SE={se_302:.4f}; 95% CI [{lo_302:+.3f}, {hi_302:+.3f}] (RIN+GC OLS, df=63, n=21+46)",
        "NYGC_ONeillCortex_ALSGlia_OLS (IL1RL1)",
        round(b_302, 4),
    )
    for eid, gene, exp_v in [("EV-B3-010", "GPNMB", 2.2014), ("EV-B3-019", "C1QB", 0.1048)]:
        row = df_b3ny[(df_b3ny["analysis"] == "NYGC_Regional_ALS_TDP_vs_Ctrl") & (df_b3ny["stratum"] == "Spinal_Cord_Cervical") & (df_b3ny["gene"] == gene)].iloc[0]
        b_v, p_v = float(row["m3_cellcomp_beta"]), float(row["m3_cellcomp_p"])
        assert abs(b_v - exp_v) < 0.002
        se_v, lo_v, hi_v = _ci_from_beta_p_df(b_v, p_v, 198 - 11)  # const + is_als + RIN + Age + Sex(1) + Prep(1) + GC + 4 cell-comp
        _rec(
            eid,
            f"SE={se_v:.4f}; 95% CI [{lo_v:+.3f}, {hi_v:+.3f}] (M3 cellcomp OLS, df=187, n=159+39)",
            f"NYGC_Cervical_M3_cellcomp_OLS ({gene})",
            round(b_v, 4),
        )

    df_b5ny = pd.read_csv(ROOT / "work/phase1_batches/batch_5/outputs/ds001_nygc_spinal_motor_frontal_audit.csv")
    for eid, reg, gene, exp_v, df_ex in [
        ("EV-B5-019", "Spinal_Cord_Lumbar", "DRD2", -0.0651, 223 - 4),
        ("EV-B5-022", "Spinal_Cord_Cervical", "SLC12A5", -0.5946, 238 - 4),
    ]:
        row = df_b5ny[(df_b5ny["region"] == reg) & (df_b5ny["gene"] == gene)].iloc[0]
        b_v, p_v = float(row["beta_als_adj_rin_gc"]), float(row["p_ols_adj_rin_gc"])
        assert abs(b_v - exp_v) < 0.002
        se_v, lo_v, hi_v = _ci_from_beta_p_df(b_v, p_v, df_ex)
        _rec(
            eid,
            f"SE={se_v:.4f}; 95% CI [{lo_v:+.3f}, {hi_v:+.3f}] (RIN+GC OLS, df={df_ex}, n={int(row['n_als_donors'])}+{int(row['n_ctrl_donors'])})",
            f"NYGC_{reg}_RIN_GC_OLS ({gene})",
            round(b_v, 4),
        )

    j_p3b4 = json.loads((ROOT / "work/phase3b_denovo_discovery/outputs/run_p3b_004_targeted_deep_dive.json").read_text(encoding="utf-8"))
    ny_regs = j_p3b4["nygc_multiregion_donor_analysis"]["regions"]
    r_p23 = ny_regs["Spinal_Cord_Cervical"]["genes"]["KALRN"]
    se_23, _, lo_23, hi_23 = _ci_from_beta_t_p(
        float(r_p23["within_tdp_mn_adj_log2_tSTMN2_beta"]),
        float(r_p23["within_tdp_mn_adj_log2_tSTMN2_t"]),
        float(r_p23["within_tdp_mn_adj_log2_tSTMN2_p"]),
        df_fixed=157,
    )
    _rec(
        "EV-P3B-023",
        f"SE={se_23:.4f}; 95% CI [{lo_23:+.3f}, {hi_23:+.3f}] (within-TDP MN-adj OLS, df=157, n=162)",
        "NYGC_Cervical_KALRN_tSTMN2_OLS",
        round(float(r_p23["within_tdp_mn_adj_log2_tSTMN2_beta"]), 4),
    )
    for eid, reg, gene, df_ex in [
        ("EV-P3B-024", "Spinal_Cord_Cervical", "ATG4B", 193),
        ("EV-P3B-025", "Spinal_Cord_Lumbar", "PRUNE2", 169),
        ("EV-P3B-026", "Spinal_Cord_Cervical", "PTPRT", 193),
    ]:
        rec = ny_regs[reg]["genes"][gene]
        se_v, _, lo_v, hi_v = _ci_from_beta_t_p(
            float(rec["adj_beta_tdp_vs_ctrl"]),
            float(rec["adj_t_tdp_vs_ctrl"]),
            float(rec["adj_p_tdp_vs_ctrl"]),
            df_fixed=df_ex,
        )
        _rec(
            eid,
            f"SE={se_v:.4f}; 95% CI [{lo_v:+.3f}, {hi_v:+.3f}] (RIN+GC OLS, df={df_ex}, n={int(rec['n_als_tdp'])}+{int(rec['n_ctrl'])})",
            f"NYGC_{reg}_RIN_GC_OLS ({gene})",
            round(float(rec["adj_beta_tdp_vs_ctrl"]), 4),
        )

    j_l01 = json.loads((ROOT / "work/phase4_final_synthesis/outputs/run_p4_005_living_sting1_cgas_eval.json").read_text(encoding="utf-8"))
    r_cgas = j_l01["nygc_spinal_cord_control_anchored"]["genes"]["CGAS"]["glia_vs_ctrl_gc_cellcomp_ols"]
    b_cg, p_cg, n_cg = float(r_cgas["adj_beta"]), float(r_cgas["adj_p"]), int(r_cgas["n"])
    assert abs(b_cg - 0.4779) < 0.002 and n_cg == 168
    se_cg, lo_cg, hi_cg = _ci_from_beta_p_df(b_cg, p_cg, n_cg - 6)  # const + case + gc + neur + glia + RIN
    _rec(
        "EV-LIV-001",
        f"SE={se_cg:.4f}; 95% CI [{lo_cg:+.3f}, {hi_cg:+.3f}] (GC+cellcomp+RIN OLS, df={n_cg - 6}, n=125+43)",
        "NYGC_SpinalCord_ALSGlia_CGAS_OLS",
        round(b_cg, 4),
    )

    # 8h. Barretto 2026 Visium MTC Layer 5 DNAJC7 direct donor recompute (EV-LIV-008, n=33+8)
    bar_npz = np.load(ROOT / "work/phase7_post_v21/cache/gse330224_visium_domain_pb.npz", allow_pickle=True)
    bar_meta = json.loads((ROOT / "work/phase7_post_v21/cache/gse330224_visium_donor_meta.json").read_text(encoding="utf-8"))
    bar_syms = bar_meta["gene_syms"]
    bar_counts = bar_npz["MTC__Layer_5"]
    bar_donors = bar_meta["MTC"]["donors"]
    bar_als = np.array([bool(d.get("is_pure_als")) for d in bar_donors], dtype=bool)
    bar_ctl = np.array([bool(d.get("is_control")) for d in bar_donors], dtype=bool)
    bar_mask = (bar_als | bar_ctl) & (bar_counts.sum(axis=0) > 0)
    bar_l2, _, _ = deseq2_non_mt_log2_norm(bar_counts, bar_syms, donor_mask=bar_mask)
    st_dnajc7 = _welch_ci95(bar_l2[bar_syms.index("DNAJC7"), bar_als & bar_mask], bar_l2[bar_syms.index("DNAJC7"), bar_ctl & bar_mask])
    assert abs(st_dnajc7["diff"] - (-0.1625)) < 0.002
    _rec(
        "EV-LIV-008",
        f"SE={st_dnajc7['se']:.4f}; 95% CI [{st_dnajc7['ci_lo']:+.3f}, {st_dnajc7['ci_hi']:+.3f}] (DESeq2 non-MT Welch, n={st_dnajc7['n_a']}+{st_dnajc7['n_b']})",
        "Barretto2026_GSE330224_MTC_L5_Welch (DNAJC7)",
        round(st_dnajc7["diff"], 4),
    )

    # 8i. NYGC Lumbar Spinal Cord CFAP410 DESeq2 direct donor recompute (EV-LIV-010, n=180+43)
    c10_meta = json.loads((ROOT / "work/phase10_v25/cache/nygc_regions_meta_v1.json").read_text(encoding="utf-8"))
    c10_npz = np.load(ROOT / "work/phase10_v25/cache/nygc_regions_deseq2_v1.npz", allow_pickle=False)
    c10_genes = [str(g) for g in c10_npz["gene_name"]]
    c10_lsc_don = c10_meta["regions"]["LSC"]
    c10_als = np.array([str(d.get("subject_group", "")).upper().startswith("ALS") for d in c10_lsc_don], dtype=bool)
    c10_ctl = np.array([str(d.get("subject_group", "")).upper().startswith("NON-NEURO") for d in c10_lsc_don], dtype=bool)
    c10_gi = c10_genes.index("CFAP410") if "CFAP410" in c10_genes else c10_genes.index("C21orf2")
    st_cfap = _welch_ci95(c10_npz["log2_LSC"][c10_gi, c10_als], c10_npz["log2_LSC"][c10_gi, c10_ctl])
    assert abs(st_cfap["diff"] - (-0.4592)) < 0.002
    _rec(
        "EV-LIV-010",
        f"SE={st_cfap['se']:.4f}; 95% CI [{st_cfap['ci_lo']:+.3f}, {st_cfap['ci_hi']:+.3f}] (DESeq2 non-MT Welch, n={st_cfap['n_a']}+{st_cfap['n_b']})",
        "NYGC_LSC_DESeq2_Welch (CFAP410)",
        round(st_cfap["diff"], 4),
    )

    # 9. Normalize pre-existing EV-B3-020 format ('SE 4.71' -> standardized SE + 95% CI string from MERIDIAN CAFS ANCOVA)
    normalized_existing: dict[str, dict[str, str]] = {
        "EV-B3-020": {
            "prior_se_or_ci95": "SE 4.71",
            "se_or_ci95": "SE=4.71 (active) / 6.89 (placebo); 95% CI [-19.5, +13.5] (MERIDIAN CAFS ANCOVA)",
            "method": "MERIDIAN_CAFS_ANCOVA_format_normalization",
        }
    }

    # Build explicit uncertainty_reason map for ALL rows whose se_or_ci95 remains blank
    reasons: dict[str, str] = {}
    for r in smc:
        eid = r["evidence_id"]
        if eid in pre_v2101_populated or eid in backfill:
            continue
        cls = r["inference_class"]
        if cls == "PRIMARY_BAYESIAN_SPLICING_RECOMPUTE":
            reasons[eid] = "Bayesian MAJIQ posterior summary (source 'FDR' [p_d_psi_0_05_per_lsv_junction non-changing probability] and P(|dPSI|>=0.10) reported; no frequentist SE)"
        elif cls == "DESCRIPTIVE_PK_OR_3D_MEASUREMENT":
            reasons[eid] = "Descriptive 3D structural, binding, or PK measurement (not a frequentist population interval)"
        elif cls == "POPULATION_REFERENCE_METRIC":
            reasons[eid] = "Population reference / genetic constraint catalog summary (gnomAD / GTEx / DepMap)"
        elif cls in {"DETERMINISTIC_MODEL_PRIOR", "STRUCTURAL_OR_MECHANISTIC_MODEL_PRIOR"}:
            reasons[eid] = "Deterministic biophysical or mechanistic model prior (not an empirical sampling interval)"
        elif cls == "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE":
            reasons[eid] = "Published study summary (point estimate and p-value reported without interval in the cited source summary)"
        else:
            # PRIMARY_FREQUENTIST_RECOMPUTE without backfilled CI (100% explicitly categorized)
            anc = r["anchor_relpath"].lower()
            est_low = r["effect_estimate"].lower()
            if "0 proteins detected" in est_low or "not estimable" in est_low or "relabel" in est_low or "reversed" in est_low:
                reasons[eid] = "Non-interval detection, classification, or multi-endpoint summary count"
            elif "roc-auc" in r["effect_metric"].lower() or "auc=" in est_low:
                reasons[eid] = "Composite discrimination metric / multi-feature summary (p-value and out-of-fold AUC reported in the linked analysis file)"
            elif "13024_2025_838_moesm1_esm.xlsx" in anc:
                reasons[eid] = "Published author covariate-regressed ANOVA summary (Trautwig 2025 Sheet 8-DIA ANOVA reports diff and p without SE)"
            elif "zhang2026" in anc or "zeng2025" in anc or "brycesmith2025" in anc:
                reasons[eid] = "Published author summary table (effect and adjusted p reported without SE in source workbook)"
            elif eid == "EV-P3B-027":
                reasons[eid] = "Gene-set regulon summary difference (371 ELK1-unique vs 437 ELK4-unique targets; Welch and Mann-Whitney p reported in linked analysis)"
            else:
                raise AssertionError(f"Unexpected uncategorized blank PRIMARY_FREQUENTIST_RECOMPUTE row: {eid} ({anc})")

    return {
        "n_backfilled": len(backfill),
        "n_existing_populated": sum(r["evidence_id"] in pre_v2101_populated for r in smc),
        "n_existing_normalized": len(normalized_existing),
        "n_total_populated_after_backfill": sum(
            (r["evidence_id"] in pre_v2101_populated) or (r["evidence_id"] in backfill) for r in smc
        ),
        "n_primary_frequentist_populated_before": sum(
            r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE" and (r["evidence_id"] in pre_v2101_populated) for r in smc
        ),
        "n_primary_frequentist_populated_after": sum(
            r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE"
            and ((r["evidence_id"] in pre_v2101_populated) or (r["evidence_id"] in backfill))
            for r in smc
        ),
        "n_primary_frequentist_blank_after": sum(
            r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE"
            and (r["evidence_id"] not in pre_v2101_populated)
            and (r["evidence_id"] not in backfill)
            for r in smc
        ),
        "normalized_existing_se_or_ci95": normalized_existing,
        "backfill_by_evidence_id": dict(sorted(backfill.items())),
        "uncertainty_reason_when_blank": dict(sorted(reasons.items())),
    }


def export_calibration_benchmark_public() -> dict[str, Any]:
    src = ROOT / "work/phase5_pack_c_expansion/outputs/phase3/phase3_calibration_53_benchmark.csv"
    dst = OUT_DIR / "phase3_calibration_53_benchmark.csv"
    meta_fp = OUT_DIR / "phase3_calibration_53_benchmark_metadata.json"
    assert src.is_file(), f"Missing local calibration benchmark: {src}"
    # Normalize LF line endings cleanly while preserving exact CSV rows
    raw_txt = src.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    dst.write_text(raw_txt, encoding="utf-8", newline="\n")
    rows = list(csv.DictReader(dst.open(encoding="utf-8")))
    n_drop = sum(r["v14_decision"] == "DROP" for r in rows)
    n_drop_pass = sum(r["v14_decision"] == "DROP" and r["qualifies_gate"] == "True" for r in rows)
    n_core = sum(r["v14_decision"] == "KEEP_CORE" for r in rows)
    core_pass = [r["gene_or_drug"] for r in rows if r["v14_decision"] == "KEEP_CORE" and r["qualifies_gate"] == "True"]
    assert len(rows) == 53 and n_drop == 16 and n_drop_pass == 0 and n_core == 4
    upper95 = 1.0 - (0.05 ** (1.0 / n_drop))
    meta = {
        "benchmark_file": "work/phase4_final_synthesis/outputs/phase3_calibration_53_benchmark.csv",
        "benchmark_sha256": _sha256_file(dst),
        "rule_version": "phase3_v2_calibration_lock (frozen against ExploreALS v1.4 53-candidate portfolio; 12_phase3_calibrate_and_rank_shortlist.py)",
        "per_gene_rule_definition": (
            "Each individual gene qualifies_novel_gate if (~compensatory_survival_flag AND ~is_debris) AND "
            "(((n_orthogonal_funnels >= 2 AND has_primary_anchor [F1/F2/F3_strict]) OR "
            "(n_non_pbmc_funnels >= 2 AND f3_eff AND pass_F5_crispr) OR (n_orthogonal_funnels >= 3)) OR "
            "one of 4 strict single-funnel high-prior bypasses: "
            "(1) bypass_F1_exome_bonf [Hop 2026 exome Bonferroni p < 2.89e-6], "
            "(2) bypass_F1_indep_smr [non-LD SMR p < 1e-6], "
            "(3) bypass_F2_cryptic_prot [>=3 TDP-43 cryptic events + postmortem + human iNeuron protein log2FC <= -0.75, padj < 0.05], or "
            "(4) bypass_F3_presympt_cns [pre-symptomatic CNS-expressed Olink protein]). "
            "Broad funnel presence in funnels_hit (e.g., F2 in-frame KCNQ2 without -0.75 whole-protein drop, or F4 single-cohort survival) does not trigger a single-funnel bypass."
        ),
        "candidate_multigene_aggregation": (
            "Candidate rows with multiple semicolon-delimited primary_genes aggregate per-gene booleans as: "
            "n_funnels = max(per-gene n_orthogonal_funnels), funnels_hit = union(per-gene funnels), "
            "compensatory_flag = any(per-gene compensatory_survival_flag), qualifies_gate = any(per-gene qualifies_novel_gate). "
            "This explains three multi-gene rows: EALS-017 (CHIT1;GPNMB;CHI3L1;CHI3L2) has CHIT1 and CHI3L1 blocked as compensatory (qualifies_novel_gate=False) while GPNMB passes F3+F4 unflagged (yielding candidate-level any(compensatory_flag)=True AND any(qualifies_gate)=True); "
            "EALS-015 (SCFD1;G2E3) has max per-gene n_funnels=3 vs union F1+F2+F3+F5; "
            "and EALS-029 (FNTA;FNTB, DROP) has FNTA=F5 and FNTB=F4 (each 1 funnel -> max n_funnels=1, union F4+F5, qualifies_gate=False)."
        ),
        "n_candidates_evaluated": len(rows),
        "n_drop_evaluated": n_drop,
        "n_drop_qualifying_novel_gate": n_drop_pass,
        "n_core_evaluated": n_core,
        "n_core_passing_novel_gate": len(core_pass),
        "core_passing": core_pass,
        "paired_sensitivity_note": (
            "2/4 (50%) KEEP_CORE leads (UNC13A, STMN2) pass the strict novel gate (and 3/3 cryptic-splice core controls UNC13A, STMN2, KCNQ2 pass F2); "
            "EALS-006 (KCNQ2) is an in-frame exon skip without -0.75 whole-protein depletion and EALS-030 (SARM1) acts via rare gain-of-function activation outside exome-LoF/SMR."
        ),
        "illustrative_one_sided_95_upper_bound_if_iid": round(upper95, 6),
        "statistical_interpretation_boundary": (
            "Historical sanity check on 16 prior excluded regimens (0/16 qualifying) paired with 2/4 (50%) KEEP_CORE sensitivity. "
            "Even under an illustrative i.i.d. binomial assumption, 0/16 permits a one-sided 95% upper bound of 17.1%, and the selected historical "
            "exclusions do not constitute a prospectively calibrated false-positive rate."
        ),
    }
    meta_fp.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return meta


def main() -> None:
    brown_res = run_brown_moesm6_check()
    spill_res = run_spillman_presynaptic_check()
    traut_df = _load_trautwig_dia()
    traut_res = run_trautwig_nptx2_c1q_alb_check(traut_df)
    ci_backfill = build_exact_se_ci_backfill(brown_res, traut_df)
    cal_meta = export_calibration_benchmark_public()

    # Load verified citations from lock for the 17 new PMIDs + core cited PMIDs
    lock = json.loads((SCHEMA_DIR / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
    cited_pmids = [
        "8105377", "20926649", "24170856", "27648472", "31661035", "33628204",
        "34092791", "34543184", "35197628", "36989373", "37488208", "37698628",
        "38355792", "38868956", "40210837", "40354799", "40375307", "40707625",
        "40753166", "41044342", "41807755", "42343570", "42404435", "42789089",
        "43015463", "43119956",
    ]
    doi_by_pmid = {
        str(v.get("pmid")): d for d, v in lock.get("dois", {}).items() if isinstance(v, dict) and v.get("pmid")
    }
    # Live NCBI efetch-verified DOIs for 6 pre-v2.10.1 lock PMIDs whose legacy lock records omitted the doi key
    verified_legacy_dois = {
        "27648472": "10.1212/NXG.0000000000000105",
        "31661035": "10.1186/s40478-019-0800-9",
        "35197628": "10.1038/s41586-022-04436-3",
        "42789089": "10.1007/s00401-026-03084-5",
        "43015463": "10.1038/s41586-026-11256-2",
        "43119956": "10.1080/21678421.2026.2768180",
    }
    cits_verified = []
    for p in cited_pmids:
        rec = lock["pmids"][p]
        yr = rec.get("year")
        if not yr:
            m_yr = re.search(r"\b(19|20)\d{2}\b", str(rec.get("pubdate", "")))
            yr = int(m_yr.group(0)) if m_yr else ""
        doi_val = str(rec.get("doi") or doi_by_pmid.get(p, "") or verified_legacy_dois.get(p, "")).strip()
        cits_verified.append({
            "pmid": p,
            "first_author": rec.get("first_author", ""),
            "year": yr,
            "journal": rec.get("journal", ""),
            "title": rec.get("title", ""),
            "doi": doi_val,
            "retracted": bool(rec.get("retracted", False)),
        })

    # Controls check (non-empirical integrity + compartment positive controls decoupled)
    chit_b = traut_res["compartment_positive_controls"]["CHIT1_sALS_vs_HC"]["beta"]
    chit_p = traut_res["compartment_positive_controls"]["CHIT1_sALS_vs_HC"]["p_hc3_t"]
    chi3_b = traut_res["compartment_positive_controls"]["CHI3L1_sALS_vs_HC"]["beta"]
    chi3_p = traut_res["compartment_positive_controls"]["CHI3L1_sALS_vs_HC"]["p_hc3_t"]
    gpn_b = traut_res["compartment_positive_controls"]["GPNMB_sALS_vs_HC"]["beta"]
    gpn_p = traut_res["compartment_positive_controls"]["GPNMB_sALS_vs_HC"]["p_hc3_t"]
    pub_bench_ok = bool(chit_b > 1.0 and chit_p < 1e-4 and chi3_b > 0.25 and chi3_p < 0.01 and gpn_b > 0.15 and gpn_p < 0.05)
    controls_ok = bool(
        abs(brown_res["als_tdp_regions"]["Motor Cortex"]["or"] - 3.8937) < 1e-3
        and ci_backfill["n_backfilled"] >= 75
        and ci_backfill["n_primary_frequentist_populated_after"] >= 80
        and cal_meta["n_drop_qualifying_novel_gate"] == 0
        and all(not c["retracted"] for c in cits_verified)
    )

    out_backfill = OUT_DIR / "v2101_verified_se_ci_backfill.json"
    out_backfill.write_text(json.dumps(ci_backfill, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    summary_obj = {
        "analysis_run_id": "RUN-P4-023",
        "release_tag": "v2.10.1",
        "title": "Independent External Audit Verification, Donor-Level Presynaptic/CSF Extensions & Exact Uncertainty Backfill",
        "controls_passed": controls_ok,
        "published_benchmark_passed": pub_bench_ok,
        "brown_2022_moesm6_regional_read_length": brown_res,
        "spillman_2026_donor_presynaptic_panel8": spill_res,
        "trautwig_2025_nptx2_c1q_alb_specificity": traut_res,
        "se_or_ci95_backfill_summary": {
            k: v for k, v in ci_backfill.items() if k not in {"backfill_by_evidence_id", "uncertainty_reason_when_blank"}
        },
        "calibration_benchmark_public_export": cal_meta,
        "contradictions_and_exclusions": {
            "rejected_exploratory_optical_index": (
                "Declined to adopt the post-hoc Keuss 2026 Fig. 4e x Extended Data Fig. 11a optical-FOV release index (24-35% of control) "
                "as a published efficacy metric because Extended Data Fig. 11a active synapse numbers are overdispersed across FOVs (0 to 88; "
                "control batch means swing 9.3x from 2.88 to 26.86; Batch 2 treated has 5/6 zero FOVs) and whole-cell "
                "evoked spinal iMN EPSCs (Fig. 4d, M21-6, 34/30/25 neurons across 3 batches) reached 44.3%, 101.4%, and 110.4% "
                "of control (1.42x-3.44x over KD); Keuss's published active synapse number (Extended Data Fig. 11a) and dendritic synapse density (Extended Data Figs. 7c,d and 11b) "
                "non-recovery caveat is retained explicitly."
            ),
            "spillman_presynaptic_panel_nuance": (
                "In Spillman 2026 C9-FTD frontal synaptosomes (9/10 pure FTD, 1/10 FTD-MND; cortical C9-FTD compartment distinct from spinal sALS), "
                "UNC13A attenuation varies across normalization choices: author-normalized -0.250 (p=0.0502), author-normalized panel-8 median -0.077 (p=0.649), "
                "raw-pivot panel-8 median -0.205 (p=0.198), and SYP-only -0.347 (p=0.128), while two panel-8 SNARE references are significantly elevated in C9-FTD "
                "(SNAP25 +0.861 p=0.0123; VAMP2 +0.441 p=0.0187). NPTX2 panel-8 depletion (-1.002, p=0.0272) reflects n=5 C9-FTD vs 10 Ctrl detections "
                "(df=5.77; probable MNAR left-censoring in DIA-MS) and is null in homogenate (-0.469, p=0.197)."
            ),
            "rothstein_2025_source_qc_hold": (
                "Rothstein et al. 2025 (PMID:40753166) MOESM10 Figure 7a motor cortex source sheet contains bit-for-bit "
                "identical SYT7 CE and Truncated STMN2 values across all 14/14 sALS rows (while controls differ); set aside "
                "pending author clarification. Day-60 iPSN lines exhibit an all-or-nothing 7-marker cryptic-exon split "
                "(110/128 high on all 7 markers, 18/128 high on 0 markers, 0 mixed)."
            ),
            "trautwig_alb_compositional_confounding": (
                "In Trautwig 2025 healthy control CSF (n=72), ALB tracks C1q (r=+0.409, p=3.55e-4) and strongly anti-correlates "
                "with NPTX2 (r=-0.731, p=3.09e-13), NPTX1 (r=-0.723), and NPTXR (r=-0.752), reflecting both physiological BCSFB permeability (Q_Alb) "
                "and un-depleted TIC/median DIA-MS compositional closure. Under ALB adjustment (finite-df HC3 t-p), control (n=72, beta=-0.327, p=0.0907) "
                "and sALS (n=50, beta=-0.435, p=0.2507) slopes collapse; while C9orf72 (n=43) shows a within-group inverse slope after ALB (beta=-0.636, p=0.0246) "
                "and NPTX1+NPTXR (beta=-0.480, p=0.0382), neither sALS vs HC (+ALB interaction p=0.9406; base p=0.8618) nor C9orf72 vs HC (+ALB interaction "
                "beta=-0.309, p=0.3725; base p=0.8971) nor C9orf72 vs sALS (+ALB interaction p=0.4652) significantly differs in slope, requiring clinical sandwich immunoassays paired with Q_Alb."
            ),
            "frozen_evidence_ledger_ev_b1_001_superseded": (
                "Frozen historical evidence_ledger.csv row EV-B1-001 preserves its original archived text (zero frozen-ledger diffs); "
                "early Keuss 2026 attributions therein (~35.8%/~62.2%, 'patient iPSC-MNs', 'Fig. 4c-e p=0.052') are superseded prospectively "
                "by the corrected EALS-001 monograph and UPD-2026-12-12-08 (single healthy heterozygous line GM25256, >90% splicing / 30-50% protein in Fig. 3, "
                "Fig. 4d VGlut1 autaptic spinal iMN eEPSCs 44-110% of control, Fig. 4e cortical iNeuron optical Pr p=0.052)."
            ),
            "non_promoted_rank_and_eals014_guardrails": (
                "Preserved deterministic hurdle-first portfolio_sort_key alongside the live Evidence Basis toggle (0/58 shifts); "
                "kept EALS-014 (CHMP7/CHMP2B) in Tier 3 behind SUN1-CHMP7 PPI safety clearance (POM121 OE kept strictly as "
                "an in vitro upstream RNA comparator); confirmed Chakraborty 2026 PFKFB3/F2,6BP (PMID:41807755) is distinct "
                "from EALS-039 PFKP."
            ),
        },
        "citations_verified": cits_verified,
    }
    out_main = OUT_DIR / "run_p4_023_v2101_external_audit_verification.json"
    out_main.write_text(json.dumps(summary_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(json.dumps({
        "controls_passed": controls_ok,
        "published_benchmark_passed": pub_bench_ok,
        "brown_mc_or": round(brown_res["als_tdp_regions"]["Motor Cortex"]["or"], 4),
        "brown_mc_ci95": [round(brown_res["als_tdp_regions"]["Motor Cortex"]["ci_lo"], 3), round(brown_res["als_tdp_regions"]["Motor Cortex"]["ci_hi"], 3)],
        "spillman_m1_syn_unc13a_panel8": {k: round(v, 4) for k, v in spill_res["author_normalized_moesm1"]["Synaptosome_P2"]["genes"]["UNC13A"]["panel8_norm"].items() if k in ("diff", "se", "ci_lo", "ci_hi", "p_welch")},
        "spillman_m1_syn_nptx2_panel8": {k: round(v, 4) for k, v in spill_res["author_normalized_moesm1"]["Synaptosome_P2"]["genes"]["NPTX2"]["panel8_norm"].items() if k in ("diff", "se", "ci_lo", "ci_hi", "p_welch")},
        "trautwig_sals_inter_t_p": round(traut_res["hc3_finite_df_models"]["sALS_vs_HC_interaction_base"]["p_hc3_t"], 4),
        "trautwig_c9_alb_beta_t_p": [round(traut_res["hc3_finite_df_models"]["C9orf72_NPTX2_on_C1q_plus_ALB"]["beta"], 4), round(traut_res["hc3_finite_df_models"]["C9orf72_NPTX2_on_C1q_plus_ALB"]["p_hc3_t"], 4)],
        "trautwig_c9_nptx1r_beta_t_p": [round(traut_res["hc3_finite_df_models"]["C9orf72_NPTX2_on_C1q_plus_NPTX1_NPTXR"]["beta"], 4), round(traut_res["hc3_finite_df_models"]["C9orf72_NPTX2_on_C1q_plus_NPTX1_NPTXR"]["p_hc3_t"], 4)],
        "se_or_ci95_backfill_summary": summary_obj["se_or_ci95_backfill_summary"],
    }, indent=2))


if __name__ == "__main__":
    main()
