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
    """Rule 10 AST lint on work/phase6_post_v20/scripts/*.py:
    1. Reject positional integer usecols=[0, 1, ...] across ALL phase6_post_v20 scripts (header-resolved only).
    2. Reject hardcoded bare literal True values inside `controls` / `controls_summary` dicts in Wave 2+ scripts (04_* onward).
    3. Reject positional DataFrame column indexing (.iloc[rows, <int/slice/list>]) & silent `except ...: pass` in Wave 4+ scripts (06* onward).
    """
    p6_scripts = sorted((work_root / "phase6_post_v20" / "scripts").glob("*.py"))
    for sfp in p6_scripts:
        rel_s = sfp.relative_to(root).as_posix()
        try:
            tree = ast.parse(sfp.read_text(encoding="utf-8"), filename=str(sfp))
        except SyntaxError as exc:
            errors.append(f"SYNTAX_ERROR_SCRIPT: {rel_s} ({exc})")
            continue
        is_wave2_plus = not sfp.name.startswith(("01_", "02_", "03"))
        is_wave4_plus = bool(re.match(r"^0[6-9]|^[1-9][0-9]", sfp.name))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                for kw in node.keywords:
                    if kw.arg == "usecols" and isinstance(kw.value, (ast.List, ast.Tuple)):
                        if any(isinstance(elt, ast.Constant) and isinstance(elt.value, int) and not isinstance(elt.value, bool) for elt in kw.value.elts):
                            errors.append(f"POSITIONAL_USECOLS_INT: {rel_s}:L{node.lineno} (resolve columns by header name, never integer index)")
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
    return len(p6_scripts)


def _audit_phase6_output_contracts(
    fp: Path,
    data: dict[str, Any],
    rel: str,
    errors: list[str],
    contracts_checked: dict[str, int],
) -> None:
    """Rule 10 output contracts on work/phase6_post_v20/outputs/*.json:
    1. Every interval record with `offtarget_status_v059` must include numeric `gc_pct` & `tm_phys_pops_c` (replacement parity).
    2. Measured AlphaGenome splicing parity count must match actual non-UNMEASURED/non-NO_PROXIMAL rows.
    3. Wave 2+ checkpoint outputs (cp4_* through cp9_*) must include a non-empty `contradictions_and_exclusions` dict.
    """
    if fp.parent.parent.name != "phase6_post_v20":
        return

    # 1. Interval biophysical completeness (catches surgical replacement records skipping GC/Tm)
    for key, val in data.items():
        if isinstance(val, list) and val and isinstance(val[0], dict) and "interval_id" in val[0] and "offtarget_status_v059" in val[0]:
            missing_bio = [
                str(r.get("interval_id"))
                for r in val
                if not isinstance(r.get("gc_pct"), (int, float)) or not isinstance(r.get("tm_phys_pops_c"), (int, float))
            ]
            if missing_bio:
                errors.append(f"INTERVAL_MISSING_BIOPHYSICS: {rel}@{key} missing gc_pct/tm_phys_pops_c on {len(missing_bio)} row(s): {missing_bio[:3]}")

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

    # 3. Adversarial ledger enforcement (mandatory on Wave 2+ cp4_..cp9_, counted everywhere present)
    adv = data.get("contradictions_and_exclusions")
    has_adv = isinstance(adv, dict) and any(bool(v) for v in adv.values())
    if has_adv:
        contracts_checked["adversarial_ledgers"] += 1
    elif re.match(r"^cp[4-9]", fp.name.lower()):
        errors.append(f"MISSING_ADVERSARIAL_LEDGER: {rel} (Wave 2+ outputs must emit non-empty top-level contradictions_and_exclusions)")

    # 4. Wave 2+ literal p==0.0 / q_bh==0.0 rounded-underflow guard (excludes synthetic self-test & permutation blocks)
    if re.match(r"^cp[4-9]", fp.name.lower()):
        p_key_re = re.compile(
            r"^(?:p_value|f_pvalue|p_mwu|p_welch|p_wilcoxon|p_paired_t|p_als|p_lrt|lrt_p|wald_p|"
            r"q_bh.*|.*_(?:p_te|p_als|lrt_p|wald_p|welch_p|mwu_p|fisher_p|q_bh|raw_l2fc_q))$"
        )
        sent_key_re = re.compile(r"(?:log2|l2fc|fold|ratio|beta|enrichment)", re.I)
        is_w4 = bool(re.match(r"^cp[6-9]", fp.name.lower()))

        def _walk_numeric_hygiene(obj: Any, path: str = "") -> None:
            if isinstance(obj, dict):
                for k, v in obj.items():
                    nxt = f"{path}.{k}" if path else str(k)
                    if any(tok in nxt for tok in ("self_check", "self_test", "synthetic", "shift_null", "perm")):
                        continue
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        fv = float(v)
                        if fv == 0.0 and p_key_re.match(str(k)):
                            errors.append(f"ROUNDED_P_ZERO_UNDERFLOW: {rel}@{nxt}=0.0 (format small p/q in scientific notation; never round to 0.0)")
                        if is_w4 and sent_key_re.search(str(k)) and abs(fv) in (99.0, 999.0, 9999.0):
                            errors.append(f"NUMERIC_SENTINEL_LEAK: {rel}@{nxt}={v} (use null + explicit boolean flag instead of numeric sentinel)")
                    elif isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, nxt)
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    if isinstance(v, (dict, list)):
                        _walk_numeric_hygiene(v, f"{path}[{i}]")

        _walk_numeric_hygiene(data)

    # 5. Wave 3+ (cp5_..cp9_) hybrid structural guards: study_design_context, dual calibration_gate, status_digest + sanity_checks
    if re.match(r"^cp[5-9]", fp.name.lower()):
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

        sd = data.get("status_digest")
        sc = data.get("sanity_checks")
        scalar_n = sum(1 for v in sd.values() if isinstance(v, (int, float, str, bool)) and v != "") if isinstance(sd, dict) else 0
        sd_ok = scalar_n >= 3 and isinstance(sc, dict) and len(sc) >= 1
        if not sd_ok:
            errors.append(f"MISSING_STATUS_DIGEST: {rel} (Wave 3+ requires status_digest with >=3 non-null scalars and non-empty sanity_checks)")
        if sdc_ok and cg_ok and sd_ok:
            contracts_checked["wave3_hybrids"] += 1

    # 6. Wave 4+ (cp6_..cp9_) provenance & digest hygiene: API-verified citations with primary IDs + jargon-free status_digest
    if re.match(r"^cp[6-9]", fp.name.lower()):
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
        jargon_re = re.compile(r"\b(?:Rule\s*[0-9]+|Guard\s*[A-Z])\b")
        sd = data.get("status_digest")
        dig_jargon_ok = True
        if isinstance(sd, dict):
            for dk, dv in sd.items():
                if isinstance(dv, str) and jargon_re.search(dv):
                    dig_jargon_ok = False
                    errors.append(f"DIGEST_WORKFLOW_JARGON: {rel}@status_digest.{dk} contains internal workflow jargon ({dv[:80]})")
        if cit_ok and dig_jargon_ok:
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
            _audit_phase6_output_contracts(fp, data, rel, errors, contracts_checked)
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
        out_dir = args.root / "work" / "phase6_post_v20" / "outputs"
        seen_dig: set[Path] = set()
        for pref in args.print_digest:
            for mfp in sorted(out_dir.glob(f"{pref}*.json")):
                if mfp in seen_dig:
                    continue
                seen_dig.add(mfp)
                d = json.loads(mfp.read_text(encoding="utf-8"))
                sd = d.get("status_digest")
                print(f"\n=== DIGEST: {mfp.name} ===")
                if isinstance(sd, dict):
                    for k, v in sd.items():
                        print(f"  {k}: {v}")
                else:
                    print("  (no status_digest block)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
