"""Glob-based workspace output integrity, AST dependency staleness, biosecurity, and contract verifier.

Eliminates manual filename whitelists by automatically discovering work/*/outputs/*.json, verifying:
  1. Strict RFC-8259 JSON (rejects NaN / Infinity).
  2. Coordinate-only biosecurity (0 raw >=15-nt nucleotide strings in outputs and caches).
  3. Schema-driven scientific contracts (AlphaGenome POSCTRL precedence + non-null canonical junctions;
     off-target on_target_0mm_self_hits >= 1 and 0mm pre-mRNA hard FAIL status).
  4. AST-resolved dependency staleness (flags any output JSON older than its producing script or
     imported concrete src/carbon_als/ modules; fails exit code under --strict-mtime).

Usage:
  .\\.venv\\Scripts\\python.exe scripts/check_work_outputs.py [--scope active|all] [--strict-mtime] [--phase 19] [--since-phase 19] [--exclude-phase 19]
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any
import unicodedata

SEQ_GUARD_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")
_PREPRINT_DOI_RE = re.compile(
    r"^10\.(?:1101/(?:(?:19|20)\d{2}\.\d{2}\.\d{2}\.\d+|\d{5,8})(?:v\d+)?$|64898/|21203/rs\.3|31219/|26434/|31234/)",
    re.IGNORECASE,
)
_PERM_POWERED_KEY_RE = re.compile(r"^(?:(?:.*_)?(?:exact_)?(?:perm_)?powered)$", re.IGNORECASE)
_LINEAR_DELTA_KEY_RE = re.compile(r"^delta_(?:rpm|cpm|tpm|psi|frac)(?:_.*)?$", re.IGNORECASE)
_EXACT_PERM_PROSE_RE = re.compile(
    r"\bexact[\s_-]+perm(?:utation)?[\s_-]*p\s*=\s*([0-9]+(?:\.[0-9]+)?(?:e[+-]?\d+)?)",
    re.IGNORECASE,
)
_INLINE_PY_REPR_RE = re.compile(
    r"\[\s*\(\s*['\"]|\[\s*\[\s*['\"]|\[\s*\{\s*['\"][A-Za-z0-9_.-]+['\"]\s*:|\{\s*['\"][A-Za-z0-9_.-]+['\"]\s*:|\[\s*'[^'\n]{1,120}'(?:\s*,\s*'[^'\n]{1,120}')+\s*\]"
)


def _scan_inline_py_repr_prose(data: Any, rel: str, errors: list[str]) -> None:
    """Detect leaked inline Python container reprs (`[('...'`, `['a', 'b']`, `{'k': ...}`) inside prose narrative blocks."""
    if not isinstance(data, dict):
        return
    def _walk(node: Any, spath: str) -> None:
        if isinstance(node, str):
            if _INLINE_PY_REPR_RE.search(node) or "\u2a09" in node:
                errors.append(
                    f"RAW_PYTHON_REPR_LEAK: {rel}@{spath}={node[:80]!r} "
                    f"(format prose cleanly without raw Python container reprs or raw Unicode operators)"
                )
        elif isinstance(node, list):
            for i, it in enumerate(node):
                _walk(it, f"{spath}[{i}]")
        elif isinstance(node, dict):
            for k, v in node.items():
                _walk(v, f"{spath}.{k}")

    for root_k in ("contradictions_and_exclusions", "status_digest", "study_design_context"):
        if root_k in data:
            _walk(data[root_k], root_k)


def _is_preprint_doi(doi: str | None) -> bool:
    s = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", str(doi or "").strip(), flags=re.IGNORECASE).strip()
    return bool(s and _PREPRINT_DOI_RE.match(s))
ARCHIVED_PREFIXES = ("phase1_", "phase1c_", "phase1d_", "phase2_")
ARCHIVED_WORK_DIRS = frozenset({
    "phase11_v26_discovery",
    "defyals_handoff_verification_2026_11_30",
})
ARCHIVED_RAW_HEADER_PROBES = {
    "phase1_pack_c_schema_audit.json",
    "phase1d_remaining_cohorts_audit.json",
}
PACK_C_OFFTARGET_PREFIXES = ("v15_followup_", "ws3_")
PHASE_DIR_NUM_RE = re.compile(r"^phase(\d+)(?:[a-z]?)(?:_|$)")
FROZEN_LEGACY_RULE_PHASES = frozenset({
    "phase3a_execution_safety",
    "phase3b_denovo_discovery",
    "phase4_final_synthesis",
})
FROZEN_MTIME_PHASES = FROZEN_LEGACY_RULE_PHASES | frozenset({
    "phase5_pack_c_expansion",
    "phase6_post_v20",
    "phase7_post_v21",
    "phase8_post_v22",
    "phase9_post_v23",
    "phase10_v25",
    "phase11_v26_discovery",
    "phase11_v26_ingestion",
    "phase12_v27_execution",
    "phase13_pre_dec15",
    "phase14_longread_csf",
    "phase15_unmined_modalities",
    "phase16_sals_bk_verify",
    "phase16_unmined_nmd_peptidome_mendelian",
    "phase17_forgeals_bridge",
    "phase18_efr3b_public_check",
    "phase19_targetals_public_and_decoupled_targets",
    "phase20_kinome_phospho_exploratory",
    "phase21_sarm1_baricitinib_phospho_followup",
    "phase22_deepmind_tools",
    "phase22c_deepmind_expansion",
    "phase23_exploratory_tools_pilot",
    "phase24_lb_intake_analysis",
    "phase25_post_dec15_catalyst_radar",
    "phase26_eals062_chr4p16_dissection",
})
_PRUNED_PHASE_SUBDIRS = frozenset({"__pycache__", "cache", "primary_downloads", "pseudobulks", ".git"})


def _walk_phase_files_pruned(pdir: Path, suffix: str) -> list[Path]:
    """Walk a phase directory for files ending with `suffix`, pruning heavy cache/download subtrees."""
    found: list[Path] = []
    for cur_root, dirnames, filenames in os.walk(pdir):
        dirnames[:] = sorted(d for d in dirnames if d not in _PRUNED_PHASE_SUBDIRS)
        for fn in sorted(filenames):
            if fn.endswith(suffix):
                found.append(Path(cur_root) / fn)
    return found


def _extract_phase_num(dir_name: str) -> int | None:
    m = PHASE_DIR_NUM_RE.match(dir_name)
    return int(m.group(1)) if m else None


def _phase_dir_matches_filter(
    dir_name: str,
    phases: set[int] | None = None,
    since_phase: int | None = None,
    exclude_phases: set[int] | None = None,
) -> bool:
    pnum = _extract_phase_num(dir_name)
    if phases is not None:
        if pnum not in phases:
            return False
    if since_phase is not None:
        if pnum is None or pnum < since_phase:
            return False
    if exclude_phases is not None and pnum in exclude_phases:
        return False
    return True


def _parse_phase_arg(raw_vals: list[str] | None) -> set[int] | None:
    if not raw_vals:
        return None
    out: set[int] = set()
    for item in raw_vals:
        for tok in str(item).split(","):
            tok = tok.strip()
            if tok:
                out.add(int(tok))
    return out or None


_BH_P_SIB_KEYS = frozenset({
    "welch_p", "p_welch", "p_hc3", "did_welch_p", "spearman_p", "p_spearman",
    "p_fe", "p_ols", "p_adj", "p_perm", "exact_perm_p", "perm_p", "p_paired_t",
    "p_fisher_two_sided", "auto_fisher_p", "fusion_fisher_p", "p_mwu",
    "fwd_binom_p_vs_50_50_het_only", "p_two_sided",
    "wk16_p_nominal_from_ci", "p_nominal_from_ci",
    "p_value", "p_val", "nominal_p", "covariate_adjusted_nominal_p", "p_primary",
})
_BH_FAM_TOKS = (
    "auto", "fusion", "did", "hc3", "welch", "spearman", "ols", "fe",
    "wk16", "perm", "fisher", "mwu", "binom", "exact", "paired",
)
_BH_NON_PROB_TOKS = (
    "n_", "count_", "_n_", "_count", "_hits", "_pass", "_passed", "_sig",
    "_alpha", "_threshold", "_cutoff", "_flag", "_method", "_mode", "_status",
    "_frac", "_rate", "_pairs", "_audited", "total_",
    "_m_tested", "_for_bh_fdr", "_tested_for", "_denom", "_family_size",
)
_BH_GENERIC_STEMS = frozenset({
    "", "panel", "global", "cohort", "all", "adjusted", "adj", "bh", "q", "fdr", "q_bh", "bh_fdr", "fdr_bh",
})


def _bh_prefix_stem(qk: str) -> str:
    """Return non-empty stem only when qk carries a leading prefix before `_bh_fdr`/`_q_bh`/`_fdr` (not `q_bh_<suffix>`)."""
    kl = str(qk).lower()
    for suf in ("_bh_fdr_q", "_bh_fdr", "_fdr_bh", "_q_bh", "_fdr", "_q_value"):
        if kl.endswith(suf):
            return kl[: -len(suf)].strip("_")
    return ""


def _is_nonbool_num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_prob_bh_key(k: str, *, broad_q_keys: bool = False) -> bool:
    kl = str(k).lower()
    if any(kl.startswith(p) for p in ("n_", "count_", "total_", "max_", "min_", "mean_", "median_")):
        return False
    if any(tok in kl for tok in _BH_NON_PROB_TOKS):
        return False
    if kl.startswith(("q_bh", "bh_fdr")) or kl.endswith(("_bh_fdr", "_q_bh")) or kl in ("fdr_bh", "bh_fdr", "q_bh"):
        return True
    if broad_q_keys and (kl.endswith("_fdr") or kl in ("fdr", "q_value")):
        return True
    return False


def _check_bh_fdr_monotonicity_dict(
    obj: dict[str, Any],
    rel: str,
    path: str,
    errors: list[str],
    *,
    broad_q_keys: bool = False,
    err_code: str = "BH_FDR_LESS_THAN_P",
) -> list[str]:
    """Consolidated family-aware BH-FDR monotonicity checker (strictly bool-safe, stem-aware, and metadata-key-safe)."""
    q_keys = [k for k in obj if _is_prob_bh_key(k, broad_q_keys=broad_q_keys) and _is_nonbool_num(obj[k])]
    if not q_keys:
        return []
    p_present = [k for k in _BH_P_SIB_KEYS if k in obj and _is_nonbool_num(obj[k])]
    for qk in q_keys:
        qv = float(obj[qk])
        if not math.isfinite(qv):
            continue
        if not broad_q_keys and (qv < -1e-12 or qv > 1.0 + 1e-12):
            errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} out of [0, 1])")
            continue
        q_low = str(qk).lower()
        pref_stem = _bh_prefix_stem(q_low)
        q_fams = [t for t in _BH_FAM_TOKS if t in q_low]

        # 1. If qk carries a non-generic prefix stem (e.g. continuous_nf_bh_fdr -> continuous_nf_hc3_ols.p_hc3),
        #    validate against the matching sibling sub-dict's p-value(s) without cross-family collision.
        if pref_stem and pref_stem not in _BH_GENERIC_STEMS:
            sub_ps: list[tuple[str, float]] = []
            for sk, sv in obj.items():
                if isinstance(sv, dict) and str(sk).lower().startswith(pref_stem):
                    for spk in _BH_P_SIB_KEYS:
                        if spk in sv and _is_nonbool_num(sv[spk]):
                            spv = float(sv[spk])
                            if math.isfinite(spv):
                                sub_ps.append((f"{sk}.{spk}", spv))
            if sub_ps:
                for sp_lbl, spv in sub_ps:
                    if qv < spv - 1e-12:
                        errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} < {sp_lbl}={spv})")
                continue
            _bh_scalar_sufs = (
                "_exact_perm_p", "_perm_p", "_fisher_p", "_welch_p", "_hc3_p",
                "_ols_p", "_spearman_p", "_mwu_p", "_p_val", "_p_value", "_nominal_p", "_p",
            )
            scalar_ps: list[tuple[str, float]] = []
            for sk, sv in obj.items():
                if not _is_nonbool_num(sv):
                    continue
                sk_low = str(sk).lower()
                if any(sk_low == f"{pref_stem}{suf}" for suf in _bh_scalar_sufs):
                    spv = float(sv)
                    if math.isfinite(spv):
                        scalar_ps.append((str(sk), spv))
            if scalar_ps:
                if q_fams:
                    fam_scalar = [(sk, spv) for sk, spv in scalar_ps if any(t in sk.lower() for t in q_fams)]
                    if fam_scalar:
                        scalar_ps = fam_scalar
                min_sk, min_sv = min(scalar_ps, key=lambda t: t[1])
                if qv < min_sv - 1e-12:
                    errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} < {min_sk}={min_sv})")
                continue

        if not p_present:
            continue
        if q_fams:
            matched_ps = [pk for pk in p_present if any(t in str(pk).lower() for t in q_fams)]
            for pk in matched_ps:
                pv = float(obj[pk])
                if math.isfinite(pv) and qv < pv - 1e-12:
                    errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} < {pk}={pv})")
        elif len(p_present) == 1:
            pk = p_present[0]
            pk_fams = [t for t in _BH_FAM_TOKS if t in str(pk).lower()]
            if pref_stem and pref_stem not in _BH_GENERIC_STEMS and pk_fams:
                # Non-generic prefixed q (e.g. top_quartile_bh_fdr) must not cross-collide with an unrelated named method p (e.g. spearman_p)
                continue
            pv = float(obj[pk])
            if math.isfinite(pv) and qv < pv - 1e-12:
                errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} < {pk}={pv})")
        else:
            if pref_stem and pref_stem not in _BH_GENERIC_STEMS:
                cand_ps = [pk for pk in p_present if str(pk).lower().startswith(pref_stem)]
            else:
                cand_ps = p_present
            finite_ps = [(pk, float(obj[pk])) for pk in cand_ps if math.isfinite(float(obj[pk]))]
            if finite_ps:
                min_pk, min_pv = min(finite_ps, key=lambda t: t[1])
                if qv < min_pv - 1e-12:
                    errors.append(f"{err_code}: {rel}@{path} ({qk}={qv} < min_p({min_pk})={min_pv})")
    return q_keys


def _check_zero_marginal_haldane_dict(obj: dict[str, Any], rel: str, path: str, errors: list[str]) -> None:
    """Fail loud if a 2x2 table with a zero row/column marginal emits a non-null Haldane/exact OR or CI."""
    pth_low = path.lower()
    if any(tok in pth_low for tok in ("self_test", "self_check", "synthetic", "calibration_gate")):
        return
    tbl = obj.get("table_2x2")
    if (
        isinstance(tbl, list)
        and len(tbl) == 2
        and all(isinstance(r, list) and len(r) == 2 and all(_is_nonbool_num(x) for x in r) for r in tbl)
    ):
        a, b = float(tbl[0][0]), float(tbl[0][1])
        c, d = float(tbl[1][0]), float(tbl[1][1])
        if (a + b == 0.0) or (c + d == 0.0) or (a + c == 0.0) or (b + d == 0.0):
            bad_fields = [
                fk for fk in ("odds_ratio_haldane", "odds_ratio_exact", "ci95_haldane")
                if obj.get(fk) is not None
            ]
            if bad_fields:
                errors.append(
                    f"ZERO_MARGINAL_HALDANE_OR: {rel}@{path} has zero-marginal table_2x2={tbl} "
                    f"with non-null {bad_fields} (must be null when any row/col marginal is 0)"
                )


_SINGLE_EXON_SENTINEL_STR_RE = re.compile(r"\b999[_,]?999\s*(?:nt|bp)\b", re.IGNORECASE)
_FTP_URL_HOST_RE = re.compile(r"\bftp://[A-Za-z0-9._-]+", re.IGNORECASE)
_FTP_PREFIX_END_RE = re.compile(r"\bftp://$", re.IGNORECASE)
_WAVE_TAG_PREFIX_RE = re.compile(r"^(?:w|wave|cp)([a-z0-9]+)_", re.IGNORECASE)
_CP_AUDIT_SUMMARY_RE = re.compile(r"^cp([a-z0-9]+)_hostile_audit_summary\.json$", re.IGNORECASE)
_POSITIVE_PROMOTION_STRONG_RE = re.compile(
    r"\b(?:PORTFOLIO_UPGRADE_CANDIDATE|PROMOTE_TO_[A-Z0-9_]+|PROMOTE_CANDIDATE|KEEP_CORE|UPGRADE_TO_CORE)\b"
)
_CONFIRMED_TOKEN_RE = re.compile(r"\bCONFIRMED_[A-Z0-9_]+\b")
_NEGATIVE_CONFIRM_MODIFIER_RE = re.compile(
    r"(?:NULL|NEG|ARTIFACT|FALSIF|CONFOUND|HOLD|DROP|UNPROVEN|FAIL|NO_|CEILING|INERT|EMPTY|ZERO|ABSENT|UNCONFIRMED)",
    re.IGNORECASE,
)


def _is_positive_promotion_verdict(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s:
        return False
    if _POSITIVE_PROMOTION_STRONG_RE.search(s):
        return True
    for m in _CONFIRMED_TOKEN_RE.finditer(s):
        tok = m.group(0)
        if not _NEGATIVE_CONFIRM_MODIFIER_RE.search(tok):
            return True
    return False


def _audit_ftp_url_ast(tree: ast.AST, rel_s: str, errors: list[str]) -> None:
    """AST-level ftp:// URL check ignoring docstrings and self_test/test_ helpers while catching JoinedStr/BinOp."""
    parent_map: dict[int, ast.AST] = {}
    docstring_ids: set[int] = set()
    for parent in ast.walk(tree):
        if isinstance(parent, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if (
                parent.body
                and isinstance(parent.body[0], ast.Expr)
                and isinstance(parent.body[0].value, ast.Constant)
                and isinstance(parent.body[0].value.value, str)
            ):
                docstring_ids.add(id(parent.body[0].value))
        for child in ast.iter_child_nodes(parent):
            parent_map[id(child)] = parent

    def _inside_exempt_fn(n: ast.AST) -> bool:
        cur: ast.AST | None = n
        while cur is not None:
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nm = cur.name.lower()
                if any(tok in nm for tok in ("self_test", "self_check", "synthetic", "test_")):
                    return True
            cur = parent_map.get(id(cur))
        return False

    reported_lines: set[int] = set()
    joined_child_ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            if _inside_exempt_fn(node):
                continue
            for v in node.values:
                joined_child_ids.add(id(v))
            hit = False
            for idx, part in enumerate(node.values):
                if isinstance(part, ast.Constant) and isinstance(part.value, str):
                    if _FTP_URL_HOST_RE.search(part.value):
                        hit = True
                        break
                    if _FTP_PREFIX_END_RE.search(part.value) and idx + 1 < len(node.values) and isinstance(node.values[idx + 1], ast.FormattedValue):
                        hit = True
                        break
            if hit and node.lineno not in reported_lines:
                reported_lines.add(node.lineno)
                errors.append(f"FTP_URL_IN_SCRIPT: {rel_s}:L{node.lineno} builds ftp:// URL in f-string (use https://)")
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            if _inside_exempt_fn(node):
                continue
            if (
                isinstance(node.left, ast.Constant)
                and isinstance(node.left.value, str)
                and _FTP_PREFIX_END_RE.search(node.left.value)
                and node.lineno not in reported_lines
            ):
                reported_lines.add(node.lineno)
                errors.append(f"FTP_URL_IN_SCRIPT: {rel_s}:L{node.lineno} concatenates ftp:// URL (use https://)")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if id(node) in docstring_ids or id(node) in joined_child_ids or _inside_exempt_fn(node):
                continue
            if _FTP_URL_HOST_RE.search(node.value) and node.lineno not in reported_lines:
                reported_lines.add(node.lineno)
                errors.append(f"FTP_URL_IN_SCRIPT: {rel_s}:L{node.lineno} contains ftp:// URL (use https://)")


def _scan_single_exon_sentinel_leaks(data: Any, rel: str, errors: list[str], path: str = "") -> None:
    """Reject raw single-exon sentinel strings ('999999nt', '999,999 bp', '999_999nt') leaked into output JSONs."""
    pl = path.lower()
    if any(tok in pl for tok in ("self_test", "self_check", "synthetic", "calibration_gate")):
        return
    if isinstance(data, str):
        m = _SINGLE_EXON_SENTINEL_STR_RE.search(data)
        if m is not None:
            errors.append(
                f"SINGLE_EXON_SENTINEL_STRING_LEAK: {rel}@{path or '<root>'} leaks raw single-exon sentinel "
                f"{m.group(0)!r} (render via carbon_als.offtarget_scanner.format_eej_distance)"
            )
    elif isinstance(data, dict):
        for k, v in data.items():
            nxt = f"{path}.{k}" if path else str(k)
            if isinstance(v, (dict, list, str)):
                _scan_single_exon_sentinel_leaks(v, rel, errors, nxt)
    elif isinstance(data, list):
        for i, v in enumerate(data):
            if isinstance(v, (dict, list, str)):
                _scan_single_exon_sentinel_leaks(v, rel, errors, f"{path}[{i}]")


def _check_synthesis_promotion_and_cp_integrity(
    items: list[tuple[Path, str, dict[str, Any]]],
    errors: list[str],
) -> None:
    """Enforce synthesis-level Rule-3 promotion honesty and ban circular same-wave cp* self-inclusion or null check counts."""
    failed_leaf_names: set[str] = set()
    failed_leaf_stems: set[str] = set()
    for fp, _rel, data in items:
        if not isinstance(data, dict):
            continue
        cg = data.get("calibration_gate") if isinstance(data.get("calibration_gate"), dict) else {}
        if data.get("published_benchmark_passed") is False or cg.get("published_benchmark_passed") is False:
            failed_leaf_names.add(fp.name.lower())
            failed_leaf_stems.add(fp.stem.lower())

    verdict_keys = frozenset({
        "verdict",
        "decision",
        "recommendation",
        "portfolio_action",
        "tier",
        "status",
        "epistemic_verdict",
        "proposed_action",
        "synthesis_verdict",
        "promotion_status",
    })
    leaf_ref_keys = frozenset({
        "source_leaves",
        "leaf_files",
        "included_leaves",
        "audited_leaves",
        "inputs",
        "upstream_files",
        "upstream_leaves",
        "source_files",
    })
    cp_count_keys = frozenset({
        "checks_passed",
        "n_checks_passed",
        "total_checks",
        "n_checks",
        "checks_total",
        "passed",
        "all_passed",
    })

    for fp, rel, data in items:
        if not isinstance(data, dict) or "synthesis" not in fp.name.lower():
            continue
        m_w = _WAVE_TAG_PREFIX_RE.match(fp.name)
        synth_tag = m_w.group(1).lower() if m_w else None
        same_wave_cp_name = f"cp{synth_tag}_hostile_audit_summary.json" if synth_tag else None

        def _walk_synth(node: Any, pth: str = "", in_leaf_ref: bool = False, in_cp_block: bool = False) -> None:
            pl = pth.lower()
            if any(
                tok in pl
                for tok in (
                    "self_test",
                    "self_check",
                    "synthetic",
                    "calibration_gate",
                    "contradictions_and_exclusions",
                    "expected_next_step",
                    "downstream_audit",
                )
            ):
                return
            if isinstance(node, dict):
                # 1. Intra-dict or cross-leaf failed-benchmark positive promotion check
                nd_cg = node.get("calibration_gate") if isinstance(node.get("calibration_gate"), dict) else {}
                local_failed = (
                    node.get("published_benchmark_passed") is False
                    or nd_cg.get("published_benchmark_passed") is False
                )
                ref_failed = False
                for rk in ("leaf_file", "source_json", "output_json", "source_file", "leaf_json"):
                    rv = node.get(rk)
                    if isinstance(rv, str) and rv.strip():
                        rlow = Path(rv.strip()).name.lower()
                        if rlow in failed_leaf_names or Path(rlow).stem in failed_leaf_stems:
                            ref_failed = True
                            break
                if local_failed or ref_failed:
                    for vk in verdict_keys:
                        if vk in node and _is_positive_promotion_verdict(node.get(vk)):
                            errors.append(
                                f"FAILED_BENCHMARK_PROMOTED_IN_SYNTHESIS: {rel}@{pth or '<root>'}.{vk}="
                                f"{node.get(vk)!r} promotes a task whose published_benchmark_passed is False"
                            )

                # 2. Same-wave cp* self-inclusion & null cp-check summary guard
                if in_cp_block:
                    null_cks = [ck for ck in cp_count_keys if ck in node and node.get(ck) is None]
                    if null_cks:
                        errors.append(
                            f"SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS: {rel}@{pth} has null checkpoint-audit "
                            f"check field(s) {sorted(null_cks)} (do not read unbuilt cp* summaries into synthesis)"
                        )
                for k, v in node.items():
                    ks = str(k)
                    kl = ks.lower()
                    nxt = f"{pth}.{ks}" if pth else ks
                    child_leaf_ref = in_leaf_ref or (kl in leaf_ref_keys)
                    child_cp_blk = in_cp_block or any(
                        tok in kl for tok in ("cp_audit", "cp_hostile", "hostile_audit", "checkpoint_audit")
                    )
                    if same_wave_cp_name and child_leaf_ref and kl == same_wave_cp_name:
                        errors.append(
                            f"SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS: {rel}@{nxt} lists same-wave "
                            f"{same_wave_cp_name} as an input leaf"
                        )
                    if same_wave_cp_name and child_leaf_ref and isinstance(v, str) and Path(v.strip()).name.lower() == same_wave_cp_name:
                        errors.append(
                            f"SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS: {rel}@{nxt} lists same-wave "
                            f"{same_wave_cp_name} as an input leaf"
                        )
                    if isinstance(v, (dict, list)):
                        _walk_synth(v, nxt, in_leaf_ref=child_leaf_ref, in_cp_block=child_cp_blk)
            elif isinstance(node, list):
                for i, v in enumerate(node):
                    nxt = f"{pth}[{i}]"
                    if same_wave_cp_name and in_leaf_ref and isinstance(v, str) and Path(v.strip()).name.lower() == same_wave_cp_name:
                        errors.append(
                            f"SYNTHESIS_CP_SELF_INCLUSION_OR_NULL_CHECKS: {rel}@{nxt} lists same-wave "
                            f"{same_wave_cp_name} as an input leaf"
                        )
                    elif isinstance(v, (dict, list)):
                        _walk_synth(v, nxt, in_leaf_ref=in_leaf_ref, in_cp_block=in_cp_block)

        _walk_synth(data)


def _check_cp_benchmark_rollup(items: list[tuple[Path, str, dict[str, Any]]], errors: list[str]) -> None:
    """Fail loud if cp<tag>_hostile_audit_summary.json reports published_benchmark_passed=True while a same-wave sibling is False."""
    cp_re = re.compile(r"^cp([a-z0-9]+)_hostile_audit_summary\.json$", re.IGNORECASE)
    for fp, rel, data in items:
        m = cp_re.match(fp.name)
        if not m or not isinstance(data, dict):
            continue
        tag = m.group(1).lower()
        cg = data.get("calibration_gate") if isinstance(data.get("calibration_gate"), dict) else {}
        cp_pb = data.get("published_benchmark_passed")
        if cp_pb is None and "published_benchmark_passed" in cg:
            cp_pb = cg.get("published_benchmark_passed")
        if cp_pb is not True:
            continue
        # 1. Check same-wave sibling outputs (strict tag prefix match so cp0 never collides with w1..w4 or cp3a with w3b!)
        wave_prefixes = (f"cp{tag}_", f"w{tag}_", f"wave{tag}_")
        failed_sibs: list[str] = []
        for s_fp, s_rel, s_data in items:
            if s_fp.name == fp.name or not isinstance(s_data, dict):
                continue
            s_low = s_fp.name.lower()
            if not s_low.startswith(wave_prefixes):
                continue
            s_cg = s_data.get("calibration_gate") if isinstance(s_data.get("calibration_gate"), dict) else {}
            if s_data.get("published_benchmark_passed") is False or s_cg.get("published_benchmark_passed") is False:
                failed_sibs.append(s_fp.name)
        if failed_sibs:
            errors.append(
                f"CP_BENCHMARK_ROLLUP_MISMATCH: {rel} claims published_benchmark_passed=True while "
                f"same-wave sibling(s) {failed_sibs} report published_benchmark_passed=False"
            )
        # 2. Check intra-summary per-moonshot benchmark maps if present
        for mk in ("empirical_benchmarks_by_moonshot", "published_benchmark_map"):
            mp = data.get(mk)
            if isinstance(mp, dict) and any(v is False for v in mp.values()):
                errors.append(
                    f"CP_BENCHMARK_ROLLUP_MISMATCH: {rel} claims published_benchmark_passed=True while {mk} contains False"
                )


_PVAL_OR_NAME_RE = re.compile(
    r"(?:^|_)(?:p_?val(?:ue)?|p_?adj|padj|bh_?fdr|fdr_?bh|q_?val(?:ue)?|q_?bh|welch_?p|p_?welch|"
    r"p_?fisher|fisher_?p|p_?mwu|mwu_?p|exact_?perm_?p|perm_?p|p_?hc3|p_?ols|p_?spearman|spearman_?p|p_?two_?sided)(?:$|_)",
    re.IGNORECASE,
)


def _audit_float_pval_or_fallback_ast(tree: ast.AST, rel_s: str, errors: list[str]) -> None:
    """Catch `(pval_or_fdr_expr or <nonzero_numeric>)` truthy fallbacks where 0.0 underflow flips a gate."""
    # Map child -> parent so we skip `float(row.get("p_val") or ...)` string parsing and self_test/test_ functions
    parent_map: dict[int, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parent_map[id(child)] = parent

    def _inside_exempt_fn(n: ast.AST) -> bool:
        cur: ast.AST | None = n
        while cur is not None:
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nm = cur.name.lower()
                if any(tok in nm for tok in ("self_test", "self_check", "synthetic", "test_")):
                    return True
            cur = parent_map.get(id(cur))
        return False

    def _is_direct_float_cast_arg(n: ast.AST) -> bool:
        par = parent_map.get(id(n))
        return (
            isinstance(par, ast.Call)
            and isinstance(par.func, ast.Name)
            and par.func.id == "float"
        )

    for node in ast.walk(tree):
        if not (isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or) and len(node.values) >= 2):
            continue
        if _inside_exempt_fn(node) or _is_direct_float_cast_arg(node):
            continue
        # Rightmost constant must be a non-zero numeric literal (e.g. `or 1.0`, `or 1`)
        rhs = node.values[-1]
        if not (isinstance(rhs, ast.Constant) and _is_nonbool_num(rhs.value) and float(rhs.value) != 0.0):
            continue
        lhs_src = ast.unparse(node.values[0]) if hasattr(ast, "unparse") else ""
        if _PVAL_OR_NAME_RE.search(lhs_src):
            errors.append(
                f"FLOAT_PVAL_OR_TRUTHY_FALLBACK: {rel_s}:L{node.lineno} uses truthy fallback "
                f"`{lhs_src} or {rhs.value!r}` (0.0 underflow is falsy in Python; use explicit `is not None`)"
            )


_ALL_NULL_SKIP_PATHS = (
    "self_check",
    "self_test",
    "synthetic",
    "sanity_checks",
    "citations_verified",
    "ct_gov",
    "contradictions_and_exclusions",
    "study_design_context",
    "calibration_gate",
    "_meta",
)
_ALL_NULL_OPTIONAL_KEYS = frozenset({
    "why_stopped",
    "error",
    "note",
    "notes",
    "alias",
    "pmid",
    "pmcid",
    "acronym",
    "results_summary",
    "curated_mendelian_liability",
    "warning",
    "warnings",
    "caveat",
    "caveats",
    "exclusion_reason",
    "censored_reason",
    "failure_reason",
    "blocked_reason",
})
_ALL_NULL_OPTIONAL_SUFFIXES = (
    "_note",
    "_notes",
    "_error",
    "_warning",
    "_caveat",
    "_reason",
    "_expected_null",
    "_optional",
    "_unmeasured",
)
_ALL_NULL_SMALL_REG_COL_RE = re.compile(r"^(?:beta|p_value|beta_.*|p_.*|.*_beta|.*_p)$", re.IGNORECASE)
_ALL_NULL_BOOL_JOIN_COL_RE = re.compile(
    r"(?:^|_)(?:detected|matched|found|present|populated|joined|overlap|in_proteome|in_dataset|in_cohort|in_panel)(?:_|$)",
    re.IGNORECASE,
)
_ALL_NULL_BOOL_JOIN_EXEMPT_SUFFIXES = ("_expected_all_false", "_sentinel", "_negative_control")
_COND_NULL_STAT_KEYS = frozenset({
    "welch_p", "p_welch", "df", "mde80", "mde80_linear", "se", "log2fc", "delta_mean",
    "p_primary", "p_primary_source", "perm_p", "min_possible_p",
    "bh_fdr", "bh_fdr_q", "fdr", "q_bh", "min_possible_fdr_single_hit",
})
_COND_NULL_STAT_STATUS_PREFIXES = ("BLOCKED_", "UNDERPOWERED_", "INSUFFICIENT_", "UNMEASURED_", "ZERO_VARIANCE_")
_COND_NULL_FISHER_KEYS = frozenset({"odds_ratio_exact", "odds_ratio_haldane", "ci95_haldane"})
_PREPRINT_SERVER_TOKENS = (
    ("medrxiv", "medRxiv"),
    ("biorxiv", "bioRxiv"),
    ("research square", "Research Square"),
    ("chemrxiv", "ChemRxiv"),
    ("psyarxiv", "PsyArXiv"),
    ("osf preprints", "OSF Preprints"),
    ("arxiv", "arXiv"),
    ("preprints.org", "Preprints.org"),
    ("ssrn", "SSRN"),
)


def _check_table_all_null_rows(
    rows: list[dict[str, Any]],
    rel: str,
    tpath: str,
    errors: list[str],
    *,
    min_rows: int = 8,
    small_reg_min: int | None = 4,
    check_bool_join: bool = False,
    require_uniform_frac: float = 0.0,
) -> None:
    """Shared all-null table column check supporting both `list[dict]` and `dict[str, dict]` across all audit modes."""
    small_reg_mode = bool(small_reg_min is not None and small_reg_min <= len(rows) < min_rows)
    if len(rows) < min_rows and not small_reg_mode:
        return
    tpath_low = tpath.lower()
    if any(tok in tpath_low for tok in _ALL_NULL_SKIP_PATHS):
        return
    eff_min = int(small_reg_min) if (small_reg_mode and small_reg_min is not None) else int(min_rows)
    if require_uniform_frac > 0.0:
        eff_min = max(eff_min, math.ceil(require_uniform_frac * len(rows)))

    key_counts: dict[str, int] = {}
    non_null_counts: dict[str, int] = {}
    for r in rows:
        for rk, rv in r.items():
            key_counts[rk] = key_counts.get(rk, 0) + 1
            if rv is not None:
                non_null_counts[rk] = non_null_counts.get(rk, 0) + 1

    blocked_statuses = {"BLOCKED_HIGH_VIF", "BLOCKED_RANK_DEFICIENT", "ZERO_VARIANCE_RESPONSE"}
    for rk, n_present in key_counts.items():
        if n_present < eff_min or non_null_counts.get(rk, 0) > 0:
            continue
        rk_low = str(rk).lower()
        if rk_low in _ALL_NULL_OPTIONAL_KEYS or rk_low.endswith(_ALL_NULL_OPTIONAL_SUFFIXES):
            continue
        rows_with_k = [r for r in rows if rk in r]
        # Conditional null exemptions for valid statistical/FASTQ sentinel states
        if rk_low == "exact_perm_p" and all(r.get("is_exact") is False or r.get("is_exact_perm") is False for r in rows_with_k):
            continue
        if rk_low in _COND_NULL_FISHER_KEYS and all(r.get("zero_marginal") is True for r in rows_with_k):
            continue
        if rk_low == "adapter_readthrough_warn" and all(r.get("adapter_readthrough_expected") is True for r in rows_with_k):
            continue
        if rk_low == "top1_chrom" and all(r.get("n_panel_hits") == 0 for r in rows_with_k):
            continue
        if rk_low in _COND_NULL_STAT_KEYS and all(
            r.get("fitted") is False
            or any(
                isinstance(sv, str) and sv.startswith(_COND_NULL_STAT_STATUS_PREFIXES)
                for sk, sv in r.items()
                if sk in ("status", "welch_status") or str(sk).endswith("_status")
            )
            for r in rows_with_k
        ):
            continue
        if small_reg_mode:
            if not _ALL_NULL_SMALL_REG_COL_RE.match(str(rk)):
                continue
            has_blocked = all(
                any(
                    isinstance(sv, str) and sv in blocked_statuses
                    for sk, sv in r.items()
                    if sk == "status" or str(sk).endswith("_status") or str(sk).startswith("status_")
                )
                for r in rows_with_k
            )
            if has_blocked:
                continue
            errors.append(
                f"ALL_NULL_SMALL_REGRESSION_TABLE: {rel}@{tpath}.{rk} is null across all {n_present}/{len(rows)} rows "
                f"without an explicit BLOCKED_HIGH_VIF/BLOCKED_RANK_DEFICIENT status (emit VIF-clean fallback or remove dead column)"
            )
        else:
            errors.append(
                f"ALL_NULL_EMITTED_COLUMN: {rel}@{tpath}.{rk} is null across all {n_present}/{len(rows)} rows "
                f"(dead/unwired feature column; fix upstream loader/key or remove column)"
            )

    if check_bool_join and len(rows) >= 5:
        for rk, n_present in key_counts.items():
            if n_present < 5:
                continue
            rk_low = str(rk).lower()
            if rk_low.endswith(_ALL_NULL_BOOL_JOIN_EXEMPT_SUFFIXES) or not _ALL_NULL_BOOL_JOIN_COL_RE.search(rk_low):
                continue
            vals_b = [r.get(rk) for r in rows if rk in r]
            if all(v is False for v in vals_b):
                errors.append(
                    f"ALL_FALSE_BOOLEAN_JOIN_COL: {rel}@{tpath}.{rk} is False across all {n_present}/{len(rows)} rows "
                    f"(dead/unwired join or detection column; assert >=1 hit or tag *_expected_all_false)"
                )


def _scan_all_null_tables_recursive(
    obj: Any,
    rel: str,
    errors: list[str],
    path: str = "",
    *,
    min_rows: int = 5,
    small_reg_min: int | None = 4,
) -> None:
    """Recursive all-null table scanner used by `audit_exploratory_dir` (--dir parity with `_audit_phase6_output_contracts`)."""
    min_tbl_n = min(min_rows, small_reg_min) if small_reg_min is not None else min_rows
    if isinstance(obj, dict):
        dict_rows = [v for v in obj.values() if isinstance(v, dict)]
        if len(dict_rows) >= min_tbl_n:
            u_frac = 0.8 if len(dict_rows) < len(obj) else 0.0
            _check_table_all_null_rows(
                dict_rows, rel, path, errors,
                min_rows=min_rows, small_reg_min=small_reg_min,
                check_bool_join=False, require_uniform_frac=u_frac,
            )
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                _scan_all_null_tables_recursive(
                    v, rel, errors, f"{path}.{k}" if path else str(k),
                    min_rows=min_rows, small_reg_min=small_reg_min,
                )
    elif isinstance(obj, list):
        if len(obj) >= min_tbl_n and all(isinstance(v, dict) for v in obj):
            _check_table_all_null_rows(
                obj, rel, path, errors,
                min_rows=min_rows, small_reg_min=small_reg_min,
                check_bool_join=False, require_uniform_frac=0.0,
            )
        for i, v in enumerate(obj):
            if isinstance(v, (dict, list)):
                _scan_all_null_tables_recursive(
                    v, rel, errors, f"{path}[{i}]",
                    min_rows=min_rows, small_reg_min=small_reg_min,
                )


def _check_citations_preprint_server_parity(
    data: Any,
    rel: str,
    errors: list[str],
    *,
    check_non_cshl_doi_prefixes: bool = True,
) -> None:
    """Detect contradictory preprint server labels in `citations_verified` while exempting peer-reviewed VoR upgrades."""
    if not isinstance(data, dict):
        return
    cits = data.get("citations_verified")
    if not isinstance(cits, dict):
        return

    def _norm_srv(val: Any) -> str | None:
        if val is None or isinstance(val, bool):
            return None
        low = str(val).strip().lower()
        if not low or low in ("none", "n/a", "preprint"):
            return None
        for tok, canon in _PREPRINT_SERVER_TOKENS:
            if tok in low:
                return canon
        return None

    for ck, cv in cits.items():
        if not isinstance(cv, dict):
            continue
        s1 = _norm_srv(cv.get("preprint_server"))
        s2 = _norm_srv(cv.get("preprint_server_verified"))
        if s1 and s2 and s1 != s2:
            errors.append(
                f"PREPRINT_SERVER_LABEL_MISMATCH: {rel}@citations_verified.{ck} has conflicting "
                f"preprint_server={s1!r} vs preprint_server_verified={s2!r}"
            )
            continue
        srv = s2 or s1
        j_str = str(cv.get("journal") or "").strip()
        j_low = j_str.lower()
        j_srv = _norm_srv(j_str)
        is_vor_upgraded = bool(
            cv.get("is_preprint") is False
            and (cv.get("peer_reviewed_journal_doi") or cv.get("pmid"))
            and j_srv is None
            and "preprint" not in j_low
        )
        if srv:
            if j_srv and j_srv != srv:
                errors.append(
                    f"PREPRINT_SERVER_LABEL_MISMATCH: {rel}@citations_verified.{ck} server={srv!r} "
                    f"contradicts journal={j_str!r}"
                )
            elif (not is_vor_upgraded) and (cv.get("is_preprint") is True or "preprint" in j_low) and srv.lower() not in j_low:
                errors.append(
                    f"PREPRINT_SERVER_LABEL_MISMATCH: {rel}@citations_verified.{ck} server={srv!r} "
                    f"is missing from preprint journal={j_str!r}"
                )
        if check_non_cshl_doi_prefixes and j_srv in ("bioRxiv", "medRxiv"):
            doi_norm = re.sub(
                r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", str(cv.get("doi") or "").strip(), flags=re.IGNORECASE
            ).lower()
            expected_prefix_srv = (
                "Research Square" if doi_norm.startswith("10.21203/rs.3") else
                "ChemRxiv" if doi_norm.startswith("10.26434/") else
                "PsyArXiv" if doi_norm.startswith("10.31234/") else
                "OSF Preprints" if doi_norm.startswith("10.31219/") else
                "arXiv" if doi_norm.startswith("10.48550/") else None
            )
            if expected_prefix_srv:
                errors.append(
                    f"PREPRINT_SERVER_LABEL_MISMATCH: {rel}@citations_verified.{ck} DOI:{doi_norm} "
                    f"belongs to {expected_prefix_srv!r} but journal={j_str!r}"
                )


def _scan_recursive_invariants(
    obj: Any,
    rel: str,
    errors: list[str],
    path: str = "",
    *,
    enforce_zero_marginal_haldane: bool = False,
    enforce_small_n_fdr_floor: bool = False,
    enforce_p30_accounting: bool = False,
) -> None:
    """Catch swallowed try/except {'error': '...'} payloads, family-aware BH-FDR (q < p) inversions,
    zero-marginal Haldane ORs, permutation p < p_min floor violations, small-N parametric FDR < 0.05 below floor,
    SHIFT_POSITIVE_TIER1 per-unit/BH-FDR gate bypasses, and unresolved unit-accounting or coord-sort counts."""
    if isinstance(obj, dict):
        err_val = obj.get("error")
        if isinstance(err_val, str) and err_val.strip():
            errors.append(f"SWALLOWED_ERROR_KEY: {rel}@{path or '<root>'} ({err_val[:80]})")
        path_low = path.lower()
        in_test_path = any(tok in path_low for tok in ("self_test", "synthetic", "self_check", "calibration_gate"))
        in_synth_test = any(tok in path_low for tok in ("self_test", "synthetic", "self_check"))
        # Positive invariant: SHIFT_POSITIVE_TIER1 MUST clear per-unit floor AND bh_fdr_q < 0.05 (and perm_p < 0.05 if present)!
        if not in_test_path and str(obj.get("call_status") or "").strip() == "SHIFT_POSITIVE_TIER1":
            q_val = obj.get("bh_fdr_q")
            if not _is_nonbool_num(q_val):
                q_val = next(
                    (obj[qk] for qk in obj if _is_nonbool_num(obj[qk]) and (_is_prob_bh_key(qk, broad_q_keys=True) or str(qk).lower() in ("bh_fdr_q", "fdr_q"))),
                    None,
                )
            p_ok = (
                "perm_p" not in obj
                or (_is_nonbool_num(obj.get("perm_p")) and math.isfinite(float(obj["perm_p"])) and float(obj["perm_p"]) < 0.05)
            )
            q_ok = _is_nonbool_num(q_val) and math.isfinite(float(q_val)) and float(q_val) < 0.05
            if obj.get("clears_per_unit_floor") is not True or obj.get("clears_pooled_floor") is False or not q_ok or not p_ok:
                errors.append(
                    f"TIER1_BYPASS_PER_UNIT_OR_FDR: {rel}@{path} emits SHIFT_POSITIVE_TIER1 with "
                    f"clears_per_unit_floor={obj.get('clears_per_unit_floor')!r}, bh_fdr_q={q_val!r}, perm_p={obj.get('perm_p')!r}"
                )
        # Decoupled non-empirical accounting invariants (Phase 30+ & --dir; note checked inside calibration_gate too!)
        if enforce_p30_accounting and not in_synth_test:
            if _is_nonbool_num(obj.get("n_unaccounted_units")) and float(obj["n_unaccounted_units"]) > 0:
                errors.append(
                    f"UNACCOUNTED_UNITS_DETECTED: {rel}@{path or '<root>'} has n_unaccounted_units={obj['n_unaccounted_units']}"
                )
            if _is_nonbool_num(obj.get("n_unexpected_coord_sorted_suspects")) and float(obj["n_unexpected_coord_sorted_suspects"]) > 0:
                errors.append(
                    f"UNRESOLVED_COORD_SORTED_SUSPECTS: {rel}@{path or '<root>'} has n_unexpected_coord_sorted_suspects={obj['n_unexpected_coord_sorted_suspects']}"
                )
        if not any(tok in path_low for tok in ("self_test", "synthetic", "self_check")):
            q_keys = _check_bh_fdr_monotonicity_dict(obj, rel, path, errors, broad_q_keys=False, err_code="BH_FDR_LESS_THAN_P")
            if q_keys and any(mk in obj and _is_nonbool_num(obj.get(mk)) for mk in ("raw_min_p_in_window", "locus_min_p", "window_min_p")):
                errors.append(
                    f"POST_SELECTION_GWAS_BH_FDR: {rel}@{path} pairs post-selection window min-p with BH-FDR {q_keys} "
                    f"(use within-window Bonferroni p_bonf_window_variants only; never apply cross-gene BH-FDR to locus min-p)"
                )
        if enforce_zero_marginal_haldane:
            _check_zero_marginal_haldane_dict(obj, rel, path, errors)
        # Permutation floor guard: p must NEVER fall below exact achievable floor p_min (catches asymmetric |diff| 2v3 bugs!)
        perm_p_k = next(
            (pk for pk in ("exact_replicate_perm_p", "exact_perm_p", "perm_p") if _is_nonbool_num(obj.get(pk))),
            None,
        )
        perm_min_k = next(
            (mk for mk in ("exact_replicate_perm_min_p", "exact_permutation_min_p", "perm_min_p", "min_possible_p") if _is_nonbool_num(obj.get(mk))),
            None,
        )
        if perm_p_k and perm_min_k:
            pp_v, pm_v = float(obj[perm_p_k]), float(obj[perm_min_k])
            if pp_v < pm_v - 1e-6:
                errors.append(f"PERM_P_BELOW_MIN_FLOOR: {rel}@{path} ({perm_p_k}={pp_v} < {perm_min_k}={pm_v})")
        if perm_min_k and not any(tok in path_low for tok in ("self_test", "synthetic", "self_check")):
            pm_v_pow = float(obj[perm_min_k])
            if pm_v_pow >= 0.05 - 1e-12:
                for pw_k, pw_v in obj.items():
                    if pw_v is True and _PERM_POWERED_KEY_RE.match(str(pw_k)):
                        errors.append(
                            f"IMPOSSIBLE_PERM_POWER_CLAIM: {rel}@{path} claims {pw_k}=True "
                            f"despite {perm_min_k}={pm_v_pow} >= 0.05"
                        )
        # Small-N parametric FDR below nonparametric permutation floor guard (catches zero-var Welch q<0.05 when min_p>=0.05!)
        if enforce_small_n_fdr_floor and not in_test_path:
            eff_pm_k = perm_min_k
            eff_pm_v: float | None = float(obj[perm_min_k]) if perm_min_k else None
            if eff_pm_v is None:
                for child_pk in ("perm", "exact_perm", "permutation_test"):
                    ch_d = obj.get(child_pk)
                    if isinstance(ch_d, dict):
                        c_mk = next(
                            (mk for mk in ("exact_replicate_perm_min_p", "exact_permutation_min_p", "perm_min_p", "min_possible_p") if _is_nonbool_num(ch_d.get(mk))),
                            None,
                        )
                        if c_mk:
                            eff_pm_k = f"{child_pk}.{c_mk}"
                            eff_pm_v = float(ch_d[c_mk])
                            break
            if eff_pm_v is not None and math.isfinite(eff_pm_v) and eff_pm_v >= 0.05 - 1e-12:
                pm_stem = _bh_prefix_stem(eff_pm_k.rsplit(".", 1)[-1]) if eff_pm_k else ""
                for qk, qv in obj.items():
                    if not _is_nonbool_num(qv):
                        continue
                    qk_l = str(qk).lower()
                    if not (_is_prob_bh_key(qk, broad_q_keys=True) or qk_l in ("bh_fdr_q", "fdr_q", "q_primary")):
                        continue
                    q_stem = _bh_prefix_stem(qk)
                    if pm_stem and q_stem and q_stem not in _BH_GENERIC_STEMS and pm_stem != q_stem:
                        continue
                    q_f = float(qv)
                    if math.isfinite(q_f) and q_f < 0.05:
                        errors.append(
                            f"SMALL_N_PARAMETRIC_FDR_BELOW_PERM_FLOOR: {rel}@{path} emits {qk}={q_f} < 0.05 "
                            f"despite {eff_pm_k}={eff_pm_v} >= 0.05 (gate small-N BH-FDR on exact permutation p, not parametric Welch)"
                        )
        if perm_min_k:
            pm_parent = float(obj[perm_min_k])
            for sub_tbl_k in ("genes", "features", "panel"):
                sub_tbl = obj.get(sub_tbl_k)
                if isinstance(sub_tbl, dict):
                    for g_k, g_v in sub_tbl.items():
                        if isinstance(g_v, dict):
                            gp_k = next(
                                (pk for pk in ("exact_perm_p", "exact_replicate_perm_p", "perm_p") if _is_nonbool_num(g_v.get(pk))),
                                None,
                            )
                            if gp_k and float(g_v[gp_k]) < pm_parent - 1e-6:
                                errors.append(
                                    f"PERM_P_BELOW_MIN_FLOOR: {rel}@{path}.{sub_tbl_k}.{g_k} ({gp_k}={float(g_v[gp_k])} < parent {perm_min_k}={pm_parent})"
                                )
                            if enforce_small_n_fdr_floor and not in_test_path and pm_parent >= 0.05 - 1e-12:
                                for qk, qv in g_v.items():
                                    if _is_nonbool_num(qv) and (_is_prob_bh_key(qk, broad_q_keys=True) or str(qk).lower() in ("bh_fdr_q", "fdr_q", "q_primary")):
                                        if math.isfinite(float(qv)) and float(qv) < 0.05:
                                            errors.append(
                                                f"SMALL_N_PARAMETRIC_FDR_BELOW_PERM_FLOOR: {rel}@{path}.{sub_tbl_k}.{g_k} emits {qk}={float(qv)} < 0.05 "
                                                f"despite parent {perm_min_k}={pm_parent} >= 0.05"
                                            )
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                _scan_recursive_invariants(
                    v, rel, errors, f"{path}.{k}" if path else str(k),
                    enforce_zero_marginal_haldane=enforce_zero_marginal_haldane,
                    enforce_small_n_fdr_floor=enforce_small_n_fdr_floor,
                    enforce_p30_accounting=enforce_p30_accounting,
                )
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, (dict, list)):
                _scan_recursive_invariants(
                    v, rel, errors, f"{path}[{i}]",
                    enforce_zero_marginal_haldane=enforce_zero_marginal_haldane,
                    enforce_small_n_fdr_floor=enforce_small_n_fdr_floor,
                    enforce_p30_accounting=enforce_p30_accounting,
                )


def _reject_non_rfc8259(const: str) -> Any:
    raise ValueError(f"Non-RFC8259 JSON constant: {const}")


def _resolve_carbon_als_imports(
    script_fp: Path,
    src_root: Path,
    *,
    parsed_tree: ast.AST | None = None,
) -> list[Path]:
    """Parse script AST and return concrete src/carbon_als/*.py dependency files (excluding pure __init__.py)."""
    deps: set[Path] = set()
    if parsed_tree is not None:
        tree = parsed_tree
    else:
        try:
            tree = ast.parse(script_fp.read_text(encoding="utf-8"), filename=str(script_fp))
        except SyntaxError:
            return []

    def _add_mod(dotted: str) -> None:
        if not dotted.startswith("carbon_als."):
            return
        rel = Path(*dotted.split("."))
        cand_py = src_root / f"{rel}.py"
        if cand_py.is_file():
            deps.add(cand_py)
        else:
            cand_pkg = src_root / rel / "__init__.py"
            if cand_pkg.is_file():
                deps.add(cand_pkg)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                _add_mod(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            base = node.module
            if base == "carbon_als" or base.startswith("carbon_als."):
                _add_mod(base)
                for alias in node.names:
                    if alias.name != "*":
                        _add_mod(f"{base}.{alias.name}")
    return sorted(deps)


def _index_script_producers(
    work_root: Path,
    src_root: Path,
    *,
    phases: set[int] | None = None,
    since_phase: int | None = None,
    exclude_phases: set[int] | None = None,
    skip_phases: frozenset[str] = frozenset(),
    ast_cache: dict[Path, tuple[str, ast.AST]] | None = None,
) -> dict[tuple[str, str], tuple[Path, list[Path]]]:
    """Map (phase_dir, output_json_name) -> (producing_script_path, resolved_src_deps) from phase*/scripts/*.py only."""
    producers: dict[tuple[str, str], tuple[Path, list[Path]]] = {}
    assign_re = re.compile(
        r"^\s*(?:OUT_FP|OUT_JSON|OUT_PATH|SUMMARY_FP|out_fp|out_json|out_path)\s*(?::[^=]+)?=\s*.*?([A-Za-z0-9_.-]+\.json)",
        re.MULTILINE,
    )
    write_re = re.compile(r"([A-Za-z0-9_.-]+\.json)[^\n]*(?:write_text|json\.dump)")
    for script_fp in sorted(work_root.glob("phase*/scripts/*.py")):
        pdir_name = script_fp.parent.parent.name
        if pdir_name in skip_phases:
            continue
        if not _phase_dir_matches_filter(pdir_name, phases, since_phase, exclude_phases):
            continue
        txt = script_fp.read_text(encoding="utf-8", errors="ignore")
        targets = assign_re.findall(txt) + write_re.findall(txt)
        if not targets:
            continue
        parsed_tree: ast.AST | None = None
        if ast_cache is not None and script_fp in ast_cache:
            parsed_tree = ast_cache[script_fp][1]
        elif ast_cache is not None:
            try:
                parsed_tree = ast.parse(txt, filename=str(script_fp))
                ast_cache[script_fp] = (txt, parsed_tree)
            except SyntaxError:
                parsed_tree = None
        deps = _resolve_carbon_als_imports(script_fp, src_root, parsed_tree=parsed_tree)
        for name in targets:
            producers.setdefault((pdir_name, name), (script_fp, deps))
            producers.setdefault(("*", name), (script_fp, deps))
    return producers


def _collect_scoped_outputs(
    work_root: Path,
    scope: str,
    *,
    phases: set[int] | None = None,
    since_phase: int | None = None,
    exclude_phases: set[int] | None = None,
) -> list[Path]:
    all_jsons = sorted(work_root.glob("*/outputs/*.json"))
    out: list[Path] = []
    for fp in all_jsons:
        pdir_name = fp.parent.parent.name
        if scope != "all":
            if pdir_name in ARCHIVED_WORK_DIRS:
                continue
            if pdir_name == "phase5_pack_c_expansion" and fp.name.startswith(ARCHIVED_PREFIXES):
                continue
        if not _phase_dir_matches_filter(pdir_name, phases, since_phase, exclude_phases):
            continue
        out.append(fp)
    return out


def _audit_phase6_scripts(
    work_root: Path,
    root: Path,
    errors: list[str],
    *,
    scope: str = "active",
    phases: set[int] | None = None,
    since_phase: int | None = None,
    exclude_phases: set[int] | None = None,
    ast_cache: dict[Path, tuple[str, ast.AST]] | None = None,
) -> int:
    """Rule 10 AST lint on work/phase6_post_v20/scripts/*.py and work/phase7_post_v21/scripts/*.py:
    1. Reject positional integer usecols=[0, 1, ...] across ALL phase6/phase7 scripts (header-resolved only).
    2. Reject hardcoded bare literal True values inside `controls` / `controls_summary` dicts in Wave 2+ & all phase7 scripts.
    3. Reject positional DataFrame column indexing (.iloc[rows, <int/slice/list>]) & silent `except ...: pass` in Wave 4+ & all phase7 scripts.
    """
    p6_scripts = (
        sorted((work_root / "phase6_post_v20" / "scripts").glob("*.py"))
        if _phase_dir_matches_filter("phase6_post_v20", phases, since_phase, exclude_phases)
        else []
    )
    p7_scripts = (
        sorted((work_root / "phase7_post_v21" / "scripts").glob("*.py"))
        if _phase_dir_matches_filter("phase7_post_v21", phases, since_phase, exclude_phases)
        else []
    )
    p8_plus_scripts: list[Path] = []
    _reg_csv_headers: dict[str, set[str]] = {}
    for _reg_fname in ("phase4_unified_portfolio.csv", "subnode_dissection.csv", "clinical_trials_ledger.csv", "cohort_overlap_map.csv"):
        _reg_fp = root / "registries" / _reg_fname
        if _reg_fp.is_file():
            try:
                with open(_reg_fp, "rt", encoding="utf-8", newline="") as _rfh:
                    _rhdr = next(csv.reader(_rfh), [])
                if _rhdr:
                    _reg_csv_headers[_reg_fname] = {h.strip() for h in _rhdr if h.strip()}
            except OSError:
                pass
    for pdir in sorted(work_root.glob("phase*")):
        if scope != "all" and pdir.name in ARCHIVED_WORK_DIRS:
            continue
        if not _phase_dir_matches_filter(pdir.name, phases, since_phase, exclude_phases):
            continue
        if pdir.is_dir() and re.match(r"^phase(?:[89]|[1-9]\d)_", pdir.name):
            p8_plus_scripts.extend(sorted((pdir / "scripts").glob("*.py")))
            if re.match(r"^phase(?:1[1-9]|[2-9]\d)_", pdir.name):
                for npy in _walk_phase_files_pruned(pdir, ".py"):
                    if npy.parent == (pdir / "scripts"):
                        continue
                    errors.append(
                        f"NESTED_PHASE_SCRIPT_BYPASS: {npy.relative_to(root).as_posix()} "
                        f"(place active Phase 11+ scripts flat in work/{pdir.name}/scripts/ so AST gates never miss them)"
                    )
                    p8_plus_scripts.append(npy)
    _local_ast_cache: dict[Path, tuple[str, ast.AST]] = ast_cache if ast_cache is not None else {}
    for sfp in [*p6_scripts, *p7_scripts, *p8_plus_scripts]:
        rel_s = sfp.relative_to(root).as_posix()
        cached_item = _local_ast_cache.get(sfp)
        if cached_item is not None:
            raw_src, tree = cached_item
        else:
            raw_src = sfp.read_text(encoding="utf-8")
            try:
                tree = ast.parse(raw_src, filename=str(sfp))
            except SyntaxError as exc:
                errors.append(f"SYNTAX_ERROR_SCRIPT: {rel_s} ({exc})")
                continue
            _local_ast_cache[sfp] = (raw_src, tree)
        top_stmt_walks: list[tuple[ast.stmt, list[ast.AST]]] = [(ts, list(ast.walk(ts))) for ts in tree.body]
        tree_nodes: list[ast.AST] = [tree]
        for _, _ts_ns in top_stmt_walks:
            tree_nodes.extend(_ts_ns)
        phase_name = sfp.parent.parent.name
        is_p7 = phase_name == "phase7_post_v21" or bool(re.match(r"^phase(?:[89]|[1-9]\d)_", phase_name))
        is_wave2_plus = is_p7 or (not sfp.name.startswith(("01_", "02_", "03")))
        is_wave4_plus = is_p7 or bool(re.match(r"^0[6-9]|^[1-9][0-9]", sfp.name))
        is_p10_script = bool(re.match(r"^phase[1-9]\d_", phase_name))
        is_p11_script = bool(re.match(r"^phase(?:1[1-9]|[2-9]\d)_", phase_name))
        is_p12_script = bool(re.match(r"^phase(?:1[2-9]|[2-9]\d)_", phase_name))
        is_p13_script = bool(re.match(r"^phase(?:1[3-9]|[2-9]\d)_", phase_name))
        is_p14_script = bool(re.match(r"^phase(?:1[4-9]|[2-9]\d)_", phase_name))
        is_p15_script = bool(re.match(r"^phase(?:1[5-9]|[2-9]\d)_", phase_name))
        is_p19_script = bool(re.match(r"^phase(?:19|[2-9]\d)_", phase_name))
        is_p20_script = bool(re.match(r"^phase[2-9]\d_", phase_name))
        is_p25_script = bool(re.match(r"^phase(?:2[5-9]|[3-9]\d)[a-z]?_", phase_name))
        is_p19_w3_script = is_p20_script or (
            is_p19_script and bool(re.match(r"^(?:0[3-9]|[1-9]\d|wave[3-9]|cp[3-9]|release)", sfp.name.lower()))
        )
        src_text_p14 = raw_src if is_p14_script else ""
        src_lines_p14 = raw_src.splitlines() if is_p14_script else []
        is_p12_w4_script = is_p13_script or (
            is_p12_script and bool(re.match(r"^(?:0[4-9]|[1-9]\d|wave[4-9]|cp[4-9]|release)", sfp.name.lower()))
        )
        is_p12_synth_script = (
            is_p12_w4_script
            and not sfp.name.startswith("_pass2_")
            and any(tok in sfp.name.lower() for tok in ("ballot", "synthesis", "release", "04b_"))
        ) or (
            is_p19_script
            and not sfp.name.startswith("_pass2_")
            and any(tok in sfp.name.lower() for tok in ("renderer", "ballot", "synthesis", "release"))
        )
        ballot_cand_vars = frozenset({"g", "gene", "sym", "symbol", "cand", "candidate", "target", "drug", "agent", "gene_symbol"})
        ballot_gene_lit_re = re.compile(r"^[A-Z][A-Z0-9-]{2,11}$")
        ballot_enum_words = frozenset({
            "OK", "PASS", "FAIL", "NULL", "NONE", "TRUE", "FALSE", "HIGH", "LOW", "POS", "NEG",
            "MTC", "CSC", "LSC", "ALS", "CTL", "CTRL", "FTD", "CSF", "BBB", "CNS", "RNA", "DNA",
            "GWAS", "EQTL", "SQTL", "PQTL", "SNRNA", "BULK", "MALE", "FEMALE", "UNKNOWN", "COMPLETED",
            "TERMINATED", "WITHDRAWN", "ACTIVE", "RECRUITING", "EXACT", "MODERATE", "STRICT", "CLEAN",
            "WARN", "CAUTION", "DROP", "KEEP", "WATCH", "PARKED", "INHIBITION", "ACTIVATION",
            "RESTORATION", "REPLACEMENT", "STABILIZATION", "GOF", "LOF", "NMD", "PTC", "UTR", "CDS",
            "TSS", "TES", "SNP", "INDEL", "CNV", "TPM", "CPM", "UMI", "UMIS", "UP", "DOWN", "FLAT",
            "MIXED", "BOTH", "ALL", "ANY", "YES", "NO", "TBD", "PENDING", "VERIFIED", "UNVERIFIED",
            "CONCORDANT", "DISCORDANT", "ELIGIBLE", "INELIGIBLE", "BLOCKED", "DEFERRED", "PROMOTED",
            "RETIRED", "ARCHIVED", "EXCLUDED", "INCLUDED", "PRESENT", "ABSENT", "SENSE", "ANTISENSE",
            "PRIMARY", "SECONDARY", "EXPLORATORY", "CONFIRMATORY", "DISCOVERY", "REPLICATION",
        })

        def _check_ballot_hardcoded_cmp(cmp_node: ast.Compare, ctx_label: str) -> None:
            if len(cmp_node.ops) != 1 or not isinstance(cmp_node.ops[0], (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                return
            if not (isinstance(cmp_node.left, ast.Name) and cmp_node.left.id.lower() in ballot_cand_vars):
                return
            rhs = cmp_node.comparators[0]
            lits: list[str] = []
            if isinstance(rhs, ast.Constant) and isinstance(rhs.value, str):
                lits = [rhs.value]
            elif isinstance(rhs, (ast.Tuple, ast.List, ast.Set)):
                lits = [e.value for e in rhs.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            bad_lits = [lv for lv in lits if ballot_gene_lit_re.match(lv) and lv not in ballot_enum_words]
            if bad_lits:
                errors.append(
                    f"HARDCODED_CANDIDATE_BALLOT_BRANCH: {rel_s}:L{cmp_node.lineno} in {ctx_label} compares "
                    f"{cmp_node.left.id} against literal candidate symbol(s) {bad_lits} "
                    f"(evaluate ballot gates symmetrically via carbon_als.io_guards.evaluate_candidate_ballot_row)"
                )

        if is_p10_script and not sfp.name.startswith("_pass2_"):
            _seen_ballot_cmp_pos: set[tuple[int, int]] = set()

            def _check_ballot_cmp_once(cmp_node: ast.Compare, ctx_label: str) -> None:
                pos = (cmp_node.lineno, cmp_node.col_offset)
                if pos in _seen_ballot_cmp_pos:
                    return
                _seen_ballot_cmp_pos.add(pos)
                _check_ballot_hardcoded_cmp(cmp_node, ctx_label)

            for fn in tree_nodes:
                if isinstance(fn, ast.FunctionDef):
                    fn_low = fn.name.lower()
                    if any(tok in fn_low for tok in ("ballot", "triage", "eligible", "promotion_gate")) and not any(
                        tok in fn_low for tok in ("self_test", "synthetic", "test_")
                    ):
                        for sub in ast.walk(fn):
                            if isinstance(sub, ast.Compare):
                                _check_ballot_cmp_once(sub, fn.name)
                elif isinstance(fn, ast.Assign):
                    t_names_b = [t.id.lower() for t in fn.targets if isinstance(t, ast.Name)]
                    if any(any(tok in tn for tok in ("ballot", "gate_checks", "triage_gates")) for tn in t_names_b) and isinstance(fn.value, ast.Dict):
                        for sub in ast.walk(fn.value):
                            if isinstance(sub, ast.Compare):
                                _check_ballot_cmp_once(sub, t_names_b[0])

            # Phase 25+ Wave 4 upgrade: also inspect evaluate_candidate_ballot_row(...) call kwargs and
            # local assignments/conditional branches feeding those kwarg variables inside main() or any non-test scope.
            if is_p25_script:
                def _is_eval_ballot_call(n: ast.AST) -> bool:
                    if not isinstance(n, ast.Call):
                        return False
                    if isinstance(n.func, ast.Name) and n.func.id == "evaluate_candidate_ballot_row":
                        return True
                    if isinstance(n.func, ast.Attribute) and n.func.attr == "evaluate_candidate_ballot_row":
                        return True
                    return False

                def _assigned_names(stmt_nodes: list[ast.stmt]) -> set[str]:
                    out_n: set[str] = set()
                    for st in stmt_nodes:
                        for sub_st in ast.walk(st):
                            if isinstance(sub_st, ast.Assign):
                                for tgt in sub_st.targets:
                                    if isinstance(tgt, ast.Name):
                                        out_n.add(tgt.id)
                            elif isinstance(sub_st, ast.AnnAssign) and isinstance(sub_st.target, ast.Name):
                                out_n.add(sub_st.target.id)
                    return out_n

                scopes_25: list[tuple[str, ast.AST]] = []
                for top_n in tree.body:
                    if isinstance(top_n, ast.FunctionDef):
                        if not any(tok in top_n.name.lower() for tok in ("self_test", "synthetic", "test_")):
                            scopes_25.append((top_n.name, top_n))
                scopes_25.append(("<module>", tree))

                for scope_lbl, scope_node in scopes_25:
                    if scope_node is tree:
                        scope_nodes = [n for n in tree.body if not isinstance(n, ast.FunctionDef)]
                        all_sub_nodes = [sub for top_s in scope_nodes for sub in ast.walk(top_s)]
                    else:
                        all_sub_nodes = list(ast.walk(scope_node))
                    eval_calls = [n for n in all_sub_nodes if _is_eval_ballot_call(n)]
                    if not eval_calls:
                        continue
                    kw_vars: set[str] = set()
                    for ec in eval_calls:
                        assert isinstance(ec, ast.Call)
                        for arg_e in ec.args:
                            for sub in ast.walk(arg_e):
                                if isinstance(sub, ast.Compare):
                                    _check_ballot_cmp_once(sub, f"{scope_lbl}:evaluate_candidate_ballot_row")
                        for kw in ec.keywords:
                            for sub in ast.walk(kw.value):
                                if isinstance(sub, ast.Compare):
                                    _check_ballot_cmp_once(sub, f"{scope_lbl}:evaluate_candidate_ballot_row({kw.arg}=...)")
                            if kw.arg != "candidate":
                                for sub in ast.walk(kw.value):
                                    if isinstance(sub, ast.Name) and sub.id.lower() not in ballot_cand_vars:
                                        kw_vars.add(sub.id)
                    if kw_vars:
                        for sub_n in all_sub_nodes:
                            if isinstance(sub_n, ast.Assign):
                                tgts = [t.id for t in sub_n.targets if isinstance(t, ast.Name) and t.id in kw_vars]
                                if tgts:
                                    for cmp_n in ast.walk(sub_n.value):
                                        if isinstance(cmp_n, ast.Compare):
                                            _check_ballot_cmp_once(cmp_n, f"{scope_lbl}:ballot_arg({tgts[0]})")
                            elif isinstance(sub_n, ast.AnnAssign) and isinstance(sub_n.target, ast.Name) and sub_n.target.id in kw_vars and sub_n.value is not None:
                                for cmp_n in ast.walk(sub_n.value):
                                    if isinstance(cmp_n, ast.Compare):
                                        _check_ballot_cmp_once(cmp_n, f"{scope_lbl}:ballot_arg({sub_n.target.id})")
                            elif isinstance(sub_n, ast.If):
                                has_eval_inside = any(_is_eval_ballot_call(ch) for ch in ast.walk(sub_n))
                                if not has_eval_inside:
                                    hit_vars = kw_vars & _assigned_names(sub_n.body + sub_n.orelse)
                                    if hit_vars:
                                        for cmp_n in ast.walk(sub_n.test):
                                            if isinstance(cmp_n, ast.Compare):
                                                _check_ballot_cmp_once(cmp_n, f"{scope_lbl}:ballot_arg_branch({sorted(hit_vars)[0]})")

        if is_p12_synth_script:
            _synth_hardstat_re = re.compile(
                r"\b(?:p|q|fdr|h4|pp\.h4|loeuf|pli|auc|beta|dip_p)\s*=\s*-?\d+\.\d+(?:e-?\d+)?\b"
                r"|\ball\s+[2-9]\d*\s+(?:fdr-passing|genes|cohorts|studies|trials|regions)\b",
                re.IGNORECASE,
            )

            def _scan_synth_literals(st_node: ast.AST, ctx_name: str) -> None:
                if isinstance(st_node, ast.FunctionDef) and any(
                    tok in st_node.name.lower() for tok in ("self_test", "synthetic", "test_")
                ):
                    return
                if isinstance(st_node, ast.Constant) and isinstance(st_node.value, str):
                    m_hs = _synth_hardstat_re.search(st_node.value)
                    if m_hs is not None:
                        errors.append(
                            f"HARDCODED_STAT_IN_SYNTHESIS_SCRIPT: {rel_s}:L{st_node.lineno} in {ctx_name} hardcodes "
                            f"upstream stat/quantifier literal {m_hs.group(0)!r} inside prose string "
                            f"(compute and interpolate dynamically from upstream JSON)"
                        )
                    return
                for child in ast.iter_child_nodes(st_node):
                    _scan_synth_literals(child, ctx_name)

            for top_stmt in tree.body:
                if isinstance(top_stmt, ast.Expr) and isinstance(top_stmt.value, ast.Constant) and isinstance(top_stmt.value.value, str):
                    continue  # module docstring
                if isinstance(top_stmt, ast.FunctionDef):
                    if any(tok in top_stmt.name.lower() for tok in ("self_test", "synthetic", "test_")):
                        continue
                    fn_body = top_stmt.body
                    if fn_body and isinstance(fn_body[0], ast.Expr) and isinstance(fn_body[0].value, ast.Constant) and isinstance(fn_body[0].value.value, str):
                        fn_body = fn_body[1:]
                    for stmt in fn_body:
                        _scan_synth_literals(stmt, top_stmt.name)
                else:
                    _scan_synth_literals(top_stmt, "<module>")

            # Phase 13+ Wave-3 Retrospective Gate: EMPIRICAL_OUTCOME_IN_BALLOT_CONTROL
            # Enforces Rule 3 in code: synthesis/ballot scripts must check structural concordance in
            # `controls` / `assert` rather than hardcoding empirical outcomes (`eligible is False`,
            # `urgent_erratum_required is False`, `n_t12_direct == 0`, etc.).
            if is_p13_script:
                _emp_outcome_tokens = (
                    "eligible",
                    "urgent_erratum_required",
                    "n_notices_touching_tier1",
                    "n_t12_direct",
                    "n_verdict_chg",
                    "n_verdict_changing",
                    "n_tier_or_decision_flips",
                    "n_option2_promotions",
                    "promotion_verdict",
                    "routing_verdict",
                )

                def _lhs_has_emp_token(expr: ast.AST) -> str | None:
                    for sn in ast.walk(expr):
                        if isinstance(sn, ast.Name) and any(t in sn.id.lower() for t in _emp_outcome_tokens):
                            return sn.id
                        if isinstance(sn, ast.Constant) and isinstance(sn.value, str) and any(t in sn.value.lower() for t in _emp_outcome_tokens):
                            return sn.value
                    return None

                def _check_emp_cmp(cmp_n: ast.Compare, ctx_lbl: str) -> None:
                    if len(cmp_n.ops) != 1 or not isinstance(cmp_n.ops[0], (ast.Is, ast.IsNot, ast.Eq, ast.NotEq)):
                        return
                    rhs_c = cmp_n.comparators[0]
                    if not (isinstance(rhs_c, ast.Constant) and (isinstance(rhs_c.value, (bool, int)) or (isinstance(rhs_c.value, str) and rhs_c.value.startswith(("HOLD_", "NO_URGENT_", "PROMOTE_", "DROP", "NONE"))))):
                        return
                    tok_hit = _lhs_has_emp_token(cmp_n.left)
                    if tok_hit:
                        errors.append(
                            f"EMPIRICAL_OUTCOME_IN_BALLOT_CONTROL: {rel_s}:L{cmp_n.lineno} in {ctx_lbl} "
                            f"hardcodes empirical ballot outcome check on {tok_hit!r} against literal {rhs_c.value!r} "
                            f"(Rule 3: assert structural concordance between computed gates instead)"
                        )

                for top_stmt, _ts_nodes in top_stmt_walks:
                    if isinstance(top_stmt, ast.FunctionDef) and any(
                        tok in top_stmt.name.lower() for tok in ("self_test", "synthetic", "test_")
                    ):
                        continue
                    ctx_f = top_stmt.name if isinstance(top_stmt, ast.FunctionDef) else "<module>"
                    for sn in _ts_nodes:
                        if isinstance(sn, ast.Assert):
                            for cmp_n in ast.walk(sn.test):
                                if isinstance(cmp_n, ast.Compare):
                                    _check_emp_cmp(cmp_n, f"{ctx_f}:assert")
                        elif isinstance(sn, ast.Assign):
                            t_ids = [t.id.lower() for t in sn.targets if isinstance(t, ast.Name)]
                            if any(tid == "controls" or tid.endswith("_controls") for tid in t_ids) and isinstance(sn.value, ast.Dict):
                                for ck_n, cv_n in zip(sn.value.keys, sn.value.values):
                                    ck_lbl = ck_n.value if isinstance(ck_n, ast.Constant) else "?"
                                    for cmp_n in ast.walk(cv_n):
                                        if isinstance(cmp_n, ast.Compare):
                                            _check_emp_cmp(cmp_n, f"{ctx_f}:controls[{ck_lbl!r}]")

        if is_p13_script and not sfp.name.startswith("_pass2_") and "while " in raw_src and ("cursor" in raw_src.lower() or "offset" in raw_src.lower()):
            # Phase 13+ Wave-4E/4F Retrospective AST Gate 1: FIXED_CURSOR_STRIDE_IN_PAGINATION
            # Rejects `cursor += <int>=20` / `offset += <int>=20` inside API pagination loops (use dynamic `cursor += len(batch)`).
            _pag_hint_re = re.compile(r"(?:urlopen|fetch|request|http|api|details|cursor|batch|page|records|collection)", re.IGNORECASE)
            for w_node in tree_nodes:
                if isinstance(w_node, ast.While):
                    w_sub = list(ast.walk(w_node))
                    w_tokens = " ".join(
                        [n.id for n in w_sub if isinstance(n, ast.Name)]
                        + [n.attr for n in w_sub if isinstance(n, ast.Attribute)]
                        + [n.value for n in w_sub if isinstance(n, ast.Constant) and isinstance(n.value, str)]
                    )
                    if not _pag_hint_re.search(w_tokens):
                        continue
                    for st_n in w_sub:
                        if (
                            isinstance(st_n, ast.AugAssign)
                            and isinstance(st_n.op, ast.Add)
                            and isinstance(st_n.target, ast.Name)
                            and any(k in st_n.target.id.lower() for k in ("cursor", "offset"))
                            and isinstance(st_n.value, ast.Constant)
                            and isinstance(st_n.value.value, int)
                            and not isinstance(st_n.value.value, bool)
                            and st_n.value.value >= 20
                        ):
                            errors.append(
                                f"FIXED_CURSOR_STRIDE_IN_PAGINATION: {rel_s}:L{st_n.lineno} increments "
                                f"{st_n.target.id} by fixed integer {st_n.value.value} inside a pagination loop "
                                f"(use dynamic `{st_n.target.id} += len(batch)` + exact-total check)"
                            )

        if is_p13_script and not sfp.name.startswith("_pass2_") and not is_p12_synth_script:
            _p13_target_key_re = re.compile(
                r"(?:status_digest|contradictions_and_exclusions|rationale|_spec$|^spec$|summary_note|conclusion|_synthesis$)"
                if is_p15_script
                else r"(?:status_digest|contradictions_and_exclusions|rationale|_spec$|^spec$|summary_note|conclusion)",
                re.IGNORECASE,
            )
            _p13_hardstat_re = re.compile(
                (
                    r"(?:\b(?:p|q|fdr|padj|p_adj|p_hc3|p_welch|h4|pp\.h4|loeuf|pli|auc|beta|dip_p|l2fc|log2fc|dpsi|mde80|rho|pearson_r|spearman_r|r|tpsa|mw|clogp|logd74|mpo)\s*(?:=|~)\s*-?\d+\.\d+(?:e-?\d+)?\b"
                    r"|\b(?:pearson_r|spearman_r|rho|r)\s*(?:>|>=)\s*0\.[89]\d*\b"
                    r"|\ball\s+[2-9]\d*\s+(?:fdr-passing|genes|cohorts|studies|trials|regions)\b)"
                )
                if is_p15_script
                else (
                    r"(?:\b(?:p|q|fdr|padj|p_adj|p_hc3|p_welch|h4|pp\.h4|loeuf|pli|auc|beta|dip_p|l2fc|log2fc|dpsi|mde80|rho|pearson_r|spearman_r|r)\s*(?:=|~)\s*-?\d+\.\d+(?:e-?\d+)?\b"
                    r"|\b(?:pearson_r|spearman_r|rho|r)\s*(?:>|>=)\s*0\.[89]\d*\b"
                    r"|\ball\s+[2-9]\d*\s+(?:fdr-passing|genes|cohorts|studies|trials|regions)\b)"
                ),
                re.IGNORECASE,
            )
            _p13_seen_hs: set[tuple[int, str]] = set()

            def _scan_p13_prose_literals(st_node: ast.AST, ctx_name: str) -> None:
                if isinstance(st_node, ast.FunctionDef) and any(
                    tok in st_node.name.lower() for tok in ("self_test", "synthetic", "test_")
                ):
                    return
                if isinstance(st_node, ast.Constant) and isinstance(st_node.value, str):
                    m_hs = _p13_hardstat_re.search(st_node.value)
                    if m_hs is not None:
                        sig = (st_node.lineno, m_hs.group(0).lower())
                        if sig not in _p13_seen_hs:
                            _p13_seen_hs.add(sig)
                            errors.append(
                                f"HARDCODED_STAT_IN_DIGEST_OR_SPEC: {rel_s}:L{st_node.lineno} in {ctx_name} "
                                f"hardcodes stat/quantifier literal {m_hs.group(0)!r} inside prose string "
                                f"(compute and interpolate dynamically via f-string)"
                            )
                    return
                for child in ast.iter_child_nodes(st_node):
                    _scan_p13_prose_literals(child, ctx_name)

            for top_stmt, _ts_nodes in top_stmt_walks:
                if isinstance(top_stmt, ast.FunctionDef) and any(
                    tok in top_stmt.name.lower() for tok in ("self_test", "synthetic", "test_")
                ):
                    continue
                for sub_n in _ts_nodes:
                    if isinstance(sub_n, ast.Dict):
                        for k_n, v_n in zip(sub_n.keys, sub_n.values):
                            if isinstance(k_n, ast.Constant) and isinstance(k_n.value, str) and _p13_target_key_re.search(k_n.value):
                                _scan_p13_prose_literals(v_n, f"dict[{k_n.value}]")
                    elif isinstance(sub_n, ast.Assign):
                        for t_n in sub_n.targets:
                            if isinstance(t_n, ast.Name) and _p13_target_key_re.search(t_n.id):
                                _scan_p13_prose_literals(sub_n.value, f"var[{t_n.id}]")

        if is_p15_script and not sfp.name.startswith("_pass2_"):
            _doi_lit_re = re.compile(r"^10\.\d{4,9}/\S+$")
            _pval_range_lit_re = re.compile(r"\bp(?:_t|_hc3|_adj|_val|_mwu)?\s*=\s*0\.\d+\s*[-\u2013]\s*(?:0\.\d+|1(?:\.0)?)\b")
            for top_stmt, _ts_nodes in top_stmt_walks:
                if isinstance(top_stmt, ast.FunctionDef) and any(
                    tok in top_stmt.name.lower() for tok in ("self_test", "synthetic", "test_")
                ):
                    continue
                for sub_d in _ts_nodes:
                    if isinstance(sub_d, ast.BoolOp) and isinstance(sub_d.op, ast.Or):
                        for opnd in sub_d.values[1:]:
                            if isinstance(opnd, ast.Constant) and isinstance(opnd.value, str) and _doi_lit_re.match(opnd.value.strip()):
                                errors.append(
                                    f"INLINE_FALLBACK_DOI_LITERAL: {rel_s}:L{opnd.lineno} supplies hardcoded fallback DOI "
                                    f"{opnd.value!r} in `or` expression (resolve missing DOIs live via NCBI/Crossref API)"
                                )
                    elif (
                        isinstance(sub_d, ast.Call)
                        and isinstance(sub_d.func, ast.Attribute)
                        and sub_d.func.attr in ("get", "setdefault")
                        and len(sub_d.args) >= 2
                        and isinstance(sub_d.args[0], ast.Constant)
                        and str(sub_d.args[0].value).lower() == "doi"
                        and isinstance(sub_d.args[1], ast.Constant)
                        and isinstance(sub_d.args[1].value, str)
                        and _doi_lit_re.match(sub_d.args[1].value.strip())
                    ):
                        errors.append(
                            f"INLINE_FALLBACK_DOI_LITERAL: {rel_s}:L{sub_d.args[1].lineno} supplies hardcoded fallback DOI "
                            f"{sub_d.args[1].value!r} via .{sub_d.func.attr}('doi', ...) (resolve missing DOIs live via NCBI/Crossref API)"
                        )
                    elif (
                        isinstance(sub_d, ast.Call)
                        and isinstance(sub_d.func, ast.Attribute)
                        and sub_d.func.attr == "fit"
                    ):
                        _cov_kw = next((kw for kw in sub_d.keywords if kw.arg == "cov_type"), None)
                        if (
                            _cov_kw is not None
                            and isinstance(_cov_kw.value, ast.Constant)
                            and isinstance(_cov_kw.value.value, str)
                            and _cov_kw.value.value.upper() in ("HC0", "HC1", "HC2", "HC3")
                        ):
                            _use_t_kw = next((kw for kw in sub_d.keywords if kw.arg == "use_t"), None)
                            if not (
                                _use_t_kw is not None
                                and isinstance(_use_t_kw.value, ast.Constant)
                                and _use_t_kw.value.value is True
                            ):
                                errors.append(
                                    f"HC3_OLS_MISSING_USE_T_TRUE: {rel_s}:L{sub_d.lineno} calls .fit(cov_type={_cov_kw.value.value!r}) "
                                    f"without explicit `use_t=True` (asymptotic z inflates small-N false positives)"
                                )
                    elif (
                        isinstance(sub_d, ast.Call)
                        and isinstance(sub_d.func, ast.Name)
                        and sub_d.func.id == "build_adversarial_ledger"
                    ):
                        for _kw in sub_d.keywords:
                            if isinstance(_kw.value, (ast.List, ast.Tuple)):
                                for _elt in _kw.value.elts:
                                    if isinstance(_elt, ast.Constant) and isinstance(_elt.value, str):
                                        _pm = _pval_range_lit_re.search(_elt.value)
                                        if _pm:
                                            errors.append(
                                                f"STATIC_PROSE_PVALUE_RANGE_LITERAL: {rel_s}:L{_elt.lineno} hardcodes static p-value range "
                                                f"{_pm.group(0)!r} in build_adversarial_ledger({_kw.arg}=...) (interpolate dynamically from leaf dicts)"
                                            )
                    elif isinstance(sub_d, ast.Dict):
                        for _dk, _dv in zip(sub_d.keys, sub_d.values):
                            if isinstance(_dk, ast.Constant) and _dk.value in ("study_design_context", "status_digest") and isinstance(_dv, ast.Dict):
                                for _sk, _sv in zip(_dv.keys, _dv.values):
                                    if isinstance(_sv, ast.Constant) and isinstance(_sv.value, str):
                                        _pm = _pval_range_lit_re.search(_sv.value)
                                        if _pm:
                                            _sk_lbl = _sk.value if isinstance(_sk, ast.Constant) else "?"
                                            errors.append(
                                                f"STATIC_PROSE_PVALUE_RANGE_LITERAL: {rel_s}:L{_sv.lineno} hardcodes static p-value range "
                                                f"{_pm.group(0)!r} in {_dk.value}[{_sk_lbl!r}] (interpolate dynamically from leaf dicts)"
                                            )
                    elif (
                        isinstance(sub_d, ast.Call)
                        and isinstance(sub_d.func, ast.Attribute)
                        and sub_d.func.attr in ("find", "findall", "findtext")
                        and sub_d.args
                        and isinstance(sub_d.args[0], ast.Constant)
                        and isinstance(sub_d.args[0].value, str)
                        and re.search(r"^\.//.*ArticleId", sub_d.args[0].value)
                    ):
                        errors.append(
                            f"UNSCOPED_PUBMED_ARTICLEID_XPATH: {rel_s}:L{sub_d.lineno} calls .{sub_d.func.attr}({sub_d.args[0].value!r}) "
                            f"(descends into ReferenceList and hijacks cited PMCIDs/DOIs; use './PubmedData/ArticleIdList/ArticleId' or carbon_als.public_apis.extract_pubmed_article_ids)"
                        )
            # Phase 15+ Wave-3 Retrospective AST Gate: catch vacuous constant-only comparisons inside synthetic self-tests
            def _is_const_expr(n_ce: ast.AST) -> bool:
                if isinstance(n_ce, ast.Constant):
                    return True
                if isinstance(n_ce, ast.UnaryOp) and isinstance(n_ce.op, (ast.UAdd, ast.USub)) and isinstance(n_ce.operand, ast.Constant):
                    return True
                return False

            for top_stmt, _ts_nodes in top_stmt_walks:
                if isinstance(top_stmt, ast.FunctionDef) and any(
                    tok in top_stmt.name.lower() for tok in ("self_test", "synthetic")
                ):
                    for sub_c in _ts_nodes:
                        if (
                            isinstance(sub_c, ast.Compare)
                            and _is_const_expr(sub_c.left)
                            and all(_is_const_expr(cm) for cm in sub_c.comparators)
                        ):
                            _cmp_s = ast.unparse(sub_c) if hasattr(ast, "unparse") else "<const-cmp>"
                            errors.append(
                                f"VACUOUS_CONSTANT_SYNTHETIC_TEST: {rel_s}:L{sub_c.lineno} in {top_stmt.name} "
                                f"compares bare constants ({_cmp_s!r}) instead of invoking a production helper on synthetic fixtures"
                            )

            # Phase 16+ Wave-1 & Wave-2 Retrospective AST/Source Gates:
            #   (a) BASIC_GTF_USED_FOR_NMD_EXCLUSION: catches using gencode.*.basic.annotation.gtf when filtering nonsense_mediated_decay
            #   (b) HARDCODED_ZERO_BIOSECURITY_METRIC: catches literal '0' on *biosecurity*hits / *15nt*hits without programmatic scan
            is_p16_script = bool(re.match(r"^phase(?:1[6-9]|[2-9]\d)_", phase_name))
            if is_p16_script and "nonsense_mediated_decay" in src_text_p14:
                _has_basic_gtf = bool(re.search(r"gencode\.[^\s\"']*\.basic\.annotation\.gtf", src_text_p14))
                _has_comp_gtf = bool(re.search(r"gencode\.v\d+\.annotation\.gtf", src_text_p14))
                if _has_basic_gtf and not _has_comp_gtf:
                    errors.append(
                        f"BASIC_GTF_USED_FOR_NMD_EXCLUSION: {rel_s} filters 'nonsense_mediated_decay' using a .basic GENCODE GTF "
                        f"(which strips NMD isoforms from protein-coding genes like SRSF2/SRSF3/BAG1; use comprehensive gencode.v46.annotation.gtf.gz)"
                    )
            if is_p16_script:
                _bio_key_re = re.compile(r"(?:biosecurity.*hits|15nt.*hits)", re.I)
                _dyn_bio_keys: set[str] = set()
                if _bio_key_re.search(raw_src):
                    for _an in tree_nodes:
                        if isinstance(_an, ast.Assign):
                            for _tgt in _an.targets:
                                if (
                                    isinstance(_tgt, ast.Subscript)
                                    and isinstance(_tgt.slice, ast.Constant)
                                    and isinstance(_tgt.slice.value, str)
                                    and _bio_key_re.search(_tgt.slice.value)
                                    and not (isinstance(_an.value, ast.Constant) and _an.value.value == 0)
                                ):
                                    _dyn_bio_keys.add(_tgt.slice.value)
                    for _dn in tree_nodes:
                        if isinstance(_dn, ast.Dict):
                            for _dk, _dv in zip(_dn.keys, _dn.values):
                                if (
                                    isinstance(_dk, ast.Constant)
                                    and isinstance(_dk.value, str)
                                    and _bio_key_re.search(_dk.value)
                                    and isinstance(_dv, ast.Constant)
                                    and _dv.value == 0
                                    and not isinstance(_dv.value, bool)
                                    and _dk.value not in _dyn_bio_keys
                                ):
                                    errors.append(
                                        f"HARDCODED_ZERO_BIOSECURITY_METRIC: {rel_s}:L{_dv.lineno} hardcodes {_dk.value!r}: 0 "
                                        f"without computing it via a programmatic >=15-nt regex scan on the serialized payload"
                                    )

                # Phase 16+ Wave-3 Retrospective AST Gates:
                #   (c) CTGOV_OUTCOME_HEAD_SLICE_OMITS_PRIMARY: catches raw outcomeMeasures[:N] head slicing that drops PRIMARY outcomes
                #   (d) UNSCOPED_SPLICE_DINUC_SUBSTRING_MATCH: catches bare '+1'/'-1'/'-2' substring tests that collide with -10/-12 & chr:start-end
                #   (e) PUBMED_EXTRACT_IDS_WRONG_PMC_KEY: catches .get('pmc') / ['pmc'] on extract_pubmed_article_ids() (which returns 'pmcid')
                _raw_om_vars: set[str] = set()
                _aid_vars: set[str] = set()
                _splice_dinucs = frozenset({"+1", "+2", "-1", "-2"})

                def _is_extract_aids_call(n_call: ast.AST) -> bool:
                    if not isinstance(n_call, ast.Call):
                        return False
                    if isinstance(n_call.func, ast.Name) and n_call.func.id == "extract_pubmed_article_ids":
                        return True
                    if isinstance(n_call.func, ast.Attribute) and n_call.func.attr == "extract_pubmed_article_ids":
                        return True
                    return False

                _has_om_tok = "outcomeMeasures" in raw_src
                _has_aid_tok = "extract_pubmed_article_ids" in raw_src
                for _ts16, _ts16_nodes in top_stmt_walks:
                    if isinstance(_ts16, ast.FunctionDef) and any(
                        tok in _ts16.name.lower() for tok in ("self_test", "synthetic", "test_")
                    ):
                        continue
                    if _has_om_tok or _has_aid_tok:
                        for _n16 in _ts16_nodes:
                            if isinstance(_n16, ast.Assign):
                                if _has_om_tok:
                                    _rhs_s = ast.unparse(_n16.value) if hasattr(ast, "unparse") else ""
                                    if "outcomeMeasures" in _rhs_s and "PRIMARY" not in _rhs_s:
                                        for _tg in _n16.targets:
                                            if isinstance(_tg, ast.Name):
                                                _raw_om_vars.add(_tg.id)
                                if _has_aid_tok and _is_extract_aids_call(_n16.value):
                                    for _tg in _n16.targets:
                                        if isinstance(_tg, ast.Name):
                                            _aid_vars.add(_tg.id)
                    for _n16 in _ts16_nodes:
                        # (c) Raw CT.gov outcomeMeasures[:N] head slice without PRIMARY filtering
                        if (
                            isinstance(_n16, ast.Subscript)
                            and isinstance(_n16.slice, ast.Slice)
                            and _n16.slice.lower is None
                            and isinstance(_n16.slice.upper, ast.Constant)
                            and isinstance(_n16.slice.upper.value, int)
                            and not isinstance(_n16.slice.upper.value, bool)
                            and _n16.slice.upper.value > 0
                        ):
                            _vs = ast.unparse(_n16.value) if hasattr(ast, "unparse") else ""
                            _is_raw_om = (
                                (isinstance(_n16.value, ast.Name) and _n16.value.id in _raw_om_vars)
                                or ("outcomeMeasures" in _vs and "PRIMARY" not in _vs)
                            )
                            if _is_raw_om:
                                errors.append(
                                    f"CTGOV_OUTCOME_HEAD_SLICE_OMITS_PRIMARY: {rel_s}:L{_n16.lineno} slices raw CT.gov "
                                    f"outcomeMeasures ({_vs}[:{_n16.slice.upper.value}]) without filtering PRIMARY outcomes first"
                                )
                        # (d) Unscoped bare '+1'/'-1' splice dinucleotide substring membership
                        if (
                            isinstance(_n16, ast.Compare)
                            and len(_n16.ops) == 1
                            and isinstance(_n16.ops[0], (ast.In, ast.NotIn))
                            and isinstance(_n16.left, ast.Constant)
                            and isinstance(_n16.left.value, str)
                            and _n16.left.value in _splice_dinucs
                            and not isinstance(_n16.comparators[0], (ast.Tuple, ast.List, ast.Set))
                        ):
                            errors.append(
                                f"UNSCOPED_SPLICE_DINUC_SUBSTRING_MATCH: {rel_s}:L{_n16.lineno} uses bare substring test "
                                f"on {_n16.left.value!r} (collides with -10/-12 introns and chr:start-end spans; use boundary regex [+-][12](?!\\d))"
                            )
                        elif isinstance(_n16, (ast.GeneratorExp, ast.ListComp, ast.SetComp)):
                            for _gen in _n16.generators:
                                if isinstance(_gen.iter, (ast.Tuple, ast.List, ast.Set)) and isinstance(_gen.target, ast.Name):
                                    _din_hits = [
                                        e.value for e in _gen.iter.elts
                                        if isinstance(e, ast.Constant) and isinstance(e.value, str) and e.value in _splice_dinucs
                                    ]
                                    if len(_din_hits) >= 2:
                                        _has_in_cmp = any(
                                            isinstance(cm, ast.Compare)
                                            and any(isinstance(op, ast.In) for op in cm.ops)
                                            and isinstance(cm.left, ast.Name)
                                            and cm.left.id == _gen.target.id
                                            for cm in ast.walk(_n16.elt)
                                        )
                                        if _has_in_cmp:
                                            errors.append(
                                                f"UNSCOPED_SPLICE_DINUC_SUBSTRING_MATCH: {rel_s}:L{_n16.lineno} iterates bare "
                                                f"splice dinucleotides {_din_hits} with substring `in` (use boundary regex c\\.\\d+[+-][12](?!\\d))"
                                            )
                        # (e) extract_pubmed_article_ids() read via wrong key 'pmc' instead of 'pmcid'
                        if (
                            isinstance(_n16, ast.Call)
                            and isinstance(_n16.func, ast.Attribute)
                            and _n16.func.attr == "get"
                            and _n16.args
                            and isinstance(_n16.args[0], ast.Constant)
                            and _n16.args[0].value == "pmc"
                            and (
                                (isinstance(_n16.func.value, ast.Name) and _n16.func.value.id in _aid_vars)
                                or _is_extract_aids_call(_n16.func.value)
                            )
                        ):
                            errors.append(
                                f"PUBMED_EXTRACT_IDS_WRONG_PMC_KEY: {rel_s}:L{_n16.lineno} reads .get('pmc') on "
                                f"extract_pubmed_article_ids() output (returns key 'pmcid', not 'pmc')"
                            )
                        elif (
                            isinstance(_n16, ast.Subscript)
                            and isinstance(_n16.slice, ast.Constant)
                            and _n16.slice.value == "pmc"
                            and (
                                (isinstance(_n16.value, ast.Name) and _n16.value.id in _aid_vars)
                                or _is_extract_aids_call(_n16.value)
                            )
                        ):
                            errors.append(
                                f"PUBMED_EXTRACT_IDS_WRONG_PMC_KEY: {rel_s}:L{_n16.lineno} reads ['pmc'] on "
                                f"extract_pubmed_article_ids() output (returns key 'pmcid', not 'pmc')"
                            )

                # Phase 16+ Wave-4 Retrospective AST Gates:
                #   (f) REVERSE_CHRON_LIVING_UPDATES_TAIL_INDEX: living_evidence_updates.csv is reverse-chronological; [-1] returns oldest row.
                #   (g) BOOL_CAST_ON_YESNO_STRING_FIELD: bool("No") == True silently inverts string-coded Yes/No fields (is_dap_*, causal_per_*).
                #   (h) UNBOUNDED_ENUM_SUBSTRING_MATCH: bare "0BP" in verdict collides with "50BP"; "OPTION2" in status misses "OPTION_2".
                _upd_rows_vars: set[str] = set()
                _yesno_str_keys = ("is_dap", "causal_per_")
                _bad_enum_substrings = frozenset({"0BP", "OPTION2"})
                _has_upd_tok = ("UPDATES_FP" in raw_src) or ("living_evidence_updates" in raw_src)
                for _tsw4, _tsw4_nodes in top_stmt_walks:
                    if isinstance(_tsw4, ast.FunctionDef) and any(
                        tok in _tsw4.name.lower() for tok in ("self_test", "synthetic", "test_")
                    ):
                        continue
                    if _has_upd_tok:
                        for _nw4 in _tsw4_nodes:
                            if isinstance(_nw4, ast.Assign):
                                _rhs_w4 = ast.unparse(_nw4.value) if hasattr(ast, "unparse") else ""
                                if "UPDATES_FP" in _rhs_w4 or "living_evidence_updates" in _rhs_w4:
                                    for _tg in _nw4.targets:
                                        if isinstance(_tg, ast.Name):
                                            _upd_rows_vars.add(_tg.id)
                    for _nw4 in _tsw4_nodes:
                        # (f) Reverse-chronological living_evidence_updates[-1] tail index
                        if (
                            isinstance(_nw4, ast.Subscript)
                            and isinstance(_nw4.value, ast.Name)
                            and _nw4.value.id in _upd_rows_vars
                            and isinstance(_nw4.slice, ast.UnaryOp)
                            and isinstance(_nw4.slice.op, ast.USub)
                            and isinstance(_nw4.slice.operand, ast.Constant)
                            and _nw4.slice.operand.value == 1
                        ):
                            errors.append(
                                f"REVERSE_CHRON_LIVING_UPDATES_TAIL_INDEX: {rel_s}:L{_nw4.lineno} indexes {_nw4.value.id}[-1] on "
                                f"reverse-chronological living_evidence_updates.csv (use max(r['update_id'] for r in {_nw4.value.id}))"
                            )
                        # (g) bool(...) cast on string-coded Yes/No field (e.g. bool(mi["is_dap_q_lt_0_01"]) -> True on "No")
                        if (
                            isinstance(_nw4, ast.Call)
                            and isinstance(_nw4.func, ast.Name)
                            and _nw4.func.id == "bool"
                            and len(_nw4.args) == 1
                        ):
                            _arg_s = ast.unparse(_nw4.args[0]) if hasattr(ast, "unparse") else ""
                            if (
                                isinstance(_nw4.args[0], (ast.Subscript, ast.Call))
                                and any(yk in _arg_s.lower() for yk in _yesno_str_keys)
                                and "==" not in _arg_s
                                and " in " not in _arg_s
                            ):
                                errors.append(
                                    f"BOOL_CAST_ON_YESNO_STRING_FIELD: {rel_s}:L{_nw4.lineno} calls bool({_arg_s}) on a "
                                    f"string-coded Yes/No field (Python bool('No') is True; compare explicitly or emit verbatim str)"
                                )
                        # (h) Unbounded short-token substring membership on schema enums ("0BP" matches "50BP"; "OPTION2" misses "OPTION_2")
                        if (
                            isinstance(_nw4, ast.Compare)
                            and len(_nw4.ops) == 1
                            and isinstance(_nw4.ops[0], (ast.In, ast.NotIn))
                            and isinstance(_nw4.left, ast.Constant)
                            and isinstance(_nw4.left.value, str)
                            and _nw4.left.value.upper() in _bad_enum_substrings
                            and not isinstance(_nw4.comparators[0], (ast.Tuple, ast.List, ast.Set))
                        ):
                            errors.append(
                                f"UNBOUNDED_ENUM_SUBSTRING_MATCH: {rel_s}:L{_nw4.lineno} uses bare substring test {_nw4.left.value!r} "
                                f"(collides with '50BP' or misses underscored 'OPTION_2'; use exact enum set or boundary regex)"
                            )

                is_p29_w5_or_p30_plus = (
                    bool(re.match(r"^phase[3-9]\d_", phase_name))
                    or (bool(re.match(r"^phase29_", phase_name)) and bool(re.match(r"^(?:3\d|[4-9]\d)[a-z]?_", sfp.name)))
                )
                if is_p29_w5_or_p30_plus and not sfp.name.startswith("_pass2_"):
                    _audit_float_pval_or_fallback_ast(tree, rel_s, errors)

                # Phase 19+ Wave-1 Retrospective AST Gates (scoped to phase19 Wave 1+ and all phase20+ scripts):
                #   (a) REGISTRY_CSV_NONEXISTENT_COL_REF: catches non-existent column string literals on portfolio/subnode/trials CSVs.
                #   (b) EXCEL_READ_ONLY_ON_SUPPLEMENT: catches openpyxl.load_workbook(..., read_only=True) on MOESM/Supplementary .xlsx files.
                is_p19_w1_plus_script = (
                    bool(re.match(r"^phase[2-9]\d_", phase_name))
                    or (
                        bool(re.match(r"^phase19_", phase_name))
                        and bool(re.match(r"^(?:0[1-9]|[1-9]\d|wave[1-9]|cp[1-9]|release)", sfp.name.lower()))
                    )
                )
                if is_p19_w1_plus_script and not sfp.name.startswith("_pass2_"):
                    _reg_fnames = ("phase4_unified_portfolio.csv", "subnode_dissection.csv", "clinical_trials_ledger.csv", "cohort_overlap_map.csv")
                    _supp_xlsx_re = re.compile(
                        r"(?:moesm|supplement|supp[_-]?tab|tables?[_-]?s\d|_esm\.xlsx|mmc\d+\.xlsx|source[_-]?data)",
                        re.I,
                    )
                    _reg_path_vars: dict[str, str] = {}
                    _path_rhs_map: dict[str, str] = {}

                    def _match_single_reg_csv(text_s: str) -> str | None:
                        hits_r = [fn for fn in _reg_fnames if fn in text_s]
                        return hits_r[0] if len(hits_r) == 1 else None

                    def _resolve_reg_csv_node(expr_n: ast.AST) -> str | None:
                        if isinstance(expr_n, ast.Name) and expr_n.id in _reg_path_vars:
                            return _reg_path_vars[expr_n.id]
                        if hasattr(ast, "unparse"):
                            return _match_single_reg_csv(ast.unparse(expr_n))
                        return None

                    _has_reg_csv_tok = any(fn in raw_src for fn in _reg_fnames)
                    _has_xlsx_tok = "load_workbook" in raw_src
                    if _has_reg_csv_tok or _has_xlsx_tok:
                        for _an19 in tree_nodes:
                            if isinstance(_an19, ast.Assign) and hasattr(ast, "unparse"):
                                _rhs19 = ast.unparse(_an19.value)
                                for _tg19 in _an19.targets:
                                    if isinstance(_tg19, ast.Name):
                                        _path_rhs_map[_tg19.id] = _rhs19
                                        if not any(tok in _rhs19 for tok in ("read_csv", "DictReader", "_read_csv_rows", "open(")):
                                            _mreg = _match_single_reg_csv(_rhs19)
                                            if _mreg:
                                                _reg_path_vars[_tg19.id] = _mreg

                    def _check_col_lit(rfn: str, col_s: str, lineno: int, ctx_s: str, allowed_extra: set[str] | None = None) -> None:
                        _hdrs = _reg_csv_headers.get(rfn)
                        if not _hdrs:
                            return
                        if col_s not in _hdrs and (not allowed_extra or col_s not in allowed_extra):
                            errors.append(
                                f"REGISTRY_CSV_NONEXISTENT_COL_REF: {rel_s}:L{lineno} references non-existent column {col_s!r} "
                                f"on registries/{rfn} in {ctx_s} (verify exact CSV headers on disk)"
                            )

                    def _check_row_col_reads(scope_nodes: list[ast.stmt], row_vars: set[str], rfn: str, ctx_s: str) -> None:
                        _written_k: set[str] = set()
                        for _st in scope_nodes:
                            for _sub in ast.walk(_st):
                                if (
                                    isinstance(_sub, ast.Subscript)
                                    and isinstance(_sub.ctx, ast.Store)
                                    and isinstance(_sub.value, ast.Name)
                                    and _sub.value.id in row_vars
                                    and isinstance(_sub.slice, ast.Constant)
                                    and isinstance(_sub.slice.value, str)
                                ):
                                    _written_k.add(_sub.slice.value)
                        for _st in scope_nodes:
                            for _sub in ast.walk(_st):
                                if (
                                    isinstance(_sub, ast.Call)
                                    and isinstance(_sub.func, ast.Attribute)
                                    and _sub.func.attr == "get"
                                    and isinstance(_sub.func.value, ast.Name)
                                    and _sub.func.value.id in row_vars
                                    and _sub.args
                                    and isinstance(_sub.args[0], ast.Constant)
                                    and isinstance(_sub.args[0].value, str)
                                ):
                                    _check_col_lit(rfn, _sub.args[0].value, _sub.lineno, ctx_s, _written_k)
                                elif (
                                    isinstance(_sub, ast.Subscript)
                                    and isinstance(_sub.ctx, ast.Load)
                                    and isinstance(_sub.value, ast.Name)
                                    and _sub.value.id in row_vars
                                    and isinstance(_sub.slice, ast.Constant)
                                    and isinstance(_sub.slice.value, str)
                                ):
                                    _check_col_lit(rfn, _sub.slice.value, _sub.lineno, ctx_s, _written_k)

                    if _has_reg_csv_tok or _has_xlsx_tok:
                      for _ts19, _ts19_nodes in top_stmt_walks:
                        if isinstance(_ts19, ast.FunctionDef) and any(
                            tok in _ts19.name.lower() for tok in ("self_test", "synthetic", "test_")
                        ):
                            continue
                        _df_vars19: dict[str, str] = {}
                        _rowlist_vars19: dict[str, str] = {}
                        _df_written_cols19: dict[str, set[str]] = {}
                        for _n19 in _ts19_nodes:
                            if isinstance(_n19, ast.Assign) and isinstance(_n19.value, ast.Call):
                                _fn_nm = (
                                    _n19.value.func.attr
                                    if isinstance(_n19.value.func, ast.Attribute)
                                    else (_n19.value.func.id if isinstance(_n19.value.func, ast.Name) else "")
                                )
                                if _fn_nm == "read_csv" and _n19.value.args:
                                    _rfn_df = _resolve_reg_csv_node(_n19.value.args[0])
                                    if _rfn_df:
                                        for _tg19 in _n19.targets:
                                            if isinstance(_tg19, ast.Name):
                                                _df_vars19[_tg19.id] = _rfn_df
                                elif _fn_nm in ("_read_csv_rows", "read_csv_rows") and _n19.value.args:
                                    _rfn_rl = _resolve_reg_csv_node(_n19.value.args[0])
                                    if _rfn_rl:
                                        for _tg19 in _n19.targets:
                                            if isinstance(_tg19, ast.Name):
                                                _rowlist_vars19[_tg19.id] = _rfn_rl
                            if (
                                isinstance(_n19, ast.Subscript)
                                and isinstance(_n19.ctx, ast.Store)
                                and isinstance(_n19.value, ast.Name)
                                and _n19.value.id in _df_vars19
                                and isinstance(_n19.slice, ast.Constant)
                                and isinstance(_n19.slice.value, str)
                            ):
                                _df_written_cols19.setdefault(_n19.value.id, set()).add(_n19.slice.value)

                        for _n19 in _ts19_nodes:
                            # (a1) Tuple/list column-spec loops pairing a registry CSV with column lists
                            if isinstance(_n19, ast.For) and isinstance(_n19.iter, (ast.Tuple, ast.List)):
                                _body_s = ast.unparse(_n19) if hasattr(ast, "unparse") else ""
                                if any(tok in _body_s for tok in ("DictReader", "read_csv", "_read_csv_rows")):
                                    for _elt19 in _n19.iter.elts:
                                        if isinstance(_elt19, (ast.Tuple, ast.List)) and len(_elt19.elts) >= 2:
                                            _rfn_t = _resolve_reg_csv_node(_elt19.elts[0])
                                            if _rfn_t and _rfn_t in _reg_csv_headers:
                                                for _cspec in _elt19.elts[1:]:
                                                    if isinstance(_cspec, (ast.List, ast.Tuple, ast.Set)):
                                                        for _ce in _cspec.elts:
                                                            if isinstance(_ce, ast.Constant) and isinstance(_ce.value, str):
                                                                _check_col_lit(_rfn_t, _ce.value, _ce.lineno, "column-spec loop")
                            # (a2) `with open(<reg_csv>) as fh:` blocks reading csv.DictReader
                            if isinstance(_n19, ast.With):
                                _rfn_w: str | None = None
                                for _wi in _n19.items:
                                    if isinstance(_wi.context_expr, ast.Call):
                                        _cfunc = _wi.context_expr.func
                                        if (isinstance(_cfunc, ast.Name) and _cfunc.id == "open") and _wi.context_expr.args:
                                            _rfn_w = _resolve_reg_csv_node(_wi.context_expr.args[0])
                                        elif isinstance(_cfunc, ast.Attribute) and _cfunc.attr == "open":
                                            _rfn_w = _resolve_reg_csv_node(_cfunc.value)
                                    if _rfn_w:
                                        break
                                if _rfn_w and _rfn_w in _reg_csv_headers:
                                    _dr_vars: set[str] = set()
                                    _row_vars_w: set[str] = set()
                                    for _wb in _n19.body:
                                        for _wn in ast.walk(_wb):
                                            if isinstance(_wn, ast.Assign) and isinstance(_wn.value, ast.Call):
                                                _wf = _wn.value.func
                                                if (isinstance(_wf, ast.Attribute) and _wf.attr == "DictReader") or (isinstance(_wf, ast.Name) and _wf.id == "DictReader"):
                                                    for _wt in _wn.targets:
                                                        if isinstance(_wt, ast.Name):
                                                            _dr_vars.add(_wt.id)
                                            elif isinstance(_wn, ast.For) and isinstance(_wn.target, ast.Name):
                                                _is_dr_iter = False
                                                if isinstance(_wn.iter, ast.Name) and _wn.iter.id in _dr_vars:
                                                    _is_dr_iter = True
                                                elif isinstance(_wn.iter, ast.Call):
                                                    _if = _wn.iter.func
                                                    if (isinstance(_if, ast.Attribute) and _if.attr == "DictReader") or (isinstance(_if, ast.Name) and _if.id == "DictReader"):
                                                        _is_dr_iter = True
                                                if _is_dr_iter:
                                                    _row_vars_w.add(_wn.target.id)
                                    if _row_vars_w:
                                        _check_row_col_reads(_n19.body, _row_vars_w, _rfn_w, "csv.DictReader block")
                            # (a3) `for r in rows:` on _read_csv_rows(<reg_csv>)
                            if (
                                isinstance(_n19, ast.For)
                                and isinstance(_n19.target, ast.Name)
                                and isinstance(_n19.iter, ast.Name)
                                and _n19.iter.id in _rowlist_vars19
                            ):
                                _check_row_col_reads(_n19.body, {_n19.target.id}, _rowlist_vars19[_n19.iter.id], f"for {_n19.target.id} in {_n19.iter.id}")
                            # (a4) pd.read_csv(<reg_csv>, usecols=[...]) and df['col'] / df.get('col')
                            if isinstance(_n19, ast.Call):
                                _fn_nm = (
                                    _n19.func.attr
                                    if isinstance(_n19.func, ast.Attribute)
                                    else (_n19.func.id if isinstance(_n19.func, ast.Name) else "")
                                )
                                if _fn_nm == "read_csv" and _n19.args:
                                    _rfn_rc = _resolve_reg_csv_node(_n19.args[0])
                                    if _rfn_rc:
                                        for _kw19 in _n19.keywords:
                                            if _kw19.arg == "usecols" and isinstance(_kw19.value, (ast.List, ast.Tuple)):
                                                for _ue in _kw19.value.elts:
                                                    if isinstance(_ue, ast.Constant) and isinstance(_ue.value, str):
                                                        _check_col_lit(_rfn_rc, _ue.value, _ue.lineno, "read_csv(usecols=...)")
                                elif (
                                    _fn_nm == "get"
                                    and isinstance(_n19.func, ast.Attribute)
                                    and isinstance(_n19.func.value, ast.Name)
                                    and _n19.func.value.id in _df_vars19
                                    and _n19.args
                                    and isinstance(_n19.args[0], ast.Constant)
                                    and isinstance(_n19.args[0].value, str)
                                ):
                                    _dvn = _n19.func.value.id
                                    _check_col_lit(_df_vars19[_dvn], _n19.args[0].value, _n19.lineno, f"{_dvn}.get(...)", _df_written_cols19.get(_dvn))
                                # (b) openpyxl.load_workbook(..., read_only=True) on supplementary .xlsx files
                                elif _fn_nm == "load_workbook":
                                    _ro_kw = next((kw for kw in _n19.keywords if kw.arg == "read_only"), None)
                                    if _ro_kw is not None and isinstance(_ro_kw.value, ast.Constant) and _ro_kw.value.value is True:
                                        _wb_arg = _n19.args[0] if _n19.args else next((kw.value for kw in _n19.keywords if kw.arg == "filename"), None)
                                        if _wb_arg is not None and hasattr(ast, "unparse"):
                                            _wb_s = ast.unparse(_wb_arg)
                                            _wb_res = _path_rhs_map.get(_wb_arg.id, "") if isinstance(_wb_arg, ast.Name) else ""
                                            if _supp_xlsx_re.search(_wb_s) or _supp_xlsx_re.search(_wb_res):
                                                errors.append(
                                                    f"EXCEL_READ_ONLY_ON_SUPPLEMENT: {rel_s}:L{_n19.lineno} calls load_workbook({_wb_s}, read_only=True) "
                                                    f"on supplementary workbook (read_only=True disables merged_cells.ranges and emits None on merged rows; "
                                                    f"use read_only=False and unmerge merged_cells.ranges)"
                                                )
                            elif (
                                isinstance(_n19, ast.Subscript)
                                and isinstance(_n19.ctx, ast.Load)
                                and isinstance(_n19.value, ast.Name)
                                and _n19.value.id in _df_vars19
                            ):
                                _dvn = _n19.value.id
                                if isinstance(_n19.slice, ast.Constant) and isinstance(_n19.slice.value, str):
                                    _check_col_lit(_df_vars19[_dvn], _n19.slice.value, _n19.lineno, f"{_dvn}[...]", _df_written_cols19.get(_dvn))
                                elif isinstance(_n19.slice, ast.List):
                                    for _se in _n19.slice.elts:
                                        if isinstance(_se, ast.Constant) and isinstance(_se.value, str):
                                            _check_col_lit(_df_vars19[_dvn], _se.value, _se.lineno, f"{_dvn}[[...]]", _df_written_cols19.get(_dvn))

            # Phase 15+ Wave-5 Retrospective Synthesis AST Gates:
            #   (a) TAUTOLOGICAL_SELF_DENOMINATOR_IN_SYNTHESIS: catches f"{expr}/{expr}" identical numerator/denominator bugs.
            #   (b) SILENT_TABLE_SLICE_IN_SYNTHESIS: catches un-ellipsized [:N] list slicing inside Markdown table-row loops.
            if any(tok in sfp.name.lower() for tok in ("synthesis", "ballot")):
                for top_stmt, _ts_nodes in top_stmt_walks:
                    if isinstance(top_stmt, ast.FunctionDef) and any(
                        tok in top_stmt.name.lower() for tok in ("self_test", "synthetic", "test_")
                    ):
                        continue
                    for sub_j in _ts_nodes:
                        if isinstance(sub_j, ast.JoinedStr) and len(sub_j.values) >= 3:
                            for idx_j in range(len(sub_j.values) - 2):
                                v_a, v_mid, v_b = sub_j.values[idx_j], sub_j.values[idx_j + 1], sub_j.values[idx_j + 2]
                                if (
                                    isinstance(v_a, ast.FormattedValue)
                                    and isinstance(v_mid, ast.Constant)
                                    and isinstance(v_mid.value, str)
                                    and v_mid.value.strip() == "/"
                                    and isinstance(v_b, ast.FormattedValue)
                                ):
                                    ex_a = ast.unparse(v_a.value) if hasattr(ast, "unparse") else ""
                                    ex_b = ast.unparse(v_b.value) if hasattr(ast, "unparse") else ""
                                    if ex_a and ex_a == ex_b:
                                        errors.append(
                                            f"TAUTOLOGICAL_SELF_DENOMINATOR_IN_SYNTHESIS: {rel_s}:L{v_a.lineno} formats identical "
                                            f"numerator and denominator ({ex_a}/{ex_b}) in f-string (interpolate the distinct total denominator key)"
                                        )
                    if isinstance(top_stmt, ast.FunctionDef) and "render" in top_stmt.name.lower() and any(
                        tok in top_stmt.name.lower() for tok in ("markdown", "ballot", "_md")
                    ):
                        for loop_n in ast.walk(top_stmt):
                            if not isinstance(loop_n, ast.For):
                                continue
                            loop_src = ast.unparse(loop_n) if hasattr(ast, "unparse") else ""
                            is_md_table_loop = any(
                                isinstance(c_n, ast.Constant) and isinstance(c_n.value, str) and c_n.value.lstrip().startswith("|")
                                for c_n in ast.walk(loop_n)
                            )
                            if not is_md_table_loop:
                                continue
                            has_ellipsis_note = any(
                                tok in loop_src.lower() for tok in ("...", " more", "truncated", "+{len(")
                            )
                            if has_ellipsis_note:
                                continue
                            for sub_sl in ast.walk(loop_n):
                                if (
                                    isinstance(sub_sl, ast.Subscript)
                                    and isinstance(sub_sl.slice, ast.Slice)
                                    and sub_sl.slice.lower is None
                                    and isinstance(sub_sl.slice.upper, ast.Constant)
                                    and isinstance(sub_sl.slice.upper.value, int)
                                    and not isinstance(sub_sl.slice.upper.value, bool)
                                    and sub_sl.slice.upper.value > 0
                                ):
                                    val_s = ast.unparse(sub_sl.value) if hasattr(ast, "unparse") else ""
                                    val_low = val_s.lower()
                                    if any(ex in val_low for ex in ("sha", "hash", "hex", "license")):
                                        continue
                                    errors.append(
                                        f"SILENT_TABLE_SLICE_IN_SYNTHESIS: {rel_s}:L{sub_sl.lineno} in {top_stmt.name} silently truncates "
                                        f"{val_s}[:{sub_sl.slice.upper.value}] inside a Markdown table row without ellipsis/+more counter"
                                    )

        for node in tree_nodes:
            if isinstance(node, ast.Call):
                for kw in node.keywords:
                    if kw.arg == "usecols" and isinstance(kw.value, (ast.List, ast.Tuple)):
                        if any(isinstance(elt, ast.Constant) and isinstance(elt.value, int) and not isinstance(elt.value, bool) for elt in kw.value.elts):
                            errors.append(f"POSITIONAL_USECOLS_INT: {rel_s}:L{node.lineno} (resolve columns by header name, never integer index)")
                    if is_p7 and kw.arg == "controls_summary" and isinstance(kw.value, ast.Dict):
                        for k_node, v_node in zip(kw.value.keys, kw.value.values):
                            if isinstance(v_node, ast.Constant) and v_node.value is True:
                                k_lbl = k_node.value if isinstance(k_node, ast.Constant) else "?"
                                errors.append(f"HARDCODED_TRUE_CONTROL: {rel_s}:L{v_node.lineno} controls_summary[{k_lbl!r}]=True (compute boolean programmatically)")
            if is_wave2_plus and isinstance(node, ast.Assign):
                t_names = [t.id for t in node.targets if isinstance(t, ast.Name)]
                _ctrl_var_names = ("controls", "controls_summary", "controls_detail", "sanity_checks") if (is_p19_w3_script and not sfp.name.startswith("_pass2_")) else ("controls", "controls_summary")
                if any(t in _ctrl_var_names for t in t_names) and isinstance(node.value, ast.Dict):
                    for k_node, v_node in zip(node.value.keys, node.value.values):
                        if isinstance(v_node, ast.Constant) and v_node.value is True:
                            k_lbl = k_node.value if isinstance(k_node, ast.Constant) else "?"
                            errors.append(f"HARDCODED_TRUE_CONTROL: {rel_s}:L{v_node.lineno} {t_names[0]}[{k_lbl!r}]=True (compute boolean programmatically)")
                if is_p14_script and not sfp.name.startswith("_pass2_"):
                    is_gate_assign = any(
                        t in ("controls", "controls_detail", "controls_summary", "controls_passed")
                        or t.endswith("_ok")
                        or t.endswith("_passed")
                        for t in t_names
                    )
                    if is_gate_assign:
                        for sub_b in ast.walk(node.value):
                            if isinstance(sub_b, ast.BoolOp) and isinstance(sub_b.op, ast.Or):
                                for opnd in sub_b.values:
                                    if isinstance(opnd, ast.BoolOp) and isinstance(opnd.op, ast.And) and len(opnd.values) >= 2:
                                        # Check whether this And operand is explicitly enclosed in '(' ... ')' in source
                                        lno_s = getattr(opnd, "lineno", None)
                                        c_s = getattr(opnd, "col_offset", None)
                                        lno_e = getattr(opnd, "end_lineno", None)
                                        c_e = getattr(opnd, "end_col_offset", None)
                                        wrapped_paren = False
                                        if (
                                            lno_s is not None
                                            and c_s is not None
                                            and lno_e is not None
                                            and c_e is not None
                                            and 1 <= lno_s <= len(src_lines_p14)
                                            and 1 <= lno_e <= len(src_lines_p14)
                                        ):
                                            pre_txt = src_lines_p14[lno_s - 1][:c_s].rstrip()
                                            post_txt = src_lines_p14[lno_e - 1][c_e:].lstrip()
                                            wrapped_paren = pre_txt.endswith("(") and post_txt.startswith(")")
                                        if not wrapped_paren:
                                            errors.append(
                                                f"AMBIGUOUS_OR_PRECEDENCE_IN_CONTROL_GATE: {rel_s}:L{sub_b.lineno} in {t_names[0]} "
                                                f"mixes unparenthesized `and` ({len(opnd.values)} clauses) inside `or` "
                                                f"(parenthesize intended boolean grouping explicitly)"
                                            )
                                            break
                if is_p11_script and not sfp.name.startswith("_pass2_") and any(t == "citations_verified" for t in t_names) and isinstance(node.value, ast.Dict):
                    for ck_n, cv_n in zip(node.value.keys, node.value.values):
                        if isinstance(cv_n, ast.Dict):
                            lit_fields = {
                                k.value
                                for k, v in zip(cv_n.keys, cv_n.values)
                                if isinstance(k, ast.Constant) and isinstance(k.value, str) and isinstance(v, ast.Constant) and isinstance(v.value, str) and v.value.strip()
                            }
                            if "title" in lit_fields and bool(lit_fields & {"pmid", "doi", "nct_id"}):
                                ck_lbl = ck_n.value if isinstance(ck_n, ast.Constant) else "?"
                                errors.append(
                                    f"HARDCODED_CITATIONS_VERIFIED_DICT: {rel_s}:L{cv_n.lineno} hardcodes literal bibliography entry "
                                    f"{ck_lbl!r} (resolve live via carbon_als.public_apis.resolve_live_citations or load_locked_citations)"
                                )
            if is_p11_script and not sfp.name.startswith("_pass2_") and isinstance(node, ast.Dict):
                for pk_n, pv_n in zip(node.keys, node.values):
                    if is_p19_w3_script and isinstance(pk_n, ast.Constant) and pk_n.value in ("controls_detail", "sanity_checks") and isinstance(pv_n, ast.Dict):
                        for ck_c, cv_c in zip(pv_n.keys, pv_n.values):
                            if isinstance(cv_c, ast.Constant) and cv_c.value is True:
                                c_lbl = ck_c.value if isinstance(ck_c, ast.Constant) else "?"
                                errors.append(f"HARDCODED_TRUE_CONTROL: {rel_s}:L{cv_c.lineno} {pk_n.value}[{c_lbl!r}]=True (compute boolean programmatically)")
                    if isinstance(pk_n, ast.Constant) and pk_n.value == "citations_verified" and isinstance(pv_n, ast.Dict):
                        for ck_n, cv_n in zip(pv_n.keys, pv_n.values):
                            if isinstance(cv_n, ast.Dict):
                                lit_fields = {
                                    k.value
                                    for k, v in zip(cv_n.keys, cv_n.values)
                                    if isinstance(k, ast.Constant) and isinstance(k.value, str) and isinstance(v, ast.Constant) and isinstance(v.value, str) and v.value.strip()
                                }
                                if "title" in lit_fields and bool(lit_fields & {"pmid", "doi", "nct_id"}):
                                    ck_lbl = ck_n.value if isinstance(ck_n, ast.Constant) else "?"
                                    errors.append(
                                        f"HARDCODED_CITATIONS_VERIFIED_DICT: {rel_s}:L{cv_n.lineno} hardcodes literal bibliography entry "
                                        f"{ck_lbl!r} inside payload (resolve live via carbon_als.public_apis.resolve_live_citations or load_locked_citations)"
                                    )
            if is_wave4_plus:
                if (
                    isinstance(node, ast.Subscript)
                    and isinstance(node.value, ast.Attribute)
                    and node.value.attr == "iloc"
                    and isinstance(node.slice, ast.Tuple)
                    and len(node.slice.elts) >= 2
                    and isinstance(node.slice.elts[1], (ast.Constant, ast.Slice, ast.List, ast.Tuple))
                ):
                    errors.append(f"POSITIONAL_ILOC_COL_INDEX: {rel_s}:L{node.lineno} (resolve DataFrame columns by header name, never positional .iloc[:, col])")
                if isinstance(node, ast.ExceptHandler) and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    errors.append(f"SILENT_EXCEPT_PASS: {rel_s}:L{node.lineno} (log or fail loud instead of silent except: pass)")

    # Phase 22+ / 23+ script AST guards (also covers letter-suffixed phase22c_/phase23a_ dirs)
    p22_scripts: list[Path] = []
    for pdir in sorted(work_root.glob("phase*")):
        if scope != "all" and pdir.name in ARCHIVED_WORK_DIRS:
            continue
        if not _phase_dir_matches_filter(pdir.name, phases, since_phase, exclude_phases):
            continue
        if pdir.is_dir() and re.match(r"^phase(?:2[2-9]|[3-9]\d)[a-z]?_", pdir.name):
            p22_scripts.extend(sorted((pdir / "scripts").glob("*.py")))
    for sfp in p22_scripts:
        rel_s = sfp.relative_to(root).as_posix()
        pdir_name = sfp.parent.parent.name
        is_p23_plus = bool(re.match(r"^phase(?:2[3-9]|[3-9]\d)[a-z]?_", pdir_name))
        cached_22 = _local_ast_cache.get(sfp)
        if cached_22 is not None:
            src_txt, tree = cached_22
        else:
            src_txt = sfp.read_text(encoding="utf-8")
            try:
                tree = ast.parse(src_txt, filename=str(sfp))
            except SyntaxError:
                continue
            _local_ast_cache[sfp] = (src_txt, tree)
        # Hardening #3b: unpaginated NCBI esearch.fcgi with retmax= (Phase 22+)
        if "esearch.fcgi" in src_txt and "retmax" in src_txt:
            has_pag_guard = any(
                tok in src_txt
                for tok in (
                    "retstart",
                    "check_paginated_api_completeness",
                    '["count"]',
                    "['count']",
                    '.get("count"',
                    ".get('count'",
                )
            )
            if not has_pag_guard:
                errors.append(
                    f"UNPAGINATED_ESEARCH_RETMAX: {rel_s} calls esearch.fcgi with retmax= without pagination "
                    f"(retstart) or total count assertion (check_paginated_api_completeness)"
                )
        # Hardening #3a: blind Ensembl alleles[1] indexing without GWAS/QTL allele matching (Phase 23+)
        if is_p23_plus:
            has_allele_guard = any(
                tok in src_txt
                for tok in (
                    "resolve_biallelic_variant_from_sumstats",
                    "effect_allele",
                    "other_allele",
                    "alleles_verified_biallelic",
                )
            )
            if not has_allele_guard:
                for node in ast.walk(tree):
                    if (
                        isinstance(node, ast.Subscript)
                        and isinstance(node.slice, ast.Constant)
                        and node.slice.value == 1
                    ):
                        val_expr = ast.unparse(node.value) if hasattr(ast, "unparse") else ""
                        if "allele" in val_expr.lower():
                            errors.append(
                                f"BLIND_ENSEMBL_ALLELES_INDEX1: {rel_s}:L{node.lineno} indexes {val_expr}[1] without "
                                "GWAS/QTL effect_allele/other_allele resolution (use carbon_als.finemapping.resolve_biallelic_variant_from_sumstats)"
                            )
        # Phase 25+ Wave-1 Retrospective AST Gates:
        #   (a) HARDCODED_RETRACTION_FALSE_LITERAL: forbids literal `"has_retraction_notice": False` (derive from PubMed XML).
        #   (b) NAIVE_GENOTYPE_SUBSTRING_MATCH: forbids bare `"c9orf72" in s` / `"sod1" in s` without negation handling.
        is_p25_plus = bool(re.match(r"^phase(?:2[5-9]|[3-9]\d)[a-z]?_", pdir_name))
        if is_p25_plus and not sfp.name.startswith("_pass2_"):
            has_neg_geno_guard = any(
                tok in src_txt
                for tok in (
                    "parse_nygc_reported_mutation_genotype",
                    "parse_nygc_genotype_strict",
                    '"negative" in',
                    "'negative' in",
                    "not detected",
                )
            )
            for _ts25 in tree.body:
                if isinstance(_ts25, ast.FunctionDef) and any(
                    tok in _ts25.name.lower() for tok in ("self_test", "synthetic", "test_")
                ):
                    continue
                for _n25 in ast.walk(_ts25):
                    if isinstance(_n25, ast.Dict):
                        for _dk, _dv in zip(_n25.keys, _n25.values):
                            if (
                                isinstance(_dk, ast.Constant)
                                and _dk.value == "has_retraction_notice"
                                and isinstance(_dv, ast.Constant)
                                and _dv.value is False
                            ):
                                errors.append(
                                    f"HARDCODED_RETRACTION_FALSE_LITERAL: {rel_s}:L{_dv.lineno} hardcodes "
                                    f"'has_retraction_notice': False (derive retraction status programmatically from PubMed XML)"
                                )
                    elif (
                        not has_neg_geno_guard
                        and isinstance(_n25, ast.Compare)
                        and len(_n25.ops) == 1
                        and isinstance(_n25.ops[0], ast.In)
                        and isinstance(_n25.left, ast.Constant)
                        and isinstance(_n25.left.value, str)
                        and _n25.left.value.lower() in {"c9orf72", "sod1"}
                    ):
                        _rhs_s = ast.unparse(_n25.comparators[0]).lower() if hasattr(ast, "unparse") else ""
                        if any(tok in _rhs_s for tok in ("mut", "geno", "reported")):
                            errors.append(
                                f"NAIVE_GENOTYPE_SUBSTRING_MATCH: {rel_s}:L{_n25.lineno} checks {_n25.left.value!r} in {_rhs_s} "
                                "without negation-aware clause parsing (use carbon_als.loaders.parse_nygc_reported_mutation_genotype)"
                            )
        is_p27_plus = bool(re.match(r"^phase(?:2[7-9]|[3-9]\d)[a-z]?_", pdir_name))
        if is_p27_plus and not sfp.name.startswith("_pass2_"):
            _audit_ena_rnaseq_ast(tree, src_txt, rel_s, errors)
    return len(p6_scripts) + len(p7_scripts) + len(p8_plus_scripts)


_MOLLICUTE_EXEMPT_REASONS = frozenset({
    "nanopore_direct_rna",
    "nanopore_cdna",
    "pacbio_isoseq",
    "pacbio_hifi_rna",
    "non_cell_culture_dna",
})


def _audit_ena_rnaseq_ast(tree: ast.AST, src_txt: str, rel_s: str, errors: list[str]) -> None:
    """Gate 1 (Phase 27+ & exploratory): block blind fastq_ftp[0] R1 picks and unfiltered ENA FASTQ fetches."""
    if "ebi.ac.uk/ena/portal/api" not in src_txt or "fastq_ftp" not in src_txt:
        return
    uses_pick_helper = "pick_ena_fastq_url" in src_txt
    uses_filter_helper = "filter_ena_rnaseq_runs" in src_txt

    def _scope_has_mate_guard(scope_src: str) -> bool:
        return any(
            tok in scope_src
            for tok in ("pick_ena_fastq_url", "_1.fastq.gz", "_2.fastq.gz", '"SINGLE"', "'SINGLE'")
        )

    scopes: list[tuple[ast.AST, str]] = []
    mod_non_func: list[ast.stmt] = []
    for stmt in getattr(tree, "body", []):
        if isinstance(stmt, ast.FunctionDef):
            if any(tok in stmt.name.lower() for tok in ("self_test", "synthetic", "test_")):
                continue
            f_src = ast.get_source_segment(src_txt, stmt) or ""
            scopes.append((stmt, f_src))
        else:
            mod_non_func.append(stmt)
    if mod_non_func:
        scopes.append((ast.Module(body=mod_non_func, type_ignores=[]), src_txt))

    # 1a. Blind fastq_ftp.split(";")[0] or assigned-variable ftps[0] without R1/R2/SINGLE guard
    if not uses_pick_helper:
        for sc_node, sc_src in scopes:
            if _scope_has_mate_guard(sc_src):
                continue
            ftp_vars: set[str] = set()
            for n in ast.walk(sc_node):
                if isinstance(n, ast.Assign):
                    rhs = ast.unparse(n.value) if hasattr(ast, "unparse") else ""
                    if "fastq_ftp" in rhs and "split" in rhs:
                        for tgt in n.targets:
                            if isinstance(tgt, ast.Name):
                                ftp_vars.add(tgt.id)
            for n in ast.walk(sc_node):
                if (
                    isinstance(n, ast.Subscript)
                    and isinstance(n.slice, ast.Constant)
                    and n.slice.value == 0
                ):
                    val_s = ast.unparse(n.value) if hasattr(ast, "unparse") else ""
                    is_direct = ("fastq_ftp" in val_s and "split" in val_s)
                    is_var = isinstance(n.value, ast.Name) and n.value.id in ftp_vars
                    if is_direct or is_var:
                        errors.append(
                            f"ENA_BLIND_FASTQ_FTP_INDEX0: {rel_s}:L{n.lineno} indexes {val_s}[0] without "
                            f"_1.fastq.gz / _2.fastq.gz or SINGLE guard (use carbon_als.public_apis.pick_ena_fastq_url)"
                        )
                        break

    # 1b. Downloading/assigning ENA FASTQ URLs without programmatically checking library_strategy & library_source
    fetches_fastq = any(
        tok in src_txt for tok in ("fastq_url", "download", "slice_mb", "Range", ".fastq.gz")
    )
    if fetches_fastq and not uses_filter_helper:
        checked_keys: set[str] = set()
        for sc_node, _ in scopes:
            for n in ast.walk(sc_node):
                if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
                    if n.slice.value in ("library_strategy", "library_source"):
                        checked_keys.add(n.slice.value)
                elif (
                    isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "get"
                    and n.args
                    and isinstance(n.args[0], ast.Constant)
                    and isinstance(n.args[0].value, str)
                    and n.args[0].value in ("library_strategy", "library_source")
                ):
                    checked_keys.add(n.args[0].value)
        missing = sorted({"library_strategy", "library_source"} - checked_keys)
        if missing:
            errors.append(
                f"ENA_UNFILTERED_RNASEQ_STRATEGY: {rel_s} fetches ENA fastq_ftp slices without checking "
                f"{missing} programmatically (use carbon_als.public_apis.filter_ena_rnaseq_runs)"
            )


def _scan_spearman_and_fastq_hygiene(
    obj: Any,
    rel: str,
    errors: list[str],
    *,
    enforce_fastq_hygiene: bool = True,
    path: str = "",
) -> None:
    """Gates 2 & 3 (Phase 27+ & exploratory): small-N Spearman exact-floor check + FASTQ slice hygiene contract."""
    pl = path.lower()
    if any(tok in pl for tok in ("self_check", "self_test", "synthetic", "calibration_gate", "controls_summary")):
        return
    if isinstance(obj, dict):
        ks = set(obj.keys())
        # Gate 2: Small-N Spearman exact permutation floor (3 <= n <= 12; two-sided 2/n!, one-sided 1/n!, rounding-safe tol)
        is_spear_dict = ("spearman" in pl) or bool(ks & {"spearman_rho", "spearman_r", "rho_spearman"})
        if is_spear_dict:
            n_val: int | None = None
            for nk in ("n_pairs", "spearman_n", "n_samples", "n_donors"):
                v_n = obj.get(nk)
                if isinstance(v_n, int) and not isinstance(v_n, bool):
                    n_val = v_n
                    break
            if n_val is None and not (ks & {"n_genes", "n_cohorts", "n_slices", "n_runs", "n_checks_total", "n_tests"}):
                v_n = obj.get("n")
                if isinstance(v_n, int) and not isinstance(v_n, bool):
                    n_val = v_n
            if n_val is not None and 3 <= n_val <= 12:
                alt_s = str(obj.get("alternative") or "").strip().lower()
                p_keys = (
                    "p", "p_value", "spearman_p", "p_spearman",
                    "p_two_sided", "p_asymptotic", "p_exact", "p_one_sided", "spearman_p_value",
                )
                for pk in p_keys:
                    pv = obj.get(pk)
                    if isinstance(pv, (int, float)) and not isinstance(pv, bool) and math.isfinite(float(pv)):
                        one_s = ("one_sided" in pk.lower()) or (alt_s in ("less", "greater", "one-sided", "one_sided"))
                        floor = (1.0 / math.factorial(n_val)) if one_s else min(1.0, 2.0 / math.factorial(n_val))
                        tol = 5e-5 if n_val <= 6 else 1e-9
                        if float(pv) < floor - tol:
                            errors.append(
                                f"SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR: {rel}@{path}.{pk}={pv} < exact "
                                f"{'1/n!' if one_s else '2/n!'} floor {floor:.6g} for n={n_val} "
                                f"(use carbon_als.io_guards.exact_spearman_two_sided_p)"
                            )

        # Gate 3: Per-run FASTQ slice audit hygiene & Mollicute contract (never triggers on bare ENA metadata manifests)
        if enforce_fastq_hygiene:
            has_run = isinstance(obj.get("run_accession"), str) and bool(str(obj.get("run_accession")).strip())
            has_slice = ("slice_sha256" in ks) or any(
                isinstance(k, str) and ("fastq_slice" in k or k == "slice_mb") for k in ks
            )
            has_reads = any(
                isinstance(obj.get(rk), int) and not isinstance(obj.get(rk), bool)
                for rk in ("n_reads_total", "reads_screened", "n_reads_checked", "n_reads_screened")
            )
            if has_run and has_slice and has_reads:
                hyg = obj.get("library_hygiene")
                hyg_ok = False
                if isinstance(hyg, dict):
                    has_adap = any(
                        isinstance(hyg.get(ak), (int, float)) and not isinstance(hyg.get(ak), bool)
                        for ak in ("adapter_frac", "adapter_dimer_frac")
                    )
                    has_chr = any(
                        isinstance(hyg.get(ck), int) and not isinstance(hyg.get(ck), bool)
                        for ck in ("n_chroms_hit", "n_chroms_hit_30k")
                    )
                    has_rl = (
                        isinstance(hyg.get("read_len_mean"), (int, float)) and not isinstance(hyg.get("read_len_mean"), bool)
                    ) or (
                        isinstance(obj.get("read_len_mean"), (int, float)) and not isinstance(obj.get("read_len_mean"), bool)
                    )
                    hyg_ok = bool(has_adap and has_chr and has_rl)
                mol_nested = obj.get("mollicute") if isinstance(obj.get("mollicute"), dict) else {}
                has_mol = (
                    isinstance(obj.get("mollicute_rpm"), (int, float)) and not isinstance(obj.get("mollicute_rpm"), bool)
                ) or (
                    isinstance(mol_nested.get("mollicute_rpm"), (int, float))
                    and not isinstance(mol_nested.get("mollicute_rpm"), bool)
                )
                exempt_r = str(obj.get("mollicute_screen_exempt_reason") or "").strip().lower()
                mol_ok = bool(has_mol or exempt_r in _MOLLICUTE_EXEMPT_REASONS)
                if not hyg_ok or not mol_ok:
                    missing_parts = []
                    if not hyg_ok:
                        missing_parts.append("library_hygiene(adapter_frac,n_chroms_hit,read_len_mean)")
                    if not mol_ok:
                        missing_parts.append("mollicute_rpm_or_valid_exempt_reason")
                    errors.append(
                        f"FASTQ_AUDIT_MISSING_HYGIENE: {rel}@{path or '<root>'} ({obj.get('run_accession')}) "
                        f"missing {', '.join(missing_parts)}"
                    )

        # Gate 3b: Mollicute CDS subset conservation invariant (catches stride-mismatched 2-pass bugs)
        cds_r = obj.get("mollicute_cds_reads")
        tot_r = obj.get("mollicute_reads") if "mollicute_reads" in obj else obj.get("mollicute_total_reads")
        if (
            isinstance(cds_r, int) and not isinstance(cds_r, bool)
            and isinstance(tot_r, int) and not isinstance(tot_r, bool)
            and cds_r > tot_r
        ):
            errors.append(
                f"MOLLICUTE_CDS_GT_TOTAL: {rel}@{path or '<root>'} "
                f"mollicute_cds_reads={cds_r} > mollicute_total={tot_r}"
            )
        cds_k = obj.get("n_distinct_mollicute_cds_kmers")
        tot_k = obj.get("n_distinct_mollicute_kmers")
        if (
            isinstance(cds_k, int) and not isinstance(cds_k, bool)
            and isinstance(tot_k, int) and not isinstance(tot_k, bool)
            and cds_k > tot_k
        ):
            errors.append(
                f"MOLLICUTE_CDS_GT_TOTAL: {rel}@{path or '<root>'} "
                f"n_distinct_mollicute_cds_kmers={cds_k} > n_distinct_mollicute_kmers={tot_k}"
            )

        for kk, vv in obj.items():
            if isinstance(vv, (dict, list)):
                _scan_spearman_and_fastq_hygiene(
                    vv,
                    rel,
                    errors,
                    enforce_fastq_hygiene=enforce_fastq_hygiene,
                    path=f"{path}.{kk}" if path else str(kk),
                )
    elif isinstance(obj, list):
        for ii, vv in enumerate(obj):
            if isinstance(vv, (dict, list)):
                _scan_spearman_and_fastq_hygiene(
                    vv,
                    rel,
                    errors,
                    enforce_fastq_hygiene=enforce_fastq_hygiene,
                    path=f"{path}[{ii}]",
                )


def _audit_phase6_output_contracts(
    fp: Path,
    data: dict[str, Any],
    rel: str,
    errors: list[str],
    contracts_checked: dict[str, int],
    citations_lock: dict[str, Any] | None = None,
) -> None:
    """Rule 10 output contracts on work/phase6_post_v20..phase8_post_v22/outputs/*.json:
    1. Every interval record with `offtarget_status_v059` must include numeric `gc_pct` & `tm_phys_pops_c` (replacement parity).
    2. Measured AlphaGenome splicing parity count must match actual non-UNMEASURED/non-NO_PROXIMAL rows.
    3. Wave 2+ checkpoint outputs (cp4_* through cp9_*) and all phase7/phase8 outputs must include canonical `contradictions_and_exclusions`.
    4. Phase 8+ outputs enforce verbatim `citations_verified` PMID/DOI title parity against `schemas/verified_citations_lock.json`.
    """
    phase_name = fp.parent.parent.name
    is_p12 = bool(re.match(r"^phase(?:1[2-9]|[2-9]\d)_", phase_name))
    is_p11 = bool(re.match(r"^phase(?:1[1-9]|[2-9]\d)_", phase_name))
    is_p10 = bool(re.match(r"^phase[1-9]\d_", phase_name))
    is_p10_w3b_plus = is_p11 or (is_p10 and bool(re.match(r"^cp(?:3b|[4-9])_", fp.name.lower())))
    is_p9 = bool(re.match(r"^phase(?:9|[1-9]\d)_", phase_name))
    is_p8 = bool(re.match(r"^phase(?:[89]|[1-9]\d)_", phase_name))
    is_p7 = phase_name == "phase7_post_v21" or is_p8
    if phase_name != "phase6_post_v20" and not is_p7:
        return

    # 1. Interval biophysical completeness & censored-zero 1mm guard (catches surgical replacement records skipping GC/Tm or max_mm=0 reporting 0 instead of null)
    for key, val in data.items():
        if isinstance(val, list) and val and isinstance(val[0], dict) and "interval_id" in val[0] and (
            "offtarget_status_v059" in val[0] or "offtarget_status_v060" in val[0]
        ):
            missing_bio = [
                str(r.get("interval_id"))
                for r in val
                if not isinstance(r.get("gc_pct"), (int, float)) or not isinstance(r.get("tm_phys_pops_c"), (int, float))
            ]
            if missing_bio:
                errors.append(f"INTERVAL_MISSING_BIOPHYSICS: {rel}@{key} missing gc_pct/tm_phys_pops_c on {len(missing_bio)} row(s): {missing_bio[:3]}")
            censored_zero = [
                str(r.get("interval_id"))
                for r in val
                if r.get("gggenome_max_mm_queried") == 0
                and isinstance(r.get("premRNA_1mm_sense_genes"), (int, float))
                and not isinstance(r.get("premRNA_1mm_sense_genes"), bool)
                and int(r["premRNA_1mm_sense_genes"]) == 0
            ]
            if censored_zero:
                errors.append(
                    f"CENSORED_1MM_ZERO_LEAK: {rel}@{key} emitted premRNA_1mm_sense_genes=0 despite gggenome_max_mm_queried=0 on {len(censored_zero)} row(s): {censored_zero[:3]} (emit null + censored flag)"
                )

    is_w2_plus = is_p7 or bool(re.match(r"^cp[4-9]", fp.name.lower()))
    is_w3_plus = is_p7 or bool(re.match(r"^cp[5-9]", fp.name.lower()))
    is_w4_plus = is_p7 or bool(re.match(r"^cp[6-9]", fp.name.lower()))

    # 3. Adversarial ledger enforcement (mandatory on Wave 2+ & canonical 5-key build_adversarial_ledger schema on phase7)
    adv = data.get("contradictions_and_exclusions")
    has_adv = isinstance(adv, dict) and any(bool(v) for v in adv.values())
    canonical_adv_keys = {
        "adjusted_nulls",
        "opposite_or_companion_arms",
        "unmeasured_denominators",
        "status_downgrades",
        "confounding_notes",
    }
    if has_adv:
        if is_p7 and set(adv.keys()) != canonical_adv_keys:
            errors.append(
                f"NON_CANONICAL_ADVERSARIAL_LEDGER: {rel} keys={sorted(adv.keys())} (phase7 outputs must use build_adversarial_ledger canonical keys)"
            )
        else:
            contracts_checked["adversarial_ledgers"] += 1
        if is_p10 and fp.name.lower().startswith("cp"):
            empty_req = [bk for bk in ("adjusted_nulls", "opposite_or_companion_arms") if not adv.get(bk)]
            if empty_req:
                errors.append(
                    f"EMPTY_ADVERSARIAL_BUCKET: {rel}@contradictions_and_exclusions has empty required bucket(s) {empty_req} "
                    f"(Phase 10+ empirical checkpoint outputs must populate both adjusted_nulls and opposite_or_companion_arms)"
                )
    elif is_w2_plus:
        errors.append(f"MISSING_ADVERSARIAL_LEDGER: {rel} (Wave 2+ outputs must emit non-empty top-level contradictions_and_exclusions)")

    # 4. Wave 2+ literal p==0.0 / q_bh==0.0 rounded-underflow guard (excludes synthetic self-test & permutation blocks)
    #    Phase 7 also enforces wide *_fdr / *_padj / *_q_* zero-underflow AND sibling BH-FDR >= p monotonicity!
    if is_w2_plus:
        p_key_re = re.compile(
            r"^(?:p_value|f_pvalue|p_mwu|p_welch|p_wilcoxon|p_paired_t|p_als|p_lrt|lrt_p|wald_p|"
            r"q_bh.*|.*_(?:p_te|p_als|lrt_p|wald_p|welch_p|mwu_p|fisher_p|q_bh|raw_l2fc_q))$"
        )
        p7_fdr_re = re.compile(
            r"^(?:fdr|padj|q_value|fdr_bh.*|.*(?:_bh_fdr|_fdr|_padj|_p_adj|_q_s11|_q_port|_q_bh))$"
        )
        p10_zero_p_re = re.compile(
            r"^(?:p_kruskal|p_fisher|p_spearman|p_pearson|p_gc|q_gc|p_nb|p_val|"
            r".*_(?:p_kruskal|p_fisher|p_spearman|p_pearson|p_gc|q_gc|p_nb|p_val|p_value))$",
            re.I,
        )
        p10_stat_siblings = {"rho", "r", "tau", "stat", "t", "z", "beta", "log2_fc", "or", "hr"}
        bool_join_col_re = re.compile(
            r"(?:^|_)(?:detected|matched|found|present|populated|joined|overlap|in_proteome|in_dataset|in_cohort|in_panel)(?:_|$)",
            re.I,
        )
        bool_join_exempt_suffixes = ("_expected_all_false", "_sentinel", "_negative_control")
        sent_key_re = re.compile(
            r"(?:^|_)(?:log2|l2fc|fold|ratio|beta|enrichment|vif|lod|cmax|ic50|ec50|auc|t_half)(?:_|$)"
            if is_p9
            else r"(?:^|_)(?:log2|l2fc|fold|ratio|beta|enrichment)(?:_|$)",
            re.I,
        )
        hardcoded_rank_re = re.compile(r"\bEALS-\d+[^\"'\n]{0,20}#\d+")
        prose_none_stat_re = re.compile(r"(?<![A-Za-z0-9_])(?:p|q|fdr|padj|beta|or|hr|rr|rho|drr|l2fc)\s*=\s*None\b", re.I)
        wide_prose_none_re = re.compile(r"(?<![A-Za-z0-9_])([A-Za-z][A-Za-z0-9_]{0,24})\s*=\s*None\b|\(None\)")
        wide_prose_none_exempt_p10 = frozenset({"PMC", "PMCID", "dG"})
        wide_prose_none_exempt_p11 = frozenset({"PMC", "PMCID"})
        small_reg_col_re = re.compile(r"^(?:beta|p_value|beta_.*|p_.*|.*_beta|.*_p)$", re.I)
        py_repr_re = re.compile(r"^\s*(?:\{\s*'[A-Za-z0-9_]+'\s*:|\[\s*\{\s*'[A-Za-z0-9_]+'\s*:)")
        double_eq_stat_re = re.compile(r"(?<![A-Za-z0-9_])(?:p|q|fdr|padj|beta|or|hr|rr|rho|drr)==-?\d", re.I)
        raw_html_tag_re = re.compile(r"</?(?:i|b|sup|sub|em|strong|p|br)\b[^>]*>", re.I)
        ctgov_md_esc_re = re.compile(r"\\[<>&]")
        is_p8_w4_plus = (phase_name != "phase8_post_v22" and is_p8) or (
            phase_name == "phase8_post_v22" and not fp.name.startswith(("wave0_", "cp1_"))
        )
        is_p29_local = bool(re.match(r"^phase(?:29|[3-9]\d)[a-z]?_", phase_name))
        is_p30_or_w6b = bool(re.match(r"^phase[3-9]\d[a-z]?_", phase_name)) or (
            is_p29_local and not fp.name.lower().startswith(("cp0_", "w0_", "w1_", "cp1_", "w2_", "cp2_", "w3", "cp3", "w4_", "cp4_", "w5_", "cp5_", "w6a_", "cp6a_"))
        )
        is_w4 = is_w4_plus

        def _check_table_all_null(rows: list[dict[str, Any]], tpath: str, *, require_uniform_frac: float = 0.0) -> None:
            if not is_p7:
                return
            min_rows = 5 if is_p30_or_w6b else (8 if is_p8 else 20)
            _check_table_all_null_rows(
                rows, rel, tpath, errors,
                min_rows=min_rows,
                small_reg_min=4 if is_p9 else None,
                check_bool_join=is_p10,
                require_uniform_frac=require_uniform_frac,
            )

        def _check_str_hygiene(val: str, spath: str) -> None:
            if not is_p7:
                return
            if any(ent in val for ent in ("&lt;", "&gt;", "&amp;", "&quot;")):
                errors.append(
                    f"HTML_ENTITY_LEAK: {rel}@{spath}={val[:80]!r} (unescape HTML entities via html.unescape before persisting)"
                )
            if py_repr_re.search(val) or "\u2a09" in val:
                errors.append(
                    f"RAW_PYTHON_REPR_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(extract structured dict fields or normalize raw Unicode operators like U+2A09 before persisting)"
                )
            if is_p8 and double_eq_stat_re.search(val):
                errors.append(
                    f"DOUBLE_EQUALS_FORMAT_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(strip leading '=' before formatting 'p=' / 'q=' / 'beta=' strings)"
                )
            if is_p8 and raw_html_tag_re.search(val):
                errors.append(
                    f"RAW_HTML_TAG_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(strip inline HTML tags via carbon_als.public_apis._clean_api_text before persisting)"
                )
            if is_p8_w4_plus and ctgov_md_esc_re.search(val):
                errors.append(
                    f"ESCAPED_CTGOV_MARKDOWN_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(sanitize raw CT.gov '\\<' / '\\>' / '\\&' escapes via carbon_als.public_apis.sanitize_ctgov_results)"
                )
            if is_p9 and hardcoded_rank_re.search(val):
                errors.append(
                    f"HARDCODED_PORTFOLIO_RANK_IN_WORK_JSON: {rel}@{spath}={val[:80]!r} "
                    f"(never hardcode portfolio rank '#N' beside EALS IDs; use stable IDs/symbols or interpolate dynamically)"
                )
            if is_p9 and "\u00a0" in val:
                errors.append(
                    f"NBSP_UNICODE_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(normalize U+00A0 non-breaking spaces to regular ASCII spaces before persisting)"
                )
            is_p16_str = bool(re.match(r"^phase(?:1[6-9]|[2-9]\d)_", phase_name))
            if is_p16_str and not any(tok in spath.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                if re.search(r"(?:\bNone\s*(?:->|\u2192|%)|(?:->|\u2192)\s*None\b|\(\s*None\s*\))", val):
                    errors.append(
                        f"PROSE_NONE_INTERPOLATION_LEAK: {rel}@{spath}={val[:80]!r} "
                        f"(never interpolate None into arrow/percent/parenthetical prose; verify dict keys & fail loud)"
                    )
                _m_rep0 = re.search(
                    r"\b(?i:reproduc\w*|replicat\w*|confirm\w*)\b"
                    r"(?:[^.;]|(?:\b(?i:Fig|Figs|Suppl|Ext|Eq|No|al|vs|Ref)\.)|\.(?!\s+[A-Z])){0,110}"
                    r"\(\s*0\s*/\s*[1-9]\d*\b",
                    val,
                )
                if _m_rep0:
                    _pre_rep0 = val[max(0, _m_rep0.start() - 25):_m_rep0.start()].lower()
                    if not re.search(r"\b(?:not|no|never|fail\w*\s+to|cannot|unable\s+to)\s*$", _pre_rep0):
                        errors.append(
                            f"REPRODUCES_ZERO_FRACTION_CONTRADICTION: {rel}@{spath}={val[_m_rep0.start():_m_rep0.end()+20]!r} "
                            f"(prose claims reproduction/replication alongside a 0/N fraction)"
                        )
                if not any(tok in spath.lower() for tok in ("citations_verified", "primary_source_anchor", "title")):
                    _m_tinv = re.search(
                        r"\b(?:spans?|ranges?\s+from|from)\s+(\d{1,2}):(\d{2})\s+(?:to|-|\u2013)\s+(\d{1,2}):(\d{2})\b(?!\s*(?:am|pm)\b)",
                        val,
                        re.I,
                    )
                    if _m_tinv:
                        _m1 = int(_m_tinv.group(1)) * 60 + int(_m_tinv.group(2))
                        _m2 = int(_m_tinv.group(3)) * 60 + int(_m_tinv.group(4))
                        if _m1 > _m2:
                            errors.append(
                                f"LEXICOGRAPHIC_TIME_RANGE_INVERSION: {rel}@{spath} reports inverted duration range "
                                f"{_m_tinv.group(0)!r} (sort HH:MM durations numerically by total minutes, never lexicographically)"
                            )
                    _m_afold = re.search(r"~\s*\d+(?:\.\d+)?(?:\s*(?:-|\u2013|to)\s*\d+(?:\.\d+)?)?\s*x\b", val, re.I)
                    if _m_afold:
                        errors.append(
                            f"APPROXIMATE_FOLD_RANGE_IN_PROSE: {rel}@{spath} hardcodes approximate fold multiplier "
                            f"{_m_afold.group(0)!r} (compute exact ratio dynamically from leaf tables)"
                        )
            is_p25_str = bool(re.match(r"^phase(?:2[5-9]|[3-9]\d)[a-z]?_", phase_name))
            if is_p25_str and not any(tok in spath.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                _m_pseudo = re.search(r"\b[A-Z][A-Z0-9_]{69,}\b", val)
                if _m_pseudo:
                    errors.append(
                        f"OVERLONG_PSEUDO_ENUM_IN_WORK_JSON: {rel}@{spath} contains {len(_m_pseudo.group(0))}-char "
                        f"screaming-snake-case pseudo-enum {_m_pseudo.group(0)[:50]!r}... (use a concise governed enum + plain-English rationale)"
                    )
            if is_p9 and prose_none_stat_re.search(val):
                errors.append(
                    f"PROSE_NONE_INTERPOLATION_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(never interpolate None into 'p='/'beta='/'DRR=' prose; verify upstream extraction & fail loud)"
                )
            elif is_p10:
                wm = wide_prose_none_re.search(val)
                if wm is not None:
                    ident = wm.group(1)
                    exempt_set = wide_prose_none_exempt_p11 if is_p11 else wide_prose_none_exempt_p10
                    if ident is None or ident not in exempt_set:
                        errors.append(
                            f"PROSE_NONE_INTERPOLATION_LEAK: {rel}@{spath}={val[:80]!r} "
                            f"(never interpolate None into '{wm.group(0)}' prose; emit structured null or verify upstream extraction)"
                        )

        def _walk_numeric_hygiene(obj: Any, path: str = "") -> None:
            if isinstance(obj, dict):
                if is_p9 and not any(tok in path for tok in ("self_check", "self_test", "synthetic")):
                    # Catch U+00A0 NBSP leaks inside dictionary keys (e.g. Excel row headers like 'Triton\xa0X-100')
                    for k_raw in obj.keys():
                        if isinstance(k_raw, str) and "\u00a0" in k_raw:
                            errors.append(
                                f"NBSP_UNICODE_LEAK: {rel}@{path}.{k_raw!r} "
                                f"(normalize U+00A0 non-breaking spaces in dict keys before persisting)"
                            )
                    # Catch concordance gates claiming passed=True when p >= 0.05 or same_sign_pct <= 50%
                    conc_gate_keys = [
                        gk for gk, gv in obj.items()
                        if isinstance(gv, bool) and gv is True and "concordance" in str(gk).lower()
                        and any(tok in str(gk).lower() for tok in ("pass", "gate", "concordant"))
                    ]
                    if conc_gate_keys:
                        p_candidates = [
                            (pk, obj[pk]) for pk in obj
                            if str(pk).lower() in ("ponpc_degs_spearman_p", "spearman_p", "concordance_p", "p_value")
                            and (obj[pk] is None or (isinstance(obj[pk], (int, float)) and not isinstance(obj[pk], bool)))
                        ]
                        ss_candidates = [
                            (sk, obj[sk]) for sk in obj
                            if "same_sign" in str(sk).lower()
                            and (obj[sk] is None or (isinstance(obj[sk], (int, float)) and not isinstance(obj[sk], bool)))
                        ]
                        bad_p = [(pk, pv) for pk, pv in p_candidates if pv is None or float(pv) >= 0.05]
                        bad_ss = [(sk, sv) for sk, sv in ss_candidates if sv is None or float(sv) <= 50.0]
                        if bad_p or bad_ss:
                            errors.append(
                                f"CONCORDANCE_GATE_POLARITY_BUG: {rel}@{path}: {conc_gate_keys[0]}=True "
                                f"despite bad_p={bad_p} / bad_same_sign={bad_ss} (require p < 0.05 AND same_sign_pct > 50%)"
                            )
                    # Catch non-basic neutral molecules mistakenly scored with basic pka_base in medchem output
                    nb_warn = obj.get("non_basic_pka_warning")
                    if isinstance(nb_warn, str) and nb_warn.strip():
                        errors.append(
                            f"NON_BASIC_PKA_BASE_MISMATCH: {rel}@{path}: {nb_warn}"
                        )
                if is_p7:
                    min_tbl_n = 4 if is_p9 else (8 if is_p8 else 20)
                    if is_p30_or_w6b:
                        dict_rows = [v for v in obj.values() if isinstance(v, dict)]
                        if len(dict_rows) >= min_tbl_n:
                            _check_table_all_null(dict_rows, path, require_uniform_frac=0.8 if len(dict_rows) < len(obj) else 0.0)
                    elif len(obj) >= min_tbl_n and all(isinstance(v, dict) for v in obj.values()):
                        _check_table_all_null(list(obj.values()), path)
                    # Hard VIF >= 5.0 refusal invariant + separated zero-variance p_welch==1.0 guard (CP-4 Rule 10)
                    if not any(tok in path for tok in ("self_check", "self_test", "synthetic")):
                        mv_v = obj.get("max_vif")
                        if (
                            "status" in obj
                            and isinstance(mv_v, (int, float))
                            and not isinstance(mv_v, bool)
                            and float(mv_v) >= 5.0
                            and (obj.get("status") != "BLOCKED_HIGH_VIF" or obj.get("beta") is not None or obj.get("p_value") is not None)
                        ):
                            errors.append(
                                f"VIF_GE_5_UNBLOCKED: {rel}@{path} has max_vif={mv_v} >= 5.0 without status=BLOCKED_HIGH_VIF and null beta/p_value"
                            )
                        pw_v, dm_v = obj.get("p_welch"), obj.get("diff_mean")
                        if (
                            isinstance(pw_v, (int, float))
                            and not isinstance(pw_v, bool)
                            and float(pw_v) == 1.0
                            and isinstance(dm_v, (int, float))
                            and not isinstance(dm_v, bool)
                            and abs(float(dm_v)) > 1e-9
                        ):
                            errors.append(
                                f"SEPARATED_ZERO_VAR_PWELCH_ONE: {rel}@{path} emitted p_welch=1.0 on nonzero diff_mean={dm_v} (emit null on zero-variance separation)"
                            )
                for k, v in obj.items():
                    nxt = f"{path}.{k}" if path else str(k)
                    if any(tok in nxt for tok in ("self_check", "self_test", "synthetic", "shift_null", "perm")):
                        continue
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        fv = float(v)
                        if is_p7 and isinstance(v, float) and fv == 0.0 and math.copysign(1.0, fv) < 0:
                            errors.append(f"NEGATIVE_ZERO_FLOAT: {rel}@{nxt}=-0.0 (normalize -0.0 -> 0.0 before writing JSON)")
                        if fv == 0.0 and (p_key_re.match(str(k)) or (is_p7 and p7_fdr_re.match(str(k)))):
                            errors.append(f"ROUNDED_P_ZERO_UNDERFLOW: {rel}@{nxt}=0.0 (format small p/q in scientific notation; never round to 0.0)")
                        elif is_p10 and fv == 0.0 and (
                            p10_zero_p_re.match(str(k))
                            or (str(k) == "p" and any(sk in obj for sk in p10_stat_siblings))
                        ):
                            errors.append(f"EXACT_ZERO_PVAL_FIELD: {rel}@{nxt}=0.0 (skip self-pairs and guard underflows with null + flag; never emit p=0.0)")
                        if is_w4 and sent_key_re.search(str(k)) and abs(fv) in (99.0, 999.0, 9999.0):
                            errors.append(f"NUMERIC_SENTINEL_LEAK: {rel}@{nxt}={v} (use null + explicit boolean flag instead of numeric sentinel)")
                        if is_p10 and "vif" in str(k).lower() and abs(fv) >= 1e5:
                            errors.append(f"LARGE_NUMERIC_VIF_SENTINEL: {rel}@{nxt}={v} (emit null + vif_infinite_flag instead of >=1e5 numeric sentinel)")
                    elif isinstance(v, str) and is_p7:
                        _check_str_hygiene(v, nxt)
                    elif isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, nxt)
            elif isinstance(obj, list):
                min_tbl_n = 4 if is_p9 else (8 if is_p8 else 20)
                if is_p7 and len(obj) >= min_tbl_n and all(isinstance(v, dict) for v in obj):
                    _check_table_all_null(obj, path)
                for i, v in enumerate(obj):
                    if isinstance(v, str) and is_p7:
                        _check_str_hygiene(v, f"{path}[{i}]")
                    elif isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, f"{path}[{i}]")

        _walk_numeric_hygiene(data)

        # 4b. Phase 8+ scientific integrity gates:
        #     (a) CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P (zero-censored BH-q mislabeled as p_value=1.0),
        #     (b) UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT (CONTRAINDICATED/FALSIFIED/SUPERIOR_OVER paired with UNPROVEN_UNTESTED).
        if is_p8:
            # Collect all nested dicts having neg_log10_p + p_value to detect >=50% zero-censored raw-p emission
            nlp_p_groups: dict[str, list[tuple[float, float]]] = {}

            def _audit_p8_deep(o: Any, pth: str = "") -> None:
                if isinstance(o, dict):
                    # (a) Track neg_log10_p + p_value sibling groups (e.g. stages.MOD_vs_SEV across proteins)
                    if "neg_log10_p" in o and "p_value" in o:
                        nv, pv = o.get("neg_log10_p"), o.get("p_value")
                        if isinstance(nv, (int, float)) and isinstance(pv, (int, float)) and not isinstance(nv, bool):
                            stage_k = pth.rsplit(".", 1)[-1] if "." in pth else pth
                            nlp_p_groups.setdefault(stage_k, []).append((float(nv), float(pv)))
                    for kk, vv in o.items():
                        _audit_p8_deep(vv, f"{pth}.{kk}" if pth else str(kk))
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        _audit_p8_deep(vv, f"{pth}[{ii}]")

            _audit_p8_deep(data)
            for st_k, pairs in nlp_p_groups.items():
                n_zero_p1 = sum(1 for nv, pv in pairs if nv == 0.0 and pv == 1.0)
                if len(pairs) >= 2 and n_zero_p1 >= 2 and (n_zero_p1 / len(pairs)) >= 0.5:
                    errors.append(
                        f"CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P: {rel}@*.{st_k} emitted {n_zero_p1}/{len(pairs)} "
                        f"neg_log10_p=0.0 rows as raw p_value=1.0 (verify whether column is BH-adjusted -log10(q) and rename cleanly)"
                    )

            # (c) Epistemic Asymmetry contradiction guard across status_digest and *_summary verdict fields
            verdict_fields: list[tuple[str, str]] = []
            sd_p8 = data.get("status_digest")
            if isinstance(sd_p8, dict):
                for dk, dv in sd_p8.items():
                    if isinstance(dv, str):
                        verdict_fields.append((f"status_digest.{dk}", dv))
            for top_k, top_v in data.items():
                if isinstance(top_v, dict) and ("summary" in top_k.lower() or "verdict" in top_k.lower()):
                    for sk, sv in top_v.items():
                        if isinstance(sv, str) and any(t in sk.lower() for t in ("verdict", "epistemic", "decision", "classification")):
                            verdict_fields.append((f"{top_k}.{sk}", sv))
            has_unproven = any(
                any(u in val.upper() for u in ("UNPROVEN_UNTESTED", "KEEP_EXPLORATORY_UNPROVEN"))
                for _, val in verdict_fields
            )
            if has_unproven:
                bad_pol_re = re.compile(r"(?:MONOTHERAPY_CONTRAINDICATED|FALSIFIED_CLINICAL|FALSIFIED_PK_SAFETY|SUPERIOR_OVER)")
                for fk, fval in verdict_fields:
                    if bad_pol_re.search(fval.upper()):
                        errors.append(
                            f"UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT: {rel}@{fk}={fval!r} emits strong falsification/superiority "
                            f"token alongside UNPROVEN_UNTESTED / KEEP_EXPLORATORY_UNPROVEN"
                        )

    # 5. Wave 3+ & all phase7 hybrid structural guards: study_design_context, dual calibration_gate, status_digest + sanity_checks
    if is_w3_plus:
        sdc = data.get("study_design_context")
        req_sdc = ("source_coverage", "cohort_arm_reconciliation", "preanalytical_and_demographic_asymmetries", "published_benchmark_target")
        sdc_ok = isinstance(sdc, dict) and all(bool(sdc.get(k)) for k in req_sdc)
        if not sdc_ok:
            errors.append(f"MISSING_STUDY_DESIGN_CONTEXT: {rel} (Wave 3+ requires non-empty {list(req_sdc)})")

        cg = data.get("calibration_gate")
        cg_calibrated = (
            isinstance(cg, dict)
            and cg.get("synthetic_self_test_passed") is True
            and cg.get("published_benchmark_passed") is True
        )
        # Rule 3 (Canonical Compartment Positive-Control / Sensitivity-Ceiling Quarantine):
        # Allow honest published_benchmark_passed=False ONLY when synthetic_self_test_passed=True,
        # root published_benchmark_passed is not True, epistemic_verdict explicitly starts with
        # UNPROVEN_UNTESTED, and a concrete (>=30-char) discriminating upgrade specification is present.
        cg_upgrade = (
            (cg.get("discriminating_upgrade_if_uncalibrated") or cg.get("discriminating_upgrade") or "")
            if isinstance(cg, dict)
            else ""
        )
        cg_honest_ceiling = (
            isinstance(cg, dict)
            and cg.get("synthetic_self_test_passed") is True
            and cg.get("published_benchmark_passed") is False
            and data.get("published_benchmark_passed") is not True
            and isinstance(cg.get("epistemic_verdict"), str)
            and cg["epistemic_verdict"].strip().upper().startswith("UNPROVEN_UNTESTED")
            and isinstance(cg_upgrade, str)
            and len(cg_upgrade.strip()) >= 30
        )
        cg_ok = cg_calibrated or cg_honest_ceiling
        if not cg_ok:
            errors.append(
                f"MISSING_CALIBRATION_GATE: {rel} (Wave 3+ requires calibration_gate with "
                f"synthetic_self_test_passed=True and published_benchmark_passed=True, or an explicit "
                f"Rule-3 UNPROVEN_UNTESTED sensitivity-ceiling quarantine with published_benchmark_passed=False, "
                f"epistemic_verdict='UNPROVEN_UNTESTED*', and a >=30-char discriminating_upgrade_if_uncalibrated)"
            )
        elif is_p9 and isinstance(cg.get("published_benchmark_summary"), dict):
            leaked_syn = [
                str(k) for k in cg["published_benchmark_summary"]
                if "synthetic" in str(k).lower() or "self_test" in str(k).lower()
            ]
            if leaked_syn:
                cg_ok = False
                errors.append(
                    f"SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK: {rel}@calibration_gate.published_benchmark_summary "
                    f"contains synthetic/self_test key(s): {leaked_syn}"
                )

        sd = data.get("status_digest")
        sc = data.get("sanity_checks")
        scalar_n = sum(1 for v in sd.values() if isinstance(v, (int, float, str, bool)) and v != "") if isinstance(sd, dict) else 0
        sd_ok = scalar_n >= 3 and isinstance(sc, dict) and len(sc) >= 1
        if not sd_ok:
            errors.append(f"MISSING_STATUS_DIGEST: {rel} (Wave 3+ requires status_digest with >=3 non-null scalars and non-empty sanity_checks)")
        if sdc_ok and cg_ok and sd_ok:
            contracts_checked["wave3_hybrids"] += 1

    # 6. Wave 4+ & all phase7 provenance & digest hygiene: API-verified citations with primary IDs + jargon-free status_digest
    if is_w4_plus:
        cits = data.get("citations_verified")
        id_keys = ("pmid", "pmcid", "doi", "geo_accession", "url")
        cit_ok = (
            isinstance(cits, dict)
            and len(cits) >= 1
            and all(
                isinstance(v, dict) and bool(v.get("title")) and any(bool(v.get(ik)) for ik in id_keys)
                for v in cits.values()
            )
        )
        if not cit_ok:
            errors.append(f"MISSING_VERIFIED_CITATIONS: {rel} (Wave 4+ requires non-empty citations_verified dict with title + primary ID per entry)")
        cit_hygiene_ok = True
        if is_p7 and isinstance(cits, dict):
            html_ent_re = re.compile(r"&(?:lt|gt|amp|nbsp|quot);")
            for ck, cv in cits.items():
                if not isinstance(cv, dict):
                    continue
                t_str = str(cv.get("title") or "")
                j_str = str(cv.get("journal") or "")
                if html_ent_re.search(t_str) or html_ent_re.search(j_str):
                    cit_hygiene_ok = False
                    errors.append(f"CITATION_HTML_ENTITY_LEAK: {rel}@citations_verified.{ck} contains raw HTML entities (unescape via html.unescape)")
                if cv.get("pmid") and not j_str.strip():
                    cit_hygiene_ok = False
                    errors.append(f"CITATION_MISSING_JOURNAL: {rel}@citations_verified.{ck} PMID:{cv.get('pmid')} has empty/null journal")
                if is_p10 and cv.get("pmcid"):
                    pmc_s = str(cv.get("pmcid") or "").strip()
                    if pmc_s and not re.fullmatch(r"PMC\d+", pmc_s):
                        cit_hygiene_ok = False
                        errors.append(
                            f"MALFORMED_PMCID_FORMAT: {rel}@citations_verified.{ck} has invalid pmcid={pmc_s!r} "
                            f"(expected ^PMC\\d+$ from ./PubmedData/ArticleIdList/ArticleId, not ReferenceList numeric ID)"
                        )
                if is_p10 and cv.get("pmid"):
                    pd_str = str(cv.get("pubdate") or "").strip()
                    if ("pubdate" in cv and not pd_str) or (is_p10_w3b_plus and not pd_str):
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_MISSING_PUBDATE: {rel}@citations_verified.{ck} PMID:{cv.get('pmid')} has empty/null pubdate "
                            f"(populate via NCBI esummary into verified_citations_lock.json)"
                        )
                if is_p12 and (cv.get("pmid") or cv.get("pmcid")):
                    doi_p12 = str(cv.get("doi") or "").strip()
                    yr_p12 = cv.get("year")
                    yr_int = int(yr_p12) if isinstance(yr_p12, (int, float)) and not isinstance(yr_p12, bool) else 2026
                    if (not doi_p12) and (yr_int >= 2000) and (cv.get("doi_not_assigned") is not True):
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_MISSING_DOI: {rel}@citations_verified.{ck} has blank/null doi "
                            f"(backfill via verified_citations_lock.json['dois'] or carbon_als.public_apis.resolve_live_citations)"
                        )
                if is_p10 and (not cv.get("pmid")) and cv.get("doi"):
                    req_doi_fields = ("first_author", "year", "journal")
                    miss_doi_f = [
                        dfk for dfk in req_doi_fields
                        if ((dfk in cv and not str(cv.get(dfk) or "").strip()) or (is_p10_w3b_plus and not str(cv.get(dfk) or "").strip()))
                    ]
                    if miss_doi_f:
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_DOI_INCOMPLETE_METADATA: {rel}@citations_verified.{ck} DOI:{cv.get('doi')} missing {miss_doi_f}"
                        )
                if is_p8 and isinstance(citations_lock, dict):
                    pm_map = citations_lock.get("pmids") or {}
                    doi_ci = {dk.lower(): dv for dk, dv in (citations_lock.get("dois") or {}).items()}
                    pid_s = str(cv.get("pmid") or "").strip()
                    doi_s = str(cv.get("doi") or "").strip().lower()
                    def _title_matches_lock(obs: str, locked: str) -> bool:
                        obs_s, lock_s = obs.strip(), locked.strip()
                        if obs_s == lock_s:
                            return True
                        return len(lock_s) >= 155 and len(obs_s) > len(lock_s) and obs_s.startswith(lock_s)
                    if pid_s and pid_s in pm_map and not _title_matches_lock(t_str, str(pm_map[pid_s].get("title") or "")):
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_TITLE_LOCK_MISMATCH: {rel}@citations_verified.{ck} PMID:{pid_s} title differs from verified_citations_lock.json (use load_locked_citations)"
                        )
                    elif (not pid_s) and doi_s and doi_s in doi_ci and not _title_matches_lock(t_str, str(doi_ci[doi_s].get("title") or "")):
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_TITLE_LOCK_MISMATCH: {rel}@citations_verified.{ck} DOI:{doi_s} title differs from verified_citations_lock.json (use load_locked_citations)"
                        )
        # Full-JSON regex citation-lock check on Phase 8+ outputs (catches memory-typed PMID:/NCT tokens in prose/tables!)
        if is_p8 and isinstance(citations_lock, dict):
            pm_map_all = citations_lock.get("pmids") or {}
            nct_map_all = citations_lock.get("ncts") or {}
            blob_all = json.dumps(data, ensure_ascii=False)
            found_pmids = sorted(set(re.findall(r"\bPMID:\s*(\d{7,9})\b", blob_all)))
            unlocked_p = [p for p in found_pmids if p not in pm_map_all]
            unlocked_n = sorted({n for n in re.findall(r"\b(NCT\d{8})\b", blob_all) if n not in nct_map_all and not n.startswith("NCT0000")})
            if unlocked_p or unlocked_n:
                cit_hygiene_ok = False
                errors.append(
                    f"UNLOCKED_CITATION_IN_JSON: {rel} contains unlocked citation token(s) outside verified_citations_lock.json "
                    f"(pmids={unlocked_p[:5]}, ncts={unlocked_n[:5]})"
                )
            # Phase 9+ Retracted-Citation Guard: if a cited PMID is flagged retracted=True in lock, require its retraction notice PMID too!
            if is_p9:
                locked_cits_pmids = {
                    str(v.get("pmid")).strip()
                    for v in (cits.values() if isinstance(cits, dict) else [])
                    if isinstance(v, dict) and v.get("pmid")
                }
                all_seen_pmids = set(found_pmids) | locked_cits_pmids
                for pid_r in sorted(all_seen_pmids):
                    pm_rec = pm_map_all.get(pid_r)
                    if isinstance(pm_rec, dict) and pm_rec.get("retracted") is True:
                        notice_p = str(pm_rec.get("retraction_notice_pmid") or "").strip()
                        if not notice_p or notice_p not in all_seen_pmids:
                            cit_hygiene_ok = False
                            errors.append(
                                f"RETRACTED_CITATION_UNFLAGGED: {rel} cites retracted PMID:{pid_r} without locking its "
                                f"retraction notice PMID:{notice_p or '?'} (never gate primary triage on retracted metrics)"
                            )
            # Phase 10+ Wave-0 Retrospective Guards:
            # (a) ERRATUM_PMID_UNLOCKED: every linked PubMed ErratumIn notice reported in pmids_with_errata / erratum_in_pmids
            #     must also be verified & locked in schemas/verified_citations_lock.json.
            # (b) PROGRAM_LABEL_MISMATCH_UNRESOLVED: zero unresolved program_label_concordant=False or n_program_label_mismatches > 0.
            if is_p10:
                def _audit_p10_wave0_guards(o: Any, pth: str = "") -> None:
                    nonlocal cit_hygiene_ok
                    if any(tok in pth for tok in ("self_check", "self_test", "synthetic")):
                        return
                    if isinstance(o, dict):
                        if o.get("program_label_concordant") is False:
                            errors.append(
                                f"PROGRAM_LABEL_MISMATCH_UNRESOLVED: {rel}@{pth} emitted program_label_concordant=False "
                                f"(nct={o.get('nct_id')!r}, program={o.get('program')!r})"
                            )
                        n_mm = o.get("n_program_label_mismatches")
                        if isinstance(n_mm, int) and not isinstance(n_mm, bool) and n_mm > 0:
                            errors.append(
                                f"PROGRAM_LABEL_MISMATCH_UNRESOLVED: {rel}@{pth}.n_program_label_mismatches={n_mm} (>0)"
                            )
                        pwe = o.get("pmids_with_errata")
                        if isinstance(pwe, dict):
                            for src_pid, err_list in pwe.items():
                                if isinstance(err_list, list):
                                    for ep in err_list:
                                        ep_s = re.sub(r"^PMID[:\s]*", "", str(ep or "").strip(), flags=re.I)
                                        if ep_s.isdigit() and ep_s not in pm_map_all:
                                            cit_hygiene_ok = False
                                            errors.append(
                                                f"ERRATUM_PMID_UNLOCKED: {rel}@{pth}.pmids_with_errata[{src_pid!r}] "
                                                f"lists erratum PMID {ep_s} absent from verified_citations_lock.json"
                                            )
                        eim = o.get("erratum_in_pmids")
                        if isinstance(eim, list):
                            for ep in eim:
                                ep_s = re.sub(r"^PMID[:\s]*", "", str(ep or "").strip(), flags=re.I)
                                if ep_s.isdigit() and ep_s not in pm_map_all:
                                    cit_hygiene_ok = False
                                    errors.append(
                                        f"ERRATUM_PMID_UNLOCKED: {rel}@{pth}.erratum_in_pmids lists erratum PMID {ep_s} "
                                        f"absent from verified_citations_lock.json"
                                    )
                        for kk, vv in o.items():
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave0_guards(vv, f"{pth}.{kk}" if pth else str(kk))
                    elif isinstance(o, list):
                        for ii, vv in enumerate(o):
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave0_guards(vv, f"{pth}[{ii}]")

                _audit_p10_wave0_guards(data)

                # Phase 10+ Wave-2 Retrospective Guards:
                # (a) COJO_CONDITIONAL_SE_SHRINKAGE: conditioning on correlated anchors must inflate/preserve se_fe (>= uncond - 1e-5).
                # (b) ALPHAGENOME_CLAMPED_ZERO_MISSING_SIGNED_RANGE: worst_canonical_rel_pct == 0.0 must emit signed tile range [min, max].
                # (c) XML_ABSTRACT_STUB_CLAIMED_FULLTEXT: ABSTRACT_STUB_XML must not be claimed as full-text without acknowledging abstract/stub.
                # (d) STATUS_DIGEST_WORKFLOW_TOKEN_LEAK: ban CP-[0-5], Pass-2, cold-audit, v1.1/v2 remediation, non-trial Wave 0-4 in status_digest.summary.
                sd_sum_p10 = str((data.get("status_digest") or {}).get("summary") or "") if isinstance(data.get("status_digest"), dict) else ""
                wf_tok_re = re.compile(r"\b(?:CP-[0-5]|Pass[- ]?2|cold[- ]?audit|v1\.1|v2\s+remediat|(?<!HEALEY\s)Wave\s*[0-4])\b", re.I)
                if sd_sum_p10 and wf_tok_re.search(sd_sum_p10):
                    errors.append(
                        f"STATUS_DIGEST_WORKFLOW_TOKEN_LEAK: {rel}@status_digest.summary contains execution-plan workflow token "
                        f"({wf_tok_re.search(sd_sum_p10).group(0)!r})"
                    )
                p12_gate_re = re.compile(r"\b(?:Gate[- ]?0|Gate[- ]?C[0-9])\b", re.I)
                if is_p12 and sd_sum_p10 and p12_gate_re.search(sd_sum_p10):
                    errors.append(
                        f"STATUS_DIGEST_WORKFLOW_TOKEN_LEAK: {rel}@status_digest.summary contains internal gate token "
                        f"({p12_gate_re.search(sd_sum_p10).group(0)!r})"
                    )

                def _audit_p10_wave2_guards(o: Any, pth: str = "") -> None:
                    if isinstance(o, dict):
                        # (a) COJO conditional SE shrinkage detector
                        u_blk = o.get("ld_adjusted_ivw_unconditioned")
                        if isinstance(u_blk, dict) and isinstance(u_blk.get("se_fe"), (int, float)) and not isinstance(u_blk.get("se_fe"), bool):
                            u_se = float(u_blk["se_fe"])
                            for ck, cv in o.items():
                                if str(ck).startswith("ld_adjusted_ivw_cond_") and isinstance(cv, dict):
                                    c_se = cv.get("se_fe")
                                    if isinstance(c_se, (int, float)) and not isinstance(c_se, bool) and float(c_se) < u_se - 1e-5:
                                        errors.append(
                                            f"COJO_CONDITIONAL_SE_SHRINKAGE: {rel}@{pth}.{ck}.se_fe={c_se} < "
                                            f"unconditioned se_fe={u_se} (use carbon_als.io_guards.cojo_condition_summary_stats)"
                                        )
                        # (b) AlphaGenome clamped 0.0% drop missing signed tile bounds
                        for wkey in ("worst_canonical_rel_pct", "wt_alphagenome_worst_rel_pct"):
                            wv = o.get(wkey)
                            if isinstance(wv, (int, float)) and not isinstance(wv, bool) and float(wv) == 0.0:
                                sr = o.get("tile_signed_rel_pct_range") or o.get("wt_alphagenome_signed_range_pct")
                                if not (isinstance(sr, list) and len(sr) == 2):
                                    errors.append(
                                        f"ALPHAGENOME_CLAMPED_ZERO_MISSING_SIGNED_RANGE: {rel}@{pth}.{wkey}=0.0 "
                                        f"omits sibling signed tile range (tile_signed_rel_pct_range / wt_alphagenome_signed_range_pct)"
                                    )
                        # (c) Abstract XML stub claimed as full-text without acknowledgment
                        if o.get("xml_scope") == "ABSTRACT_STUB_XML":
                            claimed_ft = o.get("claimed_fulltext") is True or (
                                "fulltext" in pth.lower() and "correction" not in pth.lower() and "stub" not in pth.lower()
                            )
                            digest_misclaims = bool(
                                sd_sum_p10
                                and re.search(r"full[- ]?text", sd_sum_p10, re.I)
                                and not re.search(r"abstract[- ]?(?:stub|only)", sd_sum_p10, re.I)
                            )
                            if claimed_ft or digest_misclaims:
                                errors.append(
                                    f"XML_ABSTRACT_STUB_CLAIMED_FULLTEXT: {rel}@{pth} is ABSTRACT_STUB_XML "
                                    f"({o.get('file')!r}, {o.get('file_bytes') or o.get('bytes')} B) but claimed as full-text without stub/abstract acknowledgment"
                                )
                        for kk, vv in o.items():
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave2_guards(vv, f"{pth}.{kk}" if pth else str(kk))
                    elif isinstance(o, list):
                        for ii, vv in enumerate(o):
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave2_guards(vv, f"{pth}[{ii}]")

                _audit_p10_wave2_guards(data)

                # Phase 10+ Wave-3A Retrospective Guards:
                # (a) LITERAL_NAN_OR_NONE_STRING: reject stringified "nan" / Python "None" values in JSON fields.
                # (b) HIGH_NULLNESS_SCORING_DIMENSION: reject >=80%-null dimensions.*.points across multi-gene scoring panels (>=5 rows).
                # (c) MMCIF_RAW_TAG_IN_ORGANISM: reject '_'-prefixed raw mmCIF column header tags leaked into organisms_detected.
                _structured_scalar_keys_w3a = frozenset({
                    "chromosome", "gene", "symbol", "ensembl_id", "transcript",
                    "pmid", "pmcid", "nct_id", "doi", "status", "verdict",
                })

                def _audit_p10_wave3a_guards(o: Any, pth: str = "") -> None:
                    if any(tok in pth for tok in ("self_check", "self_test", "synthetic")):
                        return
                    if isinstance(o, dict):
                        orgs = o.get("organisms_detected")
                        if isinstance(orgs, list):
                            bad_orgs = [str(x) for x in orgs if isinstance(x, str) and x.strip().startswith("_")]
                            if bad_orgs:
                                errors.append(
                                    f"MMCIF_RAW_TAG_IN_ORGANISM: {rel}@{pth}.organisms_detected contains raw mmCIF header tag(s) "
                                    f"{bad_orgs} (use carbon_als.mmcif_parser.parse_mmcif_organisms)"
                                )
                        for kk, vv in o.items():
                            nxt = f"{pth}.{kk}" if pth else str(kk)
                            if isinstance(vv, str):
                                sv = vv.strip()
                                if sv.lower() == "nan" or sv == "None" or (sv.lower() == "none" and str(kk).lower() in _structured_scalar_keys_w3a):
                                    errors.append(
                                        f"LITERAL_NAN_OR_NONE_STRING: {rel}@{nxt}={vv!r} emitted stringified NaN/None (emit JSON null instead)"
                                    )
                            elif isinstance(vv, (dict, list)):
                                _audit_p10_wave3a_guards(vv, nxt)
                    elif isinstance(o, list):
                        # (b) Multi-gene scoring panel high-nullness dimension check (>=5 rows with nested dimensions.*.points)
                        if len(o) >= 5 and all(isinstance(r, dict) for r in o):
                            dim_rows = [r["dimensions"] for r in o if isinstance(r.get("dimensions"), dict)]
                            if len(dim_rows) >= 5:
                                dim_keys = sorted({dk for dr in dim_rows for dk in dr.keys()})
                                for dk in dim_keys:
                                    if str(dk).endswith(("_expected_null", "_sentinel")):
                                        continue
                                    pts_list = [
                                        dr[dk].get("points") if isinstance(dr.get(dk), dict) else None
                                        for dr in dim_rows
                                    ]
                                    n_null = sum(1 for pv in pts_list if pv is None)
                                    if (n_null / len(dim_rows)) >= 0.80:
                                        errors.append(
                                            f"HIGH_NULLNESS_SCORING_DIMENSION: {rel}@{pth}[*].dimensions.{dk}.points "
                                            f"is null in {n_null}/{len(dim_rows)} rows (>=80%; check upstream schema/key wiring)"
                                        )
                        for ii, vv in enumerate(o):
                            nxt = f"{pth}[{ii}]"
                            if isinstance(vv, str):
                                sv = vv.strip()
                                if sv.lower() == "nan" or sv == "None":
                                    errors.append(
                                        f"LITERAL_NAN_OR_NONE_STRING: {rel}@{nxt}={vv!r} emitted stringified NaN/None (emit JSON null instead)"
                                    )
                            elif isinstance(vv, (dict, list)):
                                _audit_p10_wave3a_guards(vv, nxt)

                _audit_p10_wave3a_guards(data)

                # Phase 10+ Wave-3B Retrospective Guards:
                # (a) CONCORDANCE_LABEL_DRIFT_MISMATCH: reject "EXACT" concordance labels paired with >10% relative drift.
                # (b) ALL_EMPTY_NESTED_DICT_COLUMN: reject nested dict/list fields that are uniformly empty ({} / []) across >=4 panel rows.
                # (c) UNCITED_ORPHAN_CITATION (Phase 11+, non-wave0): every citations_verified entry must be referenced in JSON body by ID or first-author surname.
                _exact_conc_re = re.compile(r"(?<!NOT_)(?<!NON_)\bEXACT\b")
                _pct_in_str_re = re.compile(r"([+-]?\d+(?:\.\d+)?)\s*%")
                _empty_exempt_exact = frozenset({
                    "warnings", "notes", "flags", "caveats", "errors", "issues", "hits", "matches",
                    "outliers", "mismatches", "conflicts", "exclusions", "pmids_with_errata",
                    "erratum_in_pmids", "extra_flags", "open_flip_side_hurdles", "blocked_reasons",
                    "fail_reasons", "failed_gates",
                })
                _empty_exempt_suffixes = (
                    "_expected_empty", "_warnings", "_notes", "_flags", "_caveats", "_errors",
                    "_note", "_warning", "_caveat", "_reason", "_reasons", "_hits", "_matches",
                    "_outliers", "_excluded", "_mismatches", "_conflicts", "_fails", "_failures",
                    "_issues", "_hurdles", "_exclusions", "_leaks",
                )
                _empty_skip_paths = (
                    "self_check", "self_test", "synthetic", "citations_verified",
                    "contradictions_and_exclusions", "study_design_context",
                )

                def _check_empty_nested_panel(rows: list[dict[str, Any]], tpath: str) -> None:
                    if len(rows) < 4 or not all(isinstance(r, dict) for r in rows):
                        return
                    if any(tok in tpath for tok in _empty_skip_paths):
                        return
                    col_n: dict[str, int] = {}
                    col_empty: dict[str, int] = {}
                    for r in rows:
                        for rk, rv in r.items():
                            if isinstance(rv, (dict, list)):
                                col_n[rk] = col_n.get(rk, 0) + 1
                                if len(rv) == 0:
                                    col_empty[rk] = col_empty.get(rk, 0) + 1
                    for rk, n_seen in col_n.items():
                        if n_seen >= 4 and col_empty.get(rk, 0) == n_seen:
                            rk_low = str(rk).lower()
                            if rk_low in _empty_exempt_exact or rk_low.endswith(_empty_exempt_suffixes):
                                continue
                            errors.append(
                                f"ALL_EMPTY_NESTED_DICT_COLUMN: {rel}@{tpath}[*].{rk} is uniformly empty ({{}}/[]) "
                                f"across all {n_seen}/{len(rows)} rows (check upstream packet key wiring or suffix *_expected_empty)"
                            )
                    # Phase 11+ Wave D Guard: catch uniformly-null sub-keys inside populated nested dict columns (e.g. wrong join key!)
                    if is_p11:
                        _sub_null_exempt_suffixes = (
                            "_expected_null", "_optional", "_unmeasured", "_note", "_notes",
                            "_error", "_warning", "_caveat", "_reason", "_tag", "_flag",
                        )
                        for rk in sorted(col_n):
                            sub_dicts = [r[rk] for r in rows if isinstance(r.get(rk), dict) and len(r[rk]) > 0]
                            if len(sub_dicts) < 4:
                                continue
                            sk_seen: dict[str, int] = {}
                            sk_nonnull: dict[str, int] = {}
                            for sd in sub_dicts:
                                for sk, sv in sd.items():
                                    sk_seen[sk] = sk_seen.get(sk, 0) + 1
                                    if sv is not None:
                                        sk_nonnull[sk] = sk_nonnull.get(sk, 0) + 1
                            for sk, n_sk in sk_seen.items():
                                if n_sk >= 4 and sk_nonnull.get(sk, 0) == 0:
                                    sk_low = str(sk).lower()
                                    if sk_low in _ALL_NULL_OPTIONAL_KEYS or sk_low.endswith(_sub_null_exempt_suffixes):
                                        continue
                                    errors.append(
                                        f"ALL_NULL_NESTED_SUBFIELD: {rel}@{tpath}[*].{rk}.{sk} is null across all "
                                        f"{n_sk}/{len(sub_dicts)} populated nested dicts (wrong upstream key or dead join sub-field; "
                                        f"verify key name or suffix *_expected_null)"
                                    )

                def _audit_p10_wave3b_guards(o: Any, pth: str = "") -> None:
                    if any(tok in pth for tok in ("self_check", "self_test", "synthetic")):
                        return
                    if isinstance(o, dict):
                        if len(o) >= 4 and all(isinstance(v, dict) for v in o.values()):
                            _check_empty_nested_panel(list(o.values()), pth)
                        for kk, vv in o.items():
                            nxt = f"{pth}.{kk}" if pth else str(kk)
                            if "concordance" in str(kk).lower() and isinstance(vv, str) and _exact_conc_re.search(vv):
                                bad_pcts = [float(m.group(1)) for m in _pct_in_str_re.finditer(vv) if abs(float(m.group(1))) > 10.0]
                                sib_pcts = [
                                    (sk, float(sv))
                                    for sk, sv in o.items()
                                    if any(t in str(sk).lower() for t in ("rel_diff_pct", "pct_diff", "drift_pct", "pct_change"))
                                    and isinstance(sv, (int, float))
                                    and not isinstance(sv, bool)
                                    and abs(float(sv)) > 10.0
                                ]
                                if bad_pcts or sib_pcts:
                                    errors.append(
                                        f"CONCORDANCE_LABEL_DRIFT_MISMATCH: {rel}@{nxt}={vv[:80]!r} claims EXACT despite >10% drift "
                                        f"(inline_pcts={bad_pcts}, sibling={sib_pcts}; use carbon_als.io_guards.classify_numeric_concordance)"
                                    )
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave3b_guards(vv, nxt)
                    elif isinstance(o, list):
                        if len(o) >= 4 and all(isinstance(r, dict) for r in o):
                            _check_empty_nested_panel(o, pth)
                        for ii, vv in enumerate(o):
                            if isinstance(vv, (dict, list)):
                                _audit_p10_wave3b_guards(vv, f"{pth}[{ii}]")

                _audit_p10_wave3b_guards(data)

                if is_p11 and not fp.name.lower().startswith("wave0") and isinstance(cits, dict):
                    def _fold_ascii(s: str) -> str:
                        return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()

                    def _extract_surname(fa: str) -> str:
                        parts = (fa or "").strip().split()
                        if not parts:
                            return ""
                        if len(parts) >= 2 and len(parts[-1]) <= 3 and parts[-1].replace(".", "").isupper():
                            return _fold_ascii(" ".join(parts[:-1]))
                        return _fold_ascii(parts[0])

                    body_no_cits = _fold_ascii(json.dumps({k: v for k, v in data.items() if k != "citations_verified"}, ensure_ascii=False))
                    for ck, cv in cits.items():
                        if not isinstance(cv, dict):
                            continue
                        id_tok = str(cv.get("pmid") or cv.get("nct_id") or cv.get("doi") or "").strip().lower()
                        sur = _extract_surname(str(cv.get("first_author") or ""))
                        ck_low = _fold_ascii(str(ck))
                        hit_id = bool(id_tok and id_tok in body_no_cits)
                        hit_sur = bool(sur and len(sur) >= 3 and re.search(r"(?<![a-z])" + re.escape(sur) + r"(?![a-z])", body_no_cits))
                        hit_key = bool(not ck_low.startswith(("pmid:", "doi:", "nct")) and len(ck_low) >= 4 and ck_low in body_no_cits)
                        if not (hit_id or hit_sur or hit_key):
                            cit_hygiene_ok = False
                            errors.append(
                                f"UNCITED_ORPHAN_CITATION: {rel}@citations_verified.{ck} ({id_tok or ck}) is never referenced "
                                f"by ID or first-author surname ({sur!r}) in the JSON body"
                            )
        # Phase 9+ Programmatic XML-Verification Guard: every `*_primary_xml` dict must have a valid `xml_verification`
        # block ({file, bytes > 0, sha256_prefix16, checks}) either inside itself or on an enclosing ancestor dict.
        if is_p9:
            def _is_valid_xml_verif(xv: Any) -> bool:
                return (
                    isinstance(xv, dict)
                    and bool(xv.get("file"))
                    and isinstance(xv.get("bytes"), int)
                    and xv["bytes"] > 0
                    and isinstance(xv.get("sha256_prefix16"), str)
                    and len(xv["sha256_prefix16"]) >= 16
                    and isinstance(xv.get("checks"), dict)
                    and len(xv["checks"]) >= 1
                )

            def _check_primary_xml_blocks(o: Any, pth: str = "", ancestor_has_xv: bool = False) -> None:
                if isinstance(o, dict):
                    here_has_xv = ancestor_has_xv or _is_valid_xml_verif(o.get("xml_verification"))
                    for kk, vv in o.items():
                        nxt = f"{pth}.{kk}" if pth else str(kk)
                        if str(kk).endswith("_primary_xml") and isinstance(vv, dict):
                            if not (here_has_xv or _is_valid_xml_verif(vv.get("xml_verification"))):
                                errors.append(
                                    f"UNVERIFIED_PRIMARY_XML_BLOCK: {rel}@{nxt} claims primary XML summary without "
                                    f"programmatic xml_verification (use carbon_als.io_guards.verify_xml_substrings)"
                                )
                        if isinstance(vv, (dict, list)):
                            _check_primary_xml_blocks(vv, nxt, here_has_xv)
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        if isinstance(vv, (dict, list)):
                            _check_primary_xml_blocks(vv, f"{pth}[{ii}]", ancestor_has_xv)

            _check_primary_xml_blocks(data)
        if is_p11:
            # Phase 11+ Guard 1: PDB/ligand pharmacological polarity must cite a verified primary PMID/PMCID/DOI in citations_verified
            structs_obj = data.get("structures")
            if isinstance(structs_obj, dict) and isinstance(cits, dict):
                pol_re = re.compile(r"(?:^|[^A-Za-z])(?:ACTIVATOR|OPENER|BLOCKER|INHIBITOR|AGONIST|ANTAGONIST)(?:[^A-Za-z]|$)", re.IGNORECASE)
                locked_cids = {
                    str(cv.get(k) or "").strip().lower()
                    for cv in cits.values()
                    if isinstance(cv, dict)
                    for k in ("pmid", "pmcid", "doi")
                    if str(cv.get(k) or "").strip()
                }
                for pdb_k, st_v in structs_obj.items():
                    if not isinstance(st_v, dict):
                        continue
                    pharm = st_v.get("pharmacology_verified") if isinstance(st_v.get("pharmacology_verified"), dict) else {}
                    pol_str = str(pharm.get("functional_polarity") or st_v.get("functional_polarity") or st_v.get("ligand_role") or "")
                    if pol_str and pol_re.search(pol_str):
                        cand_cids = [
                            str(pharm.get(k) or st_v.get(k) or "").strip().lower()
                            for k in ("primary_pmid", "primary_pmcid", "primary_doi", "pmid", "pmcid", "doi")
                        ]
                        cand_cids = [c for c in cand_cids if c]
                        if not cand_cids or not any(c in locked_cids for c in cand_cids):
                            errors.append(
                                f"PDB_POLARITY_UNVERIFIED_CITATION: {rel}@structures.{pdb_k} assigns polarity={pol_str!r} "
                                f"without a matching verified primary PMID/PMCID/DOI in citations_verified"
                            )
            # Phase 11+ Guard 2: Shared clinical trial ID across >=2 PMC full-text papers must be logged in contradictions_and_exclusions
            pmc_obj = data.get("pmc_fulltext_details")
            if isinstance(pmc_obj, dict) and len(pmc_obj) >= 2:
                clin_trial_re = re.compile(r"^(?:NCT\d{8}|ISRCTN\d{8}|ACTRN\d{14})$", re.IGNORECASE)
                tid_to_pmcs: dict[str, list[str]] = {}
                for pmcid_k, pv in pmc_obj.items():
                    if not isinstance(pv, dict):
                        continue
                    for acc in pv.get("accessions_in_xml") or []:
                        a_s = str(acc or "").strip().upper()
                        if clin_trial_re.match(a_s):
                            tid_to_pmcs.setdefault(a_s, []).append(str(pmcid_k))
                adv_obj = data.get("contradictions_and_exclusions") if isinstance(data.get("contradictions_and_exclusions"), dict) else {}
                adv_overlap_txt = json.dumps(
                    [adv_obj.get("opposite_or_companion_arms"), adv_obj.get("confounding_notes")],
                    ensure_ascii=False,
                ).upper()
                for tid_k, pmc_list in sorted(tid_to_pmcs.items()):
                    uniq_pmcs = sorted(set(pmc_list))
                    if len(uniq_pmcs) >= 2 and tid_k not in adv_overlap_txt:
                        errors.append(
                            f"SHARED_COHORT_OVERLAP_UNLOGGED: {rel} shares clinical trial ID {tid_k} across {uniq_pmcs} "
                            f"without logging it in contradictions_and_exclusions.opposite_or_companion_arms"
                        )
            # Phase 11+ Wave B Guards:
            # (3) PUBMED_PREPRINT_MISCLASSIFIED: reject is_preprint=False when journal is a preprint server or pub_types includes Preprint.
            # (4) OBSERVATIONAL_TRIAL_MISCLASSIFIED_INTERVENTIONAL: reject study_type=OBSERVATIONAL paired with THERAPEUTIC_DRUG/INTERVENTIONAL modality_class.
            # (5) SAFETY_ARRAY_TRUNCATION_DETECTED: reject declared safety/outcome counts exceeding stored array length (catches [:3] / [:2] truncation).
            _prep_srv_re = re.compile(r"\b(?:biorxiv|medrxiv|research\s+square|chemrxiv|arxiv)\b", re.IGNORECASE)
            _count_arr_pairs = (
                ("temporary_halt_count", "temporary_halts"),
                ("corrective_measures_count", "corrective_measures"),
                ("n_primary_outcomes", "primary_outcomes"),
            )

            _zero_p_key_re = re.compile(
                r"^(?:.*_)?(?:p_value|pval|pval_nominal|pval_beta|p_welch|p_paired_t|p_perm|perm_p|"
                r"exact_perm_p|exact_replicate_perm_p|fisher_p|mannwhitney_p|wilcoxon_p|"
                r"paired_wilcoxon_p|spearman_p|lrt_p|wald_p|qval|q_bh|fdr_bh|padj|p_adj)(?:_ge_1e300)?$",
                re.IGNORECASE,
            )

            def _audit_p11_wave_b_guards(o: Any, pth: str = "") -> None:
                if any(tok in pth for tok in ("self_check", "self_test", "synthetic")):
                    return
                if isinstance(o, dict):
                    if o.get("is_preprint") is False:
                        j_str = str(o.get("journal") or "")
                        pts = [str(x).strip().lower() for x in (o.get("pub_types") or o.get("publication_types") or []) if isinstance(x, str)]
                        if _prep_srv_re.search(j_str) or "preprint" in pts:
                            errors.append(
                                f"PUBMED_PREPRINT_MISCLASSIFIED: {rel}@{pth} sets is_preprint=False despite preprint "
                                f"journal={j_str!r} / pub_types={pts}"
                            )
                    st_type = str(
                        o.get("study_type")
                        or (o.get("ctgov_live").get("study_type") if isinstance(o.get("ctgov_live"), dict) else "")
                        or ""
                    ).strip().upper()
                    mod_cls = str(o.get("modality_class") or "").strip().upper()
                    if st_type == "OBSERVATIONAL" and mod_cls.startswith(("THERAPEUTIC_DRUG", "INTERVENTIONAL")):
                        errors.append(
                            f"OBSERVATIONAL_TRIAL_MISCLASSIFIED_INTERVENTIONAL: {rel}@{pth} has study_type='OBSERVATIONAL' "
                            f"but modality_class={mod_cls!r} (classify via live CT.gov designModule.studyType)"
                        )
                    for cnt_k, arr_k in _count_arr_pairs:
                        cnt_v = o.get(cnt_k)
                        arr_v = o.get(arr_k)
                        if isinstance(cnt_v, int) and not isinstance(cnt_v, bool) and isinstance(arr_v, list) and cnt_v > len(arr_v):
                            errors.append(
                                f"SAFETY_ARRAY_TRUNCATION_DETECTED: {rel}@{pth}.{cnt_k}={cnt_v} > len({arr_k})={len(arr_v)} "
                                f"(preserve full safety/outcome arrays without slicing)"
                            )
                    for kk, vv in o.items():
                        if (
                            isinstance(vv, (int, float))
                            and not isinstance(vv, bool)
                            and float(vv) == 0.0
                            and _zero_p_key_re.match(str(kk))
                        ):
                            errors.append(
                                f"LITERAL_ZERO_PVALUE_UNDERFLOW: {rel}@{pth}.{kk}=0.0 "
                                f"(clamp numeric p/q underflows to >=1e-300 with *_floor_clamped flag instead of emitting literal 0.0)"
                            )
                        if isinstance(vv, (dict, list)):
                            _audit_p11_wave_b_guards(vv, f"{pth}.{kk}" if pth else str(kk))
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        if isinstance(vv, (dict, list)):
                            _audit_p11_wave_b_guards(vv, f"{pth}[{ii}]")

            _audit_p11_wave_b_guards(data)
        if is_p12:
            # Phase 12+ Wave-2 Retrospective Guards:
            # (1) NON_GENE_SENTINEL_IN_GENE_PANEL: reject NON_GENE_HYPOTHESIS / N/A / NONE leaking into gene panels/matrices.
            # (2) SILENT_BLOCKED_PRIMARY_OLS: reject rank-deficient/blocked primary ols_hc3 blocks when controls_passed=True.
            # (3) TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL: require an i.i.d./null noise AUC (<0.65) whenever a cross_cohort_transfer
            #     block claims transfer AUC > 0.70 (blocks formula-on-formula transfer tautologies).
            _bad_gene_sentinels_p12 = frozenset({"NON_GENE_HYPOTHESIS", "N/A", "NA", "NONE"})
            _p12_skip_paths = (
                "self_check", "self_test", "synthetic", "study_design_context",
                "contradictions_and_exclusions", "citations_verified", "controls",
            )
            _ols_exempt_tokens = (
                "underpowered", "sensitivity", "exploratory", "confounded",
                "watch", "quarantine", "expected_blocked", "expected_null",
            )
            _is_ctrl_ok = bool(data.get("controls_passed") is True or (isinstance(data.get("_meta"), dict) and data["_meta"].get("controls_passed") is True))

            def _scan_transfer_aucs(obj: Any) -> tuple[list[tuple[str, float]], list[tuple[str, float]]]:
                pos_aucs: list[tuple[str, float]] = []
                null_aucs: list[tuple[str, float]] = []

                def _walk_t(x: Any, tp: str = "") -> None:
                    if isinstance(x, dict):
                        for tk, tv in x.items():
                            ntp = f"{tp}.{tk}" if tp else str(tk)
                            tkl = str(tk).lower()
                            if isinstance(tv, (int, float)) and not isinstance(tv, bool) and "auc" in tkl:
                                fv = float(tv)
                                if any(nt in tkl for nt in ("noise", "null", "iid", "perm", "shuffle")):
                                    null_aucs.append((ntp, fv))
                                else:
                                    pos_aucs.append((ntp, fv))
                            elif isinstance(tv, (dict, list)):
                                _walk_t(tv, ntp)
                    elif isinstance(x, list):
                        for ti, tv in enumerate(x):
                            if isinstance(tv, (dict, list)):
                                _walk_t(tv, f"{tp}[{ti}]")

                _walk_t(obj)
                return pos_aucs, null_aucs

            def _audit_p12_wave2_guards(o: Any, pth: str = "") -> None:
                pth_low = pth.lower()
                if any(tok in pth_low for tok in _p12_skip_paths):
                    return
                if isinstance(o, dict):
                    # (2) Silent blocked primary OLS HC3 check
                    last_key = pth.rsplit(".", 1)[-1].lower() if pth else ""
                    if _is_ctrl_ok and not any(et in pth_low for et in _ols_exempt_tokens):
                        is_ols_blk = ("ols_hc3" in last_key) or (
                            "beta" in o and "status" in o and ("se_hc3" in o or "p_hc3" in o)
                        )
                        if is_ols_blk:
                            st_u = str(o.get("status") or "").strip().upper()
                            if st_u.startswith(("BLOCKED", "RANK_DEFICIENT", "FAILED")):
                                errors.append(
                                    f"SILENT_BLOCKED_PRIMARY_OLS: {rel}@{pth} has status={st_u!r} despite controls_passed=True "
                                    f"(drop empty factor levels on active subset and assert status=='OK')"
                                )
                    for kk, vv in o.items():
                        k_str = str(kk)
                        k_low = k_str.lower()
                        nxt = f"{pth}.{k_str}" if pth else k_str
                        # (1) Non-gene sentinel inside panel_results / panel_matrix / portfolio_* gene lists
                        if k_low == "panel_results" and isinstance(vv, dict):
                            bad_g = [gk for gk in vv if str(gk).strip().upper() in _bad_gene_sentinels_p12]
                            if bad_g:
                                errors.append(
                                    f"NON_GENE_SENTINEL_IN_GENE_PANEL: {rel}@{nxt} contains non-gene sentinel key(s) {bad_g}"
                                )
                        elif k_low == "panel_matrix" and isinstance(vv, list):
                            bad_g = [
                                r.get("gene") or r.get("gene_symbol") or r.get("symbol")
                                for r in vv
                                if isinstance(r, dict)
                                and str(r.get("gene") or r.get("gene_symbol") or r.get("symbol") or "").strip().upper() in _bad_gene_sentinels_p12
                            ]
                            if bad_g:
                                errors.append(
                                    f"NON_GENE_SENTINEL_IN_GENE_PANEL: {rel}@{nxt} contains non-gene sentinel row(s) {bad_g}"
                                )
                        elif k_low.startswith("portfolio_") and isinstance(vv, list):
                            bad_g = [x for x in vv if isinstance(x, str) and x.strip().upper() == "NON_GENE_HYPOTHESIS"]
                            if bad_g:
                                errors.append(
                                    f"NON_GENE_SENTINEL_IN_GENE_PANEL: {rel}@{nxt} contains sentinel token(s) {bad_g}"
                                )
                        # (3) Cross-cohort transfer anti-tautology noise-null gate
                        if ("cross_cohort_transfer" in k_low or "external_transfer" in k_low) and isinstance(vv, dict):
                            pos_aucs, null_aucs = _scan_transfer_aucs(vv)
                            high_pos = [(ak, av) for ak, av in pos_aucs if av > 0.70]
                            if high_pos:
                                ok_nulls = [(nk, nv) for nk, nv in null_aucs if nv < 0.65]
                                if not ok_nulls:
                                    errors.append(
                                        f"TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL: {rel}@{nxt} reports transfer AUC > 0.70 "
                                        f"({high_pos[:3]}) without a passing i.i.d./null noise control AUC < 0.65 (found {null_aucs})"
                                    )
                        if isinstance(vv, (dict, list)):
                            _audit_p12_wave2_guards(vv, nxt)
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        if isinstance(vv, (dict, list)):
                            _audit_p12_wave2_guards(vv, f"{pth}[{ii}]")

            _audit_p12_wave2_guards(data)

            # Phase 12+ Wave-3 Retrospective Guards:
            # (4) INLINE_DOI_UNVERIFIED_OR_MISMATCH: every inline `DOI:10.*` in prose/cards/ledgers must resolve
            #     against either the file's own `citations_verified` or `schemas/verified_citations_lock.json`
            #     (blocks memory-typed/drifted prose DOIs such as `awag062` vs `awag070`).
            # (5) SPLICE_RESCUE_MISSCORED_AS_LOF_LIABILITY: anti-LoF splice-rescue / restoration modalities
            #     must never emit `rubric_mode == 'LOF_INHIBITION_RUBRIC'` in 5-dim gene-liability blocks.
            _doi_inline_re = re.compile(r"\bDOI:\s*(10\.\d{4,9}/[^\s\"'<>\]\},;]+)", re.I)

            def _norm_doi_tok(raw_d: str) -> str:
                s = raw_d.strip().rstrip(".,;:")
                while s.endswith(")") and s.count(")") > s.count("("):
                    s = s[:-1]
                return s.lower()

            _allowed_dois_p12: set[str] = set()
            if isinstance(citations_lock, dict):
                for dk in (citations_lock.get("dois") or {}):
                    _allowed_dois_p12.add(_norm_doi_tok(str(dk)))
                for pv in (citations_lock.get("pmids") or {}).values():
                    if isinstance(pv, dict) and pv.get("doi"):
                        _allowed_dois_p12.add(_norm_doi_tok(str(pv["doi"])))
            if isinstance(cits, dict):
                for ck, cv in cits.items():
                    if str(ck).upper().startswith("DOI:"):
                        _allowed_dois_p12.add(_norm_doi_tok(str(ck)[4:]))
                    if isinstance(cv, dict):
                        for d_fld in ("doi", "peer_reviewed_journal_doi", "preprint_doi"):
                            if cv.get(d_fld):
                                _allowed_dois_p12.add(_norm_doi_tok(str(cv[d_fld])))

            _p12_doi_skip = ("self_check", "self_test", "synthetic", "errata_audit", "retraction_audit")
            _unver_dois_seen: list[tuple[str, str]] = []

            def _audit_p12_wave3_guards(o: Any, pth: str = "") -> None:
                pth_low = pth.lower()
                if any(tok in pth_low for tok in _p12_doi_skip):
                    return
                if isinstance(o, dict):
                    if "modality_assumed" in o and "rubric_mode" in o:
                        m_low = str(o.get("modality_assumed") or "").strip().lower()
                        rm_str = str(o.get("rubric_mode") or "").strip()
                        has_rest = any(t in m_low for t in ("splice_rescue", "restoration", "replacement", "augmentation"))
                        has_inh = any(t in m_low for t in ("inhib", "knockdown", "kd", "antag", "degrad", "silenc"))
                        if has_rest and not has_inh and rm_str == "LOF_INHIBITION_RUBRIC":
                            errors.append(
                                f"SPLICE_RESCUE_MISSCORED_AS_LOF_LIABILITY: {rel}@{pth} has modality_assumed={o.get('modality_assumed')!r} "
                                f"scored under LOF_INHIBITION_RUBRIC (anti-LoF restoration/splice-rescue requires GOF_OR_REPLACEMENT_ASSESSMENT)"
                            )
                    for kk, vv in o.items():
                        nxt = f"{pth}.{kk}" if pth else str(kk)
                        if isinstance(vv, str):
                            for dm in _doi_inline_re.findall(vv):
                                dn = _norm_doi_tok(dm)
                                if dn not in _allowed_dois_p12 and not dn.startswith(("10.0000/", "10.1234/")):
                                    _unver_dois_seen.append((nxt, dn))
                        elif isinstance(vv, (dict, list)):
                            _audit_p12_wave3_guards(vv, nxt)
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        nxt = f"{pth}[{ii}]"
                        if isinstance(vv, str):
                            for dm in _doi_inline_re.findall(vv):
                                dn = _norm_doi_tok(dm)
                                if dn not in _allowed_dois_p12 and not dn.startswith(("10.0000/", "10.1234/")):
                                    _unver_dois_seen.append((nxt, dn))
                        elif isinstance(vv, (dict, list)):
                            _audit_p12_wave3_guards(vv, nxt)

            _audit_p12_wave3_guards(data)
            if _unver_dois_seen:
                cit_hygiene_ok = False
                sample_d = sorted({d for _, d in _unver_dois_seen})[:5]
                errors.append(
                    f"INLINE_DOI_UNVERIFIED_OR_MISMATCH: {rel} cites inline DOI(s) absent from citations_verified and "
                    f"verified_citations_lock.json: {sample_d} (interpolate DOIs from live API cache; never type DOI literals)"
                )

            # Phase 12+ Wave-4A & Phase 13 Wave-3 Retrospective Guards:
            # (6) DOUBLE_NEGATIVE_DETECTION_PHRASE: reject 'undetected in 0/6', 'absent across 0/4',
            #     and 'fails 0/5' / 'misses 0/4' logical inversions.
            # (7) NON_PREPRINT_JOURNAL_CITATION_MISSING_PMID (Wave 4+ / Phase 13+): reject citations_verified journal DOI
            #     entries (excluding preprint/data-repo DOI prefixes) that omit a numeric PMID unless explicitly marked
            #     not_indexed_in_pubmed=True.
            _dbl_neg_re = re.compile(
                r"\b(?:(?:undetected|absent|not\s+detected|unobserved)\s+(?:in|across|of)\s+0/\d+"
                r"|(?:fail(?:s|ed|ing)?|miss(?:es|ed|ing)?)\s+(?:in\s+|across\s+|of\s+)?0/[1-9]\d*)\b",
                re.IGNORECASE,
            )
            _dbl_neg_hits: list[tuple[str, str]] = []

            def _scan_double_neg(o: Any, pth: str = "") -> None:
                pth_low = pth.lower()
                if any(tok in pth_low for tok in ("self_check", "self_test", "synthetic")):
                    return
                if isinstance(o, dict):
                    for kk, vv in o.items():
                        nxt = f"{pth}.{kk}" if pth else str(kk)
                        if isinstance(vv, str):
                            dm = _dbl_neg_re.search(vv)
                            if dm is not None:
                                _dbl_neg_hits.append((nxt, dm.group(0)))
                        elif isinstance(vv, (dict, list)):
                            _scan_double_neg(vv, nxt)
                elif isinstance(o, list):
                    for ii, vv in enumerate(o):
                        nxt = f"{pth}[{ii}]"
                        if isinstance(vv, str):
                            dm = _dbl_neg_re.search(vv)
                            if dm is not None:
                                _dbl_neg_hits.append((nxt, dm.group(0)))
                        elif isinstance(vv, (dict, list)):
                            _scan_double_neg(vv, nxt)

            _scan_double_neg(data)
            if _dbl_neg_hits:
                errors.append(
                    f"DOUBLE_NEGATIVE_DETECTION_PHRASE: {rel}@{_dbl_neg_hits[0][0]} contains inverted double-negative "
                    f"{_dbl_neg_hits[0][1]!r} (write 'detected in 0/N' or 'undetected across all N')"
                )

            is_p13 = bool(re.match(r"^phase(?:1[3-9]|[2-9]\d)_", phase_name))
            is_p12_w4_plus = is_p13 or bool(re.match(r"^(?:wave|cp)(?:[4-9]|[1-9]\d)", fp.name.lower()))
            if is_p12_w4_plus and isinstance(cits, dict):
                _non_journal_doi_prefixes = (
                    "10.64898/",
                    "10.21203/",
                    "10.31219/",
                    "10.5281/",
                    "10.17632/",
                    "10.6084/",
                    "10.0000/",
                )
                for ck, cv in cits.items():
                    if not isinstance(cv, dict) or cv.get("not_indexed_in_pubmed") is True:
                        continue
                    doi_s = str(cv.get("doi") or "").strip().lower()
                    if not doi_s.startswith("10.") or _is_preprint_doi(doi_s) or doi_s.startswith(_non_journal_doi_prefixes):
                        continue
                    has_num_pmid = any(
                        str(cv.get(pf) or "").strip().isdigit()
                        for pf in ("pmid", "pmid_live_verified", "pubmed_id_pending_cp4a_lock")
                    )
                    if not has_num_pmid:
                        cit_hygiene_ok = False
                        errors.append(
                            f"NON_PREPRINT_JOURNAL_CITATION_MISSING_PMID: {rel}@citations_verified.{ck} has journal "
                            f"DOI {doi_s!r} without numeric pmid/pmid_live_verified/pubmed_id_pending_cp4a_lock "
                            f"(resolve via NCBI PMC/PubMed API or set not_indexed_in_pubmed=True if verified absent)"
                        )

            # Phase 13+ Wave-0 & Wave-1 Retrospective Guards:
            # (8) DETECTED_TRUE_ALL_NULL_STATS: reject per-row detected=True dicts whose stat fields are all null.
            # (9) JSON_MOJIBAKE_OR_NAN_KEY: reject Excel blank-header keys ('nan'/'unnamed:*') & MacRoman/UTF-8 mojibake.
            # (10) CITATION_ALIAS_SURNAME_MISMATCH: reject author-year citation keys (e.g. feneberg2025) pointing to a
            #      locked PMID/DOI whose first_author and title lack that surname.
            # (11) NON_OK_MODEL_NUMERIC_STAT_LEAK: reject BLOCKED_*/INSUFFICIENT_*/ZERO_VARIANCE_*/SINGULAR_* dicts
            #      that still emit non-null numeric model estimates/p-values (e.g. p_hc3=1.0).
            if is_p13:
                _p13_stat_key_re = re.compile(
                    r"(?:^|_)(?:l2fc|log2fc|dpsi|delta_psi|beta|effect|z_?score|p_?val(?:ue)?|p_?adj|padj|"
                    r"q_?val(?:ue)?|bh_?fdr|fdr|welch_p|perm_p|p_hc3|p_homoscedastic|rho|pearson_r|spearman_r|"
                    r"odds_ratio|hr)(?:$|_)|(?:_p|_q)$",
                    re.IGNORECASE,
                )
                _p13_mojibake_re = re.compile(r"(?:\u00ac\u2020|\u00c2\u00a0|\u00e2\u20ac|\ufffd)")
                _p13_nonok_prefixes = ("BLOCKED_", "INSUFFICIENT_", "ZERO_VARIANCE_", "SINGULAR_")
                _p13_model_stat_keys = frozenset({
                    "beta", "beta_case", "p_hc3", "p_homoscedastic", "p_value", "p_lrt", "p_wald", "p_welch",
                })
                _p13_det_null_hits: list[tuple[str, list[str]]] = []
                _p13_moji_hits: list[tuple[str, str]] = []
                _p13_nonok_num_hits: list[tuple[str, str, list[str]]] = []

                def _has_nested_nonnull_num(o: Any) -> bool:
                    if isinstance(o, (int, float)) and not isinstance(o, bool):
                        return True
                    if isinstance(o, dict):
                        return any(
                            _has_nested_nonnull_num(vv)
                            for kk, vv in o.items()
                            if kk not in ("detected", "n_rows_matching_symbol")
                        )
                    if isinstance(o, list):
                        return any(_has_nested_nonnull_num(vv) for vv in o)
                    return False

                def _scan_p13_hygiene(o: Any, pth: str = "") -> None:
                    pth_low = pth.lower()
                    if any(tok in pth_low for tok in ("self_check", "self_test", "synthetic", "calibration_gate", "raw_parser_calibration")):
                        return
                    if isinstance(o, dict):
                        st_u = str(o.get("status") or "").strip().upper()
                        if st_u.startswith(_p13_nonok_prefixes):
                            bad_nums = sorted(
                                kk for kk in _p13_model_stat_keys
                                if kk in o and isinstance(o[kk], (int, float)) and not isinstance(o[kk], bool)
                            )
                            if bad_nums:
                                _p13_nonok_num_hits.append((pth or "<root>", st_u, bad_nums))
                        if o.get("detected") is True:
                            sks = [str(kk) for kk in o if _p13_stat_key_re.search(str(kk))]
                            if (
                                sks
                                and all(o[kk] is None for kk in sks)
                                and not any(isinstance(vv, (dict, list)) and _has_nested_nonnull_num(vv) for vv in o.values())
                                and not st_u.startswith(("INSUFFICIENT", "PRESENCE", "BELOW_MIN_N", "UNDERPOWERED", "UNMEASURED", "BLOCKED"))
                            ):
                                _p13_det_null_hits.append((pth or "<root>", sks[:5]))
                        for kk, vv in o.items():
                            ks = str(kk)
                            kl = ks.strip().lower()
                            nxt = f"{pth}.{ks}" if pth else ks
                            if kl == "nan" or kl.startswith("unnamed:") or _p13_mojibake_re.search(ks):
                                _p13_moji_hits.append((nxt, f"key={ks!r}"))
                            if isinstance(vv, str) and _p13_mojibake_re.search(vv):
                                _p13_moji_hits.append((nxt, f"val={vv[:50]!r}"))
                            elif isinstance(vv, (dict, list)):
                                _scan_p13_hygiene(vv, nxt)
                    elif isinstance(o, list):
                        for ii, vv in enumerate(o):
                            nxt = f"{pth}[{ii}]"
                            if isinstance(vv, str) and _p13_mojibake_re.search(vv):
                                _p13_moji_hits.append((nxt, f"val={vv[:50]!r}"))
                            elif isinstance(vv, (dict, list)):
                                _scan_p13_hygiene(vv, nxt)

                _scan_p13_hygiene(data)
                if _p13_det_null_hits:
                    errors.append(
                        f"DETECTED_TRUE_ALL_NULL_STATS: {rel}@{_p13_det_null_hits[0][0]} sets detected=True "
                        f"with all-null stat fields {_p13_det_null_hits[0][1]} (total={len(_p13_det_null_hits)}; "
                        f"set detected=False or populate non-null metrics)"
                    )
                if _p13_moji_hits:
                    errors.append(
                        f"JSON_MOJIBAKE_OR_NAN_KEY: {rel}@{_p13_moji_hits[0][0]} ({_p13_moji_hits[0][1]}; "
                        f"total={len(_p13_moji_hits)}; clean Excel blank headers and mojibake before writing JSON)"
                    )
                if _p13_nonok_num_hits:
                    errors.append(
                        f"NON_OK_MODEL_NUMERIC_STAT_LEAK: {rel}@{_p13_nonok_num_hits[0][0]} has "
                        f"status={_p13_nonok_num_hits[0][1]!r} with non-null numeric stat field(s) "
                        f"{_p13_nonok_num_hits[0][2]} (total={len(_p13_nonok_num_hits)}; "
                        f"emit null on blocked/insufficient/singular fits)"
                    )

                # Phase 13 Wave-2 Retrospective Guards:
                # (12) UNCORRECTED_MULTI_TARGET_PVAL_PANEL (Phase 13 Wave 2+ & Phase 14+): reject >=5-target gene/protein
                #      panels emitting nominal p-values without any companion BH-FDR / adjusted-p field.
                # (13) PROSE_VS_FIELD_ALERT_CONTRADICTION (Phase 13+): reject internal contradictions between structured
                #      medchem/covalent fields (brenk_alerts_count==0 / pains_alerts_count==0 / COVALENT structure) and
                #      prose asserting a positive Brenk/PAINS alert or 'Canonical polar H-bond'.
                is_p13_w2_plus = bool(re.match(r"^phase(?:1[4-9]|[2-9]\d)_", phase_name)) or bool(
                    re.match(r"^(?:wave[2-9]|cp[2-9]|0[2-9])", fp.name.lower())
                )
                if is_p13_w2_plus:
                    _w2_nom_p_re = re.compile(
                        r"(?:^|_)(?:p_hc3|exact_signflip_p|p_welch|p_mwu|p_lrt|p_wald|perm_p|p_value|spearman_p)$",
                        re.IGNORECASE,
                    )
                    _w2_fdr_re = re.compile(r"(?:fdr|padj|p_adj|q_val|q_bh|bonf|adjusted_p)", re.IGNORECASE)
                    _w2_gene_key_re = re.compile(r"^[A-Z][A-Z0-9-]{1,10}$")
                    _w2_skip_path_toks = (
                        "self_test", "self_check", "synthetic", "calibration", "sensitivity",
                        "loo_", "drop1", "orthogonal", "positive_control", "negative_control",
                        "benchmark", "study_design_context", "status_digest", "citations_verified", "structures",
                    )
                    _w2_uncorr_hits: list[tuple[str, int, list[str]]] = []

                    def _dict_has_fdr(d_in: dict[str, Any]) -> bool:
                        for k_i, v_i in d_in.items():
                            if _w2_fdr_re.search(str(k_i)):
                                return True
                            if isinstance(v_i, dict) and any(_w2_fdr_re.search(str(kk)) for kk in v_i):
                                return True
                        return False

                    def _scan_uncorr_panels(o: Any, pth: str = "") -> None:
                        pth_low = pth.lower()
                        if any(tok in pth_low for tok in _w2_skip_path_toks):
                            return
                        if isinstance(o, dict):
                            if (
                                len(o) >= 5
                                and all(isinstance(v, dict) for v in o.values())
                                and not o.get("exploratory_unadjusted_panel")
                                and (len(o) >= 8 or sum(1 for k in o if _w2_gene_key_re.match(str(k))) >= 5)
                            ):
                                dir_pkeys = sorted({
                                    str(k) for v in o.values() for k, val in v.items()
                                    if _w2_nom_p_re.search(str(k)) and isinstance(val, (int, float)) and not isinstance(val, bool)
                                })
                                if dir_pkeys:
                                    n_dp = sum(
                                        1 for v in o.values()
                                        if any(k in v and isinstance(v[k], (int, float)) and not isinstance(v[k], bool) for k in dir_pkeys)
                                    )
                                    n_dfdr = sum(1 for v in o.values() if _dict_has_fdr(v))
                                    if n_dp >= 5 and n_dfdr == 0:
                                        _w2_uncorr_hits.append((pth or "<root>", n_dp, dir_pkeys[:4]))
                                sub_ks = sorted({str(sk) for v in o.values() for sk, sv in v.items() if isinstance(sv, dict)})
                                for sk in sub_ks:
                                    if any(tok in sk.lower() for tok in _w2_skip_path_toks):
                                        continue
                                    sp_keys = sorted({
                                        str(k) for v in o.values() if isinstance(v.get(sk), dict)
                                        for k, val in v[sk].items()
                                        if _w2_nom_p_re.search(str(k)) and isinstance(val, (int, float)) and not isinstance(val, bool)
                                    })
                                    if sp_keys:
                                        n_sp = sum(
                                            1 for v in o.values()
                                            if isinstance(v.get(sk), dict)
                                            and any(k in v[sk] and isinstance(v[sk][k], (int, float)) and not isinstance(v[sk][k], bool) for k in sp_keys)
                                        )
                                        n_sfdr = sum(
                                            1 for v in o.values()
                                            if (isinstance(v.get(sk), dict) and any(_w2_fdr_re.search(str(k)) for k in v[sk]))
                                            or any(_w2_fdr_re.search(str(k)) for k in v)
                                        )
                                        if n_sp >= 5 and n_sfdr == 0:
                                            _w2_uncorr_hits.append((f"{pth}.*.{sk}" if pth else f"*.{sk}", n_sp, sp_keys[:4]))
                            for kk, vv in o.items():
                                if isinstance(vv, (dict, list)):
                                    _scan_uncorr_panels(vv, f"{pth}.{kk}" if pth else str(kk))
                        elif isinstance(o, list):
                            for ii, vv in enumerate(o):
                                if isinstance(vv, (dict, list)):
                                    _scan_uncorr_panels(vv, f"{pth}[{ii}]")

                    _scan_uncorr_panels(data)
                    if _w2_uncorr_hits:
                        errors.append(
                            f"UNCORRECTED_MULTI_TARGET_PVAL_PANEL: {rel}@{_w2_uncorr_hits[0][0]} emits "
                            f"{_w2_uncorr_hits[0][1]} nominal p-values ({_w2_uncorr_hits[0][2]}) with 0 BH-FDR/adjusted-p "
                            f"fields (total={len(_w2_uncorr_hits)}; compute bh_fdr across the panel)"
                        )

                # Phase 13+ Table-cell Markdown pipe hygiene on curated_watch_items[*].verified_finding
                def _scan_w4ef_contracts(o: Any, pth: str = "") -> None:
                    if isinstance(o, dict):
                        w_items = o.get("curated_watch_items")
                        if isinstance(w_items, list):
                            for idx_w, w_row in enumerate(w_items):
                                if isinstance(w_row, dict) and "|" in str(w_row.get("verified_finding") or ""):
                                    errors.append(
                                        f"UNESCAPED_PIPE_IN_TABLE_CELL_STRING: {rel}@{pth}.curated_watch_items[{idx_w}] "
                                        f"({w_row.get('record_id')}) contains raw '|' in verified_finding (breaks Markdown tables)"
                                    )
                        for kk, vv in o.items():
                            if isinstance(vv, (dict, list)):
                                _scan_w4ef_contracts(vv, f"{pth}.{kk}" if pth else str(kk))
                    elif isinstance(o, list):
                        for ii, vv in enumerate(o):
                            if isinstance(vv, (dict, list)):
                                _scan_w4ef_contracts(vv, f"{pth}[{ii}]")

                _scan_w4ef_contracts(data)

                # Phase 14+ Wave-5 Retrospective Gate: inline fold-change vs percent-increase arithmetic parity
                is_p14_plus = bool(re.match(r"^phase(?:1[4-9]|[2-9]\d)_", phase_name))
                if is_p14_plus and isinstance(data.get("status_digest"), dict):
                    _src_p14 = str(Path(__file__).resolve().parents[1] / "src")
                    if _src_p14 not in sys.path:
                        sys.path.insert(0, _src_p14)
                    from carbon_als.release_guards import check_fold_vs_pct_arithmetic

                    for sdk, sdv in data["status_digest"].items():
                        if isinstance(sdv, str):
                            errors.extend(check_fold_vs_pct_arithmetic(sdv, f"{rel}@status_digest.{sdk}"))

                # Phase 14+ Track-1 Retrospective Gate: EALS-XXX accession-to-gene parity against portfolio registry
                if is_p14_plus:
                    _port_csv_p14 = fp.parents[3] / "registries" / "phase4_unified_portfolio.csv"
                    if _port_csv_p14.is_file():
                        import csv as _csv_p14

                        _acc_lbl_p14: dict[str, str] = {}
                        _pid_to_acc_p14: dict[str, str] = {}
                        with _port_csv_p14.open("r", encoding="utf-8", newline="") as _pf14:
                            for _prow in _csv_p14.DictReader(_pf14):
                                _a14 = str(_prow.get("accession_id") or "").strip()
                                _g14 = str(_prow.get("gene_or_drug") or "").strip()
                                _p14id = str(_prow.get("portfolio_id") or "").strip()
                                if _a14 and _g14:
                                    _acc_lbl_p14[_a14] = _g14
                                if _p14id and _a14:
                                    _pid_to_acc_p14[_p14id] = _a14
                        _sub_csv_p14 = fp.parents[3] / "registries" / "subnode_dissection.csv"
                        _acc_extras_p14: dict[str, set[str]] = {
                            "EALS-007": {"SST2", "ST2L"},
                            "EALS-015": {"SCFD1", "G2E3", "ARHGAP5"},
                            "EALS-018": {"C1QA", "C1QB", "C1QC"},
                            "EALS-023": {"PTAR1", "YKT6"},
                        }
                        if _sub_csv_p14.is_file():
                            with _sub_csv_p14.open("r", encoding="utf-8", newline="") as _sf14:
                                for _srow in _csv_p14.DictReader(_sf14):
                                    _spid = str(_srow.get("candidate_id") or _srow.get("portfolio_id") or "").strip()
                                    _sg = str(_srow.get("subnode_gene") or _srow.get("gene_symbol") or "").strip().upper()
                                    _sacc = _pid_to_acc_p14.get(_spid)
                                    if _sacc and _sg:
                                        _acc_extras_p14.setdefault(_sacc, set()).add(_sg)

                        _acc_mention_re = re.compile(r"\b([A-Z][A-Z0-9]{1,11})\s*\((EALS-\d{3})(?!\s*=)[^)]*\)")
                        _acc_assign_re = re.compile(r"\b(EALS-\d{3})\s*=\s*([A-Z][A-Z0-9]{1,11})\b")
                        _is_p19_acc = bool(re.match(r"^phase(?:19|[2-9]\d)_", phase_name))
                        _acc_drug_mention_re = re.compile(r"\b([A-Z][a-z]{3,22}(?:-[A-Za-z0-9]+)?)\s*\((EALS-\d{3})(?!\s*=)[^)]*\)")
                        _acc_drug_pair_re = re.compile(r"\b([A-Z][a-z]{3,22}(?:-[A-Za-z0-9]+)?)\s+(EALS-\d{3})\b")
                        _acc_non_genes = frozenset({"ALS", "FTD", "CSF", "CNS", "RNA", "DNA", "ASO", "SSO", "TIER", "TRACK", "GATE", "DRUG", "GENE", "PASS", "FAIL", "WARN"})
                        _acc_non_drugs = frozenset({
                            "See", "Note", "From", "With", "Both", "Only", "Also", "Over", "Into", "Than", "When", "After",
                            "Under", "Phase", "Tier", "Track", "Drop", "Keep", "Core", "Hold", "Watch", "Drug", "Gene",
                            "Target", "Trial", "Study", "Cohort", "Control", "Active", "Dropped", "Failed", "External",
                            "Standalone", "Systemic", "Oral", "Context", "Benchmark", "Biomarker", "Candidate", "Portfolio",
                            "Regimen", "Comparator", "Monotherapy", "Combination", "Mechanism", "Pathway", "Legacy", "Updated",
                            "Retained", "Excluded", "Parked", "Discovery", "Clinical", "Human", "Spinal", "Cortical", "Motor",
                            "Neuron", "Astrocyte", "Inhibitor", "Activator", "Antagonist", "Agonist", "Modulator", "Prodrug",
                            "Baseline", "Reference", "Direct", "Indirect", "Selective", "Nonselective", "Approved", "Repurposing",
                            "Original", "Prior", "Current", "Proposed", "Versus", "Unlike", "Beside", "Beyond", "Against",
                            "Between", "Across", "Within", "Without", "During", "Before", "Since", "While", "Where", "Which",
                            "Single", "Double", "Triple", "Multi", "Dual", "Paired", "Matched", "Pooled", "Stratified",
                            "Nominal", "Verified", "Locked", "Audited", "Remediated", "Decoupled", "Distinct", "Separate",
                            "Related", "Linked", "Mapped", "Scored", "Ranked", "Rated", "Tested", "Cleared", "Blocked",
                            "Passed", "Null", "Zero", "None", "True", "False", "High", "Low", "Mild", "Severe", "Early", "Late",
                            "Adult", "Fetal", "Mouse", "Rodent", "Primate", "Status", "Entry", "Item", "Record", "Row", "Card",
                            "Monograph", "Dossier", "Summary", "Report", "Table", "Figure", "Check", "Audit", "Review", "Patch",
                            "Word", "Wording", "Precision", "Rationale", "Decision", "Verdict", "Hurdle", "Safety", "Efficacy",
                            "Primary", "Secondary", "Exploratory", "Canonical", "Intrathecal", "Intravenous", "Subcutaneous",
                            "Biallelic", "Heterozygous", "Homozygous", "Sporadic", "Familial", "Bulbar", "Limb", "Cervical",
                            "Thoracic", "Lumbar", "Prefrontal", "Frontal", "Cortex", "Brain", "Cord", "Blood", "Plasma", "Serum",
                        })

                        def _walk_acc_parity(node_a: Any, apath: str = "") -> None:
                            if any(tok in apath for tok in ("self_test", "synthetic", "self_check")):
                                return
                            if isinstance(node_a, str):
                                for m_a in _acc_mention_re.finditer(node_a):
                                    sym_a, acc_a = m_a.group(1), m_a.group(2)
                                    if sym_a in _acc_non_genes or acc_a not in _acc_lbl_p14:
                                        continue
                                    lbl_u = _acc_lbl_p14[acc_a].upper()
                                    if sym_a not in lbl_u and sym_a not in _acc_extras_p14.get(acc_a, set()):
                                        errors.append(
                                            f"ACCESSION_GENE_MISMATCH_IN_WORK_JSON: {rel}@{apath} pairs "
                                            f"{sym_a!r} with {acc_a} (portfolio registry maps {acc_a} -> {_acc_lbl_p14[acc_a]!r})"
                                        )
                                for m_b in _acc_assign_re.finditer(node_a):
                                    acc_b, sym_b = m_b.group(1), m_b.group(2)
                                    if sym_b in _acc_non_genes or acc_b not in _acc_lbl_p14:
                                        continue
                                    lbl_u = _acc_lbl_p14[acc_b].upper()
                                    if sym_b not in lbl_u and sym_b not in _acc_extras_p14.get(acc_b, set()):
                                        errors.append(
                                            f"ACCESSION_GENE_MISMATCH_IN_WORK_JSON: {rel}@{apath} assigns "
                                            f"{acc_b}={sym_b} (portfolio registry maps {acc_b} -> {_acc_lbl_p14[acc_b]!r})"
                                        )
                                if _is_p19_acc:
                                    for _dre in (_acc_drug_mention_re, _acc_drug_pair_re):
                                        for m_d in _dre.finditer(node_a):
                                            drug_d, acc_d = m_d.group(1), m_d.group(2)
                                            if drug_d in _acc_non_drugs or acc_d not in _acc_lbl_p14:
                                                continue
                                            pre_ctx = node_a[max(0, m_d.start() - 24):m_d.start()].lower()
                                            if any(neg in pre_ctx for neg in ("not ", "distinct from ", "decoupled from ", "rather than ", "instead of ")):
                                                continue
                                            lbl_u = _acc_lbl_p14[acc_d].upper()
                                            drug_u = drug_d.upper()
                                            if drug_u not in lbl_u and drug_u not in _acc_extras_p14.get(acc_d, set()):
                                                errors.append(
                                                    f"ACCESSION_GENE_MISMATCH_IN_WORK_JSON: {rel}@{apath} pairs drug "
                                                    f"{drug_d!r} with {acc_d} (portfolio registry maps {acc_d} -> {_acc_lbl_p14[acc_d]!r})"
                                                )
                            elif isinstance(node_a, dict):
                                for k_a, v_a in node_a.items():
                                    _walk_acc_parity(v_a, f"{apath}.{k_a}" if apath else str(k_a))
                            elif isinstance(node_a, list):
                                for i_a, v_a in enumerate(node_a):
                                    _walk_acc_parity(v_a, f"{apath}[{i_a}]")

                        _walk_acc_parity(data)

                    # Phase 14+ Track-2 Retrospective Gates (delegates BH-FDR to consolidated _check_bh_fdr_monotonicity_dict!):
                    #   (a) GENERIC_BH_FDR_MONOTONICITY_VIOLATION: broad q-keys (fdr / *_fdr / q_value) on Phase 14+
                    #   (b) SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR: catches asymptotic Spearman underflow on n=3..8
                    _n_sib_keys = ("n_proteins", "n_pairs", "n_donors", "n_samples", "n")

                    def _walk_p14_stats_gates(node_s: Any, spath: str = "") -> None:
                        if any(tok in spath for tok in ("self_test", "synthetic", "self_check")):
                            return
                        if isinstance(node_s, dict):
                            _check_bh_fdr_monotonicity_dict(
                                node_s, rel, spath, errors,
                                broad_q_keys=True,
                                err_code="GENERIC_BH_FDR_MONOTONICITY_VIOLATION",
                            )
                            for sp_k in ("spearman_p", "p_spearman"):
                                sp_p = node_s.get(sp_k)
                                if isinstance(sp_p, (int, float)) and not isinstance(sp_p, bool) and math.isfinite(float(sp_p)):
                                    for nk in _n_sib_keys:
                                        nv = node_s.get(nk)
                                        if isinstance(nv, int) and not isinstance(nv, bool) and 3 <= nv <= 8:
                                            exact_floor = 2.0 / float(math.factorial(nv))
                                            if float(sp_p) < exact_floor - 1e-12:
                                                errors.append(
                                                    f"SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR: {rel}@{spath} has {sp_k}={sp_p} < "
                                                    f"exact 2/{nv}!={exact_floor:.6g} for {nk}={nv} (use exact_spearman_two_sided_p)"
                                                )
                                            break
                            for k_s, v_s in node_s.items():
                                if isinstance(v_s, (dict, list)):
                                    _walk_p14_stats_gates(v_s, f"{spath}.{k_s}" if spath else str(k_s))
                        elif isinstance(node_s, list):
                            for i_s, v_s in enumerate(node_s):
                                if isinstance(v_s, (dict, list)):
                                    _walk_p14_stats_gates(v_s, f"{spath}[{i_s}]")

                    _walk_p14_stats_gates(data)

                if isinstance(cits, dict):
                    _non_surname = {
                        "healey", "mirocals", "valor", "atlas", "centaur", "phoenix", "jetals", "courage",
                        "lighthouse", "refals", "triage", "answer", "mine", "project", "target", "compass",
                        "beacon", "als", "ftd", "ftld", "nygc", "gtex", "ukb", "gnomad", "clinvar", "ensembl",
                        "gencode", "encode", "reactome", "chembl", "pdb", "pride", "pmid", "pmcid", "doi",
                        "nct", "study", "trial", "cohort", "paper", "ref", "update", "upd", "erratum",
                        "corrigendum", "preprint", "fda", "ema", "clsi", "ich", "treg", "imn", "csf",
                        "pwas", "gwas", "eqtl", "pqtl", "sqtl",
                    }
                    _alias_re = re.compile(r"^([a-z][a-z_]{2,28}?)_?(?:19|20)\d{2}(?:_[a-z0-9_]+)?$")
                    _pm_lk = (citations_lock.get("pmids") or {}) if isinstance(citations_lock, dict) else {}
                    _doi_lk = {dk.lower(): dv for dk, dv in ((citations_lock.get("dois") or {}).items())} if isinstance(citations_lock, dict) else {}

                    def _norm_ascii(s: Any) -> str:
                        t = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode("ascii").lower()
                        return re.sub(r"[^a-z]", "", t)

                    for ck, cv in cits.items():
                        if not isinstance(cv, dict) or cv.get("alias_is_senior_or_consortium") is True:
                            continue
                        am = _alias_re.match(str(ck).lower())
                        if not am:
                            continue
                        pref = am.group(1).strip("_")
                        toks = [t for t in pref.split("_") if t]
                        if not toks or toks[0] in _non_surname or pref in _non_surname:
                            continue
                        pid_k = str(cv.get("pmid") or "").strip()
                        doi_k = str(cv.get("doi") or "").strip().lower()
                        lk_rec = _pm_lk.get(pid_k) or _doi_lk.get(doi_k) or {}
                        fa_raw = str(cv.get("first_author") or lk_rec.get("first_author") or "").strip()
                        if not fa_raw:
                            continue
                        fa_n = _norm_ascii(fa_raw)
                        hay = (
                            fa_n
                            + " "
                            + _norm_ascii(cv.get("authors") or lk_rec.get("authors"))
                            + " "
                            + _norm_ascii(cv.get("senior_author"))
                            + " "
                            + _norm_ascii(cv.get("title") or lk_rec.get("title"))
                        )
                        pref_n = _norm_ascii(pref)
                        if pref_n not in hay and not any(len(t) >= 4 and _norm_ascii(t) in fa_n for t in toks):
                            cit_hygiene_ok = False
                            errors.append(
                                f"CITATION_ALIAS_SURNAME_MISMATCH: {rel}@citations_verified.{ck} alias prefix {pref!r} "
                                f"absent from first_author={fa_raw!r} and title (verify PMID/DOI lock match or set "
                                f"alias_is_senior_or_consortium=True)"
                            )

                # Phase 15+ Wave-1 Retrospective Gates:
                #   (a) UNVERIFIED_DOI_PATCHED_ONTO_LOCKED_PMID: catches memory-guessed DOI attached to a locked PMID whose lock record omits 'doi'
                #   (b) XRAY_LABELED_AS_CRYOEM_IN_PROSE: catches X-ray PDBs co-listed inside 'cryo-EM (...)' prose
                is_p15_plus = bool(re.match(r"^phase(?:1[5-9]|[2-9]\d)_", phase_name))
                if is_p15_plus and isinstance(cits, dict) and isinstance(citations_lock, dict):
                    _pm_lk15 = citations_lock.get("pmids") or {}
                    _doi_lk15 = {dk.lower() for dk in (citations_lock.get("dois") or {})}
                    _live_doi_flags = (
                        "verified_live_ncbi_efetch",
                        "verified_live_ncbi_esummary",
                        "verified_live_crossref",
                        "live_verified",
                        "doi_verified_live",
                    )
                    for ck15, cv15 in cits.items():
                        if not isinstance(cv15, dict):
                            continue
                        pid15 = str(cv15.get("pmid") or "").strip()
                        doi15 = str(cv15.get("doi") or "").strip().lower()
                        if not pid15 or not doi15 or pid15 not in _pm_lk15:
                            continue
                        lk_doi15 = str((_pm_lk15.get(pid15) or {}).get("doi") or "").strip().lower()
                        if doi15 == lk_doi15 or doi15 in _doi_lk15:
                            continue
                        if not any(cv15.get(fl) is True for fl in _live_doi_flags):
                            cit_hygiene_ok = False
                            errors.append(
                                f"UNVERIFIED_DOI_PATCHED_ONTO_LOCKED_PMID: {rel}@citations_verified.{ck15} attaches "
                                f"unlocked doi={doi15!r} onto locked pmid={pid15} (lock doi={lk_doi15!r}) without a "
                                f"live API verification flag"
                            )
                if is_p15_plus:
                    # Phase 15+ MALFORMED_PMCID_FORMAT on screen_inventory items
                    _si15 = data.get("screen_inventory")
                    if isinstance(_si15, list):
                        for _si_i, _si_r in enumerate(_si15):
                            if isinstance(_si_r, dict):
                                _si_pmc = str(_si_r.get("pmcid") or "").strip()
                                if _si_pmc and not re.fullmatch(r"PMC\d+", _si_pmc):
                                    errors.append(
                                        f"MALFORMED_PMCID_FORMAT: {rel}@screen_inventory[{_si_i}] has invalid pmcid={_si_pmc!r} (expected ^PMC\\d+$)"
                                    )

                    # Phase 15+ Wave-5 Retrospective Synthesis License-Firewall Completeness Gates:
                    #   (a) SYNTHESIS_LICENSE_FIREWALL_DISK_DRIFT: reported staged-file total must match actual on-disk staging dir count.
                    #   (b) SYNTHESIS_LICENSE_FIREWALL_MISSING_QUARANTINE: every sibling wave non-CC-BY/fail-closed asset must be quarantined.
                    _lf15 = data.get("license_firewall")
                    if isinstance(_lf15, dict):
                        _q_list15 = _lf15.get("non_cc_by_local_only_quarantines")
                        _q_decl15 = _lf15.get("n_non_cc_by_local_only_quarantines")
                        if isinstance(_q_list15, list) and isinstance(_q_decl15, int) and not isinstance(_q_decl15, bool):
                            if _q_decl15 != len(_q_list15):
                                errors.append(
                                    f"SYNTHESIS_LICENSE_FIREWALL_MISSING_QUARANTINE: {rel}@license_firewall declares "
                                    f"n_non_cc_by_local_only_quarantines={_q_decl15} vs len(list)={len(_q_list15)}"
                                )
                        _root15 = fp.parent.parent.parent.parent
                        _m_pnum15 = re.match(r"^phase(\d+)_", phase_name)
                        _stage_dirs15 = sorted((_root15 / "data").glob(f"expansion_*_p{_m_pnum15.group(1)}")) if _m_pnum15 and (_root15 / "data").is_dir() else []
                        if len(_stage_dirs15) == 1 and _stage_dirs15[0].is_dir():
                            _disk_n15 = sum(
                                1 for _dp in _stage_dirs15[0].rglob("*")
                                if _dp.is_file() and not _dp.name.upper().endswith("MANIFEST.CSV")
                            )
                            _rep_n15 = _lf15.get("n_staged_files_on_disk_total")
                            if _rep_n15 is None:
                                _rep_n15 = _lf15.get("n_staged_files_verified")
                            if isinstance(_rep_n15, int) and not isinstance(_rep_n15, bool) and _rep_n15 != _disk_n15:
                                errors.append(
                                    f"SYNTHESIS_LICENSE_FIREWALL_DISK_DRIFT: {rel}@license_firewall reports {_rep_n15} staged files "
                                    f"vs {_disk_n15} actual non-manifest files on disk under {_stage_dirs15[0].relative_to(_root15).as_posix()} "
                                    f"(walk full staging dir on disk, not Wave 0 manifest alone)"
                                )
                            # Phase 19+ Wave-4 Retrospective Gate: PROPOSED_PDB_MISSING_ON_DISK
                            # Cross-checks every RCSB_PDB ID in ballot_summary.proposed_new_datasets against staged
                            # *.cif*/*.pdb* files on disk and rejects (+N) ellipsis shorthand on PDB lists.
                            if _m_pnum15 and int(_m_pnum15.group(1)) >= 19:
                                _bsum19 = data.get("ballot_summary")
                                _pds19 = _bsum19.get("proposed_new_datasets") if isinstance(_bsum19, dict) else None
                                if isinstance(_pds19, list):
                                    _disk_pdbs19 = {
                                        _dp.name.split(".")[0].upper()
                                        for _dp in _stage_dirs15[0].rglob("*")
                                        if _dp.is_file() and (".cif" in _dp.name.lower() or ".pdb" in _dp.name.lower())
                                    }
                                    for _ds_i, _ds_row in enumerate(_pds19):
                                        if not isinstance(_ds_row, dict):
                                            continue
                                        _acc_s = str(_ds_row.get("accession") or _ds_row.get("accession_or_doi") or "")
                                        if "RCSB_PDB:" not in _acc_s.upper() and "PDB:" not in _acc_s.upper():
                                            continue
                                        if re.search(r"\(\+\d+\)", _acc_s):
                                            errors.append(
                                                f"PROPOSED_PDB_MISSING_ON_DISK: {rel}@ballot_summary.proposed_new_datasets[{_ds_i}] "
                                                f"uses truncated ellipsis shorthand in {_acc_s!r} (enumerate all staged PDB IDs dynamically from disk)"
                                            )
                                        _listed_pdbs = sorted(set(re.findall(r"\b([0-9][A-Z0-9]{3})\b", _acc_s.upper())))
                                        _missing_pdbs = [p for p in _listed_pdbs if p not in _disk_pdbs19]
                                        if _missing_pdbs:
                                            errors.append(
                                                f"PROPOSED_PDB_MISSING_ON_DISK: {rel}@ballot_summary.proposed_new_datasets[{_ds_i}] "
                                                f"lists PDB ID(s) {_missing_pdbs} absent from {_stage_dirs15[0].relative_to(_root15).as_posix()} "
                                                f"(derive proposed PDB manifests dynamically from staged *.cif* files on disk)"
                                            )
                        _q_blob15 = json.dumps(_q_list15 if _q_list15 is not None else [], ensure_ascii=False).lower()

                        def _check_sib_non_cc_by(obj_s: Any, sib_name: str, path_s: str = "", p_key: str = "", gp_key: str = "") -> None:
                            if any(tok in path_s.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                                return
                            if isinstance(obj_s, dict):
                                if obj_s.get("is_non_cc_by_nc_or_nd") is True:
                                    _id_cands: list[str] = []
                                    for _ik in ("screen_id", "accession", "pmid", "pmcid", "doi", "filename", "dataset_id"):
                                        _iv = str(obj_s.get(_ik) or "").strip()
                                        if _iv:
                                            _id_cands.append(_iv)
                                    _ctx_key = p_key if p_key and p_key.lower() not in ("license", "license_audit") else gp_key
                                    if _ctx_key and not _ctx_key.startswith("["):
                                        _id_cands.append(_ctx_key)
                                        for _m_id in re.findall(r"(?:PMC\d+|GSE\d+|10\.\d{4,9}/\S+)", _ctx_key, re.IGNORECASE):
                                            _id_cands.append(_m_id)
                                    if _id_cands and not any(c.lower() in _q_blob15 for c in _id_cands):
                                        errors.append(
                                            f"SYNTHESIS_LICENSE_FIREWALL_MISSING_QUARANTINE: {rel}@license_firewall omits sibling "
                                            f"is_non_cc_by_nc_or_nd=True asset {_id_cands[0]!r} from {sib_name}@{path_s}"
                                        )
                                for _sk, _sv in obj_s.items():
                                    if isinstance(_sv, (dict, list)):
                                        _check_sib_non_cc_by(_sv, sib_name, f"{path_s}.{_sk}" if path_s else str(_sk), str(_sk), p_key)
                            elif isinstance(obj_s, list):
                                for _si, _sv in enumerate(obj_s):
                                    if isinstance(_sv, (dict, list)):
                                        _check_sib_non_cc_by(_sv, sib_name, f"{path_s}[{_si}]", f"[{_si}]", p_key)

                        for _sib_fp in sorted(fp.parent.glob("*.json")):
                            if _sib_fp.name == fp.name:
                                continue
                            try:
                                _sib_data = json.loads(_sib_fp.read_text(encoding="utf-8"))
                            except Exception:
                                continue
                            if isinstance(_sib_data, dict):
                                _check_sib_non_cc_by(_sib_data, _sib_fp.name)

                # Phase 16+ Wave-1 Retrospective Structural Gates:
                #   (a) QUARANTINED_CONTROL_MATCHED_KEY_CONFLICT: quarantined/mismatched control section must not emit matched_delta_* keys.
                #   (b) OUTLIER_LOF_CLAIMED_CONSTRAINED: gnomAD outlier_lof (LOEUF >= 1.0) record must not claim "strongly LoF-constrained".
                is_p16_plus = bool(re.match(r"^phase(?:1[6-9]|[2-9]\d)_", phase_name))
                if is_p16_plus:
                    def _has_ctrl_quarantine(node: Any) -> bool:
                        if isinstance(node, dict):
                            if node.get("control_ip_vs_in_mismatched") is True:
                                return True
                            ve = str(node.get("verdict_enum") or "")
                            if ve.endswith("_MISMATCH_CONFOUNDED") or ve.endswith("_QUARANTINED"):
                                return True
                            return any(_has_ctrl_quarantine(v) for v in node.values())
                        if isinstance(node, list):
                            return any(_has_ctrl_quarantine(v) for v in node)
                        return False

                    def _find_matched_delta_keys(node: Any, pth: str) -> None:
                        if isinstance(node, dict):
                            for kk, vv in node.items():
                                subp = f"{pth}.{kk}" if pth else str(kk)
                                if isinstance(kk, str) and kk.startswith("matched_delta_"):
                                    errors.append(
                                        f"QUARANTINED_CONTROL_MATCHED_KEY_CONFLICT: {rel}@{subp} uses 'matched_delta_*' inside a "
                                        f"control-mismatch quarantined section (rename to 'quarantined_delta_*')"
                                    )
                                _find_matched_delta_keys(vv, subp)
                        elif isinstance(node, list):
                            for ii, vv in enumerate(node):
                                _find_matched_delta_keys(vv, f"{pth}[{ii}]")

                    _part_scopes = [(pk, pv) for pk, pv in data.items() if isinstance(pv, dict) and pk.startswith("part")]
                    if not _part_scopes:
                        _part_scopes = [("", data)]
                    for _pk, _pv in _part_scopes:
                        if _has_ctrl_quarantine(_pv):
                            _find_matched_delta_keys(_pv, _pk)

                    _con_claim_re = re.compile(r"\b(?:strongly\s+LoF[- ]constrained|LoF[- ]intolerant\s+in\s+gnomAD)\b", re.I)

                    def _is_outlier_lof_high(node: Any) -> bool:
                        if not isinstance(node, dict):
                            return False
                        _fl = node.get("constraint_flags")
                        _is_ol = (node.get("is_outlier_lof_flagged") is True) or (isinstance(_fl, list) and "outlier_lof" in _fl)
                        _loeuf = node.get("lof_oe_ci_upper_loeuf")
                        if _loeuf is None:
                            _loeuf = node.get("loeuf")
                        return bool(_is_ol and isinstance(_loeuf, (int, float)) and not isinstance(_loeuf, bool) and float(_loeuf) >= 1.0)

                    def _walk_outlier_lof(node: Any, pth: str = "") -> None:
                        if any(tok in pth.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                            return
                        if isinstance(node, dict):
                            has_ol_here = _is_outlier_lof_high(node) or any(
                                _is_outlier_lof_high(v)
                                or (isinstance(v, dict) and any(_is_outlier_lof_high(vv) for vv in v.values()))
                                for v in node.values()
                            )
                            if has_ol_here:
                                for kk, vv in node.items():
                                    if isinstance(vv, str):
                                        m_cl = _con_claim_re.search(vv)
                                        if m_cl:
                                            pre_cl = vv[max(0, m_cl.start() - 20):m_cl.start()].lower()
                                            if not re.search(r"\b(?:not|no|never)\s+$", pre_cl):
                                                errors.append(
                                                    f"OUTLIER_LOF_CLAIMED_CONSTRAINED: {rel}@{pth}.{kk} claims "
                                                    f"{m_cl.group(0)!r} despite gnomAD outlier_lof flag with LOEUF >= 1.0"
                                                )
                            for kk, vv in node.items():
                                if isinstance(vv, (dict, list)):
                                    _walk_outlier_lof(vv, f"{pth}.{kk}" if pth else str(kk))
                        elif isinstance(node, list):
                            for ii, vv in enumerate(node):
                                if isinstance(vv, (dict, list)):
                                    _walk_outlier_lof(vv, f"{pth}[{ii}]")

                    _walk_outlier_lof(data)

                    # Phase 16+ Wave-2 Retrospective Structural Gates:
                    #   (c) EXACT_ZERO_PVAL_OR_FDR_LEAK: catches round(p, 6) collapsing tiny finite p/FDR to exact 0.0
                    #   (d) LEXICOGRAPHIC_TIME_RANGE_INVERSION (list form): catches unsorted HH:MM lists under *pmi*/*range* keys
                    _hhmm_re = re.compile(r"^(\d{1,2}):(\d{2})$")

                    def _walk_p16_w2_gates(node_w2: Any, pth_w2: str = "") -> None:
                        if any(tok in pth_w2.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                            return
                        if isinstance(node_w2, dict):
                            # Phase 16+ Wave-3 Retrospective Gate: every 3D interface_audit must partition 100% of polymer chains
                            _ch_list = node_w2.get("chains")
                            _ia_blk = node_w2.get("interface_audit")
                            if (
                                isinstance(_ch_list, list)
                                and _ch_list
                                and all(isinstance(c, str) for c in _ch_list)
                                and isinstance(_ia_blk, dict)
                                and isinstance(_ia_blk.get("chain_groups_compared"), dict)
                            ):
                                _cgc = _ia_blk["chain_groups_compared"]
                                _g1 = _cgc.get("group1")
                                _g2 = _cgc.get("group2")
                                if isinstance(_g1, list) and isinstance(_g2, list):
                                    _all_ch = {str(c) for c in _ch_list}
                                    _s1 = {str(c) for c in _g1 if isinstance(c, str)}
                                    _s2 = {str(c) for c in _g2 if isinstance(c, str)}
                                    _excl = {str(c) for c in (_ia_blk.get("excluded_non_interface_chains") or []) if isinstance(c, str)}
                                    _miss = sorted(_all_ch - (_s1 | _s2 | _excl))
                                    _ovl = sorted(_s1 & _s2)
                                    if _miss or _ovl:
                                        errors.append(
                                            f"INCOMPLETE_CHAIN_PARTITION_IN_IFACE_AUDIT: {rel}@{pth_w2} chains={sorted(_all_ch)} "
                                            f"not cleanly partitioned by interface_audit.chain_groups_compared "
                                            f"(missing={_miss}, overlap={_ovl}; partition all polymer chains by entity signature)"
                                        )
                            for kk, vv in node_w2.items():
                                subp = f"{pth_w2}.{kk}" if pth_w2 else str(kk)
                                kl = str(kk).lower()
                                if isinstance(vv, (int, float)) and not isinstance(vv, bool) and vv == 0.0:
                                    if (
                                        (kl.endswith(("_p", "_pval", "_pvalue", "_fdr", "_padj", "_qval", "_q_bh"))
                                         or kl in ("p", "p_val", "p_value", "p_val_adj", "padj", "fdr", "bh_fdr", "q_value", "q_bh"))
                                        and not kl.startswith(("n_", "count_", "delta_", "diff_", "min_"))
                                        and "floor" not in kl
                                    ):
                                        errors.append(
                                            f"EXACT_ZERO_PVAL_OR_FDR_LEAK: {rel}@{subp}=0.0 "
                                            f"(preserve finite small p/FDR in scientific notation or clamp to explicit floor; never round to 0.0)"
                                        )
                                elif isinstance(vv, list) and len(vv) >= 2 and ("pmi" in kl or "range" in kl):
                                    if all(isinstance(x, str) and _hhmm_re.match(x.strip()) for x in vv):
                                        mins = [
                                            int(_hhmm_re.match(x.strip()).group(1)) * 60 + int(_hhmm_re.match(x.strip()).group(2))  # type: ignore[union-attr]
                                            for x in vv
                                        ]
                                        if any(mins[i] > mins[i + 1] for i in range(len(mins) - 1)):
                                            errors.append(
                                                f"LEXICOGRAPHIC_TIME_RANGE_INVERSION: {rel}@{subp}={vv!r} "
                                                f"is not sorted chronologically (sort HH:MM strings by total minutes)"
                                            )
                                if isinstance(vv, (dict, list)):
                                    _walk_p16_w2_gates(vv, subp)
                        elif isinstance(node_w2, list):
                            for ii, vv in enumerate(node_w2):
                                if isinstance(vv, (dict, list)):
                                    _walk_p16_w2_gates(vv, f"{pth_w2}[{ii}]")

                    _walk_p16_w2_gates(data)

                    # Phase 16+ Wave-4 Retrospective JSON & Ballot-MD Gates:
                    #   (a) MIXED_YEAR_TYPE_IN_CITATIONS_VERIFIED: catches mixed str vs int typing on citations_verified[*].year
                    #   (b) BALLOT_MD_MISSING_VERIFIED_PMID: ensures every citations_verified PMID is cited in companion ballot_markdown
                    _cits_w4 = data.get("citations_verified")
                    if isinstance(_cits_w4, dict) and _cits_w4:
                        _yr_types = {
                            type(v.get("year")).__name__
                            for v in _cits_w4.values()
                            if isinstance(v, dict) and v.get("year") is not None
                        }
                        if len(_yr_types) > 1:
                            errors.append(
                                f"MIXED_YEAR_TYPE_IN_CITATIONS_VERIFIED: {rel}@citations_verified mixes year types "
                                f"{sorted(_yr_types)} (normalize all non-null citation years to uniform int)"
                            )
                        _meta_w4 = data.get("_meta")
                        _bmd_rel = _meta_w4.get("ballot_markdown") if isinstance(_meta_w4, dict) else None
                        if isinstance(_bmd_rel, str) and _bmd_rel.strip():
                            _bmd_fp = fp.parents[3] / _bmd_rel
                            if _bmd_fp.is_file():
                                _bmd_txt = _bmd_fp.read_text(encoding="utf-8")
                                _md_pmids = set(re.findall(r"PMID:(\d+)", _bmd_txt))
                                _cv_pmids = {
                                    str(v["pmid"]).strip()
                                    for v in _cits_w4.values()
                                    if isinstance(v, dict) and str(v.get("pmid") or "").strip().isdigit()
                                }
                                _miss_md = sorted(_cv_pmids - _md_pmids)
                                if _miss_md:
                                    errors.append(
                                        f"BALLOT_MD_MISSING_VERIFIED_PMID: {_bmd_rel} omits {len(_miss_md)} citations_verified "
                                        f"PMID(s) ({_miss_md[:8]}) cited in {rel} (render primary_citations inline for full parity)"
                                    )

                    # Phase 19+ Wave-1 Retrospective JSON Gate:
                    #   FAILING_GATE_NONNULL_KINETICS: failing expression-gate records must null out ALL raw & centered kinetic half-life fields.
                    is_p19_plus = bool(re.match(r"^phase(?:19|[2-9]\d)_", phase_name))
                    if is_p19_plus:
                        def _walk_p19_kinetics(node_19: Any, pth_19: str = "") -> None:
                            if any(tok in pth_19.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate")):
                                return
                            if isinstance(node_19, dict):
                                _fail_gates = [
                                    k for k, v in node_19.items()
                                    if isinstance(k, str) and k.startswith("passes_expr_gate") and v is False
                                ]
                                if _fail_gates:
                                    _bad_kin: list[str] = []
                                    for kk, vv in node_19.items():
                                        if not isinstance(kk, str):
                                            continue
                                        if kk.startswith(("ctrl_hl_", "tdpkd_hl_", "delta_log2_hl_")) and vv is not None:
                                            _bad_kin.append(f"{kk}={vv!r}")
                                        elif kk in ("ctrl_rep_hls_h", "tdpkd_rep_hls_h") and isinstance(vv, list) and len(vv) > 0:
                                            _bad_kin.append(f"{kk}={vv!r}")
                                    if _bad_kin:
                                        errors.append(
                                            f"FAILING_GATE_NONNULL_KINETICS: {rel}@{pth_19 or '<root>'} has {_fail_gates[0]}=False "
                                            f"yet retains non-null kinetic field(s) {_bad_kin[:5]} "
                                            f"(null out all raw and centered half-life/delta_log2_hl fields when expression gating fails)"
                                        )
                                for kk, vv in node_19.items():
                                    if isinstance(vv, (dict, list)):
                                        _walk_p19_kinetics(vv, f"{pth_19}.{kk}" if pth_19 else str(kk))
                            elif isinstance(node_19, list):
                                for ii, vv in enumerate(node_19):
                                    if isinstance(vv, (dict, list)):
                                        _walk_p19_kinetics(vv, f"{pth_19}[{ii}]")

                        _walk_p19_kinetics(data)

                        # Phase 19+ Wave-3 Retrospective JSON Gates:
                        #   (a) EMPTY_NESTED_DICT_IN_WORK_JSON: catches silent {} lookups on single-target upstream/API dicts.
                        #   (b) INLINE_PMID_MISSING_IN_CITATIONS_VERIFIED: enforces reverse citation closure (body PMIDs -> citations_verified).
                        def _walk_p19_empty_dicts(node_ed: Any, pth_ed: str = "") -> None:
                            if any(tok in pth_ed.lower() for tok in ("self_test", "synthetic", "self_check", "calibration_gate", "_meta")):
                                return
                            if isinstance(node_ed, dict):
                                for kk, vv in node_ed.items():
                                    subp = f"{pth_ed}.{kk}" if pth_ed else str(kk)
                                    kl = str(kk).lower()
                                    if isinstance(vv, dict):
                                        if len(vv) == 0:
                                            if not kl.endswith(("_expected_empty", "_optional_empty")):
                                                errors.append(
                                                    f"EMPTY_NESTED_DICT_IN_WORK_JSON: {rel}@{subp} is an empty dict {{}} "
                                                    f"(verify upstream/API key name or suffix *_expected_empty if intentionally empty)"
                                                )
                                        else:
                                            _walk_p19_empty_dicts(vv, subp)
                                    elif isinstance(vv, list):
                                        _walk_p19_empty_dicts(vv, subp)
                            elif isinstance(node_ed, list):
                                for ii, vv in enumerate(node_ed):
                                    if isinstance(vv, (dict, list)):
                                        _walk_p19_empty_dicts(vv, f"{pth_ed}[{ii}]")

                        _walk_p19_empty_dicts(data)

                        if isinstance(_cits_w4, dict) and _cits_w4:
                            _cv_pmids_19: set[str] = set()
                            for _ck19, _cv19 in _cits_w4.items():
                                _km19 = re.search(r"PMID[:_ ]?(\d{6,9})", str(_ck19), flags=re.IGNORECASE)
                                if _km19:
                                    _cv_pmids_19.add(_km19.group(1))
                                if isinstance(_cv19, dict):
                                    for _pfk in ("pmid", "pmid_live_verified", "pubmed_id_pending_cp4a_lock"):
                                        _pv19 = str(_cv19.get(_pfk) or "").strip()
                                        if _pv19.isdigit():
                                            _cv_pmids_19.add(_pv19)
                            _body_19 = {
                                _bk: _bv
                                for _bk, _bv in data.items()
                                if _bk not in ("citations_verified", "calibration_gate", "_meta")
                            }
                            _inline_pmids_19 = set(re.findall(r"\bPMID:(\d{6,9})\b", json.dumps(_body_19)))
                            _missing_inline_19 = sorted(_inline_pmids_19 - _cv_pmids_19)
                            if _missing_inline_19:
                                errors.append(
                                    f"INLINE_PMID_MISSING_IN_CITATIONS_VERIFIED: {rel} cites inline PMID(s) "
                                    f"{_missing_inline_19[:8]} absent from citations_verified "
                                    f"(resolve and include every inline PMID in citations_verified for bidirectional parity)"
                                )

                    # Phase 25+ Wave-2, Wave-3 & Wave-4 Retrospective JSON Gates:
                    #   Wave-2 (all Phase 25+):
                    #     (a) BELOW_FLOOR_CPM_RATIO: disallow non-null *_cpm_ratio when all sibling *_cpm values are < 1.0 CPM.
                    #     (b) UNGROUNDED_AD_HOC_LIABILITY_SCORE: block toy 0-100 / *_liability_score blocks lacking canonical 5-dim provenance.
                    #   Wave-3:
                    #     (c) PROSE_NULL_FALLBACK_LEAK (all Phase 25+): catch literal P=null / p=null / beta=null / (null) dict-key misses in prose.
                    #     (d) CITATION_MISSING_PUB_TYPES (Phase 25 Wave 3+ / Phase 26+): require non-empty pub_types on PMID citations_verified entries.
                    #     (e) UNLABELED_PREPRINT_DOI (Phase 25 Wave 3+ / Phase 26+): require explicit preprint_status / UNREFEREED_PREPRINT on preprint DOI dicts.
                    #   Wave-4 (Phase 25 Wave 4+ / Phase 26+):
                    #     (f) SYNTHESIS_PROSE_PMID_MISSING_FROM_CV: verify every PubMed/PMID cited in synthesis/ballot prose exists in citations_verified (excluding explicitly reconciled errata/deleted UIDs).
                    #     (g) CONFERENCE_ABSTRACT_MISLABELED_JOURNAL_ARTICLE: block AAIC/CONFERENCE_ABSTRACT_ONLY entries mislabeled as Journal Article without Conference/Abstract tag.
                    is_p25_plus = bool(re.match(r"^phase(?:2[5-9]|[3-9]\d)_", phase_name))
                    is_p25_w3_plus = is_p25_plus and (
                        not phase_name.startswith("phase25_")
                        or not fp.name.lower().startswith(("wave0_", "wave1_", "wave2_"))
                    )
                    is_p25_w4_plus = is_p25_plus and (
                        not phase_name.startswith("phase25_")
                        or not fp.name.lower().startswith(("wave0_", "wave1_", "wave2_", "wave3_"))
                    )
                    if is_p25_plus:
                        _prose_null_re = re.compile(
                            r"(?<![A-Za-z0-9_])(?:p|q|fdr|padj|beta|or|hr|rr|rho|drr|l2fc)\s*=\s*null\b|\(\s*null\s*\)",
                            re.I,
                        )
                        _conf_abs_doi_re = re.compile(r"^10\.1002/alz\d+_", re.I)

                        if is_p25_w3_plus and isinstance(cits, dict):
                            for ck, cv in cits.items():
                                if isinstance(cv, dict) and (str(ck).startswith(("PMID_", "PubMed_")) or str(cv.get("pmid") or cv.get("pmid_live_verified") or "").strip()):
                                    pts = cv.get("pub_types")
                                    if not isinstance(pts, list) or not any(str(x or "").strip() for x in pts):
                                        errors.append(
                                            f"CITATION_MISSING_PUB_TYPES: {rel}@citations_verified.{ck} missing non-empty pub_types list "
                                            f"(preserve PubMed PublicationTypeList to distinguish conference abstracts & reviews)"
                                        )
                                    elif is_p25_w4_plus:
                                        _doi_cv = str(cv.get("doi") or "").strip()
                                        _is_conf_cv = bool(_conf_abs_doi_re.match(_doi_cv)) or (
                                            str(cv.get("doc_class_3tier") or "").strip() == "CONFERENCE_ABSTRACT_ONLY"
                                        )
                                        if _is_conf_cv:
                                            _pts_low = [str(x or "").strip().lower() for x in pts if str(x or "").strip()]
                                            if ("journal article" in _pts_low) and not any(
                                                ("abstract" in p or "conference" in p or "meeting" in p) for p in _pts_low
                                            ):
                                                errors.append(
                                                    f"CONFERENCE_ABSTRACT_MISLABELED_JOURNAL_ARTICLE: {rel}@citations_verified.{ck} "
                                                    f"has conference-abstract DOI/class ({_doi_cv or cv.get('doc_class_3tier')}) "
                                                    f"but pub_types={pts!r} labels it 'Journal Article' without Conference/Abstract tag"
                                                )

                        if is_p25_w4_plus and isinstance(cits, dict) and any(
                            tok in fp.name.lower() for tok in ("synthesis", "ballot")
                        ):
                            _cv_pmids_25: set[str] = set()
                            for ck, cv in cits.items():
                                _m_ck = re.match(r"^(?:PMID|PubMed)_(\d{6,9})$", str(ck))
                                if _m_ck:
                                    _cv_pmids_25.add(_m_ck.group(1))
                                if isinstance(cv, dict):
                                    for _pk in ("pmid", "pmid_live_verified"):
                                        _pv = str(cv.get(_pk) or "").strip()
                                        if _pv.isdigit():
                                            _cv_pmids_25.add(_pv)
                            _reconciled_non_cv_25: set[str] = set()
                            _reconcile_keys_25 = frozenset({
                                "erratum_pmid",
                                "pending_wave5_lock_erratum_pmids",
                                "deleted_or_unreleased_ncbi_pmids",
                                "reconciled_non_indexed_pmids",
                                "phase25_deleted_or_unreleased_ncbi_uid_reconciled",
                                "reconciled_deleted_or_unreleased_pmids",
                            })

                            def _collect_reconciled_25(nd: Any) -> None:
                                if isinstance(nd, dict):
                                    for rk, rv in nd.items():
                                        if rk in _reconcile_keys_25:
                                            _reconciled_non_cv_25.update(re.findall(r"\b(\d{6,9})\b", json.dumps(rv)))
                                        elif isinstance(rv, (dict, list)):
                                            _collect_reconciled_25(rv)
                                elif isinstance(nd, list):
                                    for item in nd:
                                        if isinstance(item, (dict, list)):
                                            _collect_reconciled_25(item)

                            _collect_reconciled_25(data)
                            _body_25 = {
                                _bk: _bv
                                for _bk, _bv in data.items()
                                if _bk not in ("citations_verified", "calibration_gate", "_meta")
                            }
                            _prose_pmids_25 = set(
                                re.findall(r"\b(?:PubMed\s+|PMID:?\s*)(\d{6,9})\b", json.dumps(_body_25))
                            )
                            _missing_prose_25 = sorted(_prose_pmids_25 - _cv_pmids_25 - _reconciled_non_cv_25)
                            if _missing_prose_25:
                                errors.append(
                                    f"SYNTHESIS_PROSE_PMID_MISSING_FROM_CV: {rel} cites PubMed/PMID(s) "
                                    f"{_missing_prose_25[:8]} in synthesis prose absent from citations_verified "
                                    f"(extract both pmid and pmid_live_verified via carbon_als.io_guards.extract_verified_pmid)"
                                )

                        def _walk_p25_w2_guards(node_25: Any, pth_25: str = "") -> None:
                            pl = pth_25.lower()
                            if any(tok in pl for tok in ("self_test", "synthetic", "self_check", "calibration_gate", "_meta")):
                                return
                            if isinstance(node_25, str):
                                _m_null = _prose_null_re.search(node_25)
                                if _m_null:
                                    errors.append(
                                        f"PROSE_NULL_FALLBACK_LEAK: {rel}@{pth_25} contains unresolved null fallback token "
                                        f"{_m_null.group(0)!r} (check dict key spelling / interpolation)"
                                    )
                                return
                            if isinstance(node_25, dict):
                                ks_25 = set(node_25.keys())
                                ratio_ks = [
                                    k for k in ks_25
                                    if isinstance(k, str) and k.endswith("_cpm_ratio")
                                    and isinstance(node_25.get(k), (int, float)) and not isinstance(node_25.get(k), bool)
                                ]
                                cpm_vals = [
                                    float(node_25[k]) for k in ks_25
                                    if isinstance(k, str) and k.endswith("_cpm")
                                    and isinstance(node_25.get(k), (int, float)) and not isinstance(node_25.get(k), bool)
                                ]
                                if ratio_ks and cpm_vals and max(cpm_vals) < 1.0:
                                    errors.append(
                                        f"BELOW_FLOOR_CPM_RATIO: {rel}@{pth_25 or '<root>'} emits non-null {ratio_ks} "
                                        f"with max sibling *_cpm={max(cpm_vals):.3f} < 1.0 CPM floor (emit null instead of dividing noise)"
                                    )
                                if is_p25_w3_plus and "citations_verified" not in pl and "study_design_context" not in pl:
                                    for d_k in ("doi", "preprint_doi", "green_preprint_doi"):
                                        dv_raw = node_25.get(d_k)
                                        if isinstance(dv_raw, str) and _is_preprint_doi(dv_raw.strip()):
                                            has_pre_tag = any(
                                                (isinstance(k2, str) and "preprint_status" in k2.lower() and bool(node_25.get(k2)))
                                                or (isinstance(v2, str) and "UNREFEREED_PREPRINT" in v2)
                                                for k2, v2 in node_25.items()
                                            )
                                            if not has_pre_tag:
                                                errors.append(
                                                    f"UNLABELED_PREPRINT_DOI: {rel}@{pth_25}.{d_k}={dv_raw!r} lacks explicit "
                                                    f"preprint_status / UNREFEREED_PREPRINT marker"
                                                )
                                if "status_digest" not in pl and "ballot" not in pl:
                                    _canon_liab = {
                                        "dimensions", "rubric_version", "dim1_genetic_constraint",
                                        "scored_dimensions", "liability_rubric_mode", "ballot_rubric_mode",
                                    }
                                    for kk, vv in node_25.items():
                                        if (
                                            isinstance(kk, str)
                                            and ("liability_score" in kk or kk.endswith("_score_0_100"))
                                            and isinstance(vv, (int, float)) and not isinstance(vv, bool)
                                            and not (_canon_liab & ks_25)
                                        ):
                                            errors.append(
                                                f"UNGROUNDED_AD_HOC_LIABILITY_SCORE: {rel}@{pth_25}.{kk}={vv} "
                                                f"lacks canonical score_gene_liability_5dim provenance keys "
                                                f"(use symmetric raw dimensions or score_gene_liability_5dim)"
                                            )
                                for kk, vv in node_25.items():
                                    if isinstance(vv, (dict, list, str)):
                                        _walk_p25_w2_guards(vv, f"{pth_25}.{kk}" if pth_25 else str(kk))
                            elif isinstance(node_25, list):
                                for ii, vv in enumerate(node_25):
                                    if isinstance(vv, (dict, list, str)):
                                        _walk_p25_w2_guards(vv, f"{pth_25}[{ii}]")

                        _walk_p25_w2_guards(data)
        if re.match(r"^phase(?:2[7-9]|[3-9]\d)[a-z]?_", phase_name):
            _scan_spearman_and_fastq_hygiene(data, rel, errors, enforce_fastq_hygiene=True)
        jargon_re = re.compile(r"\b(?:Rule\s*[0-9]+|Guard\s*[A-Z])\b")
        sd = data.get("status_digest")
        dig_jargon_ok = True
        if isinstance(sd, dict):
            for dk, dv in sd.items():
                if isinstance(dv, str) and jargon_re.search(dv):
                    dig_jargon_ok = False
                    errors.append(f"DIGEST_WORKFLOW_JARGON: {rel}@status_digest.{dk} contains internal workflow jargon ({dv[:80]})")
        if cit_ok and cit_hygiene_ok and dig_jargon_ok:
            contracts_checked["wave4_guards"] += 1


def audit_work_outputs(
    root: Path,
    *,
    scope: str = "active",
    strict_mtime: bool = False,
    mtime_tolerance_s: float = 1.0,
    phases: set[int] | None = None,
    since_phase: int | None = None,
    exclude_phases: set[int] | None = None,
    include_frozen_mtime: bool = False,
) -> dict[str, Any]:
    """Audit all scoped work/*/outputs/*.json, phase6+ scripts AST lint, and cache JSONs; returns structured report dict."""
    work_root = root / "work"
    src_root = root / "src"
    scoped = _collect_scoped_outputs(work_root, scope, phases=phases, since_phase=since_phase, exclude_phases=exclude_phases)
    ast_cache: dict[Path, tuple[str, ast.AST]] = {}
    producers = _index_script_producers(
        work_root,
        src_root,
        phases=phases,
        since_phase=since_phase,
        exclude_phases=exclude_phases,
        skip_phases=frozenset() if include_frozen_mtime else FROZEN_MTIME_PHASES,
        ast_cache=ast_cache,
    )

    errors: list[str] = []
    stale: list[dict[str, Any]] = []
    legacy_notes: list[str] = []
    contracts_checked = {
        "alphagenome_files": 0,
        "offtarget_files": 0,
        "cache_files": 0,
        "phase6_scripts_linted": 0,
        "adversarial_ledgers": 0,
        "wave3_hybrids": 0,
        "wave4_guards": 0,
    }
    lock_fp = root / "schemas" / "verified_citations_lock.json"
    citations_lock = json.loads(lock_fp.read_text(encoding="utf-8")) if lock_fp.is_file() else None
    if isinstance(citations_lock, dict) and isinstance(citations_lock.get("ncts"), dict):
        for _nct_id, _nct_rec in sorted(citations_lock["ncts"].items()):
            if not isinstance(_nct_rec, dict):
                continue
            _t_val = str(_nct_rec.get("title") or "").strip()
            _bt_empty = ("brief_title" in _nct_rec) and (not str(_nct_rec.get("brief_title") or "").strip())
            if not _t_val or _bt_empty:
                errors.append(
                    f"VERIFIED_CITATIONS_LOCK_EMPTY_NCT_TITLE: schemas/verified_citations_lock.json@ncts.{_nct_id} "
                    f"has empty/null title or brief_title (resolve from CT.gov protocolSection.identificationModule.briefTitle)"
                )
    contracts_checked["phase6_scripts_linted"] = _audit_phase6_scripts(
        work_root,
        root,
        errors,
        scope=scope,
        phases=phases,
        since_phase=since_phase,
        exclude_phases=exclude_phases,
        ast_cache=ast_cache,
    )

    # Zero-blind-spot check: reject nested work/phase11+_*/<subdir>/outputs/*.json that would otherwise evade work/*/outputs/*.json
    for pdir in sorted(work_root.glob("phase*")):
        if scope != "all" and pdir.name in ARCHIVED_WORK_DIRS:
            continue
        if not _phase_dir_matches_filter(pdir.name, phases, since_phase, exclude_phases):
            continue
        if pdir.is_dir() and re.match(r"^phase(?:1[1-9]|[2-9]\d)_", pdir.name):
            for njson in _walk_phase_files_pruned(pdir, ".json"):
                if njson.parent.name == "outputs" and njson.parent != (pdir / "outputs"):
                    errors.append(
                        f"NESTED_PHASE_OUTPUT_BYPASS: {njson.relative_to(root).as_posix()} "
                        f"(place active Phase 11+ JSON outputs flat in work/{pdir.name}/outputs/ so schema gates never miss them)"
                    )

    _p22_outs_by_pdir: dict[str, list[tuple[Path, str, dict[str, Any]]]] = {}
    _p22_dir_re = re.compile(r"^phase(?:2[2-9]|[3-9]\d)[a-z]?_")
    for fp in scoped:
        rel = fp.relative_to(root).as_posix()
        pdir_name = fp.parent.parent.name
        is_frozen_phase = pdir_name in FROZEN_LEGACY_RULE_PHASES
        is_frozen_mtime = (not include_frozen_mtime) and (pdir_name in FROZEN_MTIME_PHASES)
        txt = fp.read_text(encoding="utf-8")

        # 1. Biosecurity check
        if fp.name not in ARCHIVED_RAW_HEADER_PROBES and SEQ_GUARD_RE.search(txt):
            errors.append(f"BIOSECURITY_HIT: {rel}")

        # 2. Strict RFC-8259 JSON check
        try:
            data = json.loads(txt, parse_constant=_reject_non_rfc8259)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"INVALID_RFC8259_JSON: {rel} ({exc})")
            continue
        if isinstance(data, dict) and _p22_dir_re.match(pdir_name):
            _p22_outs_by_pdir.setdefault(pdir_name, []).append((fp, rel, data))

        # 3. Schema-driven scientific contracts + recursive swallowed-error / BH-FDR / zero-marginal Haldane / small-N FDR floor
        is_p29_plus = bool(re.match(r"^phase(?:29|[3-9]\d)[a-z]?_", pdir_name))
        is_p30_plus = bool(re.match(r"^phase[3-9]\d[a-z]?_", pdir_name))
        _scan_recursive_invariants(
            data, rel, errors,
            enforce_zero_marginal_haldane=is_p29_plus,
            enforce_small_n_fdr_floor=is_p29_plus,
            enforce_p30_accounting=is_p30_plus,
        )
        is_legacy_p30_w0_w1 = fp.name.lower().startswith(("cp30_0_", "p30_wave0_", "p30_wave1_", "cp30_1_"))
        if is_p30_plus and not is_legacy_p30_w0_w1:
            _scan_inline_py_repr_prose(data, rel, errors)
        if is_p29_plus:
            _scan_scale_and_perm_provenance(data, rel, errors)
            _scan_single_exon_sentinel_leaks(data, rel, errors)
            _check_citations_preprint_server_parity(data, rel, errors, check_non_cshl_doi_prefixes=True)
        if isinstance(data, dict):
            _audit_phase6_output_contracts(fp, data, rel, errors, contracts_checked, citations_lock=citations_lock)
            meta = data.get("_meta")
            if isinstance(meta, dict) and meta.get("controls_passed") is False:
                errors.append(f"CONTROLS_FAILED: {rel} (_meta.controls_passed=False)")
            st = data.get("summary_table")
            if isinstance(st, list) and st and isinstance(st[0], dict) and "polarity_mn" in st[0] and "role" in st[0]:
                contracts_checked["alphagenome_files"] += 1
                bad_pos = [
                    r for r in st
                    if "POSCTRL" in str(r.get("role", "")) and r.get("polarity_mn") != "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING"
                ]
                null_c = [r for r in st if "mn_canon_pct" in r and r.get("mn_canon_pct") is None]
                if bad_pos:
                    errors.append(f"ALPHAGENOME_POSCTRL_FAIL: {rel} ({len(bad_pos)} misclassified)")
                if null_c:
                    errors.append(f"ALPHAGENOME_NULL_CANONICAL: {rel} ({len(null_c)} null mn_canon_pct)")

            ivs = data.get("intervals")
            if isinstance(ivs, list) and ivs and isinstance(ivs[0], dict) and "offtarget_safety_status" in ivs[0]:
                contracts_checked["offtarget_files"] += 1
                require_self0 = fp.name.startswith(PACK_C_OFFTARGET_PREFIXES)
                for r in ivs:
                    pm0 = int(r.get("premRNA_0mm", r.get("premRNA_0mm_sense_genes", 0)) or 0)
                    if pm0 >= 1 and r.get("offtarget_safety_status") != "FAIL_EXACT_0MM_OFFTARGET":
                        msg = f"OFFTARGET_0MM_MASKED: {rel} interval={r.get('interval_id')}"
                        if is_frozen_phase:
                            legacy_notes.append(f"FROZEN_LEGACY_RULE: {msg}")
                        else:
                            errors.append(msg)
                    if require_self0 and int(r.get("on_target_0mm_self_hits") or 0) < 1:
                        errors.append(f"OFFTARGET_SELF0_MISSING: {rel} interval={r.get('interval_id')}")

        # 4. AST-resolved mtime staleness check (for active non-frozen outputs)
        prod = producers.get((pdir_name, fp.name)) or producers.get(("*", fp.name))
        if prod is not None and not is_frozen_mtime:
            script_fp, dep_fps = prod
            out_mt = fp.stat().st_mtime
            for dep in [script_fp, *dep_fps]:
                delta = dep.stat().st_mtime - out_mt
                if delta > mtime_tolerance_s:
                    stale.append({
                        "output": rel,
                        "newer_dep": dep.relative_to(root).as_posix(),
                        "delta_seconds": round(delta, 1),
                    })

    # 4b. Hardening #8 (Bio-AI / docking calibration-triad contract on Phase 22+) & #3c (synthesis freshness vs sibling leaf JSONs on Phase 22c+ / 23+)
    _bioai_out_re = re.compile(r"(?:vina|docking|af3_returned|txgemma|cellgemma|alphagenome|ag2_|borzoi|boltz)", re.IGNORECASE)
    for pdir_name, items in sorted(_p22_outs_by_pdir.items()):
        for fp, rel, data in items:
            low_n = fp.name.lower()
            if (
                _bioai_out_re.search(low_n)
                and not low_n.startswith("cp0")
                and "manifest" not in low_n
                and "synthesis" not in low_n
                and "conditions" not in low_n
            ):
                cg = data.get("calibration_gate")
                has_pb = ("published_benchmark_passed" in data) or (isinstance(cg, dict) and "published_benchmark_passed" in cg)
                has_cg = isinstance(cg, dict) and bool(cg)
                if not (has_pb and has_cg):
                    errors.append(
                        f"BIOAI_MISSING_CALIBRATION_BENCHMARK: {rel} evaluates a bio-AI/docking model without both "
                        f"published_benchmark_passed and non-empty calibration_gate"
                    )
        if re.match(r"^phase(?:2[7-9]|[3-9]\d)[a-z]?_", pdir_name):
            _check_cp_benchmark_rollup(items, errors)
        if re.match(r"^phase(?:29|[3-9]\d)[a-z]?_", pdir_name):
            _check_synthesis_promotion_and_cp_integrity(items, errors)
        if not re.match(r"^phase(?:22[c-z]|2[3-9]|[3-9]\d)[a-z]?_", pdir_name):
            continue
        synths = [(fp, rel, d) for fp, rel, d in items if fp.name.endswith("_synthesis_summary.json")]
        leaves = [
            (fp, rel, d)
            for fp, rel, d in items
            if not fp.name.endswith("_synthesis_summary.json") and not _CP_AUDIT_SUMMARY_RE.match(fp.name)
        ]
        for s_fp, s_rel, s_d in synths:
            s_ts = str((s_d.get("_meta") or {}).get("generated_utc") or "")
            for l_fp, l_rel, l_d in leaves:
                l_ts = str((l_d.get("_meta") or {}).get("generated_utc") or "")
                if s_ts and l_ts and l_ts > s_ts:
                    errors.append(
                        f"STALE_SYNTHESIS_OLDER_THAN_LEAF: {s_rel} (generated_utc={s_ts}) is older than sibling leaf "
                        f"{l_rel} (generated_utc={l_ts}); re-run the phase synthesis compiler"
                    )

    # 5. Biosecurity check across all scoped work/*/cache/*.json
    for cfp in sorted(work_root.glob("*/cache/*.json")):
        if not _phase_dir_matches_filter(cfp.parent.parent.name, phases, since_phase, exclude_phases):
            continue
        contracts_checked["cache_files"] += 1
        if SEQ_GUARD_RE.search(cfp.read_text(encoding="utf-8", errors="ignore")):
            errors.append(f"BIOSECURITY_HIT_CACHE: {cfp.relative_to(root).as_posix()}")

    if strict_mtime:
        for s in stale:
            errors.append(f"STALE_OUTPUT: {s['output']} older than {s['newer_dep']} by {s['delta_seconds']}s")

    return {
        "scope": scope,
        "strict_mtime": strict_mtime,
        "phases": sorted(phases) if phases is not None else None,
        "since_phase": since_phase,
        "exclude_phases": sorted(exclude_phases) if exclude_phases is not None else None,
        "n_outputs_checked": len(scoped),
        "contracts_checked": contracts_checked,
        "stale": stale,
        "legacy_notes": legacy_notes,
        "errors": errors,
        "passed": len(errors) == 0,
    }


_UNIVERSAL_DBL_NEG_RE = re.compile(
    r"\b(?:(?:undetected|absent|not\s+detected|unobserved)\s+(?:in|across|of)\s+0/\d+"
    r"|(?:fail(?:s|ed|ing)?|miss(?:es|ed|ing)?)\s+(?:in\s+|across\s+|of\s+)?0/[1-9]\d*)\b",
    re.IGNORECASE,
)


def _scan_scale_and_perm_provenance(data: Any, rel: str, errors: list[str]) -> None:
    """Catch linear-unit deltas mislabeled as `log2fc` and Monte Carlo perm p-values mislabeled as exact in digests."""
    mc_ps: set[float] = set()
    exact_ps: set[float] = set()

    def _walk(node: Any, pth: str = "") -> None:
        pl = pth.lower()
        if any(tok in pl for tok in ("self_test", "self_check", "synthetic", "calibration_gate")):
            return
        if isinstance(node, dict):
            # 2A: LINEAR_UNIT_MISLABELED_LOG2FC
            if _is_nonbool_num(node.get("log2fc")):
                l2v = float(node["log2fc"])
                scale_tag = str(
                    node.get("input_scale") or node.get("scale") or node.get("effect_scale") or ""
                ).strip().lower()
                if scale_tag == "linear":
                    errors.append(
                        f"LINEAR_UNIT_MISLABELED_LOG2FC: {rel}@{pth or '<root>'} emits log2fc={l2v} "
                        f"with explicit linear scale tag"
                    )
                else:
                    lin_cands: list[tuple[str, float]] = []
                    for lk, lv in node.items():
                        if _LINEAR_DELTA_KEY_RE.match(str(lk)) and _is_nonbool_num(lv):
                            lin_cands.append((str(lk), float(lv)))
                    for ak, bk in (("mean_rpm_a", "mean_rpm_b"), ("mean_cpm_a", "mean_cpm_b")):
                        if _is_nonbool_num(node.get(ak)) and _is_nonbool_num(node.get(bk)):
                            lin_cands.append((f"{ak}-{bk}", float(node[ak]) - float(node[bk])))
                    mean_pair: tuple[float, float] | None = None
                    for ak, bk in (
                        ("mean_rpm_a", "mean_rpm_b"),
                        ("mean_cpm_a", "mean_cpm_b"),
                        ("mean_a", "mean_b"),
                        ("mean_case", "mean_ctrl"),
                        ("case_mean", "ctrl_mean"),
                    ):
                        if _is_nonbool_num(node.get(ak)) and _is_nonbool_num(node.get(bk)):
                            ma, mb = float(node[ak]), float(node[bk])
                            if ma >= 0.0 and mb >= 0.0:
                                mean_pair = (ma, mb)
                                break
                    for lbl, dv in lin_cands:
                        if abs(dv) > 0.1 and abs(l2v - dv) <= 1e-4:
                            if mean_pair is not None:
                                ma, mb = mean_pair
                                true_l2s = [math.log2((ma + pc) / (mb + pc)) for pc in (0.01, 0.1, 0.5, 1.0)]
                                if min(abs(l2v - tl) for tl in true_l2s) <= 0.05:
                                    continue
                            errors.append(
                                f"LINEAR_UNIT_MISLABELED_LOG2FC: {rel}@{pth or '<root>'} has log2fc={l2v} "
                                f"identical to linear {lbl}={dv}"
                            )
                            break

            # 2B: Collect Monte Carlo vs Exact permutation p-values
            meth_up = str(node.get("method") or "").strip().upper()
            if meth_up.startswith("MONTE_CARLO"):
                for pk in ("perm_p", "exact_perm_p", "mc_perm_p", "p_value", "p"):
                    if _is_nonbool_num(node.get(pk)):
                        mc_ps.add(round(float(node[pk]), 6))
            elif meth_up.startswith("EXACT"):
                for pk in ("exact_perm_p", "perm_p", "exact_replicate_perm_p"):
                    if _is_nonbool_num(node.get(pk)):
                        exact_ps.add(round(float(node[pk]), 6))
            elif node.get("is_exact") is not False and _is_nonbool_num(node.get("exact_perm_p")):
                exact_ps.add(round(float(node["exact_perm_p"]), 6))

            for kk, vv in node.items():
                if isinstance(vv, (dict, list)):
                    _walk(vv, f"{pth}.{kk}" if pth else str(kk))
        elif isinstance(node, list):
            for ii, vv in enumerate(node):
                if isinstance(vv, (dict, list)):
                    _walk(vv, f"{pth}[{ii}]")

    _walk(data)
    mc_only_ps = mc_ps - exact_ps
    if not mc_only_ps or not isinstance(data, dict):
        return

    def _scan_prose_block(blk: Any, bpth: str) -> None:
        if isinstance(blk, str):
            for m in _EXACT_PERM_PROSE_RE.finditer(blk):
                try:
                    vf = float(m.group(1))
                except ValueError:
                    continue
                if any(abs(vf - ep) <= 5e-4 for ep in exact_ps):
                    continue
                if any(abs(vf - mp) <= 5e-4 for mp in mc_only_ps):
                    errors.append(
                        f"MONTE_CARLO_MISLABELED_EXACT_PERM: {rel}@{bpth} labels Monte Carlo p={vf} "
                        f"as exact perm ({m.group(0)!r})"
                    )
        elif isinstance(blk, dict):
            for bk, bv in blk.items():
                _scan_prose_block(bv, f"{bpth}.{bk}")
        elif isinstance(blk, list):
            for bi, bv in enumerate(blk):
                _scan_prose_block(bv, f"{bpth}[{bi}]")

    for top_k in ("status_digest", "epistemic_verdict_summary"):
        if top_k in data:
            _scan_prose_block(data[top_k], top_k)


def _scan_universal_double_neg(obj: Any, rel: str, errors: list[str], path: str = "") -> None:
    pth_low = path.lower()
    if any(tok in pth_low for tok in ("self_check", "self_test", "synthetic")):
        return
    if isinstance(obj, dict):
        for kk, vv in obj.items():
            nxt = f"{path}.{kk}" if path else str(kk)
            if isinstance(vv, str):
                dm = _UNIVERSAL_DBL_NEG_RE.search(vv)
                if dm is not None:
                    errors.append(
                        f"DOUBLE_NEGATIVE_DETECTION_PHRASE: {rel}@{nxt} contains inverted double-negative "
                        f"{dm.group(0)!r} (write 'detected in 0/N' or 'undetected across all N')"
                    )
            elif isinstance(vv, (dict, list)):
                _scan_universal_double_neg(vv, rel, errors, nxt)
    elif isinstance(obj, list):
        for ii, vv in enumerate(obj):
            nxt = f"{path}[{ii}]"
            if isinstance(vv, str):
                dm = _UNIVERSAL_DBL_NEG_RE.search(vv)
                if dm is not None:
                    errors.append(
                        f"DOUBLE_NEGATIVE_DETECTION_PHRASE: {rel}@{nxt} contains inverted double-negative "
                        f"{dm.group(0)!r} (write 'detected in 0/N' or 'undetected across all N')"
                    )
            elif isinstance(vv, (dict, list)):
                _scan_universal_double_neg(vv, rel, errors, nxt)


def audit_exploratory_dir(
    root: Path,
    target_dir: Path,
    *,
    require_lf: bool = True,
    include_probes: bool = False,
    outputs_only: bool = False,
) -> dict[str, Any]:
    """H3 universal exploratory campaign audit: AST invariants + RFC-8259/LF/biosecurity/recursive JSON invariants without phase4/6 schema coupling."""
    tdir = target_dir if target_dir.is_absolute() else (root / target_dir)
    if not tdir.is_dir():
        return {
            "target_dir": str(tdir),
            "auto_expanded_from_outputs": False,
            "n_scripts_checked": 0,
            "n_outputs_checked": 0,
            "n_caches_checked": 0,
            "errors": [f"EXPLORATORY_DIR_MISSING: {tdir}"],
            "passed": False,
        }

    auto_expanded = False
    tdir_res = tdir.resolve()
    root_res = root.resolve()
    if (
        not outputs_only
        and tdir_res.name == "outputs"
        and tdir_res.parent != root_res
        and (tdir_res.parent / "scripts").is_dir()
    ):
        tdir = tdir_res.parent
        auto_expanded = True

    errors: list[str] = []
    scripts: list[Path] = sorted(tdir.glob("*.py"))
    if (tdir / "scripts").is_dir():
        scripts.extend(sorted((tdir / "scripts").glob("*.py")))
    if include_probes and (tdir / "probes").is_dir():
        scripts.extend(sorted((tdir / "probes").glob("*.py")))

    for sfp in scripts:
        rel_s = sfp.relative_to(root).as_posix() if sfp.is_relative_to(root) else str(sfp)
        src = sfp.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(src, filename=str(sfp))
        except SyntaxError as exc:
            errors.append(f"SYNTAX_ERROR_IN_SCRIPT: {rel_s} ({exc})")
            continue
        _audit_ftp_url_ast(tree, rel_s, errors)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("find", "findall", "findtext")
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
                and re.search(r"^\.//.*ArticleId", node.args[0].value)
            ):
                errors.append(
                    f"UNSCOPED_PUBMED_ARTICLEID_XPATH: {rel_s}:L{node.lineno} calls .{node.func.attr}({node.args[0].value!r}) "
                    f"(use './PubmedData/ArticleIdList/ArticleId' or carbon_als.public_apis.extract_pubmed_article_ids)"
                )
            elif isinstance(node, ast.Dict):
                for k_n, v_n in zip(node.keys, node.values):
                    if (
                        isinstance(k_n, ast.Constant)
                        and k_n.value == "published_benchmark_passed"
                        and isinstance(v_n, ast.Constant)
                        and v_n.value is True
                    ):
                        errors.append(
                            f"HARDCODED_BENCHMARK_PASS_TRUE: {rel_s}:L{v_n.lineno} assigns literal True to 'published_benchmark_passed' "
                            f"(derive dynamically from empirical benchmark checks)"
                        )
            elif isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if (
                        isinstance(tgt, ast.Subscript)
                        and isinstance(tgt.slice, ast.Constant)
                        and tgt.slice.value == "published_benchmark_passed"
                        and isinstance(node.value, ast.Constant)
                        and node.value.value is True
                    ):
                        errors.append(
                            f"HARDCODED_BENCHMARK_PASS_TRUE: {rel_s}:L{node.lineno} assigns literal True to ['published_benchmark_passed']"
                        )
        if not sfp.name.startswith("_pass2_"):
            _audit_ena_rnaseq_ast(tree, src, rel_s, errors)
            is_p29_legacy_w0_w4 = bool(re.match(r"^phase29_", tdir.name)) and not bool(
                re.match(r"^(?:3\d|[4-9]\d)[a-z]?_", sfp.name)
            )
            if not is_p29_legacy_w0_w4:
                _audit_float_pval_or_fallback_ast(tree, rel_s, errors)

    out_jsons: list[Path] = []
    if (tdir / "outputs").is_dir():
        out_jsons.extend(sorted((tdir / "outputs").glob("*.json")))
    out_jsons.extend(sorted(tdir.glob("*.json")))
    exp_items: list[tuple[Path, str, dict[str, Any]]] = []
    for fp in out_jsons:
        rel = fp.relative_to(root).as_posix() if fp.is_relative_to(root) else str(fp)
        raw_bytes = fp.read_bytes()
        if require_lf and b"\r\n" in raw_bytes:
            errors.append(f"CRLF_LINE_ENDINGS: {rel} contains Windows CRLF bytes (write LF-only JSON)")
        txt = raw_bytes.decode("utf-8")
        if fp.name not in ARCHIVED_RAW_HEADER_PROBES and SEQ_GUARD_RE.search(txt):
            errors.append(f"BIOSECURITY_HIT: {rel}")
        try:
            data = json.loads(txt, parse_constant=_reject_non_rfc8259)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"INVALID_RFC8259_JSON: {rel} ({exc})")
            continue
        is_p30_dir = bool(re.match(r"^phase[3-9]\d[a-z]?_", tdir.name)) or not bool(re.match(r"^phase(?:1\d|2\d)[a-z]?_", tdir.name))
        _scan_recursive_invariants(
            data, rel, errors,
            enforce_zero_marginal_haldane=True,
            enforce_small_n_fdr_floor=True,
            enforce_p30_accounting=is_p30_dir,
        )
        is_legacy_p30_w0_w1 = fp.name.lower().startswith(("cp30_0_", "p30_wave0_", "p30_wave1_", "cp30_1_"))
        if is_p30_dir and not is_legacy_p30_w0_w1:
            _scan_inline_py_repr_prose(data, rel, errors)
        _scan_scale_and_perm_provenance(data, rel, errors)
        _scan_single_exon_sentinel_leaks(data, rel, errors)
        _scan_universal_double_neg(data, rel, errors)
        _scan_spearman_and_fastq_hygiene(data, rel, errors, enforce_fastq_hygiene=True)
        is_legacy_w0_w6a = fp.name.lower().startswith(("cp0_", "w0_", "w1_", "cp1_", "w2_", "cp2_", "w3", "cp3", "w4_", "cp4_", "w5_", "cp5_", "w6a_", "cp6a_"))
        _scan_all_null_tables_recursive(data, rel, errors, min_rows=8 if is_legacy_w0_w6a else 5, small_reg_min=4)
        _check_citations_preprint_server_parity(data, rel, errors, check_non_cshl_doi_prefixes=True)
        if isinstance(data, dict):
            exp_items.append((fp, rel, data))
            meta = data.get("_meta")
            if (isinstance(meta, dict) and meta.get("controls_passed") is False) or data.get("controls_passed") is False:
                errors.append(f"CONTROLS_FAILED: {rel} (controls_passed=False)")
            has_meta_ctrl = isinstance(meta, dict) and ("controls_passed" in meta)
            if has_meta_ctrl and "contradictions_and_exclusions" in data:
                ce = data.get("contradictions_and_exclusions")
                if not ce or (isinstance(ce, dict) and not any(bool(v) for v in ce.values())):
                    errors.append(f"EMPTY_CONTRADICTIONS_BLOCK: {rel} has empty contradictions_and_exclusions")
    _check_cp_benchmark_rollup(exp_items, errors)
    _check_synthesis_promotion_and_cp_integrity(exp_items, errors)

    cache_jsons = sorted((tdir / "cache").glob("*.json")) if (tdir / "cache").is_dir() else []
    for cfp in cache_jsons:
        rel_c = cfp.relative_to(root).as_posix() if cfp.is_relative_to(root) else str(cfp)
        if SEQ_GUARD_RE.search(cfp.read_text(encoding="utf-8", errors="ignore")):
            errors.append(f"BIOSECURITY_HIT_CACHE: {rel_c}")

    return {
        "target_dir": tdir.relative_to(root).as_posix() if tdir.is_relative_to(root) else str(tdir),
        "auto_expanded_from_outputs": auto_expanded,
        "n_scripts_checked": len(scripts),
        "n_outputs_checked": len(out_jsons),
        "n_caches_checked": len(cache_jsons),
        "errors": errors,
        "passed": len(errors) == 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify work/*/outputs/*.json RFC-8259, biosecurity, contracts, and staleness.")
    parser.add_argument("--scope", choices=("active", "all"), default="active")
    parser.add_argument("--strict-mtime", action="store_true", help="Fail if any active output JSON is older than its script or imported src/carbon_als module.")
    parser.add_argument("--phase", action="append", default=None, help="Restrict audit to specific phase number(s), e.g. --phase 19 or --phase 16,19 (repeatable).")
    parser.add_argument("--since-phase", type=int, default=None, help="Restrict audit to phases >= N (e.g. --since-phase 19).")
    parser.add_argument("--exclude-phase", action="append", default=None, help="Exclude specific phase number(s), e.g. --exclude-phase 19 while a sibling session runs (repeatable).")
    parser.add_argument("--include-frozen-mtime", action="store_true", help="Also report historical mtime staleness on closed shipped phases (phase3a..phase18).")
    parser.add_argument("--dir", action="append", dest="exploratory_dirs", default=None, help="Audit exploratory campaign dir(s) (e.g. --dir work/orbital_followup_2026_12_17) with universal AST & JSON invariants.")
    parser.add_argument("--allow-crlf", action="store_true", help="When used with --dir, do not fail on legacy CRLF line endings in exploratory JSON outputs.")
    parser.add_argument("--include-probes", action="store_true", help="When used with --dir, also lint scripts under <dir>/probes/.")
    parser.add_argument("--outputs-only", action="store_true", help="When used with --dir .../outputs, disable automatic parent campaign-dir expansion.")
    parser.add_argument("--print-digest", action="append", default=None, help="Print exact status_digest key-value tables for work/phase6_post_v20/outputs/<prefix>*.json (repeatable).")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)

    if args.exploratory_dirs:
        rc = 0
        for d_raw in args.exploratory_dirs:
            d_rep = audit_exploratory_dir(
                args.root,
                Path(d_raw),
                require_lf=not args.allow_crlf,
                include_probes=args.include_probes,
                outputs_only=args.outputs_only,
            )
            if d_rep["errors"]:
                print(
                    f"FAIL [--dir {d_rep['target_dir']}]: {len(d_rep['errors'])} error(s) across "
                    f"{d_rep['n_scripts_checked']} scripts, {d_rep['n_outputs_checked']} JSON outputs, {d_rep['n_caches_checked']} caches:"
                )
                for e in d_rep["errors"]:
                    print(f"  - {e}")
                rc = 1
            else:
                print(
                    f"PASS [--dir {d_rep['target_dir']}]: {d_rep['n_scripts_checked']} scripts, "
                    f"{d_rep['n_outputs_checked']} JSON outputs, {d_rep['n_caches_checked']} caches (0 errors)."
                )
        return rc

    rep = audit_work_outputs(
        args.root,
        scope=args.scope,
        strict_mtime=args.strict_mtime,
        phases=_parse_phase_arg(args.phase),
        since_phase=args.since_phase,
        exclude_phases=_parse_phase_arg(args.exclude_phase),
        include_frozen_mtime=args.include_frozen_mtime,
    )
    if rep["legacy_notes"]:
        print(f"NOTE: {len(rep['legacy_notes'])} frozen historical release rule note(s) (queued for next release):")
        for n in rep["legacy_notes"]:
            print(f"  - {n}")
    if rep["stale"] and not args.strict_mtime:
        print(f"WARN: {len(rep['stale'])} stale output dependency link(s) (re-run or pass --strict-mtime to fail):")
        for s in rep["stale"]:
            print(f"  - {s['output']} < {s['newer_dep']} (+{s['delta_seconds']}s)")
    if rep["errors"]:
        print(f"FAIL [{rep['scope']}]: {len(rep['errors'])} error(s) across {rep['n_outputs_checked']} JSON outputs:")
        for e in rep["errors"]:
            print(f"  - {e}")
        return 1
    cc = rep["contracts_checked"]
    print(
        f"PASS [{rep['scope']}]: {rep['n_outputs_checked']}/{rep['n_outputs_checked']} work JSON outputs "
        f"(AlphaGenome={cc['alphagenome_files']}, off-target={cc['offtarget_files']}, caches={cc['cache_files']}, "
        f"p6_scripts_linted={cc['phase6_scripts_linted']}, adv_ledgers={cc['adversarial_ledgers']}, "
        f"wave3_hybrids={cc['wave3_hybrids']}, wave4_guards={cc['wave4_guards']}, stale={len(rep['stale'])}, strict_mtime={rep['strict_mtime']}, 0 errors)."
    )
    if args.print_digest:
        out_dirs = [
            args.root / "work" / "phase6_post_v20" / "outputs",
            args.root / "work" / "phase7_post_v21" / "outputs",
            args.root / "work" / "phase8_post_v22" / "outputs",
        ]
        seen_dig: set[Path] = set()
        for pref in args.print_digest:
            for out_dir in out_dirs:
                if not out_dir.is_dir():
                    continue
                for mfp in sorted(out_dir.glob(f"{pref}*.json")):
                    if mfp in seen_dig:
                        continue
                    seen_dig.add(mfp)
                    d = json.loads(mfp.read_text(encoding="utf-8"))
                    sd = d.get("status_digest")
                    print(f"\n=== DIGEST: {mfp.parent.parent.name}/{mfp.name} ===")
                    if isinstance(sd, dict):
                        for k, v in sd.items():
                            print(f"  {k}: {v}")
                    else:
                        print("  (no status_digest block)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
