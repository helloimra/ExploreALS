"""Glob-based workspace output integrity, AST dependency staleness, biosecurity, and contract verifier.

Eliminates manual filename whitelists by automatically discovering work/*/outputs/*.json, verifying:
  1. Strict RFC-8259 JSON (rejects NaN / Infinity).
  2. Coordinate-only biosecurity (0 raw >=15-nt nucleotide strings in outputs and caches).
  3. Schema-driven scientific contracts (AlphaGenome POSCTRL precedence + non-null canonical junctions;
     off-target on_target_0mm_self_hits >= 1 and 0mm pre-mRNA hard FAIL status).
  4. AST-resolved dependency staleness (flags any output JSON older than its producing script or
     imported concrete src/carbon_als/ modules; fails exit code under --strict-mtime).

Usage:
  .\\.venv\\Scripts\\python.exe scripts/check_work_outputs.py [--scope active|all] [--strict-mtime]
"""
from __future__ import annotations

import argparse
import ast
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

SEQ_GUARD_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")
ARCHIVED_PREFIXES = ("phase1_", "phase1c_", "phase1d_", "phase2_")
ARCHIVED_RAW_HEADER_PROBES = {
    "phase1_pack_c_schema_audit.json",
    "phase1d_remaining_cohorts_audit.json",
}
PACK_C_OFFTARGET_PREFIXES = ("v15_followup_", "ws3_")


def _scan_recursive_invariants(obj: Any, rel: str, errors: list[str], path: str = "") -> None:
    """Catch swallowed try/except {'error': '...'} payloads and rounded BH-FDR (q < p) inversions."""
    if isinstance(obj, dict):
        err_val = obj.get("error")
        if isinstance(err_val, str) and err_val.strip():
            errors.append(f"SWALLOWED_ERROR_KEY: {rel}@{path or '<root>'} ({err_val[:80]})")
        q_keys = [k for k in obj if (k.startswith("q_bh") or k == "fdr_bh") and isinstance(obj[k], (int, float))]
        if q_keys:
            p_val = next(
                (float(obj[pk]) for pk in ("p_value", "covariate_adjusted_nominal_p", "p_paired_t", "p_welch") if isinstance(obj.get(pk), (int, float))),
                None,
            )
            for qk in q_keys:
                qv = float(obj[qk])
                if qv < -1e-12 or qv > 1.0 + 1e-12 or (p_val is not None and qv < p_val - 1e-12):
                    errors.append(f"BH_FDR_LESS_THAN_P: {rel}@{path} ({qk}={qv} < p={p_val})")
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                _scan_recursive_invariants(v, rel, errors, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, (dict, list)):
                _scan_recursive_invariants(v, rel, errors, f"{path}[{i}]")


def _reject_non_rfc8259(const: str) -> Any:
    raise ValueError(f"Non-RFC8259 JSON constant: {const}")


def _resolve_carbon_als_imports(script_fp: Path, src_root: Path) -> list[Path]:
    """Parse script AST and return concrete src/carbon_als/*.py dependency files (excluding pure __init__.py)."""
    deps: set[Path] = set()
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


def _index_script_producers(work_root: Path, src_root: Path) -> dict[str, tuple[Path, list[Path]]]:
    """Map output JSON filename -> (producing_script_path, resolved_src_deps) by matching write targets only."""
    producers: dict[str, tuple[Path, list[Path]]] = {}
    assign_re = re.compile(
        r"^\s*(?:OUT_FP|OUT_JSON|OUT_PATH|SUMMARY_FP|out_fp|out_json|out_path)\s*(?::[^=]+)?=\s*.*?([A-Za-z0-9_.-]+\.json)",
        re.MULTILINE,
    )
    write_re = re.compile(r"([A-Za-z0-9_.-]+\.json)[^\n]*(?:write_text|json\.dump)")
    for script_fp in sorted(work_root.glob("*/scripts/*.py")):
        txt = script_fp.read_text(encoding="utf-8", errors="ignore")
        targets = assign_re.findall(txt) + write_re.findall(txt)
        if not targets:
            continue
        deps = _resolve_carbon_als_imports(script_fp, src_root)
        for name in targets:
            producers.setdefault(name, (script_fp, deps))
    return producers


def _collect_scoped_outputs(work_root: Path, scope: str) -> list[Path]:
    all_jsons = sorted(work_root.glob("*/outputs/*.json"))
    if scope == "all":
        return all_jsons
    return [
        fp for fp in all_jsons
        if not (fp.parent.parent.name == "phase5_pack_c_expansion" and fp.name.startswith(ARCHIVED_PREFIXES))
    ]


def _audit_phase6_scripts(work_root: Path, root: Path, errors: list[str]) -> int:
    """Rule 10 AST lint on work/phase6_post_v20/scripts/*.py and work/phase7_post_v21/scripts/*.py:
    1. Reject positional integer usecols=[0, 1, ...] across ALL phase6/phase7 scripts (header-resolved only).
    2. Reject hardcoded bare literal True values inside `controls` / `controls_summary` dicts in Wave 2+ & all phase7 scripts.
    3. Reject positional DataFrame column indexing (.iloc[rows, <int/slice/list>]) & silent `except ...: pass` in Wave 4+ & all phase7 scripts.
    """
    p6_scripts = sorted((work_root / "phase6_post_v20" / "scripts").glob("*.py"))
    p7_scripts = sorted((work_root / "phase7_post_v21" / "scripts").glob("*.py"))
    p8_plus_scripts: list[Path] = []
    for pdir in sorted(work_root.glob("phase*")):
        if pdir.is_dir() and re.match(r"^phase(?:[89]|[1-9]\d)_", pdir.name):
            p8_plus_scripts.extend(sorted((pdir / "scripts").glob("*.py")))
    for sfp in [*p6_scripts, *p7_scripts, *p8_plus_scripts]:
        rel_s = sfp.relative_to(root).as_posix()
        try:
            tree = ast.parse(sfp.read_text(encoding="utf-8"), filename=str(sfp))
        except SyntaxError as exc:
            errors.append(f"SYNTAX_ERROR_SCRIPT: {rel_s} ({exc})")
            continue
        phase_name = sfp.parent.parent.name
        is_p7 = phase_name == "phase7_post_v21" or bool(re.match(r"^phase(?:[89]|[1-9]\d)_", phase_name))
        is_wave2_plus = is_p7 or (not sfp.name.startswith(("01_", "02_", "03")))
        is_wave4_plus = is_p7 or bool(re.match(r"^0[6-9]|^[1-9][0-9]", sfp.name))
        for node in ast.walk(tree):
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
                if any(t in ("controls", "controls_summary") for t in t_names) and isinstance(node.value, ast.Dict):
                    for k_node, v_node in zip(node.value.keys, node.value.values):
                        if isinstance(v_node, ast.Constant) and v_node.value is True:
                            k_lbl = k_node.value if isinstance(k_node, ast.Constant) else "?"
                            errors.append(f"HARDCODED_TRUE_CONTROL: {rel_s}:L{v_node.lineno} {t_names[0]}[{k_lbl!r}]=True (compute boolean programmatically)")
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
    return len(p6_scripts) + len(p7_scripts) + len(p8_plus_scripts)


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

    # 2. AlphaGenome measured-parity denominator integrity (prevents 25/25 claims when UNMEASURED rows exist)
    tab3 = data.get("q8_tab3_active_25_parity")
    meta_cs = (data.get("_meta") or {}).get("controls_summary") if isinstance(data.get("_meta"), dict) else None
    if isinstance(tab3, list) and isinstance(meta_cs, dict) and "tab3_alphagenome_measured_splicing_parity_count" in meta_cs:
        actual_meas = sum(
            1 for r in tab3
            if isinstance(r, dict)
            and isinstance(r.get("alphagenome_wt_safety"), dict)
            and "UNMEASURED" not in str(r["alphagenome_wt_safety"].get("ag_wt_safety_status", ""))
            and "NO_PROXIMAL" not in str(r["alphagenome_wt_safety"].get("ag_wt_safety_status", ""))
        )
        claimed = meta_cs.get("tab3_alphagenome_measured_splicing_parity_count")
        if claimed != actual_meas:
            errors.append(f"UNMEASURED_PARITY_OVERCLAIM: {rel} claimed={claimed} vs actual_measured={actual_meas}")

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
        sent_key_re = re.compile(
            r"(?:^|_)(?:log2|l2fc|fold|ratio|beta|enrichment|vif|lod|cmax|ic50|ec50|auc|t_half)(?:_|$)"
            if is_p9
            else r"(?:^|_)(?:log2|l2fc|fold|ratio|beta|enrichment)(?:_|$)",
            re.I,
        )
        hardcoded_rank_re = re.compile(r"\bEALS-\d+[^\"'\n]{0,20}#\d+")
        prose_none_stat_re = re.compile(r"(?<![A-Za-z0-9_])(?:p|q|fdr|padj|beta|or|hr|rr|rho|drr|l2fc)\s*=\s*None\b", re.I)
        small_reg_col_re = re.compile(r"^(?:beta|p_value|beta_.*|p_.*|.*_beta|.*_p)$", re.I)
        py_repr_re = re.compile(r"^\s*(?:\{\s*'[A-Za-z0-9_]+'\s*:|\[\s*\{\s*'[A-Za-z0-9_]+'\s*:)")
        double_eq_stat_re = re.compile(r"(?<![A-Za-z0-9_])(?:p|q|fdr|padj|beta|or|hr|rr|rho|drr)==-?\d", re.I)
        raw_html_tag_re = re.compile(r"</?(?:i|b|sup|sub|em|strong|p|br)\b[^>]*>", re.I)
        ctgov_md_esc_re = re.compile(r"\\[<>&]")
        is_p8_w4_plus = (phase_name != "phase8_post_v22" and is_p8) or (
            phase_name == "phase8_post_v22" and not fp.name.startswith(("wave0_", "cp1_"))
        )
        strict_topk_safety_keys = ("gnomad_loeuf_mane", "gnomad_pLI_mane", "depmap_pan_median", "ot_is_essential")
        all_null_skip_paths = (
            "self_check",
            "self_test",
            "synthetic",
            "sanity_checks",
            "citations_verified",
            "ct_gov",
            "contradictions_and_exclusions",
            "study_design_context",
        )
        all_null_optional_keys = {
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
        }
        all_null_optional_suffixes = ("_note", "_notes", "_error", "_warning", "_caveat", "_reason")
        is_w4 = is_w4_plus

        def _check_table_all_null(rows: list[dict[str, Any]], tpath: str) -> None:
            min_rows = 8 if is_p8 else 20
            small_reg_mode = bool(is_p9 and 4 <= len(rows) < min_rows)
            if not is_p7 or (len(rows) < min_rows and not small_reg_mode):
                return
            if any(tok in tpath for tok in all_null_skip_paths):
                return
            eff_min = 4 if small_reg_mode else min_rows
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
                if rk_low in all_null_optional_keys or rk_low.endswith(all_null_optional_suffixes):
                    continue
                if small_reg_mode:
                    if not small_reg_col_re.match(str(rk)):
                        continue
                    # Exempt blocked regression columns when rows explicitly emit a blocked status
                    has_blocked = all(
                        any(
                            isinstance(sv, str) and sv in blocked_statuses
                            for sk, sv in r.items()
                            if sk == "status" or str(sk).endswith("_status") or str(sk).startswith("status_")
                        )
                        for r in rows
                        if rk in r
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
            if is_p9 and prose_none_stat_re.search(val):
                errors.append(
                    f"PROSE_NONE_INTERPOLATION_LEAK: {rel}@{spath}={val[:80]!r} "
                    f"(never interpolate None into 'p='/'beta='/'DRR=' prose; verify upstream extraction & fail loud)"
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
                    if len(obj) >= min_tbl_n and all(isinstance(v, dict) for v in obj.values()):
                        _check_table_all_null(list(obj.values()), path)
                    # Catch BH-FDR < raw p monotonicity violation (caused by rounding FDR below p!)
                    for p_k, f_k in (
                        ("p_adj", "panel_bh_fdr_plate_adj"),
                        ("dellar_als_vs_chneg_p_plate_adj", "dellar_als_vs_chneg_fdr"),
                        ("p_value", "fdr"),
                        ("p_value", "fdr_bh_panel"),
                        ("p_value", "fdr_bh_study_wide_7dom"),
                        ("p_value", "fdr_bh_study_wide_4disjoint"),
                        ("p_value", "fdr_bh_endo_panel"),
                        ("p_welch", "fdr_bh_panel"),
                        ("p_welch", "fdr_bh_welch_panel"),
                        ("p_welch", "fdr_bh_study_wide_all_lineages"),
                        ("p_perm", "fdr_bh_perm_panel"),
                        ("p_perm", "fdr_bh_perm_study_wide_all_lineages"),
                        ("p_perm_two_sided_doubled", "fdr_bh_perm_doubled_panel"),
                        ("p_perm_two_sided_doubled", "fdr_bh_perm_doubled_study_wide_all_lineages"),
                        ("p_paired_t", "q_bh"),
                        ("neurite_p", "neurite_q_bh"),
                        ("interaction_p", "interaction_q_bh"),
                        ("paired_insert_p_welch", "paired_insert_q_bh"),
                        ("muscle_p_perm", "muscle_bh_fdr_ran_set"),
                        ("ruf_linc_p_t", "ruf_linc_q_s11"),
                        ("ruf_linc_p_t", "ruf_linc_q_port"),
                        ("als_vs_nonALS_p", "als_vs_nonALS_q"),
                        ("als_vs_ctl_p", "als_vs_ctl_q"),
                    ):
                        pv_s, fv_s = obj.get(p_k), obj.get(f_k)
                        if isinstance(pv_s, (int, float)) and isinstance(fv_s, (int, float)) and not isinstance(pv_s, bool) and not isinstance(fv_s, bool):
                            if float(fv_s) < float(pv_s) - 1e-12:
                                errors.append(f"BH_FDR_MONOTONICITY_VIOLATION: {rel}@{path}: {f_k}={fv_s} < {p_k}={pv_s}")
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
                        if is_w4 and sent_key_re.search(str(k)) and abs(fv) in (99.0, 999.0, 9999.0):
                            errors.append(f"NUMERIC_SENTINEL_LEAK: {rel}@{nxt}={v} (use null + explicit boolean flag instead of numeric sentinel)")
                    elif isinstance(v, str) and is_p7:
                        _check_str_hygiene(v, nxt)
                    elif isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, nxt)
            elif isinstance(obj, list):
                min_tbl_n = 4 if is_p9 else (8 if is_p8 else 20)
                if is_p7 and len(obj) >= min_tbl_n and all(isinstance(v, dict) for v in obj):
                    _check_table_all_null(obj, path)
                if is_p8 and any(tok in path.lower() for tok in ("strict_non_essential", "clean_non_essential")):
                    for idx_r, row_r in enumerate(obj):
                        if not isinstance(row_r, dict):
                            continue
                        null_safety = [sk for sk in strict_topk_safety_keys if sk in row_r and row_r.get(sk) is None]
                        if null_safety:
                            errors.append(
                                f"TOP_K_SAFETY_FIELD_NULL: {rel}@{path}[{idx_r}] (gene={row_r.get('gene')!r}) "
                                f"has null required safety/cache field(s) {null_safety} inside a strict survivor list"
                            )
                for i, v in enumerate(obj):
                    if isinstance(v, str) and is_p7:
                        _check_str_hygiene(v, f"{path}[{i}]")
                    elif isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, f"{path}[{i}]")

        _walk_numeric_hygiene(data)

        # 4b. Phase 8+ Wave-1-derived scientific integrity gates:
        #     (a) CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P (Guise mmc5 BH-q 0.0 mislabeled as p_value=1.0),
        #     (b) DRIFTED_STRATUM_IN_SUMMARY_BUCKET (Takeuchi HC_2 raw slice leaked into summary while *_excl_* exists),
        #     (c) UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT (CONTRAINDICATED/FALSIFIED/SUPERIOR_OVER paired with UNPROVEN_UNTESTED).
        if is_p8:
            clean_excl_prefixes: set[str] = set()

            def _collect_excl_keys(o: Any) -> None:
                if isinstance(o, dict):
                    for kk, vv in o.items():
                        ks = str(kk)
                        if "_excl_" in ks:
                            clean_excl_prefixes.add(ks.split("_excl_")[0])
                        _collect_excl_keys(vv)
                elif isinstance(o, list):
                    for vv in o:
                        _collect_excl_keys(vv)

            _collect_excl_keys(data)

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
                    # (b) Check drifted stratum in summary/evidence buckets when a clean *_excl_* sibling slice exists
                    if (
                        o.get("genome_wide_drift_caution") is True
                        and any(tok in pth.lower() for tok in ("summary", "evidence"))
                        and str(o.get("stratum") or "") in clean_excl_prefixes
                    ):
                        errors.append(
                            f"DRIFTED_STRATUM_IN_SUMMARY_BUCKET: {rel}@{pth} uses drifted stratum={o.get('stratum')!r} "
                            f"despite an outlier-excluded *_excl_* sibling slice existing in this JSON"
                        )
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
        cg_ok = (
            isinstance(cg, dict)
            and cg.get("synthetic_self_test_passed") is True
            and cg.get("published_benchmark_passed") is True
        )
        if not cg_ok:
            errors.append(f"MISSING_CALIBRATION_GATE: {rel} (Wave 3+ requires calibration_gate with synthetic_self_test_passed=True and published_benchmark_passed=True)")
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
                if is_p8 and isinstance(citations_lock, dict):
                    pm_map = citations_lock.get("pmids") or {}
                    doi_ci = {dk.lower(): dv for dk, dv in (citations_lock.get("dois") or {}).items()}
                    pid_s = str(cv.get("pmid") or "").strip()
                    doi_s = str(cv.get("doi") or "").strip().lower()
                    if pid_s and pid_s in pm_map and t_str.strip() != str(pm_map[pid_s].get("title") or "").strip():
                        cit_hygiene_ok = False
                        errors.append(
                            f"CITATION_TITLE_LOCK_MISMATCH: {rel}@citations_verified.{ck} PMID:{pid_s} title differs from verified_citations_lock.json (use load_locked_citations)"
                        )
                    elif (not pid_s) and doi_s and doi_s in doi_ci and t_str.strip() != str(doi_ci[doi_s].get("title") or "").strip():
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
) -> dict[str, Any]:
    """Audit all scoped work/*/outputs/*.json, phase6 scripts AST lint, and cache JSONs; returns structured report dict."""
    work_root = root / "work"
    src_root = root / "src"
    scoped = _collect_scoped_outputs(work_root, scope)
    producers = _index_script_producers(work_root, src_root)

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
    contracts_checked["phase6_scripts_linted"] = _audit_phase6_scripts(work_root, root, errors)

    for fp in scoped:
        rel = fp.relative_to(root).as_posix()
        is_frozen_phase = fp.parent.parent.name in ("phase3a_execution_safety", "phase3b_denovo_discovery", "phase4_final_synthesis")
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

        # 3. Schema-driven scientific contracts + recursive swallowed-error / BH-FDR invariants
        _scan_recursive_invariants(data, rel, errors)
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
        prod = producers.get(fp.name)
        if prod is not None and not is_frozen_phase:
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

    # 5. Biosecurity check across all work/*/cache/*.json
    for cfp in sorted(work_root.glob("*/cache/*.json")):
        contracts_checked["cache_files"] += 1
        if SEQ_GUARD_RE.search(cfp.read_text(encoding="utf-8", errors="ignore")):
            errors.append(f"BIOSECURITY_HIT_CACHE: {cfp.relative_to(root).as_posix()}")

    if strict_mtime:
        for s in stale:
            errors.append(f"STALE_OUTPUT: {s['output']} older than {s['newer_dep']} by {s['delta_seconds']}s")

    return {
        "scope": scope,
        "strict_mtime": strict_mtime,
        "n_outputs_checked": len(scoped),
        "contracts_checked": contracts_checked,
        "stale": stale,
        "legacy_notes": legacy_notes,
        "errors": errors,
        "passed": len(errors) == 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify work/*/outputs/*.json RFC-8259, biosecurity, contracts, and staleness.")
    parser.add_argument("--scope", choices=("active", "all"), default="active")
    parser.add_argument("--strict-mtime", action="store_true", help="Fail if any output JSON is older than its script or imported src/carbon_als module.")
    parser.add_argument("--print-digest", action="append", default=None, help="Print exact status_digest key-value tables for work/phase6_post_v20/outputs/<prefix>*.json (repeatable).")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)

    rep = audit_work_outputs(args.root, scope=args.scope, strict_mtime=args.strict_mtime)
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
