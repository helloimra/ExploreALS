"""External-LD fine-mapping, colocalization, and LD-consistency diagnostics for CarbonALS.

Implements:
  - Wakefield (2009) approximate Bayes factors (`wakefield_log_abf`)
  - Giambartolomei et al. (2014, PMID:24830394) & Wallace (2021, PMID:34587156) Bayesian
    colocalization with actual off-window Wakefield log-ABF mass (`coloc_from_log_abfs`, `coloc_abf`)
  - Zou et al. (2022, PMID:35853082) `estimate_s_rss(method='null-mle')`, leave-one-out
    conditional `kriging_rss_diagnostics`, finite-sample QTL z-score adjustment
    (`finite_sample_z_adjust`), and IBSS `susie_rss` with two-part external-LD
    anti-cancellation guards:
      1. Sub-threshold bootstrap guard (`max_lbf_L1 < min_lbf_tot` blocks phantom L>=2 CSs).
      2. Collinear opposite-sign twin-SNP guard (`|r(top1, top2)| >= 0.90` with opposite
         posterior effect signs relative to LD sign and `lbf_tot > max_lbf_L1 + gain`),
         preserving genuinely distinct (`|r| < 0.90`) multi-causal signals.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp

W_GWAS_CC = 0.04
W_QTL_QUANT = 0.0225

COMPLEMENT_BASES: dict[str, str] = {"A": "T", "T": "A", "C": "G", "G": "C"}
PALINDROMIC_ALLELE_PAIRS: frozenset[tuple[str, str]] = frozenset({("A", "T"), ("T", "A"), ("C", "G"), ("G", "C")})
# Canonical cp5_q1_extracted_windows.pkl.gz QTL allele-sign field per resource family (05a_q1 L669):
# Bryois aligns via `bry_sign`, whereas BOTH Humphrey spinal QTLs and MiGA microglia eQTLs align via `hum_sign`.
CP5_QTL_SIGN_KEY_MAP: dict[str, str] = {
    "bryois": "bry_sign",
    "humphrey": "hum_sign",
    "miga": "hum_sign",
}


def wakefield_log_abf(beta: np.ndarray, se: np.ndarray, W: float) -> np.ndarray:
    """Per-SNP Wakefield approximate log-Bayes factor."""
    b_arr = np.asarray(beta, dtype=np.float64)
    s_arr = np.asarray(se, dtype=np.float64)
    v = np.square(s_arr)
    z2 = np.square(b_arr / s_arr)
    r = W / (W + v)
    return 0.5 * (np.log(1.0 - r) + r * z2)


def coloc_from_log_abfs(
    l1: np.ndarray,
    l2: np.ndarray,
    *,
    p1: float = 1e-4,
    p2: float = 1e-4,
    p12: float = 1e-5,
    n_background_pad: int = 0,
    off_l1: np.ndarray | None = None,
    off_l2: np.ndarray | None = None,
) -> dict[str, float]:
    """Wakefield/Wallace Bayesian colocalization from per-SNP log-ABFs.

    Accepts actual off-window Wakefield log-ABFs (`off_l1`, `off_l2`) so subset-window
    SuSiE-RSS retains real off-window H1/H2/H3 signal mass instead of zero-padding away
    off-window peaks.
    """
    a1 = np.asarray(l1, dtype=np.float64)
    a2 = np.asarray(l2, dtype=np.float64)
    if len(a1) == 0 or len(a2) == 0:
        return {"PP.H0": 1.0, "PP.H1": 0.0, "PP.H2": 0.0, "PP.H3": 0.0, "PP.H4": 0.0}
    if off_l1 is not None and off_l2 is not None and len(off_l1) > 0:
        a1 = np.concatenate([a1, np.asarray(off_l1, dtype=np.float64)])
        a2 = np.concatenate([a2, np.asarray(off_l2, dtype=np.float64)])
    elif n_background_pad > 0:
        pad = np.zeros(int(n_background_pad), dtype=np.float64)
        a1 = np.concatenate([a1, pad])
        a2 = np.concatenate([a2, pad])
    s1 = float(logsumexp(a1))
    s2 = float(logsumexp(a2))
    s12 = float(logsumexp(a1 + a2))
    diff = s12 - (s1 + s2)
    log_h3_sum = -np.inf if diff >= -1e-12 else (s1 + s2) + math.log1p(-math.exp(diff))
    logs = np.array(
        [
            0.0,
            math.log(p1) + s1,
            math.log(p2) + s2,
            math.log(p1) + math.log(p2) + log_h3_sum if math.isfinite(log_h3_sum) else -np.inf,
            math.log(p12) + s12,
        ],
        dtype=np.float64,
    )
    pps = np.exp(logs - float(logsumexp(logs)))
    return {f"PP.H{i}": round(float(pps[i]), 5) for i in range(5)}


def coloc_abf(
    b1: np.ndarray,
    se1: np.ndarray,
    b2: np.ndarray,
    se2: np.ndarray,
    *,
    w1: float = W_GWAS_CC,
    w2: float = W_QTL_QUANT,
    p1: float = 1e-4,
    p2: float = 1e-4,
    p12: float = 1e-5,
) -> dict[str, float]:
    """Single-causal-variant Wakefield coloc.abf from effect estimates and standard errors."""
    return coloc_from_log_abfs(
        wakefield_log_abf(b1, se1, w1),
        wakefield_log_abf(b2, se2, w2),
        p1=p1,
        p2=p2,
        p12=p12,
    )


def estimate_s_rss_null_mle(z: np.ndarray, R: np.ndarray) -> float:
    """Exact Zou et al. (2022, PMID:35853082) susieR::estimate_s_rss(method='null-mle')."""
    z_vec = np.asarray(z, dtype=np.float64)
    R_sym = 0.5 * (np.asarray(R, dtype=np.float64) + np.asarray(R, dtype=np.float64).T)
    evals, evecs = np.linalg.eigh(R_sym)
    evals = np.maximum(evals, 0.0)
    u2 = np.square(evecs.T @ z_vec)

    def _neg_loglik(s: float) -> float:
        d = np.maximum((1.0 - s) * evals + s, 1e-10)
        return 0.5 * float(np.sum(np.log(d) + u2 / d))

    res = minimize_scalar(_neg_loglik, bounds=(1e-6, 1.0 - 1e-6), method="bounded")
    return round(float(res.x), 5)


def kriging_rss_diagnostics(z: np.ndarray, R: np.ndarray, s_hat: float = 0.01) -> dict[str, Any]:
    """Zou et al. (2022, PMID:35853082) leave-one-out conditional kriging_rss allele-flip diagnostic."""
    z_vec = np.asarray(z, dtype=np.float64)
    p = len(z_vec)
    if p < 2:
        return {"n_flip_outliers": 0, "max_abs_z_krig": 0.0, "max_flip_loglr": 0.0}
    R_sym = 0.5 * (np.asarray(R, dtype=np.float64) + np.asarray(R, dtype=np.float64).T)
    ridge = min(0.25, max(0.01, float(s_hat)))
    Sigma = (1.0 - ridge) * R_sym + ridge * np.eye(p)
    Omega = np.linalg.inv(Sigma)
    omega_diag = np.maximum(np.diag(Omega), 1e-12)
    oz = Omega @ z_vec
    z_krig = oz / np.sqrt(omega_diag)
    mu_cond = z_vec - oz / omega_diag
    flip_loglr = -2.0 * omega_diag * z_vec * mu_cond
    is_flip_outlier = (flip_loglr > 2.0) & (np.abs(z_krig) > 2.0)
    return {
        "n_flip_outliers": int(np.sum(is_flip_outlier)),
        "max_abs_z_krig": round(float(np.max(np.abs(z_krig))), 3),
        "max_flip_loglr": round(float(np.max(flip_loglr)), 3),
    }


def finite_sample_z_adjust(z: np.ndarray, n_sample: int | None) -> np.ndarray:
    """Zou et al. (2022) PVE-to-z finite-sample adjustment: z_adj = z / sqrt(1 + z^2 / (n - 2))."""
    z_vec = np.asarray(z, dtype=np.float64)
    if n_sample is None or n_sample <= 4:
        return z_vec
    return z_vec / np.sqrt(1.0 + np.square(z_vec) / float(n_sample - 2))


def susie_rss(
    z: np.ndarray,
    R: np.ndarray,
    *,
    L: int = 5,
    s_hat: float = 0.01,
    max_iter: int = 200,
    tol: float = 1e-4,
    coverage: float = 0.95,
    min_abs_corr: float = 0.5,
    min_lbf_tot: float = 4.6,
    max_lbf_cancellation_gain: float = 1.0,
    collinear_twin_r_threshold: float = 0.90,
) -> dict[str, Any]:
    """IBSS SuSiE-RSS with exact simplex normalization and two-part external-LD anti-cancellation guards."""
    z_vec = np.asarray(z, dtype=np.float64)
    p = len(z_vec)
    if p < 2:
        return {
            "pip": np.array([1.0], dtype=np.float64) if p == 1 else np.zeros(0, dtype=np.float64),
            "credible_sets": [],
            "rejected_credible_sets": [],
            "lbf_matrix": np.zeros((0, p), dtype=np.float64),
            "max_lbf_L1": 0.0,
            "converged": True,
        }
    R_raw = 0.5 * (np.asarray(R, dtype=np.float64) + np.asarray(R, dtype=np.float64).T)
    ridge = min(0.25, max(0.01, float(s_hat)))
    R_reg = (1.0 - ridge) * R_raw + ridge * np.eye(p)
    L_eff = min(L, p)
    alpha = np.full((L_eff, p), 1.0 / p, dtype=np.float64)
    mu = np.zeros((L_eff, p), dtype=np.float64)
    lbf_mat = np.zeros((L_eff, p), dtype=np.float64)
    V = np.zeros(L_eff, dtype=np.float64)
    grid_v = (0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)
    b_bar = np.zeros((L_eff, p), dtype=np.float64)
    R_b_sum = np.zeros(p, dtype=np.float64)
    log_pi = -math.log(p)

    z2_raw = np.square(z_vec)
    max_lbf_L1 = 0.0
    for cv in grid_v:
        sh = cv / (1.0 + cv)
        ml_c = float(logsumexp(0.5 * (-math.log1p(cv) + sh * z2_raw) + log_pi))
        if ml_c > max_lbf_L1:
            max_lbf_L1 = ml_c

    converged = False
    for _ in range(max_iter):
        max_diff = 0.0
        for l in range(L_eff):
            R_b_minus_l = R_b_sum - R_reg @ b_bar[l]
            r_l = z_vec - R_b_minus_l
            r2 = np.square(r_l)
            best_v, best_ml = 0.0, 0.0
            for cv in grid_v:
                sh = cv / (1.0 + cv)
                lbf_c = 0.5 * (-math.log1p(cv) + sh * r2)
                ml_c = float(logsumexp(lbf_c + log_pi))
                if ml_c > best_ml:
                    best_ml, best_v = ml_c, cv
            V[l] = best_v
            if best_v == 0.0:
                new_alpha = np.full(p, 1.0 / p)
                new_mu = np.zeros(p)
                new_lbf = np.zeros(p)
            else:
                sh = best_v / (1.0 + best_v)
                new_lbf = 0.5 * (-math.log1p(best_v) + sh * r2)
                lp = new_lbf + log_pi
                new_alpha = np.exp(lp - float(logsumexp(lp)))
                new_mu = sh * r_l
            new_b_bar = new_alpha * new_mu
            max_diff = max(max_diff, float(np.max(np.abs(new_alpha - alpha[l]))))
            alpha[l], mu[l], lbf_mat[l] = new_alpha, new_mu, new_lbf
            R_b_sum = R_b_minus_l + R_reg @ new_b_bar
            b_bar[l] = new_b_bar
        if max_diff < tol:
            converged = True
            break

    active_l = [l for l in range(L_eff) if V[l] > 0.0]
    top_by_l = {l: int(np.argmax(alpha[l])) for l in active_l}
    collinear_cancel_l: set[int] = set()
    for i_idx, l1 in enumerate(active_l):
        for l2 in active_l[i_idx + 1:]:
            t1, t2 = top_by_l[l1], top_by_l[l2]
            r12 = float(R_raw[t1, t2])
            if abs(r12) >= collinear_twin_r_threshold and (float(mu[l1, t1]) * float(mu[l2, t2]) * r12) < 0.0:
                collinear_cancel_l.add(l1)
                collinear_cancel_l.add(l2)

    cs_list: list[dict[str, Any]] = []
    rejected_cs: list[dict[str, Any]] = []
    accepted_l: list[int] = []
    for l in active_l:
        lbf_tot = float(logsumexp(lbf_mat[l] + log_pi))
        order = np.argsort(-alpha[l])
        cs_idx, cum = [], 0.0
        for idx in order:
            cs_idx.append(int(idx))
            cum += float(alpha[l, idx])
            if cum >= coverage:
                break
        min_r = float(np.min(np.abs(R_raw[np.ix_(cs_idx, cs_idx)]))) if len(cs_idx) > 1 else 1.0
        if min_r < min_abs_corr:
            continue
        reasons = []
        if not converged:
            reasons.append("ibss_not_converged")
        if lbf_tot < min_lbf_tot:
            reasons.append(f"lbf_tot_lt_{min_lbf_tot}")
        if len(active_l) >= 2 and max_lbf_L1 < min_lbf_tot:
            reasons.append("subthreshold_univariate_L1_ld_cancellation")
        if l in collinear_cancel_l and lbf_tot > max_lbf_L1 + max_lbf_cancellation_gain:
            reasons.append("collinear_opposite_sign_twin_ld_cancellation")
        cs_rec = {
            "l_index": l,
            "size": len(cs_idx),
            "coverage": round(cum, 4),
            "min_abs_r": round(min_r, 4),
            "lbf_tot": round(lbf_tot, 3),
            "top_idx": cs_idx[0],
            "top_alpha": round(float(alpha[l, cs_idx[0]]), 4),
        }
        if reasons:
            cs_rec["rejection_reasons"] = reasons
            rejected_cs.append(cs_rec)
        else:
            cs_list.append(cs_rec)
            accepted_l.append(l)

    pip = (1.0 - np.prod(1.0 - alpha[accepted_l], axis=0)) if accepted_l else np.zeros(p, dtype=np.float64)
    return {
        "pip": pip,
        "lbf_matrix": lbf_mat,
        "credible_sets": cs_list,
        "rejected_credible_sets": rejected_cs,
        "max_lbf_L1": round(max_lbf_L1, 3),
        "converged": converged,
    }


def _clean_num(val: Any, nd: int | None = 5) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    fv = float(val)
    if not math.isfinite(fv):
        return None
    if fv == 0.0:
        fv = 0.0
    if nd is None:
        return fv
    out = round(fv, nd)
    return 0.0 if out == 0.0 else out


def resolve_cp5_qtl_sign_key(resource: str) -> str:
    """Return the canonical cp5_q1 allele-sign key (`bry_sign` vs `hum_sign`) for a QTL resource.

    Prevents silent sign mismatches (e.g. aligning MiGA microglia eQTLs with `bry_sign` instead of `hum_sign`).
    """
    low = str(resource or "").strip().lower()
    for prefix, key in CP5_QTL_SIGN_KEY_MAP.items():
        if low == prefix or low.startswith(f"{prefix}_"):
            return key
    raise ValueError(
        f"Unknown cp5_q1 QTL resource {resource!r}; expected prefix in {sorted(CP5_QTL_SIGN_KEY_MAP)}"
    )


def harmonize_beta_strict(
    ea_ref: str,
    oa_ref: str,
    ea_src: str,
    oa_src: str,
    beta_src: float,
    *,
    f_ref: float | None = None,
    f_src: float | None = None,
    eaf_tol: float = 0.12,
    ambig_lo: float = 0.42,
    ambig_hi: float = 0.58,
) -> float | None:
    """Strictly align `beta_src` (relative to `ea_src`) onto `ea_ref`/`oa_ref`.

    For palindromic A/T or C/G SNPs, requires finite non-ambiguous EAFs outside `[ambig_lo, ambig_hi]`
    and EAF concordance within `eaf_tol`; returns `None` (never silent fallthrough) on ambiguity or strand flip.
    """
    er, or_, es, os_ = ea_ref.upper(), oa_ref.upper(), ea_src.upper(), oa_src.upper()
    if (er, or_) in PALINDROMIC_ALLELE_PAIRS:
        if f_ref is None or f_src is None or not (math.isfinite(f_ref) and math.isfinite(f_src)):
            return None
        if ambig_lo <= f_ref <= ambig_hi or ambig_lo <= f_src <= ambig_hi:
            return None
        if er == es and or_ == os_:
            if abs(f_ref - f_src) < eaf_tol:
                return float(beta_src)
            if abs(f_ref - (1.0 - f_src)) < eaf_tol:
                return None
            return None
        if er == os_ and or_ == es:
            if abs(f_ref - (1.0 - f_src)) < eaf_tol:
                return -float(beta_src)
            if abs(f_ref - f_src) < eaf_tol:
                return None
            return None
        return None
    if er == es and or_ == os_:
        return float(beta_src)
    if er == os_ and or_ == es:
        return -float(beta_src)
    if COMPLEMENT_BASES.get(es) == er and COMPLEMENT_BASES.get(os_) == or_:
        return float(beta_src)
    if COMPLEMENT_BASES.get(es) == or_ and COMPLEMENT_BASES.get(os_) == er:
        return -float(beta_src)
    return None


def compute_dprime_bound(r: float, p1: float, p2: float) -> float | None:
    """Compute exact two-locus |D'| = |D| / D_max from signed r and allele frequencies p1, p2."""
    if not (0.0 < p1 < 1.0 and 0.0 < p2 < 1.0 and math.isfinite(r)):
        return None
    d_val = r * math.sqrt(p1 * (1.0 - p1) * p2 * (1.0 - p2))
    d_max = min(p1 * (1.0 - p2), (1.0 - p1) * p2) if d_val >= 0.0 else min(p1 * p2, (1.0 - p1) * (1.0 - p2))
    if d_max <= 1e-12:
        return None
    return min(1.0, abs(d_val) / d_max)


def cojo_conditional_one(
    idx_target: int,
    idx_cond: list[int],
    betas: np.ndarray,
    ses: np.ndarray,
    neffs: np.ndarray,
    R: np.ndarray,
    *,
    collinear_r2_max: float = 0.80,
    max_vif: float = 5.0,
) -> dict[str, Any]:
    """Exact Yang et al. (2012, PubMed 22426310) joint multivariable COJO estimate with unequal-N overlap
    weighting and hard VIF >= `max_vif` (R^2 >= `collinear_r2_max`) identifiability refusal.
    """
    b_arr = np.asarray(betas, dtype=np.float64)
    s_arr = np.asarray(ses, dtype=np.float64)
    n_arr = np.asarray(neffs, dtype=np.float64)
    R_arr = np.asarray(R, dtype=np.float64)
    if idx_target in idx_cond:
        return {
            "status": "IS_CONDITIONING_SNP",
            "r2_with_cond": 1.0,
            "vif": None,
            "beta_cond": None,
            "se_cond": None,
            "z_cond": None,
            "p_cond": None,
        }
    z_all = b_arr / s_arr
    c_arr = np.asarray(idx_cond, dtype=int)
    n_c = n_arr[c_arr]
    w_cc = np.sqrt(np.minimum.outer(n_c, n_c) / np.maximum.outer(n_c, n_c))
    R_cc = R_arr[np.ix_(c_arr, c_arr)] * w_cc
    if len(idx_cond) > 1:
        eig_cc = np.linalg.eigvalsh(R_cc)
        if float(np.min(eig_cc)) < 1e-3:
            return {
                "status": "COLLINEAR_CONDITIONING_SET",
                "r2_with_cond": None,
                "vif": None,
                "beta_cond": None,
                "se_cond": None,
                "z_cond": None,
                "p_cond": None,
            }
    w_jc = np.sqrt(np.minimum(n_arr[idx_target], n_c) / np.maximum(n_arr[idx_target], n_c))
    r_jc = R_arr[idx_target, c_arr] * w_jc
    r_jc_raw = R_arr[idx_target, c_arr]
    try:
        inv_R_cc = np.linalg.inv(R_cc)
        inv_R_raw = np.linalg.inv(R_arr[np.ix_(c_arr, c_arr)])
    except np.linalg.LinAlgError:
        return {
            "status": "SINGULAR_CONDITIONING_SET",
            "r2_with_cond": None,
            "vif": None,
            "beta_cond": None,
            "se_cond": None,
            "z_cond": None,
            "p_cond": None,
        }
    r2_raw = float(r_jc_raw @ inv_R_raw @ r_jc_raw)
    r2_eff = float(r_jc @ inv_R_cc @ r_jc)
    r2_clamped = min(0.99999, max(0.0, r2_raw))
    vif_val = 1.0 / max(1e-5, 1.0 - max(r2_raw, r2_eff))
    if r2_raw >= collinear_r2_max or r2_eff >= collinear_r2_max or vif_val >= max_vif or (1.0 - r2_eff) <= 1e-4:
        return {
            "status": "BLOCKED_HIGH_VIF_GE_5",
            "r2_with_cond": _clean_num(r2_clamped, 5),
            "vif": _clean_num(vif_val, 3),
            "beta_marg": _clean_num(b_arr[idx_target], 5),
            "se_marg": _clean_num(s_arr[idx_target], 5),
            "z_marg": _clean_num(z_all[idx_target], 4),
            "beta_cond": None,
            "se_cond": None,
            "z_cond": None,
            "p_cond": None,
        }
    z_num = float(z_all[idx_target] - r_jc @ (inv_R_cc @ z_all[c_arr]))
    denom_var = max(1e-8, 1.0 - r2_eff)
    z_cond = z_num / math.sqrt(denom_var)
    beta_cond = float(s_arr[idx_target]) * (z_num / denom_var)
    se_cond = float(s_arr[idx_target]) / math.sqrt(denom_var)
    p_cond = max(float(2.0 * stats.norm.sf(abs(z_cond))), 1e-300)
    return {
        "status": "OK",
        "r2_with_cond": _clean_num(max(0.0, r2_raw), 5),
        "vif": _clean_num(vif_val, 3),
        "beta_marg": _clean_num(b_arr[idx_target], 5),
        "se_marg": _clean_num(s_arr[idx_target], 5),
        "z_marg": _clean_num(z_all[idx_target], 4),
        "p_marg": _clean_num(max(float(2.0 * stats.norm.sf(abs(z_all[idx_target]))), 1e-300), None),
        "beta_cond": _clean_num(beta_cond, 5),
        "se_cond": _clean_num(se_cond, 5),
        "z_cond": _clean_num(z_cond, 4),
        "p_cond": _clean_num(p_cond, None),
    }


def check_smr_gwas_lower_bound(
    smr_p: float,
    candidate_abs_z_map: dict[str, float],
) -> dict[str, Any]:
    """Enforce Zhu et al. (2016) SMR algebraic bound: T_SMR = Z_g^2 Z_q^2 / (Z_g^2 + Z_q^2) < Z_g^2.

    Any SNP proposed as the sole top-QTL driver of a published SMR p-value must strictly satisfy
    |Z_GWAS| > sqrt(chi2_1_isf(smr_p)).
    """
    p_val = float(smr_p)
    if not (0.0 < p_val < 1.0):
        raise ValueError(f"smr_p must lie strictly in (0, 1); got {smr_p!r}")
    t_smr = float(stats.chi2.isf(p_val, df=1))
    min_abs_z = math.sqrt(t_smr)
    per_cand: dict[str, dict[str, Any]] = {}
    for label, az in candidate_abs_z_map.items():
        az_f = abs(float(az))
        per_cand[label] = {
            "abs_z_gwas": _clean_num(az_f, 4),
            "can_drive_smr_alone": bool(az_f > min_abs_z),
        }
    return {
        "smr_p": _clean_num(p_val, None),
        "t_smr_chi2_1df": _clean_num(t_smr, 4),
        "strict_min_abs_z_gwas": _clean_num(min_abs_z, 4),
        "strict_max_p_gwas": _clean_num(p_val, None),
        "candidates": per_cand,
        "any_candidate_can_drive_alone": any(v["can_drive_smr_alone"] for v in per_cand.values()),
    }


_DNA_COMP = str.maketrans("ACGTacgt", "TGCAtgca")


def _revcomp_allele(allele: str) -> str:
    return allele.translate(_DNA_COMP)[::-1].upper()


def resolve_biallelic_variant_from_sumstats(
    ensembl_allele_string: str,
    *,
    effect_allele: str | None = None,
    other_allele: str | None = None,
    effect_allele_freq: float | None = None,
    ref_alt_freq: float | None = None,
    palindromic_eaf_band: tuple[float, float] = (0.42, 0.58),
    eaf_tol: float = 0.12,
) -> dict[str, Any]:
    """Resolve GRCh38 (ref, alt) safely against GWAS/QTL effect/other alleles instead of blind Ensembl alleles[1].

    Raises ValueError on unresolved multiallelic sites (when no effect_allele/other_allele is provided),
    on mismatched allele pairs, or on ambiguous palindromic A/T or C/G SNPs near 0.50 EAF.
    """
    raw_parts = [p.strip().upper() for p in str(ensembl_allele_string or "").split("/") if p.strip()]
    if len(raw_parts) < 2:
        raise ValueError(f"Malformed Ensembl allele_string (need REF/ALT+): {ensembl_allele_string!r}")
    ref = raw_parts[0]
    alts = raw_parts[1:]
    is_multiallelic = len(alts) > 1

    if effect_allele is None or other_allele is None:
        if is_multiallelic:
            raise ValueError(
                f"Multiallelic site {ensembl_allele_string!r} cannot select alleles[1] without explicit "
                "effect_allele and other_allele from GWAS/QTL summary statistics"
            )
        return {
            "ref": ref,
            "alt": alts[0],
            "is_multiallelic_in_ensembl": False,
            "effect_is_alt": None,
            "sign_multiplier_to_effect": None,
            "strand_flipped": False,
            "is_palindromic": ({ref, alts[0]} in ({"A", "T"}, {"C", "G"})),
            "resolution_mode": "STRICT_BIALLELIC_NO_SUMSTATS",
        }

    ea = str(effect_allele).strip().upper()
    oa = str(other_allele).strip().upper()
    if not ea or not oa or ea == oa:
        raise ValueError(f"Invalid effect_allele/other_allele pair: ({effect_allele!r}, {other_allele!r})")

    matched_alt: str | None = None
    strand_flipped = False
    for cand in alts:
        if {ref, cand} == {ea, oa}:
            matched_alt = cand
            break
    if matched_alt is None:
        ea_rc, oa_rc = _revcomp_allele(ea), _revcomp_allele(oa)
        for cand in alts:
            if {ref, cand} == {ea_rc, oa_rc}:
                matched_alt = cand
                ea, oa = ea_rc, oa_rc
                strand_flipped = True
                break
    if matched_alt is None:
        raise ValueError(
            f"GWAS/QTL alleles ({effect_allele!r}/{other_allele!r}) do not match Ensembl allele_string {ensembl_allele_string!r}"
        )

    is_palindromic = {ref, matched_alt} in ({"A", "T"}, {"C", "G"})
    if is_palindromic:
        lo_b, hi_b = palindromic_eaf_band
        if effect_allele_freq is None:
            raise ValueError(
                f"Palindromic SNP {ref}/{matched_alt} requires effect_allele_freq (and preferably ref_alt_freq) to disambiguate strand"
            )
        eaf_f = float(effect_allele_freq)
        if lo_b <= eaf_f <= hi_b:
            raise ValueError(
                f"Ambiguous palindromic SNP {ref}/{matched_alt}: effect_allele_freq={eaf_f:.4f} falls inside [{lo_b}, {hi_b}]"
            )
        if ref_alt_freq is not None:
            raf_f = float(ref_alt_freq)
            expected_raf = eaf_f if ea == matched_alt else (1.0 - eaf_f)
            if abs(expected_raf - raf_f) > eaf_tol:
                flipped_raf = 1.0 - expected_raf
                if abs(flipped_raf - raf_f) <= eaf_tol:
                    ea, oa = oa, ea
                    strand_flipped = not strand_flipped
                else:
                    raise ValueError(
                        f"Palindromic SNP {ref}/{matched_alt} EAF mismatch: sumstat EAF={eaf_f:.4f} vs ref_alt_freq={raf_f:.4f} (tol={eaf_tol})"
                    )

    effect_is_alt = ea == matched_alt
    return {
        "ref": ref,
        "alt": matched_alt,
        "is_multiallelic_in_ensembl": is_multiallelic,
        "effect_is_alt": effect_is_alt,
        "sign_multiplier_to_effect": 1 if effect_is_alt else -1,
        "strand_flipped": strand_flipped,
        "is_palindromic": is_palindromic,
        "resolution_mode": "SUMSTATS_MATCHED_PALINDROMIC_EAF" if is_palindromic else "SUMSTATS_MATCHED_DIRECT",
    }
