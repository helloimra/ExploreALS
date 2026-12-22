"""Unit tests for splice_design, gtf_splice_index, offtarget_scanner, alphagenome_polarity, and biosecurity regexes."""

from __future__ import annotations

import gzip
import io
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from tests._bootstrap import ensure_paths

ensure_paths()


class TestSpliceDesignAndBiosecurity(unittest.TestCase):
    def test_physiological_tm_and_ug8_bystander_sponge_penalty(self) -> None:
        from carbon_als.splice_design import duplex_tm_moe, duplex_tm_moe_physiological, score_target_intervals

        seq_18 = "UAGGGC" + "UUCUCU" + "GGAUCA"
        ug8_20 = ("UG" * 8) + "CCAA"
        tm_1m, _ = duplex_tm_moe(seq_18)
        tm_ph = duplex_tm_moe_physiological(seq_18)
        self.assertTrue(48.0 <= tm_ph <= 72.0)
        self.assertLess(tm_ph, tm_1m - 10.0)

        iss_hit = score_target_intervals("chr20", ("A" * 15) + seq_18 + ("A" * 15), list(range(100, 148)), "+", (18,), mode="INCLUDE_CONSTITUTIVE_EXON", feature_bounds_1b=(70, 80))
        ug8_hit = score_target_intervals("chr20", ("C" * 15) + ug8_20 + ("C" * 15), list(range(10, 60)), "+", (20,), mode="INCLUDE_EXON_UPSTREAM_UG", feature_bounds_1b=(75, 95))
        self.assertTrue(iss_hit and ug8_hit)
        self.assertTrue(ug8_hit[0]["wt_bystander_sponge_flag"])
        self.assertGreater(iss_hit[0]["composite_score"], ug8_hit[0]["composite_score"])

    def test_minus_strand_extraction_and_on_target_0mm_guard(self) -> None:
        from carbon_als.splice_design import assert_on_target_0mm_hit, extract_interval_sense_dna, genomic_to_premRNA

        plus_seq = "AACGTT" + "GGCCAA" + "TTGACC"
        exp_revcomp = "GGTCAA" + "TTGGCC" + "AACGTT"
        prem_m, coords_m = genomic_to_premRNA(plus_seq, "chr9", 1001, "-")
        self.assertEqual(extract_interval_sense_dna(dict(zip(coords_m, prem_m, strict=True)), 1001, 1018, "-"), exp_revcomp)
        prem_p, coords_p = genomic_to_premRNA(plus_seq, "chr2", 2001, "+")
        self.assertEqual(extract_interval_sense_dna(dict(zip(coords_p, prem_p, strict=True)), 2001, 2018, "+"), plus_seq)

        gg_ok = {"ungapped_hits": [{"chrom": "chr9", "grch38_start": 1001, "grch38_end": 1018, "strand": "-", "total_mismatches": 0}]}
        self.assertEqual(assert_on_target_0mm_hit(gg_ok, "chr9", 1001, 1018, "-", "chr9:1001-1018(-)"), 1)
        gg_bad = {"ungapped_hits": [{"chrom": "chr2", "grch38_start": 5000, "grch38_end": 5017, "strand": "+", "total_mismatches": 2}]}
        with self.assertRaises(AssertionError) as ctx:
            assert_on_target_0mm_hit(gg_bad, "chr9", 1001, 1018, "-", "chr9:1001-1018(-)")
        self.assertIn("ON_TARGET_SELF_HIT_MISSING", str(ctx.exception))

    def test_biosecurity_oligo_regex_14_15_nt_acgu_and_gapped_boundaries(self) -> None:
        from audit_public_sanitization import GAPPED_OLIGO_RE
        from phase3_gates import RAW_OLIGO_SEQ_RE

        self.assertIsNone(RAW_OLIGO_SEQ_RE.search("chr8:79616819-79616836(+) ENST00000392086.8"))
        # Strict 14-nt vs 15-nt boundary
        seq14 = ("ACGT" * 3) + "AC"
        seq15 = ("ACGT" * 3) + "ACG"
        rna15 = ("ACGU" * 3) + "ACG"
        self.assertIsNone(RAW_OLIGO_SEQ_RE.search(f"short {seq14} ok"))
        self.assertIsNotNone(RAW_OLIGO_SEQ_RE.search(f"raw {seq15} leak"))
        self.assertIsNotNone(RAW_OLIGO_SEQ_RE.search(f"raw {seq15.lower()} leak"))
        self.assertIsNotNone(RAW_OLIGO_SEQ_RE.search(f"rna {rna15} leak"))

        # Gapped oligomer smuggling (hyphen / space / pipe separated >=15 nt vs 14 nt)
        gapped14 = "-".join(list(seq14))
        gapped15 = "-".join(list(seq15))
        spaced15 = " ".join(list(rna15.lower()))
        self.assertIsNone(GAPPED_OLIGO_RE.search(f"short {gapped14} ok"))
        self.assertIsNotNone(GAPPED_OLIGO_RE.search(f"smuggled {gapped15} leak"))
        self.assertIsNotNone(GAPPED_OLIGO_RE.search(f"smuggled {spaced15} leak"))


class TestGTFSpliceIndexAndOfftargetScanner(unittest.TestCase):
    def test_gtf_splice_index_plus_minus_strands_and_single_exon(self) -> None:
        from carbon_als.gtf_splice_index import load_gencode_comprehensive_index, load_gencode_gtf_index, min_dist_to_sorted_points

        self.assertEqual(min_dist_to_sorted_points(105, 122, []), 999_999)
        self.assertEqual(min_dist_to_sorted_points(105, 122, [100, 200]), 5)
        self.assertEqual(min_dist_to_sorted_points(95, 110, [100, 200]), 0)
        self.assertEqual(min_dist_to_sorted_points(250, 260, [100, 200]), 50)

        gtf_lines = [
            "# synthetic GENCODE GTF",
            # Plus-strand 2-exon gene: exon1=100..199 (100bp, CDS 120..199), exon2=300..399 (100bp, CDS 300..350)
            'chr1\tHAVANA\tgene\t100\t399\t.\t+\t.\tgene_id "ENSG0001.1"; gene_type "protein_coding"; gene_name "PLUSG";',
            'chr1\tHAVANA\texon\t100\t199\t.\t+\t.\tgene_id "ENSG0001.1"; transcript_id "ENST0001.1"; gene_type "protein_coding"; gene_name "PLUSG";',
            'chr1\tHAVANA\texon\t300\t399\t.\t+\t.\tgene_id "ENSG0001.1"; transcript_id "ENST0001.1"; gene_type "protein_coding"; gene_name "PLUSG";',
            'chr1\tHAVANA\tCDS\t120\t199\t.\t+\t0\tgene_id "ENSG0001.1"; transcript_id "ENST0001.1"; gene_type "protein_coding"; gene_name "PLUSG";',
            'chr1\tHAVANA\tCDS\t300\t350\t.\t+\t0\tgene_id "ENSG0001.1"; transcript_id "ENST0001.1"; gene_type "protein_coding"; gene_name "PLUSG";',
            # Minus-strand 2-exon gene: 5'-exon=500..599 (100bp, CDS 500..569), 3'-exon=200..299 (100bp, CDS 250..299)
            'chr2\tHAVANA\tgene\t200\t599\t.\t-\t.\tgene_id "ENSG0002.2"; gene_type "protein_coding"; gene_name "MING";',
            'chr2\tHAVANA\texon\t200\t299\t.\t-\t.\tgene_id "ENSG0002.2"; transcript_id "ENST0002.2"; gene_type "protein_coding"; gene_name "MING";',
            'chr2\tHAVANA\texon\t500\t599\t.\t-\t.\tgene_id "ENSG0002.2"; transcript_id "ENST0002.2"; gene_type "protein_coding"; gene_name "MING";',
            'chr2\tHAVANA\tCDS\t500\t569\t.\t-\t0\tgene_id "ENSG0002.2"; transcript_id "ENST0002.2"; gene_type "protein_coding"; gene_name "MING";',
            'chr2\tHAVANA\tCDS\t250\t299\t.\t-\t0\tgene_id "ENSG0002.2"; transcript_id "ENST0002.2"; gene_type "protein_coding"; gene_name "MING";',
            # Single-exon lncRNA: no internal splice boundaries, no EEJs
            'chr3\tHAVANA\tgene\t1000\t1500\t.\t+\t.\tgene_id "ENSG0003.1"; gene_type "lncRNA"; gene_name "SINGLE";',
            'chr3\tHAVANA\texon\t1000\t1500\t.\t+\t.\tgene_id "ENSG0003.1"; transcript_id "ENST0003.1"; gene_type "lncRNA"; gene_name "SINGLE";',
        ]
        with tempfile.TemporaryDirectory() as td:
            gtf_gz = Path(td) / "syn.gtf.gz"
            with gzip.open(gtf_gz, "wt", encoding="utf-8") as fh:
                fh.write("\n".join(gtf_lines) + "\n")

            comp = load_gencode_comprehensive_index(gtf_gz)
            # Internal splice sites strictly exclude TSS/TES
            self.assertEqual(comp["internal_ss_by_gene"][("ENSG0001", "PLUSG")], [199, 300])
            self.assertEqual(comp["internal_ss_by_gene"][("ENSG0002", "MING")], [299, 500])
            self.assertNotIn(("ENSG0003", "SINGLE"), comp["internal_ss_by_gene"])

            # Plus-strand mRNA offsets: EEJ at 100; CDS starts at 120-100=20, ends at 100+(350-300+1)=151
            self.assertEqual(comp["tx_mrna_map"]["ENST0001"], {"eej_offsets": [100], "cds_start": 20, "cds_end": 151})
            # Minus-strand 5'->3' mRNA offsets: exon 500..599 first -> CDS 569..500 is 30..100; exon 200..299 next -> CDS 299..250 is 100..150
            self.assertEqual(comp["tx_mrna_map"]["ENST0002"], {"eej_offsets": [100], "cds_start": 30, "cds_end": 150})
            self.assertEqual(comp["tx_mrna_map"]["ENST0003"], {"eej_offsets": [], "cds_start": None, "cds_end": None})

            genes_by_cs, by_sym = load_gencode_gtf_index(gtf_gz)
            self.assertEqual(by_sym["PLUSG"], [199, 300])
            self.assertEqual(by_sym["MING"], [299, 500])
            self.assertEqual(len(genes_by_cs[("chr1", "+")]), 1)

    def test_offtarget_primitives_bulges_sub18_gapmer_and_clip(self) -> None:
        from carbon_als.offtarget_scanner import (
            classify_oligo_offtarget_status,
            classify_spliced_hit_region,
            count_mismatch_and_wobble,
            deduplicate_sub18_0mm_hits,
            detect_internal_1nt_bulge,
            load_kozareva_clip_index,
            score_kozareva_clip,
            split_pigeonhole_3seeds,
        )

        seeds18 = split_pigeonhole_3seeds(("ACGT" * 4) + "AC")
        self.assertEqual([len(s) for _, s in seeds18], [6, 6, 6])
        self.assertEqual(count_mismatch_and_wobble("CAG", "TGG"), (2, 2, 0))
        self.assertEqual(count_mismatch_and_wobble("CAG", "CAA"), (1, 0, 1))

        q_b = ("AACCGGTT" * 2) + "AA"
        self.assertEqual(detect_internal_1nt_bulge(q_b, q_b[:9] + "G" + q_b[9:], 0), ("RNA_BULGE_1NT", 19))
        self.assertEqual(detect_internal_1nt_bulge(q_b, q_b[:8] + q_b[9:], 0), ("SSO_BULGE_1NT", 17))
        self.assertIsNone(detect_internal_1nt_bulge(q_b, "G" + q_b, 0))

        self.assertEqual(classify_spliced_hit_region(90, 108, {"eej_offsets": [100], "cds_start": 30, "cds_end": 500}), (0, "EEJ_LE50NT", True))
        self.assertEqual(classify_spliced_hit_region(12, 30, {"eej_offsets": [200], "cds_start": 25, "cds_end": 500}), (170, "UTR5_OR_AUG_LE25NT", True))
        self.assertEqual(classify_spliced_hit_region(600, 618, {"eej_offsets": [200], "cds_start": 25, "cds_end": 500}), (400, "UTR3_GT50EEJ", False))

        s18_raw = [
            {"gene_symbol": "KIF1A", "biotype": "protein_coding", "total_mismatches": 0, "hit_coord": "chr2:240750100-240750117(-)", "dist_to_splice_boundary_bp": 999, "sub18_interval": "chr20:63442599-63442616(-)"},
            {"gene_symbol": "KIF1A", "biotype": "protein_coding", "total_mismatches": 0, "hit_coord": "chr2:240750101-240750118(-)", "dist_to_splice_boundary_bp": 998, "sub18_interval": "chr20:63442598-63442615(-)"},
            {"gene_symbol": "LINC01173", "biotype": "lncRNA", "total_mismatches": 0, "hit_coord": "chr1:1000-1017(+)", "dist_to_splice_boundary_bp": 457, "sub18_interval": "chr20:63442599-63442616(-)"},
        ]
        s18_ded = deduplicate_sub18_0mm_hits(s18_raw, merge_bp=25)
        self.assertEqual((len(s18_ded), s18_ded[0]["gene_symbol"], s18_ded[0]["n_overlapping_sub18_windows"], s18_ded[0]["dist_bp"]), (2, "KIF1A", 2, 998))

        self.assertEqual(classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=s18_ded)["offtarget_safety_status"], "FAIL_SUB18_0MM_PC_CORE")
        self.assertEqual(classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=s18_ded, collapse_sub18_to_4enum=True)["offtarget_safety_status"], "FAIL_EXACT_0MM_OFFTARGET")
        self.assertEqual(classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=[s18_ded[1]])["offtarget_safety_status"], "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED")

        pm_gap = {"CTNNB1": {"gene_symbol": "CTNNB1", "biotype": "protein_coding", "total_mismatches": 2, "destabilizing_mismatches": 2, "dist_to_splice_boundary_bp": 158, "steric_active_region": False}}
        cns_g = {"CTNNB1": {"max_cns_ctrl_log2cpm": 5.5}}
        cst_g = {"CTNNB1": {"pLI": 1.0, "loeuf": 0.139}}
        self.assertEqual(classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits=pm_gap, cns_expr_map=cns_g, constraint_map=cst_g, is_gapmer=False)["offtarget_safety_status"], "PASS_CLEAN_GE2MM")
        c_gap = classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits=pm_gap, cns_expr_map=cns_g, constraint_map=cst_g, is_gapmer=True)
        self.assertEqual(c_gap["offtarget_safety_status"], "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL")
        self.assertTrue(any("CTNNB1" in h for h in c_gap["flagged_constrained_neuronal_hits"]))

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            clip_tsv = root / "mock_clip.txt"
            clip_tsv.write_text("PeakID\tChr\tStart\tEnd\tStrand\np1\tchr2\t1000\t1020\t+\np2\tchr2\t1015\t1035\t+\np3\tchr2\t1000\t1020\t+\n", encoding="utf-8")
            cidx = load_kozareva_clip_index(clip_tsv)
            self.assertEqual(len(cidx[("chr2", "+")]["unique_entries"]), 2)
            self.assertEqual(cidx[("chr2", "+")]["merged_footprints"], [(1000, 1035, 2)])
            self.assertEqual(score_kozareva_clip(cidx, "chr2", 1020, 1039, "+")["wt_tdp43_clip_flag"], "CORE_TDP43_CLIP_OVERLAP_EVICTION_RISK")
            self.assertEqual(score_kozareva_clip(cidx, "chr2", 1046, 1065, "+")["wt_tdp43_clip_flag"], "FLANK_15BP_TDP43_CLIP_PROXIMITY_CAUTION")
            self.assertEqual(score_kozareva_clip(cidx, "chr2", 1070, 1089, "+")["wt_tdp43_clip_flag"], "DISTAL_16_100BP_CLIP_CLEAN_CORE")
            self.assertEqual(score_kozareva_clip(cidx, "chr2", 1200, 1219, "+")["wt_tdp43_clip_flag"], "CLIP_FREE_100BP")
            self.assertEqual(score_kozareva_clip(cidx, "chr2", 1020, 1039, "-")["wt_tdp43_clip_flag"], "CLIP_FREE_100BP")

            bad_clip = root / "bad_clip.txt"
            bad_clip.write_text("c1\tc2\nchr1\t100\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_kozareva_clip_index(bad_clip)

    def test_scan_gencode_spliced_transcriptome_synthetic_fasta_loop(self) -> None:
        from carbon_als.offtarget_scanner import parse_gencode_fasta_header, scan_gencode_spliced_transcriptome

        hdr = ">ENST00000123456.4|ENSG00000654321.2|OTTHUMG1|OTTHUMT1|OFFG-201|OFFG|120|protein_coding|MANE_Select|"
        self.assertEqual(parse_gencode_fasta_header(hdr), ("ENST00000123456", "ENSG00000654321", "OFFG", "protein_coding", True))

        # Assemble 20-nt query without a >=15-nt raw literal in source
        q20 = "ACGTTA" + "CGGCTA" + "ATCGGT" + "CA"
        pad_l = "TTTTTTTT" + "TTTTTTTT"
        pad_r = "CCCCCCCC" + "CCCCCCCC"
        # 1) On-target gene (must be excluded from off-target hits)
        # 2) 1-mm hit in OFF1
        q20_1mm = q20[:10] + "A" + q20[11:]
        # 3) 1-nt RNA bulge hit in OFF2
        q20_bulge = q20[:10] + "G" + q20[10:]
        # 4) Exact 18-nt sub-core hit in OFF3 (2 mismatches at ends outside the middle 18-mer)
        q20_sub18 = "TT" + q20[1:19] + "TT"

        fasta_txt = "\n".join(
            [
                ">ENST0001.1|ENSG0001.1|-|-|ON_T-201|ON_T|52|protein_coding|MANE_Select|",
                pad_l + q20 + pad_r,
                ">ENST0002.1|ENSG0002.1|-|-|OFF1-201|OFF1|52|protein_coding|MANE_Select|",
                pad_l + q20_1mm + pad_r,
                ">ENST0003.1|ENSG0003.1|-|-|OFF2-201|OFF2|53|protein_coding||",
                pad_l + q20_bulge + pad_r,
                ">ENST0004.1|ENSG0004.1|-|-|OFF3-201|OFF3|54|protein_coding||",
                pad_l + q20_sub18 + pad_r,
            ]
        ) + "\n"

        tx_map = {
            "ENST0002": {"eej_offsets": [25], "cds_start": 5, "cds_end": 45},
            "ENST0003": {"eej_offsets": [25], "cds_start": 5, "cds_end": 45},
            "ENST0004": {"eej_offsets": [25], "cds_start": 5, "cds_end": 45},
        }
        with tempfile.TemporaryDirectory() as td:
            fa_gz = Path(td) / "syn_gencode.fa.gz"
            with gzip.open(fa_gz, "wt", encoding="utf-8") as fh:
                fh.write(fasta_txt)

            best, bulges, sub18, n_tx = scan_gencode_spliced_transcriptome(
                fa_gz,
                [{"interval_id": "iv1", "gene_symbol": "ON_T", "sense_dna": q20}],
                tx_mrna_map=tx_map,
                gene_biotype_by_id={"ENSG0002": "protein_coding", "ENSG0003": "protein_coding", "ENSG0004": "protein_coding"},
                return_extended=True,
            )
            self.assertEqual(n_tx, 4)
            self.assertNotIn("ON_T", best["iv1"])
            self.assertEqual(best["iv1"]["OFF1"]["total_mismatches"], 1)
            self.assertTrue(best["iv1"]["OFF1"]["steric_active_region"])
            self.assertEqual(bulges["iv1"]["OFF2"]["bulge_type"], "RNA_BULGE_1NT")
            self.assertEqual(sub18["iv1"]["OFF3"]["sub18_mismatches"], 0)


class TestAlphaGenomePolarity(unittest.TestCase):
    def test_dinucleotides_window_sizing_polarity_concordance_and_strict_json(self) -> None:
        from carbon_als.alphagenome_polarity import (
            assert_splice_dinucleotide,
            classify_variant_polarity,
            select_window_length,
            strict_json_dumps,
            summarize_position_concordance,
        )

        ref_m = {100: "T", 101: "G", 102: "A", 103: "C", 104: "T"}
        self.assertEqual(assert_splice_dinucleotide(ref_m, 103, "-", "5SS_GT_B1", "valid_minus_gt"), "GT")
        self.assertEqual(assert_splice_dinucleotide(ref_m, 104, "-", "3SS_AG_B1", "valid_minus_ag"), "AG")
        for bad_call in (
            lambda: assert_splice_dinucleotide(ref_m, 101, "-", "5SS_GT_B1", "prune2_ac_bug"),
            lambda: assert_splice_dinucleotide({207: "C", 208: "G"}, 207, "+", "3SS_AG_B1", "celf5_cg_bug"),
        ):
            with self.assertRaises(ValueError) as ctx:
                bad_call()
            self.assertIn("SPLICE_DINUCLEOTIDE_MISMATCH", str(ctx.exception))

        wlen, ws, we = select_window_length(4005202, 4151179)
        self.assertEqual(wlen, 524_288)
        self.assertTrue(ws < 4005202 and we > 4151179)

        self.assertEqual(classify_variant_polarity(None, 0.0, 0.0, [], canonical_in_window=False)["polarity"], "CANONICAL_JUNCTION_UNMEASURED_OUT_OF_WINDOW")
        p_pos = classify_variant_polarity(-95.0, 0.45, -0.92, [{"delta": 0.65, "ref": 0.01}])
        self.assertEqual(p_pos["polarity"], "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING")
        self.assertTrue(p_pos["with_secondary_cryptic_activation"])
        p_micro = classify_variant_polarity(+250.0, 0.01, -0.01, [], protected_pcts={"microexon_9bp": -32.0})
        self.assertEqual(p_micro["polarity"], "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING")
        self.assertTrue(p_micro["protected_junction_disrupted"])

        c_art = summarize_position_concordance(
            [{"polarity_mn": "WT_CANONICAL_SAFE_NEUTRAL"}, {"polarity_mn": "WT_CANONICAL_SAFE_NEUTRAL"}, {"polarity_mn": "GAINS_CRYPTIC_SPLICE_SITE_OR_JUNCTION"}]
        )
        self.assertEqual((c_art["concordance_class"], c_art["valid_for_wt_sso_safety"]), ("SINGLE_ALLELE_DE_NOVO_SITE_ARTIFACT", False))
        c_ok = summarize_position_concordance([{"polarity_mn": "ENHANCES_CANONICAL_SPLICING"}] * 3)
        self.assertEqual((c_ok["concordance_class"], c_ok["valid_for_wt_sso_safety"]), ("CONCORDANT_3OF3_ENHANCES_WT", True))

        j_clean = strict_json_dumps({"x": float("nan"), "y": 1.5})
        self.assertIn("null", j_clean)
        self.assertNotIn("NaN", j_clean)
        with self.assertRaises(AssertionError) as ctx_bio:
            strict_json_dumps({"leak": "ACGT" * 4})
        self.assertIn("BIOSECURITY_GUARD_TRIGGERED", str(ctx_bio.exception))

    def test_strict_strand_filter_junction_parser_and_analyze_locus_mock(self) -> None:
        from carbon_als import alphagenome_polarity as agp

        class _MockJunc:
            def __init__(self, start: int, end: int, strand: str) -> None:
                self.start, self.end, self.strand = start, end, strand

        class _MockTrack:
            def __init__(self, metadata: pd.DataFrame, values: np.ndarray, junctions: list[_MockJunc] | None = None) -> None:
                self.metadata = metadata
                self.values = values
                self.junctions = junctions or []

            def filter_tracks(self, mask: np.ndarray) -> _MockTrack:
                idx = np.flatnonzero(mask)
                sub_vals = self.values[:, idx] if self.values.ndim == 2 else self.values
                return _MockTrack(self.metadata.iloc[idx].reset_index(drop=True), sub_vals, self.junctions)

        # Bug regression guard: when only opposite-strand tracks exist for curie, filter MUST return None (never silently fall back!)
        md_opp = pd.DataFrame({"ontology_curie": ["CL:0000100"], "strand": ["-"]})
        tr_opp = _MockTrack(md_opp, np.ones((10, 1)))
        self.assertIsNone(agp.filter_track_by_ontology_strand(tr_opp, "CL:0000100", "+"))
        self.assertIsNotNone(agp.filter_track_by_ontology_strand(tr_opp, "CL:0000100", "-"))

        # Unstranded '.' track is accepted for either strand
        md_dot = pd.DataFrame({"ontology_curie": ["CL:0000100"], "strand": ["."]})
        tr_dot = _MockTrack(md_dot, np.ones((2, 1)), junctions=[_MockJunc(1000, 1500, "+"), _MockJunc(1100, 1400, "+")])
        jdf = agp.parse_junction_df(tr_dot, "CL:0000100", "+")
        self.assertEqual(len(jdf), 2)

        loc_df = pd.DataFrame([{"start": 999, "end": 1500, "strand": "+", "score_ref": 0.80, "score_alt": 0.40, "delta": -0.40}])
        rec = agp._extract_junction_record(loc_df, 1000, 1500)
        assert rec is not None
        self.assertEqual((rec["ref"], rec["alt"], rec["rel_pct_change"]), (0.8, 0.4, -50.0))

        # End-to-end analyze_locus with mocked alphagenome modules and model
        fake_genome = types.ModuleType("alphagenome.data.genome")
        fake_genome.Interval = lambda c, s, e: types.SimpleNamespace(chrom=c, start=s, end=e)  # type: ignore[attr-defined]
        fake_genome.Variant = lambda c, p, r, a: types.SimpleNamespace(chrom=c, pos=p, ref=r, alt=a)  # type: ignore[attr-defined]
        fake_data = types.ModuleType("alphagenome.data")
        fake_data.genome = fake_genome  # type: ignore[attr-defined]
        fake_dna = types.ModuleType("alphagenome.models.v1.dna_client")
        fake_dna.OutputType = types.SimpleNamespace(SPLICE_JUNCTIONS="SJ", SPLICE_SITE_USAGE="SSU", RNA_SEQ="RNA")  # type: ignore[attr-defined]
        fake_v1 = types.ModuleType("alphagenome.models.v1")
        fake_v1.dna_client = fake_dna  # type: ignore[attr-defined]
        fake_models = types.ModuleType("alphagenome.models")
        fake_models.v1 = fake_v1  # type: ignore[attr-defined]
        fake_ag = types.ModuleType("alphagenome")
        fake_ag.data = fake_data  # type: ignore[attr-defined]
        fake_ag.models = fake_models  # type: ignore[attr-defined]

        class _MockModel:
            def predict_variant(self, interval, variant, requested_outputs, ontology_terms):
                md_j = pd.DataFrame({"ontology_curie": ["CL:0000100"], "strand": ["+"]})
                juncs = [_MockJunc(50_000, 51_000, "+")]
                ref_j = _MockTrack(md_j, np.array([[0.80]]), juncs)
                alt_j = _MockTrack(md_j, np.array([[0.80]]), juncs)
                n_bp = interval.end - interval.start
                ref_ssu = _MockTrack(md_j, np.zeros((n_bp, 1), dtype=np.float32))
                alt_ssu = _MockTrack(md_j, np.zeros((n_bp, 1), dtype=np.float32))
                return types.SimpleNamespace(
                    reference=types.SimpleNamespace(splice_junctions=ref_j, splice_site_usage=ref_ssu, rna_seq=None),
                    alternate=types.SimpleNamespace(splice_junctions=alt_j, splice_site_usage=alt_ssu, rna_seq=None),
                )

        fake_mods = {
            "alphagenome": fake_ag,
            "alphagenome.data": fake_data,
            "alphagenome.data.genome": fake_genome,
            "alphagenome.models": fake_models,
            "alphagenome.models.v1": fake_v1,
            "alphagenome.models.v1.dna_client": fake_dna,
        }
        ref_win = {p: b for p, b in zip(range(50_098, 50_104), "AGGTCA")}
        with mock.patch.dict(sys.modules, fake_mods), mock.patch.object(agp, "fetch_transient_ref_window", return_value=ref_win):
            with redirect_stdout(io.StringIO()):
                out = agp.analyze_locus(
                    _MockModel(),
                    "SYN_GENE",
                    {
                        "chrom": "chr1",
                        "cnum": "1",
                        "strand": "+",
                        "intron_start": 50_000,
                        "intron_end": 51_000,
                        "peak_positions": [(50_100, "donor_ctrl", "5SS_GT_B1")],
                    },
                    ontologies=(("CL:0000100", "motor_neuron"),),
                    include_rna_seq=False,
                )
        self.assertTrue(out["canonical_in_window"])
        self.assertEqual(out["perturbation_audit"][0]["verified_motif"], "GT")
        self.assertEqual(len(out["perturbation_audit"][0]["alleles"]), 3)
        self.assertEqual(out["perturbation_audit"][0]["concordance"]["concordance_class"], "WT_TDP43_REPLETION_NEUTRAL_SAFETY_ONLY")

    def test_post_wave6b_offtarget_sentinel_scope_and_ortholog_biophysics(self) -> None:
        import json
        import re
        from carbon_als.gtf_splice_index import SINGLE_EXON_SENTINEL_NT
        from carbon_als.offtarget_scanner import (
            analyze_ortholog_oligo_mismatches,
            classify_oligo_offtarget_status,
            format_eej_distance,
        )

        # 1. format_eej_distance: single-exon sentinel vs real megabase neuronal pre-mRNA introns
        self.assertEqual(SINGLE_EXON_SENTINEL_NT, 999_999)
        self.assertEqual(format_eej_distance(12), "12nt")
        self.assertEqual(format_eej_distance(None), "NA_SINGLE_EXON")
        self.assertEqual(format_eej_distance(999_999, layer="spliced"), "NA_SINGLE_EXON")
        self.assertEqual(format_eej_distance(999_999, layer="premRNA"), "NA_SINGLE_EXON")
        self.assertEqual(format_eej_distance(1_250_000, layer="premRNA"), "1250000nt")
        with self.assertRaises(ValueError):
            format_eej_distance(True)

        # 2. Single-exon 2-mm spliced gapmer hit is caught (L347 fix) and formatted without 999999nt (L352 fix)
        sp_single_exon = {
            "SOX2": {
                "gene_symbol": "SOX2",
                "biotype": "protein_coding",
                "total_mismatches": 2,
                "destabilizing_mismatches": 2,
                "dist_to_eej_nt": 999_999,
                "steric_active_region": False,
            }
        }
        cns_m = {"SOX2": {"max_cns_ctrl_log2cpm": 4.2}}
        cst_m = {"SOX2": {"pLI": 0.99, "loeuf": 0.18}}
        res_gap = classify_oligo_offtarget_status(
            spliced_hits=sp_single_exon,
            premRNA_hits={},
            cns_expr_map=cns_m,
            constraint_map=cst_m,
            is_gapmer=True,
            premRNA_scanned=False,
        )
        self.assertEqual(res_gap["offtarget_safety_status"], "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL")
        self.assertEqual(res_gap["caution_trigger_genes"], ["SOX2"])
        self.assertTrue(any("d=NA_SINGLE_EXON" in h for h in res_gap["flagged_constrained_neuronal_hits"]))
        self.assertFalse(any("999999" in h for h in res_gap["flagged_constrained_neuronal_hits"]))
        self.assertEqual(res_gap["scan_scope_audit"]["premRNA_scan_status"], "NOT_SCANNED")
        self.assertTrue(res_gap["scan_scope_audit"]["premRNA_scanned_explicit"])
        self.assertTrue(res_gap["scan_scope_audit"]["cns_constraint_filter_enabled"])
        self.assertTrue(all(v is not None for v in res_gap["scan_scope_audit"].values()))

        # PASS invariant + premRNA_scanned contradiction fail-loud
        res_pass = classify_oligo_offtarget_status(spliced_hits={}, premRNA_hits={})
        self.assertEqual(res_pass["offtarget_safety_status"], "PASS_CLEAN_GE2MM")
        self.assertEqual(res_pass["caution_trigger_genes"], [])
        self.assertEqual(res_pass["scan_scope_audit"]["premRNA_scan_status"], "UNDECLARED_EMPTY")
        self.assertFalse(res_pass["scan_scope_audit"]["cns_constraint_filter_enabled"])
        with self.assertRaises(ValueError):
            classify_oligo_offtarget_status(
                spliced_hits={},
                premRNA_hits={"G1": {"gene_symbol": "G1", "total_mismatches": 1}},
                premRNA_scanned=False,
            )

        # 3. analyze_ortholog_oligo_mismatches: biosecurity (zero >=15-nt raw DNA) + biophysics across modalities
        seq_guard_re = re.compile(r"[ACGTU]{15,}")
        q_20 = "AACCGGTTAACCGGTTAACC"  # 20 nt synthetic pattern
        r_exact = analyze_ortholog_oligo_mismatches(q_20, "TT" + q_20 + "GG" + q_20, intended_modality="STERIC_SSO")
        self.assertEqual(r_exact["cross_species_status"], "EXACT_0MM_CONSERVED")
        self.assertEqual(r_exact["n_tied_best_sites"], 2)
        self.assertIsNone(seq_guard_re.search(json.dumps(r_exact)))

        # G:U wobble-only conservation (C->T and A->G in sense DNA -> G:U / U:G RNA-SSO wobbles)
        q_wob = "G" + q_20[1:3] + "T" + q_20[4:]
        r_wob = analyze_ortholog_oligo_mismatches(q_20, q_wob, intended_modality="STERIC_SSO")
        self.assertEqual(r_wob["cross_species_status"], "WOBBLE_ONLY_CONSERVED")
        self.assertEqual(r_wob["gu_wobble_pairs"], 2)
        self.assertEqual(r_wob["destabilizing_mismatches"], 0)
        self.assertIsNone(seq_guard_re.search(json.dumps(r_wob)))

        # RNase H1 gapmer central gap vs wing classification
        o_gap = q_20[:10] + "G" + q_20[11:]  # pos 11 (1-based) in central gap (C->G destabilizing)
        r_gm = analyze_ortholog_oligo_mismatches(q_20, o_gap, intended_modality="RNASE_H1_GAPMER", wing_len=5)
        self.assertEqual(r_gm["cross_species_status"], "SINGLE_DESTABILIZING_MM")
        self.assertEqual(r_gm["n_gap_mismatches"], 1)
        self.assertEqual(r_gm["n_wing_mismatches"], 0)
        self.assertEqual(r_gm["mismatch_details"][0]["position_class"], "CENTRAL_GAP")
        self.assertIsNone(seq_guard_re.search(json.dumps(r_gm)))

        # Assembly gap N -> UNRESOLVED_ASSEMBLY_GAP
        o_ngap = q_20[:8] + "N" + q_20[9:]
        r_ng = analyze_ortholog_oligo_mismatches(q_20, o_ngap, intended_modality="AAV_U7_SNRNA")
        self.assertEqual(r_ng["cross_species_status"], "UNRESOLVED_ASSEMBLY_GAP")
        self.assertEqual(r_ng["n_ambiguous_n_bases"], 1)
        self.assertIsNone(seq_guard_re.search(json.dumps(r_ng)))

        # 1-nt internal RNA bulge rescue when substitution mismatches >= 2
        o_bulge = q_20[:10] + "T" + q_20[10:]
        r_bg = analyze_ortholog_oligo_mismatches(q_20, o_bulge, intended_modality="STERIC_SSO")
        self.assertTrue(r_bg["has_1nt_indel_bulge_match"])
        self.assertEqual(r_bg["bulge_match_type"], "RNA_BULGE_1NT")
        self.assertEqual(r_bg["cross_species_status"], "CONSERVED_1NT_BULGE_MATCH")
        self.assertIsNone(seq_guard_re.search(json.dumps(r_bg)))

        with self.assertRaises(ValueError):
            analyze_ortholog_oligo_mismatches(q_20, q_20, intended_modality="SIRNA_UNKNOWN")
        with self.assertRaises(ValueError):
            analyze_ortholog_oligo_mismatches("ACGTACGT", q_20)


if __name__ == "__main__":
    unittest.main()
