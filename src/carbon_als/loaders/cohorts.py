"""Battle-tested, donor-aware dataset loaders for CarbonALS Phase 2+."""

from __future__ import annotations

import gzip
from pathlib import Path
import re
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from .guards import (
    assert_contrast_pair,
    assert_modality,
    assert_unique_donors,
    numeric_clean,
    read_xlsx_sparse_safe,
    resolve_col,
    resolve_dataset_path,
)


def load_brown2022_splicing(genes: list[str] | None = None) -> dict[str, Any]:
    """Load Brown et al. 2022 (DS_CRYPTIC) MAJIQ splice junctions, RNA-seq, and Ribo-seq."""
    cdir = resolve_dataset_path("DS_CRYPTIC", verify_hash=True)
    junc = pd.read_csv(cdir / "Brown2022_41586_2022_4436_MOESM11_ESM.csv")
    rna = pd.read_csv(cdir / "Brown2022_41586_2022_4436_MOESM12_ESM.csv")
    ribo = pd.read_csv(cdir / "Brown2022_41586_2022_4436_MOESM13_ESM.csv")
    if genes is not None:
        gset = set(genes)
        junc = junc[junc[resolve_col(junc, "gene_name")].isin(gset)].copy()
        rna = rna[rna[resolve_col(rna, "gene_name")].isin(gset)].copy()
        ribo = ribo[ribo[resolve_col(ribo, "gene_name")].isin(gset)].copy()
    return {
        "dataset_id": "DS_CRYPTIC",
        "splicing_modality": assert_modality("RNA_SPLICING_MAJIQ", "DS_CRYPTIC"),
        "rnaseq_modality": assert_modality("RNASEQ_DESEQ2", "DS_CRYPTIC"),
        "riboseq_modality": assert_modality("RIBOSEQ_DESEQ2", "DS_CRYPTIC"),
        "junctions_df": junc,
        "rnaseq_df": rna,
        "riboseq_df": ribo,
    }


def load_bye2025_screen() -> pd.DataFrame:
    """Recompute Bye et al. 2025 (DS005_BYE) 107-drug x 16-sALS-donor paired screen statistics."""
    bye_path = resolve_dataset_path("DS005_BYE", verify_hash=True)
    t12 = read_xlsx_sparse_safe(bye_path, "Table 12", header_row_1based=3)
    drug_col = resolve_col(t12, "Active Ingredient")
    donor_cols = [resolve_col(t12, f"SALS {i}") for i in range(1, 17)]
    assert_unique_donors(donor_cols, "DS005_BYE Table 12")
    t12 = t12[t12[drug_col].notna()].copy()
    t12[drug_col] = t12[drug_col].astype(str).str.strip()
    for dc in donor_cols:
        t12[dc] = pd.to_numeric(t12[dc], errors="coerce")
    dmso = t12.loc[t12[drug_col] == "DMSO", donor_cols].iloc[0].to_numpy(dtype=float)
    active = t12.loc[~t12[drug_col].isin(["DMSO", "Untreated"])].copy()
    assert len(active) == 107, f"Expected 107 active drugs, got {len(active)}"
    rows: list[dict[str, Any]] = []
    for _, r in active.iterrows():
        vals = r[donor_cols].to_numpy(dtype=float)
        m = np.isfinite(vals) & np.isfinite(dmso)
        diff = vals[m] - dmso[m]
        t_res = stats.ttest_1samp(diff, popmean=0.0)
        w_res = stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided", method="exact")
        rows.append({
            "drug": str(r[drug_col]),
            "modality": assert_modality("IPSC_MN_SURVIVAL_DAYS", "DS005_BYE"),
            "n_donors": int(m.sum()),
            "mean_paired_dmso_days": float(np.mean(diff)),
            "t_stat_paired": float(t_res.statistic),
            "p_ttest_2s": float(t_res.pvalue),
            "p_wilcoxon_exact_2s": float(w_res.pvalue),
        })
    df = pd.DataFrame(rows).sort_values("mean_paired_dmso_days", ascending=False).reset_index(drop=True)
    df["rank_107"] = np.arange(1, len(df) + 1)
    df["q_bh_107_ttest_2s"] = multipletests(df["p_ttest_2s"], method="fdr_bh")[1]
    return df


def load_spillman2026_fractions(genes: list[str]) -> dict[str, dict[str, Any]]:
    """Load Spillman 2026 (DS029_SPILL) strictly separating MOESM1 DIA protein fractions from MOESM2 RNA-seq."""
    p29 = resolve_dataset_path("DS029_SPILL", verify_hash=True)
    m1 = pd.read_excel(p29 / "401_2026_3084_MOESM1_ESM.xlsx")
    m2_hom = pd.read_excel(p29 / "401_2026_3084_MOESM2_ESM.xlsx", sheet_name="Homogenate", skiprows=1, index_col=0)
    m2_syn = pd.read_excel(p29 / "401_2026_3084_MOESM2_ESM.xlsx", sheet_name="Synaptosome", skiprows=1, index_col=0)
    syn_ctl = [c for c in m1.columns if c.startswith("Norm_S") and "Synapt_FRCTX_Control" in c]
    syn_c9 = [c for c in m1.columns if c.startswith("Norm_S") and "Synapt_FRCTX_C9FTD" in c]
    hom_ctl = [c for c in m1.columns if c.startswith("Norm_H") and "Homogenate_FRCTX_Control" in c]
    hom_c9 = [c for c in m1.columns if c.startswith("Norm_H") and "Homogenate_FRCTX_C9FTD" in c]
    assert_unique_donors([re.sub(r"^Norm_S", "S_", c) for c in syn_ctl + syn_c9], "DS029_SPILL Synaptosome")
    assert_unique_donors([re.sub(r"^Norm_H", "H_", c) for c in hom_ctl + hom_c9], "DS029_SPILL Homogenate")
    assert_contrast_pair(
        m1[resolve_col(m1, "Log2Ratios_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control")],
        m1[syn_c9].apply(pd.to_numeric, errors="coerce").mean(axis=1),
        m1[syn_ctl].apply(pd.to_numeric, errors="coerce").mean(axis=1),
        tol=1e-2,
    )
    gcol1 = resolve_col(m1, "Gene")
    out: dict[str, dict[str, Any]] = {}
    for sym in genes:
        rec: dict[str, Any] = {}
        r1 = m1[m1[gcol1].fillna("").astype(str).str.split(";").apply(lambda x: sym in x)]
        if not r1.empty:
            row = r1.iloc[0]
            for key, c_cols, d_cols, l_col, p_col, q_col in [
                ("synaptosome_protein", syn_ctl, syn_c9, "Log2Ratios_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control", "pVal_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control", "pAdj_Synapt_FRCTX_C9FTD.Synapt_FRCTX_Control"),
                ("homogenate_protein", hom_ctl, hom_c9, "Log2Ratios_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control", "pVal_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control", "pAdj_Homogenate_FRCTX_C9FTD.Homogenate_FRCTX_Control"),
            ]:
                cv, dv = numeric_clean(row[c_cols]), numeric_clean(row[d_cols])
                rec[key] = {
                    "modality": assert_modality("PROTEOMICS_DIA", "DS029_SPILL"),
                    "n_c9ftd": int(len(dv)),
                    "n_ctrl": int(len(cv)),
                    "log2fc": float(row[resolve_col(m1, l_col)]),
                    "p_value": float(row[resolve_col(m1, p_col)]),
                    "padj": float(row[resolve_col(m1, q_col)]),
                }
        for rkey, df2 in [("homogenate_rnaseq", m2_hom), ("synaptosome_rnaseq", m2_syn)]:
            r2 = df2[df2[resolve_col(df2, "gene_name")].astype(str) == sym]
            if not r2.empty:
                rw2 = r2.iloc[0]
                rec[rkey] = {
                    "modality": assert_modality("RNASEQ_DESEQ2", "DS029_SPILL_MOESM2"),
                    "log2fc": float(rw2[resolve_col(df2, "log2FoldChange")]),
                    "p_value": float(rw2[resolve_col(df2, "pvalue")]),
                    "padj": float(rw2[resolve_col(df2, "padj")]),
                }
        out[sym] = rec
    return out


CONLON2018_PUBLISHED_SIGN_ORIENTATION: dict[str, str] = {
    "ALShigh": "INVERTED_REF_MINUS_CASE",
    "ALSlow": "INVERTED_REF_MINUS_CASE",
    "C9": "INVERTED_REF_MINUS_CASE",
    "FTD": "CONCORDANT_CASE_MINUS_REF",
}


def _strip_conlon_ratio_coord(raw_idx: str) -> str:
    return re.sub(r":clu_\d+[+-]?$", "", str(raw_idx).strip().strip('"'))


def _strip_conlon_sig_coord(raw_idx: str) -> tuple[str, str]:
    toks = str(raw_idx).strip().strip('"').split()
    coord = toks[0] if toks else ""
    gene = toks[1] if len(toks) > 1 else ""
    return coord, gene


def load_conlon2018_leafcutter(
    junctions: list[str] | None = None,
    *,
    data_dir: Path | None = None,
    verify_hash: bool = True,
    include_sod1_pooled: bool = False,
    exclude_internal_k: bool = False,
) -> dict[str, Any]:
    """Load Conlon et al. 2018 (DS_GSE116622_CONLON, PMID:30003873) cerebellum LeafCutter splicing.

    Guardrails enforced automatically:
      1. Exact 1-to-1 sample-header bijection between GSE116622_series_matrix.txt.gz
         (!Sample_description) and raw GSE116622_DS_leafcutter.ratios (77/77 libraries).
      2. Raw donor-level deltaPSI computed strictly as (Case_mean - pure_Control_mean)
         from DS_leafcutter.ratios, preventing naive reading of sig.junctions.padj01 where
         LeafCutter R alphabetical factor ordering inverts ALShigh, ALSlow, and C9 (Ref - Case)
         while keeping FTD concordant (FTD - Ref).
      3. Keeps SOD1 (n=5) separate from pure Control (n=6) by default (optional
         include_sod1_pooled=True additionally reports Group - [Control+SOD1] diagnostics to
         reproduce Conlon 2018's pooled reference), flags internal-k reference libraries
         (EC22-internal-k, EC34-internal-k), and counts sig.junctions rows absent from raw ratios.
    """
    cdir = Path(data_dir) if data_dir is not None else resolve_dataset_path("DS_GSE116622_CONLON", verify_hash=verify_hash)
    sm_path = cdir / "GSE116622_series_matrix.txt.gz"
    rat_path = cdir / "GSE116622_DS_leafcutter.ratios_Conlon_et_al_2018.txt.gz"
    sig_path = cdir / "GSE116622_sig.junctions.padj01.sorted_by_max_deltapsi_Conlon_et_al_2018.txt.gz"

    # 1. Read raw ratios header first so we pick the exact matching !Sample_description row
    with gzip.open(rat_path, "rt", encoding="utf-8") as fh:
        rat_hdr_toks = [t.strip().strip('"') for t in fh.readline().rstrip("\r\n").split()]
    rat_col_set = set(rat_hdr_toks)

    desc_rows: list[list[str]] = []
    char_rows: list[list[str]] = []
    with gzip.open(sm_path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("!Sample_description"):
                parts = [p.strip().strip('"') for p in line.rstrip("\r\n").split("\t")[1:]]
                desc_rows.append(parts)
            elif line.startswith("!Sample_characteristics_ch1"):
                parts = [p.strip().strip('"') for p in line.rstrip("\r\n").split("\t")[1:]]
                char_rows.append(parts)

    best_desc: list[str] | None = None
    best_ov = -1
    for dr in desc_rows:
        ov = len(set(dr) & rat_col_set)
        if ov > best_ov:
            best_ov = ov
            best_desc = dr
    if best_desc is None or best_ov != len(rat_hdr_toks) or len(best_desc) != len(rat_hdr_toks):
        raise ValueError(
            f"DS_GSE116622_CONLON sample bijection failed: matched {best_ov}/{len(rat_hdr_toks)} columns"
        )
    assert_unique_donors(best_desc, "DS_GSE116622_CONLON series_matrix")

    group_vals: list[str] | None = None
    tissue_vals: list[str] | None = None
    for cr in char_rows:
        if len(cr) != len(best_desc):
            continue
        low0 = cr[0].lower()
        if low0.startswith("sample group:"):
            group_vals = [x.split(":", 1)[1].strip() if ":" in x else x.strip() for x in cr]
        elif low0.startswith("tissue:"):
            tissue_vals = [x.split(":", 1)[1].strip() if ":" in x else x.strip() for x in cr]
    if group_vals is None:
        raise ValueError("DS_GSE116622_CONLON missing 'sample group:' in series_matrix")

    sample_to_group = dict(zip(best_desc, group_vals))
    group_to_samples: dict[str, list[str]] = {}
    internal_k_samples: list[dict[str, str]] = []
    for sid, grp in sample_to_group.items():
        if "internal-k" in sid.lower():
            internal_k_samples.append({"sample_id": sid, "group": grp})
            if exclude_internal_k:
                continue
        group_to_samples.setdefault(grp, []).append(sid)

    if "Control" not in group_to_samples or len(group_to_samples["Control"]) == 0:
        raise ValueError("DS_GSE116622_CONLON missing pure Control samples")

    # 2. Parse published sig.junctions.padj01 FIRST (R write.table: 4 numeric cols + 'coord GENE' row index)
    #    Parsing sig_all first enables computing the exact genome-wide sign_audit across all 49,793
    #    overlapping junctions even when the caller passes a small `junctions` subset for per-junction output.
    wanted_set = set(junctions) if junctions is not None else None
    sig_all: dict[str, dict[str, Any]] = {}
    n_sig_total = 0
    with gzip.open(sig_path, "rt", encoding="utf-8") as fh:
        sig_cols = [t.strip().strip('"') for t in fh.readline().rstrip("\r\n").split()]
        for line in fh:
            s = line.rstrip("\r\n")
            if not s:
                continue
            toks = s.split()
            if len(toks) < len(sig_cols) + 1:
                continue
            num_strs = toks[-len(sig_cols):]
            idx_str = " ".join(toks[:-len(sig_cols)])
            coord, gene = _strip_conlon_sig_coord(idx_str)
            n_sig_total += 1
            sig_all[coord] = {
                "gene": gene,
                **{col: float(v) for col, v in zip(sig_cols, num_strs)},
            }

    # 3. Stream raw DS_leafcutter.ratios ONCE, accumulating exact genome-wide sign_audit pairs on
    #    sig_all overlap and retaining full donor arrays only for `wanted_set` (or all rows if None).
    ratio_rows: dict[str, np.ndarray] = {}
    n_ratio_junctions = 0
    sig_matched_in_ratios = 0
    n_samples = len(rat_hdr_toks)
    col_idx = {sid: i for i, sid in enumerate(rat_hdr_toks)}
    ctl_idx = [col_idx[s] for s in group_to_samples["Control"]]
    sod_idx = [col_idx[s] for s in group_to_samples.get("SOD1", [])]
    pool_idx = ctl_idx + sod_idx
    pub_cols = ("ALShigh", "ALSlow", "C9", "FTD")
    pub_grp_idx = {
        c: [col_idx[s] for s in group_to_samples[c]]
        for c in pub_cols
        if c in group_to_samples
    }
    pub_vals_by_col: dict[str, list[float]] = {c: [] for c in pub_cols}
    raw_ctl_by_col: dict[str, list[float]] = {c: [] for c in pub_cols}
    raw_pool_by_col: dict[str, list[float]] = {c: [] for c in pub_cols}

    with gzip.open(rat_path, "rt", encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            parts = line.rstrip("\r\n").split()
            if len(parts) != n_samples + 1:
                continue
            coord = _strip_conlon_ratio_coord(parts[0])
            n_ratio_junctions += 1
            srec = sig_all.get(coord)
            need_array = (wanted_set is None) or (coord in wanted_set)
            if srec is not None:
                sig_matched_in_ratios += 1
            if not need_array and srec is None:
                continue
            val_strs = parts[1:]
            arr = np.array(
                [np.nan if v.upper() in ("NA", "NAN") else float(v) for v in val_strs],
                dtype=np.float64,
            )
            if need_array:
                ratio_rows[coord] = arr
            if srec is not None:
                c_arr = arr[ctl_idx]
                c_fin = c_arr[np.isfinite(c_arr)]
                if c_fin.size > 0:
                    c_mean = float(np.mean(c_fin))
                    p_mean: float | None = None
                    if include_sod1_pooled and pool_idx:
                        p_arr = arr[pool_idx]
                        p_fin = p_arr[np.isfinite(p_arr)]
                        p_mean = float(np.mean(p_fin)) if p_fin.size else float("nan")
                    for pub_col, grp_idx in pub_grp_idx.items():
                        pv = srec.get(pub_col, 0.0)
                        if pv == 0.0:
                            continue
                        g_arr = arr[grp_idx]
                        g_fin = g_arr[np.isfinite(g_arr)]
                        if g_fin.size == 0:
                            continue
                        g_mean = float(np.mean(g_fin))
                        pub_vals_by_col[pub_col].append(float(pv))
                        raw_ctl_by_col[pub_col].append(g_mean - c_mean)
                        if include_sod1_pooled and pool_idx:
                            raw_pool_by_col[pub_col].append(
                                g_mean - p_mean if (p_mean is not None and np.isfinite(p_mean)) else float("nan")
                            )

    n_sig_missing_from_ratios = len(sig_all) - sig_matched_in_ratios

    # 4. Global sign-inversion diagnostic across all overlapping sig_all & ratio junctions
    sign_audit: dict[str, dict[str, Any]] = {}
    for pub_col in pub_cols:
        pub_vals = pub_vals_by_col[pub_col]
        raw_ctl_diffs = raw_ctl_by_col[pub_col]
        raw_pool_diffs = raw_pool_by_col[pub_col]
        if len(pub_vals) >= 2:
            pv_a = np.asarray(pub_vals, dtype=float)
            rc_a = np.asarray(raw_ctl_diffs, dtype=float)
            opp_ctl = int(np.sum((pv_a * rc_a) < 0))
            r_pure = round(float(np.corrcoef(pv_a, rc_a)[0, 1]), 6)
            expected_orient = CONLON2018_PUBLISHED_SIGN_ORIENTATION[pub_col]
            if pv_a.size >= 10:
                if expected_orient == "INVERTED_REF_MINUS_CASE" and not (r_pure < 0):
                    raise AssertionError(
                        f"DS_GSE116622_CONLON sign orientation mismatch on {pub_col}: expected r<0, got {r_pure}"
                    )
                if expected_orient == "CONCORDANT_CASE_MINUS_REF" and not (r_pure > 0):
                    raise AssertionError(
                        f"DS_GSE116622_CONLON sign orientation mismatch on {pub_col}: expected r>0, got {r_pure}"
                    )
            rec_a: dict[str, Any] = {
                "n_nonzero_sig": int(pv_a.size),
                "pearson_r_vs_case_minus_pure_ctl": r_pure,
                "opposite_sign_vs_pure_ctl_count": opp_ctl,
                "opposite_sign_vs_pure_ctl_pct": round(100.0 * opp_ctl / pv_a.size, 2),
                "published_orientation": expected_orient,
            }
            if include_sod1_pooled and raw_pool_diffs:
                rp_a = np.asarray(raw_pool_diffs, dtype=float)
                m_ok = np.isfinite(rp_a)
                if m_ok.sum() >= 2:
                    opp_p = int(np.sum((pv_a[m_ok] * rp_a[m_ok]) < 0))
                    rec_a["pearson_r_vs_case_minus_ctl_plus_sod1"] = round(
                        float(np.corrcoef(pv_a[m_ok], rp_a[m_ok])[0, 1]), 6
                    )
                    rec_a["opposite_sign_vs_ctl_plus_sod1_pct"] = round(100.0 * opp_p / int(m_ok.sum()), 2)
            sign_audit[pub_col] = rec_a

    # Per-junction donor-level table (only populated when junctions filter is provided)
    junction_summaries: dict[str, dict[str, Any]] = {}
    if junctions is not None:
        for coord in junctions:
            if coord not in ratio_rows:
                junction_summaries[coord] = {"present_in_ratios": False, "published_sig": sig_all.get(coord)}
                continue
            arr = ratio_rows[coord]
            c_fin = arr[ctl_idx][np.isfinite(arr[ctl_idx])]
            c_mean = float(np.mean(c_fin)) if c_fin.size else float("nan")
            grp_stats: dict[str, Any] = {}
            for grp in ("Control", "SOD1", "ALShigh", "ALSlow", "C9", "FTD", "ungrouped ALS", "ungrouped FTD"):
                if grp not in group_to_samples:
                    continue
                g_idx = [col_idx[s] for s in group_to_samples[grp]]
                g_fin = arr[g_idx][np.isfinite(arr[g_idx])]
                g_mean = float(np.mean(g_fin)) if g_fin.size else float("nan")
                entry: dict[str, Any] = {
                    "n": int(g_fin.size),
                    "mean_psi": round(g_mean, 6) if np.isfinite(g_mean) else None,
                    "raw_dpsi_case_minus_pure_ctl": (
                        round(g_mean - c_mean, 6) if (np.isfinite(g_mean) and np.isfinite(c_mean)) else None
                    ),
                }
                if grp != "Control" and g_fin.size >= 2 and c_fin.size >= 2:
                    entry["mwu_p_vs_pure_ctl"] = float(stats.mannwhitneyu(g_fin, c_fin, alternative="two-sided").pvalue)
                if include_sod1_pooled and grp not in ("Control", "SOD1") and pool_idx:
                    p_fin = arr[pool_idx][np.isfinite(arr[pool_idx])]
                    if p_fin.size and np.isfinite(g_mean):
                        entry["raw_dpsi_case_minus_ctl_plus_sod1"] = round(g_mean - float(np.mean(p_fin)), 6)
                grp_stats[grp] = entry
            junction_summaries[coord] = {
                "present_in_ratios": True,
                "published_sig": sig_all.get(coord),
                "published_sign_orientation": dict(CONLON2018_PUBLISHED_SIGN_ORIENTATION),
                "raw_groups": grp_stats,
            }

    return {
        "dataset_id": "DS_GSE116622_CONLON",
        "modality": assert_modality("RNA_SPLICING_LEAFCUTTER", "DS_GSE116622_CONLON"),
        "n_samples_matched": n_samples,
        "group_counts": {k: len(v) for k, v in sorted(group_to_samples.items())},
        "tissue_counts": (
            {t: tissue_vals.count(t) for t in sorted(set(tissue_vals))} if tissue_vals else {}
        ),
        "internal_k_samples": internal_k_samples,
        "n_ratio_junctions": n_ratio_junctions,
        "n_sig_junctions_total": n_sig_total,
        "n_sig_missing_from_ratios": n_sig_missing_from_ratios,
        "published_sign_orientation": dict(CONLON2018_PUBLISHED_SIGN_ORIENTATION),
        "sign_audit": sign_audit,
        "junctions": junction_summaries,
    }
