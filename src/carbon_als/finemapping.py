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
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp

W_GWAS_CC = 0.04
W_QTL_QUANT = 0.0225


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
