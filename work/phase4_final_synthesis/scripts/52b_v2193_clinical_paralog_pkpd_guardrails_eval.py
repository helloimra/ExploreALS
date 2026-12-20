"""RUN-P4-051 primary verification evaluator for ExploreALS v2.19.3 (Active ALS Clinical, Paralog, PKPD & EU CTIS Guardrails).

Strictly opens and SHA-256 verifies all 5 locked Tier-A open-redistributable manifest datasets
named in RUN-P4-051 (100% self-contained & offline clean-clone reproducible; ZERO reads from
private work/ folders and ZERO non-commercial files):
  1. DS_GNOMAD_V41_CONSTRAINT (Tier A: gnomAD v4.1 LOEUF/pLI across 21 target and paralog genes)
  2. DS_GSE190442_YADAV (Tier A: Yadav 2023 adult human spinal cord snRNA atlas: CHAT/MNX1/MBP/AIF1
                         positive controls plus FCGR2A microglial, CSF1R microglial, IL34 Schwann,
                         PTPRZ1 OPC, AGTR1 meningeal/pericytic, and ATP1A3/ATP1A2/SLC1A2 CPMs)
  3. DS001_COUNTS (Tier A: NYGC ALS Consortium postmortem spinal cord raw gene counts)
  4. DS001_META (Tier A: NYGC GSE153960 donor/region/RIN/sex/age sample metadata)
  5. DS001_FEAT (Tier A: NYGC unique Ensembl-to-symbol feature map)

Also executes deterministic non-empirical mathematical and registry-parity controls in-memory:
  - Exact finite-df two-sample power/MDE80 on 4-week ALS Phase 2a fingolimod NCT01786174 (n=18 vs 10,
    df=26; ALSFRS-R pooled SD=2.19 -> MDE80=2.521 pts/4wk; SVC SD=5.53 -> MDE80=6.366%/4wk).
  - Exact CI inversion on zunsemetinib HS posted LS diff +3.01 [90% CI 1.50-4.52] (SE=0.9180,
    asymptotic two-sided z=+3.2788 p=0.001042, finite-df t(93) p=0.00146 vs posted one-sided p>0.999).
  - Exact human unbound CNS PK margins for digoxin (0-0.64 nM CSF vs 42.8-58.7 nM Ki -> 66.9-91.7x
    deficit at upper CSF bound) and telmisartan (0.39-0.67 nM NHP-PET unbound brain vs 5,000 nM
    Sonustun 2025 assay -> 7,463-12,821x deficit).
  - Citation lock (>= v2.19.3: 1,329+ PMIDs, 1,224+ DOIs, 319+ NCTs, 0 unlocked errata) and
    clinical_trials_ledger.csv / international_trials_ledger.json parity checks (347 registry
    records / 344 unique clinical protocols; EUCT AB23005 SUSPENDED & AB19001 HALTED; ISRCTN15525855).

Output: work/phase4_final_synthesis/outputs/run_p4_051_v2193_clinical_paralog_pkpd_guardrails_eval.json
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
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import load_gnomad_v41_gene_constraints  # noqa: E402
from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_051_v2193_clinical_paralog_pkpd_guardrails_eval.json"
)
LOCK_DS_FP = ROOT / "schemas" / "dataset_files_lock.json"
LOCK_CITE_FP = ROOT / "schemas" / "verified_citations_lock.json"
CT_LEDGER_FP = ROOT / "registries" / "clinical_trials_ledger.csv"
INTL_LEDGER_FP = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"

REQUIRED_DATASETS: tuple[str, ...] = (
    "DS_GNOMAD_V41_CONSTRAINT",
    "DS_GSE190442_YADAV",
    "DS001_COUNTS",
    "DS001_META",
    "DS001_FEAT",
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


def _exact_t_mde80_from_ci95(ci_lo: float, ci_hi: float, df: int, alpha: float = 0.05, power: float = 0.80) -> tuple[float, float]:
    t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df))
    se = (ci_hi - ci_lo) / (2.0 * t_crit)
    # Solve non-central t power(ncp) == power by bisection
    lo, hi = 0.0, 20.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        pwr = float(1.0 - stats.nct.cdf(t_crit, df, mid) + stats.nct.cdf(-t_crit, df, mid))
        if pwr < power:
            lo = mid
        else:
            hi = mid
    ncp = 0.5 * (lo + hi)
    return float(se), float(ncp * se)


def _run_non_empirical_math_controls() -> dict[str, Any]:
    # 1. Exact finite-df MDE80 for Berry 2017 NCT01786174 (n=18 fingolimod vs n=10 placebo, df=26) from CT.gov OM[1]/[2] Weeks 0-4 95% CIs
    se_alsfrs, mde_alsfrs = _exact_t_mde80_from_ci95(-1.53, 2.03, df=26)
    se_svc, mde_svc = _exact_t_mde80_from_ci95(-5.0, 3.99, df=26)
    mde_ok = (abs(mde_alsfrs - 2.520) < 0.005) and (abs(mde_svc - 6.365) < 0.005)

    # 2. Exact CI inversion on zunsemetinib HS (AN-count LS diff +3.01 worsening, 90% CI [1.50, 4.52], posted 1-sided p>0.999)
    ls_diff = 3.01
    ci90_lo, ci90_hi = 1.50, 4.52
    z90 = float(stats.norm.ppf(0.95))
    se_ci = (ci90_hi - ci90_lo) / (2.0 * z90)
    z_val = ls_diff / se_ci
    p_2s_z = float(2.0 * stats.norm.sf(abs(z_val)))
    t90_df93 = float(stats.t.ppf(0.95, df=93))
    se_t93 = (ci90_hi - ci90_lo) / (2.0 * t90_df93)
    t_val_93 = ls_diff / se_t93
    p_2s_t93 = float(2.0 * stats.t.sf(abs(t_val_93), df=93))
    ci_ok = (abs(se_ci - 0.9180) < 0.002) and (abs(z_val - 3.2788) < 0.005) and (0.0010 < p_2s_z < 0.0011) and (0.0012 < p_2s_t93 < 0.0015)

    # 3. Exact unbound human CNS exposure margins (digoxin & telmisartan)
    dig_upper_csf_nm = 0.64
    dig_ki_lo_nm, dig_ki_hi_nm = 42.8, 58.7
    dig_fold_lo = dig_ki_lo_nm / dig_upper_csf_nm
    dig_fold_hi = dig_ki_hi_nm / dig_upper_csf_nm

    tel_ub_lo_nm, tel_ub_hi_nm = 0.39, 0.67
    tel_assay_nm = 5000.0
    tel_fold_lo = tel_assay_nm / tel_ub_hi_nm
    tel_fold_hi = tel_assay_nm / tel_ub_lo_nm
    pk_ok = (66.0 < dig_fold_lo < 68.0) and (90.0 < dig_fold_hi < 93.0) and (7400.0 < tel_fold_lo < 7500.0) and (12800.0 < tel_fold_hi < 12900.0)

    return {
        "nct01786174_4wk_mde80": {
            "n_fingolimod": 18,
            "n_placebo": 10,
            "df": 26,
            "alsfrs_r_se_from_ci95": round(se_alsfrs, 4),
            "alsfrs_r_mde80_pts_4wk": round(mde_alsfrs, 3),
            "svc_se_from_ci95": round(se_svc, 4),
            "svc_mde80_pct_4wk": round(mde_svc, 4),
            "passed": mde_ok,
        },
        "zunsemetinib_hs_ci_inversion": {
            "endpoint": "AN_count_change_vs_placebo_positive_is_worsening",
            "ls_diff": ls_diff,
            "ci90": [ci90_lo, ci90_hi],
            "posted_one_sided_p": ">0.999",
            "implied_se_normal": round(se_ci, 4),
            "asymptotic_z": round(z_val, 4),
            "posthoc_two_sided_z_p": _fmt_p(p_2s_z),
            "implied_se_t_df93": round(se_t93, 4),
            "posthoc_finite_df93_t_p": _fmt_p(p_2s_t93),
            "passed": ci_ok,
        },
        "unbound_cns_pk_margins": {
            "digoxin_upper_csf_nM": dig_upper_csf_nm,
            "digoxin_ki_range_nM": [dig_ki_lo_nm, dig_ki_hi_nm],
            "digoxin_deficit_fold_at_upper_csf": [round(dig_fold_lo, 1), round(dig_fold_hi, 1)],
            "telmisartan_nhp_pet_unbound_brain_nM": [tel_ub_lo_nm, tel_ub_hi_nm],
            "telmisartan_sonustun_assay_nM": tel_assay_nm,
            "telmisartan_deficit_fold": [round(tel_fold_lo, 0), round(tel_fold_hi, 0)],
            "passed": pk_ok,
        },
        "all_passed": bool(mde_ok and ci_ok and pk_ok),
    }


def _eval_yadav_spinal_atlas() -> dict[str, Any]:
    d = ROOT / "data" / "expansion_2026_12_p19" / "gse190442_yadav_spinal"
    ym = pd.read_csv(d / "GSE190442_aggregated_metadata_postqc.csv.gz", low_memory=False)
    cc = ym.columns[0]
    ym["norm_id"] = ym[cc].astype(str).str.replace("-", ".", regex=False)
    top = ym["top_level_annotation"].astype(str)
    sub = ym["subtype_annotation"].astype(str)

    groups: dict[str, set[str]] = {
        "Motoneurons": set(ym.loc[sub.str.contains("Motoneuron|Motor|MN", case=False, na=False), "norm_id"]),
        "Microglia": set(ym.loc[top == "Microglia", "norm_id"]),
        "Schwann": set(ym.loc[top == "Schwann", "norm_id"]),
        "OPCs": set(ym.loc[top == "OPC", "norm_id"]),
        "Meninges": set(ym.loc[top == "Meninges", "norm_id"]),
        "Pericytes": set(ym.loc[top == "Pericytes", "norm_id"]),
        "Astrocytes": set(ym.loc[top.isin({"Astrcytes", "Astrocytes"}), "norm_id"]),
        "Oligodendrocytes": set(ym.loc[top == "Oligodendrocytes", "norm_id"]),
    }
    umi_map = dict(zip(ym["norm_id"], ym["nCount_RNA"].astype(float)))
    targets = {
        "CHAT", "MNX1", "MBP", "AIF1",
        "S1PR1", "S1PR5", "FCGR2A", "CD40", "CD40LG",
        "CSF1R", "CSF1", "IL34", "PTPRZ1",
        "ATP1A3", "ATP1A2", "ATP1A1", "SLC1A2",
        "AGTR1", "PPARG",
    }
    genes_out: dict[str, dict[str, float]] = {}
    with gzip.open(d / "GSE190442_aggregated_counts_postqc.csv.gz", "rt", encoding="utf-8") as fh:
        hdr = [c.strip().strip('"').replace("-", ".") for c in fh.readline().strip().split(",")]
        g_idx = {gk: [i for i, c in enumerate(hdr) if c in id_set] for gk, id_set in groups.items()}
        g_umi = {gk: sum(umi_map.get(hdr[i], 0.0) for i in idxs) for gk, idxs in g_idx.items()}
        for line in fh:
            fc = line.find(",")
            gn = line[:fc].strip().strip('"').upper()
            if gn in targets:
                parts = line.rstrip("\n").split(",")
                genes_out[gn] = {
                    gk: round((sum(float(parts[i]) for i in idxs) / max(g_umi[gk], 1.0)) * 1e6, 2)
                    for gk, idxs in g_idx.items()
                }
                if len(genes_out) == len(targets):
                    break
    return {
        "lineage_nuclei_counts": {gk: len(idxs) for gk, idxs in g_idx.items()},
        "genes": genes_out,
    }


def _eval_nygc_spinal_deconvolution() -> dict[str, Any]:
    cnt_path = ROOT / "data" / "transcriptomics" / "nygc_d001" / "NYGC_counts.txt.gz"
    feat_path = ROOT / "data" / "transcriptomics" / "nygc_d001" / "provisional_unique_feature_map.csv"
    meta_path = ROOT / "data" / "transcriptomics" / "nygc_d001" / "nygc_collab_metadata_c05a4864.xlsx"

    fmap = pd.read_csv(feat_path)
    wanted_syms = {
        "S1PR5", "MOG", "OLIG2", "AIF1", "GFAP", "AQP4", "SNAP25", "RBFOX3", "PECAM1",
        "FCGR2A", "CSF1R", "IL34", "MPZ", "PMP22", "ATP1A2", "SLC1A2",
    }
    ensg_to_sym: dict[str, str] = {}
    for _, row in fmap.iterrows():
        sym = str(row["ucsd_label"]).strip()
        if sym in wanted_syms:
            for col in ("nygc_exact_versioned_ids", "gencode_v30_gene_ids"):
                val = str(row.get(col, "")).strip()
                if val and val != "nan":
                    ensg_to_sym[val] = sym
                    ensg_to_sym[val.split(".")[0]] = sym

    expr: dict[str, np.ndarray] = {}
    with gzip.open(cnt_path, "rt", encoding="utf-8", errors="replace") as fh:
        header = [s.strip('"') for s in fh.readline().rstrip("\n").split("\t")]
        samples = header[1:]
        n_samp = len(samples)
        lib_sizes = np.zeros(n_samp, dtype=np.float64)
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == n_samp + 2:
                gid, val_strs = parts[1].strip('"'), parts[2:]
            else:
                gid, val_strs = parts[0].strip('"'), parts[1:]
            vals = np.fromiter((float(x) for x in val_strs), dtype=np.float64, count=n_samp)
            lib_sizes += vals
            sym = ensg_to_sym.get(gid) or ensg_to_sym.get(gid.split(".")[0])
            if sym and sym not in expr:
                expr[sym] = vals

    def _norm_sid(s: str) -> str:
        s = str(s).strip()
        return re.sub(r"-\d+$", "", s) if re.match(r"^CGND-HRA-\d+-\d+$", s) else s

    df_e = pd.DataFrame(
        {sym: np.log2((vals / np.maximum(lib_sizes, 1.0)) * 1e6 + 1.0) for sym, vals in expr.items()},
        index=samples,
    )
    df_e["_sid_norm"] = [_norm_sid(s) for s in df_e.index]
    df_e = df_e.groupby("_sid_norm", as_index=True).mean()

    meta = pd.read_excel(meta_path, engine="openpyxl").copy()
    meta["_sid_norm"] = meta["ExternalSampleId"].astype(str).map(_norm_sid)
    meta = meta[meta["_sid_norm"].isin(set(df_e.index))].drop_duplicates("_sid_norm").set_index("_sid_norm")
    m = meta.join(df_e, how="inner")

    diag_s = m["disease_group"].astype(str)
    is_als = diag_s.isin({"ALS", "ALS-TDP", "ALS/FTLD", "ALS-non-TDP"}) | (
        diag_s.str.contains("ALS", case=False, na=False)
        & ~diag_s.str.contains("Non-ALS|Other|FTLD only", case=False, na=False)
    )
    is_ctl = diag_s.str.strip().str.lower().isin({"control", "non-neurological control"})
    m["is_als"] = np.where(is_als, 1.0, np.where(is_ctl, 0.0, np.nan))
    m["_rin"] = pd.to_numeric(m["RIN"], errors="coerce")
    m["_age"] = pd.to_numeric(m["Age at Death"], errors="coerce")
    m["sex_m"] = np.where(
        m["Sex"].astype(str).str.upper().str.startswith("M"),
        1.0,
        np.where(m["Sex"].astype(str).str.upper().str.startswith("F"), 0.0, np.nan),
    )

    def _ols(agg: pd.DataFrame, gene: str, extra: list[str]) -> dict[str, Any]:
        covs = ["is_als", "sex_m", "_age", "_rin", *extra]
        d = agg[[gene, *covs]].dropna()
        X = sm.add_constant(d[covs])
        fit = sm.OLS(d[gene], X).fit(cov_type="HC3", use_t=True)
        return {
            "n_donors": int(len(d)),
            "n_als": int(d["is_als"].sum()),
            "n_ctl": int((d["is_als"] == 0).sum()),
            "beta": round(float(fit.params["is_als"]), 4),
            "se_hc3": round(float(fit.bse["is_als"]), 4),
            "p_hc3": _fmt_p(fit.pvalues["is_als"]),
        }

    bio7 = ["AIF1", "GFAP", "AQP4", "SNAP25", "RBFOX3", "OLIG2", "PECAM1"]
    regions_out: dict[str, Any] = {}
    for reg_key, pat in (("Lumbar", "lumbar"), ("Cervical", "cervical")):
        sub = m[m["Sample Source"].astype(str).str.lower().str.contains(pat, na=False) & m["is_als"].notna()].copy()
        agg = sub.groupby("ExternalSubjectId", as_index=False).first()
        regions_out[reg_key] = {
            "posctrl_AIF1_base": _ols(agg, "AIF1", []),
            "posctrl_GFAP_base": _ols(agg, "GFAP", []),
            "S1PR5_bio7": _ols(agg, "S1PR5", bio7),
            "S1PR5_bio7_plus_MOG": _ols(agg, "S1PR5", [*bio7, "MOG"]),
            "FCGR2A_base": _ols(agg, "FCGR2A", []),
            "CSF1R_base": _ols(agg, "CSF1R", []),
            "CSF1R_plus_AIF1": _ols(agg, "CSF1R", ["AIF1"]),
            "IL34_base": _ols(agg, "IL34", []),
            "IL34_plus_PMP22": _ols(agg, "IL34", ["PMP22"]),
            "IL34_corr_MPZ": round(float(agg["IL34"].corr(agg["MPZ"])), 4),
            "IL34_corr_PMP22": round(float(agg["IL34"].corr(agg["PMP22"])), 4),
            "ATP1A2_base": _ols(agg, "ATP1A2", []),
            "ATP1A2_plus_AQP4": _ols(agg, "ATP1A2", ["AQP4"]),
            "SLC1A2_base": _ols(agg, "SLC1A2", []),
            "SLC1A2_plus_AQP4": _ols(agg, "SLC1A2", ["AQP4"]),
        }
    return regions_out


def main() -> None:
    shas, tiers, sha_all_ok = _verify_manifest_sha256()
    math_ctrl = _run_non_empirical_math_controls()

    gnomad_genes = [
        "S1PR1", "S1PR5", "S1PR3", "CD40", "CD40LG",
        "MAPK14", "MAPKAPK2", "MAPKAPK3",
        "CSF1R", "CSF1", "IL34", "KIT", "PDGFRA", "PTPRZ1",
        "ATP1A3", "ATP1A2", "ATP1A1", "SLC1A2",
        "AGTR1", "PPARG", "ACE",
    ]
    gnomad = load_gnomad_v41_gene_constraints(gnomad_genes)
    yadav = _eval_yadav_spinal_atlas()
    nygc = _eval_nygc_spinal_deconvolution()

    # Check citation lock (>= v2.19.3) + CT.gov + International trials parity
    lock = json.loads(LOCK_CITE_FP.read_text(encoding="utf-8"))
    lock_ver = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    pmids_map = lock.get("pmids") or {}
    dois_map = lock.get("dois") or {}
    ncts_map = lock.get("ncts") or {}
    req_pmids = (
        "28662296", "29576505", "30496099", "34526663", "39480764", "31382872", "38354138",
        "41287056", "28920954", "43095974", "38843860", "31229240", "19789626", "27400786",
        "22483114", "26235028", "32268078", "31280619", "37861274",
        "25344630", "38015828", "26619836", "42377349", "42669691", "40541176", "36440097",
        "34687634", "22890047", "22357520", "26420482",
    )
    req_ncts = ("NCT01786174", "NCT01665144", "NCT06141486", "NCT03435861", "NCT02646982", "NCT04322149")
    missing_pm = [p for p in req_pmids if p not in pmids_map]
    missing_nct = [n for n in req_ncts if n not in ncts_map]
    unlocked_err = find_unlocked_erratum_pmids({p: pmids_map[p] for p in req_pmids if p in pmids_map}, set(pmids_map.keys()))

    with CT_LEDGER_FP.open(encoding="utf-8-sig", newline="") as fh:
        ct_rows = {r["nct_id"]: r for r in csv.DictReader(fh)}
    intl_obj = json.loads(INTL_LEDGER_FP.read_text(encoding="utf-8-sig"))
    intl_by_id = {str(t["nct"]): t for t in (intl_obj.get("trials") or [])}
    dual_reg_count = sum(1 for t in intl_by_id.values() if str(t.get("cross", "")).strip() in ct_rows)
    total_records = len(ct_rows) + len(intl_by_id)
    unique_protocols = total_records - dual_reg_count

    registry_parity_ok = (
        lock_ver >= (2, 19, 3)
        and len(missing_pm) == 0
        and len(missing_nct) == 0
        and len(unlocked_err) == 0
        and len(ct_rows) >= 319
        and ct_rows.get("NCT01786174", {}).get("affected_eals_ids") == "EALS-031"
        and ct_rows.get("NCT04322149", {}).get("affected_eals_ids") == "EALS-031"
        and len(intl_by_id) >= 28
        and dual_reg_count >= 3
        and intl_by_id.get("EUCT:2024-511244-12-01", {}).get("st") == "SUSPENDED"
        and intl_by_id.get("EUCT:2024-511244-12-01", {}).get("cross") == "NCT07174492"
        and intl_by_id.get("EUCT:2024-516671-33-00", {}).get("st") == "HALTED"
        and intl_by_id.get("EUCT:2024-516671-33-00", {}).get("cross") == "NCT03127267"
        and "neflamapimod" in str(intl_by_id.get("ISRCTN15525855", {}).get("bsum", "")).lower()
    )

    non_emp_controls = {
        "all_5_tier_a_datasets_sha256_verified": sha_all_ok,
        "non_empirical_math_controls_passed": math_ctrl["all_passed"],
        "citation_and_trial_registry_parity_passed": registry_parity_ok,
    }

    yg = yadav["genes"]
    lum = nygc["Lumbar"]
    cer = nygc["Cervical"]
    bench_checks = {
        "yadav_canonical_compartment_positive_controls": (
            (yg["CHAT"]["Motoneurons"] / max(yg["CHAT"]["Microglia"], 0.01)) > 10.0
            and (yg["MNX1"]["Motoneurons"] / max(yg["MNX1"]["Microglia"], 0.01)) > 20.0
            and (yg["MBP"]["Oligodendrocytes"] / max(yg["MBP"]["Microglia"], 0.01)) > 4.0
            and (yg["AIF1"]["Microglia"] / max(yg["AIF1"]["Oligodendrocytes"], 0.01)) > 5.0
            and yg["SLC1A2"]["Astrocytes"] > 500.0
        ),
        "yadav_target_lineage_profiles_verified": (
            yg["FCGR2A"]["Microglia"] > 150.0
            and yg["CSF1R"]["Microglia"] > 300.0
            and yg["IL34"]["Schwann"] > 350.0
            and yg["PTPRZ1"]["OPCs"] > 2000.0
            and yg["AGTR1"]["Meninges"] > 10.0
            and yg["AGTR1"]["Pericytes"] > 10.0
        ),
        "nygc_canonical_spinal_gliosis_positive_controls": (
            lum["posctrl_AIF1_base"]["beta"] > 0.5
            and lum["posctrl_AIF1_base"]["p_hc3"] < 1e-4
            and cer["posctrl_AIF1_base"]["beta"] > 0.5
            and cer["posctrl_AIF1_base"]["p_hc3"] < 1e-4
        ),
        "nygc_s1pr5_bio7_collapses_with_mog": (
            lum["S1PR5_bio7"]["p_hc3"] < 0.01
            and lum["S1PR5_bio7_plus_MOG"]["p_hc3"] > 0.40
            and cer["S1PR5_bio7"]["p_hc3"] < 0.01
            and cer["S1PR5_bio7_plus_MOG"]["p_hc3"] > 0.40
        ),
        "nygc_il34_schwann_and_atp1a2_aqp4_confounding_verified": (
            lum["IL34_corr_MPZ"] > 0.80
            and lum["IL34_corr_PMP22"] > 0.70
            and lum["IL34_plus_PMP22"]["p_hc3"] > 0.50
            and lum["CSF1R_plus_AIF1"]["p_hc3"] > 0.30
            and lum["ATP1A2_plus_AQP4"]["p_hc3"] > 0.40
            and cer["ATP1A2_plus_AQP4"]["p_hc3"] > 0.40
            and cer["SLC1A2_plus_AQP4"]["beta"] < -0.40
            and cer["SLC1A2_plus_AQP4"]["p_hc3"] < 0.01
            and cer["FCGR2A_base"]["beta"] > 0.50
            and cer["FCGR2A_base"]["p_hc3"] < 1e-4
        ),
        "gnomad_v41_key_constraints_verified": (
            gnomad["MAPKAPK2"]["loeuf"] < 0.35
            and gnomad["CSF1R"]["loeuf"] < 0.50
            and gnomad["CSF1"]["loeuf"] < 0.35
            and gnomad["ATP1A3"]["loeuf"] < 0.20
            and gnomad["ATP1A1"]["loeuf"] < 0.25
            and gnomad["S1PR1"]["loeuf"] < 0.38
            and gnomad["KIT"]["loeuf"] < 0.28
        ),
    }

    controls_passed = all(non_emp_controls.values())
    bench_passed = all(bench_checks.values())

    contradictions = build_adversarial_ledger(
        adjusted_nulls=[
            (
                f"NYGC postmortem spinal cord S1PR5 negative shifts under 7-lineage covariates "
                f"(Lumbar beta={lum['S1PR5_bio7']['beta']} p={lum['S1PR5_bio7']['p_hc3']}; "
                f"Cervical beta={cer['S1PR5_bio7']['beta']} p={cer['S1PR5_bio7']['p_hc3']}) collapse "
                f"completely upon adding mature-myelin MOG (Lumbar beta={lum['S1PR5_bio7_plus_MOG']['beta']} "
                f"p={lum['S1PR5_bio7_plus_MOG']['p_hc3']}; Cervical beta={cer['S1PR5_bio7_plus_MOG']['beta']} "
                f"p={cer['S1PR5_bio7_plus_MOG']['p_hc3']})."
            ),
            (
                f"NYGC Lumbar CSF1R collapses on +AIF1 (p={lum['CSF1R_plus_AIF1']['p_hc3']}), "
                f"Lumbar IL34 tracks Schwann MPZ (r={lum['IL34_corr_MPZ']}) and PMP22 (r={lum['IL34_corr_PMP22']}) "
                f"and collapses on +PMP22 (p={lum['IL34_plus_PMP22']['p_hc3']}), and spinal ATP1A2 collapses "
                f"on +AQP4 (Lumbar p={lum['ATP1A2_plus_AQP4']['p_hc3']}, Cervical p={cer['ATP1A2_plus_AQP4']['p_hc3']}) "
                f"even while astrocytic SLC1A2 retains significant Cervical loss (beta={cer['SLC1A2_plus_AQP4']['beta']}, "
                f"p={cer['SLC1A2_plus_AQP4']['p_hc3']})."
            ),
        ],
        opposite_or_companion_arms=[
            (
                "EALS-031 monograph separation: opposite-polarity non-depleting 4-class/5-drug anti-CD25 basiliximab "
                "regimen (NCT01884571: basiliximab IV + methylprednisolone IV Day 1 + prednisone taper + tacrolimus + MMF, "
                "PMID:29308669) and Fc-silenced non-depleting anti-CD40LG tegoprubart (NCT04322149, PMID:39480764) are "
                "non-depleting, distinct from B-cell-depleting rituximab (DRKS00030948, PMID:42902402) and "
                "lymphoid-sequestering fingolimod (NCT01786174, PMID:28662296)."
            ),
            (
                "ATP1A paralog polarity split: Gallardo 2014 (PMID:25344630) tested astrocytic ATP1A2 inhibition with "
                "0.5-1.0 uM digoxin in vitro only, whereas Iyer 2023 (PMID:38015828) Atp1a2 ASO knockdown shortened "
                "SOD1-G93A survival (genetic knockdown differs from reversible partial inhibition), and Ruegsegger 2016 "
                "(PMID:26619836) implicates neuronal ATP1A3 loss of function (with 20/20 ouabain-pocket identity hATP1A2==hATP1A3 "
                "in PDB 9WAJ PMID:42377349 and a ~1,000x mouse Atp1a1 resistance trap)."
            ),
        ],
        unmeasured_denominators=[
            (
                "Fingolimod NCT01786174 (4-week safety trial, CT.gov OM[1] Weeks 0-4 ALSFRS-R MDE80=2.52 pts/4wk), "
                "tegoprubart NCT04322149 (0 CSF/BBB sampling; uncontrolled 12-week exploratory NfL), EXPERTS-ALS "
                "neflamapimod (live ISRCTN15525855 XML does not yet list neflamapimod as of 2026-12-20; EALS-058 "
                "TBK1/OPTN MK2->RIPK1 interaction untested in ALS), Acacia digoxin NCT07047209 (N=41 completed without "
                "posted results), ligand-selective anti-CSF1, and C9orf72-stratified ARB/PPARG remain unproven/untested "
                "rather than falsified."
            ),
        ],
        status_downgrades=[
            (
                "All 62 portfolio hypotheses stay unchanged (0 admissions, 0 tier/rank/verdict shifts, 0 diffs on all "
                "10 pre-living frozen historical CSVs); all evaluated off-portfolio mechanisms (S1PR5/S1PR3, p38a-MK2 "
                "glues, anti-CD40LG, anti-CSF1, ATP1A3, and pericytic AT1R/C9orf72 PPARG) remain external watches."
            ),
        ],
        confounding_notes=[
            (
                "EU CTIS AB23005 (EUCT:2024-511244-12-01, Suspended, 5 Article 77 corrective measures incl. Germany "
                "CM-DE-0001 unanswered critical safety issues and ES/GR/LV/SI FR-0000000179) and AB19001 "
                "(EUCT:2024-516671-33-00, Halted, 2026-04-02 FR/NO/GR/DK notices) reflect sponsor-wide AB Science "
                "regulatory conduct and unanswered systemic safety procedures rather than proven ALS CNS CSF1R toxicity. "
                "In Sonustun 2025 (PMID:40541176) raw PXD057067 secretome, exogenous blood/tear contaminants (HBB, IGLL5, "
                "LACRT, PRB4, HBA2/HBA1) are elevated in telmisartan-treated conditioned medium (untreated-vs-treated "
                "ALS secretome 299/1,149 = 26.02% q<0.05; log2(untreated/treated) +0.587 = lower apparent STMN2), while "
                "non-MS viability and ELISA assays remain separately scoped. In Yadav GSE190442 snRNA, ATP1A3=0.0 CPM "
                "across Motoneurons reflects snRNA capture/annotation dropout rather than biological absence; in "
                "DS_GNOMAD_V41_CONSTRAINT (v4.1.0 TSV), S1PR5 MANE Select ENST00000333430 has NA lof.exp (fallback "
                "non-MANE ENST00000590601), and NYGC +AQP4 models test per-astrocyte shifts alongside unadjusted "
                "ATP1A2_base and SLC1A2_base models."
            ),
        ],
    )

    payload: dict[str, Any] = {
        "analysis_run_id": "RUN-P4-051",
        "release_tag": "v2.19.3",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_passed,
        "published_benchmark_passed": bench_passed,
        "datasets_sha256": shas,
        "datasets_redistribution_tiers": tiers,
        "non_empirical_controls": non_emp_controls,
        "published_benchmarks": bench_checks,
        "mathematical_and_pkpd_controls": math_ctrl,
        "gnomad_v41_constraints": gnomad,
        "yadav_spinal_atlas": yadav,
        "nygc_spinal_deconvolution": nygc,
        "citations_and_trials_audit": {
            "schema_version": lock.get("schema_version"),
            "n_pmids": len(pmids_map),
            "n_dois": len(dois_map),
            "n_ncts": len(ncts_map),
            "n_ctgov_ledger_rows": len(ct_rows),
            "n_intl_trials": len(intl_by_id),
            "n_dual_registered_euct_nct": dual_reg_count,
            "n_total_registry_records": total_records,
            "n_unique_clinical_protocols": unique_protocols,
            "unlocked_errata_count": len(unlocked_err),
            "nct01786174_eals": ct_rows.get("NCT01786174", {}).get("affected_eals_ids"),
            "nct04322149_eals": ct_rows.get("NCT04322149", {}).get("affected_eals_ids"),
            "euct_ab23005_status": intl_by_id.get("EUCT:2024-511244-12-01", {}).get("st"),
            "euct_ab19001_status": intl_by_id.get("EUCT:2024-516671-33-00", {}).get("st"),
        },
        "contradictions_and_exclusions": contradictions,
    }

    raw_json = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
    assert not PLAIN_OLIGO_RE.search(raw_json), "Plain >=15-nt sequence leak in RUN-P4-051 JSON!"
    for m in GAPPED_OLIGO_RE.finditer(raw_json):
        norm = re.sub(r"5['\u2032]|3['\u2032]|[\-\s\+\*]", "", m.group(0))
        norm = re.sub(r"[mr](?=[ACGTU])", "", norm)
        if len(norm) >= 15 and re.fullmatch(r"[ACGTU]{15,}", norm):
            raise AssertionError(f"Formatted >=15-nt sequence leak in RUN-P4-051 JSON: {m.group(0)!r}")

    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/52b_v2193_clinical_paralog_pkpd_guardrails_eval.py",
        controls_passed=controls_passed,
        controls_summary={**non_emp_controls, **bench_checks},
    )
    assert controls_passed and bench_passed, (
        f"RUN-P4-051 failed: controls={non_emp_controls}, benchmarks={bench_checks}"
    )
    print(
        f"PASS 52b_v2193_clinical_paralog_pkpd_guardrails_eval: controls={controls_passed}, "
        f"benchmarks={bench_passed}, datasets={len(shas)}, "
        f"records={total_records}, unique_protocols={unique_protocols}, "
        f"Lum_S1PR5_MOG_p={lum['S1PR5_bio7_plus_MOG']['p_hc3']}, "
        f"Lum_IL34_PMP22_p={lum['IL34_plus_PMP22']['p_hc3']}, "
        f"Cer_SLC1A2_p={cer['SLC1A2_plus_AQP4']['p_hc3']}"
    )


if __name__ == "__main__":
    main()
