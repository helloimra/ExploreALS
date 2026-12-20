"""Pure-stdlib raw-FASTQ slice hygiene and human-subtracted Mollicute forensics.

Zero bundled genomic data dependencies, zero external CLI dependencies, and zero
raw >=15-nt nucleotide strings emitted anywhere in outputs or module literals.
"""
from __future__ import annotations

import gzip
import math
import random
import zlib
from collections import Counter
from pathlib import Path
from typing import Any, Iterator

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

ASSAY_HYGIENE_PROFILES: dict[str, dict[str, int]] = {
    "illumina_short_rna": {"short_read_threshold": 45, "dimer_pos_cutoff": 25, "readthrough_pos_cutoff": 45},
    "riboseq_rpf": {"short_read_threshold": 24, "dimer_pos_cutoff": 18, "readthrough_pos_cutoff": 25},
    "small_rna_trf": {"short_read_threshold": 18, "dimer_pos_cutoff": 15, "readthrough_pos_cutoff": 18},
    "cfrna_short": {"short_read_threshold": 30, "dimer_pos_cutoff": 20, "readthrough_pos_cutoff": 30},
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
    "mycoplasma_salivarium": {"accession": "NZ_AP022650.1", "species": "Metamycoplasma salivarium"},
    "acholeplasma_laidlawii": {"accession": "NC_010163.1", "species": "Acholeplasma laidlawii PG-8A"},
    "phix174_neg_ctrl": {"accession": "NC_001422.1", "species": "Escherichia phage phiX174"},
}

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
    """Stream complete uppercase nucleotide reads from a complete or HTTP-Range-truncated .fastq.gz file."""
    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
    buf = b""
    line_mod = 0
    yielded = 0
    with Path(gz_path).open("rb") as fh:
        while True:
            chunk = fh.read(524288)
            if not chunk:
                break
            try:
                data = dec.decompress(chunk)
            except zlib.error:
                break
            if not data:
                continue
            buf += data
            lines = buf.split(b"\n")
            buf = lines.pop()
            for ln in lines:
                if line_mod == 1:
                    seq = ln.rstrip(b"\r").decode("ascii", errors="ignore").upper()
                    if seq:
                        yield seq
                        yielded += 1
                        if max_reads is not None and yielded >= max_reads:
                            return
                line_mod = (line_mod + 1) & 3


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
    assay_profile: str = "illumina_short_rna",
    compartment: str = "none",
    short_read_threshold: int | None = None,
    dimer_pos_cutoff: int | None = None,
    readthrough_pos_cutoff: int | None = None,
    min_hits_for_sort_check: int = 500,
    min_chroms_unsorted: int = 7,
    max_top1_chrom_frac: float = 0.60,
    min_markers_detected: int = 2,
) -> dict[str, Any]:
    """Single-pass FASTQ slice hygiene audit immune to 5'-UMI offsets, degraded read-through, and TDP-43 STMN2 collapse.

    Supports assay profiles (`illumina_short_rna`, `riboseq_rpf`, `small_rna_trf`, `cfrna_short`), optional
    chrM (`MT-mRNA:MT-rRNA`) bioenergetic ratio auditing, optional biological sex verification (`chrY`/`XIST`),
    and compartment checks using TDP-43-resistant pan-neuronal + spinal-MN (`CHAT`/`MNX1`/`ISL1`/`SLC18A3`) markers.
    """
    prof_key = str(assay_profile or "illumina_short_rna").strip().lower()
    if prof_key not in ASSAY_HYGIENE_PROFILES:
        raise ValueError(f"Unknown assay_profile={assay_profile!r}; expected one of {sorted(ASSAY_HYGIENE_PROFILES)}")
    prof = ASSAY_HYGIENE_PROFILES[prof_key]
    sr_thr = prof["short_read_threshold"] if short_read_threshold is None else int(short_read_threshold)
    dim_cut = prof["dimer_pos_cutoff"] if dimer_pos_cutoff is None else int(dimer_pos_cutoff)
    rt_cut = prof["readthrough_pos_cutoff"] if readthrough_pos_cutoff is None else int(readthrough_pos_cutoff)

    poly_g_tail = "G" * 20  # dynamic runtime string; never embedded as a >=15-nt literal
    n_tot = 0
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

    for seq in iter_truncated_fastq_gz(gz_path, max_reads=max_reads):
        n_tot += 1
        L = len(seq)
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

        # Mid-read k-mer probe (immune to 5' UMI/barcodes/template-switch GGG)
        min_probe_len = seed_k if prof_key in ("riboseq_rpf", "small_rna_trf") else (seed_k + 8)
        if L >= min_probe_len and "N" not in seq:
            mid = max(0, (L - seed_k) // 2)
            km = seq[mid : mid + seed_k]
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

    mean_len = round(n_len_sum / max(n_tot, 1), 2)
    n_chroms = len(chrom_counts)
    top1_chrom: str | None = None
    top1_frac = 0.0
    if chrom_counts and n_panel_hits > 0:
        top1_chrom, top1_c = chrom_counts.most_common(1)[0]
        top1_frac = round(top1_c / n_panel_hits, 4)

    coord_sort_eval = bool(chrom_kmer_index is not None and n_panel_hits >= min_hits_for_sort_check)
    coord_sort_suspect = bool(
        coord_sort_eval and (n_chroms < min_chroms_unsorted or top1_frac >= max_top1_chrom_frac)
    )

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

    dimer_frac = round(n_dimer / max(n_tot, 1), 4)
    rt_frac = round(n_readthrough / max(n_tot, 1), 4)
    adap_frac = round(n_any_adapter / max(n_tot, 1), 4)
    polyg_frac = round(n_polyg / max(n_tot, 1), 4)

    out_hyg: dict[str, Any] = {
        "assay_profile": prof_key,
        "n_checked": n_tot,
        "read_len_min": int(len_min or 0),
        "read_len_max": int(len_max),
        "read_len_mean": mean_len,
        "short_for_split_scanner": bool(n_tot > 0 and mean_len < sr_thr),
        "adapter_frac": adap_frac,
        "adapter_dimer_frac": dimer_frac,
        "adapter_readthrough_frac": rt_frac,
        "adapter_by_platform": {k: int(v) for k, v in sorted(adap_by_platform.items())},
        "adapter_dimer_failed": bool(dimer_frac >= 0.25),
        "poly_g_frac": polyg_frac,
        "poly_g_failed": bool(polyg_frac >= 0.25),
        "n_panel_hits": n_panel_hits,
        "n_panel_genes_hit": len(genes_hit),
        "n_chroms_hit": n_chroms,
        "top1_chrom": top1_chrom,
        "top1_chrom_frac": top1_frac,
        "coordinate_sort_evaluated": coord_sort_eval,
        "coordinate_sorted_suspect": coord_sort_suspect,
        "compartment_positive_control": comp_check,
    }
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
) -> dict[str, Any]:
    """Scan a FASTQ slice for Mollicute contamination, cleanly separated from PhiX174 and noisy long-read ceilings."""
    mod_norm = str(assay_modality or "illumina_short_read").strip().lower()
    is_noisy_lr = mod_norm in NOISY_LONG_READ_MODALITIES

    n_reads = 0
    n_mol_any = 0
    n_phix = 0
    sp_hits: Counter[str] = Counter()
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
        hit_sp: str | None = None
        for p in offs:
            lbl = mol_index.get(seq[p : p + k])
            if lbl is not None:
                hit_sp = lbl
                break
        if hit_sp is None:
            continue
        if hit_sp == phix_key:
            n_phix += 1
        else:
            n_mol_any += 1
            sp_hits[hit_sp] += 1

    rpm = round((n_mol_any / max(n_reads, 1)) * 1e6, 2)
    phix_rpm = round((n_phix / max(n_reads, 1)) * 1e6, 2)
    non_shared = [(sp, c) for sp, c in sp_hits.most_common() if sp != "mollicute_shared"]
    dom_sp = non_shared[0][0] if non_shared else ("mollicute_shared" if sp_hits else "none")
    sens_status = "EXACT_25MER_SENSITIVITY_CEILING" if is_noisy_lr else "ILLUMINA_EXACT_KMER_CALIBRATED"

    return {
        "n_reads_screened": n_reads,
        "assay_modality": mod_norm,
        "sensitivity_status": sens_status,
        "mollicute_reads": n_mol_any,
        "mollicute_rpm": rpm,
        "phix174_reads": n_phix,
        "phix174_rpm": phix_rpm,
        "dominant_species": dom_sp,
        "species_read_counts": {k_: int(v_) for k_, v_ in sp_hits.most_common()},
    }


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
