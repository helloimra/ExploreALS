"""Candidate-agnostic release-blueprint, watch-card abstract caveat, multi-tissue threshold,
negation-safe text-boolean, API-pagination completeness, quarantined-dataset co-occurrence,
fold-vs-percent arithmetic, and prose-compression hygiene guards.

Distilled from Phase 13 Waves 4E, 4F, and Wave 5 retrospectives to close recurring blindspots:
  1. Bi-directional target-file matrix blast-radius closure (forward existence + reverse grep).
  2. Curated watch-card raw-abstract caveat conservation (LOQ/imputation, exploratory, preclinical scope).
  3. Multi-tissue threshold scoping (preventing unqualified `<T` claims when a secondary tissue breaches).
  4. Negation-safe boolean text matching (preventing `'0 GWAS'` / `'no Mendelian'` false positives).
  5. Paginated API exact-completeness & fixed-stride mismatch detection.
  6. Quarantined-dataset co-occurrence enforcement across active registries/dossiers/monographs.
  7. Inline fold-change vs. percent-increase arithmetic parity (`3.4-to-5.2x` vs `+237% to +418%`).
  8. Prose-compression hygiene (space-before-extension collapse & total-vs-subset SASA/area conflation).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

DEFAULT_BLAST_SCAN_DIRS: tuple[str, ...] = (
    "scripts",
    "src",
    "registries",
    "schemas",
    "work/phase4_final_synthesis",
    "work/phase3a_execution_safety",
    "work/phase3b_denovo_discovery",
)
DEFAULT_BLAST_SUFFIXES: frozenset[str] = frozenset({".py", ".csv", ".json", ".md", ".js", ".cff"})

_NEGATION_PREFIX_RE = re.compile(
    r"(?:\b(?:0|zero|no|none|without|not|never|null|absent|lacks?|lacking|unproven|untested)\b"
    r"|\bfail(?:s|ed)?\s+to\b"
    r"|\b0/\d+\b)",
    re.IGNORECASE,
)

_LOQ_ABSTRACT_RE = re.compile(
    r"(?:below\s+(?:the\s+)?(?:assay\s+)?(?:detection\s+limit|limit\s+of\s+(?:detection|quantification)|lloq|lod)"
    r"|rely\s+on\s+imputation|relies\s+on\s+imputation)",
    re.IGNORECASE,
)
_LOQ_CARD_RE = re.compile(r"(?:detection\s+limit|loq|lloq|lod|imput)", re.IGNORECASE)

_EXPLORATORY_ABSTRACT_RE = re.compile(
    r"(?:exploratory\s+and\s+hypothesis[- ]generating|regarded\s+as\s+exploratory|external\s+validation\s+(?:is\s+)?(?:needed|required|pending|could\s+establish))",
    re.IGNORECASE,
)
_EXPLORATORY_CARD_RE = re.compile(
    r"(?:exploratory|hypothesis[- ]generating|external\s+validation|post[- ]hoc|retrospective)",
    re.IGNORECASE,
)

_ANIMAL_MODEL_RE = re.compile(r"\b(?:mouse|mice|murine|rodent|rat|rats|drosophila|zebrafish)\b", re.IGNORECASE)
_HUMAN_COHORT_RE = re.compile(
    r"\b(?:patient|patients|participant|participants|human|clinical|cohort|biobank|post[- ]?mortem|iPSC)\b",
    re.IGNORECASE,
)
_PRECLINICAL_CARD_RE = re.compile(
    r"\b(?:mouse|mice|murine|rodent|rat|rats|drosophila|zebrafish|preclinical|in\s+vitro|animal)\b",
    re.IGNORECASE,
)


def audit_target_matrix_blast_radius(
    root: Path,
    target_relpaths: Iterable[str],
    symbol_patterns: Mapping[str, str | re.Pattern[str]],
    *,
    scan_dirs: Sequence[str] = DEFAULT_BLAST_SCAN_DIRS,
    include_files: Sequence[str] = ("README.md", "CITATION.cff", "LICENSE-DATA.md"),
    allowed_suffixes: frozenset[str] = DEFAULT_BLAST_SUFFIXES,
    new_file_relpaths: Iterable[str] = (),
) -> dict[str, Any]:
    """Enforce bi-directional closure on a release Target-File Change Matrix:
    1. Forward: every declared existing relpath exists on disk and has 0 duplicates.
    2. Reverse: 0 active files outside target_relpaths match any retired/modified symbol pattern.
    """
    raw_list = [str(p).replace("\\", "/").strip() for p in target_relpaths]
    seen: set[str] = set()
    duplicates: list[str] = []
    for rel in raw_list:
        if rel in seen:
            duplicates.append(rel)
        seen.add(rel)
    new_set = {str(p).replace("\\", "/").strip() for p in new_file_relpaths}

    missing_declared = sorted(rel for rel in seen if rel not in new_set and not (root / rel).is_file())

    compiled = {
        name: (pat if isinstance(pat, re.Pattern) else re.compile(pat))
        for name, pat in symbol_patterns.items()
    }
    scan_files: list[Path] = []
    for rel_f in include_files:
        fp = root / rel_f
        if fp.is_file():
            scan_files.append(fp)
    for rel_d in scan_dirs:
        sdir = root / rel_d
        if not sdir.is_dir():
            continue
        for fp in sorted(sdir.rglob("*")):
            if not fp.is_file():
                continue
            if any(part in ("__pycache__", "outputs", "cache", ".git") for part in fp.parts):
                continue
            if fp.suffix.lower() in allowed_suffixes:
                scan_files.append(fp)

    outside_leaks: dict[str, list[str]] = {name: [] for name in compiled}
    for fp in scan_files:
        rel = fp.relative_to(root).as_posix()
        if rel in seen:
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for name, pat in compiled.items():
            if pat.search(txt):
                outside_leaks[name].append(rel)

    outside_leaks = {k: sorted(set(v)) for k, v in outside_leaks.items()}
    total_leaks = sum(len(v) for v in outside_leaks.values())
    passed = (len(duplicates) == 0) and (len(missing_declared) == 0) and (total_leaks == 0)
    return {
        "passed": passed,
        "n_declared": len(seen),
        "duplicate_relpaths": sorted(set(duplicates)),
        "missing_declared": missing_declared,
        "outside_matrix_leaks": outside_leaks,
        "total_leaks": total_leaks,
    }


def audit_watch_card_abstract_caveats(
    watch_cards: Sequence[Mapping[str, Any]],
    abstract_by_id: Mapping[str, str],
    *,
    id_key: str = "record_id",
    finding_key: str = "verified_finding",
) -> dict[str, Any]:
    """Verify curated watch cards preserve primary LOQ/imputation, exploratory, and preclinical-species caveats
    present in raw cached full abstracts, and contain zero unescaped Markdown table pipes (`|`).
    """
    missing_abstract_ids: list[str] = []
    omitted_caveats: list[dict[str, str]] = []
    pipe_leaks: list[str] = []

    for card in watch_cards:
        rid = str(card.get(id_key) or "").strip()
        finding = str(card.get(finding_key) or "")
        if "|" in finding:
            pipe_leaks.append(rid)
        raw_abs = abstract_by_id.get(rid)
        if raw_abs is None or not str(raw_abs).strip():
            missing_abstract_ids.append(rid)
            continue
        abs_txt = str(raw_abs)
        if _LOQ_ABSTRACT_RE.search(abs_txt) and not _LOQ_CARD_RE.search(finding):
            omitted_caveats.append({"record_id": rid, "caveat_type": "loq_or_imputation"})
        if _EXPLORATORY_ABSTRACT_RE.search(abs_txt) and not _EXPLORATORY_CARD_RE.search(finding):
            omitted_caveats.append({"record_id": rid, "caveat_type": "exploratory_or_external_validation"})
        if _ANIMAL_MODEL_RE.search(abs_txt) and not _HUMAN_COHORT_RE.search(abs_txt) and not _PRECLINICAL_CARD_RE.search(finding):
            omitted_caveats.append({"record_id": rid, "caveat_type": "preclinical_model_scope"})

    passed = (len(missing_abstract_ids) == 0) and (len(omitted_caveats) == 0) and (len(pipe_leaks) == 0)
    return {
        "passed": passed,
        "n_checked": len(watch_cards),
        "missing_abstract_ids": missing_abstract_ids,
        "omitted_caveats": omitted_caveats,
        "unescaped_pipe_ids": pipe_leaks,
    }


def check_multitissue_threshold_scope(
    rows: Sequence[Mapping[str, Any]],
    *,
    metric_cols: Sequence[str],
    threshold: float,
    abs_mode: bool = True,
    claimed_scope: str = "all_tissues",
    single_tissue_col: str | None = None,
    row_id_key: str = "interval_id",
) -> dict[str, Any]:
    """Verify threshold summaries across multi-tissue tables never silently omit secondary-tissue breaches."""
    if not metric_cols:
        raise ValueError("metric_cols must be non-empty")
    if claimed_scope not in ("all_tissues", "single_tissue"):
        raise ValueError(f"Unsupported claimed_scope: {claimed_scope!r}")
    if claimed_scope == "single_tissue" and single_tissue_col not in metric_cols:
        raise ValueError("single_tissue_col must be present in metric_cols")

    worst_by_col: dict[str, float | None] = {}
    breaches_by_col: dict[str, list[dict[str, Any]]] = {}
    for col in metric_cols:
        vals: list[float] = []
        breaches: list[dict[str, Any]] = []
        for idx, r in enumerate(rows):
            v = r.get(col)
            if v is None or isinstance(v, bool):
                continue
            fv = float(v)
            mag = abs(fv) if abs_mode else fv
            vals.append(mag)
            if mag >= threshold:
                breaches.append({"row_id": str(r.get(row_id_key, idx)), "value": fv})
        worst_by_col[col] = round(max(vals), 4) if vals else None
        breaches_by_col[col] = breaches

    if claimed_scope == "all_tissues":
        passed = all(worst_by_col[c] is not None and len(breaches_by_col[c]) == 0 for c in metric_cols)
        breaching_other: dict[str, list[dict[str, Any]]] = {}
    else:
        assert single_tissue_col is not None
        passed = worst_by_col[single_tissue_col] is not None and len(breaches_by_col[single_tissue_col]) == 0
        breaching_other = {c: b for c, b in breaches_by_col.items() if c != single_tissue_col and b}

    return {
        "passed": passed,
        "claimed_scope": claimed_scope,
        "single_tissue_col": single_tissue_col,
        "threshold": threshold,
        "worst_by_col": worst_by_col,
        "breaches_by_col": breaches_by_col,
        "breaching_other_tissues": breaching_other,
        "requires_secondary_tissue_disclosure": bool(breaching_other),
    }


def parse_negation_safe_boolean(
    text: str,
    positive_patterns: Sequence[str | re.Pattern[str]],
    *,
    negation_window_chars: int = 32,
) -> dict[str, Any]:
    """Match positive patterns while rejecting explicitly negated occurrences (e.g. '0 ALS/FTD GWAS')."""
    affirmed: list[dict[str, Any]] = []
    negated: list[dict[str, Any]] = []
    for raw_p in positive_patterns:
        pat = raw_p if isinstance(raw_p, re.Pattern) else re.compile(raw_p, re.IGNORECASE)
        for m in pat.finditer(text or ""):
            lo = max(0, m.start() - negation_window_chars)
            prefix = (text or "")[lo : m.start()]
            # Restrict prefix window to the active clause after any sentence/semicolon/comma break
            clause_prefix = re.split(r"[.;,\n]", prefix)[-1]
            hit = {"match": m.group(0), "span": [m.start(), m.end()], "clause_prefix": clause_prefix.strip()}
            if _NEGATION_PREFIX_RE.search(clause_prefix):
                negated.append(hit)
            else:
                affirmed.append(hit)
    return {
        "matched": len(affirmed) > 0,
        "affirmed_matches": affirmed,
        "negated_matches": negated,
    }


def check_paginated_api_completeness(
    fetched_count: int,
    reported_total: int | None,
    *,
    page_sizes: Sequence[int] | None = None,
    assumed_fixed_step: int | None = None,
) -> dict[str, Any]:
    """Assert lossless pagination (`fetched_count == reported_total`) and detect fixed-stride page-size mismatches."""
    exact_complete = (reported_total is not None) and (reported_total >= 0) and (fetched_count == reported_total)
    step_mismatch = False
    min_nonfinal_page: int | None = None
    if page_sizes:
        nonfinal = list(page_sizes[:-1]) if len(page_sizes) > 1 else []
        if nonfinal:
            min_nonfinal_page = min(nonfinal)
            if assumed_fixed_step is not None and min_nonfinal_page < assumed_fixed_step:
                step_mismatch = True
    return {
        "passed": bool(exact_complete and not step_mismatch),
        "exact_complete": exact_complete,
        "fetched_count": fetched_count,
        "reported_total": reported_total,
        "shortfall": (reported_total - fetched_count) if reported_total is not None else None,
        "min_nonfinal_page_size": min_nonfinal_page,
        "fixed_step_mismatch_detected": step_mismatch,
    }


QUARANTINED_DATASET_TOKENS: tuple[str, ...] = ("PXD062542", "Spiteri", "PXD061429")
_QUARANTINE_QUAL_RE = re.compile(r"\b(?:quarantin\w*|excluded|withdrawn|unauditable|raw-only|zero-spiteri)\b", re.IGNORECASE)

_FOLD_PCT_RANGE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:-to-|–|-|to)\s*(\d+(?:\.\d+)?)x\s+"
    r"[A-Za-z0-9_-]+(?:\s+[A-Za-z0-9_-]+){0,3}\s*"
    r"\(\s*\+(\d+(?:\.\d+)?)%\s*(?:to|–|-)\s*\+(\d+(?:\.\d+)?)%\s*\)",
    re.IGNORECASE,
)
_FOLD_PCT_SINGLE_RE = re.compile(
    r"(\d+(?:\.\d+)?)x\s+(?:increase|gain|rise|surge|shunting|elevation|expansion|upregulation)\s*"
    r"\(\s*\+(\d+(?:\.\d+)?)%\s*\)",
    re.IGNORECASE,
)
_SPACE_EXT_COLLAPSE_RE = re.compile(
    r"\b\d+\s+(?:human|mouse|rat|raw|binary|paired)\.(?:raw|msfView|xlsx|csv|tsv|bed|bam|vcf|json)\b",
    re.IGNORECASE,
)
_REF_AREA_PCT_RE = re.compile(
    r"(\d{1,3}(?:,\d{3})+|\d{3,})(?:\.\d+)?\s*(?:Å²|A\^2|square\s+angstroms)\s*"
    r"\([^()]{0,40}?(\d+(?:\.\d+)?)%\s*(apolar|hydrophobic|polar)",
    re.IGNORECASE,
)
_SUM_AREA_SUBSET_RE = re.compile(
    r"(\d{1,3}(?:,\d{3})+|\d{3,})(?:\.\d+)?\s*(?:Å²|A\^2|square\s+angstroms)\s+"
    r"(apolar|hydrophobic|polar)\b",
    re.IGNORECASE,
)


def audit_quarantined_dataset_cooccurrence(
    text: str,
    surface: str,
    *,
    tokens: Sequence[str] = QUARANTINED_DATASET_TOKENS,
    window_chars: int = 240,
) -> list[str]:
    """Fail if any quarantined dataset token appears without an explicit quarantine/exclusion qualifier nearby."""
    errs: list[str] = []
    if not text:
        return errs
    for tok in tokens:
        pat = re.compile(rf"\b{re.escape(tok)}\b", re.IGNORECASE)
        for m in pat.finditer(text):
            lo = max(0, m.start() - window_chars)
            hi = min(len(text), m.end() + window_chars)
            ctx = text[lo:hi]
            if not _QUARANTINE_QUAL_RE.search(ctx):
                errs.append(
                    f"UNQUARANTINED_DATASET_MENTION[{surface}]: '{m.group(0)}' lacks quarantine/exclusion "
                    f"qualifier within +/-{window_chars} chars ({ctx[:120]!r})"
                )
    return errs


def check_fold_vs_pct_arithmetic(text: str, surface: str, *, tol: float = 0.25) -> list[str]:
    """Verify paired fold-change vs percent-increase phrases obey `fold ~= 1 + pct/100` within `tol`."""
    errs: list[str] = []
    if not text:
        return errs
    for m in _FOLD_PCT_RANGE_RE.finditer(text):
        lo_x, hi_x, lo_pct, hi_pct = (float(x) for x in m.groups())
        exp_lo, exp_hi = 1.0 + lo_pct / 100.0, 1.0 + hi_pct / 100.0
        if abs(lo_x - exp_lo) > tol or abs(hi_x - exp_hi) > tol:
            errs.append(
                f"FOLD_PCT_ARITHMETIC_MISMATCH[{surface}]: '{m.group(0)}' implies "
                f"{exp_lo:.2f}x-{exp_hi:.2f}x (tol={tol})"
            )
    for m in _FOLD_PCT_SINGLE_RE.finditer(text):
        val_x, pct = float(m.group(1)), float(m.group(2))
        exp_x = 1.0 + pct / 100.0
        if abs(val_x - exp_x) > tol:
            errs.append(
                f"FOLD_PCT_ARITHMETIC_MISMATCH[{surface}]: '{m.group(0)}' implies {exp_x:.2f}x (tol={tol})"
            )
    return errs


def check_prose_compression_and_ext_hygiene(text: str, surface: str) -> list[str]:
    """Catch collapsed spaces before file extensions (e.g. '50 human.raw') caused by punctuation sanitizers."""
    errs: list[str] = []
    if not text:
        return errs
    for m in _SPACE_EXT_COLLAPSE_RE.finditer(text):
        errs.append(f"SPACE_BEFORE_EXT_COLLAPSE[{surface}]: '{m.group(0)}' (missing space before extension)")
    return errs


def check_area_subset_conflation(summary_text: str, reference_text: str, surface: str, *, rel_tol: float = 0.02) -> list[str]:
    """Flag summary/pill claims attributing a total area value directly to a percentage subset (e.g. '1,316 Å² apolar'
    when companion detail states '1,316.37 Å² (72.6% apolar)')."""
    errs: list[str] = []
    if not summary_text or not reference_text:
        return errs
    ref_totals: list[tuple[float, str, float]] = []
    for m_ref in _REF_AREA_PCT_RE.finditer(reference_text):
        val = float(m_ref.group(1).replace(",", ""))
        pct = float(m_ref.group(2))
        qual = m_ref.group(3).lower()
        if pct < 95.0:
            ref_totals.append((val, qual, pct))
    if not ref_totals:
        return errs
    for m_sum in _SUM_AREA_SUBSET_RE.finditer(summary_text):
        s_val = float(m_sum.group(1).replace(",", ""))
        s_qual = m_sum.group(2).lower()
        for r_val, r_qual, r_pct in ref_totals:
            if s_qual == r_qual and r_val > 0 and abs(s_val - r_val) / r_val <= rel_tol:
                errs.append(
                    f"TOTAL_VS_SUBSET_AREA_CONFLATION[{surface}]: summary writes '{m_sum.group(0)}' "
                    f"for total area ~{r_val:.1f} that is only {r_pct:.1f}% {r_qual}"
                )
                break
    return errs


# Empirical Phase 22 / 22B / 22C tool-calibration registry (queryable institutional memory; strictly opt-in)
BIOAI_TOOL_CALIBRATION_REGISTRY: dict[str, dict[str, str]] = {
    "synapse_fujita_wingo_qtls": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "Wingo 2025 Table S11 SMR exact parity (0.0 error on SARM1 -0.068714 & SCFD1 +0.131454); Fujita 2024 N=424 snRNA eQTLs",
        "decision_value_boundary": "Use for GWAS locus pleiotropy, cell-type sign inversion, and CSF biomarker genetic confounders; guard ROSMAP donor overlap & DLPFC MS != living-CSF immunoassay.",
        "reopen_criterion": "Add non-ROSMAP spinal MN single-cell eQTLs or living-CSF immunoassay pQTLs when public.",
    },
    "alphafold3_web_multimers": {
        "status": "EXPLORATORY_UNPROVEN",
        "benchmark_anchor": "PDB 6LT0 C9orf72 C-alpha RMSD 1.30 A (whole trimer 4.71 A across 1,114 Ca); ipSAE interface scoring",
        "decision_value_boundary": "Use for domain-bounded PPI competition, isoform/truncation complex loss, or PTM-gated contacts (<=5,000 tokens, supported CCD ions/PTMs only); strictly UNPROVEN_UNTESTED; never export .cif/PAE.",
        "reopen_criterion": "Wet-lab co-IP, cryo-EM, or mutagenesis validation required to promote beyond UNPROVEN_UNTESTED.",
    },
    "afdb_complexes_interpron": {
        "status": "EXPLORATORY_UNPROVEN",
        "benchmark_anchor": "ATG4B Val319 truncation across 5 AFDB complexes (33.3-38.3%) vs truncated crystal PDB 2Z0D (7.7%); SOD1 2C9V control",
        "decision_value_boundary": "Use for NMD-escape-conditional exon-truncation overlays and unannotated domain discovery; keep in amber caveats.",
        "reopen_criterion": "Experimental full-length protein isoform quantification required.",
    },
    "alphagenome2_variant_scoring": {
        "status": "EXPLORATORY_UNPROVEN",
        "benchmark_anchor": "IL1RL1 rs1420101 216.8x endothelial ratio & MOBP/CFL1/TNIP1 allele-verified signals; Gate 2.2 allelic sign failed (8/13)",
        "decision_value_boundary": "Use only with GWAS/QTL-matched REF/ALT alleles to triangulate cis-regulatory/splicing mechanisms; WT TDP-43-intact 1-nt midpoints cannot certify full 18-nt SSO potency.",
        "reopen_criterion": "TDP-43-depleted conditional models or experimental splicing reporter concordance.",
    },
    "borzoi_crosscheck": {
        "status": "EXPLORATORY_UNPROVEN",
        "benchmark_anchor": "Independent strand-filtered RNA-seq/CAGE cross-check against AlphaGenome 2",
        "decision_value_boundary": "Optional independent model-family sanity check on cis-regulatory variant polarity; never standalone tiering evidence.",
        "reopen_criterion": "Human neuronal perturbation benchmark.",
    },
    "alphamissense_immune_receptors": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "Zero interface enrichment on verified IL1RL1/IL33 crystal PDB 4KC3 (0.355 vs 0.365, p=0.625)",
        "decision_value_boundary": "Do not use AlphaMissense to discount binding interfaces on fast-evolving immune receptors/cytokines.",
        "reopen_criterion": "Structure-aware non-MSA pathogenicity model passing verified immune-complex positive controls.",
    },
    "cellgemma_e4b_cns": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "Failed neuronal/CNS transfer & Treg calibration gates; requires BF16 parity verification",
        "decision_value_boundary": "Do not use for ALS CNS target prioritization or cross-tissue perturbation scoring.",
        "reopen_criterion": "CNS-pretrained release passing held-out human motor-neuron perturbation benchmarks.",
    },
    "txgemma_2b_bbb_pgp": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "BBB_Martins memorizes 12 in-TDC drugs (AUROC 1.000 -> 0.771 held-out < Wager CNS MPO 0.778); Pgp_Broccatelli models inhibition, not efflux",
        "decision_value_boundary": "Do not use for CNS BBB/Kp,uu or P-gp efflux ranking; use Wager CNS MPO v1 + primary human/NHP Kp,uu.",
        "reopen_criterion": "Leakage-free human Kp,uu benchmark beating Wager CNS MPO on held-out CNS drugs.",
    },
    "rigid_autodock_vina": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "Mismatched PIKfyve decoy Apilimod (-9.75 kcal/mol) outscored cross-docked G150 (-8.06 kcal/mol) in human cGAS PDB 9MDC",
        "decision_value_boundary": "Do not rank compounds or targets using unprotonated rigid-receptor AutoDock Vina; pair any future docking with matched mismatched-target decoys & protonation.",
        "reopen_criterion": "Explicit pH-7.4 protonated induced-fit/MD pipeline passing mismatched-target decoy & congeneric SAR controls.",
    },
    "grid_pocket_detect": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "4,087-7,650 A3 exterior-hull inflation; 20-24 A miss on co-crystal centers; YKT6 WT vs Y64C cavities 35.12 A apart (0/10 shared residues)",
        "decision_value_boundary": "Do not use detect.py exterior grid pockets for druggability or mutant cavity-volume claims.",
        "reopen_criterion": "Holo-calibrated Voronoi/alpha-sphere cavity detector passing >=4/4 co-crystal recall controls.",
    },
    "boltz_cloud_api": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "CP-0 live probe returned HTTP 402 payment_required (credit-gated)",
        "decision_value_boundary": "Skip unless explicitly funded; use free AlphaFold 3 Web Server or experimental PDBs instead.",
        "reopen_criterion": "Local open-weights GPU deployment or explicitly authorized API credits.",
    },
    # --- Phase 23 Exploratory Tools Pilot Calibrations (25 distinct tools across 24 rows) ---
    "humap3_omnipath_complexes": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "4/4 positive anchors (C9orf72-SMCR8/WDR41, CYFIP2-WAVE, TBK1-TANK/AZI2); 0/2 negative pairs (CFAP410-SARM1/IL1RL1); recovered CFAP410-NEK1 (huMAP3_02277.1 conf=1), YKT6-STX17-SNAP29, DNAJC7-HSPA8",
        "decision_value_boundary": "Opt-in empirical cross-check for AF3 multimers; check source provenance inside OmniPath because CFAP410-NEK1 echoes hu.MAP/hu.MAP2/hu.MAP3 (not independent CORUM), and absence of transient E3/membrane pairs is UNPROVEN_UNTESTED.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "omnipath_enzyme_substrate_curated": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "LIMK1->CFL1:S3 & TBK1->OPTN/SQSTM1 recovered; curated SARM1=0 & IL1RL1=0 after catching 1 REACH_ProtMapper NLP false positive (IL1RL1->RB1:S807)",
        "decision_value_boundary": "Opt-in empirical cross-check for AlphaFold Kinome predictions; MUST exclude REACH_ProtMapper/ProtMapper NLP text-mining rows and separate database-curated (SIGNOR/PhosphoSite/KEA) from *_MIMP motif predictions.",
        "reopen_criterion": "Maintained active empirical oracle with mandatory curated-source filter.",
    },
    "alphafill_cofactor_transplants": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "PFKP (ATP/CO), NADSYN1 (AMP/DND), YKT6 (GER/DPV clean TCS<=0.25 vs clashing FAR/DPO TCS>0.25); 3/12 targets had no homolog record",
        "decision_value_boundary": "Opt-in cofactor/lipid pocket verification on AlphaFold models; MUST inspect all 4 validation metrics (sequence_identity, best_local_rmsd, global_rmsd, clash_score/TCS) rather than RMSD alone.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "threed_beacons_structure_summary": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "10/10 ALS targets resolved across PDBe, AlphaFold DB, SWISS-MODEL, PED, Bindome, AlphaFill",
        "decision_value_boundary": "Opt-in target-level inventory separating experimentally determined PDBe vs ab-initio/ensemble coverage.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "finngen_r12_phewas": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "TCF7L2 rs7903146->T2D p=1.05e-282; 11/11 ALS SNPs resolved (IL1RL1 rs1420101 13 GWS asthma/COPD; GPNMB rs858239 top hit PD p=2.09e-04)",
        "decision_value_boundary": "Opt-in common-variant human pleiotropy & biomarker genetic-confounder scan (FinnGen r12 up to 500,348 Finns); account for Finnish founder LD.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "gencc_clingen_impc_validity_ko": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "TBK1 & SOD1 Definitive ALS validity; OR2T11=0 assertions/0 IMPC; flagged CFAP410 ciliopathy, CYFIP2 DEE65, CLCN3 seizures, NEK1 46 IMPC calls & Cyfip2/Scfd1/Xpot/Gpx3 mortality",
        "decision_value_boundary": "Opt-in human monogenic safety liability and standardized mouse KO phenotyping; treat 0 IMPC calls as potentially untested line rather than viable null.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "pharos_ligand_targets": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "Baricitinib (7 targets incl. JAK1/2/AAK1/TYK2), Guanabenz (ADRA2A pAct=7.82), Riluzole (8), Apilimod (PIKFYVE 7.85), NONEXISTENT=0",
        "decision_value_boundary": "Opt-in polypharmacology & off-target lookup (superior to BindingDB); cross-check ChEMBL/FDA for recent/regional approvals absent in TCRD (e.g., Deucravacitinib, Edaravone).",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "spliceai_gtex_v10_encori_opencravat": {
        "status": "VALIDATED_EMPIRICAL",
        "benchmark_anchor": "SpliceAI pos ctrl 0.827 & CFL1 rs1939212 0.690 donor loss (matching AG2 0.417); GTEx v10 MOBP >=100 spinal sQTLs (0 cortex) & CHI3L1/GPNMB cortex sQTLs; ENCORI 10/10 TARDBP-bound vs HBB=0; OpenCRAVAT 18/18 consequence+CADD",
        "decision_value_boundary": "Opt-in splicing/RBP/transcript triangulation; SpliceAI is WT-TDP-43-intact and null outside gene bodies; GTEx v10 gene-level sQTLs require colocalization before assigning to a GWAS SNP (check pagination cap >=100); OpenCRAVAT GERP/PhastCons sparse on non-coding SNPs.",
        "reopen_criterion": "Maintained active empirical oracle.",
    },
    "genebass_ukb_plof_phewas": {
        "status": "DOMAIN_BOUNDED_OPT_IN",
        "benchmark_anchor": "PCSK9 pLoF->LDL p=3.58e-132 (n=376,106); resolved 7/10 genes, 3/10 (SCFD1, CFAP410, SARM1) timed out at 90s upstream",
        "decision_value_boundary": "Opt-in for targeted 1-3 gene systemic pLoF safety checks only (not bulk sweeps; underpowered for rare MND; store timeouts as null/UNMEASURED, never 0).",
        "reopen_criterion": "Upstream API latency fix or local Hail/summary table staging.",
    },
    "swissadme_boiled_egg_pgp": {
        "status": "DOMAIN_BOUNDED_OPT_IN",
        "benchmark_anchor": "Matched alphabetical n=17 (A-L) native binary BBB AUROC 0.8000 (0/7 FP [59.0-100.0%], 6/10 sens) & custom 3-tier ordinal AUROC 0.9214 / non-TDC BBB_Martins n=11 1.0000 (0/4 FP [39.8-100.0%], vs Wager 0.9286, TxGemma 0.8393), catching Baricitinib/Colchicine/Deucravacitinib",
        "decision_value_boundary": "Opt-in secondary efflux/BBB screen for <=10 priority drugs only (hard ~17-call per-session HTTP 403 quota — never bypass; false negatives across BOILED-Egg TPSA >79 A^2 polarity and carrier-mediated uptake bounds like Apilimod/Censavudine/Lamotrigine/Icerguastat).",
        "reopen_criterion": "Local open implementation or higher sanctioned quota.",
    },
    "l1000fwd_connectivity": {
        "status": "DOMAIN_BOUNDED_OPT_IN",
        "benchmark_anchor": "TP53 positive control 50/50 q<=0.05 (min_q=1.60e-32); 0/3 random gene draws at q<=0.05; Kozareva TARDBP-KD opposite 10 hits (min_q=0.0041)",
        "decision_value_boundary": "Exploratory hypothesis generation only (all hits reside in immortalized cancer cell lines VCAP/PC3/MCF7/A375 on 978 landmark genes, not human motor neurons; live API zscore sign is inverted vs docstring: similar<0, opposite>0).",
        "reopen_criterion": "Human neuronal perturbation connectivity atlas.",
    },
    "protein_design_campaign_path_a": {
        "status": "DOMAIN_BOUNDED_OPT_IN",
        "benchmark_anchor": "Bundled preflight_submission.py matched 4/4 format/disclosure/prompt-injection fixtures; Path A lacks ESMFold (HTTP 410) & Phobius (HTTP 400)",
        "decision_value_boundary": "Opt-in zero-key target QC and submission disclosure hygiene only; wet-lab de novo binder design requires Path B GPU engines and remains out of CarbonALS biosecurity scope.",
        "reopen_criterion": "Authorized Path B campaign if explicitly commissioned.",
    },
    "mobidb_disorder_ptms": {
        "status": "DOMAIN_BOUNDED_OPT_IN",
        "benchmark_anchor": "CFAP410 (28.5%), CHMP7 (15.7%), NEK1 (11.9%, 15 PTMs), STMN2 (5 UniProt phosphoserines); missed monomeric coiled-coil IDP disorder in STMN2 (null)",
        "decision_value_boundary": "Opt-in UniProt PTM & linear-disorder lookup; ALWAYS pair with DisProt/NMR and AlphaFold PAE/pLDDT so coupled-folding IDPs (like STMN2) are never misclassified as ordered.",
        "reopen_criterion": "Pair with structural ensemble/pLDDT metrics.",
    },
    "c2s_scale_gemma2_2b": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "Failed 4 kill-switches on RX 9070 XT Vulkan (Q8_0 GGUF): PBMC HVG collapse (0.133/0.0), CNS rank-order insensitivity (10/12 unchanged on reverse/shuffle; pooled broad acc rose 0.5185->0.7407), 5/5 random mode-collapse to 'endothelial cell', ALS MN oligodendrocyte myelin hallucination (MBP/PLP1/MOG/ST18) & ALS microglia top-20 ribo/MT rank shift (0.80 vs 0.05)",
        "decision_value_boundary": "Default: SKIP. Do not use C2S-Scale-Gemma-2-2B for ALS disease/TDP-43 perturbation or zero-shot cell-type annotation.",
        "reopen_criterion": "Larger or CNS/perturbation-calibrated release passing rank-order sensitivity, random-input calibration, and human motor-neuron TDP-43 KD controls without lineage hallucination.",
    },
    "bindingdb_compound_targets": {
        "status": "QUARANTINED_FAILED_CALIBRATION",
        "benchmark_anchor": "Returned 0 affinities for 5/8 tested ALS drugs (Riluzole, Apilimod, Guanabenz, Edaravone, Deucravacitinib); REST endpoint ignores similarity_cutoff",
        "decision_value_boundary": "Default: SKIP. Use Pharos_get_ligand_targets and ChEMBL instead.",
        "reopen_criterion": "Upstream BindingDB REST similarity-filtering fix.",
    },
    "esmfold_api_and_admetai_and_phobius": {
        "status": "UNAVAILABLE_UPSTREAM",
        "benchmark_anchor": "Phase 23 CP-0 probes: ESMFold HTTP 410 Gone (Meta retired API), ADMETAI missing local admet-ai wheel, EBI Phobius HTTP 400 fair-use block (MGI_get_phenotypes superseded by IMPC)",
        "decision_value_boundary": "Default: SKIP until upstream availability or local wheels change; substitute AFDB/AF3, SwissADME/Wager MPO, and IMPC.",
        "reopen_criterion": "Verified live CP-0 probe returning HTTP 200 and passing positive/negative anchor controls.",
    },
}

_AF3_WEB_SUPPORTED_LIGAND_CCDS: frozenset[str] = frozenset({
    "ATP", "ADP", "AMP", "GTP", "GDP", "GMP", "FAD", "FMN", "NAD", "NAP", "NDP", "HEM", "HEC",
    "CIT", "CLA", "CLB", "BGC", "GAL", "MAN", "NAG", "NDG", "FUC", "SIA", "BMA", "GLC", "OLE", "PLM", "MYR",
})
_AF3_WEB_SUPPORTED_ION_CCDS: frozenset[str] = frozenset({
    "MG", "ZN", "CL", "CA", "NA", "MN", "K", "FE", "CU", "CO",
})
_AF3_WEB_PTM_EXPECTED_AA: dict[str, str] = {
    "CCD_SEP": "S",
    "CCD_TPO": "T",
    "CCD_PTR": "Y",
    "CCD_ALY": "K",
    "CCD_M3L": "K",
    "CCD_HY3": "P",
}


def get_bioai_tool_status(tool_key: str) -> dict[str, str]:
    """Return calibrated Phase 22/22C registry status for a bio-AI or empirical tool (raises KeyError if unknown)."""
    if tool_key not in BIOAI_TOOL_CALIBRATION_REGISTRY:
        raise KeyError(f"Unknown bio-AI tool key {tool_key!r}; known keys: {sorted(BIOAI_TOOL_CALIBRATION_REGISTRY)}")
    return dict(BIOAI_TOOL_CALIBRATION_REGISTRY[tool_key])


def validate_af3_web_job_spec(
    jobs: Sequence[dict[str, Any]],
    *,
    max_tokens_limit: int = 5000,
) -> dict[str, Any]:
    """Validate an alphafoldserver.com batch JSON before manual upload (tokens, supported CCDs, PTM residue anchors)."""
    errs: list[str] = []
    if not isinstance(jobs, (list, tuple)) or not jobs:
        return {"valid": False, "n_jobs": 0, "max_tokens": 0, "errors": ["AF3_JOBPACK_EMPTY: jobs must be a non-empty list"]}

    allowed_entity_keys = {"proteinChain", "dnaSequence", "rnaSequence", "ligand", "ion"}
    max_tokens = 0
    for idx, job in enumerate(jobs):
        if not isinstance(job, dict):
            errs.append(f"AF3_JOB_NOT_DICT[{idx}]")
            continue
        jname = str(job.get("name") or f"job_{idx}")
        seqs = job.get("sequences")
        if not isinstance(seqs, list) or not seqs:
            errs.append(f"AF3_JOB_NO_SEQUENCES[{jname}]")
            continue
        job_tokens = 0
        for s_idx, item in enumerate(seqs):
            if not isinstance(item, dict) or len(item) != 1:
                errs.append(f"AF3_ENTITY_MALFORMED[{jname}:{s_idx}]: expected single-key entity dict")
                continue
            ekey, edata = next(iter(item.items()))
            if ekey not in allowed_entity_keys:
                errs.append(f"AF3_UNSUPPORTED_ENTITY_KEY[{jname}:{s_idx}]: {ekey!r}")
                continue
            if not isinstance(edata, dict):
                errs.append(f"AF3_ENTITY_DATA_NOT_DICT[{jname}:{s_idx}]")
                continue
            cnt = int(edata.get("count", 1) or 1)
            if ekey in ("proteinChain", "dnaSequence", "rnaSequence"):
                seq = str(edata.get("sequence") or "").strip().upper()
                if not seq:
                    errs.append(f"AF3_EMPTY_SEQUENCE[{jname}:{s_idx}]")
                    continue
                job_tokens += len(seq) * cnt
                for mod in edata.get("modifications") or []:
                    ptm_t = str(mod.get("ptmType") or "").strip().upper()
                    ptm_pos = int(mod.get("ptmPosition") or 0)
                    if not (1 <= ptm_pos <= len(seq)):
                        errs.append(f"AF3_PTM_OUT_OF_RANGE[{jname}:{s_idx}]: {ptm_t} at pos {ptm_pos} (len={len(seq)})")
                    elif ptm_t in _AF3_WEB_PTM_EXPECTED_AA:
                        exp_aa = _AF3_WEB_PTM_EXPECTED_AA[ptm_t]
                        obs_aa = seq[ptm_pos - 1]
                        if obs_aa != exp_aa:
                            errs.append(
                                f"AF3_PTM_RESIDUE_MISMATCH[{jname}:{s_idx}]: {ptm_t} requires {exp_aa} at pos {ptm_pos}, found {obs_aa}"
                            )
            elif ekey == "ligand":
                if "smiles" in edata:
                    errs.append(f"AF3_UNSUPPORTED_SMILES_ON_WEB[{jname}:{s_idx}]: alphafoldserver.com does not accept custom SMILES")
                raw_lig = str(edata.get("ligand") or "").strip().upper()
                ccd = raw_lig.removeprefix("CCD_")
                if ccd not in _AF3_WEB_SUPPORTED_LIGAND_CCDS:
                    errs.append(
                        f"AF3_UNSUPPORTED_WEB_LIGAND[{jname}:{s_idx}]: {raw_lig!r} is not in supported alphafoldserver.com CCD ligand set"
                    )
                job_tokens += 20 * cnt
            elif ekey == "ion":
                raw_ion = str(edata.get("ion") or "").strip().upper()
                ccd = raw_ion.removeprefix("CCD_")
                if ccd not in _AF3_WEB_SUPPORTED_ION_CCDS:
                    errs.append(f"AF3_UNSUPPORTED_WEB_ION[{jname}:{s_idx}]: {raw_ion!r} is not in supported alphafoldserver.com ion set")
                job_tokens += cnt
        max_tokens = max(max_tokens, job_tokens)
        if job_tokens > max_tokens_limit:
            errs.append(f"AF3_TOKEN_LIMIT_EXCEEDED[{jname}]: {job_tokens} > {max_tokens_limit} web server token ceiling")
    return {
        "valid": len(errs) == 0,
        "n_jobs": len(jobs),
        "max_tokens": max_tokens,
        "errors": errs,
    }
