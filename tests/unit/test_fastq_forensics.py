"""Offline pure-stdlib unit tests for ENA public_apis helpers and carbon_als.fastq_forensics.

Biosecurity invariant: zero raw >=15-nt [ACGTU] nucleotide literals appear in this source file;
all synthetic reads and reference genomes are generated programmatically from seeded RNGs.
"""
from __future__ import annotations

import gzip
import random
import tempfile
import unittest
from pathlib import Path

import carbon_als
from carbon_als import fastq_forensics as ff
from carbon_als import public_apis as pa


def _rand_dna(rng: random.Random, length: int) -> str:
    return "".join(rng.choice("ACGT") for _ in range(length))


def _write_fastq_gz(fp: Path, reads: list[str]) -> None:
    with gzip.open(fp, "wt", encoding="utf-8", newline="\n") as fh:
        for i, seq in enumerate(reads):
            fh.write(f"@r{i}\n{seq}\n+\n{'I' * len(seq)}\n")


class TestEnaApiHelpers(unittest.TestCase):
    def test_query_ena_runs_offline_and_injection(self) -> None:
        sample = [{"run_accession": "SRR1", "library_strategy": "RNA-Seq", "library_source": "TRANSCRIPTOMIC"}]
        self.assertEqual(pa.query_ena_runs("PRJNA1", payload=sample), sample)
        called_urls: list[str] = []

        def _fake_get(url: str) -> str:
            called_urls.append(url)
            return '[{"run_accession": "SRR2", "library_strategy": "RNA-Seq"}]'

        res = pa.query_ena_runs("PRJNA2", _http_get_text=_fake_get)
        self.assertEqual(res[0]["run_accession"], "SRR2")
        self.assertTrue(called_urls[0].startswith("https://www.ebi.ac.uk/ena/portal/api/filereport?"))
        self.assertIn("library_selection", called_urls[0])
        with self.assertRaises(ValueError):
            pa.query_ena_runs("PRJNA3")

    def test_filter_ena_rnaseq_runs_blocks_atac_eclip_sc_and_spares_ripk1(self) -> None:
        runs = [
            {
                "run_accession": "SRR_GOOD_BULK",
                "library_strategy": "RNA-Seq",
                "library_source": "TRANSCRIPTOMIC",
                "library_selection": "cDNA",
                "experiment_title": "Human RIPK1 transcript profiling bulk RNA-Seq",
            },
            {
                "run_accession": "SRR_ATAC",
                "library_strategy": "ATAC-seq",
                "library_source": "GENOMIC",
                "library_selection": "other",
                "experiment_title": "Cortical neurons CHMP2B mutant",
            },
            {
                "run_accession": "SRR_ECLIP",
                "library_strategy": "RNA-Seq",
                "library_source": "TRANSCRIPTOMIC",
                "library_selection": "cDNA",
                "experiment_title": "Crosslinked iPSC CHMP7 eCLIP input",
            },
            {
                "run_accession": "SRR_SC",
                "library_strategy": "RNA-Seq",
                "library_source": "TRANSCRIPTOMIC SINGLE CELL",
                "library_selection": "cDNA",
                "experiment_title": "10x snRNA-seq cortex",
            },
            {
                "run_accession": "SRR_CHIP_SEL",
                "library_strategy": "RNA-Seq",
                "library_source": "TRANSCRIPTOMIC",
                "library_selection": "ChIP",
                "experiment_title": "Mislabeled ChIP library",
            },
        ]
        kept, excl = pa.filter_ena_rnaseq_runs(runs)
        self.assertEqual([r["run_accession"] for r in kept], ["SRR_GOOD_BULK"])
        excl_map = {e["run_accession"]: e["reasons"] for e in excl}
        self.assertIn("SRR_ATAC", excl_map)
        self.assertIn("SRR_ECLIP", excl_map)
        self.assertIn("SRR_SC", excl_map)
        self.assertIn("SRR_CHIP_SEL", excl_map)

        kept_sc, _ = pa.filter_ena_rnaseq_runs(runs, allow_single_cell=True)
        self.assertEqual([r["run_accession"] for r in kept_sc], ["SRR_GOOD_BULK", "SRR_SC"])

    def test_pick_ena_fastq_url_3file_trap_10x_mate2_and_empty(self) -> None:
        three_file = (
            "ftp.sra.ebi.ac.uk/vol1/fastq/ERR1/ERR1.fastq.gz;"
            "ftp.sra.ebi.ac.uk/vol1/fastq/ERR1/ERR1_1.fastq.gz;"
            "ftp.sra.ebi.ac.uk/vol1/fastq/ERR1/ERR1_2.fastq.gz"
        )
        r1 = pa.pick_ena_fastq_url(three_file, "PAIRED", read_mate=1, fastq_bytes="215000;500000000;501000000")
        self.assertEqual(r1["status"], "MATCHED_PAIRED_R1")
        self.assertTrue(str(r1["url"]).startswith("https://"))
        self.assertTrue(str(r1["url"]).endswith("ERR1_1.fastq.gz"))
        self.assertEqual(r1["bytes"], 500000000)

        r2 = pa.pick_ena_fastq_url(three_file, "PAIRED", read_mate=2, fastq_bytes="215000;500000000;501000000")
        self.assertEqual(r2["status"], "MATCHED_PAIRED_R2")
        self.assertTrue(str(r2["url"]).endswith("ERR1_2.fastq.gz"))
        self.assertEqual(r2["bytes"], 501000000)

        miss = pa.pick_ena_fastq_url("", "PAIRED")
        self.assertEqual(miss["status"], "MISSING_FASTQ_FTP")
        self.assertIsNone(miss["url"])
        with self.assertRaises(ValueError):
            pa.pick_ena_fastq_url("", "PAIRED", raise_on_missing=True)

        orphan_only = pa.pick_ena_fastq_url("ftp.sra.ebi.ac.uk/ERR1.fastq.gz", "PAIRED")
        self.assertEqual(orphan_only["status"], "PAIRED_MISSING_R1")
        self.assertIsNone(orphan_only["url"])

        se = pa.pick_ena_fastq_url("ftp.sra.ebi.ac.uk/SRR1.fastq.gz", "SINGLE", fastq_bytes="900000")
        self.assertEqual(se["status"], "MATCHED_SINGLE")
        self.assertEqual(se["url"], "https://ftp.sra.ebi.ac.uk/SRR1.fastq.gz")


class TestFastqForensics(unittest.TestCase):
    def test_lazy_export_in_carbon_als_init(self) -> None:
        self.assertIn("fastq_forensics", carbon_als.__all__)
        self.assertIs(carbon_als.fastq_forensics, ff)

    def test_hygiene_dimer_vs_readthrough_polyg_sort_and_tdp43_resistant_markers(self) -> None:
        rng = random.Random(42)
        chrom_idx: dict[str, tuple[str, str]] = {}
        chrom_reads: list[str] = []
        # 22 distinct autosomes + chrX (female line: 0 chrY -> must NOT false-fail!)
        chroms = [f"chr{i}" for i in range(1, 23)] + ["chrX"]
        for ci, ch in enumerate(chroms):
            tx = _rand_dna(rng, 220)
            for p in range(0, len(tx) - 15):
                chrom_idx[tx[p : p + 16]] = (f"GENE_{ci}", ch)
            for _ in range(30):
                # Prepend 8-bp random UMI at 5' end to verify mid-read probe immunity!
                chrom_reads.append(_rand_dna(rng, 8) + tx[40:132])

        # Add TDP-43-resistant pan-neuronal markers (SNAP25, SYT1, TUBB3) with ZERO STMN2!
        marker_idx: dict[str, str] = {}
        for g in ("SNAP25", "SYT1", "TUBB3"):
            mtx = _rand_dna(rng, 160)
            for p in range(0, len(mtx) - 15):
                marker_idx[mtx[p : p + 16]] = g
            chrom_reads.append(mtx[20:120])

        with tempfile.TemporaryDirectory() as td:
            # 1. Clean unsorted female neuronal TDP-43 KD (0 STMN2, 30% 3' read-through adapter at pos >= 55)
            clean_reads = list(chrom_reads)
            truseq = ff.PLATFORM_ADAPTER_PREFIXES["truseq"]
            for _ in range(250):
                clean_reads.append(_rand_dna(rng, 60) + truseq + _rand_dna(rng, 27))
            fp_clean = Path(td) / "clean.fastq.gz"
            _write_fastq_gz(fp_clean, clean_reads)
            hyg_c = ff.audit_fastq_slice_hygiene(
                fp_clean,
                chrom_kmer_index=chrom_idx,
                marker_kmer_index=marker_idx,
                compartment="neuron",
            )
            self.assertEqual(hyg_c["read_len_mean"], 100.0)
            self.assertFalse(hyg_c["adapter_dimer_failed"])
            self.assertGreater(hyg_c["adapter_readthrough_frac"], 0.20)
            self.assertFalse(hyg_c["coordinate_sorted_suspect"])
            self.assertTrue(hyg_c["compartment_positive_control"]["passed"])
            self.assertEqual(hyg_c["compartment_positive_control"]["n_markers_detected"], 3)

            # 2. Failed adapter-dimer + NovaSeq 3' poly-G + chr1-sorted slice
            bad_reads: list[str] = []
            chr1_tx = next(k for k, v in chrom_idx.items() if v[1] == "chr1")
            for _ in range(600):
                bad_reads.append(_rand_dna(rng, 42) + chr1_tx + _rand_dna(rng, 42))
            for _ in range(400):
                bad_reads.append(_rand_dna(rng, 5) + ff.PLATFORM_ADAPTER_PREFIXES["nextera"] + _rand_dna(rng, 83))
            for _ in range(400):
                bad_reads.append(_rand_dna(rng, 70) + ("G" * 30))
            fp_bad = Path(td) / "bad.fastq.gz"
            _write_fastq_gz(fp_bad, bad_reads)
            hyg_b = ff.audit_fastq_slice_hygiene(
                fp_bad,
                chrom_kmer_index=chrom_idx,
                marker_kmer_index=marker_idx,
                compartment="neuron",
            )
            self.assertTrue(hyg_b["adapter_dimer_failed"])
            self.assertIn("nextera", hyg_b["adapter_by_platform"])
            self.assertTrue(hyg_b["poly_g_failed"])
            self.assertTrue(hyg_b["coordinate_sorted_suspect"])
            self.assertEqual(hyg_b["top1_chrom"], "chr1")
            self.assertFalse(hyg_b["compartment_positive_control"]["passed"])

    def test_mollicute_index_subtraction_phix_isolation_and_ont_ceiling(self) -> None:
        rng = random.Random(123)
        sp_a = _rand_dna(rng, 2500)
        sp_b = _rand_dna(rng, 2500)
        phix = _rand_dna(rng, 1500)
        # Shared bacterial-homologous chrM segment injected into BOTH host chrM and sp_a -> must be subtracted!
        chrm_shared = _rand_dna(rng, 300)
        sp_a_with_chrm = sp_a + chrm_shared
        host_chrm = _rand_dna(rng, 1000) + chrm_shared + _rand_dna(rng, 1000)
        # Contig-boundary test: 2 contigs must NOT fabricate chimeric boundary k-mers
        idx, meta = ff.build_mollicute_index(
            {"mycoplasma_hyorhinis": [sp_a_with_chrm], "acholeplasma_laidlawii": [sp_b], "phix174_neg_ctrl": [phix]},
            host_subtract_sources=([host_chrm],),
        )
        self.assertGreater(meta["n_host_kmers_subtracted"], 100)
        # PhiX174 k-mer injected into sp_b would never pollute mollicute_shared
        self.assertTrue(all(v != "mollicute_shared" for k, v in idx.items() if k in phix))

        self_test = ff.run_mollicute_index_self_test(
            idx,
            {"mycoplasma_hyorhinis": [sp_a], "acholeplasma_laidlawii": [sp_b], "phix174_neg_ctrl": [phix]},
            host_decoy_seqs=[host_chrm],
        )
        self.assertTrue(self_test["controls_passed"], self_test)

        with tempfile.TemporaryDirectory() as td:
            fp_fq = Path(td) / "mix.fastq.gz"
            reads = [sp_a[100:200] for _ in range(10)] + [phix[100:200] for _ in range(5)] + [host_chrm[500:600] for _ in range(85)]
            _write_fastq_gz(fp_fq, reads)
            res = ff.scan_mollicutes(fp_fq, idx, assay_modality="illumina_short_read")
            self.assertEqual(res["mollicute_reads"], 10)
            self.assertEqual(res["phix174_reads"], 5)
            self.assertEqual(res["dominant_species"], "mycoplasma_hyorhinis")
            self.assertEqual(res["sensitivity_status"], "ILLUMINA_EXACT_KMER_CALIBRATED")

            res_ont = ff.scan_mollicutes(fp_fq, idx, assay_modality="nanopore_direct_rna")
            self.assertEqual(res_ont["sensitivity_status"], "EXACT_25MER_SENSITIVITY_CEILING")

    def test_contig_boundary_no_chimera_low_complexity_and_truncated_gzip(self) -> None:
        rng = random.Random(77)
        c1 = _rand_dna(rng, 60)
        c2 = _rand_dna(rng, 60)
        boundary_kmer = c1[-12:] + c2[:13]
        with tempfile.TemporaryDirectory() as td:
            fa_fp = Path(td) / "two_contigs.fa.gz"
            with gzip.open(fa_fp, "wt", encoding="utf-8", newline="\n") as fh:
                fh.write(f">contig1\n{c1}\n>contig2\n{c2}\n")
            recs = ff.read_fasta_records_gz(fa_fp)
            self.assertEqual(recs, [c1, c2])
            idx, _ = ff.build_mollicute_index({"mycoplasma_salivarium": fa_fp})
            self.assertNotIn(boundary_kmer, idx)
            self.assertTrue(ff.is_low_complexity_kmer("A" * 25))
            self.assertTrue(ff.is_low_complexity_kmer(("AT" * 12) + "A"))

            # Mid-stream truncated gzip must yield intact leading reads without raising
            fq_fp = Path(td) / "trunc.fastq.gz"
            reads = [_rand_dna(rng, 100) for _ in range(200)]
            _write_fastq_gz(fq_fp, reads)
            raw_gz = fq_fp.read_bytes()
            trunc_fp = Path(td) / "cut.fastq.gz"
            trunc_fp.write_bytes(raw_gz[: len(raw_gz) // 2])
            recovered = list(ff.iter_truncated_fastq_gz(trunc_fp))
            self.assertGreater(len(recovered), 10)
            self.assertEqual(recovered[0], reads[0])

    def test_wave0a_riboseq_atac_profiles_chrm_and_sex_inference(self) -> None:
        # 1. filter_ena_rnaseq_runs allow_riboseq & allow_atac opt-ins + submitted_ftp field check
        self.assertIn("submitted_ftp", pa.ENA_RNASEQ_DEFAULT_FIELDS)
        self.assertIn("submitted_format", pa.ENA_RNASEQ_DEFAULT_FIELDS)
        runs = [
            {"run_accession": "R_RIBO", "library_strategy": "OTHER", "library_source": "TRANSCRIPTOMIC", "experiment_title": "i3Neuron TDP43 KD Ribo-seq rep1"},
            {"run_accession": "R_ATAC", "library_strategy": "ATAC-seq", "library_source": "GENOMIC", "experiment_title": "CHMP2B neuron ATAC-seq"},
        ]
        k_def, _ = pa.filter_ena_rnaseq_runs(runs)
        self.assertEqual(k_def, [])
        k_ribo, _ = pa.filter_ena_rnaseq_runs(runs, allow_riboseq=True)
        self.assertEqual([r["run_accession"] for r in k_ribo], ["R_RIBO"])
        k_atac, _ = pa.filter_ena_rnaseq_runs(runs, allow_atac=True)
        self.assertEqual([r["run_accession"] for r in k_atac], ["R_ATAC"])

        # 2. riboseq_rpf profile + spinal_mn markers + chrM bioenergetics + male sex inference
        rng = random.Random(99)
        mt_mrna = _rand_dna(rng, 100)
        mt_rrna = _rand_dna(rng, 100)
        chat_tx = _rand_dna(rng, 100)
        snap_tx = _rand_dna(rng, 100)
        syt_tx = _rand_dna(rng, 100)
        y_tx = _rand_dna(rng, 100)
        chrm_idx = {mt_mrna[p : p + 16]: "mt_mrna" for p in range(0, 85)}
        chrm_idx.update({mt_rrna[p : p + 16]: "mt_rrna" for p in range(0, 85)})
        mk_idx = {chat_tx[p : p + 16]: "CHAT" for p in range(0, 85)}
        mk_idx.update({snap_tx[p : p + 16]: "SNAP25" for p in range(0, 85)})
        mk_idx.update({syt_tx[p : p + 16]: "SYT1" for p in range(0, 85)})
        sex_idx = {y_tx[p : p + 16]: "RPS4Y1" for p in range(0, 85)}

        ribo_3p = ff.PLATFORM_ADAPTER_PREFIXES["riboseq_3p"]
        with tempfile.TemporaryDirectory() as td:
            fp_r = Path(td) / "ribo.fastq.gz"
            reads = (
                [_rand_dna(rng, 29) + ribo_3p for _ in range(30)]
                + [mt_mrna[20:50] for _ in range(12)]
                + [mt_rrna[20:50] for _ in range(4)]
                + [chat_tx[20:50], snap_tx[20:50], syt_tx[20:50]]
                + [y_tx[20:50] for _ in range(6)]
            )
            _write_fastq_gz(fp_r, reads)
            hyg = ff.audit_fastq_slice_hygiene(
                fp_r,
                marker_kmer_index=mk_idx,
                chrm_kmer_index=chrm_idx,
                sex_kmer_index=sex_idx,
                assay_profile="riboseq_rpf",
                compartment="spinal_mn",
            )
            self.assertEqual(hyg["assay_profile"], "riboseq_rpf")
            self.assertFalse(hyg["short_for_split_scanner"])
            self.assertFalse(hyg["adapter_dimer_failed"])
            self.assertGreater(hyg["adapter_readthrough_frac"], 0.40)
            self.assertTrue(hyg["compartment_positive_control"]["passed"])
            self.assertIn("CHAT", hyg["compartment_positive_control"]["spinal_mn_markers_detected"])
            self.assertEqual(hyg["chrm_bioenergetics"]["mt_mrna_to_rrna_ratio"], 3.0)
            self.assertEqual(hyg["sex_inference"]["inferred_sex"], "MALE")


if __name__ == "__main__":
    unittest.main()
