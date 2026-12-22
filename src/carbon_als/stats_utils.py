"""Verified statistical primitives for CarbonALS exploratory and portfolio analyses.

Delegates canonical stdlib/SciPy invariants to `carbon_als.io_guards` (`bh_fdr_strict`,
`compute_mde_80`, `_clopper_pearson_ci`) rather than duplicating divergent formulas, and adds:
  - `clean_p`: explicit underflow-aware p-value formatting returning `(value, is_underflow_zero)`
  - `exact_fisher_2x2`: zero-marginal-safe & RFC-8259-safe 2x2 exact Fisher + Haldane-Anscombe OR/CI
  - `exact_two_group_perm`: float64-`fsum`-safe doubled one-sided exact permutation with MC fallback
  - `welch_test`: Welch two-sample t-test paired with exact noncentral-t finite-df `MDE80`
  - `bh_fdr`: index-preserving BH-FDR wrapper over `io_guards.bh_fdr_strict` handling `None`/`NaN`
  - `clopper_pearson_ci95`: fail-loud wrapper over `io_guards._clopper_pearson_ci`
  - `calibrated_union_attribution`: matched-control-calibrated multi-flag attribution decomposition

Layering invariant: `io_guards.py`, `fastq_forensics.py`, and `public_apis.py` remain pure-stdlib
and MUST NOT import this module.
"""
from __future__ import annotations

import itertools
import math
from typing import Any, Callable, Mapping, Sequence

import numpy as np
from scipy import stats

from .io_guards import _clopper_pearson_ci, bh_fdr_strict, compute_mde_80


def clean_p(val: float | int | None, *, floor: float = 1e-300) -> tuple[float | None, bool]:
    """Return `(formatted_p, is_underflow_zero)` without silently turning `0.0` into `None` or `1.0`.

    Raises `ValueError` on booleans or out-of-range (`< 0` or `> 1`) probabilities.
    """
    if val is None:
        return None, False
    if isinstance(val, bool):
        raise ValueError(f"INVALID_PVALUE_BOOL: {val!r}")
    fv = float(val)
    if not math.isfinite(fv):
        return None, False
    if fv < 0.0 or fv > 1.0:
        raise ValueError(f"PVALUE_OUT_OF_RANGE: {fv!r}")
    if fv == 0.0:
        return float(floor), True
    if fv < float(floor):
        return float(floor), True
    if fv < 1e-4:
        return float(f"{fv:.4e}"), False
    return round(fv, 6), False


def bh_fdr(pvals: Sequence[float | int | None]) -> list[float | None]:
    """Index-preserving Benjamini-Hochberg FDR delegating strictly to `io_guards.bh_fdr_strict`.

    Excludes `None` and non-finite entries from the family size `m` while preserving their positions
    as `None` in the output. Rejects booleans and probabilities outside `[0, 1]`.
    """
    valid_idx: list[int] = []
    valid_ps: list[float] = []
    for i, v in enumerate(pvals):
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BH_FDR_BOOL at index {i}: {v!r}")
        fv = float(v)
        if not math.isfinite(fv):
            continue
        if fv < 0.0 or fv > 1.0:
            raise ValueError(f"BH_FDR_PVALUE_OUT_OF_RANGE at index {i}: {fv!r}")
        valid_idx.append(i)
        valid_ps.append(fv)

    out: list[float | None] = [None] * len(pvals)
    if not valid_ps:
        return out
    qs = bh_fdr_strict(valid_ps)
    for idx, p_i, q_i in zip(valid_idx, valid_ps, qs):
        assert q_i >= p_i - 1e-15 and 0.0 <= q_i <= 1.0, f"BH_FDR_MONOTONICITY_BUG: q={q_i} < p={p_i}"
        out[idx] = q_i
    return out


def _format_monotone_bh_q(qv: float, p_floor: float | None = None) -> float:
    """Format BH-FDR `q` via `clean_p` without `round(q, 6)` underflow-to-0.0 and enforce `q >= p_floor`."""
    q_fmt, _ = clean_p(min(1.0, max(0.0, float(qv))))
    assert q_fmt is not None
    if p_floor is not None:
        pf = float(p_floor)
        if math.isfinite(pf) and q_fmt < pf:
            q_fmt = min(1.0, pf)
    return min(1.0, float(q_fmt))


def annotate_bh_fdr_rows(
    rows: Sequence[dict[str, Any]] | Mapping[Any, dict[str, Any]],
    *,
    p_key: str = "perm_p",
    eligible_fn: Callable[[dict[str, Any]], bool] | None = None,
    q_key: str = "bh_fdr_q",
    suppress_reason: str | None = None,
) -> tuple[int, str]:
    """Annotate mutable row dicts with BH-FDR `q_key`, cleanly omitting `q_key` when `m_tested == 0`.

    Prevents `ALL_NULL_EMITTED_COLUMN` on ceiling-suppressed or underpowered tables by popping any
    pre-existing `q_key` across all rows when zero eligible finite p-values exist, fails loud with
    `KeyError` if `p_key` is absent from all rows of a non-empty table (preventing silent typo
    masking), and formats `q` via `clean_p` clamped to `>= p_i` (preventing `round(q, 6) == 0.0`
    `BH_FDR_LESS_THAN_P` regressions).
    """
    row_list: list[dict[str, Any]] = list(rows.values()) if isinstance(rows, Mapping) else list(rows)
    for i, r in enumerate(row_list):
        if not isinstance(r, dict):
            raise TypeError(f"annotate_bh_fdr_rows expected dict at index {i}, got {type(r).__name__}")
    if not row_list:
        return 0, str(suppress_reason or "OMITTED_EMPTY_TABLE")
    if not any(p_key in r for r in row_list):
        raise KeyError(f"BH_FDR_MISSING_P_KEY: {p_key!r} absent from all {len(row_list)} rows")

    p_inputs: list[float | int | None] = []
    for r in row_list:
        if eligible_fn is not None and not eligible_fn(r):
            p_inputs.append(None)
        else:
            p_inputs.append(r.get(p_key))

    qs = bh_fdr(p_inputs)
    m_tested = sum(1 for q in qs if q is not None)
    if m_tested == 0:
        for r in row_list:
            r.pop(q_key, None)
        return 0, str(suppress_reason or "OMITTED_ZERO_ELIGIBLE_TESTS")

    for r, pv, qv in zip(row_list, p_inputs, qs):
        if qv is None:
            r[q_key] = None
        else:
            r[q_key] = _format_monotone_bh_q(qv, float(pv) if pv is not None else None)
    return m_tested, "BH_FDR_COMPUTED"


def clopper_pearson_ci95(
    k: int,
    n: int,
    *,
    alpha: float = 0.05,
    allow_zero_n: bool = False,
) -> tuple[float | None, float | None]:
    """Exact two-sided Clopper-Pearson confidence interval delegating to `io_guards._clopper_pearson_ci`.

    Never returns fake `(0.0, 0.0)` sentinels on `n <= 0`: raises `ValueError` by default or returns
    `(None, None)` when `allow_zero_n=True`.
    """
    if isinstance(k, bool) or isinstance(n, bool):
        raise ValueError(f"INVALID_BOOL_COUNTS: k={k!r}, n={n!r}")
    if n <= 0:
        if allow_zero_n and n == 0 and k == 0:
            return (None, None)
        raise ValueError(f"Clopper-Pearson requires n > 0, got k={k}, n={n}")
    return _clopper_pearson_ci(int(k), int(n), alpha=alpha)


def exact_fisher_2x2(a: int, b: int, c: int, d: int) -> dict[str, Any]:
    """Zero-marginal-safe and strict-RFC-8259-safe 2x2 exact Fisher test with Haldane-Anscombe OR/CI.

    - If any row or column marginal sum is `0`, returns `odds_ratio_exact=None`, `odds_ratio_haldane=None`,
      `ci95_haldane=None`, `p_fisher_two_sided=1.0`, and `zero_marginal=True`.
    - If all marginals are `> 0` and `b * c == 0` (infinite exact OR), returns `odds_ratio_exact=None`
      with `odds_ratio_exact_is_infinite=True` (never emitting `float('inf')`) alongside finite
      Haldane-Anscombe `odds_ratio_haldane` and `ci95_haldane`.
    """
    vals = (a, b, c, d)
    if any(isinstance(v, bool) or not isinstance(v, (int, np.integer)) or int(v) < 0 for v in vals):
        raise ValueError(f"INVALID_2X2_CELLS: {vals!r} (expected non-negative ints)")
    ia, ib, ic, id_ = int(a), int(b), int(c), int(d)
    zero_marginal = (ia + ib == 0) or (ic + id_ == 0) or (ia + ic == 0) or (ib + id_ == 0)
    if zero_marginal:
        return {
            "table_2x2": [[ia, ib], [ic, id_]],
            "zero_marginal": True,
            "odds_ratio_exact": None,
            "odds_ratio_exact_is_infinite": False,
            "odds_ratio_haldane": None,
            "ci95_haldane": None,
            "p_fisher_two_sided": 1.0,
            "p_fisher_underflow_or_zero": False,
        }

    orr, pv = stats.fisher_exact([[ia, ib], [ic, id_]], alternative="two-sided")
    is_inf = (ib * ic == 0) and (ia * id_ > 0)
    if is_inf or not math.isfinite(float(orr)):
        or_ex = None
        is_inf = True
    else:
        or_ex = round(float(orr), 4)

    aa, bb, cc, dd = ia + 0.5, ib + 0.5, ic + 0.5, id_ + 0.5
    or_ha_v = (aa * dd) / (bb * cc)
    se = math.sqrt(1.0 / aa + 1.0 / bb + 1.0 / cc + 1.0 / dd)
    ci_lo = math.exp(math.log(or_ha_v) - 1.959964 * se)
    ci_hi = math.exp(math.log(or_ha_v) + 1.959964 * se)
    p_fmt, p_uf = clean_p(float(pv))
    return {
        "table_2x2": [[ia, ib], [ic, id_]],
        "zero_marginal": False,
        "odds_ratio_exact": or_ex,
        "odds_ratio_exact_is_infinite": is_inf,
        "odds_ratio_haldane": round(float(or_ha_v), 4),
        "ci95_haldane": [round(float(ci_lo), 4), round(float(ci_hi), 4)],
        "p_fisher_two_sided": p_fmt,
        "p_fisher_underflow_or_zero": p_uf,
    }


def exact_two_group_perm(
    a: Sequence[float | int | None],
    b: Sequence[float | int | None],
    *,
    max_exact_perms: int = 200_000,
    n_mc: int = 10_000,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Symmetric doubled one-sided exact permutation test (`2 * min(p_ge, p_le)`, capped at `1.0`).

    Consistent with `io_guards.exact_two_sided_perm_p` and `smalln_classifiers_ballots_qc.md`:
    uses `math.fsum` on subset sum `S_a` (monotone equivalent of `mean_a - mean_b`) with scale-aware
    ULP tolerance `1e-12 * max(1.0, sum(|x|))` so IEEE-754 summation-order drift never drops ties
    or the observed partition. Falls back cleanly to seeded Monte Carlo when `C(n_a+n_b, n_a) > max_exact_perms`.
    """
    xa: list[float] = []
    for v in a:
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BOOL_IN_PERM_A: {v!r}")
        fv = float(v)
        if not math.isfinite(fv):
            raise ValueError(f"NONFINITE_IN_PERM_A: {v!r}")
        xa.append(fv)

    xb: list[float] = []
    for v in b:
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BOOL_IN_PERM_B: {v!r}")
        fv = float(v)
        if not math.isfinite(fv):
            raise ValueError(f"NONFINITE_IN_PERM_B: {v!r}")
        xb.append(fv)

    na, nb = len(xa), len(xb)
    if na < 2 or nb < 2:
        return {
            "n_a": na,
            "n_b": nb,
            "mean_a": round(math.fsum(xa) / na, 5) if na > 0 else None,
            "mean_b": round(math.fsum(xb) / nb, 5) if nb > 0 else None,
            "delta": round(math.fsum(xa) / na - math.fsum(xb) / nb, 5) if (na > 0 and nb > 0) else None,
            "perm_p": None,
            "is_exact": False,
            "exact_perm_p": None,
            "min_possible_p": None,
            "method": "UNDERPOWERED_N_LT_2",
        }

    comb = xa + xb
    n_tot = na + nb
    obs_sa = math.fsum(xa)
    ma = obs_sa / na
    mb = math.fsum(xb) / nb
    scale = max(1.0, math.fsum(abs(x) for x in comb))
    tol = 1e-12 * scale
    n_choose = math.comb(n_tot, na)

    if n_choose <= max_exact_perms:
        min_p_raw = min(1.0, 2.0 / float(n_choose))
        ge = 0
        le = 0
        for idxs in itertools.combinations(range(n_tot), na):
            sa = math.fsum(comb[i] for i in idxs)
            if sa >= obs_sa - tol:
                ge += 1
            if sa <= obs_sa + tol:
                le += 1
        p_val = min(1.0, 2.0 * min(ge, le) / float(n_choose))
        method = "EXACT_DOUBLED_ONE_SIDED"
    else:
        min_p_raw = min(1.0, 2.0 / float(n_mc + 1))
        rng = np.random.default_rng(seed)
        arr = np.asarray(comb, dtype=np.float64)
        ge = 0
        le = 0
        for _ in range(n_mc):
            perm = rng.permutation(arr)
            sa = float(math.fsum(perm[:na].tolist()))
            if sa >= obs_sa - tol:
                ge += 1
            if sa <= obs_sa + tol:
                le += 1
        p_ge = float(ge + 1) / float(n_mc + 1)
        p_le = float(le + 1) / float(n_mc + 1)
        p_val = min(1.0, 2.0 * min(p_ge, p_le))
        method = f"MONTE_CARLO_{n_mc}"

    if p_val < min_p_raw - 1e-12:
        raise RuntimeError(f"PERM_P_BELOW_MIN_FLOOR: p={p_val} < min_p={min_p_raw}")
    p_fmt, _ = clean_p(p_val)
    min_fmt, _ = clean_p(min_p_raw)
    is_ex = bool(method.startswith("EXACT"))
    return {
        "n_a": na,
        "n_b": nb,
        "mean_a": round(ma, 5),
        "mean_b": round(mb, 5),
        "delta": round(ma - mb, 5),
        "perm_p": p_fmt,
        "is_exact": is_ex,
        "exact_perm_p": p_fmt if is_ex else None,
        "min_possible_p": min_fmt,
        "method": method,
    }


def exact_paired_sign_flip_perm(
    deltas: Sequence[float | int | None],
    *,
    max_exact_nonzero: int = 18,
    n_mc: int = 10_000,
    seed: int = 20261221,
) -> dict[str, Any]:
    """Two-sided paired sign-flip permutation test computing `min_possible_p` strictly from `n_nonzero` pairs.

    Exact enumeration runs for `n_nonzero <= max_exact_nonzero` (`2 / 2**n_nonzero` floor, requiring `n_nonzero >= 6`
    to achieve `p < 0.05`); falls back to deterministic seeded Monte Carlo for larger `n_nonzero` (emitting
    `exact_perm_p = None` and `is_exact = False`).
    """
    vals: list[float] = []
    for v in deltas:
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BOOL_IN_PAIRED_DELTAS: {v!r}")
        fv = float(v)
        if math.isfinite(fv):
            vals.append(fv)
    n_tot = len(vals)
    nz = [x for x in vals if abs(x) > 1e-15]
    n_nz = len(nz)
    if n_tot < 2 or n_nz == 0:
        return {
            "n_pairs": n_tot,
            "n_nonzero": n_nz,
            "mean_delta": round(math.fsum(vals) / n_tot, 6) if n_tot > 0 else None,
            "perm_p": 1.0 if (n_tot >= 2 and n_nz == 0) else None,
            "is_exact": bool(n_tot >= 2 and n_nz == 0),
            "exact_perm_p": 1.0 if (n_tot >= 2 and n_nz == 0) else None,
            "min_possible_p": 1.0 if (n_tot >= 2 and n_nz == 0) else None,
            "method": "ZERO_NONZERO_DELTAS" if (n_tot >= 2 and n_nz == 0) else "UNDERPOWERED_N_LT_2",
        }
    obs_abs = abs(math.fsum(nz))
    scale = max(1.0, math.fsum(abs(x) for x in nz))
    tol = 1e-12 * scale
    if n_nz <= max_exact_nonzero:
        tot_perms = 1 << n_nz
        ge = 0
        for signs in itertools.product((-1.0, 1.0), repeat=n_nz):
            if abs(math.fsum(s * v for s, v in zip(signs, nz))) >= obs_abs - tol:
                ge += 1
        p_raw = min(1.0, float(ge) / float(tot_perms))
        min_raw = min(1.0, 2.0 / float(tot_perms))
        method = "EXACT_SIGN_FLIP"
        is_ex = True
    else:
        rng = np.random.default_rng(seed)
        arr = np.asarray(nz, dtype=np.float64)
        ge = 0
        for _ in range(n_mc):
            sgn = rng.choice((-1.0, 1.0), size=n_nz)
            if abs(float(math.fsum((sgn * arr).tolist()))) >= obs_abs - tol:
                ge += 1
        p_raw = min(1.0, float(ge + 1) / float(n_mc + 1))
        min_raw = min(1.0, 1.0 / float(n_mc + 1))
        method = f"MONTE_CARLO_{n_mc}"
        is_ex = False
    p_fmt, _ = clean_p(p_raw)
    mp_fmt, _ = clean_p(min_raw)
    return {
        "n_pairs": n_tot,
        "n_nonzero": n_nz,
        "mean_delta": round(math.fsum(vals) / n_tot, 6),
        "perm_p": p_fmt,
        "is_exact": is_ex,
        "exact_perm_p": p_fmt if is_ex else None,
        "min_possible_p": mp_fmt,
        "method": method,
    }


def welch_test(
    a: Sequence[float | int | None],
    b: Sequence[float | int | None],
    *,
    input_scale: str = "log2",
    alpha: float = 0.05,
    power: float = 0.80,
) -> dict[str, Any]:
    """Welch two-sample t-test paired with exact noncentral-t finite-df `MDE80` via `io_guards.compute_mde_80`.

    Enforces honest scale labeling: `input_scale="log2"` (default) emits `log2fc`/`mde80` and rejects impossible
    `|x| > 50` un-logged values; `input_scale="linear"` emits `delta_mean` (6 decimals) + `mde80_linear` with no
    `log2fc` key. Never emits fake `welch_p=1.0` on separated zero-variance arms.
    """
    sc = str(input_scale or "").strip().lower()
    if sc not in ("log2", "linear"):
        raise ValueError(f"INVALID_INPUT_SCALE: expected 'log2' or 'linear', got {input_scale!r}")

    xa_l: list[float] = []
    for v in a:
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BOOL_IN_WELCH_A: {v!r}")
        fv = float(v)
        if math.isfinite(fv):
            if sc == "log2" and abs(fv) > 50.0:
                raise ValueError(
                    f"WELCH_LOG2_SCALE_EXCEEDED: |x|={abs(fv)} > 50 under input_scale='log2' "
                    "(pass input_scale='linear' or use welch_rpm_log2() for RPM/count inputs)"
                )
            xa_l.append(fv)
    xb_l: list[float] = []
    for v in b:
        if v is None:
            continue
        if isinstance(v, bool):
            raise ValueError(f"INVALID_BOOL_IN_WELCH_B: {v!r}")
        fv = float(v)
        if math.isfinite(fv):
            if sc == "log2" and abs(fv) > 50.0:
                raise ValueError(
                    f"WELCH_LOG2_SCALE_EXCEEDED: |x|={abs(fv)} > 50 under input_scale='log2' "
                    "(pass input_scale='linear' or use welch_rpm_log2() for RPM/count inputs)"
                )
            xb_l.append(fv)

    def _pack(
        *,
        na_: int,
        nb_: int,
        diff_: float | None,
        se_: float | None,
        df_: float | None,
        wp_: float | None,
        uf_: bool,
        mde_: float | None,
        status_: str,
    ) -> dict[str, Any]:
        base: dict[str, Any] = {
            "input_scale": sc,
            "n_a": na_,
            "n_b": nb_,
        }
        if sc == "log2":
            base["log2fc"] = round(diff_, 4) if diff_ is not None else None
            base["se"] = round(se_, 5) if se_ is not None else None
            base["df"] = round(df_, 3) if df_ is not None else None
            base["welch_p"] = wp_
            base["welch_p_underflow_or_zero"] = uf_
            base["mde80"] = mde_
        else:
            base["delta_mean"] = round(diff_, 6) if diff_ is not None else None
            base["se"] = round(se_, 6) if se_ is not None else None
            base["df"] = round(df_, 3) if df_ is not None else None
            base["welch_p"] = wp_
            base["welch_p_underflow_or_zero"] = uf_
            base["mde80_linear"] = mde_
        base["status"] = status_
        return base

    na, nb = len(xa_l), len(xb_l)
    if na < 2 or nb < 2:
        return _pack(na_=na, nb_=nb, diff_=None, se_=None, df_=None, wp_=None, uf_=False, mde_=None, status_="UNDERPOWERED_N_LT_2")
    xa = np.asarray(xa_l, dtype=np.float64)
    xb = np.asarray(xb_l, dtype=np.float64)
    ma, mb = float(np.mean(xa)), float(np.mean(xb))
    diff = ma - mb
    va, vb = float(np.var(xa, ddof=1)), float(np.var(xb, ddof=1))
    s_a, s_b = va / na, vb / nb
    se = math.sqrt(s_a + s_b)
    if se <= 1e-15:
        st_lbl = "ZERO_VARIANCE_IDENTICAL" if abs(diff) <= 1e-15 else "ZERO_VARIANCE_SEPARATED"
        return _pack(
            na_=na, nb_=nb, diff_=diff, se_=0.0, df_=None, wp_=None, uf_=False,
            mde_=0.0 if st_lbl == "ZERO_VARIANCE_IDENTICAL" else None,
            status_=st_lbl,
        )
    if s_a <= 1e-30:
        df = float(nb - 1)
    elif s_b <= 1e-30:
        df = float(na - 1)
    else:
        df = ((s_a + s_b) ** 2) / ((s_a ** 2) / (na - 1) + (s_b ** 2) / (nb - 1))
    wp_raw = float(2.0 * stats.t.sf(abs(diff / se), df))
    wp_fmt, wp_uf = clean_p(wp_raw)
    mde80 = compute_mde_80(se, df=df, alpha=alpha, power=power)
    return _pack(na_=na, nb_=nb, diff_=diff, se_=se, df_=df, wp_=wp_fmt, uf_=wp_uf, mde_=mde80, status_="TESTED")


def welch_rpm_log2(
    rpms_a: Sequence[float | int | None],
    rpms_b: Sequence[float | int | None],
    *,
    pseudocount: float = 0.1,
    alpha: float = 0.05,
    power: float = 0.80,
) -> dict[str, Any]:
    """Run Welch t-test on `log2(RPM + pseudocount)` while co-reporting linear RPM means and deltas honestly."""
    if isinstance(pseudocount, bool) or not math.isfinite(float(pseudocount)) or float(pseudocount) <= 0.0:
        raise ValueError(f"INVALID_PSEUDOCOUNT: expected > 0, got {pseudocount!r}")
    pc = float(pseudocount)

    def _clean_nonneg(seq: Sequence[float | int | None], lbl: str) -> list[float]:
        out: list[float] = []
        for v in seq:
            if v is None:
                continue
            if isinstance(v, bool):
                raise ValueError(f"INVALID_BOOL_IN_RPM_{lbl}: {v!r}")
            fv = float(v)
            if not math.isfinite(fv):
                continue
            if fv < 0.0:
                raise ValueError(f"NEGATIVE_RPM_IN_{lbl}: {fv!r}")
            out.append(fv)
        return out

    ra = _clean_nonneg(rpms_a, "A")
    rb = _clean_nonneg(rpms_b, "B")
    la = [math.log2(x + pc) for x in ra]
    lb = [math.log2(x + pc) for x in rb]
    wt = welch_test(la, lb, input_scale="log2", alpha=alpha, power=power)
    ma = math.fsum(ra) / len(ra) if ra else None
    mb = math.fsum(rb) / len(rb) if rb else None
    d_rpm = round(ma - mb, 4) if (ma is not None and mb is not None) else None
    l2_val = wt["log2fc"]
    sign_div = bool(
        d_rpm is not None
        and l2_val is not None
        and ((d_rpm > 0.0 and l2_val < 0.0) or (d_rpm < 0.0 and l2_val > 0.0))
    )
    return {
        "transform": f"log2(RPM + {pc})",
        "pseudocount": pc,
        "mean_rpm_a": round(ma, 4) if ma is not None else None,
        "mean_rpm_b": round(mb, 4) if mb is not None else None,
        "delta_rpm": d_rpm,
        "fold_ratio_linear_means": round(ma / mb, 4) if (ma is not None and mb is not None and mb > 0.0) else None,
        "linear_vs_log2_sign_divergent": sign_div,
        **wt,
    }


def calibrated_union_attribution(
    case_flags: Mapping[str, Sequence[str]],
    ctrl_flags: Mapping[str, Sequence[str]],
    *,
    flag_order: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Matched-control-calibrated multi-flag union attribution preventing uncalibrated `k/N` headlines.

    Computes exact Clopper-Pearson 95% CIs, signed `risk_diff = p_case - p_ctrl`,
    `excess_attributable_fraction_cases = (p_case - p_ctrl) / p_case` (`None` when `p_case == 0`),
    non-negative clamped `excess_attributable_fraction_nonneg`, and exact 2x2 Fisher tests for both
    the multi-flag union and every individual flag.
    """
    n_case = len(case_flags)
    n_ctrl = len(ctrl_flags)
    if n_case == 0 or n_ctrl == 0:
        raise ValueError(f"calibrated_union_attribution requires non-empty case and ctrl maps (got {n_case}, {n_ctrl})")

    case_sets = {k: {str(f) for f in fs if str(f).strip()} for k, fs in case_flags.items()}
    ctrl_sets = {k: {str(f) for f in fs if str(f).strip()} for k, fs in ctrl_flags.items()}
    all_flags = list(flag_order) if flag_order is not None else sorted(
        {f for s in case_sets.values() for f in s} | {f for s in ctrl_sets.values() for f in s}
    )

    def _summarize_binary(hits_c: int, hits_n: int) -> dict[str, Any]:
        p1 = hits_c / float(n_case)
        p0 = hits_n / float(n_ctrl)
        rd = p1 - p0
        af = (rd / p1) if p1 > 0.0 else None
        af_nn = max(0.0, af) if af is not None else None
        return {
            "case_hits": hits_c,
            "case_n": n_case,
            "case_rate": round(p1, 4),
            "case_ci95": list(clopper_pearson_ci95(hits_c, n_case)),
            "ctrl_hits": hits_n,
            "ctrl_n": n_ctrl,
            "ctrl_rate": round(p0, 4),
            "ctrl_ci95": list(clopper_pearson_ci95(hits_n, n_ctrl)),
            "risk_diff_case_minus_ctrl": round(rd, 4),
            "excess_attributable_fraction_cases": round(af, 4) if af is not None else None,
            "excess_attributable_fraction_nonneg": round(af_nn, 4) if af_nn is not None else None,
            "fisher_2x2": exact_fisher_2x2(hits_c, n_case - hits_c, hits_n, n_ctrl - hits_n),
        }

    u_case = sum(1 for s in case_sets.values() if bool(s))
    u_ctrl = sum(1 for s in ctrl_sets.values() if bool(s))
    union_res = _summarize_binary(u_case, u_ctrl)
    union_res["case_residual_unflagged_n"] = n_case - u_case
    union_res["ctrl_residual_unflagged_n"] = n_ctrl - u_ctrl

    per_flag = {
        fk: _summarize_binary(
            sum(1 for s in case_sets.values() if fk in s),
            sum(1 for s in ctrl_sets.values() if fk in s),
        )
        for fk in all_flags
    }
    return {
        "union": union_res,
        "per_flag": per_flag,
        "note": "Unpaired group-matched baseline calibration; verify comparable feature detectability/depth between case and control universes.",
    }


def compare_two_group_panel(
    records: Sequence[Mapping[str, Any]],
    *,
    group_key: str,
    group_a: str,
    group_b: str,
    value_keys: Sequence[str],
    unit_key: str = "donor_id",
    parent_donor_key: str | None = None,
    allow_nested_replicates: bool = False,
    scale: str = "log2_rpm",
    pseudocount: float = 0.1,
    small_n_perm_cutoff: int = 6,
    allow_shared_units: bool = False,
    max_exact_perms: int = 200_000,
    n_mc: int = 10_000,
    seed: int = 20261221,
    alpha: float = 0.05,
    power: float = 0.80,
) -> dict[str, Any]:
    """Donor/unit-collapsed two-group panel contrast with scale-matched exact permutation & small-N BH-FDR guard.

    Collapses replicate records to `unit_key` means on the raw input scale first (failing loud on missing/blank
    `unit_key`, zero-match groups, or shared units across `group_a` and `group_b` unless `allow_shared_units=True`),
    optionally validates hierarchical nesting under `parent_donor_key` (refusing nested or shared-parent
    pseudoreplicates unless `allow_nested_replicates=True`, while emitting per-feature `donor_level_achievable_p_floor`),
    transforms once into identical `(xa, xb)` vectors for BOTH `welch_test` and `exact_two_group_perm`, gates
    `p_primary` to `perm["perm_p"]` when `min(n_a, n_b) < small_n_perm_cutoff` or `min_possible_p >= alpha - 1e-12`
    or `welch["status"] != "TESTED"`, and computes BH-FDR strictly over `p_primary`.
    """
    sc = str(scale or "").strip().lower()
    if sc not in ("log2_rpm", "log2", "linear"):
        raise ValueError(f"INVALID_PANEL_SCALE: expected 'log2_rpm', 'log2', or 'linear', got {scale!r}")
    if sc == "log2_rpm" and (isinstance(pseudocount, bool) or not math.isfinite(float(pseudocount)) or float(pseudocount) <= 0.0):
        raise ValueError(f"INVALID_PSEUDOCOUNT: expected > 0, got {pseudocount!r}")
    vkeys = [str(k) for k in value_keys if str(k).strip()]
    if not vkeys:
        raise ValueError("compare_two_group_panel requires at least one value_key")
    pdk: str | None = None
    if parent_donor_key is not None:
        pdk = str(parent_donor_key).strip()
        if not pdk:
            raise ValueError("INVALID_PARENT_DONOR_KEY: parent_donor_key must be non-blank when provided")

    recs_a = [r for r in records if r.get(group_key) == group_a]
    recs_b = [r for r in records if r.get(group_key) == group_b]
    if not recs_a or not recs_b:
        raise ValueError(
            f"EMPTY_GROUP_MATCH: {group_key}=={group_a!r} matched {len(recs_a)}, "
            f"{group_key}=={group_b!r} matched {len(recs_b)}"
        )

    def _group_by_unit(recs: list[Mapping[str, Any]], grp_lbl: str) -> dict[str, list[Mapping[str, Any]]]:
        by_u: dict[str, list[Mapping[str, Any]]] = {}
        for idx, r in enumerate(recs):
            raw_u = r.get(unit_key)
            u_str = str(raw_u).strip() if raw_u is not None else ""
            if not u_str or u_str.lower() in ("none", "nan", "na"):
                raise ValueError(f"MISSING_UNIT_KEY: record #{idx} in group {grp_lbl!r} has blank {unit_key!r}")
            by_u.setdefault(u_str, []).append(r)
        return by_u

    units_a = _group_by_unit(recs_a, group_a)
    units_b = _group_by_unit(recs_b, group_b)
    shared_units = sorted(set(units_a) & set(units_b))
    if shared_units and not allow_shared_units:
        raise ValueError(
            f"OVERLAPPING_UNITS_USE_PAIRED_TEST: {len(shared_units)} shared {unit_key}(s) across "
            f"{group_a!r} and {group_b!r} (first={shared_units[:3]!r}; use exact_paired_sign_flip_perm or pass allow_shared_units=True)"
        )

    unit_to_parent: dict[str, str] = {}
    parents_a: set[str] = set()
    parents_b: set[str] = set()
    shared_parents: list[str] = []
    is_nested_donors = False
    if pdk is not None:
        unit_parents_all: dict[str, set[str]] = {}
        for grp_lbl, by_u in ((group_a, units_a), (group_b, units_b)):
            for u_id, rlist in by_u.items():
                for idx_r, r in enumerate(rlist):
                    raw_p = r.get(pdk)
                    p_str = str(raw_p).strip() if raw_p is not None else ""
                    if not p_str or p_str.lower() in ("none", "nan", "na"):
                        raise ValueError(
                            f"MISSING_PARENT_DONOR_KEY: unit {u_id!r} record #{idx_r} in group {grp_lbl!r} has blank {pdk!r}"
                        )
                    unit_parents_all.setdefault(u_id, set()).add(p_str)
        for u_id, pset in sorted(unit_parents_all.items()):
            if len(pset) > 1:
                raise ValueError(
                    f"INCONSISTENT_UNIT_TO_PARENT_DONOR_MAP: {unit_key}={u_id!r} maps to multiple {pdk} values {sorted(pset)!r}"
                )
            unit_to_parent[u_id] = next(iter(pset))
        parents_a = {unit_to_parent[u] for u in units_a}
        parents_b = {unit_to_parent[u] for u in units_b}
        shared_parents = sorted(parents_a & parents_b)
        is_nested_donors = (len(parents_a) < len(units_a)) or (len(parents_b) < len(units_b)) or bool(shared_parents)
        if shared_parents and not allow_nested_replicates:
            raise ValueError(
                f"SHARED_PARENT_DONORS_USE_PAIRED_OR_EXPLICIT_OVERRIDE: {len(shared_parents)} shared {pdk}(s) across "
                f"{group_a!r} and {group_b!r} (first={shared_parents[:3]!r}; use paired/mixed model or pass allow_nested_replicates=True)"
            )
        if is_nested_donors and not allow_nested_replicates:
            raise ValueError(
                f"NESTED_REPLICATES_USE_DONOR_COLLAPSE: {len(units_a)}/{len(units_b)} {unit_key}s collapse to "
                f"{len(parents_a)}/{len(parents_b)} {pdk}s (collapse to unit_key={pdk!r} or pass allow_nested_replicates=True)"
            )

    na_u, nb_u = len(units_a), len(units_b)
    max_reps = max(max(len(v) for v in units_a.values()), max(len(v) for v in units_b.values()))
    pc = float(pseudocount)
    welch_scale = "linear" if sc == "linear" else "log2"

    def _unit_means_with_ids(by_u: dict[str, list[Mapping[str, Any]]], vk: str) -> tuple[list[str], list[float]]:
        out_ids: list[str] = []
        out_u: list[float] = []
        for u_id in sorted(by_u):
            vals: list[float] = []
            for r in by_u[u_id]:
                raw_v = r.get(vk)
                if raw_v is None:
                    continue
                if isinstance(raw_v, bool):
                    raise ValueError(f"INVALID_BOOL_VALUE: unit={u_id!r}, key={vk!r}, val={raw_v!r}")
                fv = float(raw_v)
                if math.isfinite(fv):
                    if sc == "log2_rpm" and fv < 0.0:
                        raise ValueError(f"NEGATIVE_RPM_VALUE: unit={u_id!r}, key={vk!r}, val={fv!r}")
                    vals.append(fv)
            if vals:
                out_ids.append(u_id)
                out_u.append(math.fsum(vals) / len(vals))
        return out_ids, out_u

    raw_rows: dict[str, dict[str, Any]] = {}
    p_primaries: list[float | None] = []
    for i_vk, vk in enumerate(vkeys):
        ua_ids, ra = _unit_means_with_ids(units_a, vk)
        ub_ids, rb = _unit_means_with_ids(units_b, vk)
        xa = [math.log2(x + pc) for x in ra] if sc == "log2_rpm" else list(ra)
        xb = [math.log2(x + pc) for x in rb] if sc == "log2_rpm" else list(rb)

        wt = welch_test(xa, xb, input_scale=welch_scale, alpha=alpha, power=power)
        pm = exact_two_group_perm(xa, xb, max_exact_perms=max_exact_perms, n_mc=n_mc, seed=seed + i_vk)

        min_p = pm["min_possible_p"]
        use_perm = bool(
            min(len(xa), len(xb)) < int(small_n_perm_cutoff)
            or (min_p is not None and float(min_p) >= float(alpha) - 1e-12)
            or wt["status"] != "TESTED"
        )
        if use_perm:
            p_prim = pm["perm_p"]
            p_src = ("exact_perm" if pm["is_exact"] else "mc_perm") if p_prim is not None else None
        else:
            p_prim = wt["welch_p"]
            p_src = "welch" if p_prim is not None else None
        p_primaries.append(p_prim)

        feat: dict[str, Any] = {
            "n_units_a": len(xa),
            "n_units_b": len(xb),
            "frac_zero_a": round(sum(1 for x in ra if x == 0.0) / len(ra), 4) if ra else None,
            "frac_zero_b": round(sum(1 for x in rb if x == 0.0) / len(rb), 4) if rb else None,
            "welch_p": wt["welch_p"],
            "welch_status": wt["status"],
            "df": wt["df"],
            "perm_p": pm["perm_p"],
            "exact_perm_p": pm["exact_perm_p"],
            "is_exact_perm": pm["is_exact"],
            "perm_method": pm["method"],
            "min_possible_p": min_p,
            "underpowered_for_alpha_05": bool(min_p is None or float(min_p) >= float(alpha) - 1e-12),
            "p_primary": p_prim,
            "p_primary_source": p_src,
        }
        if pdk is not None:
            f_pa = {unit_to_parent[u] for u in ua_ids}
            f_pb = {unit_to_parent[u] for u in ub_ids}
            f_shared = f_pa & f_pb
            n_pa, n_pb = len(f_pa), len(f_pb)
            if n_pa == 0 or n_pb == 0:
                df_raw = 1.0
            elif f_shared:
                df_raw = min(1.0, 2.0 / float(1 << len(f_shared)))
            else:
                df_raw = min(1.0, 2.0 / float(math.comb(n_pa + n_pb, n_pa)))
            df_fmt, _ = clean_p(df_raw)
            feat["n_parent_donors_a"] = n_pa
            feat["n_parent_donors_b"] = n_pb
            feat["pseudoreplicated_below_donor_level"] = bool(n_pa < len(xa) or n_pb < len(xb) or bool(f_shared))
            feat["donor_level_achievable_p_floor"] = df_fmt
        if sc == "log2_rpm":
            ma = math.fsum(ra) / len(ra) if ra else None
            mb = math.fsum(rb) / len(rb) if rb else None
            d_rpm = round(ma - mb, 4) if (ma is not None and mb is not None) else None
            l2_v = wt["log2fc"]
            feat["mean_rpm_a"] = round(ma, 4) if ma is not None else None
            feat["mean_rpm_b"] = round(mb, 4) if mb is not None else None
            feat["delta_rpm"] = d_rpm
            feat["fold_ratio_linear_means"] = round(ma / mb, 4) if (ma is not None and mb is not None and mb > 0.0) else None
            feat["log2fc"] = l2_v
            feat["linear_vs_log2_sign_divergent"] = bool(
                d_rpm is not None
                and l2_v is not None
                and ((d_rpm > 0.0 and l2_v < 0.0) or (d_rpm < 0.0 and l2_v > 0.0))
            )
            feat["mde80"] = wt["mde80"]
        elif sc == "log2":
            feat["mean_a"] = pm["mean_a"]
            feat["mean_b"] = pm["mean_b"]
            feat["log2fc"] = wt["log2fc"]
            feat["mde80"] = wt["mde80"]
        else:
            feat["mean_a"] = pm["mean_a"]
            feat["mean_b"] = pm["mean_b"]
            feat["delta_mean"] = wt["delta_mean"]
            feat["mde80_linear"] = wt["mde80_linear"]
        raw_rows[vk] = feat

    qs = bh_fdr(p_primaries)
    m_tested = sum(1 for p in p_primaries if p is not None)
    n_fdr_05 = 0
    if m_tested > 0:
        for vk, pv, qv in zip(vkeys, p_primaries, qs):
            q_fmt = _format_monotone_bh_q(qv, float(pv) if pv is not None else None) if qv is not None else None
            raw_rows[vk]["bh_fdr_q"] = q_fmt
            mp = raw_rows[vk]["min_possible_p"]
            raw_rows[vk]["min_possible_fdr_single_hit"] = (
                _format_monotone_bh_q(min(1.0, float(m_tested) * float(mp)), float(mp))
                if (mp is not None and m_tested > 0)
                else None
            )
            if q_fmt is not None and q_fmt < float(alpha):
                n_fdr_05 += 1
        bh_status = "BH_FDR_COMPUTED"
    else:
        bh_status = "OMITTED_ZERO_ELIGIBLE_TESTS"

    if min(na_u, nb_u) < 2:
        uoi = "SINGLE_UNIT_UNDERPOWERED"
    elif shared_units:
        uoi = "UNIT_COLLAPSED_WITH_SHARED_UNITS_OVERRIDE"
    elif pdk is not None and is_nested_donors:
        uoi = (
            "PSEUDOREPLICATED_SHARED_PARENT_DONORS_OVERRIDE"
            if shared_parents
            else "PSEUDOREPLICATED_NESTED_REPLICATES_OVERRIDE"
        )
    else:
        uoi = "UNIT_COLLAPSED_INDEPENDENT"

    out_panel: dict[str, Any] = {
        "group_a": group_a,
        "group_b": group_b,
        "unit_key": unit_key,
        "unit_of_inference": uoi,
        "n_records_a": len(recs_a),
        "n_records_b": len(recs_b),
        "n_units_a": na_u,
        "n_units_b": nb_u,
        "n_shared_units": len(shared_units),
        "max_reps_per_unit": max_reps,
        "scale": sc,
        "pseudocount": pc if sc == "log2_rpm" else None,
        "small_n_perm_cutoff": int(small_n_perm_cutoff),
        "m_tested_for_bh_fdr": m_tested,
        "bh_fdr_status": bh_status,
        "n_fdr_lt_05": n_fdr_05,
        "features": raw_rows,
    }
    if pdk is not None:
        out_panel["parent_donor_key"] = pdk
        out_panel["n_parent_donors_a"] = len(parents_a)
        out_panel["n_parent_donors_b"] = len(parents_b)
        out_panel["n_shared_parent_donors"] = len(shared_parents)
        out_panel["pseudoreplicated_below_donor_level"] = bool(is_nested_donors)
    return out_panel
