"""Donor-uniqueness, modality, and contrast-matching guardrails for CarbonALS loaders."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
import hashlib
from pathlib import Path
import re
import sys
from typing import Any
import urllib.request

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.phase1_batches.batch_runner_utils import (  # noqa: E402
    assert_contrast_pair,
    read_xlsx_sparse_safe,
    resolve_col,
    resolve_dataset_path,
)

ALLOWED_MODALITIES = {
    "RNA_SPLICING_MAJIQ",
    "RNA_SPLICING_LEAFCUTTER",
    "RNASEQ_DESEQ2",
    "RIBOSEQ_DESEQ2",
    "PROTEOMICS_DIA",
    "PROTEOMICS_CSF_TMT",
    "PROTEOMICS_CSF_DIA",
    "IPSC_MN_SURVIVAL_DAYS",
    "SPATIAL_VISIUM_PSEUDOBULK",
    "SNRNA_PSEUDOBULK_LOG2CPM",
    "RNASEQ_BULK_SUBTYPE",
}


def assert_unique_donors(donor_ids: Sequence[str], context: str) -> list[str]:
    """Fail immediately if technical replicates or sub-fractions from the same donor are pooled."""
    cleaned = [str(d).strip() for d in donor_ids if str(d).strip()]
    if not cleaned:
        raise ValueError(f"[{context}] Empty donor ID list.")
    if len(set(cleaned)) != len(cleaned):
        dups = sorted({x for x in cleaned if cleaned.count(x) > 1})
        raise AssertionError(
            f"PSEUDOREPLICATION BLOCKED in {context}: duplicate donor IDs pooled: {dups[:10]}"
        )
    return cleaned


def assert_modality(modality: str, dataset_id: str) -> str:
    """Enforce explicit assay-modality tagging so RNA-seq is never misreported as proteomics."""
    if modality not in ALLOWED_MODALITIES:
        raise ValueError(
            f"[{dataset_id}] Invalid modality '{modality}'; expected one of {sorted(ALLOWED_MODALITIES)}"
        )
    return modality


def numeric_clean(series: pd.Series) -> np.ndarray:
    arr = pd.to_numeric(series, errors="coerce").to_numpy(dtype=float)
    return arr[np.isfinite(arr)]


def assert_1based_exon_coords(
    start_1b: int,
    end_1b: int,
    ensembl_start_1b: int,
    ensembl_end_1b: int,
    context: str,
) -> int:
    """Block 0-based half-open BED coordinate offsets against 1-based closed Ensembl boundaries."""
    if start_1b == ensembl_start_1b - 1 and end_1b == ensembl_end_1b:
        raise AssertionError(
            f"ZERO_BASED_BED_OFFSET_BLOCKED in {context}: got {start_1b}-{end_1b} "
            f"(0-based start), expected 1-based closed {ensembl_start_1b}-{ensembl_end_1b}"
        )
    if start_1b != ensembl_start_1b or end_1b != ensembl_end_1b:
        raise AssertionError(
            f"EXON_COORD_MISMATCH in {context}: got {start_1b}-{end_1b}, "
            f"expected Ensembl 1-based {ensembl_start_1b}-{ensembl_end_1b}"
        )
    return end_1b - start_1b + 1


def download_https_structure(url: str, dest: Path, timeout: int = 30) -> tuple[int, str]:
    """Fetch 3D coordinate files strictly over HTTPS (never passive FTP) and return (bytes, sha256)."""
    if not url.lower().startswith("https://"):
        raise ValueError(f"FTP_OR_INSECURE_URL_BLOCKED: '{url}' must use https:// (e.g. files.rcsb.org).")
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "CarbonALS/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = resp.read()
    if len(payload) < 256:
        raise RuntimeError(f"Truncated structure download from {url}: {len(payload)} bytes")
    dest.write_bytes(payload)
    return len(payload), hashlib.sha256(payload).hexdigest()


def load_portfolio_gene_symbols(
    portfolio_csv: str | Path | None = None,
    *,
    extra_genes: set[str] | None = None,
    valid_hgnc_symbols: set[str] | None = None,
    min_base_genes: int = 30,
) -> set[str]:
    """Header-asserted loader extracting canonical HGNC gene symbols from `phase4_unified_portfolio.csv`.

    Normalizes known legacy portfolio aliases (`HSJ1` -> `DNAJB2`, `IRP2` -> `IREB2`), strips
    non-gene uppercase tokens (`GWAS`, `MERIDIAN`, `PMX`, `Q10`, `ATSM`, `ESCRT`, `SNARE`, `TIR`,
    `TPN`, `IFB`, `JH1`, `LINE`, `RT`, `MN`), and optionally filters/asserts against a reference
    GENCODE/HGNC symbol set (`valid_hgnc_symbols`). Fails loud on missing headers or undercount.
    """
    import csv as _csv
    import re as _re

    fp = Path(portfolio_csv) if portfolio_csv is not None else (Path(__file__).resolve().parents[3] / "registries" / "phase4_unified_portfolio.csv")
    non_genes = {
        "ALS", "FTD", "CSF", "DNA", "RNA", "CNS", "BBB", "ASO", "SSO", "PD", "AD",
        "II", "III", "IV", "WT", "KO", "KD", "PK", "OR", "AND", "THE", "FOR",
        "ARM", "LOW", "HIGH", "PLUS", "ANTI", "PAN", "TE", "FDA", "EMA", "NIH",
        "ATSM", "ESCRT", "FTI", "FTIS", "GWAS", "IFB", "JH1", "LINE", "MERIDIAN",
        "MN", "PMX", "Q10", "RT", "SNARE", "TIR", "TPN",
    }
    alias_map = {
        "HSJ1": "DNAJB2",
        "IRP2": "IREB2",
    }
    base_genes: set[str] = set()
    with fp.open("r", encoding="utf-8", newline="") as fh:
        reader = _csv.DictReader(fh)
        if not reader.fieldnames or "gene_or_drug" not in reader.fieldnames:
            raise KeyError(f"MISSING_PORTFOLIO_HEADER: expected 'gene_or_drug' in {fp}; got {reader.fieldnames}")
        for row in reader:
            val = str(row.get("gene_or_drug") or "")
            for tok in _re.split(r"[^A-Za-z0-9]+", val):
                if tok.isupper() and 2 <= len(tok) <= 12 and any(ch.isalpha() for ch in tok) and tok not in non_genes:
                    canon = alias_map.get(tok, tok)
                    if valid_hgnc_symbols is None or canon in valid_hgnc_symbols:
                        base_genes.add(canon)
    if len(base_genes) < min_base_genes:
        raise ValueError(f"PORTFOLIO_GENE_LOAD_UNDERCOUNT: parsed only {len(base_genes)} (<{min_base_genes}) symbols from {fp}")
    out = base_genes | set(extra_genes or ())
    if valid_hgnc_symbols is not None:
        invalid = sorted(g for g in out if g not in valid_hgnc_symbols)
        if invalid:
            raise ValueError(f"NON_GENCODE_PORTFOLIO_GENES: {invalid}")
    return out


def audit_external_table_integrity(
    df: pd.DataFrame,
    context: str,
    *,
    id_col: str | None = None,
    gene_col: str | None = None,
    desc_col: str | None = None,
    sentinels: dict[str, str] | None = None,
    p_col: str | None = None,
    is_neg_log10_p: bool = False,
    max_zero_frac: float = 0.50,
    strict_p_hygiene: bool = False,
    count_cols: Sequence[str] | None = None,
) -> dict[str, object]:
    """Pre-join forensic integrity gate for external author supplements (Excel/TSV).

    Guards against three recurring author-supplement failure modes:
      1. Cross-column sort misalignment (e.g. Guise 2024 mmc7 Sheet 1 Col A unsorted vs Gene Name)
         via mandatory sentinel HGNC -> Accession assertions and optional Description GN= cross-check.
      2. Mislabeled BH-adjusted -log10(q) or censored/underflowed 0.0 p-value columns
         (e.g. Guise 2024 mmc5 MLD_vs_MOD 100% 0.0 or tied top ranks).
      3. Mixed percentage/ratio/total summary columns inside raw count sums
         (e.g. Hobson 2026 MOESM3 '% CD4', '% CD8', '% MAIT').
    """
    import re as _re

    if len(df) == 0:
        raise ValueError(f"EMPTY_EXTERNAL_TABLE in {context}: 0 rows")

    # 1. Count-column unit hygiene (block %/pct/ratio/total summary columns in count sums)
    bad_count_re = _re.compile(r"(?:%|\bpct\b|\bpercent|\bratio\b|\bfrac|\bproportion\b|\btotal\b)", _re.I)
    clean_count_cols: list[str] = []
    if count_cols is not None:
        bad = [str(c) for c in count_cols if bad_count_re.search(str(c))]
        if bad:
            raise ValueError(
                f"NON_COUNT_SUMMARY_COLUMN_IN_SUM in {context}: summary/percentage column(s) {bad} "
                f"must be excluded before summing raw counts"
            )
        clean_count_cols = [str(c) for c in count_cols]

    # 2. Sentinel HGNC -> Accession concordance check
    sent_checked = 0
    sent_matched = 0
    mismatches: list[str] = []
    if sentinels and id_col and gene_col:
        if id_col not in df.columns or gene_col not in df.columns:
            raise KeyError(f"MISSING_SENTINEL_COLS in {context}: need {id_col!r} and {gene_col!r}")
        g_ser = df[gene_col].astype(str).str.split(";").str[0].str.strip().str.upper()
        id_ser = df[id_col].astype(str).str.split(";").str[0].str.strip().str.upper()
        for sym, exp_id in sentinels.items():
            hits = df.index[g_ser == sym.upper()].tolist()
            if not hits:
                continue
            sent_checked += 1
            obs_id = str(id_ser.loc[hits[0]])
            if obs_id == exp_id.upper():
                sent_matched += 1
            else:
                mismatches.append(f"{sym}: observed {obs_id} != expected {exp_id.upper()}")
        if mismatches:
            raise AssertionError(
                f"EXTERNAL_TABLE_ID_MISALIGNMENT in {context}: {'; '.join(mismatches)} "
                f"(possible published author sort/column corruption)"
            )
    if desc_col and gene_col and desc_col in df.columns and gene_col in df.columns:
        gn_mismatches = 0
        gn_checked = 0
        for g_v, d_v in zip(df[gene_col].astype(str), df[desc_col].astype(str)):
            m_gn = _re.search(r"\bGN=([A-Za-z0-9_.-]+)", d_v)
            if not m_gn:
                continue
            gn_checked += 1
            if g_v.split(";")[0].strip().upper() != m_gn.group(1).upper():
                gn_mismatches += 1
        if gn_checked >= 10 and (gn_mismatches / gn_checked) > 0.25:
            raise AssertionError(
                f"EXTERNAL_TABLE_DESC_GN_MISALIGNMENT in {context}: {gn_mismatches}/{gn_checked} rows disagree with Description GN="
            )

    # 3. p-value / -log10(p) distribution & tied BH-q audit
    p_audit: dict[str, object] | None = None
    if p_col is not None:
        if p_col not in df.columns:
            raise KeyError(f"MISSING_P_COL in {context}: {p_col!r}")
        arr = pd.to_numeric(df[p_col], errors="coerce").to_numpy(dtype=float)
        arr = arr[np.isfinite(arr)]
        n_num = int(len(arr))
        n_zero = int(np.sum(arr == 0.0))
        zero_frac = float(n_zero / n_num) if n_num > 0 else 0.0
        pos_sorted = np.sort(arr[arr > 0.0])[::-1] if is_neg_log10_p else np.sort(arr[arr > 0.0])
        top3_tied = bool(len(pos_sorted) >= 3 and np.allclose(pos_sorted[:3], pos_sorted[0], rtol=0, atol=1e-9))
        suspected_bh_q = bool(is_neg_log10_p and (zero_frac >= max_zero_frac or top3_tied))
        p_audit = {
            "col": p_col,
            "n_numeric": n_num,
            "n_exact_zero": n_zero,
            "zero_frac": round(zero_frac, 4),
            "top3_nonzero_tied": top3_tied,
            "suspected_bh_q_mislabeled_as_p": suspected_bh_q,
        }
        if strict_p_hygiene and (suspected_bh_q or ((not is_neg_log10_p) and n_zero > 0)):
            raise AssertionError(
                f"EXTERNAL_TABLE_P_HYGIENE_FAIL in {context}.{p_col}: zero_frac={zero_frac:.3f}, "
                f"top3_tied={top3_tied}, is_neg_log10_p={is_neg_log10_p}"
            )

    return {
        "context": context,
        "n_rows": int(len(df)),
        "sentinels_checked": sent_checked,
        "sentinels_matched": sent_matched,
        "count_cols_clean": clean_count_cols,
        "p_col_audit": p_audit,
    }


def flag_relative_depth_outliers(
    totals: Sequence[float] | np.ndarray,
    *,
    size_factors: Sequence[float] | np.ndarray | None = None,
    donor_ids: Sequence[str] | None = None,
    min_sf: float = 0.10,
    min_frac_of_median: float = 0.10,
) -> dict[str, object]:
    """Identify relative sequencing/cell-depth outliers (e.g. Takeuchi HC_2 14.9k UMI -> sf=0.0163) missed by absolute floors."""
    tot = np.asarray(totals, dtype=float)
    n = int(len(tot))
    pos = tot[np.isfinite(tot) & (tot > 0)]
    med = float(np.median(pos)) if len(pos) > 0 else 0.0
    sf_arr = np.asarray(size_factors, dtype=float) if size_factors is not None else None
    if sf_arr is not None and len(sf_arr) != n:
        raise ValueError(f"size_factors length {len(sf_arr)} != totals length {n}")

    out_idx: list[int] = []
    for i in range(n):
        bad_tot = (not np.isfinite(tot[i])) or (med > 0 and tot[i] < min_frac_of_median * med)
        bad_sf = bool(sf_arr is not None and np.isfinite(sf_arr[i]) and sf_arr[i] < min_sf)
        if bad_tot or bad_sf:
            out_idx.append(i)
    keep_mask = np.ones(n, dtype=bool)
    keep_mask[out_idx] = False
    out_donors = [str(donor_ids[i]) for i in out_idx] if donor_ids is not None else [str(i) for i in out_idx]
    return {
        "n_total": n,
        "median_total": round(med, 2),
        "min_sf_threshold": min_sf,
        "min_frac_of_median": min_frac_of_median,
        "has_outliers": len(out_idx) > 0,
        "n_outliers": len(out_idx),
        "outlier_indices": out_idx,
        "outlier_donors": out_donors,
        "keep_mask": keep_mask,
    }


def assert_disjoint_group_match(
    items: Sequence[str],
    pattern_map: dict[str, str],
    context: str,
    *,
    expected_counts: dict[str, int] | None = None,
    require_all_matched: bool = False,
) -> dict[str, list[str]]:
    """Assign items to regex-defined groups and fail loud on overlaps or arm-size drift.

    Guards against silent substring collisions (e.g., matching '1'/'2' inside '12' in DS063
    or overlapping XML header keys overwriting prior entries).
    """
    import re as _re

    compiled = {grp: _re.compile(pat) for grp, pat in pattern_map.items()}
    assigned: dict[str, list[str]] = {grp: [] for grp in pattern_map}
    overlaps: list[str] = []
    unmatched: list[str] = []

    for raw in items:
        s = str(raw)
        hits = [grp for grp, rx in compiled.items() if rx.search(s)]
        if len(hits) > 1:
            overlaps.append(f"{s!r} matched {hits}")
        elif len(hits) == 1:
            assigned[hits[0]].append(s)
        else:
            unmatched.append(s)

    if overlaps:
        raise AssertionError(
            f"AMBIGUOUS_GROUP_MATCH in {context}: {len(overlaps)} item(s) matched >1 group: {overlaps[:6]}"
        )
    if require_all_matched and unmatched:
        raise AssertionError(
            f"UNMATCHED_GROUP_ITEMS in {context}: {len(unmatched)} item(s) matched no group: {unmatched[:6]}"
        )
    if expected_counts is not None:
        bad_counts = [
            f"{grp}: observed {len(assigned.get(grp, []))} != expected {exp_n}"
            for grp, exp_n in expected_counts.items()
            if len(assigned.get(grp, [])) != exp_n
        ]
        if bad_counts:
            raise AssertionError(
                f"GROUP_CARDINALITY_MISMATCH in {context}: {'; '.join(bad_counts)}"
            )
    return assigned


def assert_binary_covariate_encoded(
    raw_values: Sequence[object],
    positive_values: Sequence[str],
    negative_values: Sequence[str],
    context: str,
    *,
    case_insensitive: bool = True,
    allow_missing: bool = False,
    require_non_constant: bool = True,
) -> np.ndarray:
    """Explicitly map binary categorical labels to {0.0, 1.0} and fail on unmapped labels or zero variance.

    Guards against silent covariate collapse (e.g., Trautwig TMT 'MALE'/'FEMALE' failing an 'M' check
    and zeroing out sex across the entire OLS design matrix).
    """
    def _norm(val: str) -> str:
        s = val.strip()
        return s.upper() if case_insensitive else s

    pos_set = {_norm(v) for v in positive_values}
    neg_set = {_norm(v) for v in negative_values}
    if pos_set & neg_set:
        raise ValueError(f"OVERLAPPING_COVARIATE_LABELS in {context}: {sorted(pos_set & neg_set)}")

    out = np.full(len(raw_values), np.nan, dtype=np.float64)
    unmapped: list[str] = []
    for idx, val in enumerate(raw_values):
        is_na = val is None or (isinstance(val, float) and not np.isfinite(val)) or pd.isna(val)
        if not is_na:
            s_raw = str(val).strip()
            if s_raw == "" or s_raw.lower() in {"na", "nan", "none", "null"}:
                is_na = True
        if is_na:
            if not allow_missing:
                unmapped.append(f"idx={idx}:<MISSING>")
            continue
        key = _norm(str(val))
        if key in pos_set:
            out[idx] = 1.0
        elif key in neg_set:
            out[idx] = 0.0
        else:
            unmapped.append(f"idx={idx}:{val!r}")

    if unmapped:
        raise AssertionError(
            f"UNMAPPED_COVARIATE_VALUE in {context}: {len(unmapped)} unexpected label(s): {unmapped[:6]}"
        )
    finite = out[np.isfinite(out)]
    if len(finite) == 0:
        raise AssertionError(f"EMPTY_COVARIATE_ARRAY in {context}: 0 finite values")
    if require_non_constant and float(np.std(finite)) == 0.0:
        raise AssertionError(
            f"CONSTANT_COVARIATE_COLLAPSE in {context}: all {len(finite)} finite values encoded as {finite[0]}"
        )
    return out


def assert_unique_id_column(
    df: pd.DataFrame,
    id_col: str,
    context: str,
    *,
    forbidden_pattern: str | None = r"^(?:NTC|NON[-_ ]?TARGET|SCRAMBLE|NEG(?:ATIVE)?[-_ ]?CTRL|CTRL[-_ ]?SG)",
) -> pd.DataFrame:
    """Fail loud on un-deduplicated IDs (e.g., multi-TSS screen rows) or unstripped control tokens."""
    import re as _re

    if id_col not in df.columns:
        raise KeyError(f"MISSING_ID_COL in {context}: column {id_col!r} absent from {list(df.columns)[:12]}")
    vals = df[id_col].astype(str).str.strip()
    if (vals == "").any():
        raise AssertionError(f"EMPTY_ID_VALUES in {context}: empty string in {id_col!r}")
    if forbidden_pattern:
        rx = _re.compile(forbidden_pattern, _re.I)
        ctrl_hits = [v for v in vals.tolist() if rx.search(v)]
        if ctrl_hits:
            raise AssertionError(
                f"CONTROL_TOKENS_PRESENT in {context}.{id_col}: {len(ctrl_hits)} non-entity control row(s): {ctrl_hits[:6]}"
            )
    dups = vals[vals.duplicated(keep=False)].unique().tolist()
    if dups:
        raise AssertionError(
            f"DUPLICATE_ID_VALUES in {context}.{id_col}: {len(dups)} duplicated ID(s): {dups[:8]}"
        )
    return df


def iter_openpyxl_header_dicts(
    ws: Any,
    required_headers: Sequence[str],
    *,
    max_header_scan_rows: int = 20,
    context: str = "openpyxl_sheet",
) -> list[dict[str, Any]]:
    """Scan past title/caption rows in an openpyxl worksheet and return header-resolved row dicts.

    Fails loud with `MISSING_EXCEL_HEADERS` if no row within `max_header_scan_rows` contains all
    `required_headers`, preventing positional cell-index drift on multi-caption journal supplements.
    """
    req = [str(h).strip() for h in required_headers]
    if not req:
        raise ValueError(f"EMPTY_REQUIRED_HEADERS in {context}")
    req_set = set(req)
    header: list[str] | None = None
    rows_out: list[dict[str, Any]] = []
    seen_preview: list[list[str]] = []

    for row_idx, raw_row in enumerate(ws.iter_rows(values_only=True)):
        if header is None:
            norm = [str(v).strip() if v is not None else "" for v in raw_row]
            if row_idx < 5:
                seen_preview.append([x for x in norm if x][:8])
            if req_set.issubset(set(norm)):
                header = [h if h else f"_blank_{i}" for i, h in enumerate(norm)]
                continue
            if row_idx + 1 >= max_header_scan_rows:
                break
            continue
        if not any(v is not None and str(v).strip() != "" for v in raw_row):
            continue
        padded = list(raw_row) + [None] * max(0, len(header) - len(raw_row))
        rows_out.append({h: padded[i] for i, h in enumerate(header) if not h.startswith("_blank_")})

    if header is None:
        raise KeyError(
            f"MISSING_EXCEL_HEADERS in {context}: required {req} not found within first "
            f"{max_header_scan_rows} rows (preview={seen_preview})"
        )
    return rows_out


def truncate_excel_header_at_blank(
    raw_header: Sequence[Any],
    *,
    start_scan_col: int = 1,
) -> list[str]:
    """Truncate an Excel header row at the first blank gap cell after ``start_scan_col``.

    Blocks silent sample-count doubling when authors paste a second copy of a table to the
    right of empty spacer columns (e.g., Tanaka 2025 MOESM14 ``psi.GSE121569.Klim``).
    """
    out: list[str] = []
    for idx, val in enumerate(raw_header):
        cell = "" if val is None else str(val).strip()
        if idx >= start_scan_col and not cell:
            break
        out.append(cell)
    return out


def assert_cross_file_id_join_parity(
    left_id_to_parent: dict[str, str],
    right_id_to_parent: dict[str, str],
    *,
    context: str = "cross_file_id_join",
    max_mismatch: int = 0,
    min_shared: int = 1,
) -> dict[str, int]:
    """Assert shared local assembly/quantification IDs map to the SAME parent gene/entity across files.

    Blocks silent cross-run ID collisions (e.g., independent Bambu runs reassigning ``BambuTx*``
    IDs to different genes across cohorts) before joining expression matrices onto GTF annotations.
    """
    shared = sorted(set(left_id_to_parent) & set(right_id_to_parent))
    if len(shared) < min_shared:
        raise AssertionError(
            f"CROSS_FILE_JOIN_INSUFFICIENT_OVERLAP in {context}: shared={len(shared)} < min_shared={min_shared}"
        )
    mismatches = [
        (k, left_id_to_parent[k], right_id_to_parent[k])
        for k in shared
        if str(left_id_to_parent[k]).strip() != str(right_id_to_parent[k]).strip()
    ]
    if len(mismatches) > max_mismatch:
        raise AssertionError(
            f"CROSS_FILE_ID_PARENT_COLLISION in {context}: {len(mismatches)}/{len(shared)} shared IDs map to "
            f"DIFFERENT parent entities (examples: {mismatches[:5]})"
        )
    return {"n_shared": len(shared), "n_matched": len(shared) - len(mismatches), "n_mismatches": len(mismatches)}


def assert_per_file_parse_yield(
    label: str,
    total_records: int,
    parsed_records: int,
    *,
    positive_control_counts: dict[str, int] | None = None,
    min_yield: float = 1.0,
) -> dict[str, Any]:
    """Enforce per-file record parse yield and positive-control marker detection.

    Catches silent per-file attribute/quote dropouts (e.g., R CSV double-quoted GTF attributes
    yielding 0/28 genes in one cell-type track while global track counts still look healthy).
    """
    if total_records <= 0:
        raise AssertionError(f"EMPTY_PARSED_FILE in {label}: total_records={total_records}")
    y = parsed_records / float(total_records)
    if y + 1e-12 < min_yield:
        raise AssertionError(
            f"PER_FILE_PARSE_YIELD_DROP in {label}: parsed {parsed_records}/{total_records} "
            f"({100.0 * y:.2f}% < {100.0 * min_yield:.2f}%)"
        )
    if positive_control_counts is not None:
        zero_ctrls = sorted(k for k, v in positive_control_counts.items() if int(v) <= 0)
        if zero_ctrls:
            raise AssertionError(
                f"PER_FILE_POSITIVE_CONTROL_DROPOUT in {label}: zero hits for {zero_ctrls} "
                f"(counts={positive_control_counts})"
            )
    return {
        "label": label,
        "total_records": int(total_records),
        "parsed_records": int(parsed_records),
        "parse_yield": round(y, 6),
        "positive_control_counts": dict(positive_control_counts or {}),
    }


def select_unambiguous_protein_group_rows(
    rows: Sequence[dict[str, Any]],
    *,
    symbol_key: str = "symbol",
    unique_genes_key: str = "grouped_symbols",
    n_det_key: str = "n_det",
    require_nonzero: bool = True,
) -> dict[str, tuple[int, bool]]:
    """Deterministically select one representative proteomics row index per gene symbol.

    Enforces three recurring proteomics invariants:
      1. Optional ``require_nonzero=True`` drops phantom 0-detection rows (e.g., all-zero LFQ rows).
      2. Classifies single-gene unambiguity strictly by ``len(unique_genes) == 1`` (handling same-gene
         UniProt synonyms cleanly while isolating true multi-gene paralog groups).
      3. Strictly prioritizes unambiguous single-gene rows ahead of multi-gene paralog rows
         regardless of detection count, tie-breaking within tier by ``max(n_det)``.

    Returns ``{symbol: (row_index, is_unambiguous_single_gene)}``.
    """
    selected: dict[str, tuple[int, bool, int]] = {}
    for idx, row in enumerate(rows):
        sym = str(row.get(symbol_key) or "").strip()
        if not sym:
            continue
        nd = int(row.get(n_det_key) or 0)
        if require_nonzero and nd <= 0:
            continue
        ug = row.get(unique_genes_key)
        if isinstance(ug, (list, tuple, set)):
            uniq = {str(g).strip().upper() for g in ug if str(g).strip()}
        else:
            uniq = {sym.upper()}
        is_unamb = len(uniq) == 1
        prev = selected.get(sym)
        if prev is None:
            selected[sym] = (idx, is_unamb, nd)
        else:
            _, prev_unamb, prev_nd = prev
            if (is_unamb and not prev_unamb) or (is_unamb == prev_unamb and nd > prev_nd):
                selected[sym] = (idx, is_unamb, nd)
    return {sym: (idx, is_unamb) for sym, (idx, is_unamb, _) in selected.items()}


def assert_non_circular_panel(
    queried_targets: Sequence[str] | set[str],
    confounder_or_control_panel: Sequence[str] | set[str],
    context: str,
    *,
    allowed_overlap: Sequence[str] | set[str] | None = None,
) -> list[str]:
    """Fail loud if a queried target/biomarker appears inside the confounder or control panel used to evaluate it.

    Blocks circular composite/panel interpretation (e.g., including a queried cytoskeletal biomarker
    inside the intracellular-lysis panel used to argue that the biomarker moves with cellular lysis).
    """
    q_set = {str(x).strip().upper() for x in queried_targets if str(x).strip()}
    c_set = {str(x).strip().upper() for x in confounder_or_control_panel if str(x).strip()}
    allow_set = {str(x).strip().upper() for x in (allowed_overlap or ()) if str(x).strip()}
    overlap = sorted((q_set & c_set) - allow_set)
    if overlap:
        raise AssertionError(
            f"CIRCULAR_PANEL_OVERLAP in {context}: queried target(s) {overlap} also appear in "
            f"confounder/control panel (remove from confounder panel or pass explicit allowed_overlap)"
        )
    return sorted(c_set)


def read_h5ad_obs_column(group: Any, col: str) -> Any:
    """AnnData-safe HDF5 `.obs`/`.var` column reader handling categorical, nullable, nested, and raw datasets.

    Duck-types HDF5 groups (`hasattr(obj, "keys")`) so callers and unit tests work identically on real
    `h5py.Group` objects and pure-Python mapping mocks without requiring `h5py` to be installed.

    Handles:
      - AnnData categorical groups (`categories` + `codes`)
      - AnnData nullable-array groups (`values` + `mask`)
      - Single-child nested HDF5 groups created by slash-containing column names (e.g. `ALSFRS-R/time`)
      - Raw byte/UTF-8 string and numeric HDF5 datasets
    """
    import numpy as np

    obj = group[col]
    if hasattr(obj, "keys") and callable(obj.keys):
        if "categories" in obj and "codes" in obj:
            cats = [
                x.decode("utf-8", errors="replace") if isinstance(x, (bytes, bytearray)) else str(x)
                for x in obj["categories"][:]
            ]
            codes = np.asarray(obj["codes"][:], dtype=np.int64)
            # Vectorized lookup with -1 -> "NA"
            cats_arr = np.array(cats + ["NA"], dtype=object)
            safe_idx = np.where((codes >= 0) & (codes < len(cats)), codes, len(cats))
            return cats_arr[safe_idx]
        if "values" in obj and "mask" in obj:
            vals = np.asarray(obj["values"][:])
            mask = np.asarray(obj["mask"][:], dtype=bool)
            if vals.dtype.kind in ("S", "O"):
                dec = np.array(
                    [v.decode("utf-8", errors="replace") if isinstance(v, (bytes, bytearray)) else str(v) for v in vals],
                    dtype=object,
                )
            else:
                dec = vals.astype(object)
            return np.where(mask, "NA", dec)
        subkeys = list(obj.keys())
        if len(subkeys) == 1:
            return read_h5ad_obs_column(obj, subkeys[0])
        raise TypeError(f"UNSUPPORTED_H5AD_GROUP_ENCODING for {col!r}: keys={subkeys}")
    arr = np.asarray(obj[:])
    if arr.dtype.kind in ("S", "O"):
        return np.array(
            [x.decode("utf-8", errors="replace") if isinstance(x, (bytes, bytearray)) else str(x) for x in arr],
            dtype=object,
        )
    return arr


def classify_open_license(raw_license: Any) -> dict[str, Any]:
    """Fail-closed license classifier (`dict`/`None`-safe); defaults `is_non_cc_by_nc_or_nd=True` unless verified open.

    Prevents nested null API dicts (e.g. Figshare `{"name": None}`) from evaluating truthy or bypassing
    the CC BY / CC0 / US-Gov public-domain export gate.
    """
    if isinstance(raw_license, dict):
        cand = raw_license.get("id") or raw_license.get("name") or raw_license.get("title") or raw_license.get("url") or ""
        s = str(cand or "").strip()
    elif raw_license is None:
        s = ""
    else:
        s = str(raw_license).strip()
    low = re.sub(r"[\s_]+", "-", s.lower())
    compact = re.sub(r"[\s_\-]+", "", s.lower())
    if not low or low in ("none", "null", "unspecified", "unknown"):
        return {"normalized_license": "UNSPECIFIED_NULL", "is_non_cc_by_nc_or_nd": True}
    is_restricted = any(
        tok in low
        for tok in (
            "by-nc",
            "by-nd",
            "nc-nd",
            "nc-sa",
            "-nc-",
            "-nd-",
            "noncommercial",
            "non-commercial",
            "no-derivatives",
            "noderivatives",
            "no-deriv",
            "noderiv",
            "all-rights-reserved",
            "proprietary",
        )
    ) or any(tok in compact for tok in ("noncommercial", "noderiv", "allrightsreserved", "bync", "bynd", "ncnd", "ncsa"))
    is_verified_open = (not is_restricted) and (
        any(
            tok in low
            for tok in (
                "cc-by",
                "cc0",
                "public-domain",
                "us-gov",
                "mit",
                "apache-2",
                "bsd-",
                "creative-commons-attribution",
            )
        )
        or bool(re.search(r"creativecommons\.org/(?:licenses/by/|publicdomain/zero/)", low))
    )
    return {
        "normalized_license": s,
        "is_non_cc_by_nc_or_nd": not is_verified_open,
    }


def assert_donor_diagnosis_bijection(
    donor_ids: Sequence[Any],
    dx_labels: Sequence[Any],
    context: str,
) -> dict[str, str]:
    """Verify every unique donor/sample ID maps to exactly one diagnosis label (catches ALS-vs-HC ID collisions).

    Raises `AssertionError("DONOR_DIAGNOSIS_COLLISION ...")` if any ID appears with >1 distinct diagnosis
    (e.g. CyTOF numeric `Patient_ID=857` shared between `Sample=857` [ALS] and `Sample=857HC` [Control]).
    """
    if len(donor_ids) != len(dx_labels):
        raise ValueError(f"Length mismatch in {context}: {len(donor_ids)} vs {len(dx_labels)}")
    mapping: dict[str, set[str]] = {}
    # Vectorized unique-pair scan handles 10M+ cell arrays in <1s
    import numpy as np

    d_arr = np.asarray(donor_ids, dtype=object)
    x_arr = np.asarray(dx_labels, dtype=object)
    # Fast path: encode unique values via pandas Factorize / unique pairs
    pairs = pd.DataFrame({"d": d_arr, "x": x_arr}).drop_duplicates()
    for d_val, x_val in zip(pairs["d"].tolist(), pairs["x"].tolist()):
        mapping.setdefault(str(d_val), set()).add(str(x_val))
    collisions = {k: sorted(v) for k, v in sorted(mapping.items()) if len(v) > 1}
    if collisions:
        sample_c = dict(list(collisions.items())[:8])
        raise AssertionError(
            f"DONOR_DIAGNOSIS_COLLISION in {context}: {len(collisions)} ID(s) map to multiple diagnoses "
            f"(e.g. {sample_c}); group by unique Sample ID instead of colliding Patient_ID"
        )
    return {k: next(iter(v)) for k, v in mapping.items()}


def flag_cross_lineage_soup_and_closed_atac(
    ct_gene_cpm_summary: dict[str, dict[str, tuple[float, float]]],
    *,
    cell_type: str,
    gene: str,
    is_atac: bool = False,
    min_primary_cpm: float = 25.0,
    rna_max_ratio: float = 0.10,
    atac_max_cpm: float = 15.0,
    atac_max_ratio: float = 0.25,
) -> dict[str, Any]:
    """Flag snRNA cross-lineage ambient-RNA soup or snATAC low-CPM non-lineage closed-chromatin background.

    For snRNA (`is_atac=False`): flags when another cell type expresses `>= min_primary_cpm` (default `25.0` CPM,
    catching neuronal genes like `UNC13A` ~65 CPM as well as high-abundance markers like `AQP4`/`PTPRT`) and the
    target cell type's max(case, ctrl) CPM is `< rna_max_ratio` (`10%`) of that primary lineage.
    For snATAC (`is_atac=True`): flags low-CPM closed-chromatin background promoters (`target < 15.0 CPM` and
    `< 25%` of a primary lineage with `>= 25.0 CPM`) vulnerable to ATAC/RNA signal-to-noise shifts.
    """
    my_pair = ct_gene_cpm_summary.get(cell_type, {}).get(gene)
    if my_pair is None:
        return {"flagged": False, "flag_class": None, "primary_lineage": None, "ratio_to_primary": None}
    my_max = max(float(my_pair[0]), float(my_pair[1]))
    best_ct: str | None = None
    best_cpm = 0.0
    for oct_name, gmap in ct_gene_cpm_summary.items():
        if oct_name == cell_type or gene not in gmap:
            continue
        om = max(float(gmap[gene][0]), float(gmap[gene][1]))
        if om > best_cpm:
            best_cpm = om
            best_ct = oct_name
    if best_ct is None or best_cpm < min_primary_cpm:
        return {"flagged": False, "flag_class": None, "primary_lineage": None, "ratio_to_primary": None}
    ratio = my_max / best_cpm if best_cpm > 0 else 1.0
    if not is_atac:
        flagged = my_max < best_cpm * rna_max_ratio
        flag_cls = "CROSS_LINEAGE_AMBIENT_RNA_SOUP" if flagged else None
    else:
        flagged = (my_max < atac_max_cpm) and (my_max < best_cpm * atac_max_ratio)
        flag_cls = "LOW_CPM_NON_LINEAGE_CLOSED_CHROMATIN" if flagged else None
    return {
        "flagged": bool(flagged),
        "flag_class": flag_cls,
        "primary_lineage": f"{best_ct}({round(best_cpm, 1)}_CPM)" if flagged else None,
        "ratio_to_primary": round(ratio, 4),
    }


def is_snrna_pair_cross_lineage_ambient_soup(
    target_pb: dict[str, Any],
    other_pb: dict[str, Any],
    *,
    min_primary_cpm: float = 25.0,
    max_ratio: float = 0.10,
) -> bool:
    """Detect cross-lineage snRNA ambient-RNA soup on a 2-lineage donor-pseudobulk pair (`mean_*_log2cpm`).

    Uses the same `>= 25.0 CPM` primary-lineage expression and `< 10%` target-to-primary ratio thresholds
    as `flag_cross_lineage_soup_and_closed_atac` (catching neuronal soup like `GRM5` at `4.12 log2CPM`
    in microglia vs `10.21 log2CPM` in excitatory neurons while sparing intrinsic microglial genes).
    """
    import math as _math

    def _mean_log2cpm(rec: dict[str, Any]) -> float | None:
        vals: list[float] = []
        for k in ("mean_case_log2cpm", "mean_ctrl_log2cpm"):
            v = rec.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and _math.isfinite(float(v)):
                vals.append(float(v))
        return (sum(vals) / len(vals)) if vals else None

    m_tgt = _mean_log2cpm(target_pb)
    m_oth = _mean_log2cpm(other_pb)
    if m_tgt is None or m_oth is None:
        return False
    cpm_tgt = max(0.0, (2.0 ** m_tgt) - 1.0)
    cpm_oth = max(0.0, (2.0 ** m_oth) - 1.0)
    return bool(cpm_oth >= float(min_primary_cpm) and cpm_tgt < cpm_oth * float(max_ratio))


def check_cross_study_housekeeping_offset(
    expr_study_a: Mapping[str, float | Sequence[float]],
    expr_study_b: Mapping[str, float | Sequence[float]],
    *,
    anchor_genes: Sequence[str] = ("STMN2", "ACTB", "GAPDH", "CHAT", "TUBB3", "MAP2"),
    max_abs_median_log2_shift: float = 0.5,
    already_log2: bool = True,
    pseudocount: float = 1.0,
    min_anchors: int = 2,
    context: str = "cross_study_comparison",
    strict: bool = True,
) -> dict[str, Any]:
    """H6 guard: block naive cross-study expression fold-changes when housekeeping/anchor genes exhibit a global batch offset."""

    def _extract_study_median(raw: float | Sequence[float] | np.ndarray | pd.Series) -> float | None:
        if isinstance(raw, (int, float, np.floating, np.integer)) and not isinstance(raw, bool):
            v = float(raw)
            return v if np.isfinite(v) else None
        arr = np.asarray(list(raw), dtype=float)
        arr = arr[np.isfinite(arr)]
        return float(np.median(arr)) if arr.size > 0 else None

    per_anchor: dict[str, float] = {}
    for g in anchor_genes:
        if g not in expr_study_a or g not in expr_study_b:
            continue
        ma = _extract_study_median(expr_study_a[g])
        mb = _extract_study_median(expr_study_b[g])
        if ma is None or mb is None:
            continue
        if not already_log2:
            if ma + pseudocount <= 0.0 or mb + pseudocount <= 0.0:
                continue
            la = float(np.log2(ma + pseudocount))
            lb = float(np.log2(mb + pseudocount))
        else:
            la, lb = ma, mb
        per_anchor[g] = round(lb - la, 6)

    if len(per_anchor) < int(min_anchors):
        msg = (
            f"CROSS_STUDY_INSUFFICIENT_ANCHORS in {context}: only {len(per_anchor)} shared anchor(s) "
            f"found (need >= {min_anchors}) from {list(anchor_genes)}"
        )
        if strict:
            raise ValueError(msg)
        return {
            "context": context,
            "n_anchors_matched": len(per_anchor),
            "per_anchor_delta_log2": per_anchor,
            "median_signed_shift": None,
            "median_abs_shift": None,
            "max_abs_median_log2_shift": float(max_abs_median_log2_shift),
            "batch_offset_detected": True,
            "error": msg,
        }

    deltas = np.asarray(list(per_anchor.values()), dtype=float)
    med_signed = float(np.median(deltas))
    med_abs = float(np.median(np.abs(deltas)))
    offset_detected = abs(med_signed) > float(max_abs_median_log2_shift)
    res: dict[str, Any] = {
        "context": context,
        "n_anchors_matched": len(per_anchor),
        "per_anchor_delta_log2": per_anchor,
        "median_signed_shift": round(med_signed, 6),
        "median_abs_shift": round(med_abs, 6),
        "max_abs_median_log2_shift": float(max_abs_median_log2_shift),
        "batch_offset_detected": bool(offset_detected),
    }
    if strict and offset_detected:
        raise AssertionError(
            f"CROSS_STUDY_BATCH_OFFSET_BLOCKED in {context}: median signed anchor shift {med_signed:+.3f} log2 "
            f"exceeds threshold +/-{max_abs_median_log2_shift:.2f} across {len(per_anchor)} anchors ({per_anchor})"
        )
    return res


PRIMARY_ASSEMBLY_CHROMS: frozenset[str] = frozenset({str(i) for i in range(1, 23)} | {"X", "Y", "MT"})


def filter_primary_assembly_chromosomes(
    df: pd.DataFrame,
    chrom_col: str = "Chromosome/scaffold name",
) -> pd.DataFrame:
    """Restrict an Ensembl/GENCODE gene table to primary human chromosomes (1-22, X, Y, MT).

    Prevents chr6 MHC alt-contig / patch ENSG collisions (e.g., AIF1 or MOG mapping to HSCHR6_MHC_*
    before the canonical primary-assembly ENSG). Accepts bare ('6') or 'chr'-prefixed ('chr6') labels.
    """
    if chrom_col not in df.columns:
        raise KeyError(f"PRIMARY_CHROM_COL_MISSING: {chrom_col!r} not in {list(df.columns)[:12]}")
    norm = df[chrom_col].astype(str).str.strip().str.removeprefix("chr").str.upper()
    norm = norm.replace({"M": "MT"})
    return df.loc[norm.isin(PRIMARY_ASSEMBLY_CHROMS)].copy()


def parse_nygc_reported_mutation_genotype(mut_raw: Any) -> str:
    """Clause-level negation-aware parser for NYGC `Reported Genomic Mutations` strings.

    Returns 'C9orf72', 'SOD1', or 'Non_C9_SOD1'. Prevents naive substring bugs where
    'Negative for C9orf72 Repeat Expansion' misclassifies sporadic ALS donors as C9orf72.
    """
    if mut_raw is None or (isinstance(mut_raw, float) and np.isnan(mut_raw)):
        return "Non_C9_SOD1"
    s = str(mut_raw).strip()
    if not s or s.lower() in {"unknown", "none", "na", "n/a", "nan"}:
        return "Non_C9_SOD1"
    clauses = [c.strip().lower() for c in re.split(r"[,;]", s) if c.strip()]
    has_c9_pos = False
    has_sod1_pos = False
    for cl in clauses:
        is_neg = ("negative" in cl) or ("not detected" in cl) or ("wild" in cl) or ("normal" in cl)
        if "c9orf72" in cl and "positive" in cl and not is_neg:
            has_c9_pos = True
        if "sod1" in cl and "positive" in cl and not is_neg:
            has_sod1_pos = True
    if has_c9_pos:
        return "C9orf72"
    if has_sod1_pos:
        return "SOD1"
    return "Non_C9_SOD1"


def _sha256_path_raw(path: Path) -> str:
    """Compute canonical raw SHA-256 digest matching verify_carbon_als.sha256_path for a file or directory."""
    import hashlib

    if path.is_file():
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    tree = hashlib.sha256()
    for fp in sorted((x for x in path.rglob("*") if x.is_file()), key=lambda x: x.relative_to(path).as_posix()):
        rel = fp.relative_to(path).as_posix()
        tree.update(f"{rel}:{_sha256_path_raw(fp)}\n".encode("utf-8"))
    return tree.hexdigest()


def verify_datasets_against_manifest(
    dataset_ids: Sequence[str],
    *,
    manifest_path: Path | None = None,
    root: Path | None = None,
    sha256_fn: Any | None = None,
) -> dict[str, Any]:
    """Verify staged dataset paths match exact SHA-256 digests and return canonical redistribution tiers from datasets_manifest.csv.

    Replaces tautological len(h) == 64 checks and prevents mislabeling TIER_B_PUBLISHER_HTTPS_FETCH datasets
    (e.g. DS_CRYPTIC) as Tier-A open redistributables.
    """
    import csv
    from collections import Counter

    base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
    mfp = Path(manifest_path) if manifest_path is not None else (base / "registries" / "datasets_manifest.csv")
    if not mfp.is_file():
        raise FileNotFoundError(f"MANIFEST_NOT_FOUND: {mfp}")
    with mfp.open(encoding="utf-8-sig", newline="") as fh:
        manifest_by_id = {str(r["dataset_id"]).strip(): r for r in csv.DictReader(fh)}

    hasher = sha256_fn if sha256_fn is not None else _sha256_path_raw
    paths: dict[str, Path] = {}
    actual_sha: dict[str, str] = {}
    expected_sha: dict[str, str] = {}
    tiers: dict[str, str] = {}
    mismatches: list[str] = []

    for ds_id in dataset_ids:
        key = str(ds_id).strip()
        if key not in manifest_by_id:
            mismatches.append(f"{key}:MISSING_IN_MANIFEST")
            continue
        row = manifest_by_id[key]
        fp = resolve_dataset_path(key) if root is None else (base / str(row["local_relpath"]).strip())
        paths[key] = fp
        exp = str(row["sha256"]).strip().lower()
        tier = str(row.get("redistribution_tier", "")).strip()
        expected_sha[key] = exp
        tiers[key] = tier
        if not fp.exists():
            mismatches.append(f"{key}:PATH_MISSING({fp})")
            continue
        obs = str(hasher(fp)).strip().lower()
        actual_sha[key] = obs
        if obs != exp:
            mismatches.append(f"{key}:SHA_MISMATCH(obs={obs[:12]},exp={exp[:12]})")

    return {
        "all_matched": len(mismatches) == 0 and len(actual_sha) == len(dataset_ids),
        "paths": paths,
        "sha256": actual_sha,
        "expected_sha256": expected_sha,
        "redistribution_tiers": tiers,
        "tier_counts": dict(sorted(Counter(tiers.values()).items())),
        "mismatches": mismatches,
    }


def _parse_tsv_bool(val: Any) -> bool:
    """Parse boolean fields from TSVs safely so string 'false'/'0' never evaluates truthy."""
    if isinstance(val, (bool, np.bool_)):
        return bool(val)
    if val is None or pd.isna(val):
        return False
    if isinstance(val, (int, float, np.integer, np.floating)):
        return bool(val != 0)
    return str(val).strip().lower() in {"true", "1", "yes", "t"}


def load_gnomad_v41_gene_constraints(
    genes: Sequence[str],
    *,
    gnomad_tsv: Path | None = None,
    strict_all_found: bool = False,
) -> dict[str, dict[str, Any]]:
    """Load gnomAD v4.1 constraint metrics prioritizing Ensembl ENST transcripts with non-null LOEUF, MANE_Select, and canonical.

    Prevents RefSeq NM_* or null-LOEUF isoforms (e.g. PCGF3, S1PR5) from shadowing valid Ensembl canonical constraints,
    and explicitly flags non-MANE fallbacks, TSV provenance, and chromosome identity.
    """
    want = {str(g).strip() for g in genes if str(g).strip()}
    fp = Path(gnomad_tsv) if gnomad_tsv is not None else resolve_dataset_path("DS_GNOMAD_V41_CONSTRAINT")
    source_version = "v4.1.0_tsv" if gnomad_tsv is None else fp.name
    df = pd.read_csv(fp, sep="\t", compression="gzip" if str(fp).endswith(".gz") else None, low_memory=False)
    if "gene" not in df.columns or "transcript" not in df.columns:
        raise KeyError(f"GNOMAD_V41_MISSING_COLUMNS: expected 'gene'/'transcript', got {list(df.columns)[:12]}")
    sub = df[df["gene"].isin(want) & df["transcript"].astype(str).str.startswith("ENST")].copy()
    sub["_has_loeuf"] = sub["lof.oe_ci.upper"].notna().astype(int) if "lof.oe_ci.upper" in sub.columns else 0
    sub["_is_mane"] = sub["mane_select"].map(_parse_tsv_bool).astype(int) if "mane_select" in sub.columns else 0
    sub["_is_canon"] = sub["canonical"].map(_parse_tsv_bool).astype(int) if "canonical" in sub.columns else 0
    sub = sub.sort_values(by=["_has_loeuf", "_is_mane", "_is_canon"], ascending=[False, False, False])
    out: dict[str, dict[str, Any]] = {}
    for gn in sorted(want):
        gsub = sub[sub["gene"] == gn]
        if len(gsub):
            r = gsub.iloc[0]
            null_mane = gsub[(gsub["_is_mane"] == 1) & (gsub["_has_loeuf"] == 0)]
            selected_is_mane = bool(r["_is_mane"])
            mane_fallback_used = bool((not selected_is_mane) and len(null_mane) > 0)
            null_mane_tx = str(null_mane.iloc[0]["transcript"]) if mane_fallback_used else None
            chrom_val = r.get("chromosome") if "chromosome" in gsub.columns else None
            out[gn] = {
                "transcript": str(r.get("transcript", "")),
                "mane_select": selected_is_mane,
                "canonical": bool(r["_is_canon"]),
                "loeuf": round(float(r["lof.oe_ci.upper"]), 4) if pd.notna(r.get("lof.oe_ci.upper")) else None,
                "pli": float(f"{float(r['lof.pLI']):.4g}") if pd.notna(r.get("lof.pLI")) else None,
                "chromosome": str(chrom_val) if pd.notna(chrom_val) else None,
                "source_version": source_version,
                "mane_fallback_used": mane_fallback_used,
                "null_loeuf_mane_transcript": null_mane_tx,
            }
    if strict_all_found:
        missing = sorted(want - set(out))
        if missing:
            raise KeyError(f"GNOMAD_V41_MISSING_GENES: absent from {source_version} (e.g. chrX/unmapped): {missing}")
    return out


__all__ = [
    "ALLOWED_MODALITIES",
    "PRIMARY_ASSEMBLY_CHROMS",
    "assert_1based_exon_coords",
    "assert_binary_covariate_encoded",
    "assert_contrast_pair",
    "assert_cross_file_id_join_parity",
    "assert_disjoint_group_match",
    "assert_donor_diagnosis_bijection",
    "assert_modality",
    "assert_non_circular_panel",
    "assert_per_file_parse_yield",
    "assert_unique_donors",
    "assert_unique_id_column",
    "audit_external_table_integrity",
    "check_cross_study_housekeeping_offset",
    "classify_open_license",
    "download_https_structure",
    "filter_primary_assembly_chromosomes",
    "flag_cross_lineage_soup_and_closed_atac",
    "flag_relative_depth_outliers",
    "is_snrna_pair_cross_lineage_ambient_soup",
    "iter_openpyxl_header_dicts",
    "load_gnomad_v41_gene_constraints",
    "load_portfolio_gene_symbols",
    "numeric_clean",
    "parse_nygc_reported_mutation_genotype",
    "read_h5ad_obs_column",
    "read_xlsx_sparse_safe",
    "resolve_col",
    "resolve_dataset_path",
    "select_unambiguous_protein_group_rows",
    "truncate_excel_header_at_blank",
    "verify_datasets_against_manifest",
]
