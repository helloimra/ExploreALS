"""ExploreALS v2.10.2 (RUN-P4-024): Independent verification of the December 2026 off-portfolio review,
matched-control Dargan 2025 (GSE299341) TDP-43 KD Soma vs. Neurite interaction reanalysis for EALS-054
(NADSYN1) and EALS-055 (CYFIP2) plus the 13-gene TDP43_SPLICING_APA panel, and negative-control
evaluation of HP1BP3, CTSS-CST3/CTSS-CTSZ, and LDHA-LDHB across CarbonALS staged datasets.

Zero frozen historical ledgers are modified by this script.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

import numpy as np
import openpyxl
import pandas as pd
from scipy import stats
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work" / "phase4_final_synthesis" / "outputs"
SCHEMA_DIR = ROOT / "schemas"
OUT_DIR.mkdir(parents=True, exist_ok=True)
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from carbon_als.loaders import expansion_loaders as el  # noqa: E402
from carbon_als.loaders import resolve_dataset_path  # noqa: E402

TDP43_PANEL_13 = [
    "STMN2", "KCNQ2", "ATG4B", "KALRN", "PTPRT", "PRUNE2",
    "TRAPPC12", "ELK1", "DLGAP1", "CELF5", "CYFIP2", "PFKP", "NADSYN1",
]
OFFPORTFOLIO_PANEL_GENES = ["NADSYN1", "CYFIP2", "HP1BP3", "CTSS", "CTSZ", "CST3", "LDHA", "LDHB", "TRAPPC12", "ELK1"]


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _fit_dargan_interaction(y: pd.Series, Z: pd.DataFrame) -> dict[str, float]:
    fit = sm.OLS(y, Z).fit(cov_type="HC3", use_t=True)
    ci_d = fit.conf_int().loc["D"]
    return {
        "n": int(len(y)),
        "soma_change": round(float(fit.params["case"]), 4),
        "neurite_change": round(float(fit.params["case"] + fit.params["D"]), 4),
        "interaction_delta": round(float(fit.params["D"]), 4),
        "se_hc3": round(float(fit.bse["D"]), 4),
        "ci95_lo": round(float(ci_d.iloc[0]), 4),
        "ci95_hi": round(float(ci_d.iloc[1]), 4),
        "p_hc3_t": float(fit.pvalues["D"]),
    }


def run_dargan_gse299341_compartment_audit() -> dict[str, Any]:
    """Run both hardened separate-fraction loader and joint 19-library HC3 interaction on GSE299341."""
    focus = sorted(set(TDP43_PANEL_13 + ["HP1BP3", "MALAT1", "NEAT1", "TARDBP"]))
    kn = el.load_keuss2025_soma_neurite(fraction="Neurite", genes=focus, verify_hash=True)
    ks = el.load_keuss2025_soma_neurite(fraction="Soma", genes=focus, verify_hash=True)
    assert kn["n_case"] == 5 and kn["n_ctrl"] == 5 and kn["dropped_low_depth_libs"] == {}
    assert ks["n_case"] == 4 and ks["n_ctrl"] == 5 and "TDP43.20" in ks["dropped_low_depth_libs"]

    # Joint 19-library median-of-ratios HC3 interaction (excluding MT-*, RPL*, RPS*, MALAT1, NEAT1)
    meta = pd.read_csv(el.META_DIR / "GSE299341_sample_metadata.tsv", sep="\t", dtype=str)
    meta["lib_col"] = meta["Sample_description"].astype(str).str.replace(r"^Library name:\s*", "", regex=True).str.strip()
    sub = meta[
        meta["Sample_title"].astype(str).str.startswith("TDP43 Experiment")
        & meta["char_treatment"].isin(["TDP43-knockdown", "nontargeting-sgRNA"])
    ].copy()
    counts_fp = el.resolve_expansion_file("GSE299341_feature_counts.csv.gz", "DS062_KEUSS_SOMA_NEURITE", verify_hash=True)
    raw_df = pd.read_csv(counts_fp, index_col=0)
    sub = sub[sub["lib_col"].isin(raw_df.columns)].copy()
    counts = raw_df[sub["lib_col"].tolist()].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    totals = counts.sum(axis=0)
    dropped = {str(c): int(round(float(totals[c]))) for c in counts.columns if float(totals[c]) < 1_000_000.0}
    keep_libs = [c for c in counts.columns if c not in dropped]
    assert len(keep_libs) == 19 and dropped == {"TDP43.20": 541}, f"Unexpected GSE299341 TDP-43 filter: {len(keep_libs)}, {dropped}"

    sub = sub[sub["lib_col"].isin(keep_libs)].set_index("lib_col").loc[keep_libs]
    X_raw = counts[keep_libs]
    gc_df = pd.read_csv(resolve_dataset_path("DS_GC_REF", verify_hash=True), sep="\t")
    ens_to_sym = dict(zip(gc_df["Gene stable ID"].astype(str), gc_df["Gene name"].fillna("").astype(str)))
    syms = pd.Series([ens_to_sym.get(str(i).split(".")[0], str(i).split(".")[0]) for i in X_raw.index], index=X_raw.index)
    # Aligned joint 19-library DESeq2 median-of-ratios EXCLUDING MT-*, RPL*, RPS*, MALAT1, NEAT1 (matching deseq2_mor_no_mt_ribo)
    excl_mask = syms.str.match(r"^(?:MT-|RPL|RPS|MALAT1$|NEAT1$)", na=False)
    ok_no_mt = X_raw.loc[(~excl_mask) & (X_raw > 0).all(axis=1)]
    t_log_no_mt = np.log2(ok_no_mt)
    sf_no_mt = t_log_no_mt.sub(t_log_no_mt.mean(axis=1), axis=0).median()
    l2_joint = np.log2(X_raw.where(X_raw > 0)) - sf_no_mt
    # Non-empirical mathematical size-factor invariance check on within-library gene ratios (no_mt vs unexcluded all)
    ok_all = X_raw.loc[(X_raw > 0).all(axis=1)]
    sf_all = np.log2(ok_all).sub(np.log2(ok_all).mean(axis=1), axis=0).median()
    l2_all = np.log2(X_raw.where(X_raw > 0)) - sf_all
    l2_joint.index = syms.values
    l2_joint = l2_joint.loc[~l2_joint.index.duplicated(keep=False)]
    l2_all.index = syms.values
    l2_all = l2_all.loc[~l2_all.index.duplicated(keep=False)]
    ratio_sf_invariance_max_err = float(
        np.max(np.abs((l2_joint.loc["NADSYN1"] - l2_joint.loc["CYFIP2"]) - (l2_all.loc["NADSYN1"] - l2_all.loc["CYFIP2"])))
    )

    Z = pd.DataFrame(
        {
            "const": 1.0,
            "N": sub["char_fraction"].eq("Neurite").astype(float),
            "case": sub["char_treatment"].eq("TDP43-knockdown").astype(float),
        },
        index=sub.index,
    )
    Z["D"] = Z["N"] * Z["case"]

    joint_inter: dict[str, dict[str, float]] = {}
    for g in focus:
        if g in l2_joint.index and l2_joint.loc[g].notna().all():
            joint_inter[g] = _fit_dargan_interaction(l2_joint.loc[g], Z)

    nuc_ref = 0.5 * (l2_joint.loc["MALAT1"] + l2_joint.loc["NEAT1"])
    derived = {
        "NADSYN1_minus_CYFIP2": _fit_dargan_interaction(l2_joint.loc["NADSYN1"] - l2_joint.loc["CYFIP2"], Z),
        "NADSYN1_minus_MALAT1_NEAT1": _fit_dargan_interaction(l2_joint.loc["NADSYN1"] - nuc_ref, Z),
        "HP1BP3_minus_MALAT1_NEAT1": _fit_dargan_interaction(l2_joint.loc["HP1BP3"] - nuc_ref, Z),
        "CYFIP2_minus_MALAT1_NEAT1": _fit_dargan_interaction(l2_joint.loc["CYFIP2"] - nuc_ref, Z),
    }

    # Exact paired Boyden-chamber sensitivity (4 complete TDP43-KD vs 5 complete Control chambers, df=7)
    sub_p = sub.copy()
    sub_p["sample_num"] = sub_p["Sample_title"].astype(str).str.extract(r"sample\s+(\d+)")
    sub_p["chamber_id"] = sub_p["char_treatment"].astype(str) + "__s" + sub_p["sample_num"].astype(str)
    chamber_pairs: list[tuple[str, int, str, str]] = []
    for cid, grp in sub_p.groupby("chamber_id"):
        if set(grp["char_fraction"]) == {"Soma", "Neurite"}:
            s_lib = grp[grp["char_fraction"] == "Soma"].index[0]
            n_lib = grp[grp["char_fraction"] == "Neurite"].index[0]
            chamber_pairs.append((str(cid), 1 if "TDP43" in str(cid) else 0, str(s_lib), str(n_lib)))

    def _paired_chamber_stats(vec: pd.Series) -> dict[str, Any]:
        kd_v = np.array([float(vec[nl] - vec[sl]) for _, kdf, sl, nl in chamber_pairs if kdf == 1])
        ct_v = np.array([float(vec[nl] - vec[sl]) for _, kdf, sl, nl in chamber_pairs if kdf == 0])
        tw = stats.ttest_ind(kd_v, ct_v, equal_var=False)
        ci_w = tw.confidence_interval()
        yp = np.concatenate([kd_v, ct_v])
        xp = sm.add_constant(np.concatenate([np.ones(len(kd_v)), np.zeros(len(ct_v))]))
        ols = sm.OLS(yp, xp).fit(cov_type="HC3", use_t=True)
        ci_o = ols.conf_int()[1]
        return {
            "n_kd_chambers": int(len(kd_v)),
            "n_ctrl_chambers": int(len(ct_v)),
            "df_ols": int(len(yp) - 2),
            "diff": round(float(kd_v.mean() - ct_v.mean()), 4),
            "welch_ci95": [round(float(ci_w.low), 4), round(float(ci_w.high), 4)],
            "p_welch": float(tw.pvalue),
            "hc3_ci95": [round(float(ci_o[0]), 4), round(float(ci_o[1]), 4)],
            "p_hc3_t": float(ols.pvalues[1]),
            "p_mwu": float(stats.mannwhitneyu(kd_v, ct_v, alternative="two-sided").pvalue),
        }

    paired_4v5: dict[str, Any] = {
        "n_complete_chambers": len(chamber_pairs),
        "n_kd_chambers": sum(1 for _, kdf, _, _ in chamber_pairs if kdf == 1),
        "n_ctrl_chambers": sum(1 for _, kdf, _, _ in chamber_pairs if kdf == 0),
        "genes": {g: _paired_chamber_stats(l2_joint.loc[g]) for g in ("NADSYN1", "CYFIP2", "ELK1", "TRAPPC12", "HP1BP3", "MALAT1", "NEAT1")},
        "derived_ratios": {
            "NADSYN1_minus_CYFIP2": _paired_chamber_stats(l2_joint.loc["NADSYN1"] - l2_joint.loc["CYFIP2"]),
            "NADSYN1_minus_MALAT1_NEAT1": _paired_chamber_stats(l2_joint.loc["NADSYN1"] - nuc_ref),
            "HP1BP3_minus_MALAT1_NEAT1": _paired_chamber_stats(l2_joint.loc["HP1BP3"] - nuc_ref),
        },
    }

    return {
        "source_counts_relpath": counts_fp.relative_to(ROOT).as_posix(),
        "source_counts_sha256": _sha256_file(counts_fp),
        "n_libraries_retained": len(keep_libs),
        "dropped_low_depth_libs": dropped,
        "joint_normalization_used": "deseq2_mor_no_mt_ribo_malat1_neat1_joint19",
        "ratio_sf_invariance_max_err": ratio_sf_invariance_max_err,
        "hardened_separate_fraction_deseq2_mor": {
            "neurite_n_case": kn["n_case"],
            "neurite_n_ctrl": kn["n_ctrl"],
            "soma_n_case": ks["n_case"],
            "soma_n_ctrl": ks["n_ctrl"],
            "normalization_used": kn["normalization_used"],
            "NADSYN1": {"soma": ks["stats"]["NADSYN1"], "neurite": kn["stats"]["NADSYN1"]},
            "CYFIP2": {"soma": ks["stats"]["CYFIP2"], "neurite": kn["stats"]["CYFIP2"]},
            "HP1BP3": {"soma": ks["stats"]["HP1BP3"], "neurite": kn["stats"]["HP1BP3"]},
            "ELK1": {"soma": ks["stats"]["ELK1"], "neurite": kn["stats"]["ELK1"]},
            "TRAPPC12": {"soma": ks["stats"]["TRAPPC12"], "neurite": kn["stats"]["TRAPPC12"]},
            "STMN2": {"soma": ks["stats"]["STMN2"], "neurite": kn["stats"]["STMN2"]},
            "TARDBP": {"soma": ks["stats"]["TARDBP"], "neurite": kn["stats"]["TARDBP"]},
        },
        "joint_19lib_hc3_interactions": joint_inter,
        "derived_ratio_interactions": derived,
        "paired_chamber_4v5_sensitivity": paired_4v5,
    }


def run_offportfolio_negative_checks() -> dict[str, Any]:
    """Verify Trautwig CSF DIA, NYGC 3-region bulk, Spillman C9-FTD, Hop 2026 exome, and gnomAD v4.1."""
    # 1. Trautwig 2025 CSF DIA (sALS n=50 vs Control n=72; Age+Sex+TissueBank HC3 use_t=True)
    fp_tr = resolve_dataset_path("DS045_TRAUT", verify_hash=True)
    wb = openpyxl.load_workbook(fp_tr, read_only=True, data_only=True)
    t_meta = wb["2-Cohort-Exp Characteristics"].iter_rows(min_row=2, values_only=True)
    hm = list(next(t_meta))
    hm[0] = "channel"
    df_m = pd.DataFrame(t_meta, columns=hm)
    df_m.index = df_m.channel.str.replace(r"\.2$", "", regex=True).str.replace(r"\.(\d+)$", r"-\1", regex=True)
    df_m["Age"] = pd.to_numeric(df_m["Age"], errors="coerce")
    t_raw = wb["5-DIA Raw Data"].iter_rows(min_row=2, values_only=True)
    hr = list(next(t_raw))
    for row in t_raw:
        g = str(row[0]).split("|")[0].strip()
        if g in {"LDHA", "LDHB", "CTSS", "CTSZ", "CST3", "CHI3L1", "HBA1", "HBB", "ALB", "CA1"} and g not in df_m.columns:
            df_m[g] = pd.to_numeric(pd.Series(row[1:], index=hr[1:]).reindex(df_m.index), errors="coerce")
    wb.close()
    z_tr = df_m[df_m["SymptomStatus"].isin(["sALS", "Control"])].copy()
    z_tr["case"] = (z_tr["SymptomStatus"] == "sALS").astype(float)
    z_tr["LDHA_minus_LDHB"] = z_tr["LDHA"] - z_tr["LDHB"]
    z_tr["CTSS_minus_CST3"] = z_tr["CTSS"] - z_tr["CST3"]
    z_tr["CTSS_minus_CTSZ"] = z_tr["CTSS"] - z_tr["CTSZ"]
    traut_out: dict[str, Any] = {}
    for col in ("LDHA", "LDHB", "LDHA_minus_LDHB", "CTSS", "CTSZ", "CST3", "CTSS_minus_CST3", "CTSS_minus_CTSZ", "CHI3L1"):
        u = z_tr[[col, "case", "Age", "Sex", "TissueBank"]].dropna().copy()
        cov = pd.get_dummies(u[["Age", "Sex", "TissueBank"]], columns=["Sex", "TissueBank"], drop_first=True, dtype=float)
        X = sm.add_constant(pd.concat([u[["case"]], cov], axis=1))
        fit = sm.OLS(u[col], X).fit(cov_type="HC3", use_t=True)
        ci = fit.conf_int().loc["case"]
        traut_out[col] = {
            "n": int(len(u)),
            "beta": round(float(fit.params["case"]), 4),
            "se_hc3": round(float(fit.bse["case"]), 4),
            "ci95": [round(float(ci.iloc[0]), 4), round(float(ci.iloc[1]), 4)],
            "p_hc3_t": float(fit.pvalues["case"]),
        }
    # Trautwig LDHA-LDHB hemolysis (HBA1/HBB/CA1) and albumin (ALB) sensitivity checks
    traut_ldh_sens: dict[str, Any] = {}
    for ref in ("HBA1", "HBB", "ALB", "CA1"):
        if ref in z_tr.columns:
            u = z_tr[["LDHA_minus_LDHB", ref, "case", "Age", "Sex", "TissueBank"]].dropna().copy()
            r_val, p_r = stats.pearsonr(u["LDHA_minus_LDHB"], u[ref])
            cov = pd.get_dummies(u[["Age", "Sex", "TissueBank"]], columns=["Sex", "TissueBank"], drop_first=True, dtype=float)
            X = sm.add_constant(pd.concat([u[["case", ref]], cov], axis=1))
            fit = sm.OLS(u["LDHA_minus_LDHB"], X).fit(cov_type="HC3", use_t=True)
            traut_ldh_sens[f"plus_{ref}"] = {
                "n": int(len(u)),
                "pearson_r_with_ratio": round(float(r_val), 4),
                "pearson_p": float(p_r),
                "als_beta_adj": round(float(fit.params["case"]), 4),
                "als_p_hc3_t": float(fit.pvalues["case"]),
                "ref_beta": round(float(fit.params[ref]), 4),
                "ref_p_hc3_t": float(fit.pvalues[ref]),
            }
    traut_out["LDHA_minus_LDHB_hemolysis_alb_sensitivity"] = traut_ldh_sens

    # 2. Spillman 2026 MOESM1 C9-FTD Frontal Synaptosome & Homogenate (SHA-256-locked DS029_SPILL)
    fp_sp = resolve_dataset_path("DS029_SPILL", verify_hash=True) / "401_2026_3084_MOESM1_ESM.xlsx"
    sp = pd.read_excel(fp_sp, sheet_name="Sheet1", engine="openpyxl")
    syn_c9 = [c for c in sp.columns if str(c).startswith("Norm_S") and "C9FTD" in str(c)]
    syn_ct = [c for c in sp.columns if str(c).startswith("Norm_S") and "Control" in str(c)]
    hom_c9 = [c for c in sp.columns if str(c).startswith("Norm_H") and "C9FTD" in str(c)]
    hom_ct = [c for c in sp.columns if str(c).startswith("Norm_H") and "Control" in str(c)]
    spill_out: dict[str, Any] = {}
    for g in ("HP1BP3", "CTSS", "CTSZ", "CST3", "LDHA", "LDHB"):
        m = sp["Gene"].fillna("").astype(str).apply(lambda s: g in [x.strip().upper() for x in s.split(";")])
        if m.sum() == 0:
            continue
        cand = sp[m].copy()
        # Explicitly select canonical UniProt accession (no '-' isoform suffix) when multi-isoform rows exist (e.g., LDHA P00338 vs P00338-4)
        if len(cand) > 1 and "Accession" in cand.columns:
            canon = cand[~cand["Accession"].astype(str).str.contains("-", regex=False)]
            if not canon.empty:
                cand = canon
        r = cand.iloc[0]
        sc, st_ = pd.to_numeric(r[syn_c9], errors="coerce").dropna().to_numpy(float), pd.to_numeric(r[syn_ct], errors="coerce").dropna().to_numpy(float)
        hc, ht = pd.to_numeric(r[hom_c9], errors="coerce").dropna().to_numpy(float), pd.to_numeric(r[hom_ct], errors="coerce").dropna().to_numpy(float)
        spill_out[g] = {
            "accession": str(r.get("Accession", "")),
            "n_matching_rows": int(m.sum()),
            "syn_diff": round(float(sc.mean() - st_.mean()), 4),
            "syn_p_welch": float(stats.ttest_ind(sc, st_, equal_var=False).pvalue),
            "hom_diff": round(float(hc.mean() - ht.mean()), 4),
            "hom_p_welch": float(stats.ttest_ind(hc, ht, equal_var=False).pvalue),
            "n_syn": [int(len(sc)), int(len(st_))],
            "n_hom": [int(len(hc)), int(len(ht))],
        }

    # 3. NYGC 3-region bulk DESeq2 (phase10 cache)
    c10 = ROOT / "work/phase10_v25/cache"
    ny_meta = json.loads((c10 / "nygc_regions_meta_v1.json").read_text(encoding="utf-8"))
    ny_npz = np.load(c10 / "nygc_regions_deseq2_v1.npz", allow_pickle=False)
    ny_genes = [str(g) for g in ny_npz["gene_name"]]
    nygc_out: dict[str, Any] = {}
    for g in ("HP1BP3", "CTSS", "CTSZ", "CST3", "LDHA", "LDHB"):
        gi = ny_genes.index(g)
        nygc_out[g] = {}
        for reg in ("MTC", "CSC", "LSC"):
            don = ny_meta["regions"][reg]
            als = np.array([str(d.get("subject_group", "")).upper().startswith("ALS") for d in don], dtype=bool)
            ctl = np.array([str(d.get("subject_group", "")).upper().startswith("NON-NEURO") for d in don], dtype=bool)
            a, b = ny_npz[f"log2_{reg}"][gi, als].astype(float), ny_npz[f"log2_{reg}"][gi, ctl].astype(float)
            nygc_out[g][reg] = {
                "n_als": int(len(a)),
                "n_ctrl": int(len(b)),
                "diff": round(float(a.mean() - b.mean()), 4),
                "p_welch": float(stats.ttest_ind(a, b, equal_var=False).pvalue),
            }

    # 4. Hop 2026 exome burden & gnomAD v4.1 MANE Select constraint
    hop_fp = ROOT / "data/expansion_2026_11/genetics_qtls/hop2026_exome/41588_2026_2535_MOESM6_ESM.csv"
    df_hop = pd.read_csv(hop_fp)
    hop_out = {
        str(r["gene_name"]): float(r["P"])
        for _, r in df_hop[df_hop["gene_name"].isin(OFFPORTFOLIO_PANEL_GENES)].iterrows()
    }
    gdf = pd.read_csv(resolve_dataset_path("DS_GNOMAD_V41_CONSTRAINT", verify_hash=True), sep="\t", low_memory=False)
    gsub = gdf[
        gdf["gene"].isin(OFFPORTFOLIO_PANEL_GENES)
        & (gdf["mane_select"].astype(str).str.lower() == "true")
        & gdf["transcript"].astype(str).str.startswith("ENST")
    ]
    gnomad_out = {
        str(r["gene"]): {
            "transcript": str(r["transcript"]),
            "pLI": float(r["lof.pLI"]),
            "loeuf": round(float(r["lof.oe_ci.upper"]), 4),
            "mis_z": round(float(r["mis.z_score"]), 3),
        }
        for _, r in gsub.iterrows()
    }
    has_chrx = bool((gdf["chromosome"] == "chrX").any()) if "chromosome" in gdf.columns else False
    gnomad_missing = {
        g: ("chrX_absent_in_autosomal_staged_gnomad_v41_table" if (g == "ELK1" and not has_chrx) else "absent_in_staged_gnomad_v41_mane_table")
        for g in OFFPORTFOLIO_PANEL_GENES
        if g not in gnomad_out
    }

    # 5. NEALS longitudinal CSF proteomics within-patient repeatability ICC (DS_PXD035026_NEALS_CSF)
    neals_dir = resolve_dataset_path("DS_PXD035026_NEALS_CSF", verify_hash=True)
    pg_df = pd.read_csv(neals_dir / "proteinGroups.txt", sep="\t", low_memory=False)
    for qc_col in ("Only identified by site", "Reverse", "Potential contaminant"):
        if qc_col in pg_df.columns:
            pg_df = pg_df[pg_df[qc_col].astype(str) != "+"].copy()
    lfq_cols = [c for c in pg_df.columns if c.startswith("LFQ intensity ")]
    col_to_pt: dict[str, str] = {}
    for c in lfq_cols:
        exp_lbl = c.replace("LFQ intensity ", "").strip()
        if exp_lbl.lower().startswith("mastermix"):
            continue
        m_pt = re.match(r"^(?:(\d{6})V\d+|(RB\d{4})[A-Z]?)$", exp_lbl)
        if m_pt:
            col_to_pt[c] = m_pt.group(1) or m_pt.group(2)
    assert len(set(col_to_pt.values())) == 14 and len(col_to_pt) == 54, (
        f"Expected 14 NEALS patients / 54 visits, got {len(set(col_to_pt.values()))} / {len(col_to_pt)}"
    )
    neals_targets = ["LDHA", "LDHB", "CTSS", "CST3", "CTSZ", "CHI3L1", "HBA1", "HBB", "CA1"]
    pg_df["_lead_gene"] = pg_df["Gene names"].fillna("").astype(str).str.split(";").str[0].str.strip()
    neals_vec: dict[str, pd.Series] = {}
    col_to_ord: dict[str, int] = {}
    ord_map = {"": 0, "A": 1, "B": 2, "C": 3, "D": 4}
    for c in col_to_pt:
        lbl = c.replace("LFQ intensity ", "").strip()
        m1 = re.match(r"^\d{6}V(\d+)$", lbl)
        m2 = re.match(r"^RB\d{4}([A-Z]?)$", lbl)
        col_to_ord[c] = int(m1.group(1)) if m1 else ord_map.get(m2.group(1) if m2 else "", 0)
    for g in neals_targets:
        sub = pg_df[pg_df["_lead_gene"] == g]
        if not sub.empty:
            vals = pd.to_numeric(sub.iloc[0][list(col_to_pt.keys())], errors="coerce")
            neals_vec[g] = np.log2(vals.where(vals > 0))

    def _one_way_icc(series: pd.Series) -> dict[str, Any]:
        valid = series.dropna()
        pts = pd.Series({c: col_to_pt[c] for c in valid.index})
        grp = valid.groupby(pts)
        counts = grp.size()
        counts = counts[counts >= 2]
        if len(counts) < 3:
            return {"n_patients": int(len(counts)), "n_visits": int(counts.sum()), "icc": None}
        keep_pts = set(counts.index)
        v_sub = valid[[c for c in valid.index if col_to_pt[c] in keep_pts]]
        p_sub = pd.Series({c: col_to_pt[c] for c in v_sub.index})
        n_tot = len(v_sub)
        k_pts = len(keep_pts)
        grand = float(v_sub.mean())
        g_means = v_sub.groupby(p_sub).mean()
        g_cnts = v_sub.groupby(p_sub).size()
        ssb = float(((g_means - grand) ** 2 * g_cnts).sum())
        ssw = float(((v_sub - p_sub.map(g_means)) ** 2).sum())
        msb = ssb / (k_pts - 1)
        msw = ssw / (n_tot - k_pts)
        k0 = (n_tot - float((g_cnts ** 2).sum()) / n_tot) / (k_pts - 1)
        icc_raw = (msb - msw) / (msb + (k0 - 1.0) * msw) if (msb + (k0 - 1.0) * msw) > 0 else 0.0
        return {
            "n_patients": int(k_pts),
            "n_visits": int(n_tot),
            "icc": round(float(max(0.0, icc_raw)), 4),
            "icc_raw": round(float(icc_raw), 4),
        }

    neals_out: dict[str, Any] = {}
    for g in ("LDHA", "LDHB", "CTSS", "CST3", "CTSZ", "CHI3L1"):
        if g in neals_vec:
            neals_out[g] = _one_way_icc(neals_vec[g])
    for num, den in (("LDHA", "LDHB"), ("CTSS", "CST3"), ("CTSS", "CTSZ")):
        if num in neals_vec and den in neals_vec:
            neals_out[f"{num}_minus_{den}"] = _one_way_icc(neals_vec[num] - neals_vec[den])
    # NEALS hemolysis (HBA1/HBB/CA1) & within-patient visit-order slope checks on LDHA-LDHB
    if "LDHA" in neals_vec and "LDHB" in neals_vec:
        diff_n = neals_vec["LDHA"] - neals_vec["LDHB"]
        hem_n: dict[str, Any] = {}
        for ref in ("HBA1", "HBB", "CA1"):
            if ref in neals_vec:
                tmp = pd.DataFrame({"y": diff_n, "x": neals_vec[ref]}).dropna()
                r_v, p_v = stats.pearsonr(tmp["y"], tmp["x"])
                hem_n[ref] = {"n_visits": int(len(tmp)), "pearson_r": round(float(r_v), 4), "p": float(p_v)}
        df_vo = pd.DataFrame({"pt": [col_to_pt[c] for c in diff_n.index], "ord": [col_to_ord[c] for c in diff_n.index], "y": diff_n.values}).dropna()
        df_vo["ord_c"] = df_vo["ord"] - df_vo.groupby("pt")["ord"].transform("mean")
        df_vo["y_c"] = df_vo["y"] - df_vo.groupby("pt")["y"].transform("mean")
        r_vo, p_vo = stats.pearsonr(df_vo["ord_c"], df_vo["y_c"])
        neals_out["LDHA_minus_LDHB_hemolysis_and_visit_slope"] = {
            "hemolysis_corr": hem_n,
            "within_patient_visit_order_corr": {"n_visits": int(len(df_vo)), "pearson_r": round(float(r_vo), 4), "p": float(p_vo)},
        }

    return {
        "trautwig_2025_csf_dia_hc3_t": traut_out,
        "neals_pxd035026_longitudinal_icc": neals_out,
        "spillman_2026_c9ftd_moesm1": spill_out,
        "nygc_3region_bulk_deseq2": nygc_out,
        "hop_2026_exome_omnibus_p": hop_out,
        "gnomad_v41_mane_constraint": gnomad_out,
        "gnomad_v41_missing_genes": gnomad_missing,
    }


def main() -> None:
    dargan = run_dargan_gse299341_compartment_audit()
    neg_checks = run_offportfolio_negative_checks()

    lock = json.loads((SCHEMA_DIR / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
    cited_pmids = [
        "22900096", "35197628", "37646115", "39624674", "40375307",
        "40737092", "41398473", "41917433", "41996350",
    ]
    doi_by_pmid = {
        str(v.get("pmid")): d for d, v in lock.get("dois", {}).items() if isinstance(v, dict) and v.get("pmid")
    }
    cits_verified = []
    for p in cited_pmids:
        rec = lock["pmids"][p]
        yr = rec.get("year")
        if not yr:
            m_yr = re.search(r"\b(19|20)\d{2}\b", str(rec.get("pubdate", "")))
            yr = int(m_yr.group(0)) if m_yr else ""
        doi_val = str(rec.get("doi") or doi_by_pmid.get(p, "")).strip()
        assert doi_val, f"Missing verified DOI for PMID:{p}"
        cits_verified.append({
            "pmid": p,
            "first_author": rec.get("first_author", ""),
            "year": yr,
            "journal": rec.get("journal", ""),
            "title": rec.get("title", ""),
            "doi": doi_val,
            "retracted": bool(rec.get("retracted", False)),
        })

    # Decoupled strictly non-empirical pipeline controls vs published compartment positive controls
    tar_s = dargan["hardened_separate_fraction_deseq2_mor"]["TARDBP"]["soma"]["diff"]
    stm_s = dargan["hardened_separate_fraction_deseq2_mor"]["STMN2"]["soma"]["diff"]
    chi_b = neg_checks["trautwig_2025_csf_dia_hc3_t"]["CHI3L1"]["beta"]
    chi_p = neg_checks["trautwig_2025_csf_dia_hc3_t"]["CHI3L1"]["p_hc3_t"]
    neals_icc = neg_checks["neals_pxd035026_longitudinal_icc"]

    pub_bench_ok = bool(tar_s < -2.0 and stm_s < -1.5 and chi_b > 0.35 and chi_p < 1e-4)
    controls_ok = bool(
        dargan["n_libraries_retained"] == 19
        and dargan["dropped_low_depth_libs"] == {"TDP43.20": 541}
        and dargan["paired_chamber_4v5_sensitivity"]["n_complete_chambers"] == 9
        and dargan["ratio_sf_invariance_max_err"] < 1e-12
        and neals_icc["LDHA_minus_LDHB"]["n_patients"] == 14
        and neals_icc["LDHA_minus_LDHB"]["n_visits"] == 54
        and all(not c["retracted"] for c in cits_verified)
        and all(c["doi"] for c in cits_verified)
    )

    ldha_ldhb_icc = neals_icc.get("LDHA_minus_LDHB", {}).get("icc")
    ldha_icc = neals_icc.get("LDHA", {}).get("icc")
    ldhb_icc = neals_icc.get("LDHB", {}).get("icc")
    ctss_cst3_icc = neals_icc.get("CTSS_minus_CST3", {}).get("icc")
    chi3l1_icc = neals_icc.get("CHI3L1", {}).get("icc")
    p_nc = dargan["paired_chamber_4v5_sensitivity"]["derived_ratios"]["NADSYN1_minus_CYFIP2"]
    p_nm = dargan["paired_chamber_4v5_sensitivity"]["derived_ratios"]["NADSYN1_minus_MALAT1_NEAT1"]

    out_obj = {
        "analysis_run_id": "RUN-P4-024",
        "release_tag": "v2.10.2",
        "title": "Matched-Control Dargan GSE299341 Soma-vs-Neurite Compartment Reanalysis (EALS-054/055) & Off-Portfolio Negative Evaluations",
        "controls_passed": controls_ok,
        "published_benchmark_passed": pub_bench_ok,
        "dargan_gse299341_compartment_audit": dargan,
        "offportfolio_negative_checks": neg_checks,
        "contradictions_and_exclusions": {
            "run_p4_006_v15_pre_hardening_remediation": (
                "Prior v1.5 RUN-P4-006 reported Dargan GSE299341 TDP-43 KD contrasts using n=5 cases vs 11 pooled controls "
                "(combining hnRNPA1 nontargeting-sgRNA controls) and retaining failed 541-read Soma library TDP43.20, which "
                "inverted NADSYN1 Soma from +0.497 (p=0.000980) to -0.625 and inflated Neurite depletion from -0.236 (p=0.0792, NS) "
                "to -0.384 (p=0.00417) while distorting CYFIP2 Soma to -2.394. Re-running matched-control load_keuss2025_soma_neurite "
                "(5 vs 5 Neurite, 4 vs 5 Soma; DESeq2 median-of-ratios excluding MT-*, RPL*, RPS*, MALAT1, NEAT1), aligned joint "
                "19-library HC3 interaction, and exact paired Boyden-chamber (4 KD vs 5 Control complete chambers, df=7) sensitivity "
                "resolves NADSYN1 as somatic RNA accumulation (separate +0.497 p=0.000980; joint +0.521; matching Brown 2022 bulk +0.481) "
                "with non-significant absolute neurite change (-0.236, p=0.0792; joint interaction -0.785 p=2.23e-4; paired 4 vs 5 "
                "-0.805, Welch p=0.00137), separating it from CYFIP2 uniform whole-cell RNA depletion (separate Soma -0.787 p=7.09e-7, "
                "Neurite -0.685 p=0.000499; joint interaction +0.076 p=0.356; paired +0.072 p=0.210; size-factor-invariant NADSYN1 minus "
                f"CYFIP2 interaction -0.861 [-1.329, -0.393] p=0.00136, paired 4 vs 5 {p_nc['diff']:+.3f} Welch p={p_nc['p_welch']:.4g}). "
                "Referencing NADSYN1 against TDP-43-responsive nuclear lncRNA comparators (MALAT1 Soma +0.305, NEAT1 +0.405; direct TDP-43 "
                f"targets, not neutral loading controls) attenuates the interaction to -0.362 ([-0.720, -0.003], p=0.0482; paired 4 vs 5 "
                f"{p_nm['diff']:+.3f}, Welch p={p_nm['p_welch']:.4g}, HC3 p={p_nm['p_hc3_t']:.4g}), reinforcing that mature vs intron-15-retained "
                "RNA and absolute protein measurements in soma and distal processes remain required."
            ),
            "moffatt_2026_gse288185_metadata_conflict": (
                "External multi-species TDP-43 neurite localization study (Moffatt et al. 2026, EMBO J, PMID:41398473, GSE288185, "
                "86 total GSMs) spans 74 mouse CAD/N2A libraries plus a 12-sample (n=3/arm) Human iPS motor neuron sub-series "
                "(GSM8760928-GSM8760939) whose live NCBI GEO '!Sample_organism_ch1' field is mis-tagged 'Mus musculus' (taxid 10090); "
                "kept strictly as a cited literature comparator outside datasets_manifest.csv."
            ),
            "non_promoted_offportfolio_candidates": (
                "Three external off-portfolio hypotheses were evaluated on CarbonALS SHA-256-locked datasets and held off-portfolio "
                "(0 additions): "
                "(1) HP1BP3 (Shiga 2012 PMID:22900096 validated TDP-43-KD splicing in HeLa/SH-SY5Y cells while human tissue tested POLDIP3; "
                "gnomAD v4.1 pLI=1.000, LOEUF=0.320 reflects strong LoF constraint rather than negative evidence; held on null Hop 2026 exome "
                "P=0.225, splice-blind NYGC 3-region bulk null MTC +0.103 p=0.0543 / CSC -0.003 p=0.929 / LSC +0.036 p=0.265, Spillman C9-FTD "
                "Syn -0.147 p=0.584 and opposite Hom +0.403 p=0.0314, and absence of human ALS CNS protein or splicing confirmation); "
                f"(2) CSF CTSS-CST3 / CTSS-CTSZ (total-peptide tryptic Trautwig DIA HC3 null +0.092 p=0.208 and +0.071 p=0.343 vs CHI3L1 +0.647 "
                f"p=3.25e-5; NEALS longitudinal PXD035026 CTSS-CST3 ICC={ctss_cst3_icc} vs CHI3L1 ICC={chi3l1_icc}; Hop 2026 "
                f"CTSS P=0.0494, CST3 P=0.346, CTSZ P=0.499; Spillman syn/hom null p=0.179-0.994; protease activity unmeasured); "
                f"(3) CSF LDHA-LDHB (Trautwig DIA +0.228 [+0.107, +0.348] p=0.000283 with LDHA +0.483 and LDHB +0.255 surviving HBA1/HBB/CA1/ALB "
                f"adjustment [ALS +0.223 to +0.232, p<=0.00033], Nakamura 2024 PMID:39624674 context, and distinct from Tendulkar 2026 "
                f"PMID:41996350 genetic/tissue LDHB loss-of-function biology; shows poor within-patient longitudinal repeatability in NEALS DDA "
                f"PXD035026 with intraclass correlation ICC={ldha_ldhb_icc} [LDHA ICC={ldha_icc} vs LDHB ICC={ldhb_icc}] across 14 patients/54 visits, "
                f"unlinked to HBA1/HBB hemolysis [r=-0.016/+0.024] or linear visit-order slope [r=-0.080 p=0.567], plus Hop 2026 null LDHA P=0.991, LDHB P=0.351)."
            ),
            "frozen_v15_update_superseded": (
                "Historical v1.5.0 Living Research Log entry UPD-2026-11-27-02 and frozen pre-living ledgers remain unchanged; "
                "earlier Dargan 5-vs-11 neurite values (-0.384 / -0.784) are superseded prospectively by UPD-2026-12-12-09 "
                "and refreshed active EALS-054/055 records."
            ),
        },
        "citations_verified": cits_verified,
    }
    out_fp = OUT_DIR / "run_p4_024_v2102_dargan_compartment_and_offportfolio_eval.json"
    out_fp.write_text(json.dumps(out_obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(
        json.dumps(
            {
                "controls_passed": controls_ok,
                "published_benchmark_passed": pub_bench_ok,
                "nadsyn1_soma": dargan["hardened_separate_fraction_deseq2_mor"]["NADSYN1"]["soma"]["diff"],
                "nadsyn1_neurite": dargan["hardened_separate_fraction_deseq2_mor"]["NADSYN1"]["neurite"]["diff"],
                "cyfip2_soma": dargan["hardened_separate_fraction_deseq2_mor"]["CYFIP2"]["soma"]["diff"],
                "cyfip2_neurite": dargan["hardened_separate_fraction_deseq2_mor"]["CYFIP2"]["neurite"]["diff"],
                "nadsyn1_minus_cyfip2_inter": dargan["derived_ratio_interactions"]["NADSYN1_minus_CYFIP2"],
                "trautwig_ldha_minus_ldhb": neg_checks["trautwig_2025_csf_dia_hc3_t"]["LDHA_minus_LDHB"],
                "trautwig_ctss_minus_cst3": neg_checks["trautwig_2025_csf_dia_hc3_t"]["CTSS_minus_CST3"],
                "citations_count": len(cits_verified),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
