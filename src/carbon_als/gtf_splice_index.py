"""Comprehensive GENCODE v46 GTF index for internal pre-mRNA splice boundaries and spliced mRNA EEJ/CDS coordinates."""

from __future__ import annotations

import bisect
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
import gzip
from pathlib import Path
from typing import Any


SINGLE_EXON_SENTINEL_NT: int = 999_999


def min_dist_to_sorted_points(lo: int, hi: int, pts: list[int]) -> int:
    """Minimum distance in bp/nt from closed interval [lo, hi] to sorted coordinate list pts."""
    if not pts:
        return SINGLE_EXON_SENTINEL_NT
    i = bisect.bisect_left(pts, lo)
    if i < len(pts) and pts[i] <= hi:
        return 0
    cand: list[int] = []
    if i < len(pts):
        cand.append(abs(pts[i] - hi))
    if i > 0:
        cand.append(abs(lo - pts[i - 1]))
    return min(cand) if cand else SINGLE_EXON_SENTINEL_NT


def _parse_gtf_attrs(attrs: str) -> tuple[str, str, str, str]:
    gid = gname = gtype = tid = ""
    for tok in attrs.split(";"):
        tok = tok.strip()
        if tok.startswith("gene_id "):
            gid = tok.split('"')[1].split(".")[0]
        elif tok.startswith("gene_name "):
            gname = tok.split('"')[1]
        elif tok.startswith("gene_type "):
            gtype = tok.split('"')[1]
        elif tok.startswith("transcript_id "):
            tid = tok.split('"')[1].split(".")[0]
    return gid, gname, gtype, tid


def load_gencode_comprehensive_index(gtf_gz_path: Path) -> dict[str, Any]:
    """Parse GENCODE GTF into gene spans, gene biotypes, internal splice junctions (excluding TSS/TES), and per-ENST mRNA EEJ/CDS maps."""
    genes_by_cs: dict[tuple[str, str], list[tuple[int, int, str, str, str]]] = defaultdict(list)
    gene_biotype_by_id: dict[str, str] = {}
    tx_exons: dict[str, tuple[str, str, str, list[tuple[int, int]]]] = {}
    tx_cds: dict[str, list[tuple[int, int]]] = defaultdict(list)

    with gzip.open(gtf_gz_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line or line.startswith("#"):
                continue
            cols = line.rstrip("\n").split("\t")
            if len(cols) < 9:
                continue
            feat = cols[2]
            if feat not in ("gene", "exon", "CDS"):
                continue
            chrom, start_1b, end_1b, strand = cols[0], int(cols[3]), int(cols[4]), cols[6]
            gid, gname, gtype, tid = _parse_gtf_attrs(cols[8])
            if feat == "gene" and gid and gname:
                genes_by_cs[(chrom, strand)].append((start_1b, end_1b, gid, gname, gtype))
                gene_biotype_by_id[gid] = gtype
            elif feat == "exon" and tid and gid and gname:
                if tid not in tx_exons:
                    tx_exons[tid] = (gid, gname, strand, [(start_1b, end_1b)])
                else:
                    tx_exons[tid][3].append((start_1b, end_1b))
            elif feat == "CDS" and tid:
                tx_cds[tid].append((start_1b, end_1b))

    internal_ss_sets: dict[tuple[str, str], set[int]] = defaultdict(set)
    tx_mrna_map: dict[str, dict[str, Any]] = {}

    for tid, (gid, gname, strand, ex_list) in tx_exons.items():
        # Order exons 5' -> 3' along mRNA
        ex_sorted = sorted(ex_list, key=lambda x: x[0], reverse=(strand == "-"))
        if len(ex_sorted) >= 2:
            for idx_e, (es, ee) in enumerate(ex_sorted):
                if strand == "+":
                    if idx_e > 0:
                        internal_ss_sets[(gid, gname)].add(es)
                    if idx_e < len(ex_sorted) - 1:
                        internal_ss_sets[(gid, gname)].add(ee)
                else:
                    if idx_e > 0:
                        internal_ss_sets[(gid, gname)].add(ee)
                    if idx_e < len(ex_sorted) - 1:
                        internal_ss_sets[(gid, gname)].add(es)

        eej_offsets: list[int] = []
        cum = 0
        cds_intervals = tx_cds.get(tid, [])
        cds_mrna_min: int | None = None
        cds_mrna_max: int | None = None
        for idx_e, (es, ee) in enumerate(ex_sorted):
            elen = ee - es + 1
            for cs, ce in cds_intervals:
                ov_s, ov_e = max(es, cs), min(ee, ce)
                if ov_s <= ov_e:
                    m_s = cum + (ov_s - es) if strand == "+" else cum + (ee - ov_e)
                    m_e = cum + (ov_e - es + 1) if strand == "+" else cum + (ee - ov_s + 1)
                    cds_mrna_min = m_s if cds_mrna_min is None else min(cds_mrna_min, m_s)
                    cds_mrna_max = m_e if cds_mrna_max is None else max(cds_mrna_max, m_e)
            cum += elen
            if idx_e < len(ex_sorted) - 1:
                eej_offsets.append(cum)

        tx_mrna_map[tid] = {"eej_offsets": eej_offsets, "cds_start": cds_mrna_min, "cds_end": cds_mrna_max}

    internal_ss_by_gene = {k: sorted(v) for k, v in internal_ss_sets.items()}
    return {
        "genes_by_cs": genes_by_cs,
        "gene_biotype_by_id": gene_biotype_by_id,
        "internal_ss_by_gene": internal_ss_by_gene,
        "tx_mrna_map": tx_mrna_map,
    }


def load_gencode_gtf_index(gtf_gz_path: Path) -> tuple[dict[tuple[str, str], list[tuple[int, int, str, str, str]]], dict[str, list[int]]]:
    """Backward-compatible wrapper returning (genes_by_cs, internal_ss_by_symbol)."""
    comp = load_gencode_comprehensive_index(gtf_gz_path)
    by_sym: dict[str, set[int]] = defaultdict(set)
    for (_, gname), pts in comp["internal_ss_by_gene"].items():
        by_sym[gname].update(pts)
    return comp["genes_by_cs"], {g: sorted(v) for g, v in by_sym.items()}


def validate_exon_span_coverage(
    gene_name: str,
    target_exon_1based: int,
    query_start_1b: int,
    query_end_1b: int,
    tx_exons_5p_to_3p: Sequence[tuple[int, int]],
    strand: str,
    *,
    require_flanking_exons: bool = True,
    strict: bool = True,
) -> dict[str, Any]:
    """H6 guard: fail loud if a splicing extraction window truncates before the target exon or its 5'/3' flanking exons."""
    if strand not in ("+", "-"):
        raise ValueError(f"[{gene_name}] Invalid strand {strand!r}; expected '+' or '-'.")
    n_ex = len(tx_exons_5p_to_3p)
    if n_ex == 0 or not (1 <= target_exon_1based <= n_ex):
        raise ValueError(f"[{gene_name}] target_exon_1based={target_exon_1based} out of range 1..{n_ex}.")
    if query_start_1b > query_end_1b:
        raise ValueError(f"[{gene_name}] Invalid query span {query_start_1b}-{query_end_1b}: start > end.")

    idx = target_exon_1based - 1
    if require_flanking_exons:
        lo_idx = max(0, idx - 1)
        hi_idx = min(n_ex - 1, idx + 1)
    else:
        lo_idx = hi_idx = idx
    active_exons = list(tx_exons_5p_to_3p[lo_idx : hi_idx + 1])
    req_start = min(int(s) for s, _e in active_exons)
    req_end = max(int(e) for _s, e in active_exons)
    missing_left_bp = max(0, int(query_start_1b) - req_start)
    missing_right_bp = max(0, req_end - int(query_end_1b))
    covered = missing_left_bp == 0 and missing_right_bp == 0

    result: dict[str, Any] = {
        "gene_name": gene_name,
        "target_exon_1based": target_exon_1based,
        "strand": strand,
        "query_start_1b": int(query_start_1b),
        "query_end_1b": int(query_end_1b),
        "required_start_1b": req_start,
        "required_end_1b": req_end,
        "flanking_exons_checked": list(range(lo_idx + 1, hi_idx + 2)),
        "missing_left_bp": missing_left_bp,
        "missing_right_bp": missing_right_bp,
        "covered": covered,
    }
    if strict and not covered:
        raise ValueError(
            f"EXON_SPAN_TRUNCATED[{gene_name} Exon {target_exon_1based} ({strand})]: query {query_start_1b}-{query_end_1b} "
            f"misses required flanking span {req_start}-{req_end} "
            f"(missing_left_bp={missing_left_bp}, missing_right_bp={missing_right_bp})"
        )
    return result


@dataclass(frozen=True)
class SpliceJunctionSummary:
    """H6 guard: unambiguous inclusion-vs-skipping splice count container preventing prose polarity inversions."""

    event_id: str
    inclusion_reads: int
    skipping_reads: int
    total_reads: int
    psi_inclusion: float | None
    psi_skipping: float | None
    min_den: int
    meets_depth: bool
    inclusion_weight: float = 1.0

    @classmethod
    def from_counts(
        cls,
        event_id: str,
        inclusion_reads: int,
        skipping_reads: int,
        *,
        min_den: int = 10,
        inclusion_weight: float = 1.0,
    ) -> SpliceJunctionSummary:
        if inclusion_reads < 0 or skipping_reads < 0:
            raise ValueError(f"[{event_id}] Splice read counts must be non-negative: inc={inclusion_reads}, skip={skipping_reads}")
        if inclusion_weight <= 0.0:
            raise ValueError(f"[{event_id}] inclusion_weight must be > 0, got {inclusion_weight}")
        total = int(inclusion_reads) + int(skipping_reads)
        eff_inc = float(inclusion_reads) / float(inclusion_weight)
        denom = eff_inc + float(skipping_reads)
        if denom > 0.0:
            psi_inc = eff_inc / denom
            psi_skip = 1.0 - psi_inc
        else:
            psi_inc = None
            psi_skip = None
        return cls(
            event_id=str(event_id),
            inclusion_reads=int(inclusion_reads),
            skipping_reads=int(skipping_reads),
            total_reads=total,
            psi_inclusion=psi_inc,
            psi_skipping=psi_skip,
            min_den=int(min_den),
            meets_depth=total >= int(min_den),
            inclusion_weight=float(inclusion_weight),
        )

    def format_unambiguous_counts(self, included_isoform: str, skipped_isoform: str) -> str:
        """Render an explicit dual-polarity count string so inclusion reads can never be misstated as skips."""
        if self.total_reads == 0 or self.psi_skipping is None:
            return f"0/0 reads ({included_isoform} vs {skipped_isoform}; unmeasured)"
        return (
            f"{self.inclusion_reads}/{self.total_reads} {included_isoform} inclusion reads "
            f"({self.skipping_reads}/{self.total_reads} {skipped_isoform} skipping reads; "
            f"{self.psi_skipping * 100.0:.1f}% {skipped_isoform})"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "inclusion_reads": self.inclusion_reads,
            "skipping_reads": self.skipping_reads,
            "total_reads": self.total_reads,
            "psi_inclusion": self.psi_inclusion,
            "psi_skipping": self.psi_skipping,
            "min_den": self.min_den,
            "meets_depth": self.meets_depth,
            "inclusion_weight": self.inclusion_weight,
        }
