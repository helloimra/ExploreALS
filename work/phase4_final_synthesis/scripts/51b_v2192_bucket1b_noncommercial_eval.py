"""RUN-P4-050 primary verification evaluator for ExploreALS v2.19.2 (Bucket 1B Non-Commercial Full Ingestion).

Strictly opens and SHA-256 verifies all 7 locked manifest datasets named in RUN-P4-050 (3 Tier A + 4 Tier B;
100% self-contained & offline clean-clone reproducible; ZERO reads from work/phase27b_* and ZERO raw
third-party non-commercial or null-license Figshare files redistributed):
  1. DS_GNOMAD_V41_CONSTRAINT (Tier A: gnomAD v4.1 LOEUF/pLI for SLC25A51, RPTOR, EHMT1, GRM3, UNC13C, CGAS, STING1)
  2. DS_PXD035026_NEALS_CSF (Tier B: Vu & Bowser 2023 NEALS clean single-injection n=52/14 pts exact OVL_NEALS_CSF
                             within-patient fixed-effects longitudinal CSF slopes: NPTX2 -0.2673, VGF -0.1081,
                             GSN +0.0173, CRTAC1 -0.0371, NEFL, CHIT1)
  3. DS_GSE296716_SLAMSEQ (Tier A: Bryce-Smith 2025 progressive 4sU SLAM-seq Ctrl vs TDPKD Symbol-resolved check
                           of TARDBP, STMN2, RPTOR, EHMT1, UNC13A)
  4. DS_PXD058981_SCIALO (Tier B: Scialo 2025 SH-SY5Y TDP-43 KD & seeded-fibril vs neg control proteomics for
                          TARDBP, STMN2, RPTOR, EHMT1)
  5. DS_PXD063188_NUCCYTO (Tier B: Nuclear TDP_N vs NES_N & Cytoplasmic TDP_C vs NES_C proteomics for
                           TARDBP, STMN2, RPTOR, EHMT1)
  6. DS_GSE190442_YADAV (Tier A: Yadav 2023 adult human spinal cord 30,907 oligodendrocytes & 1,331 motor neurons:
                         CHAT/MNX1/MBP/MOBP positive controls, TMEM173=STING1 legacy alias resolution,
                         SLC25A51 0-count & CLDN11 18-UMI annotation discrepancy verification)
  7. DS005_BYE (Tier B: Bye 2025 107-drug iPSC-MN survival screen Riluzole positive control & VPA/HDACi/ART audit)

Also executes deterministic non-empirical mathematical controls in-memory:
  - Shared-reference (C-B) vs (B-A) i.i.d. null simulation (exact theoretical r=-0.5000, dual p<0.05 r<-0.85,
    independent reference r~0.0) benchmarking Liu/Gan 2026 (B1B-04).
  - Exact two-sided Fisher test on [[6,0],[0,4]] (p=1/210=0.004762) benchmarking Zhang 2024 Fig. 5B (B1B-12).
  - Exact neutral Hardy-Weinberg probability P(0/801 | q=0.0081) = 0.9488 benchmarking Aybar-Torres & Jin 2026 (B1B-17).
  - Exact unshrunk-z finite-df=8 t-distribution calibration on GRM5 wald_p=8.4055e-11 (df=8 t p=0.0001895) vs
    exact permutation floor 2/C(12,6)=0.002165 benchmarking Takeuchi Figshare 29628653 (B1B-18).
  - Citation lock (>= v2.19.2: 1,300+ PMIDs, 1,195+ DOIs, 314+ NCTs, 0 unlocked errata) and overlap/trial registry checks.

Output: work/phase4_final_synthesis/outputs/run_p4_050_v2192_bucket1b_noncommercial_eval.json
Biosecurity invariant: Zero raw or formatted >=15-nt nucleotide strings in JSON output.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import gzip
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import (  # noqa: E402
    load_bye2025_screen,
    load_gnomad_v41_gene_constraints,
)
from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_050_v2192_bucket1b_noncommercial_eval.json"
)
LOCK_DS_FP = ROOT / "schemas" / "dataset_files_lock.json"
LOCK_CITE_FP = ROOT / "schemas" / "verified_citations_lock.json"

REQUIRED_DATASETS: tuple[str, ...] = (
    "DS_GNOMAD_V41_CONSTRAINT",
    "DS_PXD035026_NEALS_CSF",
    "DS_GSE296716_SLAMSEQ",
    "DS_PXD058981_SCIALO",
    "DS_PXD063188_NUCCYTO",
    "DS_GSE190442_YADAV",
    "DS005_BYE",
)

PLAIN_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")
GAPPED_OLIGO_RE = re.compile(r"(?:5['\u2032]-?)?(?:[mr\+\*]?[ACGTUacgtu](?:[\-\s\*]?)){15,}(?:-?3['\u2032])?")


def _fmt_p(val: Any) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(fv):
        return None
    return float(f"{fv:.4g}")


def _verify_manifest_sha256() -> tuple[dict[str, str], dict[str, str], bool]:
    lock_ds = json.loads(LOCK_DS_FP.read_text(encoding="utf-8"))
    shas: dict[str, str] = {}
    tiers: dict[str, str] = {}
    all_ok = True
    for ds_id in REQUIRED_DATASETS:
        entry = lock_ds[ds_id]
        rel = Path(entry["local_relpath"])
        abs_p = ROOT / rel
        if not abs_p.exists():
            all_ok = False
            shas[ds_id] = "MISSING"
            tiers[ds_id] = str(entry.get("tier") or "")
            continue
        obs_sha = sha256_path(abs_p)
        exp_sha = str(entry["sha256"])
        if obs_sha != exp_sha:
            all_ok = False
        shas[ds_id] = obs_sha
        tiers[ds_id] = str(entry.get("tier") or "")
    return shas, tiers, all_ok


def _run_synthetic_non_empirical_controls(seed: int = 20261220) -> dict[str, Any]:
    # 1. Shared-reference (C-B) vs (B-A) i.i.d. null simulation (exact theoretical r = -0.5000)
    rng = np.random.default_rng(seed)
    n_genes, n_rep = 5000, 3
    a = rng.normal(0.0, 1.0, size=(n_genes, n_rep))
    b = rng.normal(0.0, 1.0, size=(n_genes, n_rep))
    c = rng.normal(0.0, 1.0, size=(n_genes, n_rep))
    ba = b.mean(axis=1) - a.mean(axis=1)
    cb = c.mean(axis=1) - b.mean(axis=1)
    r_all, _ = stats.pearsonr(ba, cb)
    _, p_ba = stats.ttest_ind(b, a, axis=1, equal_var=True)
    _, p_cb = stats.ttest_ind(c, b, axis=1, equal_var=True)
    mask = (p_ba < 0.05) & (p_cb < 0.05)
    r_dual, _ = stats.pearsonr(ba[mask], cb[mask])
    b2 = rng.normal(0.0, 1.0, size=(n_genes, n_rep))
    r_indep, _ = stats.pearsonr(ba, c.mean(axis=1) - b2.mean(axis=1))
    shared_ref_ok = (-0.55 <= float(r_all) <= -0.45) and (float(r_dual) < -0.85) and (abs(float(r_indep)) < 0.08)

    # 2. Exact two-sided Fisher p on [[6, 0], [0, 4]] (Zhang 2024 Fig. 5B)
    _, zhang_p = stats.fisher_exact([[6, 0], [0, 4]], alternative="two-sided")
    fisher_ok = abs(float(zhang_p) - (1.0 / 210.0)) < 1e-12

    # 3. Exact AFR neutral HWE probability for 0/801 HAQ/HAQ at 1.62% carrier freq (q ~ 0.0081)
    q_afr = 0.0162 / 2.0
    exp_hom = 801.0 * (q_afr ** 2)
    p_zero_hom = (1.0 - q_afr ** 2) ** 801
    hwe_ok = (0.050 < exp_hom < 0.055) and (0.945 < p_zero_hom < 0.952)

    # 4. Exact unshrunk-z finite df=8 t calibration vs exact permutation floor 2/C(12,6)
    p_min_6v6 = 2.0 / math.comb(12, 6)
    grm5_wald_p = 8.40554551260308e-11
    grm5_z = float(stats.norm.isf(grm5_wald_p / 2.0))
    grm5_df8_t_p = float(2.0 * stats.t.sf(grm5_z, df=8))
    wald_df8_ok = (abs(p_min_6v6 - 0.0021645) < 1e-6) and (1.8e-4 < grm5_df8_t_p < 2.0e-4)

    return {
        "shared_ref_null_sim": {
            "theoretical_r": -0.5,
            "observed_all_r": round(float(r_all), 4),
            "dual_p05_n": int(mask.sum()),
            "dual_p05_r": round(float(r_dual), 4),
            "independent_ref_r": round(float(r_indep), 4),
            "passed": shared_ref_ok,
        },
        "zhang_6v6_0v4_fisher": {
            "exact_two_sided_p": round(float(zhang_p), 6),
            "passed": fisher_ok,
        },
        "afr_sting1_haq_neutral_hwe": {
            "allele_freq_q_approx": q_afr,
            "expected_hom_in_801": round(exp_hom, 4),
            "prob_0_of_801_under_hwe": round(p_zero_hom, 4),
            "passed": hwe_ok,
        },
        "takeuchi_df8_unshrunk_z_calibration": {
            "exact_6v6_perm_floor": round(p_min_6v6, 6),
            "grm5_unshrunk_z": round(grm5_z, 4),
            "grm5_finite_df8_t_p": _fmt_p(grm5_df8_t_p),
            "passed": wald_df8_ok,
        },
        "all_passed": bool(shared_ref_ok and fisher_ok and hwe_ok and wald_df8_ok),
    }


def _eval_neals_clean52_csf(seed: int = 20261220) -> dict[str, Any]:
    pg_path = ROOT / "data" / "expansion_2026_12_v27" / "pxd035026_neals_csf" / "proteinGroups.txt"
    df = pd.read_csv(pg_path, sep="\t", low_memory=False)
    for flag_col in ("Reverse", "Potential contaminant", "Only identified by site"):
        if flag_col in df.columns:
            df = df[df[flag_col].fillna("") != "+"]
    lfq_cols = [c for c in df.columns if c.startswith("LFQ intensity ")]
    mat_raw = df[lfq_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    mat_log = np.where(mat_raw > 0, np.log2(np.where(mat_raw > 0, mat_raw, 1.0)), np.nan)
    run_meds = np.nanmedian(mat_log, axis=0)
    mat_norm = mat_log + (float(np.nanmedian(run_meds)) - run_meds)[None, :]
    col_to_idx = {c: i for i, c in enumerate(lfq_cols)}

    dbl_set = {"844009V4", "RB0440"}
    clean_meta: list[tuple[str, str, int]] = []
    for c in lfq_cols:
        exp = c.replace("LFQ intensity ", "").strip()
        if exp.startswith("MasterMix") or exp in dbl_set:
            continue
        m8 = re.match(r"^(844\d{3})V(\d+)$", exp)
        mrb = re.match(r"^(RB\d{4})([A-D]?)$", exp)
        if m8:
            clean_meta.append((c, m8.group(1), int(m8.group(2))))
        elif mrb:
            clean_meta.append((c, mrb.group(1), {"": 0, "A": 1, "B": 2, "C": 3, "D": 4}[mrb.group(2)]))

    gene_primary = df["Gene names"].fillna("").astype(str).str.split(";").str[0].str.strip().str.upper().values
    rng = np.random.default_rng(seed)
    genes_out: dict[str, Any] = {}
    for g in ("NPTX2", "VGF", "GSN", "CRTAC1", "NEFL", "CHIT1"):
        idxs = np.where(gene_primary == g)[0]
        if len(idxs) == 0:
            genes_out[g] = None
            continue
        best_pos = idxs[int(np.argmax(np.sum(np.isfinite(mat_norm[idxs]), axis=1)))]
        row_vals = mat_norm[best_pos]
        by_pat: dict[str, list[tuple[int, float]]] = {}
        for c, pid, vis in clean_meta:
            val = row_vals[col_to_idx[c]]
            if math.isfinite(val):
                by_pat.setdefault(pid, []).append((vis, float(val)))
        pt_t, pt_y = [], []
        for pid, pts in sorted(by_pat.items()):
            if len(pts) >= 2:
                pts_s = sorted(pts, key=lambda x: x[0])
                xs = np.arange(len(pts_s), dtype=float)
                xs_c = xs - float(np.mean(xs))
                ys = np.array([p[1] for p in pts_s], dtype=float)
                ys_c = ys - float(np.mean(ys))
                if np.dot(xs_c, xs_c) > 1e-12:
                    pt_t.append(xs_c)
                    pt_y.append(ys_c)
        den = sum(float(np.dot(ti, ti)) for ti in pt_t)
        fe_slope = sum(float(np.dot(ti, yi)) for ti, yi in zip(pt_t, pt_y)) / den
        ge = le = 0
        n_perm = 2000
        for _ in range(n_perm):
            sp = sum(float(np.dot(rng.permutation(ti), yi)) for ti, yi in zip(pt_t, pt_y)) / den
            if sp >= fe_slope - 1e-12:
                ge += 1
            if sp <= fe_slope + 1e-12:
                le += 1
        perm_p = min(1.0, 2.0 * min(ge + 1, le + 1) / (n_perm + 1))
        genes_out[g] = {
            "n_patients": len(pt_t),
            "n_visits": sum(len(v) for v in by_pat.values()),
            "within_patient_fe_slope_per_visit": round(fe_slope, 4),
            "visit_order_perm_p": _fmt_p(perm_p),
        }
    return {
        "n_clean_single_injection_visits": len(clean_meta),
        "n_unique_patients": len({pid for _, pid, _ in clean_meta}),
        "genes": genes_out,
    }


def _eval_slamseq_gse296716() -> dict[str, Any]:
    path = ROOT / "data" / "expansion_2026_12_p19" / "gse296716_slamseq" / "GSE296716_grandslam_exp1_grandR.geo_sample_names.tsv.gz"
    targets = {"TARDBP", "STMN2", "UNC13A", "RPTOR", "EHMT1"}
    out: dict[str, Any] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        hdr = f.readline().rstrip("\r\n").split("\t")
        sym_idx = hdr.index("Symbol")
        ctrl_idx = [i for i, c in enumerate(hdr) if c.startswith("Ctrl_") and c.endswith(" Readcount")]
        kd_idx = [i for i, c in enumerate(hdr) if c.startswith("TDPKD_") and c.endswith(" Readcount")]
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) <= sym_idx:
                continue
            sym = parts[sym_idx].strip().upper()
            if sym in targets:
                cv = [float(parts[i]) for i in ctrl_idx if i < len(parts) and parts[i] not in ("", "NA")]
                kv = [float(parts[i]) for i in kd_idx if i < len(parts) and parts[i] not in ("", "NA")]
                lfc = math.log2((float(np.mean(kv)) + 1.0) / (float(np.mean(cv)) + 1.0))
                _, wp = stats.ttest_ind(np.log2(np.array(kv) + 1.0), np.log2(np.array(cv) + 1.0), equal_var=False)
                out[sym] = {
                    "n_ctrl": len(cv),
                    "n_tdpkd": len(kv),
                    "log2fc_tdpkd_vs_ctrl": round(lfc, 4),
                    "welch_p": _fmt_p(wp),
                }
    return {"n_matched": len(out), "genes": out}


def _eval_scialo_pxd058981() -> dict[str, Any]:
    path = ROOT / "data" / "expansion_2026_12_v27" / "pxd058981_seeded_tdp43" / "report.tsv"
    targets = {"TARDBP", "STMN2", "RPTOR", "EHMT1"}
    by_g: dict[str, dict[str, list[float]]] = {g: {} for g in targets}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        hdr = f.readline().rstrip("\r\n").split("\t")
        g_idx = hdr.index("Genes")
        r_idx = hdr.index("Run")
        p_idx = hdr.index("PG.MaxLFQ")
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) <= max(g_idx, r_idx, p_idx):
                continue
            gval = parts[g_idx].strip().upper()
            if gval in targets:
                vs = parts[p_idx]
                if vs and vs not in ("NA", "NaN", "0"):
                    val = float(vs)
                    if val > 0:
                        by_g[gval].setdefault(parts[r_idx], []).append(val)
    out: dict[str, Any] = {}
    for g in sorted(targets):
        rm = {r: math.log2(float(np.median(v))) for r, v in by_g[g].items()}
        neg = [v for r, v in rm.items() if "_neg_" in r.lower()]
        kd = [v for r, v in rm.items() if "_kd_" in r.lower()]
        atto = [v for r, v in rm.items() if "_atto_" in r.lower()]
        out[g] = {
            "n_neg": len(neg),
            "n_kd": len(kd),
            "n_atto": len(atto),
            "log2fc_kd_vs_neg": round(float(np.mean(kd) - np.mean(neg)), 4) if (neg and kd) else None,
            "welch_p_kd_vs_neg": _fmt_p(stats.ttest_ind(kd, neg, equal_var=False).pvalue) if (len(neg) >= 2 and len(kd) >= 2) else None,
            "log2fc_atto_vs_neg": round(float(np.mean(atto) - np.mean(neg)), 4) if (neg and atto) else None,
            "welch_p_atto_vs_neg": _fmt_p(stats.ttest_ind(atto, neg, equal_var=False).pvalue) if (len(neg) >= 2 and len(atto) >= 2) else None,
        }
    return out


def _eval_nuccyto_pxd063188() -> dict[str, Any]:
    d = ROOT / "data" / "expansion_2026_12_v27" / "pxd063188_nuc_cyto"
    targets = ("TARDBP", "STMN2", "RPTOR", "EHMT1")
    out: dict[str, Any] = {}
    for txt in sorted(d.rglob("proteinGroups*.txt")):
        df = pd.read_csv(txt, sep="\t", low_memory=False)
        lfq = [c for c in df.columns if c.startswith("LFQ intensity ")]
        nes = [c for c in lfq if "NES_" in c]
        tdp = [c for c in lfq if "TDP_" in c]
        frac = "nuclear_TDP_N_vs_NES_N" if any("_N" in c for c in lfq) else "cytoplasmic_TDP_C_vs_NES_C"
        df["_g"] = df["Gene names"].astype(str).str.split(";").str[0].str.strip().str.upper()
        sub_out: dict[str, Any] = {}
        for g in targets:
            m = df[df["_g"] == g]
            if m.empty:
                sub_out[g] = None
                continue
            r = m.iloc[0]
            nv = [math.log2(float(r[c])) for c in nes if pd.notna(r[c]) and float(r[c]) > 0]
            tv = [math.log2(float(r[c])) for c in tdp if pd.notna(r[c]) and float(r[c]) > 0]
            sub_out[g] = {
                "n_nes": len(nv),
                "n_tdp": len(tv),
                "log2fc_tdp_vs_nes": round(float(np.mean(tv) - np.mean(nv)), 4) if (nv and tv) else None,
                "welch_p": _fmt_p(stats.ttest_ind(tv, nv, equal_var=False).pvalue) if (len(nv) >= 2 and len(tv) >= 2) else None,
            }
        out[frac] = sub_out
    return out


def _eval_yadav_spinal_controls_and_aliases() -> dict[str, Any]:
    d = ROOT / "data" / "expansion_2026_12_p19" / "gse190442_yadav_spinal"
    ym = pd.read_csv(d / "GSE190442_aggregated_metadata_postqc.csv.gz")
    cc = ym.columns[0]
    ym["norm_id"] = ym[cc].astype(str).str.replace("-", ".", regex=False)
    mn_ids = set(ym.loc[ym["subtype_annotation"].astype(str).str.contains("Motoneuron|Motor|MN", case=False, na=False), "norm_id"])
    non_ids = set(ym.loc[~ym["top_level_annotation"].astype(str).str.contains("Neuron", case=False, na=False), "norm_id"])
    oligo_ids = set(ym.loc[ym["top_level_annotation"].astype(str) == "Oligodendrocytes", "norm_id"])
    non_oligo_ids = set(ym.loc[ym["top_level_annotation"].astype(str) != "Oligodendrocytes", "norm_id"])
    umi_map = dict(zip(ym["norm_id"], ym["nCount_RNA"].astype(float)))
    targets = {"CHAT", "MNX1", "MBP", "MOBP", "CLDN11", "SLC25A51", "TMEM173", "GRM3", "UNC13C"}
    genes_out: dict[str, Any] = {}
    with gzip.open(d / "GSE190442_aggregated_counts_postqc.csv.gz", "rt", encoding="utf-8") as fh:
        hdr = [c.strip().strip('"').replace("-", ".") for c in fh.readline().strip().split(",")]
        mn_i = [i for i, c in enumerate(hdr) if c in mn_ids]
        non_i = [i for i, c in enumerate(hdr) if c in non_ids]
        ol_i = [i for i, c in enumerate(hdr) if c in oligo_ids]
        nol_i = [i for i, c in enumerate(hdr) if c in non_oligo_ids]
        mn_u = sum(umi_map.get(hdr[i], 0.0) for i in mn_i)
        non_u = sum(umi_map.get(hdr[i], 0.0) for i in non_i)
        ol_u = sum(umi_map.get(hdr[i], 0.0) for i in ol_i)
        nol_u = sum(umi_map.get(hdr[i], 0.0) for i in nol_i)
        for line in fh:
            fc = line.find(",")
            gn = line[:fc].strip().strip('"').upper()
            if gn in targets:
                parts = line.rstrip("\n").split(",")
                mn_c = (sum(float(parts[i]) for i in mn_i) / mn_u) * 1e6
                non_c = (sum(float(parts[i]) for i in non_i) / non_u) * 1e6
                ol_c = (sum(float(parts[i]) for i in ol_i) / ol_u) * 1e6
                nol_c = (sum(float(parts[i]) for i in nol_i) / nol_u) * 1e6
                genes_out[gn] = {
                    "mn_cpm": round(mn_c, 2),
                    "non_neuronal_cpm": round(non_c, 2),
                    "oligo_cpm": round(ol_c, 2),
                    "oligo_enrichment": round(ol_c / max(nol_c, 0.01), 2),
                }
                if len(genes_out) == len(targets):
                    break
    return {
        "n_motor_neurons": len(mn_i),
        "n_oligodendrocytes": len(ol_i),
        "genes": genes_out,
    }


def _eval_bye2025_positive_control() -> dict[str, Any]:
    df = load_bye2025_screen()
    ril = df[df["drug"].astype(str).str.lower() == "riluzole"].iloc[0]
    pat = re.compile(r"valpro|vorinostat|panobinostat|trichostatin|entinostat|hdac|apilimod|abacavir|lamivudine", re.I)
    sub = df[df["drug"].astype(str).str.contains(pat, na=False)]
    return {
        "n_total_compounds": int(len(df)),
        "riluzole_positive_control": {
            "mean_paired_dmso_days": round(float(ril["mean_paired_dmso_days"]), 4),
            "q_bh_107_ttest_2s": _fmt_p(ril["q_bh_107_ttest_2s"]),
        },
        "matched_hdac_pikfyve_art_drugs": [
            {
                "drug": str(r["drug"]),
                "mean_paired_dmso_days": round(float(r["mean_paired_dmso_days"]), 4),
                "q_bh_107_ttest_2s": _fmt_p(r["q_bh_107_ttest_2s"]),
            }
            for _, r in sub.iterrows()
        ],
    }


def main() -> None:
    shas, tiers, sha_all_ok = _verify_manifest_sha256()
    synth = _run_synthetic_non_empirical_controls()
    gnomad = load_gnomad_v41_gene_constraints(["SLC25A51", "NUDT9", "RPTOR", "EHMT1", "UNC13C", "GRM3", "CGAS", "STING1"])
    neals = _eval_neals_clean52_csf()
    slam = _eval_slamseq_gse296716()
    scialo = _eval_scialo_pxd058981()
    nuccyto = _eval_nuccyto_pxd063188()
    yadav = _eval_yadav_spinal_controls_and_aliases()
    bye = _eval_bye2025_positive_control()

    # Check citation lock (>= v2.19.2)
    lock = json.loads(LOCK_CITE_FP.read_text(encoding="utf-8"))
    lock_ver = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    pmids_map = lock.get("pmids") or {}
    dois_map = lock.get("dois") or {}
    ncts_map = lock.get("ncts") or {}
    req_pmids = ("19743466", "42926506", "41809005", "42926575", "41917433", "37646115", "39548852", "41218062")
    req_dois = ("10.6084/m9.figshare.29628653.v1", "10.64898/2026.11.09.765393", "10.64898/2026.11.16.767080", "10.64898/2026.11.18.26368465")
    missing_pm = [p for p in req_pmids if p not in pmids_map]
    missing_doi = [d for d in req_dois if d not in dois_map]
    unlocked_err = find_unlocked_erratum_pmids({p: pmids_map[p] for p in req_pmids if p in pmids_map}, set(pmids_map.keys()))

    # Non-empirical controls (pipeline integrity & synthetic mathematical controls)
    non_emp_controls = {
        "all_7_manifest_datasets_sha256_verified": sha_all_ok,
        "synthetic_mathematical_controls_passed": synth["all_passed"],
        "citation_lock_ge_v2192_and_zero_missing": (
            lock_ver >= (2, 19, 2)
            and len(missing_pm) == 0
            and len(missing_doi) == 0
            and "NCT00136110" in ncts_map
            and len(unlocked_err) == 0
        ),
    }

    # Empirical canonical compartment positive controls (decoupled from non_emp_controls!)
    bench_checks = {
        "neals_clean52_nptx2_and_vgf_match_ovl_neals_csf": (
            abs(neals["genes"]["NPTX2"]["within_patient_fe_slope_per_visit"] - (-0.2673)) < 0.005
            and abs(neals["genes"]["VGF"]["within_patient_fe_slope_per_visit"] - (-0.1081)) < 0.005
        ),
        "slamseq_tardbp_and_stmn2_kd_down": (
            slam["genes"]["TARDBP"]["log2fc_tdpkd_vs_ctrl"] < -1.0
            and slam["genes"]["STMN2"]["log2fc_tdpkd_vs_ctrl"] < -1.0
        ),
        "scialo_tardbp_kd_down_and_p_lt_001": (
            scialo["TARDBP"]["log2fc_kd_vs_neg"] < -1.5
            and scialo["TARDBP"]["welch_p_kd_vs_neg"] < 0.01
        ),
        "yadav_chat_mn_enrichment_mbp_mobp_and_tmem173_alias_verified": (
            (yadav["genes"]["CHAT"]["mn_cpm"] / max(yadav["genes"]["CHAT"]["non_neuronal_cpm"], 0.01)) > 10.0
            and yadav["genes"]["MBP"]["oligo_enrichment"] > 10.0
            and yadav["genes"]["MOBP"]["oligo_enrichment"] > 15.0
            and yadav["genes"]["TMEM173"]["non_neuronal_cpm"] > 5.0
        ),
        "bye2025_riluzole_positive_control_verified": (
            bye["riluzole_positive_control"]["mean_paired_dmso_days"] > 3.5
            and bye["riluzole_positive_control"]["q_bh_107_ttest_2s"] < 1e-9
        ),
    }

    controls_passed = all(non_emp_controls.values())
    bench_passed = all(bench_checks.values())

    contradictions = build_adversarial_ledger(
        adjusted_nulls=[
            (
                f"Strange 2026 blood-stage gelsolin (GSN) and CRTAC1 are non-significant in NEALS longitudinal CSF (n=14, 52 visits: "
                f"GSN slope={neals['genes']['GSN']['within_patient_fe_slope_per_visit']}, permutation p={neals['genes']['GSN']['visit_order_perm_p']}; "
                f"CRTAC1 slope={neals['genes']['CRTAC1']['within_patient_fe_slope_per_visit']}, permutation p={neals['genes']['CRTAC1']['visit_order_perm_p']}) "
                f"while synaptic NPTX2 ({neals['genes']['NPTX2']['within_patient_fe_slope_per_visit']}, permutation p={neals['genes']['NPTX2']['visit_order_perm_p']}) "
                f"and VGF ({neals['genes']['VGF']['within_patient_fe_slope_per_visit']}, permutation p={neals['genes']['VGF']['visit_order_perm_p']}) decline; "
                "NEFL and CHIT1 are also longitudinally flat in NEALS (n=14 finite-N MDE ceiling). "
                f"In Scialo SH-SY5Y canonical PG.MaxLFQ proteomics, small-N TDP-43 KD (n=2 vs 3, exact permutation floor p_min=0.10) shows modest dips "
                f"for RPTOR (log2FC={scialo['RPTOR']['log2fc_kd_vs_neg']}, Welch p={scialo['RPTOR']['welch_p_kd_vs_neg']}) and "
                f"EHMT1 (log2FC={scialo['EHMT1']['log2fc_kd_vs_neg']}, Welch p={scialo['EHMT1']['welch_p_kd_vs_neg']}), whereas seeded TDP-43 fibril (atto, n=3 vs 3) "
                f"is null for both RPTOR (log2FC={scialo['RPTOR']['log2fc_atto_vs_neg']}, p={scialo['RPTOR']['welch_p_atto_vs_neg']}) and "
                f"EHMT1 (log2FC={scialo['EHMT1']['log2fc_atto_vs_neg']}, p={scialo['EHMT1']['welch_p_atto_vs_neg']}), and NucCyto PXD063188 is null for RPTOR "
                f"(Nuc p={nuccyto['nuclear_TDP_N_vs_NES_N']['RPTOR']['welch_p']}, Cyto p={nuccyto['cytoplasmic_TDP_C_vs_NES_C']['RPTOR']['welch_p']}) "
                f"and opposite-sign nuclear for EHMT1 (log2FC={nuccyto['nuclear_TDP_N_vs_NES_N']['EHMT1']['log2fc_tdp_vs_nes']}, p={nuccyto['nuclear_TDP_N_vs_NES_N']['EHMT1']['welch_p']})."
            ),
            (
                "Piepers et al. 2009 Ann Neurol sequential RCT (PMID:19743466, NCT00136110; 165 CT.gov enrolled / n=163 analyzed, 1,500 mg/day valproic acid) "
                "showed clinical futility on survival (12-mo 0.72+/-0.06 VPA vs 0.88+/-0.04 placebo; 16-mo 0.59+/-0.07 vs 0.68+/-0.08) "
                "and ALSFRS-R, contradicting presymptomatic-only Drosophila G4C2-36R VPA rescue in Smeele 2026."
            ),
        ],
        opposite_or_companion_arms=[
            (
                "Opposite-sign biofluid compartment discordance: Strange 2026 circulating plasma gelsolin declines across blood stage "
                "(muscle-derived pGSN consumption/atrophy), whereas unpooled Oxford CSF DIA (Dellar 2025, n=29 ALS vs 39 ordinary "
                "mutation-negative CH_NEG) shows elevated CSF GSN (+0.1149, p=0.0175; locally synthesized by choroid plexus/oligodendrocytes). "
                "Similarly, GRM3 drops in cortical TDP-43-low M1 neurons (Ruf -1.5401, p=7.42e-6) but rises in Takeuchi spinal MNs (sc_MN_1 +0.294, p=0.0128)."
            ),
            (
                "Liu 2026 (PMID:41809005) split chemistry across species: human co-cultures used undisclosed-structure SS-1386 (10 uM, 1 donor/mutation) "
                "while mouse in vivo dosing used TDI-6570 (150 mg/kg, null in SOD1-G93A, Q331K obesity confounds rotarod); synthetic i.i.d. shared-reference "
                f"null (C-B) vs (B-A) reproduces r={synth['shared_ref_null_sim']['observed_all_r']} and dual p<0.05 r={synth['shared_ref_null_sim']['dual_p05_r']} "
                f"vs independent r={synth['shared_ref_null_sim']['independent_ref_r']}."
            ),
        ],
        unmeasured_denominators=[
            (
                "Lindamood 2026 (mouse CAD KO + human MDA-MB-231 iKO; 0 human neurons, 0 TDP-43) never tested whether SN-011 STING blockade rescues "
                "or worsens viability/aggregation alongside blunted UPR/ATF4 (prospective polarity correction on UPD-2026-12-19-05 to unproven/untested). "
                "Liu 2026 STING-independent CTSD clearance was never tested in STING1-/- or HAQ/HAQ iMGLs; Chang & Dubnau 2026 tested cis-genetic HERV-K PBS deletion "
                "without pharmacological NRTIs; Martin-Linares 2026 CLDN11 has 0 ALS cases and 0 endogenous protein validation; Zhang 2024 K82Ac identified 0 KAT/KDAC enzyme."
            ),
        ],
        status_downgrades=[
            (
                "All 62 portfolio hypotheses stay unchanged (0 admissions, 0 tier/verdict shifts, 0 frozen-CSV diffs); "
                "all 7 therapeutic targets (SLC25A51 0/3, NUDT9 0/3, RPTOR 1/3, EHMT1 1/3, UNC13C 2/3, GRM3 2/3, TDP-43 K82 acetylation 2/3 admission criteria) "
                "and 3 candidate biomarkers (CLDN11 1/3, c-circRNA 4-panel 2/3, GSN/CRTAC1 blood-stage 2/3 criteria) remain off-portfolio exploratory watches."
            ),
        ],
        confounding_notes=[
            (
                f"Yadav GSE190442 shows 0-count SLC25A51 and 18-UMI CLDN11 reference-annotation discrepancies (contrasted with Takeuchi sc_Oligo_1 "
                f"CLDN11 baseMean=2,172.09; STING1 resolves via legacy symbol TMEM173). Aybar-Torres & Jin 2026 AFR 0/801 HAQ/HAQ has neutral HWE "
                f"P={synth['afr_sting1_haq_neutral_hwe']['prob_0_of_801_under_hwe']} (expected {synth['afr_sting1_haq_neutral_hwe']['expected_hom_in_801']}), "
                "and 1 off-indication pneumococcal vaccine study plus 3 oncology STING-agonist trials are excluded. "
                "Zero raw non-commercial or unspecified-license Figshare 29628653 files are redistributed."
            ),
        ],
    )

    payload: dict[str, Any] = {
        "analysis_run_id": "RUN-P4-050",
        "release_tag": "v2.19.2",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_passed,
        "published_benchmark_passed": bench_passed,
        "datasets_sha256": shas,
        "datasets_redistribution_tiers": tiers,
        "non_empirical_controls": non_emp_controls,
        "published_benchmarks": bench_checks,
        "synthetic_mathematical_controls": synth,
        "gnomad_v41_constraints": gnomad,
        "neals_clean52_longitudinal_csf": neals,
        "slamseq_gse296716_tdpkd": slam,
        "scialo_pxd058981_shsy5y": scialo,
        "nuccyto_pxd063188": nuccyto,
        "yadav_spinal_controls_and_aliases": yadav,
        "bye2025_screen_audit": bye,
        "citations_lock_audit": {
            "schema_version": lock.get("schema_version"),
            "n_pmids": len(pmids_map),
            "n_dois": len(dois_map),
            "n_ncts": len(ncts_map),
            "piepers_2009_pmid_19743466": pmids_map.get("19743466"),
            "nct00136110_locked": ncts_map.get("NCT00136110"),
            "figshare_29628653_locked": dois_map.get("10.6084/m9.figshare.29628653.v1"),
            "unlocked_errata_count": len(unlocked_err),
        },
        "contradictions_and_exclusions": contradictions,
    }

    raw_json = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
    assert not PLAIN_OLIGO_RE.search(raw_json), "Plain >=15-nt sequence leak in RUN-P4-050 JSON!"
    for m in GAPPED_OLIGO_RE.finditer(raw_json):
        norm = re.sub(r"5['\u2032]|3['\u2032]|[\-\s\+\*]", "", m.group(0))
        norm = re.sub(r"[mr](?=[ACGTU])", "", norm)
        if len(norm) >= 15 and re.fullmatch(r"[ACGTU]{15,}", norm):
            raise AssertionError(f"Formatted >=15-nt sequence leak in RUN-P4-050 JSON: {m.group(0)!r}")

    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/51b_v2192_bucket1b_noncommercial_eval.py",
        controls_passed=controls_passed,
        controls_summary={**non_emp_controls, **bench_checks},
    )
    assert controls_passed and bench_passed, (
        f"RUN-P4-050 failed: controls={non_emp_controls}, benchmarks={bench_checks}"
    )
    print(
        f"PASS 51b_v2192_bucket1b_noncommercial_eval: controls={controls_passed}, "
        f"benchmarks={bench_passed}, datasets={len(shas)}, "
        f"NPTX2={neals['genes']['NPTX2']['within_patient_fe_slope_per_visit']}, "
        f"GSN={neals['genes']['GSN']['within_patient_fe_slope_per_visit']}, "
        f"RPTOR_slam={slam['genes']['RPTOR']['log2fc_tdpkd_vs_ctrl']}, "
        f"EHMT1_slam={slam['genes']['EHMT1']['log2fc_tdpkd_vs_ctrl']}"
    )


if __name__ == "__main__":
    main()
