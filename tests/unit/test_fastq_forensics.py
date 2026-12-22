"""Offline pure-stdlib unit tests for ENA public_apis helpers and carbon_als.fastq_forensics.

Biosecurity invariant: zero raw >=15-nt [ACGTU] nucleotide literals appear in this source file;
all synthetic reads and reference genomes are generated programmatically from seeded RNGs.
"""
from __future__ import annotations

import gzip
import json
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
            # 10 identical reads from 1 single locus -> low distinct k-mer breadth!
            self.assertEqual(res["n_distinct_mollicute_kmers"], 1)
            self.assertEqual(res["mollicute_breadth_status"], "SINGLE_LOCUS_OR_TRNA_HOMOLOGY_SUSPECT")

            # 15 distinct non-overlapping loci -> MULTI_LOCUS_CONFIRMED!
            fp_multi = Path(td) / "multi.fastq.gz"
            multi_reads = [sp_a[i * 120 : i * 120 + 100] for i in range(15)]
            _write_fastq_gz(fp_multi, multi_reads)
            res_multi = ff.scan_mollicutes(fp_multi, idx, assay_modality="illumina_short_read")
            self.assertGreaterEqual(res_multi["n_distinct_mollicute_kmers"], 10)
            self.assertEqual(res_multi["mollicute_breadth_status"], "MULTI_LOCUS_CONFIRMED")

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

            # Mid-stream truncated gzip must yield intact leading reads without raising or emitting half-reads
            fq_fp = Path(td) / "trunc.fastq.gz"
            reads = [_rand_dna(rng, 100) for _ in range(200)]
            _write_fastq_gz(fq_fp, reads)
            raw_gz = fq_fp.read_bytes()
            trunc_fp = Path(td) / "cut.fastq.gz"
            trunc_fp.write_bytes(raw_gz[: len(raw_gz) // 2])
            recovered = list(ff.iter_truncated_fastq_gz(trunc_fp))
            self.assertGreater(len(recovered), 10)
            self.assertEqual(recovered[0], reads[0])
            self.assertTrue(all(len(r) == 100 for r in recovered), "Truncated stream must never yield partial reads")

    def test_bgzf_multimember_fastq_gz_and_truncated_final_member(self) -> None:
        rng = random.Random(2026)
        b1 = [_rand_dna(rng, 80) for _ in range(25)]
        b2 = [_rand_dna(rng, 80) for _ in range(30)]
        b3 = [_rand_dna(rng, 80) for _ in range(20)]
        with tempfile.TemporaryDirectory() as td:
            parts: list[bytes] = []
            for idx_b, grp in enumerate((b1, b2, b3)):
                p_i = Path(td) / f"m{idx_b}.fastq.gz"
                _write_fastq_gz(p_i, grp)
                parts.append(p_i.read_bytes())
            # Append an empty trailing gzip member (emulating BGZF 28-byte EOF block)
            eof_gz = gzip.compress(b"")
            bgzf_fp = Path(td) / "multi_member.fastq.gz"
            bgzf_fp.write_bytes(b"".join(parts) + eof_gz)
            got_all = list(ff.iter_truncated_fastq_gz(bgzf_fp))
            self.assertEqual(got_all, b1 + b2 + b3)

            # Truncated mid-3rd-member must still recover 100% of b1+b2 + intact leading reads from b3
            trunc_bgzf = Path(td) / "multi_member_trunc.fastq.gz"
            trunc_bgzf.write_bytes(parts[0] + parts[1] + parts[2][: len(parts[2]) // 2])
            got_trunc = list(ff.iter_truncated_fastq_gz(trunc_bgzf))
            self.assertGreater(len(got_trunc), len(b1) + len(b2))
            self.assertEqual(got_trunc[: len(b1) + len(b2)], b1 + b2)
            self.assertTrue(all(len(r) == 80 for r in got_trunc))

    def test_refseq_headers_disjoint_windows_kmer_router_and_benchmark(self) -> None:
        rng = random.Random(31415)
        with tempfile.TemporaryDirectory() as td:
            # 1. read_fasta_with_headers_gz + verify_refseq_fasta_headers
            fa_fp = Path(td) / "ref.fa.gz"
            s1, s2 = _rand_dna(rng, 90), _rand_dna(rng, 90)
            with gzip.open(fa_fp, "wt", encoding="utf-8", newline="\n") as fh:
                fh.write(f">NC_014448.1 Mesomycoplasma hyorhinis HUB-1\n{s1}\n>NC_001422.1 Escherichia phage phiX174\n{s2}\n")
            recs_h = ff.read_fasta_with_headers_gz(fa_fp)
            self.assertEqual(len(recs_h), 2)
            self.assertIn("NC_014448.1", recs_h[0][0])
            ok_v = ff.verify_refseq_fasta_headers(recs_h, ["NC_014448.1", "NC_001422.1"], match_mode="every_record_recognized")
            self.assertTrue(ok_v["passed"])
            # Prefix collision guard: NC_014448 must NOT match NC_0144480.1
            with self.assertRaises(ValueError):
                ff.verify_refseq_fasta_headers([("NC_0144480.1 Takifugu rubripes", s1)], ["NC_014448"], match_mode="all_expected_present")
            # Wrong-organism contaminant rejected by every_record_recognized
            with self.assertRaises(ValueError):
                ff.verify_refseq_fasta_headers(
                    recs_h + [("NC_042285.1 Takifugu rubripes chr1", s1)],
                    ["NC_014448.1", "NC_001422.1"],
                    match_mode="every_record_recognized",
                )

            # 2. assert_disjoint_genomic_windows (1-based vs 0-based, chr norm, strand_aware, min_gap_bp)
            ok_w = ff.assert_disjoint_genomic_windows(
                [("w1", "chr1", 100, 200, "+"), ("w2", "1", 201, 300, "+")],
                coord_system="1based_closed",
                min_gap_bp=0,
            )
            self.assertTrue(ok_w["disjoint_verified"])
            with self.assertRaises(ValueError):
                ff.assert_disjoint_genomic_windows(
                    [("w1", "chr1", 100, 200, "+"), ("w2", "1", 200, 300, "+")],
                    coord_system="1based_closed",
                )
            # Same coordinates on opposite strands pass ONLY when strand_aware=True
            self.assertTrue(
                ff.assert_disjoint_genomic_windows(
                    [("w1", "chr1", 100, 200, "+"), ("w2", "chr1", 100, 200, "-")],
                    coord_system="0based_half_open",
                    strand_aware=True,
                )["disjoint_verified"]
            )
            with self.assertRaises(ValueError):
                ff.assert_disjoint_genomic_windows(
                    [("w1", "chr1", 100, 200), ("w2", "chr1", 205, 300)],
                    coord_system="0based_half_open",
                    min_gap_bp=10,
                )

            # 3. MultiTargetKmerRouter (multi-target collision, strand telemetry, noisy ceiling, biosecure leak)
            shared_core = _rand_dna(rng, 40)
            seq_a = _rand_dna(rng, 30) + shared_core + _rand_dna(rng, 30)
            seq_b = _rand_dna(rng, 30) + shared_core + _rand_dna(rng, 30)
            neg_clean = _rand_dna(rng, 120)
            router = ff.MultiTargetKmerRouter(k=13, scan_stride=12)
            self.assertEqual(router.pigeonhole_min_exact_span, 24)
            with self.assertRaises(ValueError):
                router.add_target("m_short", "g0", _rand_dna(rng, 20), strict_pigeonhole=True)
            router.add_target("mod1", "GENE_A", seq_a, strict_pigeonhole=True)
            router.add_target("mod2", "GENE_B", seq_b, strict_pigeonhole=True)

            # Shared core routes to BOTH targets without overwriting!
            hits_fwd, sc_fwd, ceil_ill = router.route_read(shared_core, assay_modality="illumina_short_read")
            self.assertEqual(hits_fwd, {("mod1", "GENE_A"), ("mod2", "GENE_B")})
            self.assertGreater(sc_fwd[("mod1", "GENE_A")][0], 0)
            self.assertEqual(sc_fwd[("mod1", "GENE_A")][1], 0)
            self.assertIsNone(ceil_ill)

            # Reverse complement logs reverse strand counts and noisy long-read tags ceiling
            hits_rev, sc_rev, ceil_ont = router.route_read(ff.revcomp(shared_core), assay_modality="nanopore_direct_rna")
            self.assertEqual(hits_rev, {("mod1", "GENE_A"), ("mod2", "GENE_B")})
            self.assertEqual(sc_rev[("mod1", "GENE_A")][0], 0)
            self.assertGreater(sc_rev[("mod1", "GENE_A")][1], 0)
            self.assertEqual(ceil_ont, "EXACT_KMER_SENSITIVITY_CEILING")

            # Negative control zero-leak check passes on unrelated DNA, fails biosecurely on leaky seq
            self.assertTrue(router.assert_zero_leak_on_negatives([neg_clean])["zero_leak_verified"])
            import re as _re
            with self.assertRaises(AssertionError) as ctx:
                router.assert_zero_leak_on_negatives([_rand_dna(rng, 20) + shared_core[:25] + _rand_dna(rng, 20)])
            self.assertIsNone(_re.search(r"[ACGTU]{15,}", str(ctx.exception)))

            # 4. benchmark_fastq_scan_throughput separates I/O vs scan and uses actual_reads_processed
            bm_fp = Path(td) / "bm.fastq.gz"
            _write_fastq_gz(bm_fp, [_rand_dna(rng, 75) for _ in range(40)])
            bm = ff.benchmark_fastq_scan_throughput(lambda s: router.route_read(s), bm_fp, n_reads=1000)
            self.assertEqual(bm["actual_reads_processed"], 40)
            self.assertEqual(bm["requested_reads"], 1000)
            self.assertGreater(bm["reads_per_second"], 0.0)
            empty_fp = Path(td) / "empty.fastq.gz"
            _write_fastq_gz(empty_fp, [])
            with self.assertRaises(ValueError):
                ff.benchmark_fastq_scan_throughput(lambda s: None, empty_fp, n_reads=10)

    def test_public_apis_sra_native_geo_gds_and_external_citations(self) -> None:
        # 1. audit_sra_native_filetypes filters supertype="Original" vs "Primary ETL" & flags POD5/controlled
        sra_xml = (
            "<EXPERIMENT_PACKAGE_SET><EXPERIMENT_PACKAGE><RUN_SET>"
            '<RUN accession="SRR100" access="public"><SRAFiles>'
            '<SRAFile supertype="Primary ETL" filetype="sra" filename="SRR100.sra"/>'
            '<SRAFile supertype="Original" filetype="pod5" semantic_name="ONT_POD5" filename="run1.pod5"/>'
            "</SRAFiles></RUN>"
            '<RUN accession="SRR101" access="controlled"><SRAFiles>'
            '<SRAFile supertype="Original" filetype="fastq" filename="run2.fastq.gz">'
            '<Alternatives free_egress="false" access_type="controlled"/></SRAFile>'
            "</SRAFiles></RUN>"
            "</RUN_SET></EXPERIMENT_PACKAGE></EXPERIMENT_PACKAGE_SET>"
        )
        es_mock = {"esearchresult": {"count": "5", "idlist": ["1", "2"], "querytranslation": "PRJNA999999[BioProject]"}}
        sra_res = pa.audit_sra_native_filetypes(
            "PRJNA999999",
            esearch_payload=es_mock,
            _http_get_text=lambda _u: sra_xml,
        )
        self.assertEqual(sra_res["n_runs_parsed"], 2)
        self.assertTrue(sra_res["truncated"])
        self.assertEqual(sra_res["original_filetypes"], ["fastq", "pod5"])
        self.assertNotIn("sra", sra_res["original_filetypes"])
        self.assertTrue(sra_res["has_signal_pod5_fast5_or_mm_bam"])
        self.assertTrue(sra_res["has_controlled_access"])

        # 2. search_geo_gds appends "gse"[Entry Type] and checks translation + truncation
        seen_urls: list[str] = []

        def _fake_gds(u: str) -> str:
            seen_urls.append(u)
            return '{"esearchresult": {"count": "25", "idlist": ["2001", "2002"], "querytranslation": "(ALS) AND \\"gse\\"[Entry Type]"}}'

        gds_res = pa.search_geo_gds("ALS", retmax=2, _http_get_text=_fake_gds)
        self.assertIn("gse", seen_urls[0].lower())
        self.assertTrue(gds_res["truncated"])
        self.assertEqual(gds_res["total_count"], 25)
        self.assertEqual(gds_res["returned_count"], 2)

        # 3. format_external_live_citations (publication_types -> pub_types, int year/pub_year, None erratum on non-PubMed)
        resolved = {
            "PMID:12345": {
                "pmid": "12345",
                "doi": "10.1000/demo",
                "first_author": "Smith J",
                "journal": "Nature",
                "pubdate": "Fall 2024",
                "publication_types": ["Journal Article"],
                "title": "Demo",
                "erratum_in_pmids": [],
                "source_api": "NCBI_PubMed_Efetch",
            },
            "DOI:10.1101/2025.01.01.000001": {
                "doi": "10.1101/2025.01.01.000001",
                "first_author": "Doe A",
                "journal": "bioRxiv (preprint)",
                "pubdate": "2025-01-01",
                "title": "Preprint Demo",
                "is_preprint": True,
                "source_api": "Crossref_bioRxiv_REST",
            },
        }
        fmt = pa.format_external_live_citations(resolved, {"smith2024": "PMID:12345", "doe2025": "DOI:10.1101/2025.01.01.000001"})
        self.assertEqual(fmt["smith2024"]["year"], 2024)
        self.assertEqual(fmt["smith2024"]["pub_year"], 2024)
        self.assertEqual(fmt["smith2024"]["pub_types"], ["Journal Article"])
        self.assertFalse(fmt["smith2024"]["live_api_erratum_notice_present"])
        self.assertEqual(fmt["doe2025"]["preprint_status"], "UNREFEREED_PREPRINT")
        self.assertIsNone(fmt["doe2025"]["live_api_erratum_notice_present"])
        with self.assertRaises(KeyError):
            pa.format_external_live_citations(resolved, {"missing": "PMID:99999"})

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
            self.assertFalse(hyg["adapter_readthrough_warn"])
            self.assertTrue(hyg["adapter_readthrough_expected"])

    def test_pre_wave6a_hardening_helpers_and_preprint_doi_classification(self) -> None:
        # 1. Preprint DOI vs CSHL Press peer-reviewed journals & ISBN books
        self.assertIn("scientific_name", pa.ENA_RNASEQ_DEFAULT_FIELDS)
        self.assertIn("tax_id", pa.ENA_RNASEQ_DEFAULT_FIELDS)
        self.assertTrue(pa.is_preprint_doi("10.1101/2025.06.03.657630"))
        self.assertTrue(pa.is_preprint_doi("https://doi.org/10.1101/012345v2"))
        self.assertTrue(pa.is_preprint_doi("10.64898/2026.01.01.123456"))
        self.assertTrue(pa.is_preprint_doi("10.21203/rs.3.rs-1234567/v1"))
        self.assertTrue(pa.is_preprint_doi("10.31219/osf.io/abcde"))
        self.assertFalse(pa.is_preprint_doi("10.1101/gr.278852.123"))
        self.assertFalse(pa.is_preprint_doi("10.1101/gad.350123.122"))
        self.assertFalse(pa.is_preprint_doi("10.1101/0879695932"))
        self.assertFalse(
            pa.is_preprint_record({
                "doi": "10.1101/gr.278852.123",
                "is_preprint": True,  # stale misclassified boolean must be recomputed cleanly!
                "journal": "Genome Res",
                "pub_types": ["Journal Article"],
            })
        )
        self.assertTrue(pa.is_preprint_record({"doi": "10.1101/2024.05.01.592000", "journal": "bioRxiv"}))

        # 2. pick_ena_fastq_url 3-mate 10x/Visium support + select_largest_mate
        visium_3 = (
            "ftp.sra.ebi.ac.uk/vol1/fastq/SRR9/SRR9_1.fastq.gz;"
            "ftp.sra.ebi.ac.uk/vol1/fastq/SRR9/SRR9_2.fastq.gz;"
            "ftp.sra.ebi.ac.uk/vol1/fastq/SRR9/SRR9_3.fastq.gz"
        )
        r3 = pa.pick_ena_fastq_url(visium_3, "PAIRED", read_mate=3, fastq_bytes="10000000;45000000;290000000")
        self.assertEqual(r3["status"], "MATCHED_PAIRED_R3")
        self.assertEqual(r3["mate_selected"], 3)
        rmax = pa.pick_ena_fastq_url(
            visium_3, "PAIRED", select_largest_mate=True, fastq_bytes="10000000;45000000;290000000"
        )
        self.assertEqual(rmax["status"], "MATCHED_LARGEST_MATE_R3")
        self.assertEqual(rmax["mate_selected"], 3)
        self.assertTrue(str(rmax["url"]).endswith("SRR9_3.fastq.gz"))

        # 3. iter_truncated_fastq_gz exact max_reads boundary (0 off-by-1 across chunk reads!) & barcode mate warning
        rng = random.Random(314)
        with tempfile.TemporaryDirectory() as td:
            fp_n = Path(td) / "exact_n.fastq.gz"
            _write_fastq_gz(fp_n, [_rand_dna(rng, 28) for _ in range(50)])
            self.assertEqual(len(list(ff.iter_truncated_fastq_gz(fp_n, max_reads=0))), 0)
            self.assertEqual(len(list(ff.iter_truncated_fastq_gz(fp_n, max_reads=17))), 17)
            self.assertEqual(len(list(ff.iter_truncated_fastq_gz(fp_n, max_reads=50))), 50)
            hyg_bc = ff.audit_fastq_slice_hygiene(fp_n, assay_profile="illumina_short_rna")
            self.assertTrue(hyg_bc["likely_barcode_or_index_mate"])

        # 4. Microexon tri-exon probe pair & effective_length_psi
        up_ex = _rand_dna(rng, 40)
        micro = _rand_dna(rng, 6)
        dn_ex = _rand_dna(rng, 40)
        pair = ff.build_microexon_probe_pair(up_ex, micro, dn_ex, flank=10)
        self.assertEqual(pair["microexon_len"], 6)
        self.assertEqual(pair["k_inc"], 26)
        self.assertEqual(pair["k_exc"], 20)
        self.assertEqual(pair["inc_probe"], up_ex[-10:] + micro + dn_ex[:10])
        self.assertEqual(pair["exc_probe"], up_ex[-10:] + dn_ex[:10])
        psi = ff.effective_length_psi(10, 10, read_len=100, k_inc=26, k_exc=20)
        self.assertEqual(psi["eff_len_inc"], 75.0)
        self.assertEqual(psi["eff_len_exc"], 81.0)
        self.assertAlmostEqual(psi["psi_raw_uncorrected"], 0.5, places=4)
        self.assertGreater(psi["psi_effective"], 0.5)
        psi_zero = ff.effective_length_psi(0, 0, read_len=100, k_inc=26, k_exc=20)
        self.assertIsNone(psi_zero["psi_effective"])

    def test_pre_wave6b_mollicute_classifier_and_preprint_server_resolution(self) -> None:
        # 1. classify_mollicute_and_bacterial_run across all 8 states
        c_conf = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=2400.0, mollicute_reads=720,
            n_distinct_mollicute_kmers=180, mollicute_cds_reads=35, n_distinct_mollicute_cds_kmers=30,
        )
        self.assertEqual(c_conf["mollicute_status"], "CONFIRMED_MOLLICUTE_CDS_AND_RRNA")
        self.assertTrue(c_conf["mollicute_cds_confirmed"])
        c_rrna = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=45.0, mollicute_reads=14,
            n_distinct_mollicute_kmers=12, mollicute_cds_reads=1, n_distinct_mollicute_cds_kmers=1,
        )
        self.assertEqual(c_rrna["mollicute_status"], "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED")
        self.assertTrue(c_rrna["mollicute_rrna_unconfirmed"])
        c_pile = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=50.0, mollicute_reads=15,
            n_distinct_mollicute_kmers=12, mollicute_cds_reads=10, n_distinct_mollicute_cds_kmers=2,
        )
        self.assertEqual(c_pile["mollicute_status"], "SINGLE_LOCUS_CDS_OR_PILEUP_SUSPECT")
        c_unp = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=50.0, mollicute_reads=15, n_distinct_mollicute_kmers=12,
        )
        self.assertEqual(c_unp["mollicute_status"], "MULTI_LOCUS_CDS_UNPARTITIONED")
        c_ont = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=0.0, mollicute_reads=0,
            n_distinct_mollicute_kmers=0, assay_modality="nanopore_direct_rna",
        )
        self.assertEqual(c_ont["mollicute_status"], "EXACT_KMER_SENSITIVITY_CEILING")
        c_low = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=25_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=0,
        )
        self.assertEqual(c_low["mollicute_status"], "LOW_DEPTH_SLICE_CEILING")
        self.assertEqual(c_low["effective_min_detectable_rpm"], 200.0)
        c_tr = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=3.3, mollicute_reads=1, n_distinct_mollicute_kmers=1,
        )
        self.assertEqual(c_tr["mollicute_status"], "TRACE_SUBTHRESHOLD")
        c_ok = ff.classify_mollicute_and_bacterial_run(
            n_reads_screened=300_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=0,
            non_mollicute_bacterial_rrna_rpm=12500.5,
        )
        self.assertEqual(c_ok["mollicute_status"], "CLEAN")
        self.assertEqual(c_ok["non_mollicute_bacterial_rrna_rpm"], 12500.5)

        # 2. resolve_preprint_server + resolve_live_citations medRxiv routing & stale-cache invalidation
        self.assertEqual(
            pa.resolve_preprint_server({"institution": [{"name": "medRxiv"}], "group-title": "Neurology"}, doi="10.64898/2026.07.20.26354798"),
            "medRxiv",
        )
        self.assertEqual(
            pa.resolve_preprint_server({"institution": {"name": "bioRxiv"}}, doi="10.64898/2026.09.29.755483"),
            "bioRxiv",
        )
        self.assertEqual(
            pa.resolve_preprint_server({"URL": "https://www.medrxiv.org/content/10.1101/2026.01.01.123456v1"}, doi="10.1101/2026.01.01.123456"),
            "medRxiv",
        )
        self.assertEqual(pa.resolve_preprint_server({}, doi="10.21203/rs.3.rs-12345/v1"), "Research Square")
        self.assertEqual(pa.resolve_preprint_server({}, doi="10.26434/chemrxiv-2026-abc"), "ChemRxiv")
        self.assertEqual(pa.resolve_preprint_server({}, doi="10.31234/osf.io/xyz"), "PsyArXiv")
        self.assertTrue(pa.is_preprint_doi("10.26434/chemrxiv-2026-abc"))
        self.assertTrue(pa.is_preprint_doi("10.31234/osf.io/xyz"))
        # Non-preprint CSHL journal returns None
        self.assertIsNone(
            pa.resolve_preprint_server({"type": "journal-article", "container-title": ["Genome Research"]}, doi="10.1101/gr.278852.123")
        )

        # Mocked resolve_live_citations: stale legacy bioRxiv cache refreshes & routes to /details/medrxiv/
        urls_seen: list[str] = []

        def _fake_http(u: str) -> str:
            urls_seen.append(u)
            if "api.crossref.org" in u:
                return json.dumps({
                    "message": {
                        "type": "posted-content",
                        "institution": [{"name": "medRxiv"}],
                        "title": ["Circulating protein profiling in ALS"],
                        "author": [{"family": "Klimovski", "given": "H"}],
                        "posted": {"date-parts": [[2026, 7, 23]]},
                    }
                })
            if "/details/medrxiv/" in u:
                return json.dumps({"collection": [{"server": "medrxiv", "version": "1", "date": "2026-07-23", "title": "Circulating protein profiling in ALS"}]})
            return json.dumps({"collection": []})

        with tempfile.TemporaryDirectory() as td:
            cache_fp = Path(td) / "cit_cache.json"
            # Legacy mislabeled cache missing preprint_server MUST auto-refresh
            cache_fp.write_text(json.dumps({
                "DOI:10.64898/2026.07.20.26354798": {
                    "doi": "10.64898/2026.07.20.26354798",
                    "title": "Circulating protein profiling in ALS",
                    "journal": "bioRxiv (preprint)",
                    "pubdate": "2026-07-23",
                }
            }), encoding="utf-8")
            got = pa.resolve_live_citations(
                ["DOI:10.64898/2026.07.20.26354798"], cache_path=cache_fp, _http_get_text=_fake_http,
            )
            rec = got["DOI:10.64898/2026.07.20.26354798"]
            self.assertEqual(rec["preprint_server"], "medRxiv")
            self.assertEqual(rec["journal"], "medRxiv (preprint)")
            self.assertEqual(rec["source_api"], "Crossref_medRxiv_REST")
            self.assertTrue(any("/details/medrxiv/" in u for u in urls_seen))
            fmt = pa.format_external_live_citations(got, {"klimovski2026": "DOI:10.64898/2026.07.20.26354798"})
            self.assertEqual(fmt["klimovski2026"]["preprint_server"], "medRxiv")
            self.assertIsNone(fmt["klimovski2026"]["live_api_erratum_notice_present"])
            self.assertNotIn("erratum_in_pmids", fmt["klimovski2026"])

        # Post-Wave-6B erratum_in_pmids + corrections_noted formatting & empty-string cleanup
        mock_resolved = {
            "PMID:35197628": {
                "pmid": "35197628",
                "doi": "10.1038/s41586-022-04436-3",
                "title": "TDP-43 loss and ALS-risk SNPs drive mis-splicing and depletion of UNC13A",
                "first_author": "Brown AL",
                "journal": "Nature",
                "pubdate": "2022 Mar",
                "publication_types": ["Journal Article"],
                "erratum_in_pmids": ["38890465", ""],
                "corrections_noted": [
                    {"ref_type": "ErratumIn", "pmid": "38890465"},
                    {"ref_type": "ErratumIn", "pmid": "39999999"},
                    {"ref_type": "CommentIn", "pmid": "35555555"},
                ],
                "source_api": "NCBI_PubMed_EUtils_efetch",
            },
            "PMID:30000001": {
                "pmid": "30000001",
                "doi": "10.1000/clean",
                "title": "Clean peer-reviewed study",
                "first_author": "Clean A",
                "journal": "Neuron",
                "pubdate": "2024 Jan",
                "publication_types": ["Journal Article"],
                "erratum_in_pmids": [],
                "source_api": "NCBI_PubMed_EUtils_efetch",
            },
        }
        fmt_err = pa.format_external_live_citations(
            mock_resolved, {"brown2022": "PMID:35197628", "clean2024": "PMID:30000001"}
        )
        self.assertTrue(fmt_err["brown2022"]["live_api_erratum_notice_present"])
        self.assertEqual(fmt_err["brown2022"]["erratum_in_pmids"], ["38890465", "39999999"])
        self.assertFalse(fmt_err["clean2024"]["live_api_erratum_notice_present"])
        self.assertEqual(fmt_err["clean2024"]["erratum_in_pmids"], [])

        # Mocked PubMed XML with empty CommentsCorrections ErratumIn does not emit blank strings
        xml_empty_err = (
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>30000002</PMID>"
            "<Article><Journal><Title>Neuron</Title><JournalIssue><PubDate><Year>2025</Year></PubDate></JournalIssue></Journal>"
            "<ArticleTitle>Empty erratum tag check</ArticleTitle>"
            "<AuthorList><Author><LastName>Tester</LastName><Initials>B</Initials></Author></AuthorList>"
            "<PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList>"
            "</Article><CommentsCorrectionsList><CommentsCorrections RefType='ErratumIn'/></CommentsCorrectionsList>"
            "</MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType='pubmed'>30000002</ArticleId></ArticleIdList></PubmedData>"
            "</PubmedArticle></PubmedArticleSet>"
        )
        res_xml = pa.resolve_live_citations(["PMID:30000002"], _http_get_text=lambda _u: xml_empty_err)
        self.assertEqual(res_xml["PMID:30000002"]["erratum_in_pmids"], [])

    def test_pre_wave1_download_ena_fastq_slice_range_resume_and_guards(self) -> None:
        rng = random.Random(20261221)
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            src_gz = td_p / "remote_src.fastq.gz"
            _write_fastq_gz(src_gz, [_rand_dna(rng, 100) for _ in range(300)])
            raw_gz = src_gz.read_bytes()
            total_len = len(raw_gz)
            self.assertGreater(total_len, 4096)

            fake_free = 200 * (1024 ** 3)
            noop_sleep = lambda _s: None

            def _make_server(blob: bytes, *, etag: str = '"v1"', force_200_on_resume: bool = False, truncate_at: int | None = None):
                calls: list[tuple[int, int | None]] = []

                def _fetch(_u: str, start: int, end: int | None, _to: int) -> tuple[int, dict[str, str], bytes]:
                    calls.append((start, end))
                    if start >= len(blob):
                        return 416, {"Content-Range": f"bytes */{len(blob)}"}, b""
                    if force_200_on_resume and start > 0:
                        return 200, {"Content-Length": str(len(blob))}, blob
                    real_end = min(len(blob) - 1, end if end is not None else len(blob) - 1)
                    chunk = blob[start : real_end + 1]
                    if truncate_at is not None:
                        chunk = chunk[:truncate_at]
                    return 206, {"Content-Range": f"bytes {start}-{real_end}/{len(blob)}", "ETag": etag}, chunk

                return _fetch, calls

            # 1. Rejects ftp:// and offline guard when no _fetch_range_fn and live_api=False
            with self.assertRaisesRegex(ValueError, "HTTPS_REQUIRED"):
                pa.download_ena_fastq_slice("ftp://ftp.sra.ebi.ac.uk/x.fastq.gz", td_p / "a.fastq.gz")
            with self.assertRaisesRegex(RuntimeError, "OFFLINE_GUARD"):
                pa.download_ena_fastq_slice("https://ftp.sra.ebi.ac.uk/x.fastq.gz", td_p / "a.fastq.gz")

            # 2. Small remote file (< target_mb) passes cleanly at completeness 1.0 using min(target, remote_total)
            srv_ok, calls_ok = _make_server(raw_gz)
            dst_small = td_p / "small_slice.fastq.gz"
            res_small = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR1.fastq.gz",
                dst_small,
                target_mb=1.0,
                chunk_mb=0.002,
                disk_floor_gib=50.0,
                _fetch_range_fn=srv_ok,
                _disk_free_fn=lambda _p: fake_free,
                _sleep_fn=noop_sleep,
            )
            self.assertEqual(res_small["status"], "DOWNLOADED_SLICE")
            self.assertEqual(res_small["bytes_written"], total_len)
            self.assertEqual(res_small["completeness_frac"], 1.0)
            self.assertGreaterEqual(res_small["n_chunks"], 2)
            self.assertTrue(calls_ok)

            # 3. Cached slice hit works for slice mode, MUST NOT satisfy full_file=True if truncated!
            trunc_slice = td_p / "trunc_upgrade.fastq.gz"
            trunc_slice.write_bytes(raw_gz[: int(total_len * 0.6)])
            res_cached_slice = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR1.fastq.gz",
                trunc_slice,
                target_mb=len(raw_gz[: int(total_len * 0.6)]) / (1024 * 1024),
                _disk_free_fn=lambda _p: fake_free,
            )
            self.assertEqual(res_cached_slice["status"], "CACHED_VALID")
            # Now request full_file=True on same path -> MUST re-download full file & atomically replace!
            res_full = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR1.fastq.gz",
                trunc_slice,
                full_file=True,
                chunk_mb=0.002,
                _fetch_range_fn=srv_ok,
                _disk_free_fn=lambda _p: fake_free,
                _sleep_fn=noop_sleep,
            )
            self.assertEqual(res_full["status"], "DOWNLOADED_FULL")
            self.assertEqual(res_full["bytes_written"], total_len)
            self.assertEqual(trunc_slice.read_bytes(), raw_gz)
            # Subsequent full_file=True call hits CACHED_VALID
            res_full_cached = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR1.fastq.gz",
                trunc_slice,
                full_file=True,
                expected_bytes=total_len,
                _disk_free_fn=lambda _p: fake_free,
            )
            self.assertEqual(res_full_cached["status"], "CACHED_VALID")

            # 4. Resume from valid .part works; HTTP 200 on offset > 0 refuses corruption & unlinks .part!
            dst_res = td_p / "resumed.fastq.gz"
            part_res = td_p / "resumed.fastq.gz.part"
            part_res.write_bytes(raw_gz[:2048])
            res_r = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR2.fastq.gz",
                dst_res,
                full_file=True,
                chunk_mb=0.002,
                _fetch_range_fn=srv_ok,
                _disk_free_fn=lambda _p: fake_free,
                _sleep_fn=noop_sleep,
            )
            self.assertEqual(res_r["resumed_from_bytes"], 2048)
            self.assertEqual(dst_res.read_bytes(), raw_gz)

            dst_200 = td_p / "bad200.fastq.gz"
            part_200 = td_p / "bad200.fastq.gz.part"
            part_200.write_bytes(raw_gz[:2048])
            srv_200, _ = _make_server(raw_gz, force_200_on_resume=True)
            with self.assertRaisesRegex(ValueError, "HTTP_200_ON_RANGE_RESUME"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/SRR3.fastq.gz",
                    dst_200,
                    full_file=True,
                    chunk_mb=0.002,
                    _fetch_range_fn=srv_200,
                    _disk_free_fn=lambda _p: fake_free,
                    _sleep_fn=noop_sleep,
                )
            self.assertFalse(part_200.exists())

            # 5. HTTP 200 on offset=0 for slice mode caps bytes strictly to target_mb; HTTP 416 at exact EOF succeeds
            dst_200_cap = td_p / "cap200.fastq.gz"
            cap_mb = 2048 / (1024 * 1024)
            res_cap = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR4.fastq.gz",
                dst_200_cap,
                target_mb=cap_mb,
                chunk_mb=0.002,
                _fetch_range_fn=lambda _u, _s, _e, _t: (200, {"Content-Length": str(total_len)}, raw_gz),
                _disk_free_fn=lambda _p: fake_free,
                _sleep_fn=noop_sleep,
            )
            self.assertEqual(res_cap["bytes_written"], 2048)

            dst_416 = td_p / "eof416.fastq.gz"
            (td_p / "eof416.fastq.gz.part").write_bytes(raw_gz)
            res_416 = pa.download_ena_fastq_slice(
                "https://ftp.sra.ebi.ac.uk/SRR5.fastq.gz",
                dst_416,
                full_file=True,
                chunk_mb=0.002,
                _fetch_range_fn=srv_ok,
                _disk_free_fn=lambda _p: fake_free,
                _sleep_fn=noop_sleep,
            )
            self.assertEqual(res_416["bytes_written"], total_len)

            # 6. Bad gzip magic (<html>) & gzipped non-FASTQ HTML rejected; full_file=True rejects 90% truncation; disk floor enforced
            html_srv, _ = _make_server(b"<html>503 Service Unavailable</html>" * 20)
            with self.assertRaisesRegex(ValueError, "BAD_GZIP_MAGIC"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/html.fastq.gz",
                    td_p / "html.fastq.gz",
                    target_mb=0.001,
                    chunk_mb=0.002,
                    _fetch_range_fn=html_srv,
                    _disk_free_fn=lambda _p: fake_free,
                    _sleep_fn=noop_sleep,
                )
            gz_html_fp = td_p / "gz_html_src.gz"
            with gzip.open(gz_html_fp, "wb") as gh:
                gh.write(b"<html>gzipped error page</html>" * 20)
            gz_html_srv, _ = _make_server(gz_html_fp.read_bytes())
            with self.assertRaisesRegex(ValueError, "INVALID_FASTQ_GZIP_CONTENT"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/gzhtml.fastq.gz",
                    td_p / "gzhtml.fastq.gz",
                    target_mb=0.001,
                    chunk_mb=0.002,
                    _fetch_range_fn=gz_html_srv,
                    _disk_free_fn=lambda _p: fake_free,
                    _sleep_fn=noop_sleep,
                )
            trunc90_blob = raw_gz[: int(total_len * 0.90)]
            trunc90_srv, _ = _make_server(trunc90_blob)
            with self.assertRaisesRegex(RuntimeError, "FULL_FILE_GZIP_INVALID"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/t90.fastq.gz",
                    td_p / "t90.fastq.gz",
                    full_file=True,
                    chunk_mb=0.01,
                    _fetch_range_fn=trunc90_srv,
                    _disk_free_fn=lambda _p: fake_free,
                    _sleep_fn=noop_sleep,
                )
            with self.assertRaisesRegex(RuntimeError, "DISK_BELOW_SAFETY_FLOOR"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/disk.fastq.gz",
                    td_p / "disk.fastq.gz",
                    target_mb=58.0,
                    disk_floor_gib=50.0,
                    _fetch_range_fn=srv_ok,
                    _disk_free_fn=lambda _p: int(49.5 * (1024 ** 3)),
                    _sleep_fn=noop_sleep,
                )

    def test_pre_wave1_single_pass_mollicute_cds_partition_and_sort_status(self) -> None:
        rng = random.Random(20261222)
        # 1. Single-pass scan_mollicutes with strand-agnostic rrna_kmer_mask + mollicute_labels
        cds_seg = _rand_dna(rng, 1800)
        rrna_seg = _rand_dna(rng, 1000)
        ebv_seg = _rand_dna(rng, 600)
        phix_seg = _rand_dna(rng, 600)
        mol_idx, _ = ff.build_mollicute_index(
            {"mycoplasma_hyorhinis": [cds_seg, rrna_seg], "phix174_neg_ctrl": [phix_seg]},
        )
        # Inject a non-Mollicute EBV label without touching Mollicute keys
        for p in range(0, len(ebv_seg) - 24, 2):
            km = ebv_seg[p : p + 25]
            mol_idx.setdefault(km, "ebv_ebna1_locus")
            mol_idx.setdefault(ff.revcomp(km), "ebv_ebna1_locus")
        # Forward-only rRNA k-mer mask -> scan_mollicutes MUST match BOTH strands via revcomp(km)!
        rrna_mask = {rrna_seg[p : p + 25] for p in range(0, len(rrna_seg) - 24)}

        with tempfile.TemporaryDirectory() as td:
            fp = Path(td) / "ster.fastq.gz"
            reads = [
                cds_seg[i * 120 : i * 120 + 100] for i in range(6)
            ] + [
                rrna_seg[100:200],                 # forward rRNA
                ff.revcomp(rrna_seg[250:350]),     # reverse-strand rRNA!
                cds_seg[100:150] + rrna_seg[400:450],  # rRNA+CDS boundary -> conservative rRNA-wins!
                ebv_seg[50:100] + cds_seg[900:950],    # non-Mollicute first, Mollicute second -> must NOT be masked!
                ebv_seg[100:200],
                ebv_seg[200:300],
                phix_seg[100:200],
            ]
            _write_fastq_gz(fp, reads)

            # Without rrna_kmer_mask -> CDS keys OMITTED (no None values!)
            res_unp = ff.scan_mollicutes(fp, mol_idx, mollicute_labels=ff.DEFAULT_MOLLICUTE_LABELS)
            self.assertNotIn("mollicute_cds_reads", res_unp)
            self.assertEqual(res_unp["mollicute_reads"], 10)
            self.assertEqual(res_unp["non_mollicute_reads"], 2)
            self.assertEqual(res_unp["non_mollicute_label_counts"]["ebv_ebna1_locus"], 2)
            self.assertEqual(res_unp["phix174_reads"], 1)

            # With forward-only rrna_kmer_mask -> 7 CDS (6 pure + 1 chimeric EBV+CDS) and 3 rRNA (fwd + rev + boundary)
            res_part = ff.scan_mollicutes(
                fp, mol_idx, rrna_kmer_mask=rrna_mask, mollicute_labels=ff.DEFAULT_MOLLICUTE_LABELS,
            )
            self.assertEqual(res_part["mollicute_reads"], 10)
            self.assertEqual(res_part["mollicute_cds_reads"], 7)
            self.assertEqual(res_part["mollicute_rrna_reads"], 3)
            self.assertLessEqual(res_part["mollicute_cds_reads"], res_part["mollicute_reads"])
            self.assertLessEqual(res_part["n_distinct_mollicute_cds_kmers"], res_part["n_distinct_mollicute_kmers"])
            self.assertEqual(res_part["non_mollicute_reads"], 2)

            # Validation errors on empty/bad-length mask and PhiX in mollicute_labels
            with self.assertRaisesRegex(ValueError, "EMPTY_RRNA_KMER_MASK"):
                ff.scan_mollicutes(fp, mol_idx, rrna_kmer_mask=set())
            with self.assertRaisesRegex(ValueError, "RRNA_KMER_MASK_LENGTH_MISMATCH"):
                ff.scan_mollicutes(fp, mol_idx, rrna_kmer_mask={"ACGT"})
            with self.assertRaisesRegex(ValueError, "PHIX_KEY_IN_MOLLICUTE_LABELS"):
                ff.scan_mollicutes(fp, mol_idx, mollicute_labels={"mycoplasma_hyorhinis", "phix174_neg_ctrl"})

        # 2. Strict ValueError bounds in classify_mollicute_and_bacterial_run
        with self.assertRaisesRegex(ValueError, "MOLLICUTE_CDS_READS_EXCEED_TOTAL"):
            ff.classify_mollicute_and_bacterial_run(
                n_reads_screened=100_000, mollicute_rpm=60.0, mollicute_reads=6,
                n_distinct_mollicute_kmers=6, mollicute_cds_reads=7, n_distinct_mollicute_cds_kmers=5,
            )
        with self.assertRaisesRegex(ValueError, "MOLLICUTE_CDS_KMERS_EXCEED_TOTAL"):
            ff.classify_mollicute_and_bacterial_run(
                n_reads_screened=100_000, mollicute_rpm=60.0, mollicute_reads=10,
                n_distinct_mollicute_kmers=5, mollicute_cds_reads=6, n_distinct_mollicute_cds_kmers=6,
            )
        with self.assertRaisesRegex(ValueError, "HALF_SPECIFIED_MOLLICUTE_CDS_ARGS"):
            ff.classify_mollicute_and_bacterial_run(
                n_reads_screened=100_000, mollicute_rpm=60.0, mollicute_reads=10,
                n_distinct_mollicute_kmers=10, mollicute_cds_reads=5, n_distinct_mollicute_cds_kmers=None,
            )
        with self.assertRaisesRegex(ValueError, "MOLLICUTE_READS_EXCEED_SCREENED"):
            ff.classify_mollicute_and_bacterial_run(
                n_reads_screened=5, mollicute_rpm=1000.0, mollicute_reads=6, n_distinct_mollicute_kmers=1,
            )
        with self.assertRaisesRegex(ValueError, "ZERO_READS_WITH_NONZERO_DISTINCT_KMERS"):
            ff.classify_mollicute_and_bacterial_run(
                n_reads_screened=100_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=1,
            )

        # 3. audit_fastq_slice_hygiene 6-state fastq_sort_status + housekeeping_rpm tie-breaker + terminal N fix
        chrom_idx: dict[str, tuple[str, str]] = {}
        chrom_seqs: dict[str, str] = {}
        for ci, ch in enumerate([f"chr{i}" for i in range(1, 13)]):
            tx = _rand_dna(rng, 160)
            chrom_seqs[ch] = tx
            for p in range(0, len(tx) - 15):
                chrom_idx[tx[p : p + 16]] = (f"G_{ci}", ch)

        with tempfile.TemporaryDirectory() as td:
            # 3a. Broad 12-chrom slice with 65% chr11 skew (MALAT1/HBB-like) -> cleared by healthy HK, flagged without HK!
            skew_reads = [chrom_seqs["chr11"][20:119] + "N" for _ in range(420)]  # terminal N must NOT suppress probe!
            for ch in [f"chr{i}" for i in range(1, 13) if i != 11]:
                skew_reads.extend([chrom_seqs[ch][20:120] for _ in range(20)])
            fp_skew = Path(td) / "skew.fastq.gz"
            _write_fastq_gz(fp_skew, skew_reads)
            h_skew_nohk = ff.audit_fastq_slice_hygiene(fp_skew, chrom_kmer_index=chrom_idx)
            self.assertNotIn("housekeeping_rpm", h_skew_nohk)
            self.assertTrue(h_skew_nohk["coordinate_sorted_suspect"])
            self.assertEqual(h_skew_nohk["fastq_sort_status"], "COORDINATE_SORTED_FULL_FILE_REQUIRED")
            h_skew_hk = ff.audit_fastq_slice_hygiene(fp_skew, chrom_kmer_index=chrom_idx, housekeeping_rpm=514.0)
            self.assertEqual(h_skew_hk["housekeeping_rpm"], 514.0)
            self.assertFalse(h_skew_hk["coordinate_sorted_suspect"])
            self.assertEqual(h_skew_hk["fastq_sort_status"], "UNSORTED_DOMINANT_LOCUS_SKEW")

            # 3b. GSE255658-like moderate skew (50% top1) with zero HK -> COORDINATE_SORTED_FULL_FILE_REQUIRED!
            mod_reads = [chrom_seqs["chr1"][20:120] for _ in range(300)]
            for ch in [f"chr{i}" for i in range(2, 13)]:
                mod_reads.extend([chrom_seqs[ch][20:120] for _ in range(28)])
            fp_mod = Path(td) / "mod_skew.fastq.gz"
            _write_fastq_gz(fp_mod, mod_reads)
            h_mod_0hk = ff.audit_fastq_slice_hygiene(fp_mod, chrom_kmer_index=chrom_idx, housekeeping_rpm=0.0)
            self.assertTrue(h_mod_0hk["coordinate_sorted_suspect"])
            self.assertEqual(h_mod_0hk["fastq_sort_status"], "COORDINATE_SORTED_FULL_FILE_REQUIRED")
            h_mod_okhk = ff.audit_fastq_slice_hygiene(fp_mod, chrom_kmer_index=chrom_idx, housekeeping_rpm=200.0)
            self.assertFalse(h_mod_okhk["coordinate_sorted_suspect"])
            self.assertEqual(h_mod_okhk["fastq_sort_status"], "UNSORTED_SLICE_SAFE")

            # 3c. chr1-only BAM dump (n_chroms=1 < 7) MUST NEVER be cleared even with huge scalar housekeeping_rpm!
            fp_c1 = Path(td) / "chr1_only.fastq.gz"
            _write_fastq_gz(fp_c1, [chrom_seqs["chr1"][20:120] for _ in range(550)])
            h_c1 = ff.audit_fastq_slice_hygiene(fp_c1, chrom_kmer_index=chrom_idx, housekeeping_rpm=1500.0)
            self.assertTrue(h_c1["coordinate_sorted_suspect"])
            self.assertEqual(h_c1["fastq_sort_status"], "COORDINATE_SORTED_FULL_FILE_REQUIRED")

            # 3d. GSE164505-like low panel hits + zero HK -> LOW_HIT_ZERO_HK_SLICE_UNVERIFIED on illumina_short_rna,
            #     but UNEVALUATED_LOW_PANEL_HITS on cfrna_short (CSF-EV)!
            fp_low = Path(td) / "low_hits.fastq.gz"
            _write_fastq_gz(fp_low, [chrom_seqs["chr9"][20:120] for _ in range(40)] + [_rand_dna(rng, 100) for _ in range(400)])
            h_low_rna = ff.audit_fastq_slice_hygiene(fp_low, chrom_kmer_index=chrom_idx, housekeeping_rpm=0.0)
            self.assertTrue(h_low_rna["coordinate_sorted_suspect"])
            self.assertEqual(h_low_rna["fastq_sort_status"], "LOW_HIT_ZERO_HK_SLICE_UNVERIFIED")
            h_low_ev = ff.audit_fastq_slice_hygiene(
                fp_low, chrom_kmer_index=chrom_idx, assay_profile="cfrna_short", housekeeping_rpm=0.0,
            )
            self.assertFalse(h_low_ev["coordinate_sorted_suspect"])
            self.assertEqual(h_low_ev["fastq_sort_status"], "UNEVALUATED_LOW_PANEL_HITS")
            h_noindex = ff.audit_fastq_slice_hygiene(fp_low)
            self.assertEqual(h_noindex["fastq_sort_status"], "NOT_EVALUATED_NO_INDEX")
            with self.assertRaisesRegex(ValueError, "INVALID_HOUSEKEEPING_RPM"):
                ff.audit_fastq_slice_hygiene(fp_low, housekeeping_rpm=True)  # type: ignore[arg-type]
            with self.assertRaisesRegex(ValueError, "INVALID_HOUSEKEEPING_RPM"):
                ff.audit_fastq_slice_hygiene(fp_low, housekeeping_rpm=-1.0)

        # 4. check_work_outputs MOLLICUTE_CDS_GT_TOTAL guard fires on stride-mismatched JSON payloads
        import importlib.util
        repo_root = Path(__file__).resolve().parents[2]
        spec = importlib.util.spec_from_file_location("check_work_outputs_mod", repo_root / "scripts" / "check_work_outputs.py")
        assert spec and spec.loader
        cwo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cwo)
        errs: list[str] = []
        cwo._scan_spearman_and_fastq_hygiene(
            {"mollicute_total_reads": 6, "mollicute_cds_reads": 7, "n_distinct_mollicute_kmers": 4, "n_distinct_mollicute_cds_kmers": 5},
            "dummy.json",
            errs,
            enforce_fastq_hygiene=False,
        )
        self.assertEqual(sum(1 for e in errs if e.startswith("MOLLICUTE_CDS_GT_TOTAL:")), 2)

    def test_pre_wave2_fallback_url_mate_detection_and_unit_sterility_collapse(self) -> None:
        """Offline tests for Pre-Wave-2 hardening: download fallback_url, detect_fastq_mate_from_gz, collapse_unit_sterility."""
        from carbon_als.public_apis import download_ena_fastq_slice

        fq_r2 = b"".join(f"@SRR999.{i}/2 length=100\n{'ACGT'*25}\n+\n{'I'*100}\n".encode("ascii") for i in range(60))
        gz_r2 = gzip.compress(fq_r2)

        with tempfile.TemporaryDirectory() as td:
            # 1a. Non-HTTPS fallback_url fails up front even before cache checks
            with self.assertRaisesRegex(ValueError, "HTTPS_REQUIRED"):
                download_ena_fastq_slice(
                    "https://example.org/r1.fastq.gz", Path(td) / "x.fastq.gz",
                    fallback_url="ftp://example.org/r2.fastq.gz", live_api=False,
                )

            # 1b. HTTP 404 on primary fails fast (0 retries/sleeps!) -> clean fallback + sidecar -> idempotent cache hit!
            sleeps: list[float] = []
            calls: list[str] = []

            def _fetch_404_then_r2(url: str, start: int, end: int | None, timeout: int):
                calls.append(url)
                if url.endswith("_1.fastq.gz"):
                    return 404, {}, b""
                chunk = gz_r2[start : (end + 1 if end is not None else len(gz_r2))]
                return 206, {"content-range": f"bytes {start}-{start + len(chunk) - 1}/{len(gz_r2)}", "etag": '"r2"'}, chunk

            dest_fb = Path(td) / "srr_404.fastq.gz"
            res1 = download_ena_fastq_slice(
                "https://example.org/SRR1_1.fastq.gz", dest_fb,
                full_file=True, expected_bytes=len(gz_r2) + 500,  # differs from R2 size!
                fallback_url="https://example.org/SRR1_2.fastq.gz",
                disk_floor_gib=0.0, _fetch_range_fn=_fetch_404_then_r2, _sleep_fn=sleeps.append,
            )
            self.assertEqual(sleeps, [])  # 404 failed fast with zero retry sleeps
            self.assertEqual(calls, ["https://example.org/SRR1_1.fastq.gz", "https://example.org/SRR1_2.fastq.gz"])
            self.assertTrue(res1["used_fallback"])
            self.assertEqual(res1["source_url_used"], "https://example.org/SRR1_2.fastq.gz")
            self.assertIn("HTTP_404_NOT_FOUND", res1["primary_failure_reason"])

            # Cached rerun must NOT re-download even though primary expected_bytes != R2 bytes!
            calls.clear()
            res2 = download_ena_fastq_slice(
                "https://example.org/SRR1_1.fastq.gz", dest_fb,
                full_file=True, expected_bytes=len(gz_r2) + 500,
                fallback_url="https://example.org/SRR1_2.fastq.gz",
                disk_floor_gib=0.0, _fetch_range_fn=_fetch_404_then_r2,
            )
            self.assertEqual(calls, [])
            self.assertEqual(res2["status"], "CACHED_VALID")
            self.assertTrue(res2["used_fallback"])
            self.assertEqual(res2["source_url_used"], "https://example.org/SRR1_2.fastq.gz")

            # 1c. BAD_GZIP_MAGIC (Apache HTML directory index) triggers fallback cleanly
            def _fetch_html_then_r2(url: str, start: int, end: int | None, timeout: int):
                if url.endswith("_1.fastq.gz"):
                    html = b"<!DOCTYPE HTML><html><title>Index of /</title></html>"
                    return 200, {"content-length": str(len(html))}, html
                chunk = gz_r2[start : (end + 1 if end is not None else len(gz_r2))]
                return 206, {"content-range": f"bytes {start}-{start + len(chunk) - 1}/{len(gz_r2)}"}, chunk

            dest_html = Path(td) / "srr_html.fastq.gz"
            res_html = download_ena_fastq_slice(
                "https://example.org/SRR2_1.fastq.gz", dest_html,
                target_mb=1.0, fallback_url="https://example.org/SRR2_2.fastq.gz",
                disk_floor_gib=0.0, _fetch_range_fn=_fetch_html_then_r2,
            )
            self.assertTrue(res_html["used_fallback"])
            self.assertIn("BAD_GZIP_MAGIC", res_html["primary_failure_reason"])

            # 1d. Transient HTTP 500 MUST NOT silently trigger fallback; cached file w/o sidecar + fallback_url never fabricates URL
            def _fetch_500(url: str, start: int, end: int | None, timeout: int):
                return 500, {}, b""

            with self.assertRaisesRegex(RuntimeError, "CHUNK_DOWNLOAD_FAILED"):
                download_ena_fastq_slice(
                    "https://example.org/SRR3_1.fastq.gz", Path(td) / "srr_500.fastq.gz",
                    target_mb=1.0, fallback_url="https://example.org/SRR3_2.fastq.gz",
                    max_retries_per_chunk=1, disk_floor_gib=0.0, _fetch_range_fn=_fetch_500, _sleep_fn=lambda _: None,
                )
            orphan_fp = Path(td) / "orphan.fastq.gz"
            orphan_fp.write_bytes(gz_r2)
            res_orp = download_ena_fastq_slice(
                "https://example.org/SRR4_1.fastq.gz", orphan_fp,
                full_file=True, fallback_url="https://example.org/SRR4_2.fastq.gz", disk_floor_gib=0.0,
            )
            self.assertIsNone(res_orp["used_fallback"])
            self.assertIsNone(res_orp["source_url_used"])
            self.assertTrue(res_orp["cache_provenance_unknown"])

            # 2. detect_fastq_mate_from_gz across FASTQ header dialects (including truncated slice safety!)
            def _mk_gz(name: str, hdrs: list[str], truncate: int = 0) -> Path:
                raw = b"".join(f"{h}\n{'ACGT'*25}\n+\n{'I'*100}\n".encode("ascii") for h in hdrs)
                gzb = gzip.compress(raw)
                if truncate > 0:
                    gzb = gzb[:-truncate]
                fp = Path(td) / name
                fp.write_bytes(gzb)
                return fp

            self.assertEqual(ff.detect_fastq_mate_from_gz(dest_fb), "R2")
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("cas1.fastq.gz", ["@INST:1:FC:1:1101:1:1 1:N:0:ATCG"] * 10)), "R1")
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("cas2.fastq.gz", ["@INST:1:FC:1:1101:1:1 2:Y:0:ATCG"] * 10, truncate=12)), "R2")
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("sradot.fastq.gz", ["@SRR12345.1.2 length=100"] * 10)), "R2")
            # Bare SRA spot index ` 1 ` and timestamp ` 1:00` must NEVER false-trigger R1!
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("bare_sra.fastq.gz", ["@SRR12345.1 1 length=250"] * 10)), "UNKNOWN_UNLABELED")
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("ts.fastq.gz", ["@READ1 start_time=2026-01-01 1:00"] * 10)), "UNKNOWN_UNLABELED")
            self.assertEqual(ff.detect_fastq_mate_from_gz(_mk_gz("mixed.fastq.gz", ["@R1/1", "@R2/2"])), "MIXED_MATES")

        # 3. MOLLICUTE_SEVERITY_RANK exact 8-branch coverage & collapse_unit_sterility invariants
        observed_8 = {
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=0)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=10_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=0)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=0.0, mollicute_reads=0, n_distinct_mollicute_kmers=0, assay_modality="nanopore_cdna")["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=5.0, mollicute_reads=1, n_distinct_mollicute_kmers=1)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=80.0, mollicute_reads=16, n_distinct_mollicute_kmers=14, mollicute_cds_reads=0, n_distinct_mollicute_cds_kmers=0)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=80.0, mollicute_reads=16, n_distinct_mollicute_kmers=14, mollicute_cds_reads=6, n_distinct_mollicute_cds_kmers=2)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=80.0, mollicute_reads=16, n_distinct_mollicute_kmers=14)["mollicute_status"],
            ff.classify_mollicute_and_bacterial_run(n_reads_screened=200_000, mollicute_rpm=120.0, mollicute_reads=24, n_distinct_mollicute_kmers=20, mollicute_cds_reads=12, n_distinct_mollicute_cds_kmers=10)["mollicute_status"],
        }
        self.assertEqual(len(observed_8), 8)
        self.assertEqual(set(ff.MOLLICUTE_SEVERITY_RANK.keys()), observed_8)

        # Mixed CONFIRMED + RRNA_DOMINATED -> cds_confirmed=True AND rrna_unconfirmed=False (no contradiction!)
        u_mix = ff.collapse_unit_sterility(
            [
                {"mollicute_status": "RRNA_DOMINATED_MOLLICUTE_LIKE_UNCONFIRMED", "mollicute_cds_confirmed": False, "mollicute_cds_reads": 0, "mollicute_reads": 15, "dominant_species": "mycoplasma_fermentans", "ebv_ebna1_reads": 2},
                {"mollicute_status": "CONFIRMED_MOLLICUTE_CDS_AND_RRNA", "mollicute_cds_confirmed": True, "mollicute_cds_reads": 40, "mollicute_reads": 90, "dominant_species": "mycoplasma_hyorhinis", "ebv_ebna1_reads": 11},
            ],
            extra_max_keys=("ebv_ebna1_reads",),
        )
        self.assertEqual(u_mix["mollicute_status_worst"], "CONFIRMED_MOLLICUTE_CDS_AND_RRNA")
        self.assertTrue(u_mix["mollicute_cds_confirmed"])
        self.assertFalse(u_mix["mollicute_rrna_unconfirmed"])
        self.assertEqual(u_mix["mollicute_dominant_species"], "mycoplasma_hyorhinis")
        self.assertEqual(u_mix["max_mollicute_cds_reads"], 40)
        self.assertEqual(u_mix["max_ebv_ebna1_reads"], 11)
        self.assertEqual(u_mix["n_runs_collapsed"], 2)

        # Unpartitioned / mixed CLEAN + LOW_DEPTH omits absent CDS key and preserves transparency
        u_ceil = ff.collapse_unit_sterility([
            {"mollicute_status": "CLEAN", "dominant_species": "none"},
            {"mollicute_status": "LOW_DEPTH_SLICE_CEILING", "dominant_species": "none"},
        ])
        self.assertEqual(u_ceil["mollicute_status_worst"], "LOW_DEPTH_SLICE_CEILING")
        self.assertTrue(u_ceil["any_calibrated_clean"])
        self.assertEqual(u_ceil["n_runs_ceiling_unscreened"], 1)
        self.assertNotIn("max_mollicute_cds_reads", u_ceil)
        self.assertNotIn("max_ebv_ebna1_reads", u_ceil)

        # Fail-loud guards
        with self.assertRaisesRegex(ValueError, "EMPTY_RUN_STERILITIES"):
            ff.collapse_unit_sterility([])
        with self.assertRaisesRegex(ValueError, "UNKNOWN_MOLLICUTE_STATUS"):
            ff.collapse_unit_sterility([{"mollicute_status": "CLEAN_ZERO_HITS"}])
        with self.assertRaisesRegex(ValueError, "CONTRADICTORY_MOLLICUTE_FLAG"):
            ff.collapse_unit_sterility([{"mollicute_status": "CLEAN", "mollicute_cds_confirmed": True}])
        with self.assertRaisesRegex(ValueError, "INVALID_STERILITY_INT"):
            ff.collapse_unit_sterility([{"mollicute_status": "CLEAN", "mollicute_cds_reads": True}])

        # 4. Single-connection streaming Range flush: 1 request for whole file, mid-stream drop preserves 0-byte loss!
        import io as _io

        class _DropStream:
            def __init__(self, data: bytes, drop_after: int | None = None) -> None:
                self._buf = _io.BytesIO(data)
                self._drop = drop_after
                self._read = 0
                self.closed = False

            def read(self, n: int = -1) -> bytes:
                if self._drop is not None and self._read >= self._drop:
                    raise ConnectionResetError("SIMULATED_MID_STREAM_DROP")
                want = n if self._drop is None else min(n, self._drop - self._read)
                b = self._buf.read(want)
                self._read += len(b)
                return b

            def close(self) -> None:
                self.closed = True

        with tempfile.TemporaryDirectory() as td:
            req_offsets: list[tuple[int, int | None]] = []

            def _open_drop_once(url: str, start: int, end: int | None, timeout: int):
                req_offsets.append((start, end))
                tail = gz_r2[start : (end + 1 if end is not None else len(gz_r2))]
                drop_at = 200 if start == 0 else None  # drop mid-stream on attempt 1, finish on attempt 2!
                return (
                    206,
                    {"content-range": f"bytes {start}-{start + len(tail) - 1}/{len(gz_r2)}", "etag": '"s1"'},
                    _DropStream(tail, drop_after=drop_at),
                )

            dest_st = Path(td) / "stream_resume.fastq.gz"
            res_st = download_ena_fastq_slice(
                "https://example.org/SRR_S_1.fastq.gz", dest_st,
                full_file=True, disk_floor_gib=0.0,
                _open_stream_fn=_open_drop_once, _sleep_fn=lambda _: None,
            )
            self.assertEqual(req_offsets, [(0, None), (200, len(gz_r2) - 1)])  # exact byte-200 resume, 0 lost bytes!
            self.assertEqual(res_st["bytes_written"], len(gz_r2))
            self.assertEqual(dest_st.read_bytes(), gz_r2)

            # Single-stream HTTP_200_ON_RANGE_RESUME at offset > 0 still fails loud!
            def _open_drop_then_200(url: str, start: int, end: int | None, timeout: int):
                if start == 0:
                    return 206, {"content-range": f"bytes 0-{len(gz_r2) - 1}/{len(gz_r2)}"}, _DropStream(gz_r2, drop_after=150)
                return 200, {"content-length": str(len(gz_r2))}, _DropStream(gz_r2)

            with self.assertRaisesRegex(ValueError, "HTTP_200_ON_RANGE_RESUME"):
                download_ena_fastq_slice(
                    "https://example.org/SRR_S_2.fastq.gz", Path(td) / "stream_200.fastq.gz",
                    full_file=True, disk_floor_gib=0.0,
                    _open_stream_fn=_open_drop_then_200, _sleep_fn=lambda _: None,
                )

    def test_pre_wave3_quantseq_adaptive_sort_and_static_gates(self) -> None:
        """Offline positive + negative tests for quantseq_3end breadth-gated sort, zero-bias adaptive_max_reads, and P30 static gates."""
        rng = random.Random(20261222)
        chroms = [f"chr{i}" for i in range(1, 21)]
        chrom_idx: dict[str, tuple[str, str]] = {}
        k_by_chr: dict[str, str] = {}
        for ch in chroms:
            km = _rand_dna(rng, 16)
            while km in chrom_idx or ff.revcomp(km) in chrom_idx:
                km = _rand_dna(rng, 16)
            chrom_idx[km] = (f"G_{ch}", ch)
            k_by_chr[ch] = km
        sex_km = _rand_dna(rng, 16)
        while sex_km in chrom_idx or ff.revcomp(sex_km) in chrom_idx:
            sex_km = _rand_dna(rng, 16)
        sex_idx = {sex_km: "RPS4Y1"}

        def _mk_read(mid_k: str, length: int = 80) -> str:
            pad_l = (length - len(mid_k)) // 2
            pad_r = length - len(mid_k) - pad_l
            return _rand_dna(rng, pad_l) + mid_k + _rand_dna(rng, pad_r)

        with tempfile.TemporaryDirectory() as td:
            # 1a-i. Unsorted QuantSeq 3'-end: HK=0.0, 20 chroms, chr4=34% (top2=44%) -> UNSORTED_SLICE_SAFE!
            qs_reads = [_mk_read(k_by_chr["chr4"]) for _ in range(68)]
            for idx_c, ch in enumerate(c for c in chroms if c != "chr4"):
                qs_reads.extend(_mk_read(k_by_chr[ch]) for _ in range(12 if idx_c == 0 else 6))
            fp_qs = Path(td) / "qs_unsorted.fastq.gz"
            _write_fastq_gz(fp_qs, qs_reads)
            hyg_qs = ff.audit_fastq_slice_hygiene(
                fp_qs, chrom_kmer_index=chrom_idx, seed_k=16, max_reads=1000,
                assay_profile="quantseq_3end", min_hits_for_sort_check=100, housekeeping_rpm=0.0,
            )
            self.assertEqual(hyg_qs["fastq_sort_status"], "UNSORTED_SLICE_SAFE")
            self.assertFalse(hyg_qs["coordinate_sorted_suspect"])
            self.assertLess(hyg_qs["top2_chrom_frac"], 0.70)

            # 1a-ii. Chr1+Chr2 coordinate-sorted QuantSeq trap (n_chroms=7, top1=0.50, top2=0.975) -> MUST STILL FAIL!
            qs_trap = (
                [_mk_read(k_by_chr["chr1"]) for _ in range(100)]
                + [_mk_read(k_by_chr["chr2"]) for _ in range(95)]
                + [_mk_read(k_by_chr[f"chr{i}"]) for i in range(3, 8)]
            )
            fp_trap = Path(td) / "qs_chr12_trap.fastq.gz"
            _write_fastq_gz(fp_trap, qs_trap)
            hyg_trap = ff.audit_fastq_slice_hygiene(
                fp_trap, chrom_kmer_index=chrom_idx, seed_k=16, max_reads=1000,
                assay_profile="quantseq_3end", min_hits_for_sort_check=100, housekeeping_rpm=0.0,
            )
            self.assertEqual(hyg_trap["fastq_sort_status"], "COORDINATE_SORTED_FULL_FILE_REQUIRED")
            self.assertTrue(hyg_trap["coordinate_sorted_suspect"])

            # 1a-iii. Low-hit chr1-sorted QuantSeq (30 hits < min_hits=100, n_chroms=1) -> COORDINATE_SORTED_LOW_HIT_SKEW!
            fp_low = Path(td) / "qs_low_skew.fastq.gz"
            _write_fastq_gz(fp_low, [_mk_read(k_by_chr["chr1"]) for _ in range(30)] + [_rand_dna(rng, 80) for _ in range(170)])
            hyg_low = ff.audit_fastq_slice_hygiene(
                fp_low, chrom_kmer_index=chrom_idx, seed_k=16, max_reads=1000,
                assay_profile="quantseq_3end", min_hits_for_sort_check=100, housekeeping_rpm=0.0,
            )
            self.assertEqual(hyg_low["fastq_sort_status"], "COORDINATE_SORTED_LOW_HIT_SKEW")
            self.assertTrue(hyg_low["coordinate_sorted_suspect"])

            # 1a-iv. QuantSeq 28-bp barcode mate still caught via check_barcode_mate=True!
            fp_bc = Path(td) / "qs_bc.fastq.gz"
            _write_fastq_gz(fp_bc, [_rand_dna(rng, 28) for _ in range(100)])
            hyg_bc = ff.audit_fastq_slice_hygiene(
                fp_bc, chrom_kmer_index=chrom_idx, seed_k=16, max_reads=100, assay_profile="quantseq_3end",
            )
            self.assertTrue(hyg_bc["likely_barcode_or_index_mate"])

            # 1b. Zero-bias adaptive_max_reads: freezes non-sort counters (adapters, sex_hits) at max_reads=200!
            base_200 = (
                [_mk_read(k_by_chr[chroms[i % 20]]) for i in range(50)]
                + [_mk_read(sex_km) for _ in range(2)]
                + [_rand_dna(rng, 80) for _ in range(148)]
            )
            tail_400 = (
                [_mk_read(k_by_chr[chroms[i % 20]]) for i in range(60)]
                + [_mk_read(sex_km) for _ in range(10)]
                + [_rand_dna(rng, 5) + ff.PLATFORM_ADAPTER_PREFIXES["truseq"] + _rand_dna(rng, 62) for _ in range(200)]
                + [_rand_dna(rng, 80) for _ in range(130)]
            )
            fp_ad = Path(td) / "adaptive.fastq.gz"
            _write_fastq_gz(fp_ad, base_200 + tail_400)
            hyg_base = ff.audit_fastq_slice_hygiene(
                fp_ad, chrom_kmer_index=chrom_idx, sex_kmer_index=sex_idx,
                seed_k=16, max_reads=200, adaptive_max_reads=None, min_hits_for_sort_check=100,
            )
            hyg_ad = ff.audit_fastq_slice_hygiene(
                fp_ad, chrom_kmer_index=chrom_idx, sex_kmer_index=sex_idx,
                seed_k=16, max_reads=200, adaptive_max_reads=600, min_hits_for_sort_check=100,
            )
            self.assertEqual(hyg_ad["n_checked"], 200)
            self.assertEqual(hyg_ad["adapter_dimer_frac"], hyg_base["adapter_dimer_frac"])
            self.assertEqual(hyg_ad["sex_inference"], hyg_base["sex_inference"])
            self.assertEqual(hyg_ad["sex_inference"]["chrY_hits"], 2)  # NOT inflated by tail_400!
            self.assertTrue(hyg_ad["adaptive_sort_extended"])
            self.assertEqual(hyg_ad["n_panel_hits"], 100)  # stopped early at 100 hits!
            self.assertGreater(hyg_ad["n_reads_sort_checked"], 200)
            self.assertLessEqual(hyg_ad["n_reads_sort_checked"], 600)
            self.assertEqual(hyg_ad["fastq_sort_status"], "UNSORTED_SLICE_SAFE")

            # Barren prefix stops immediately at max_reads without extending!
            fp_bar = Path(td) / "barren.fastq.gz"
            _write_fastq_gz(fp_bar, [_rand_dna(rng, 5) + ff.PLATFORM_ADAPTER_PREFIXES["truseq"] + _rand_dna(rng, 62) for _ in range(200)] + tail_400)
            hyg_bar = ff.audit_fastq_slice_hygiene(
                fp_bar, chrom_kmer_index=chrom_idx, seed_k=16, max_reads=200, adaptive_max_reads=600, min_hits_for_sort_check=100,
            )
            self.assertFalse(hyg_bar["adaptive_sort_extended"])
            self.assertEqual(hyg_bar["n_reads_sort_checked"], 200)

            with self.assertRaisesRegex(ValueError, "INVALID_ADAPTIVE_MAX_READS"):
                ff.audit_fastq_slice_hygiene(fp_ad, max_reads=200, adaptive_max_reads=100)
            with self.assertRaisesRegex(ValueError, "INVALID_ADAPTIVE_MAX_READS"):
                ff.audit_fastq_slice_hygiene(fp_ad, max_reads=200, adaptive_max_reads=True)

        # 2. check_work_outputs static gates: TIER1_BYPASS, UNACCOUNTED_UNITS, UNRESOLVED_COORD_SORT, unified RAW_PYTHON_REPR_LEAK
        import importlib.util as _ilu
        cwo_spec = _ilu.spec_from_file_location("check_work_outputs_mod", Path(__file__).resolve().parents[2] / "scripts" / "check_work_outputs.py")
        assert cwo_spec and cwo_spec.loader
        cwo = _ilu.module_from_spec(cwo_spec)
        cwo_spec.loader.exec_module(cwo)

        for bad_t1 in (
            {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": False, "bh_fdr_q": 0.01, "perm_p": 0.002},
            {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": None, "bh_fdr_q": 0.01, "perm_p": 0.002},
            {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": True, "bh_fdr_q": 0.06, "perm_p": 0.01},
            {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": True, "bh_fdr_q": None, "perm_p": 0.01},
        ):
            errs: list[str] = []
            cwo._scan_recursive_invariants({"switches": {"S1": bad_t1}}, "t.json", errs, enforce_p30_accounting=True)
            self.assertTrue(any("TIER1_BYPASS_PER_UNIT_OR_FDR" in e for e in errs), (bad_t1, errs))

        ok_errs: list[str] = []
        cwo._scan_recursive_invariants(
            {
                "switches": {"S1": {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": True, "clears_pooled_floor": True, "bh_fdr_q": 0.02, "perm_p": 0.005}},
                "self_test": {"S_bad": {"call_status": "SHIFT_POSITIVE_TIER1", "clears_per_unit_floor": False}},
                "calibration_gate": {"n_unaccounted_units": 0, "n_unexpected_coord_sorted_suspects": 0},
            },
            "ok.json", ok_errs, enforce_p30_accounting=True,
        )
        self.assertEqual(ok_errs, [])

        acc_errs: list[str] = []
        cwo._scan_recursive_invariants(
            {"calibration_gate": {"n_unaccounted_units": 3, "n_unexpected_coord_sorted_suspects": 2}},
            "acc.json", acc_errs, enforce_p30_accounting=True,
        )
        self.assertTrue(any("UNACCOUNTED_UNITS_DETECTED" in e for e in acc_errs))
        self.assertTrue(any("UNRESOLVED_COORD_SORTED_SUSPECTS" in e for e in acc_errs))

        # Unified RAW_PYTHON_REPR_LEAK catches mid-string reprs while passing numeric matrices, Markdown links, & 3'-UTR!
        for bad_prose in (
            "Dropped: [('SRR1', 'hk')]",
            "Ids: ['SRR1', 'SRR2']",
            "Map: {'a': 1}",
            "Nested: [['SRR1']]",
        ):
            pe: list[str] = []
            cwo._scan_inline_py_repr_prose({"contradictions_and_exclusions": {"confounding_notes": [bad_prose]}}, "p.json", pe)
            self.assertTrue(any("RAW_PYTHON_REPR_LEAK" in e for e in pe), (bad_prose, pe))

        good_pe: list[str] = []
        cwo._scan_inline_py_repr_prose(
            {
                "contradictions_and_exclusions": {
                    "confounding_notes": [
                        "Zero-marginal table [[0, 12], [0, 8]] and interval [1.2e-5, 3.4e-4] on [3'-UTR, 5'-UTR] and [[STMN2]] link; [Brown's 2022 cohort].",
                    ]
                }
            },
            "good.json", good_pe,
        )
        self.assertEqual(good_pe, [])

    def test_download_ena_fastq_slice_disk_precheck_and_zlib_crc_unlink(self) -> None:
        rng = random.Random(20261222)
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            src_gz = td_p / "src.fastq.gz"
            _write_fastq_gz(src_gz, [_rand_dna(rng, 100) for _ in range(120)])
            raw_gz = src_gz.read_bytes()

            # 1. Disk floor check BEFORE opening `.part` leaves zero 0-byte `.part` litter
            dst_low = td_p / "low_disk.fastq.gz"
            with self.assertRaisesRegex(RuntimeError, "DISK_BELOW_SAFETY_FLOOR"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/SRR_LOW.fastq.gz",
                    dst_low,
                    target_mb=1.0,
                    disk_floor_gib=50.0,
                    _fetch_range_fn=lambda *_a: (206, {"Content-Range": f"bytes 0-{len(raw_gz)-1}/{len(raw_gz)}"}, raw_gz),
                    _disk_free_fn=lambda _p: 40 * (1024 ** 3),
                    _sleep_fn=lambda _s: None,
                )
            self.assertFalse((td_p / "low_disk.fastq.gz.part").exists())

            # 2. Full-file CRC corruption (`ZLIB_ERROR`) unlinks `.part` so Pass 2 retries cleanly
            corrupt_gz = bytearray(raw_gz)
            corrupt_gz[-8] ^= 0xFF  # flip CRC32 byte at trailer
            corrupt_bytes = bytes(corrupt_gz)
            dst_crc = td_p / "bad_crc.fastq.gz"
            with self.assertRaisesRegex(RuntimeError, "FULL_FILE_GZIP_INVALID: ZLIB_ERROR"):
                pa.download_ena_fastq_slice(
                    "https://ftp.sra.ebi.ac.uk/SRR_CRC.fastq.gz",
                    dst_crc,
                    target_mb=None,
                    full_file=True,
                    disk_floor_gib=50.0,
                    _fetch_range_fn=lambda _u, s, e, _t: (
                        206,
                        {"Content-Range": f"bytes {s}-{min(len(corrupt_bytes)-1, e if e is not None else len(corrupt_bytes)-1)}/{len(corrupt_bytes)}"},
                        corrupt_bytes[s : (e + 1 if e is not None else len(corrupt_bytes))],
                    ),
                    _disk_free_fn=lambda _p: 200 * (1024 ** 3),
                    _sleep_fn=lambda _s: None,
                )
            self.assertFalse((td_p / "bad_crc.fastq.gz.part").exists())

            # 3. Multi-member concatenated gzip passes `_verify_fastq_gz_integrity(..., require_eof=True)`
            multi_gz = td_p / "multi.fastq.gz"
            multi_gz.write_bytes(raw_gz + raw_gz)
            ok_m, reason_m = pa._verify_fastq_gz_integrity(multi_gz, require_eof=True)
            self.assertTrue(ok_m, reason_m)


if __name__ == "__main__":
    unittest.main()
