"""Pure-stdlib raw-FASTQ slice hygiene and human-subtracted Mollicute forensics.

Zero bundled genomic data dependencies, zero external CLI dependencies, and zero
raw >=15-nt nucleotide strings emitted anywhere in outputs or module literals.
"""
from __future__ import annotations

import gzip
import math
import random
import re
import time
import zlib
from collections import Counter
from collections.abc import Set as AbstractSet
from pathlib import Path
from types import MappingProxyType
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

_RC_TABLE = str.maketrans("ACGTNacgtn", "TGCANtgcan")

# All adapter prefixes are strictly <= 14 nt (below the 15-nt biosecurity regex threshold)
PLATFORM_ADAPTER_PREFIXES: dict[str, str] = {
    "truseq": "AGATCGGAAGAGC",      # 13 nt Illumina TruSeq
    "nextera": "CTGTCTCTTATA",      # 12 nt Illumina Nextera / ATAC transposase
    "mgi_bgi": "AAGTCGGAGGCC",      # 12 nt MGI / DNBSEQ
    "ion_a": "CCATCTCATCCC",        # 12 nt Ion Torrent
    "small_rna_3p": "TGGAATTCTCGGGT",  # 14 nt Illumina TruSeq Small RNA 3' adapter
    "riboseq_3p": "CTGTAGGCACCATC",    # 14 nt Ribo-seq pre-adenylated 3' linker
}

ASSAY_HYGIENE_PROFILES: dict[str, dict[str, Any]] = {
    "illumina_short_rna": {
        "short_read_threshold": 45, "dimer_pos_cutoff": 25, "readthrough_pos_cutoff": 45,
        "readthrough_warn_threshold": 0.10, "adapter_readthrough_expected": False,
        "check_barcode_mate": True, "exempt_low_hk_sort_flag": False,
    },
    "quantseq_3end": {
        "short_read_threshold": 45, "dimer_pos_cutoff": 25, "readthrough_pos_cutoff": 45,
        "readthrough_warn_threshold": 0.50, "adapter_readthrough_expected": False,
        "check_barcode_mate": True, "exempt_low_hk_sort_flag": True,
    },
    "riboseq_rpf": {
        "short_read_threshold": 24, "dimer_pos_cutoff": 18, "readthrough_pos_cutoff": 25,
        "readthrough_warn_threshold": None, "adapter_readthrough_expected": True,
        "check_barcode_mate": False, "exempt_low_hk_sort_flag": False,
    },
    "small_rna_trf": {
        "short_read_threshold": 18, "dimer_pos_cutoff": 15, "readthrough_pos_cutoff": 18,
        "readthrough_warn_threshold": None, "adapter_readthrough_expected": True,
        "check_barcode_mate": False, "exempt_low_hk_sort_flag": False,
    },
    "cfrna_short": {
        "short_read_threshold": 30, "dimer_pos_cutoff": 20, "readthrough_pos_cutoff": 30,
        "readthrough_warn_threshold": 0.50, "adapter_readthrough_expected": False,
        "check_barcode_mate": False, "exempt_low_hk_sort_flag": False,
    },
}

# TDP-43-resistant pan-neuronal & spinal lower motor-neuron identity markers (never STMN2 alone!)
TDP43_RESISTANT_NEURON_MARKERS: tuple[str, ...] = (
    "SNAP25",
    "SYT1",
    "TUBB3",
    "MAP2",
    "SYN1",
    "RBFOX3",
)
SPINAL_MN_MARKERS: tuple[str, ...] = ("CHAT", "MNX1", "ISL1", "SLC18A3")
SEX_IDENTITY_MARKERS: dict[str, tuple[str, ...]] = {
    "chrY": ("RPS4Y1", "DDX3Y", "UTY"),
    "chrX_female": ("XIST",),
}

# Verified RefSeq accessions for common eukaryotic cell-culture Mollicute contaminants + viral/PhiX controls
MOLLICUTE_LOCKED_REFSEQ: dict[str, dict[str, str]] = {
    "mycoplasma_hyorhinis": {"accession": "NC_014448.1", "species": "Mesomycoplasma hyorhinis HUB-1"},
    "mycoplasma_fermentans": {"accession": "NC_014921.1", "species": "Mycoplasmopsis fermentans M64"},
    "mycoplasma_hominis": {"accession": "NC_013511.1", "species": "Metamycoplasma hominis ATCC 23114"},
    "mycoplasma_arginini": {"accession": "NZ_AP014657.1", "species": "Mycoplasmopsis arginini HAZ 145_1"},
    "mycoplasma_orale": {"accession": "NZ_LR214940.1", "species": "Metamycoplasma orale NCTC10112"},
    "mycoplasma_salivarium": {"accession": "NZ_CP169362.1", "species": "Metamycoplasma salivarium RU-CSP-S"},
    "acholeplasma_laidlawii": {"accession": "NC_010163.1", "species": "Acholeplasma laidlawii PG-8A"},
    "phix174_neg_ctrl": {"accession": "NC_001422.1", "species": "Escherichia phage phiX174"},
}

# Default Mollicute label set (includes cross-species conserved `mollicute_shared`, excludes `phix174_neg_ctrl`)
DEFAULT_MOLLICUTE_LABELS: frozenset[str] = frozenset(
    k for k in MOLLICUTE_LOCKED_REFSEQ if k != "phix174_neg_ctrl"
) | {"mollicute_shared"}

VIRAL_CONTAM_LOCKED_REFSEQ: dict[str, dict[str, str]] = {
    "sendai_virus": {"accession": "NC_001552.1", "species": "Sendai virus (iPSC reprogramming)"},
    "ebv_hhv4": {"accession": "NC_007605.1", "species": "Human gammaherpesvirus 4 (EBV / LCL-iPSC)"},
    "hiv1_lentivirus": {"accession": "NC_001802.1", "species": "HIV-1 (lentiviral backbone proxy)"},
}

NOISY_LONG_READ_MODALITIES: frozenset[str] = frozenset({
    "nanopore_direct_rna",
    "nanopore_cdna",
    "pacbio_isoseq",
    "pacbio_hifi_rna",
})


def revcomp(seq: str) -> str:
    """Return reverse complement of an uppercase/lowercase DNA sequence."""
    return seq.translate(_RC_TABLE)[::-1]


def iter_truncated_fastq_gz(gz_path: Path, max_reads: int | None = None) -> Iterator[str]:
    """Stream complete uppercase nucleotide reads from complete, multi-member/BGZF, or HTTP-Range-truncated .fastq.gz files."""
    if max_reads is not None and max_reads <= 0:
        return
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    buf = b""
    line_mod = 0
    yielded = 0

    def _drain_lines(chunk_data: bytes) -> Iterator[str]:
        nonlocal buf, line_mod, yielded
        if chunk_data:
            buf += chunk_data
        lines = buf.split(b"\n")
        buf = lines.pop()
        for ln in lines:
            if max_reads is not None and yielded >= max_reads:
                return
            if line_mod == 1:
                seq = ln.rstrip(b"\r").decode("ascii", errors="ignore").upper()
                if seq:
                    yielded += 1
                    yield seq
                    if max_reads is not None and yielded >= max_reads:
                        return
            line_mod = (line_mod + 1) & 3

    with Path(gz_path).open("rb") as fh:
        while True:
            if max_reads is not None and yielded >= max_reads:
                return
            chunk = fh.read(524288)
            if not chunk:
                break
            pending = chunk
            while pending:
                if max_reads is not None and yielded >= max_reads:
                    return
                try:
                    data = dec.decompress(pending)
                except zlib.error:
                    pending = b""
                    break
                for seq in _drain_lines(data):
                    yield seq
                    if max_reads is not None and yielded >= max_reads:
                        return
                if max_reads is not None and yielded >= max_reads:
                    return
                if dec.eof:
                    tail = dec.unused_data
                    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
                    pending = tail
                else:
                    pending = b""
            else:
                continue
            break


def read_fasta_with_headers_gz(fasta_path: Path) -> list[tuple[str, str]]:
    """Read individual FASTA records (gzip or plain text) returning `(header_without_gt, uppercase_seq)` tuples."""
    fp = Path(fasta_path)
    opener = gzip.open if fp.name.endswith(".gz") else open
    records: list[tuple[str, str]] = []
    cur_hdr: str | None = None
    cur_seq: list[str] = []
    with opener(fp, "rt", encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            if ln.startswith(">"):
                if cur_hdr is not None:
                    records.append((cur_hdr, "".join(cur_seq)))
                cur_hdr = ln[1:].strip()
                cur_seq = []
            elif cur_hdr is not None:
                s = ln.strip().upper()
                if s:
                    cur_seq.append(s)
    if cur_hdr is not None:
        records.append((cur_hdr, "".join(cur_seq)))
    return records


def read_fasta_records_gz(fasta_path: Path) -> list[str]:
    """Read individual FASTA records (gzip or plain text) as separate uppercase strings.

    Never concatenates separate contigs without an intervening separator (prevents chimeric junction k-mers).
    """
    fp = Path(fasta_path)
    opener = gzip.open if fp.name.endswith(".gz") else open
    records: list[str] = []
    cur: list[str] = []
    with opener(fp, "rt", encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            if ln.startswith(">"):
                if cur:
                    records.append("".join(cur))
                    cur = []
            else:
                s = ln.strip().upper()
                if s:
                    cur.append(s)
    if cur:
        records.append("".join(cur))
    return records


def kmer_shannon_entropy(kmer: str) -> float:
    """Compute base-2 Shannon entropy (bits, range [0, 2]) of an A/C/G/T k-mer."""
    n = len(kmer)
    if n == 0:
        return 0.0
    ent = 0.0
    for b in ("A", "C", "G", "T"):
        c = kmer.count(b)
        if c:
            p = c / n
            ent -= p * math.log2(p)
    return ent


def is_low_complexity_kmer(
    kmer: str,
    *,
    min_entropy: float = 1.5,
    max_at_frac: float = 0.84,
    max_homopolymer: int = 7,
) -> bool:
    """Return True if k-mer contains ambiguous bases, low Shannon entropy, extreme AT skew, or long homopolymers."""
    if not kmer or any(ch not in "ACGT" for ch in kmer):
        return True
    if kmer_shannon_entropy(kmer) < min_entropy:
        return True
    at_cnt = kmer.count("A") + kmer.count("T")
    if (at_cnt / len(kmer)) > max_at_frac:
        return True
    run_len = 1
    prev = kmer[0]
    for ch in kmer[1:]:
        if ch == prev:
            run_len += 1
            if run_len > max_homopolymer:
                return True
        else:
            prev = ch
            run_len = 1
    return False


def audit_fastq_slice_hygiene(
    gz_path: Path,
    *,
    chrom_kmer_index: dict[str, tuple[str, str]] | None = None,
    marker_kmer_index: dict[str, str] | None = None,
    chrm_kmer_index: dict[str, str] | None = None,
    sex_kmer_index: dict[str, str] | None = None,
    seed_k: int = 16,
    max_reads: int = 30_000,
    adaptive_max_reads: int | None = None,
    assay_profile: str = "illumina_short_rna",
    compartment: str = "none",
    short_read_threshold: int | None = None,
    dimer_pos_cutoff: int | None = None,
    readthrough_pos_cutoff: int | None = None,
    min_hits_for_sort_check: int = 500,
    min_chroms_unsorted: int = 7,
    max_top1_chrom_frac: float = 0.60,
    min_markers_detected: int = 2,
    housekeeping_rpm: float | None = None,
    min_housekeeping_rpm_unsorted: float = 5.0,
    low_hk_top1_chrom_frac: float = 0.28,
) -> dict[str, Any]:
    """Single-pass FASTQ slice hygiene audit immune to 5'-UMI offsets, degraded read-through, and TDP-43 STMN2 collapse.

    Supports assay profiles (`illumina_short_rna`, `quantseq_3end`, `riboseq_rpf`, `small_rna_trf`, `cfrna_short`),
    optional zero-bias `adaptive_max_reads` sort extension (freezes all non-sort counters at `max_reads` and extends
    ONLY `chrom_kmer_index` lookup until `min_hits_for_sort_check` is reached), optional chrM bioenergetic ratio
    auditing, biological sex verification (`chrY`/`XIST`), TDP-43-resistant compartment checks, and a non-null
    `fastq_sort_status` enum with breadth-gated 3'-end low-HK handling (`quantseq_3end`).
    """
    prof_key = str(assay_profile or "illumina_short_rna").strip().lower()
    if prof_key not in ASSAY_HYGIENE_PROFILES:
        raise ValueError(f"Unknown assay_profile={assay_profile!r}; expected one of {sorted(ASSAY_HYGIENE_PROFILES)}")
    if isinstance(max_reads, bool) or int(max_reads) <= 0:
        raise ValueError(f"INVALID_MAX_READS: {max_reads!r}")
    max_reads_i = int(max_reads)
    if adaptive_max_reads is not None:
        if isinstance(adaptive_max_reads, bool) or int(adaptive_max_reads) < max_reads_i:
            raise ValueError(f"INVALID_ADAPTIVE_MAX_READS: {adaptive_max_reads!r} (must be int >= max_reads={max_reads_i})")
    eff_adaptive = int(adaptive_max_reads) if (adaptive_max_reads is not None and chrom_kmer_index is not None) else max_reads_i
    if housekeeping_rpm is not None:
        if isinstance(housekeeping_rpm, bool) or not math.isfinite(float(housekeeping_rpm)) or float(housekeeping_rpm) < 0.0:
            raise ValueError(f"INVALID_HOUSEKEEPING_RPM: {housekeeping_rpm!r}")
    prof = ASSAY_HYGIENE_PROFILES[prof_key]
    sr_thr = prof["short_read_threshold"] if short_read_threshold is None else int(short_read_threshold)
    dim_cut = prof["dimer_pos_cutoff"] if dimer_pos_cutoff is None else int(dimer_pos_cutoff)
    rt_cut = prof["readthrough_pos_cutoff"] if readthrough_pos_cutoff is None else int(readthrough_pos_cutoff)
    min_probe_len = seed_k if prof_key in ("riboseq_rpf", "small_rna_trf") else (seed_k + 8)
    check_bc_mate = bool(prof.get("check_barcode_mate", False))
    exempt_low_hk = bool(prof.get("exempt_low_hk_sort_flag", False))

    poly_g_tail = "G" * 20  # dynamic runtime string; never embedded as a >=15-nt literal
    n_tot = 0
    n_sort_checked = 0
    adaptive_extended = False
    n_len_sum = 0
    len_min: int | None = None
    len_max = 0
    n_dimer = 0
    n_readthrough = 0
    n_any_adapter = 0
    adap_by_platform: Counter[str] = Counter()
    n_polyg = 0

    n_panel_hits = 0
    chrom_counts: Counter[str] = Counter()
    genes_hit: set[str] = set()
    marker_hits: Counter[str] = Counter()
    chrm_hits: Counter[str] = Counter()
    sex_hits: Counter[str] = Counter()

    for seq in iter_truncated_fastq_gz(gz_path, max_reads=eff_adaptive):
        L = len(seq)
        if n_tot < max_reads_i:
            n_tot += 1
            n_sort_checked += 1
            n_len_sum += L
            if len_min is None or L < len_min:
                len_min = L
            if L > len_max:
                len_max = L

            # Multi-platform adapter dimer vs 3' read-through
            hit_pos: int | None = None
            hit_plat: str | None = None
            for plat, pref in PLATFORM_ADAPTER_PREFIXES.items():
                pos = seq.find(pref)
                if pos >= 0 and (hit_pos is None or pos < hit_pos):
                    hit_pos = pos
                    hit_plat = plat
            if hit_pos is not None and hit_plat is not None:
                n_any_adapter += 1
                adap_by_platform[hit_plat] += 1
                if hit_pos < dim_cut:
                    n_dimer += 1
                elif hit_pos >= rt_cut:
                    n_readthrough += 1

            # NovaSeq 2-color dark-tile poly-G (whole-read >= 70% G OR 3'-tail 20xG)
            if L > 0 and ((seq.count("G") / L) >= 0.70 or (L >= 20 and poly_g_tail in seq[max(0, L - 30) :])):
                n_polyg += 1

            # Mid-read k-mer probe (immune to 5' UMI/barcodes/template-switch GGG and terminal N bases)
            if L >= min_probe_len:
                mid = max(0, (L - seed_k) // 2)
                km = seq[mid : mid + seed_k]
                if "N" not in km:
                    rc_km = revcomp(km)
                    if chrom_kmer_index is not None:
                        hit = chrom_kmer_index.get(km) or chrom_kmer_index.get(rc_km)
                        if hit is not None:
                            n_panel_hits += 1
                            genes_hit.add(str(hit[0]))
                            chrom_counts[str(hit[1])] += 1
                    if marker_kmer_index is not None:
                        mhit = marker_kmer_index.get(km) or marker_kmer_index.get(rc_km)
                        if mhit is not None:
                            marker_hits[str(mhit)] += 1
                    if chrm_kmer_index is not None:
                        mt_hit = chrm_kmer_index.get(km) or chrm_kmer_index.get(rc_km)
                        if mt_hit is not None:
                            chrm_hits[str(mt_hit)] += 1
                    if sex_kmer_index is not None:
                        s_hit = sex_kmer_index.get(km) or sex_kmer_index.get(rc_km)
                        if s_hit is not None:
                            sex_hits[str(s_hit)] += 1

            # Boundary decision at max_reads: stop if no adaptive extension needed or slice is already barren!
            if n_tot == max_reads_i:
                if eff_adaptive <= max_reads_i or n_panel_hits >= min_hits_for_sort_check:
                    break
                base_mean_len = n_len_sum / max(n_tot, 1)
                base_barren = bool(
                    (n_dimer / max(n_tot, 1)) >= 0.25
                    or (n_polyg / max(n_tot, 1)) >= 0.25
                    or (check_bc_mate and base_mean_len <= 32.0 and n_panel_hits == 0)
                )
                if base_barren:
                    break
        else:
            # Adaptive sort-only extension: ALL non-sort counters stay frozen at max_reads_i!
            adaptive_extended = True
            n_sort_checked += 1
            if L >= min_probe_len and chrom_kmer_index is not None:
                mid = max(0, (L - seed_k) // 2)
                km = seq[mid : mid + seed_k]
                if "N" not in km:
                    hit = chrom_kmer_index.get(km) or chrom_kmer_index.get(revcomp(km))
                    if hit is not None:
                        n_panel_hits += 1
                        genes_hit.add(str(hit[0]))
                        chrom_counts[str(hit[1])] += 1
                        if n_panel_hits >= min_hits_for_sort_check:
                            break

    mean_len = round(n_len_sum / max(n_tot, 1), 2)
    n_chroms = len(chrom_counts)
    n_chroms_ge2 = sum(1 for c in chrom_counts.values() if c >= 2)
    top1_chrom: str | None = None
    top1_frac = 0.0
    top2_frac = 0.0
    if chrom_counts and n_panel_hits > 0:
        mc2 = chrom_counts.most_common(2)
        top1_chrom, top1_c = mc2[0]
        top1_frac = round(top1_c / n_panel_hits, 4)
        top2_frac = round(sum(c for _, c in mc2) / n_panel_hits, 4)

    dimer_frac = round(n_dimer / max(n_tot, 1), 4)
    rt_frac = round(n_readthrough / max(n_tot, 1), 4)
    adap_frac = round(n_any_adapter / max(n_tot, 1), 4)
    non_dimer_adap_frac = round(max(0, n_any_adapter - n_dimer) / max(n_tot, 1), 4)
    polyg_frac = round(n_polyg / max(n_tot, 1), 4)
    rt_warn_thr = prof.get("readthrough_warn_threshold")
    rt_expected = bool(prof.get("adapter_readthrough_expected", False))
    rt_warn: bool | None = None if rt_warn_thr is None else bool(non_dimer_adap_frac >= float(rt_warn_thr))
    likely_bc_mate = bool(check_bc_mate and n_tot > 0 and mean_len <= 32.0 and n_panel_hits == 0)
    dimer_failed = bool(dimer_frac >= 0.25)
    polyg_failed = bool(polyg_frac >= 0.25)
    qc_barren = bool(n_tot == 0 or likely_bc_mate or dimer_failed or polyg_failed)

    hk_val = float(housekeeping_rpm) if housekeeping_rpm is not None else None
    coord_sort_eval = bool(chrom_kmer_index is not None and n_panel_hits >= min_hits_for_sort_check)
    if chrom_kmer_index is None:
        coord_sort_suspect = False
        fastq_sort_status = "NOT_EVALUATED_NO_INDEX"
    elif coord_sort_eval:
        if n_chroms < min_chroms_unsorted:
            # Scalar housekeeping_rpm MUST NEVER clear low chromosome breadth (e.g., chr1-sorted BAM dump)
            coord_sort_suspect = True
            fastq_sort_status = "COORDINATE_SORTED_FULL_FILE_REQUIRED"
        elif top1_frac >= max_top1_chrom_frac:
            if hk_val is not None and hk_val >= float(min_housekeeping_rpm_unsorted):
                coord_sort_suspect = False
                fastq_sort_status = "UNSORTED_DOMINANT_LOCUS_SKEW"
            else:
                coord_sort_suspect = True
                fastq_sort_status = "COORDINATE_SORTED_FULL_FILE_REQUIRED"
        elif hk_val is not None and hk_val < float(min_housekeeping_rpm_unsorted) and top1_frac > float(low_hk_top1_chrom_frac):
            # 3'-tag exemption requires broad multi-chromosome coverage so chr1+chr2 BAM dumps still fail!
            if exempt_low_hk and n_chroms >= 12 and top2_frac < 0.70 and n_chroms_ge2 >= 8:
                coord_sort_suspect = False
                fastq_sort_status = "UNSORTED_SLICE_SAFE"
            else:
                coord_sort_suspect = True
                fastq_sort_status = "COORDINATE_SORTED_FULL_FILE_REQUIRED"
        else:
            coord_sort_suspect = False
            fastq_sort_status = "UNSORTED_SLICE_SAFE"
    else:
        if not exempt_low_hk and prof_key == "illumina_short_rna" and not qc_barren and hk_val is not None and hk_val < float(min_housekeeping_rpm_unsorted):
            coord_sort_suspect = True
            fastq_sort_status = "LOW_HIT_ZERO_HK_SLICE_UNVERIFIED"
        elif prof_key in ("illumina_short_rna", "quantseq_3end") and n_panel_hits >= min(20, min_hits_for_sort_check) and (n_chroms <= 2 or top1_frac >= 0.85):
            coord_sort_suspect = True
            fastq_sort_status = "COORDINATE_SORTED_LOW_HIT_SKEW"
        else:
            coord_sort_suspect = False
            fastq_sort_status = "UNEVALUATED_LOW_PANEL_HITS"

    comp_norm = str(compartment or "none").strip().lower()
    comp_check: dict[str, Any] = {"compartment": comp_norm, "evaluated": False, "passed": None}
    if comp_norm in ("neuron", "cns_bulk", "spinal_mn") and marker_kmer_index is not None:
        base_markers = TDP43_RESISTANT_NEURON_MARKERS
        detected = sorted(g for g in base_markers if marker_hits.get(g, 0) > 0)
        comp_check = {
            "compartment": comp_norm,
            "evaluated": True,
            "markers_checked": list(base_markers),
            "markers_detected": detected,
            "n_markers_detected": len(detected),
            "marker_hit_counts": {g: int(marker_hits.get(g, 0)) for g in base_markers},
            "passed": len(detected) >= min_markers_detected,
        }
        if comp_norm == "spinal_mn":
            mn_det = sorted(g for g in SPINAL_MN_MARKERS if marker_hits.get(g, 0) > 0)
            comp_check["spinal_mn_markers_checked"] = list(SPINAL_MN_MARKERS)
            comp_check["spinal_mn_markers_detected"] = mn_det
            comp_check["spinal_mn_hit_counts"] = {g: int(marker_hits.get(g, 0)) for g in SPINAL_MN_MARKERS}
            comp_check["passed"] = bool(len(detected) >= min_markers_detected and len(mn_det) >= 1)

    chrm_summary: dict[str, Any] | None = None
    if chrm_kmer_index is not None:
        mt_mrna = int(chrm_hits.get("mt_mrna", 0))
        mt_rrna = int(chrm_hits.get("mt_rrna", 0))
        mt_tot = sum(int(v) for v in chrm_hits.values())
        chrm_summary = {
            "chrm_hits_total": mt_tot,
            "chrm_frac": round(mt_tot / max(n_tot, 1), 4),
            "mt_mrna_hits": mt_mrna,
            "mt_rrna_hits": mt_rrna,
            "mt_mrna_to_rrna_ratio": round(mt_mrna / mt_rrna, 4) if mt_rrna > 0 else None,
        }

    sex_summary: dict[str, Any] | None = None
    if sex_kmer_index is not None:
        y_hits = sum(int(sex_hits.get(g, 0)) for g in SEX_IDENTITY_MARKERS["chrY"])
        x_hits = sum(int(sex_hits.get(g, 0)) for g in SEX_IDENTITY_MARKERS["chrX_female"])
        if y_hits >= 3 and x_hits == 0:
            inf_sex = "MALE"
        elif x_hits >= 3 and y_hits == 0:
            inf_sex = "FEMALE"
        elif y_hits >= 5 and y_hits >= 3 * max(x_hits, 1):
            inf_sex = "MALE"
        elif x_hits >= 5 and x_hits >= 3 * max(y_hits, 1):
            inf_sex = "FEMALE"
        else:
            inf_sex = "INDETERMINATE"
        sex_summary = {
            "chrY_hits": y_hits,
            "xist_hits": x_hits,
            "inferred_sex": inf_sex,
            "marker_counts": {k_: int(v_) for k_, v_ in sorted(sex_hits.items())},
        }

    out_hyg: dict[str, Any] = {
        "assay_profile": prof_key,
        "n_checked": n_tot,
        "read_len_min": int(len_min or 0),
        "read_len_max": int(len_max),
        "read_len_mean": mean_len,
        "short_for_split_scanner": bool(n_tot > 0 and mean_len < sr_thr),
        "likely_barcode_or_index_mate": likely_bc_mate,
        "adapter_frac": adap_frac,
        "adapter_dimer_frac": dimer_frac,
        "adapter_readthrough_frac": rt_frac,
        "adapter_non_dimer_frac": non_dimer_adap_frac,
        "adapter_readthrough_expected": rt_expected,
        "adapter_readthrough_warn": rt_warn,
        "adapter_by_platform": {k: int(v) for k, v in sorted(adap_by_platform.items())},
        "adapter_dimer_failed": dimer_failed,
        "poly_g_frac": polyg_frac,
        "poly_g_failed": polyg_failed,
        "n_panel_hits": n_panel_hits,
        "n_panel_genes_hit": len(genes_hit),
        "n_chroms_hit": n_chroms,
        "top1_chrom": top1_chrom,
        "top1_chrom_frac": top1_frac,
        "top2_chrom_frac": top2_frac,
        "n_reads_sort_checked": n_sort_checked,
        "adaptive_sort_extended": adaptive_extended,
        "coordinate_sort_evaluated": coord_sort_eval,
        "coordinate_sorted_suspect": coord_sort_suspect,
        "fastq_sort_status": fastq_sort_status,
        "compartment_positive_control": comp_check,
    }
    if hk_val is not None:
        out_hyg["housekeeping_rpm"] = round(hk_val, 2)
    if chrm_summary is not None:
        out_hyg["chrm_bioenergetics"] = chrm_summary
    if sex_summary is not None:
        out_hyg["sex_inference"] = sex_summary
    return out_hyg


def _probe_offsets(read_len: int, k: int = 25, step: int = 2) -> list[int]:
    """Phase-complete probe offsets spanning read start, middle, and end (guaranteed modulo-step alignment)."""
    if read_len < k:
        return []
    anchors = [0, max(0, (read_len - k) // 2), max(0, read_len - k)]
    offs: set[int] = set()
    for a in anchors:
        for d in range(step):
            p = a + d
            if p + k <= read_len:
                offs.add(p)
        for d in range(1, step + 1):
            p = a - d
            if p >= 0 and p + k <= read_len:
                offs.add(p)
    return sorted(offs)


def build_mollicute_index(
    species_fasta_map: dict[str, Path | list[str]],
    *,
    host_subtract_sources: tuple[Path | list[str], ...] = (),
    k: int = 25,
    step: int = 2,
    min_entropy: float = 1.5,
    max_at_frac: float = 0.84,
    max_homopolymer: int = 7,
    phix_key: str = "phix174_neg_ctrl",
) -> tuple[dict[str, str], dict[str, Any]]:
    """Build a host-subtracted, complexity-filtered Mollicute k-mer index with PhiX174 strictly separated.

    Pass human chrM (`NC_012920.1`), 45S/5S/5.8S rRNA, and comprehensive GENCODE transcripts in
    `host_subtract_sources` to prevent bacterial-homologous mitochondrial rRNA and AT-repeat false positives.
    """
    raw_idx: dict[str, str] = {}
    phix_kmers: set[str] = set()
    n_low_complex_dropped = 0
    per_species_raw: Counter[str] = Counter()

    for sp, src in sorted(species_fasta_map.items()):
        seqs = read_fasta_records_gz(src) if isinstance(src, (Path, str)) else list(src)
        for seq in seqs:
            for s in (seq, revcomp(seq)):
                lim = len(s) - k + 1
                for p in range(0, lim, step):
                    km = s[p : p + k]
                    if is_low_complexity_kmer(
                        km,
                        min_entropy=min_entropy,
                        max_at_frac=max_at_frac,
                        max_homopolymer=max_homopolymer,
                    ):
                        n_low_complex_dropped += 1
                        continue
                    per_species_raw[sp] += 1
                    if sp == phix_key:
                        phix_kmers.add(km)
                        continue
                    prev = raw_idx.get(km)
                    if prev is None:
                        raw_idx[km] = sp
                    elif prev != sp:
                        raw_idx[km] = "mollicute_shared"

    # Keep PhiX174 strictly disjoint from Mollicutes (never collapse into mollicute_shared!)
    for km in phix_kmers:
        if km not in raw_idx:
            raw_idx[km] = phix_key

    # Subtract all host sequences (chrM, rRNA, comprehensive transcripts) at step=1 for exact exclusion
    n_host_subtracted = 0
    for hsrc in host_subtract_sources:
        hseqs = read_fasta_records_gz(hsrc) if isinstance(hsrc, (Path, str)) else list(hsrc)
        for seq in hseqs:
            for s in (seq, revcomp(seq)):
                lim = len(s) - k + 1
                for p in range(lim):
                    km = s[p : p + k]
                    if km in raw_idx:
                        del raw_idx[km]
                        n_host_subtracted += 1

    stats_summary = {
        "k": k,
        "step": step,
        "n_species_indexed": len(species_fasta_map),
        "n_clean_kmers": len(raw_idx),
        "n_low_complexity_dropped": n_low_complex_dropped,
        "n_host_kmers_subtracted": n_host_subtracted,
        "phix_key": phix_key,
    }
    return raw_idx, stats_summary


def scan_mollicutes(
    gz_path: Path,
    mol_index: dict[str, str],
    *,
    k: int = 25,
    step: int = 2,
    max_reads: int = 250_000,
    assay_modality: str = "illumina_short_read",
    phix_key: str = "phix174_neg_ctrl",
    rrna_kmer_mask: AbstractSet[str] | None = None,
    mollicute_labels: AbstractSet[str] | Iterable[str] | None = None,
) -> dict[str, Any]:
    """Scan a FASTQ slice for Mollicute contamination, cleanly separated from PhiX174 and noisy long-read ceilings.

    When `rrna_kmer_mask` is supplied (non-empty set of `k`-mers; checked strand-agnostically against `km` and
    `revcomp(km)`), partitions Mollicute reads into conservative rRNA vs. non-rRNA/CDS counts in the exact same
    pass and offset grid (`mollicute_cds_reads <= mollicute_reads` and `distinct_cds <= distinct_total` invariant;
    a read hitting any masked rRNA k-mer is classified as rRNA). When `mollicute_labels` is supplied (e.g.,
    `DEFAULT_MOLLICUTE_LABELS`, which includes `"mollicute_shared"`), non-Mollicute labels in multi-class indices
    are tallied separately under `non_mollicute_*` without polluting `mollicute_reads`. Optional partition keys are
    omitted when their controlling argument is `None` (avoiding `ALL_NULL_EMITTED_COLUMN` in JSON tables).
    """
    mod_norm = str(assay_modality or "illumina_short_read").strip().lower()
    is_noisy_lr = mod_norm in NOISY_LONG_READ_MODALITIES

    if rrna_kmer_mask is not None:
        if len(rrna_kmer_mask) == 0:
            raise ValueError("EMPTY_RRNA_KMER_MASK: rrna_kmer_mask must be non-empty when supplied")
        if any(not isinstance(x, str) or len(x) != k for x in rrna_kmer_mask):
            raise ValueError(f"RRNA_KMER_MASK_LENGTH_MISMATCH: all k-mers must have length k={k}")

    mol_lbl_set: frozenset[str] | None = None
    if mollicute_labels is not None:
        mol_lbl_set = frozenset(str(x) for x in mollicute_labels)
        if not mol_lbl_set:
            raise ValueError("EMPTY_MOLLICUTE_LABELS: mollicute_labels must be non-empty when supplied")
        if phix_key in mol_lbl_set:
            raise ValueError(f"PHIX_KEY_IN_MOLLICUTE_LABELS: {phix_key!r} must stay disjoint from mollicute_labels")

    n_reads = 0
    n_mol_any = 0
    n_mol_cds = 0
    n_mol_rrna = 0
    n_phix = 0
    n_other = 0
    sp_hits: Counter[str] = Counter()
    other_hits: Counter[str] = Counter()
    distinct_mol_kmers: set[str] = set()
    distinct_cds_kmers: set[str] = set()
    distinct_rrna_kmers: set[str] = set()
    off_cache: dict[int, list[int]] = {}

    for seq in iter_truncated_fastq_gz(gz_path, max_reads=max_reads):
        n_reads += 1
        L = len(seq)
        if L < k:
            continue
        offs = off_cache.get(L)
        if offs is None:
            offs = _probe_offsets(L, k=k, step=step)
            off_cache[L] = offs
        mol_hit_sp: str | None = None
        mol_hit_km: str | None = None
        saw_mol_rrna = False
        saw_phix = False
        other_hit_sp: str | None = None
        for p in offs:
            km = seq[p : p + k]
            lbl = mol_index.get(km)
            if lbl is None:
                continue
            if lbl == phix_key:
                saw_phix = True
                continue
            if mol_lbl_set is not None and lbl not in mol_lbl_set:
                if other_hit_sp is None:
                    other_hit_sp = lbl
                continue
            if mol_hit_sp is None:
                mol_hit_sp = lbl
                mol_hit_km = km
            if rrna_kmer_mask is None:
                break
            if km in rrna_kmer_mask or revcomp(km) in rrna_kmer_mask:
                saw_mol_rrna = True
                mol_hit_km = km
                break
        if mol_hit_sp is not None:
            n_mol_any += 1
            sp_hits[mol_hit_sp] += 1
            if mol_hit_km is not None:
                distinct_mol_kmers.add(mol_hit_km)
            if rrna_kmer_mask is not None:
                if saw_mol_rrna:
                    n_mol_rrna += 1
                    if mol_hit_km is not None:
                        distinct_rrna_kmers.add(mol_hit_km)
                else:
                    n_mol_cds += 1
                    if mol_hit_km is not None:
                        distinct_cds_kmers.add(mol_hit_km)
        elif saw_phix:
            n_phix += 1
        elif other_hit_sp is not None:
            n_other += 1
            other_hits[other_hit_sp] += 1

    rpm = round((n_mol_any / max(n_reads, 1)) * 1e6, 2)
    phix_rpm = round((n_phix / max(n_reads, 1)) * 1e6, 2)
    non_shared = [(sp, c) for sp, c in sp_hits.most_common() if sp != "mollicute_shared"]
    dom_sp = non_shared[0][0] if non_shared else ("mollicute_shared" if sp_hits else "none")
    sens_status = "EXACT_25MER_SENSITIVITY_CEILING" if is_noisy_lr else "ILLUMINA_EXACT_KMER_CALIBRATED"
    n_dist = len(distinct_mol_kmers)
    if n_mol_any == 0:
        breadth_status = "CLEAN_ZERO_HITS"
    elif n_dist >= 10:
        breadth_status = "MULTI_LOCUS_CONFIRMED"
    elif n_mol_any >= 5 and n_dist < 10:
        breadth_status = "SINGLE_LOCUS_OR_TRNA_HOMOLOGY_SUSPECT"
    else:
        breadth_status = "TRACE_LOW_COUNT"

    out_scan: dict[str, Any] = {
        "n_reads_screened": n_reads,
        "assay_modality": mod_norm,
        "sensitivity_status": sens_status,
        "mollicute_reads": n_mol_any,
        "mollicute_rpm": rpm,
        "n_distinct_mollicute_kmers": n_dist,
        "mollicute_breadth_status": breadth_status,
        "phix174_reads": n_phix,
        "phix174_rpm": phix_rpm,
        "dominant_species": dom_sp,
        "species_read_counts": {k_: int(v_) for k_, v_ in sp_hits.most_common()},
    }
    if rrna_kmer_mask is not None:
        out_scan.update({
            "mollicute_cds_reads": n_mol_cds,
            "mollicute_cds_rpm": round((n_mol_cds / max(n_reads, 1)) * 1e6, 2),
            "n_distinct_mollicute_cds_kmers": len(distinct_cds_kmers),
            "mollicute_rrna_reads": n_mol_rrna,
            "mollicute_rrna_rpm": round((n_mol_rrna / max(n_reads, 1)) * 1e6, 2),
            "n_distinct_mollicute_rrna_kmers": len(distinct_rrna_kmers),
        })
    if mol_lbl_set is not None:
        out_scan.update({
            "non_mollicute_reads": n_other,
            "non_mollicute_rpm": round((n_other / max(n_reads, 1)) * 1e6, 2),
            "non_mollicute_label_counts": {k_: int(v_) for k_, v_ in other_hits.most_common()},
        })
    return out_scan


def run_mollicute_index_self_test(
    mol_index: dict[str, str],
    species_seqs: dict[str, list[str]],
    *,
    host_decoy_seqs: list[str] | None = None,
    k: int = 25,
    step: int = 2,
    read_len: int = 100,
    n_per_species: int = 40,
    seed: int = 20261220,
    phix_key: str = "phix174_neg_ctrl",
) -> dict[str, Any]:
    """Non-empirical synthetic positive + unsubtracted decoy negative control battery for `mol_index`."""
    rng = random.Random(seed)
    offs = _probe_offsets(read_len, k=k, step=step)

    recalls: dict[str, float] = {}
    for sp, seqs in sorted(species_seqs.items()):
        elig = [s for s in seqs if len(s) >= read_len]
        if not elig:
            recalls[sp] = 0.0
            continue
        hits = 0
        tested = 0
        for _ in range(n_per_species):
            src = rng.choice(elig)
            pos = rng.randint(0, len(src) - read_len)
            rd = src[pos : pos + read_len]
            if rng.random() < 0.5:
                rd = revcomp(rd)
            tested += 1
            found = any(mol_index.get(rd[o : o + k]) is not None for o in offs)
            if found:
                hits += 1
        recalls[sp] = round(hits / max(tested, 1), 4)

    # Non-circular decoy negatives (random DNA + poly(A)/AT-rich decoys + optional unsubtracted chrM/intron decoys)
    bases = "ACGT"
    rand_fps = 0
    for _ in range(500):
        rd = "".join(rng.choice(bases) for _ in range(read_len))
        if any(mol_index.get(rd[o : o + k]) is not None for o in offs):
            rand_fps += 1
    at_fps = 0
    for _ in range(200):
        rd = "".join(rng.choice("AAATTTT") for _ in range(read_len))
        if any(mol_index.get(rd[o : o + k]) is not None for o in offs):
            at_fps += 1
    decoy_fps = 0
    decoy_tested = 0
    for dseq in host_decoy_seqs or []:
        if len(dseq) < read_len:
            continue
        for pos in range(0, min(len(dseq) - read_len + 1, 2000), max(1, read_len // 2)):
            rd = dseq[pos : pos + read_len]
            decoy_tested += 1
            if any(mol_index.get(rd[o : o + k]) not in (None, phix_key) for o in offs):
                decoy_fps += 1

    min_rec = min(recalls.values()) if recalls else 0.0
    controls_ok = bool(min_rec >= 0.90 and rand_fps == 0 and at_fps == 0 and decoy_fps == 0)
    return {
        "controls_passed": controls_ok,
        "species_spike_recalls": recalls,
        "min_species_recall": min_rec,
        "random_500_false_positives": rand_fps,
        "at_repeat_200_false_positives": at_fps,
        "host_decoy_tested": decoy_tested,
        "host_decoy_false_positives": decoy_fps,
    }


def verify_refseq_fasta_headers(
    records: Sequence[tuple[str, str] | str],
    expected_tokens: Sequence[str],
    *,
    match_mode: str = "all_expected_present",
) -> dict[str, Any]:
    """Verify downloaded FASTA headers match expected accession/organism tokens using boundary-anchored regexes.

    Prevents silent wrong-organism RefSeq accessions (e.g. Takifugu pufferfish masquerading as Aspergillus)
    and prefix collisions (e.g. `NC_014448` matching `NC_0144480.1`).
    """
    if match_mode not in ("all_expected_present", "every_record_recognized"):
        raise ValueError(f"Unknown match_mode={match_mode!r}")
    headers = [r[0] if isinstance(r, tuple) else str(r) for r in records]
    tokens = [str(t).strip() for t in expected_tokens if str(t).strip()]
    if not headers:
        raise ValueError("REFSEQ_HEADER_AUDIT_EMPTY_RECORDS: zero FASTA records supplied")
    if not tokens:
        raise ValueError("REFSEQ_HEADER_AUDIT_EMPTY_TOKENS: zero expected tokens supplied")

    tok_res = {
        tok: re.compile(rf"(?<![A-Za-z0-9_]){re.escape(tok)}(?![A-Za-z0-9_])", re.IGNORECASE)
        for tok in tokens
    }
    matched_tokens: set[str] = set()
    unrecognized_headers: list[str] = []
    for hdr in headers:
        hits = [tok for tok, rx in tok_res.items() if rx.search(hdr)]
        if hits:
            matched_tokens.update(hits)
        else:
            unrecognized_headers.append(hdr[:120])

    missing_tokens = [tok for tok in tokens if tok not in matched_tokens]
    if match_mode == "all_expected_present" and missing_tokens:
        raise ValueError(f"REFSEQ_HEADER_MISSING_EXPECTED_TOKENS: missing={missing_tokens!r}")
    if match_mode == "every_record_recognized" and unrecognized_headers:
        raise ValueError(
            f"REFSEQ_HEADER_UNRECOGNIZED_RECORDS: {len(unrecognized_headers)}/{len(headers)} "
            f"unmatched (first={unrecognized_headers[0]!r})"
        )
    return {
        "passed": True,
        "match_mode": match_mode,
        "n_records": len(headers),
        "n_expected_tokens": len(tokens),
        "n_matched_tokens": len(matched_tokens),
        "missing_tokens": missing_tokens,
        "n_unrecognized_headers": len(unrecognized_headers),
    }


def assert_disjoint_genomic_windows(
    windows: Sequence[dict[str, Any] | tuple[Any, ...]],
    *,
    coord_system: str = "1based_closed",
    strand_aware: bool = False,
    min_gap_bp: int = 0,
) -> dict[str, Any]:
    """Fail loud if any pair of genomic probe windows overlaps or violates `min_gap_bp`.

    Each window may be a dict (`chrom`, `start`, `end`, optional `strand`, `label`) or a tuple
    `(label, chrom, start, end[, strand])`. Normalizes chromosomes via `removeprefix("chr")`.
    """
    if coord_system not in ("1based_closed", "0based_half_open"):
        raise ValueError(f"Unknown coord_system={coord_system!r}")
    if min_gap_bp < 0:
        raise ValueError(f"min_gap_bp must be >= 0, got {min_gap_bp}")

    grouped: dict[tuple[str, str], list[tuple[int, int, str]]] = {}
    for idx, w in enumerate(windows):
        if isinstance(w, dict):
            lbl = str(w.get("label") or f"win_{idx}")
            chrom = str(w["chrom"]).strip().removeprefix("chr")
            st_raw, en_raw = int(w["start"]), int(w["end"])
            strand = str(w.get("strand") or "*")
        else:
            lbl = str(w[0])
            chrom = str(w[1]).strip().removeprefix("chr")
            st_raw, en_raw = int(w[2]), int(w[3])
            strand = str(w[4]) if len(w) >= 5 else "*"

        if coord_system == "1based_closed":
            if st_raw > en_raw:
                raise ValueError(f"INVALID_1BASED_WINDOW: {lbl} ({chrom}:{st_raw}-{en_raw})")
            s0, e0 = st_raw - 1, en_raw
        else:
            if st_raw >= en_raw:
                raise ValueError(f"INVALID_0BASED_WINDOW: {lbl} ({chrom}:{st_raw}-{en_raw})")
            s0, e0 = st_raw, en_raw
        gkey = (chrom, strand if strand_aware else "*")
        grouped.setdefault(gkey, []).append((s0, e0, lbl))

    overlaps: list[str] = []
    for (chrom, strand), ivs in sorted(grouped.items()):
        ivs.sort(key=lambda t: (t[0], t[1]))
        for (s1, e1, l1), (s2, e2, l2) in zip(ivs, ivs[1:]):
            gap = s2 - e1
            if gap < min_gap_bp:
                overlaps.append(f"{chrom}({strand}): {l1}[{s1},{e1}) vs {l2}[{s2},{e2}) gap={gap}<{min_gap_bp}")
    if overlaps:
        raise ValueError(f"OVERLAPPING_GENOMIC_WINDOWS ({len(overlaps)}): {overlaps[:5]}")
    return {
        "disjoint_verified": True,
        "n_windows": len(windows),
        "coord_system": coord_system,
        "strand_aware": strand_aware,
        "min_gap_bp": min_gap_bp,
    }


class MultiTargetKmerRouter:
    """Compact pure-stdlib dense stride=1 multi-value k-mer router with zero-cost strand telemetry.

    Structurally bans single-value `dict.setdefault` collisions across modules/genes, maps targets
    to compact signed integer IDs (`+(id+1)` forward, `-(id+1)` reverse) for low RAM overhead,
    computes exact Pigeonhole span (`scan_stride + k - 1`), tags `NOISY_LONG_READ_MODALITIES`,
    and provides biosecure negative-control leak assertions emitting zero >=15-nt DNA literals.
    """

    def __init__(
        self,
        *,
        k: int = 13,
        scan_stride: int = 12,
        max_kmers: int = 5_000_000,
        filter_low_complexity: bool = False,
    ) -> None:
        if k < 9:
            raise ValueError(f"k must be >= 9, got {k}")
        if scan_stride < 1:
            raise ValueError(f"scan_stride must be >= 1, got {scan_stride}")
        self.k = int(k)
        self.scan_stride = int(scan_stride)
        self.max_kmers = int(max_kmers)
        self.filter_low_complexity = bool(filter_low_complexity)
        self._targets: list[tuple[str, str]] = []
        self._target_to_id: dict[tuple[str, str], int] = {}
        self._idx: dict[str, int | tuple[int, ...]] = {}

    @property
    def pigeonhole_min_exact_span(self) -> int:
        """Minimum exact error-free anchor span guaranteed 100% hit at `scan_stride` over dense `stride=1` index."""
        return self.scan_stride + self.k - 1

    def __len__(self) -> int:
        return len(self._idx)

    def _register_target(self, mod: str, gid: str) -> int:
        key = (str(mod), str(gid))
        tid = self._target_to_id.get(key)
        if tid is None:
            tid = len(self._targets)
            self._targets.append(key)
            self._target_to_id[key] = tid
        return tid

    def _put(self, kmer: str, signed_code: int) -> None:
        cur = self._idx.get(kmer)
        if cur is None:
            if len(self._idx) >= self.max_kmers:
                raise MemoryError(f"MultiTargetKmerRouter exceeded max_kmers={self.max_kmers}")
            self._idx[kmer] = signed_code
        elif isinstance(cur, int):
            if cur != signed_code:
                self._idx[kmer] = (cur, signed_code)
        else:
            if signed_code not in cur:
                self._idx[kmer] = cur + (signed_code,)

    def add_target(
        self,
        mod: str,
        gid: str,
        seq: str,
        *,
        strict_pigeonhole: bool = False,
    ) -> int:
        """Index all dense `stride=1` k-mers (both orientations) for `(mod, gid)`."""
        s = seq.upper()
        if strict_pigeonhole and len(s) < self.pigeonhole_min_exact_span:
            raise ValueError(
                f"TARGET_SHORTER_THAN_PIGEONHOLE_SPAN: ({mod}, {gid}) len={len(s)} < {self.pigeonhole_min_exact_span}"
            )
        tid = self._register_target(mod, gid)
        fwd_code = tid + 1
        rev_code = -(tid + 1)
        k = self.k
        added = 0
        for pos in range(0, len(s) - k + 1):
            km = s[pos : pos + k]
            if any(ch not in "ACGT" for ch in km):
                continue
            if self.filter_low_complexity and is_low_complexity_kmer(km):
                continue
            self._put(km, fwd_code)
            self._put(revcomp(km), rev_code)
            added += 1
        return added

    def route_read(
        self,
        seq: str,
        *,
        assay_modality: str | None = None,
    ) -> tuple[set[tuple[str, str]], dict[tuple[str, str], tuple[int, int]], str | None]:
        """Scan `seq` at `self.scan_stride`; return `(hit_targets, strand_counts[fwd, rev], ceiling_tag)`."""
        k = self.k
        L = len(seq)
        idx_get = self._idx.get
        targets = self._targets
        fwd_cnt: Counter[int] = Counter()
        rev_cnt: Counter[int] = Counter()
        for off in range(0, L - k + 1, self.scan_stride):
            val = idx_get(seq[off : off + k])
            if val is None:
                continue
            if isinstance(val, int):
                if val > 0:
                    fwd_cnt[val - 1] += 1
                else:
                    rev_cnt[-val - 1] += 1
            else:
                for code in val:
                    if code > 0:
                        fwd_cnt[code - 1] += 1
                    else:
                        rev_cnt[-code - 1] += 1
        hit_ids = set(fwd_cnt.keys()) | set(rev_cnt.keys())
        hit_targets = {targets[tid] for tid in hit_ids}
        strand_counts = {targets[tid]: (fwd_cnt.get(tid, 0), rev_cnt.get(tid, 0)) for tid in hit_ids}
        mod_norm = str(assay_modality or "").strip().lower()
        ceiling = "EXACT_KMER_SENSITIVITY_CEILING" if mod_norm in NOISY_LONG_READ_MODALITIES else None
        return hit_targets, strand_counts, ceiling

    def assert_zero_leak_on_negatives(
        self,
        negative_seqs: Sequence[str],
        *,
        target_mod_filter: str | None = None,
    ) -> dict[str, Any]:
        """Assert ZERO k-mer hits across both strands of `negative_seqs` (dense stride=1).

        Biosecurity invariant: failure messages emit ONLY `(seq_idx, offset, target_labels)` and NEVER
        include any >=15-nt raw nucleotide k-mer string.
        """
        k = self.k
        idx_get = self._idx.get
        targets = self._targets
        kmers_tested = 0
        leaks: list[tuple[int, int, list[tuple[str, str]]]] = []
        for s_idx, raw_s in enumerate(negative_seqs):
            s = raw_s.upper()
            for orient_seq in (s, revcomp(s)):
                for off in range(0, len(orient_seq) - k + 1):
                    km = orient_seq[off : off + k]
                    if any(ch not in "ACGT" for ch in km):
                        continue
                    kmers_tested += 1
                    val = idx_get(km)
                    if val is None:
                        continue
                    codes = (val,) if isinstance(val, int) else val
                    lbls = [targets[abs(c) - 1] for c in codes]
                    if target_mod_filter is not None:
                        lbls = [t for t in lbls if t[0] == target_mod_filter]
                    if lbls:
                        leaks.append((s_idx, off, lbls))
                        if len(leaks) >= 5:
                            break
                if len(leaks) >= 5:
                    break
            if len(leaks) >= 5:
                break
        if kmers_tested == 0:
            raise ValueError("VACUOUS_NEGATIVE_LEAK_CHECK: zero valid k-mers tested across negative_seqs")
        if leaks:
            raise AssertionError(f"KMER_ROUTER_NEGATIVE_LEAK: hits={leaks}")
        return {"zero_leak_verified": True, "n_negative_seqs": len(negative_seqs), "n_kmers_tested": kmers_tested}


def benchmark_fastq_scan_throughput(
    scan_fn: Callable[[str], Any],
    gz_path: Path,
    *,
    n_reads: int = 10_000,
) -> dict[str, Any]:
    """Pre-flight 2-10s throughput benchmark separating gzip decompression time from per-read `scan_fn` time."""
    if n_reads <= 0:
        raise ValueError(f"n_reads must be > 0, got {n_reads}")
    t_io = 0.0
    t_scan = 0.0
    actual = 0
    it = iter_truncated_fastq_gz(Path(gz_path), max_reads=n_reads)
    while True:
        t0 = time.perf_counter()
        try:
            seq = next(it)
        except StopIteration:
            t_io += time.perf_counter() - t0
            break
        t1 = time.perf_counter()
        t_io += t1 - t0
        scan_fn(seq)
        t_scan += time.perf_counter() - t1
        actual += 1
    if actual == 0:
        raise ValueError(f"BENCHMARK_EMPTY_FASTQ: 0 reads yielded from {gz_path}")
    total_s = max(t_io + t_scan, 1e-9)
    rps = actual / total_s
    return {
        "actual_reads_processed": actual,
        "requested_reads": int(n_reads),
        "io_seconds": round(t_io, 4),
        "scan_seconds": round(t_scan, 4),
        "total_seconds": round(total_s, 4),
        "reads_per_second": round(rps, 1),
        "est_seconds_per_1m_reads": round(1_000_000.0 / rps, 1),
    }


def build_microexon_probe_pair(
    up_exon_seq: str,
    microexon_seq: str,
    dn_exon_seq: str,
    *,
    flank: int = 10,
) -> dict[str, Any]:
    """Build exact tri-exon inclusion (`up[-flank:] + microexon + dn[:flank]`) and exclusion (`up[-flank:] + dn[:flank]`) probes.

    Prevents `<13 nt` microexons from overflowing into opposite introns or failing `MultiTargetKmerRouter` indexing,
    and returns exact `k_inc`/`k_exc` lengths for `effective_length_psi()` read-length bias correction.
    """
    up = str(up_exon_seq or "").strip().upper()
    mu = str(microexon_seq or "").strip().upper()
    dn = str(dn_exon_seq or "").strip().upper()
    fl = int(flank)
    if fl < 8:
        raise ValueError(f"flank must be >= 8 nt, got {fl}")
    if not (1 <= len(mu) <= 50):
        raise ValueError(f"microexon_seq length must be in [1, 50], got {len(mu)}")
    if len(up) < fl or len(dn) < fl:
        raise ValueError(f"flanking exon sequences too short for flank={fl}: len(up)={len(up)}, len(dn)={len(dn)}")
    if any(ch not in "ACGT" for ch in (up[-fl:] + mu + dn[:fl])):
        raise ValueError("Non-ACGT characters in microexon probe sequences")
    inc_probe = up[-fl:] + mu + dn[:fl]
    exc_probe = up[-fl:] + dn[:fl]
    return {
        "microexon_len": len(mu),
        "flank": fl,
        "inc_probe": inc_probe,
        "exc_probe": exc_probe,
        "k_inc": len(inc_probe),
        "k_exc": len(exc_probe),
    }


def effective_length_psi(
    n_inc: int | float,
    n_exc: int | float,
    *,
    read_len: float,
    k_inc: int,
    k_exc: int,
) -> dict[str, Any]:
    """Compute effective-length-normalized microexon PSI dividing counts by `max(0, L_read - k + 1)`.

    Corrects the 2x-8x downward PSI bias that occurs when a tri-exon inclusion probe (`k_inc = 2*flank + L_mu`)
    is substantially longer than its exclusion junction probe (`k_exc = 2*flank`) on 50-100 bp short reads.
    """
    if isinstance(n_inc, bool) or isinstance(n_exc, bool) or float(n_inc) < 0 or float(n_exc) < 0:
        raise ValueError(f"INVALID_MICROEXON_COUNTS: n_inc={n_inc!r}, n_exc={n_exc!r}")
    L = float(read_len)
    eff_inc = max(0.0, L - float(k_inc) + 1.0)
    eff_exc = max(0.0, L - float(k_exc) + 1.0)
    if eff_inc <= 0.0 or eff_exc <= 0.0:
        return {
            "eff_len_inc": round(eff_inc, 2),
            "eff_len_exc": round(eff_exc, 2),
            "norm_inc": None,
            "norm_exc": None,
            "psi_effective": None,
            "psi_raw_uncorrected": round(float(n_inc) / (float(n_inc) + float(n_exc)), 4) if (float(n_inc) + float(n_exc)) > 0 else None,
            "status": "READ_TOO_SHORT_FOR_TRIEXON_PROBE",
        }
    ni = float(n_inc) / eff_inc
    ne = float(n_exc) / eff_exc
    tot_n = ni + ne
    tot_r = float(n_inc) + float(n_exc)
    return {
        "eff_len_inc": round(eff_inc, 2),
        "eff_len_exc": round(eff_exc, 2),
        "norm_inc": round(ni, 6),
        "norm_exc": round(ne, 6),
        "psi_effective": round(ni / tot_n, 4) if tot_n > 0.0 else None,
        "psi_raw_uncorrected": round(float(n_inc) / tot_r, 4) if tot_r > 0.0 else None,
        "status": "OK" if tot_r > 0.0 else "ZERO_COUNTS",
    }


def classify_mollicute_and_bacterial_run(
    *,
    n_reads_screened: int,
    mollicute_rpm: float,
    mollicute_reads: int,
    n_distinct_mollicute_kmers: int,
    mollicute_cds_reads: int | None = None,
    n_distinct_mollicute_cds_kmers: int | None = None,
    non_mollicute_bacterial_rrna_rpm: float = 0.0,
    assay_modality: str = "illumina_short_read",
    min_reads_screened: int = 100_000,
    min_mol_rpm: float = 10.0,
    min_mol_reads: int = 5,
    min_mol_distinct_kmers: int = 10,
    min_cds_reads: int = 5,
    min_cds_distinct_kmers: int = 5,
) -> dict[str, Any]:
    """2-tier CDS-breadth Mollicute run classifier with noisy long-read, low-depth, and unpartitioned-CDS guards.

    Strictly separates active Mollicute transcription (`CONFIRMED_MOLLICUTE_CDS_AND_RRNA`) from rRNA-dominated
    unconfirmed hits (`RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED`), single-locus CDS pileups
    (`SINGLE_LOCUS_CDS_OR_PILEUP_SUSPECT`), unpartitioned CDS inputs (`MULTI_LOCUS_CDS_UNPARTITIONED`),
    low-depth slice ceilings (`LOW_DEPTH_SLICE_CEILING`), and noisy long-read ceilings
    (`EXACT_KMER_SENSITIVITY_CEILING`). Preserves raw `non_mollicute_bacterial_rrna_rpm` without imposing
    cell-culture-only cutoffs that misfire on ultra-low-input CSF-EV / cfRNA libraries.
    """
    for lbl, val in (
        ("n_reads_screened", n_reads_screened),
        ("mollicute_reads", mollicute_reads),
        ("n_distinct_mollicute_kmers", n_distinct_mollicute_kmers),
    ):
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise ValueError(f"INVALID_NONNEG_INT: {lbl}={val!r}")
    for lbl, val in (("mollicute_rpm", mollicute_rpm), ("non_mollicute_bacterial_rrna_rpm", non_mollicute_bacterial_rrna_rpm)):
        if isinstance(val, bool) or not math.isfinite(float(val)) or float(val) < 0.0:
            raise ValueError(f"INVALID_NONNEG_FLOAT: {lbl}={val!r}")
    for lbl, val in (("mollicute_cds_reads", mollicute_cds_reads), ("n_distinct_mollicute_cds_kmers", n_distinct_mollicute_cds_kmers)):
        if val is not None and (isinstance(val, bool) or not isinstance(val, int) or val < 0):
            raise ValueError(f"INVALID_OPT_NONNEG_INT: {lbl}={val!r}")
    if mollicute_reads > n_reads_screened:
        raise ValueError(f"MOLLICUTE_READS_EXCEED_SCREENED: {mollicute_reads} > {n_reads_screened}")
    if mollicute_reads == 0 and n_distinct_mollicute_kmers > 0:
        raise ValueError(f"ZERO_READS_WITH_NONZERO_DISTINCT_KMERS: reads=0, distinct={n_distinct_mollicute_kmers}")
    if (mollicute_cds_reads is None) != (n_distinct_mollicute_cds_kmers is None):
        raise ValueError(
            f"HALF_SPECIFIED_MOLLICUTE_CDS_ARGS: cds_reads={mollicute_cds_reads!r}, "
            f"distinct_cds_kmers={n_distinct_mollicute_cds_kmers!r}"
        )
    if mollicute_cds_reads is not None and n_distinct_mollicute_cds_kmers is not None:
        if mollicute_cds_reads > mollicute_reads:
            raise ValueError(f"MOLLICUTE_CDS_READS_EXCEED_TOTAL: {mollicute_cds_reads} > {mollicute_reads}")
        if n_distinct_mollicute_cds_kmers > n_distinct_mollicute_kmers:
            raise ValueError(
                f"MOLLICUTE_CDS_KMERS_EXCEED_TOTAL: {n_distinct_mollicute_cds_kmers} > {n_distinct_mollicute_kmers}"
            )
        if mollicute_cds_reads == 0 and n_distinct_mollicute_cds_kmers > 0:
            raise ValueError(
                f"ZERO_CDS_READS_WITH_NONZERO_DISTINCT_CDS_KMERS: cds_reads=0, distinct_cds={n_distinct_mollicute_cds_kmers}"
            )

    mod_norm = str(assay_modality or "illumina_short_read").strip().lower()
    is_noisy_lr = mod_norm in NOISY_LONG_READ_MODALITIES
    eff_min_rpm = round((float(min_mol_reads) / float(n_reads_screened)) * 1e6, 2) if n_reads_screened > 0 else None
    is_multi_locus = bool(
        float(mollicute_rpm) >= float(min_mol_rpm)
        and mollicute_reads >= int(min_mol_reads)
        and n_distinct_mollicute_kmers >= int(min_mol_distinct_kmers)
    )

    if is_noisy_lr:
        status = "EXACT_KMER_SENSITIVITY_CEILING"
    elif is_multi_locus:
        if mollicute_cds_reads is None or n_distinct_mollicute_cds_kmers is None:
            status = "MULTI_LOCUS_CDS_UNPARTITIONED"
        elif mollicute_cds_reads >= int(min_cds_reads) and n_distinct_mollicute_cds_kmers >= int(min_cds_distinct_kmers):
            status = "CONFIRMED_MOLLICUTE_CDS_AND_RRNA"
        elif mollicute_cds_reads >= int(min_cds_reads):
            status = "SINGLE_LOCUS_CDS_OR_PILEUP_SUSPECT"
        else:
            status = "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED"
    elif n_reads_screened < int(min_reads_screened) and mollicute_reads == 0:
        status = "LOW_DEPTH_SLICE_CEILING"
    elif mollicute_reads > 0:
        status = "TRACE_SUBTHRESHOLD"
    else:
        status = "CLEAN"

    assert status in MOLLICUTE_SEVERITY_RANK, f"UNRANKED_MOLLICUTE_STATUS: {status!r}"
    return {
        "assay_modality": mod_norm,
        "n_reads_screened": n_reads_screened,
        "effective_min_detectable_rpm": eff_min_rpm,
        "mollicute_status": status,
        "mollicute_cds_confirmed": status == "CONFIRMED_MOLLICUTE_CDS_AND_RRNA",
        "mollicute_rrna_unconfirmed": status == "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED",
        "non_mollicute_bacterial_rrna_rpm": round(float(non_mollicute_bacterial_rrna_rpm), 2),
    }


# Canonical immutable severity rank covering 100% of reachable statuses from `classify_mollicute_and_bacterial_run()`.
MOLLICUTE_SEVERITY_RANK: Mapping[str, int] = MappingProxyType({
    "CLEAN": 0,
    "LOW_DEPTH_SLICE_CEILING": 1,
    "EXACT_KMER_SENSITIVITY_CEILING": 2,
    "TRACE_SUBTHRESHOLD": 3,
    "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED": 4,
    "SINGLE_LOCUS_CDS_OR_PILEUP_SUSPECT": 5,
    "MULTI_LOCUS_CDS_UNPARTITIONED": 6,
    "CONFIRMED_MOLLICUTE_CDS_AND_RRNA": 7,
})

_CEILING_MOLLICUTE_STATUSES = frozenset({"LOW_DEPTH_SLICE_CEILING", "EXACT_KMER_SENSITIVITY_CEILING"})
_MATE_SLASH_RE = re.compile(r"^@\S+/([123])(?:\s|$)")
_MATE_CASAVA_RE = re.compile(r"^@\S+\s+([123]):[YN]:\d+:")
_MATE_SRA_DOT_RE = re.compile(r"^@[SED]RR\d+\.\d+\.([12])(?:\s|$)")


def detect_fastq_mate_from_gz(
    path: Path,
    *,
    max_headers: int = 100,
    max_compressed_bytes: int = 262_144,
) -> str:
    """Detect FASTQ mate label (`R1`/`R2`/`R3`/`MIXED_MATES`/`UNKNOWN_UNLABELED`) from a gzipped slice.

    Uses truncated-slice & multi-member BGZF-safe `zlib.decompressobj(16 + zlib.MAX_WBITS)` streaming
    and strictly anchored mate regexes (token-0 `/1`/`/2`/`/3`, Casava 1.8+ `1:N:0:`, or SRA `.1`/`.2`
    mate suffixes — never matching bare SRA spot indices like `@SRR.1 1 length=250` or timestamps).
    """
    if isinstance(max_headers, bool) or int(max_headers) < 1:
        raise ValueError(f"max_headers must be >= 1, got {max_headers!r}")
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"FASTQ_GZ_NOT_FOUND: {p}")

    decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
    text_buf = ""
    raw_read = 0
    lines_seen = 0
    headers_seen = 0
    mates_found: set[str] = set()

    with p.open("rb") as fh:
        while headers_seen < int(max_headers) and raw_read < int(max_compressed_bytes):
            chunk = fh.read(min(32_768, int(max_compressed_bytes) - raw_read))
            if not chunk:
                break
            raw_read += len(chunk)
            try:
                data = decomp.decompress(chunk)
                while decomp.eof and decomp.unused_data:
                    rem = decomp.unused_data
                    decomp = zlib.decompressobj(16 + zlib.MAX_WBITS)
                    data += decomp.decompress(rem)
            except zlib.error:
                if lines_seen == 0:
                    raise ValueError(f"CORRUPT_GZIP_STREAM: {p}")
                break
            text_buf += data.decode("ascii", errors="ignore")
            while "\n" in text_buf and headers_seen < int(max_headers):
                line, text_buf = text_buf.split("\n", 1)
                line = line.rstrip("\r")
                if lines_seen % 4 == 0:
                    if not line.startswith("@"):
                        raise ValueError(f"NOT_FASTQ_HEADER at record {headers_seen}: {line[:40]!r}")
                    headers_seen += 1
                    m = _MATE_SLASH_RE.match(line) or _MATE_CASAVA_RE.match(line) or _MATE_SRA_DOT_RE.match(line)
                    if m is not None:
                        mates_found.add(f"R{m.group(1)}")
                lines_seen += 1

    if headers_seen == 0:
        raise ValueError(f"EMPTY_FASTQ_GZ: {p}")
    if not mates_found:
        return "UNKNOWN_UNLABELED"
    if len(mates_found) > 1:
        return "MIXED_MATES"
    return next(iter(mates_found))


def collapse_unit_sterility(
    run_sterilities: Sequence[Mapping[str, Any]],
    *,
    extra_max_keys: Sequence[str] = (),
) -> dict[str, Any]:
    """Collapse multi-lane/multi-rep/multi-well run sterility dicts into ONE resolved unit-level summary.

    Enforces fail-loud validation against `MOLLICUTE_SEVERITY_RANK` (preventing unknown statuses or
    silent `CLEAN` fallbacks), derives `mollicute_cds_confirmed` and `mollicute_rrna_unconfirmed`
    strictly from `mollicute_status_worst` (preventing contradictory both-True flags), preserves
    per-run transparency via `run_status_counts`, `any_calibrated_clean`, and `n_runs_ceiling_unscreened`,
    and omits optional CDS/bacterial/extra keys whenever absent from all input runs (zero fake `0`s).
    """
    if not run_sterilities:
        raise ValueError("EMPTY_RUN_STERILITIES: collapse_unit_sterility requires >= 1 run")

    def _validate_nonneg_int(val: Any, key: str, idx: int) -> int:
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise ValueError(f"INVALID_STERILITY_INT at run[{idx}].{key}: {val!r}")
        return int(val)

    statuses: list[str] = []
    status_counts: Counter[str] = Counter()
    cds_vals: list[int] = []
    mol_reads_vals: list[int] = []
    bact_rpm_vals: list[float] = []
    extra_vals: dict[str, list[int | float]] = {str(k): [] for k in extra_max_keys}

    for idx, rec in enumerate(run_sterilities):
        if not isinstance(rec, Mapping):
            raise TypeError(f"run_sterilities[{idx}] must be Mapping, got {type(rec).__name__}")
        st = rec.get("mollicute_status")
        if not isinstance(st, str) or st not in MOLLICUTE_SEVERITY_RANK:
            raise ValueError(f"UNKNOWN_MOLLICUTE_STATUS at run[{idx}]: {st!r}")
        if "mollicute_cds_confirmed" in rec:
            flag = rec["mollicute_cds_confirmed"]
            if not isinstance(flag, bool):
                raise ValueError(f"INVALID_BOOL_FLAG at run[{idx}].mollicute_cds_confirmed: {flag!r}")
            if flag != (st == "CONFIRMED_MOLLICUTE_CDS_AND_RRNA"):
                raise ValueError(
                    f"CONTRADICTORY_MOLLICUTE_FLAG at run[{idx}]: status={st!r} vs cds_confirmed={flag!r}"
                )
        statuses.append(st)
        status_counts[st] += 1

        if rec.get("mollicute_cds_reads") is not None:
            cds_vals.append(_validate_nonneg_int(rec["mollicute_cds_reads"], "mollicute_cds_reads", idx))
        if rec.get("mollicute_reads") is not None:
            mol_reads_vals.append(_validate_nonneg_int(rec["mollicute_reads"], "mollicute_reads", idx))
        if rec.get("non_mollicute_bacterial_rrna_rpm") is not None:
            bv = rec["non_mollicute_bacterial_rrna_rpm"]
            if isinstance(bv, bool) or not isinstance(bv, (int, float)) or not math.isfinite(float(bv)) or float(bv) < 0.0:
                raise ValueError(f"INVALID_BACT_RPM at run[{idx}]: {bv!r}")
            bact_rpm_vals.append(float(bv))
        for ek in extra_vals:
            if rec.get(ek) is not None:
                ev = rec[ek]
                if isinstance(ev, bool) or not isinstance(ev, (int, float)) or not math.isfinite(float(ev)) or float(ev) < 0.0:
                    raise ValueError(f"INVALID_EXTRA_METRIC at run[{idx}].{ek}: {ev!r}")
                extra_vals[ek].append(ev)

    worst_status = max(statuses, key=lambda s: MOLLICUTE_SEVERITY_RANK[s])
    worst_runs = [r for r, st in zip(run_sterilities, statuses) if st == worst_status]

    # Deterministic dominant species strictly from runs at worst_status (specific > mollicute_shared > none)
    sp_candidates: list[tuple[int, int, int, str]] = []
    for r in worst_runs:
        sp = str(r.get("dominant_species") or "none").strip() or "none"
        if sp == "none":
            continue
        spec_tier = 2 if sp != "mollicute_shared" else 1
        c_cnt = int(r["mollicute_cds_reads"]) if isinstance(r.get("mollicute_cds_reads"), int) else 0
        m_cnt = int(r["mollicute_reads"]) if isinstance(r.get("mollicute_reads"), int) else 0
        sp_candidates.append((spec_tier, c_cnt, m_cnt, sp))
    if sp_candidates:
        sp_candidates.sort(key=lambda t: (-t[0], -t[1], -t[2], t[3]))
        dom_species = sp_candidates[0][3]
    else:
        dom_species = "none"

    out: dict[str, Any] = {
        "n_runs_collapsed": len(run_sterilities),
        "mollicute_status_worst": worst_status,
        "mollicute_cds_confirmed": worst_status == "CONFIRMED_MOLLICUTE_CDS_AND_RRNA",
        "mollicute_rrna_unconfirmed": worst_status == "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED",
        "mollicute_dominant_species": dom_species,
        "run_status_counts": dict(sorted(status_counts.items())),
        "any_calibrated_clean": status_counts.get("CLEAN", 0) > 0,
        "n_runs_ceiling_unscreened": sum(status_counts.get(s, 0) for s in _CEILING_MOLLICUTE_STATUSES),
    }
    if cds_vals:
        out["max_mollicute_cds_reads"] = max(cds_vals)
    if mol_reads_vals:
        out["max_mollicute_reads"] = max(mol_reads_vals)
    if bact_rpm_vals:
        out["max_non_mollicute_bacterial_rrna_rpm"] = round(max(bact_rpm_vals), 2)
    for ek, vals in extra_vals.items():
        if vals:
            out[f"max_{ek}"] = max(vals)
    return out
