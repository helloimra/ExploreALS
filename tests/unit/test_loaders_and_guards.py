"""Unit tests for carbon_als.loaders guards and carbon_als.io_guards helpers."""

from __future__ import annotations

import gzip
import json
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from tests._bootstrap import HAS_H5PY, ROOT, ensure_paths, skip_unless_tag

ensure_paths()


class _FakeH5Dataset:
    """Minimal pure-Python stand-in for an h5py.Dataset to test read_h5ad_obs_column without h5py."""

    def __init__(self, values: np.ndarray) -> None:
        self._arr = np.asarray(values)

    def __getitem__(self, item: object) -> np.ndarray:
        return self._arr[item]


class _FakeH5Group(dict):
    """Minimal pure-Python stand-in for an h5py.Group (exposes .keys() and __getitem__)."""


class TestLoaderGuards(unittest.TestCase):
    def test_unique_donors_guard(self) -> None:
        from carbon_als.loaders import assert_unique_donors

        assert_unique_donors(["Donor1", "Donor2", "Donor3"], "unit_test_ok")
        with self.assertRaises(AssertionError) as ctx:
            assert_unique_donors(["Donor1", "Donor2", "Donor1"], "unit_test")
        self.assertIn("PSEUDOREPLICATION BLOCKED", str(ctx.exception))

    def test_modality_guard_positive_and_negative(self) -> None:
        from carbon_als.loaders import assert_modality

        assert_modality("RNA_SPLICING_MAJIQ", "unit_test_ok")
        assert_modality("PROTEOMICS_DIA", "unit_test_ok")
        with self.assertRaises(ValueError):
            assert_modality("FAKE_ASSAY", "unit_test")

    def test_1based_exon_coords_guard(self) -> None:
        from carbon_als.loaders import assert_1based_exon_coords

        self.assertEqual(assert_1based_exon_coords(63442406, 63442531, 63442406, 63442531, "KCNQ2_Ex5"), 126)
        with self.assertRaises(AssertionError) as ctx_start:
            assert_1based_exon_coords(63442405, 63442531, 63442406, 63442531, "KCNQ2_Ex5")
        self.assertIn("ZERO_BASED_BED_OFFSET_BLOCKED", str(ctx_start.exception))
        with self.assertRaises(AssertionError):
            assert_1based_exon_coords(63442406, 63442530, 63442406, 63442531, "KCNQ2_Ex5")

    def test_https_only_structural_downloader_blocks_insecure_schemes(self) -> None:
        from carbon_als.loaders import download_https_structure

        for bad_url in (
            "ftp://ftp.wwpdb.org/pub/pdb/data/structures/all/mmCIF/7cr2.cif.gz",
            "http://files.rcsb.org/download/7CR2.cif",
        ):
            with self.assertRaises(ValueError) as ctx:
                download_https_structure(bad_url, ROOT / "tmp_unused.cif")
            self.assertIn("FTP_OR_INSECURE_URL_BLOCKED", str(ctx.exception))

    def test_audit_external_table_integrity_and_depth_outliers(self) -> None:
        from carbon_als.loaders import audit_external_table_integrity, flag_relative_depth_outliers

        df_good = pd.DataFrame(
            {
                "Acc": ["P43490", "Q6SZW1", "P09874", "P42224"],
                "Gene": ["NAMPT", "SARM1", "PARP1", "STAT1"],
                "Desc": ["NAMPT GN=NAMPT", "SARM1 GN=SARM1", "PARP1 GN=PARP1", "STAT1 GN=STAT1"],
                "neg_log10_p": [3.2, 2.1, 1.4, 0.4],
                "CD8_T": [100, 120, 90, 80],
                "CD4_T": [50, 60, 45, 40],
            }
        )
        ok = audit_external_table_integrity(
            df_good,
            "test_good",
            id_col="Acc",
            gene_col="Gene",
            desc_col="Desc",
            sentinels={"NAMPT": "P43490", "SARM1": "Q6SZW1"},
            p_col="neg_log10_p",
            is_neg_log10_p=True,
            strict_p_hygiene=True,
            count_cols=["CD8_T", "CD4_T"],
        )
        self.assertEqual(ok["sentinels_matched"], 2)
        self.assertFalse(ok["p_col_audit"]["suspected_bh_q_mislabeled_as_p"])

        df_bad_id = df_good.copy()
        df_bad_id.loc[0, "Acc"] = "Q9UMX0"
        with self.assertRaises(AssertionError) as ctx_id:
            audit_external_table_integrity(df_bad_id, "test_bad_id", id_col="Acc", gene_col="Gene", sentinels={"NAMPT": "P43490"})
        self.assertIn("EXTERNAL_TABLE_ID_MISALIGNMENT", str(ctx_id.exception))

        df_bad_q = df_good.copy()
        df_bad_q["neg_log10_p"] = [0.0, 0.0, 0.0, 0.05]
        q_aud = audit_external_table_integrity(df_bad_q, "test_bad_q", p_col="neg_log10_p", is_neg_log10_p=True)
        self.assertTrue(q_aud["p_col_audit"]["suspected_bh_q_mislabeled_as_p"])

        with self.assertRaises(ValueError) as ctx_pct:
            audit_external_table_integrity(df_good, "test_bad_pct", count_cols=["CD8_T", "% CD8"])
        self.assertIn("NON_COUNT_SUMMARY_COLUMN_IN_SUM", str(ctx_pct.exception))

        dep = flag_relative_depth_outliers(
            [1_500_000, 2_100_000, 14_990, 1_800_000],
            size_factors=[1.05, 1.25, 0.0163, 1.12],
            donor_ids=["HC_1", "HC_3", "HC_2", "HC_4"],
        )
        self.assertTrue(dep["has_outliers"])
        self.assertEqual(dep["outlier_donors"], ["HC_2"])
        self.assertFalse(bool(dep["keep_mask"][2]))

    def test_post_parse_group_covariate_and_unique_id_guards(self) -> None:
        from carbon_als.loaders import (
            assert_binary_covariate_encoded,
            assert_disjoint_group_match,
            assert_unique_id_column,
        )

        raw_cols = ["PPset_Prot_1.raw", "PPset_Prot_2.raw", "PPset_Prot_12.raw"]
        with self.assertRaises(AssertionError) as ctx_grp:
            assert_disjoint_group_match(raw_cols, {"armA": r"1", "armB": r"2"}, "test_substr_collision")
        self.assertIn("AMBIGUOUS_GROUP_MATCH", str(ctx_grp.exception))
        clean_grps = assert_disjoint_group_match(
            raw_cols,
            {"armA": r"PPset_Prot_(?:1|12)\.raw$", "armB": r"PPset_Prot_2\.raw$"},
            "test_clean_regex",
            expected_counts={"armA": 2, "armB": 1},
            require_all_matched=True,
        )
        self.assertEqual((len(clean_grps["armA"]), len(clean_grps["armB"])), (2, 1))

        with self.assertRaises(AssertionError) as ctx_unm:
            assert_binary_covariate_encoded(["MALE", "FEMALE", "MALE"], ["M"], ["F"], "test_unmapped_sex")
        self.assertIn("UNMAPPED_COVARIATE_VALUE", str(ctx_unm.exception))
        with self.assertRaises(AssertionError) as ctx_const:
            assert_binary_covariate_encoded(["MALE", "MALE", "MALE"], ["M", "MALE"], ["F", "FEMALE"], "test_const_sex")
        self.assertIn("CONSTANT_COVARIATE_COLLAPSE", str(ctx_const.exception))
        sex_vec = assert_binary_covariate_encoded(["MALE", "FEMALE", "Male"], ["M", "MALE"], ["F", "FEMALE"], "test_ok_sex")
        self.assertEqual(sex_vec.tolist(), [1.0, 0.0, 1.0])

        with self.assertRaises(AssertionError) as ctx_ntc:
            assert_unique_id_column(pd.DataFrame({"gene": ["CDK8", "NTC_001"], "score": [1.0, 0.1]}), "gene", "test_ntc")
        self.assertIn("CONTROL_TOKENS_PRESENT", str(ctx_ntc.exception))
        with self.assertRaises(AssertionError) as ctx_dup:
            assert_unique_id_column(pd.DataFrame({"gene": ["CDK8", "CDK8"], "score": [1.0, 0.5]}), "gene", "test_dup")
        self.assertIn("DUPLICATE_ID_VALUES", str(ctx_dup.exception))
        assert_unique_id_column(pd.DataFrame({"gene": ["CDK8", "MAP2K6"], "score": [1.0, 0.5]}), "gene", "test_clean_id")

    def test_portfolio_gene_symbols_and_openpyxl_headers(self) -> None:
        from carbon_als.loaders import iter_openpyxl_header_dicts, load_portfolio_gene_symbols

        real_genes = load_portfolio_gene_symbols()
        self.assertGreaterEqual(len(real_genes), 35)
        self.assertTrue({"DNAJB2", "IREB2", "UNC13A", "SCFD1", "C3", "IL1RL1", "CHIT1"}.issubset(real_genes))
        bad_toks = {"GWAS", "HSJ1", "IRP2", "JH1", "MERIDIAN", "PMX", "Q10", "RT", "ATSM", "ESCRT", "SNARE", "TIR", "TPN", "IFB", "LINE"}
        self.assertTrue(real_genes.isdisjoint(bad_toks), real_genes & bad_toks)

        with tempfile.TemporaryDirectory() as td:
            bad_csv = Path(td) / "bad_port.csv"
            bad_csv.write_text("wrong_col\nUNC13A\n", encoding="utf-8")
            with self.assertRaises(KeyError):
                load_portfolio_gene_symbols(bad_csv)

        class _MockWS:
            def __init__(self, rows: list[tuple[object, ...]]) -> None:
                self._rows = rows

            def iter_rows(self, values_only: bool = True):
                return iter(self._rows)

        ws = _MockWS(
            [
                ("Supplementary Table 11 caption", None, None),
                (None, None, None),
                ("Trait", "Gene.name", "SMR.FDR.p"),
                ("ALS", "SCFD1", 5.7e-11),
                (None, None, None),
                ("ALS", "TBK1", 0.0012),
            ]
        )
        rows = iter_openpyxl_header_dicts(ws, ["Trait", "Gene.name", "SMR.FDR.p"], context="test_s11")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Gene.name"], "SCFD1")
        self.assertEqual(rows[1]["SMR.FDR.p"], 0.0012)
        with self.assertRaises(KeyError) as ctx:
            iter_openpyxl_header_dicts(ws, ["Trait", "NON_EXISTENT_COL"], context="test_s11_bad")
        self.assertIn("MISSING_EXCEL_HEADERS", str(ctx.exception))

    def test_track1_track2_tabular_protein_and_panel_guards(self) -> None:
        from carbon_als.loaders import (
            assert_cross_file_id_join_parity,
            assert_non_circular_panel,
            assert_per_file_parse_yield,
            select_unambiguous_protein_group_rows,
            truncate_excel_header_at_blank,
        )

        self.assertEqual(truncate_excel_header_at_blank(["Gene", "SCR1", "SCR2", "KD1", "KD2", None, None, "SCR1", "KD1"]), ["Gene", "SCR1", "SCR2", "KD1", "KD2"])
        self.assertEqual(truncate_excel_header_at_blank(["Gene", "A", "B", "", "A"]), ["Gene", "A", "B"])

        self.assertEqual(
            assert_cross_file_id_join_parity({"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, {"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, context="ok"),
            {"n_shared": 2, "n_matched": 2, "n_mismatches": 0},
        )
        with self.assertRaises(AssertionError) as ctx_join:
            assert_cross_file_id_join_parity({"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, {"BambuTx1": "ENSG999", "BambuTx2": "ENSG2"}, context="bad")
        self.assertIn("CROSS_FILE_ID_PARENT_COLLISION", str(ctx_join.exception))

        self.assertEqual(assert_per_file_parse_yield("DLPFC.OLIG", 30427, 30427, positive_control_counts={"MBP": 48, "MOBP": 6})["parse_yield"], 1.0)
        with self.assertRaises(AssertionError) as ctx_yd:
            assert_per_file_parse_yield("DLPFC.OLIG", 30427, 0, positive_control_counts={"MBP": 0})
        self.assertIn("PER_FILE_PARSE_YIELD_DROP", str(ctx_yd.exception))
        with self.assertRaises(AssertionError) as ctx_pc:
            assert_per_file_parse_yield("DLPFC.OLIG", 30427, 30427, positive_control_counts={"MBP": 0})
        self.assertIn("PER_FILE_POSITIVE_CONTROL_DROPOUT", str(ctx_pc.exception))

        pg_rows = [
            {"symbol": "DPP6", "grouped_symbols": ["DPP10", "DPP6"], "n_det": 57},
            {"symbol": "DPP6", "grouped_symbols": ["DPP6"], "n_det": 54},
            {"symbol": "AARS1", "grouped_symbols": ["AARS1"], "n_det": 0},
            {"symbol": "IGHM", "grouped_symbols": ["IGHM", "IGHM"], "n_det": 63},
            {"symbol": "CFL1", "grouped_symbols": ["CFL1", "CFL2"], "n_det": 63},
        ]
        sel = select_unambiguous_protein_group_rows(pg_rows)
        self.assertEqual(sel["DPP6"], (1, True))
        self.assertNotIn("AARS1", sel)
        self.assertEqual(sel["IGHM"], (3, True))
        self.assertEqual(sel["CFL1"], (4, False))

        self.assertEqual(assert_non_circular_panel(["CFL1", "DPP6"], ["ENO1", "LDHA", "PPIA"], "ok"), ["ENO1", "LDHA", "PPIA"])
        with self.assertRaises(AssertionError) as ctx_circ:
            assert_non_circular_panel(["CFL1", "DPP6"], ["ENO1", "CFL1", "PPIA"], "bad")
        self.assertIn("CIRCULAR_PANEL_OVERLAP", str(ctx_circ.exception))

    def test_license_classifier_donor_bijection_and_ambient_soup(self) -> None:
        from carbon_als.loaders import (
            assert_donor_diagnosis_bijection,
            classify_open_license,
            flag_cross_lineage_soup_and_closed_atac,
            is_snrna_pair_cross_lineage_ambient_soup,
        )

        for restricted in (
            None,
            {"name": None, "url": None},
            "CC BY-NC-ND 4.0",
            "Creative Commons Attribution Non-Commercial 4.0",
            "CC BY 4.0 Non-Commercial",
            "Creative Commons Attribution NoDerivatives 4.0",
            "CC BY 4.0 No-Derivs",
            "https://creativecommons.org/licenses/by-nc/4.0/",
            "https://creativecommons.org/licenses/by-nd/4.0/",
            "https://creativecommons.org/licenses/by-sa/4.0/",
        ):
            self.assertTrue(classify_open_license(restricted)["is_non_cc_by_nc_or_nd"], repr(restricted))

        for open_lic in (
            "CC BY 4.0",
            {"id": "cc0-1.0"},
            "https://creativecommons.org/licenses/by/4.0",
            "http://creativecommons.org/licenses/by/3.0/",
            "https://creativecommons.org/publicdomain/zero/1.0/",
        ):
            self.assertFalse(classify_open_license(open_lic)["is_non_cc_by_nc_or_nd"], repr(open_lic))

        self.assertEqual(assert_donor_diagnosis_bijection(["857", "857", "857HC", "857HC"], ["ALS", "ALS", "HC", "HC"], "ok"), {"857": "ALS", "857HC": "HC"})
        with self.assertRaises(AssertionError) as ctx_bij:
            assert_donor_diagnosis_bijection(["857", "857"], ["ALS", "HC"], "collision")
        self.assertIn("DONOR_DIAGNOSIS_COLLISION", str(ctx_bij.exception))

        rna_sum = {
            "Motor Neurons": {"UNC13A": (39.6, 65.4), "OPTN": (170.5, 214.1)},
            "Oligodendrocytes": {"UNC13A": (2.2, 3.7), "OPTN": (79.9, 85.0)},
            "Microglia": {"UNC13A": (1.6, 2.7), "OPTN": (24.6, 39.7)},
        }
        s_unc = flag_cross_lineage_soup_and_closed_atac(rna_sum, cell_type="Oligodendrocytes", gene="UNC13A", is_atac=False)
        self.assertTrue(s_unc["flagged"])
        self.assertEqual(s_unc["flag_class"], "CROSS_LINEAGE_AMBIENT_RNA_SOUP")
        self.assertIn("Motor Neurons", s_unc["primary_lineage"])
        self.assertFalse(flag_cross_lineage_soup_and_closed_atac(rna_sum, cell_type="Microglia", gene="OPTN", is_atac=False)["flagged"])

        atac_sum = {
            "Microglia": {"NLRP3": (48.0, 52.0), "G2E3": (20.0, 22.0)},
            "Astrocyte": {"NLRP3": (1.4, 4.4), "G2E3": (13.9, 19.3)},
            "Oligodendrocyte": {"NLRP3": (1.0, 1.2), "G2E3": (17.0, 21.2)},
        }
        a_nlrp = flag_cross_lineage_soup_and_closed_atac(atac_sum, cell_type="Astrocyte", gene="NLRP3", is_atac=True)
        self.assertTrue(a_nlrp["flagged"])
        self.assertEqual(a_nlrp["flag_class"], "LOW_CPM_NON_LINEAGE_CLOSED_CHROMATIN")
        self.assertFalse(flag_cross_lineage_soup_and_closed_atac(atac_sum, cell_type="Oligodendrocyte", gene="G2E3", is_atac=True)["flagged"])

        self.assertTrue(is_snrna_pair_cross_lineage_ambient_soup({"mean_case_log2cpm": 4.64, "mean_ctrl_log2cpm": 3.61}, {"mean_case_log2cpm": 10.15, "mean_ctrl_log2cpm": 10.26}))
        self.assertFalse(is_snrna_pair_cross_lineage_ambient_soup({"mean_case_log2cpm": 5.98, "mean_ctrl_log2cpm": 5.73}, {"mean_case_log2cpm": 0.52, "mean_ctrl_log2cpm": 0.42}))

    def test_read_h5ad_obs_column_hermetic_without_h5py(self) -> None:
        """Pure-Python duck-typed mapping test runs unconditionally even in clean clones without h5py."""
        from carbon_als.loaders import read_h5ad_obs_column

        obs = _FakeH5Group(
            {
                "dx": _FakeH5Group({"categories": _FakeH5Dataset(np.array([b"ALS", b"HC"])), "codes": _FakeH5Dataset(np.array([0, 1, -1], dtype=np.int8))}),
                "sex": _FakeH5Group({"values": _FakeH5Dataset(np.array([b"M", b"F", b""])), "mask": _FakeH5Dataset(np.array([False, False, True]))}),
                "ALSFRS-R": _FakeH5Group({"time": _FakeH5Dataset(np.array([0.4, 1.2, 0.0], dtype=np.float32))}),
                "sample": _FakeH5Dataset(np.array([b"S1", b"S2", b"S3"])),
            }
        )
        self.assertEqual(list(read_h5ad_obs_column(obs, "dx")), ["ALS", "HC", "NA"])
        self.assertEqual(list(read_h5ad_obs_column(obs, "sex")), ["M", "F", "NA"])
        self.assertAlmostEqual(float(read_h5ad_obs_column(obs, "ALSFRS-R")[1]), 1.2, places=5)
        self.assertEqual(list(read_h5ad_obs_column(obs, "sample")), ["S1", "S2", "S3"])

    @skip_unless_tag(HAS_H5PY, "h5py", "Optional h5py package not installed in clean-clone environment")
    def test_read_h5ad_obs_column_real_h5py_roundtrip(self) -> None:
        import h5py
        from carbon_als.loaders import read_h5ad_obs_column

        with tempfile.TemporaryDirectory() as td:
            hf = Path(td) / "mini.h5ad"
            with h5py.File(hf, "w") as f:
                obs = f.create_group("obs")
                cg = obs.create_group("dx")
                cg.create_dataset("categories", data=np.array([b"ALS", b"HC"]))
                cg.create_dataset("codes", data=np.array([0, 1, -1], dtype=np.int8))
                ng = obs.create_group("sex")
                ng.create_dataset("values", data=np.array([b"M", b"F", b""]))
                ng.create_dataset("mask", data=np.array([False, False, True]))
                nest = obs.create_group("ALSFRS-R")
                nest.create_dataset("time", data=np.array([0.4, 1.2, 0.0], dtype=np.float32))
                obs.create_dataset("sample", data=np.array([b"S1", b"S2", b"S3"]))
            with h5py.File(hf, "r") as f:
                self.assertEqual(list(read_h5ad_obs_column(f["obs"], "dx")), ["ALS", "HC", "NA"])
                self.assertEqual(list(read_h5ad_obs_column(f["obs"], "sex")), ["M", "F", "NA"])
                self.assertAlmostEqual(float(read_h5ad_obs_column(f["obs"], "ALSFRS-R")[1]), 1.2, places=5)
                self.assertEqual(list(read_h5ad_obs_column(f["obs"], "sample")), ["S1", "S2", "S3"])


class TestStatisticalAndTableGuards(unittest.TestCase):
    def test_pack_c_unconditional_statistical_guards(self) -> None:
        from carbon_als.loaders import expansion_loaders as el

        meta_sex = pd.DataFrame({"sex": ["M", "Female", "Unknown", "", None, "Missing"]})
        s_enc = el._encode_covariate_matrix(meta_sex)["sex_male"]
        self.assertEqual(s_enc[0], 1.0)
        self.assertEqual(s_enc[1], 0.0)
        self.assertTrue(bool(np.all(np.isnan(s_enc[2:]))))

        case_syn = np.array([1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0], dtype=float)
        col_cov = -case_syn + np.linspace(0.0, 0.05, 12)
        ols_col = el._covariate_adjusted_ols(np.linspace(1.0, 4.0, 12), case_syn, {"gc_z": col_cov}, max_case_vif=5.0)
        self.assertEqual(len(ols_col["collinear_covariates_dropped"]), 1)
        self.assertTrue(math.isnan(ols_col["covariate_adjusted_nominal_p"]))

        lev_1umi = el.compute_small_n_dropout_leverage_flag(
            np.array([4.9, 0.0, 0.0, 0.0]),
            np.array([5.5, 5.6, 5.3, 4.7]),
            0.0004,
            0.043,
            0.0545,
            raw_case_counts=np.array([1, 0, 0, 0]),
            raw_ctrl_counts=np.array([1, 4, 1, 1]),
        )
        self.assertTrue(lev_1umi["sparse_1umi_cliff_flag"])
        self.assertTrue(lev_1umi["small_n_dropout_leverage_flag"])

        lev_clean = el.compute_small_n_dropout_leverage_flag(
            np.array([8.1, 8.3, 7.9, 8.2]),
            np.array([4.1, 4.0, 4.2, 3.9]),
            0.0002,
            0.0003,
            0.0286,
            raw_case_counts=np.array([120, 140, 110, 130]),
            raw_ctrl_counts=np.array([15, 14, 16, 13]),
        )
        self.assertFalse(lev_clean["small_n_dropout_leverage_flag"])

        bh = el.bh_fdr_with_provenance_guard({"a": 1e-12, "b": 0.04, "c": 0.995105044}, context="unit_bh")
        self.assertTrue(all(bh[k]["fdr_bh"] >= bh[k]["p_value"] for k in bh))
        self.assertGreater(bh["a"]["fdr_bh"], 0.0)
        with self.assertRaises(ValueError):
            el.bh_fdr_with_provenance_guard({"bad": 1.2}, context="unit_bh_bad")

        self.assertEqual(el.classify_pack_c_evidence("takeuchi2025_lsc", True, True, 0.02, fdr=0.25)["stress_status"], "NOMINAL_CONCORDANT_UNCORRECTED")
        self.assertEqual(el.classify_pack_c_evidence("takeuchi2025_lsc", True, True, 0.001, fdr=0.01)["stress_status"], "CORROBORATED_INDEPENDENT")
        smr = el.compute_smr_stats(gwas_beta=0.08, gwas_se=0.02, qtl_beta=0.30, qtl_se=0.05)
        self.assertAlmostEqual(smr["t_smr"], 16.0 * 36.0 / 52.0, places=3)

    def test_io_guards_mde80_rank_perm_spearman_bh_ols_and_cojo(self) -> None:
        from carbon_als.io_guards import (
            audit_table_parity_with_excel_date_check,
            bh_fdr_strict,
            cojo_condition_summary_stats,
            compute_mde_80,
            exact_spearman_two_sided_p,
            exact_two_sided_perm_p,
            nyholt_meff_ddof1,
            ols_hc3_and_homoscedastic,
            ols_simple_with_influence,
            rank_top_percentile,
        )

        self.assertEqual(rank_top_percentile(1, 100), 1.0)
        self.assertEqual(rank_top_percentile(4571, 16736), 27.31)
        with self.assertRaises(ValueError) as ctx_r:
            rank_top_percentile(0, 100)
        self.assertIn("INVALID_RANK_PERCENTILE_ARGS", str(ctx_r.exception))

        self.assertIsNone(compute_mde_80(None))
        mde_asymp = compute_mde_80(1.0)
        mde_df8 = compute_mde_80(1.0, df=8)
        mde_df30 = compute_mde_80(1.0, df=30)
        mde_df100k = compute_mde_80(1.0, df=100_000)
        assert mde_asymp is not None and mde_df8 is not None and mde_df30 is not None and mde_df100k is not None
        self.assertAlmostEqual(mde_asymp, 2.8016, places=4)
        self.assertGreater(mde_df8, mde_df30)
        self.assertGreater(mde_df30, mde_asymp)
        self.assertTrue(3.15 < mde_df8 < 3.35)
        self.assertAlmostEqual(mde_df100k, mde_asymp, delta=0.002)
        self.assertGreater(compute_mde_80(1.0, df=1) or 0.0, 10.0)
        self.assertGreater(compute_mde_80(1.0, df=2, power=0.99) or 0.0, 8.0)
        mde_tiny = compute_mde_80(1e-5, df=8)
        self.assertTrue(mde_tiny is not None and 3.0e-5 < mde_tiny < 3.5e-5)
        self.assertEqual(compute_mde_80(0.0, df=8), 0.0)
        for bad_kw in (dict(se=1.0, df=0), dict(se=True, df=8), dict(se=1.0, df=True)):
            with self.assertRaises(ValueError) as ctx_mde:
                compute_mde_80(**bad_kw)  # type: ignore[arg-type]
            self.assertIn("INVALID_", str(ctx_mde.exception))

        self.assertEqual(exact_two_sided_perm_p([10.0, 11.0], [1.0, 2.0, 3.0]), (0.2, 0.2))
        self.assertEqual(exact_two_sided_perm_p([0.9, 0.85, 0.88], [0.0, 0.01, 0.02]), (0.1, 0.1))
        self.assertEqual(exact_two_sided_perm_p([10.0, 11.0], [1.0, 2.0]), (0.3333, 0.3333))
        self.assertEqual(exact_two_sided_perm_p([0.5, 0.6, 0.7, 0.8], [0.0, 0.0, 0.01, 0.02]), (0.0286, 0.0286))

        par = audit_table_parity_with_excel_date_check(
            [["gene", "val"], ["STMN2", "1.500"], ["2025-03-09 00:00:00", "2.0"]],
            [["gene", "val"], ["STMN2", "1.5"], ["MARCH9", "2.00"]],
            sheet_name="S2",
        )
        self.assertTrue(par["header_sha16_match"])
        self.assertFalse(par["exact_cell_content_match"])
        self.assertTrue(par["exact_match_modulo_excel_date_mangling"])
        self.assertEqual(par["excel_date_mangling_diffs"][0]["clean_value"], "MARCH9")
        par_bad = audit_table_parity_with_excel_date_check([["gene", "val"], ["STMN2", "1.5"]], [["gene", "val", "extra"], ["STMN2", "1.5", "x"]], sheet_name="S2")
        self.assertFalse(par_bad["header_sha16_match"])

        r_pos, p_pos, pmin = exact_spearman_two_sided_p([1, 2, 3, 4, 5, 6], [10, 20, 30, 40, 50, 60])
        r_neg, p_neg, _ = exact_spearman_two_sided_p([1, 2, 3, 4, 5, 6], [60, 50, 40, 30, 20, 10])
        self.assertAlmostEqual(r_pos, 1.0, places=9)
        self.assertAlmostEqual(r_neg, -1.0, places=9)
        self.assertAlmostEqual(p_pos, 2.0 / 720.0, places=9)
        self.assertAlmostEqual(p_neg, 2.0 / 720.0, places=9)
        self.assertAlmostEqual(pmin, 2.0 / 720.0, places=9)
        self.assertEqual(exact_spearman_two_sided_p([1, 1, 1, 1, 1, 1], [1, 2, 3, 4, 5, 6]), (0.0, 1.0, 1.0))
        r_big, p_big, _ = exact_spearman_two_sided_p(list(range(12)), list(range(12)))
        self.assertAlmostEqual(r_big, 1.0, places=9)
        self.assertGreaterEqual(p_big, 1e-300)

        rng = np.random.default_rng(777)
        y_het = np.concatenate([rng.normal(1.2, 2.5, size=6), rng.normal(0.0, 0.2, size=18)])
        X = np.column_stack([np.ones(24), np.array([1.0] * 6 + [0.0] * 18), np.array([0, 1, 0, 1, 0, 1] + [0] * 9 + [1] * 9, dtype=float)])
        ols_res = ols_hc3_and_homoscedastic(y_het, X, col_idx=1)
        self.assertEqual(ols_res["status"], "OK")
        self.assertEqual(ols_res["df"], 21)
        self.assertGreater(ols_res["se_hc3"], ols_res["se_homoscedastic"] * 1.5)
        self.assertGreater(ols_res["mde80_hc3"], 2.8016 * ols_res["se_hc3"])
        # Exact non-central t MDE80 parity with compute_mde_80 (not central-t approximation)
        exp_mde_hc3 = compute_mde_80(ols_res["se_hc3"], df=21)
        assert exp_mde_hc3 is not None
        self.assertAlmostEqual(ols_res["mde80_hc3"], exp_mde_hc3, places=3)
        rank_def = ols_hc3_and_homoscedastic(np.arange(10, dtype=float), np.column_stack([np.ones(10), np.ones(10)]))
        self.assertEqual(rank_def["status"], "BLOCKED_RANK_DEFICIENT")
        self.assertIsNone(rank_def["p_homoscedastic"])
        self.assertIsNone(rank_def["p_hc3"])
        self.assertIsNone(rank_def["mde80_hc3"])

        self.assertEqual(bh_fdr_strict([]), [])
        ps = [0.001, 0.04, 0.9954120297680473]
        qs = bh_fdr_strict(ps)
        self.assertTrue(all(q >= p for q, p in zip(qs, ps)))

        r_clean = ols_simple_with_influence([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.9, 16.0, 18.1, 19.9])
        self.assertFalse(r_clean["single_outlier_driven"])
        self.assertLess(r_clean["lolo_worst_p_ols"], 1e-4)

        r_out = ols_simple_with_influence([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 79], [0.40, 0.35, 0.45, 0.38, 0.42, 0.39, 0.41, 0.37, 0.44, 0.36, 0.43, 1.35])
        self.assertTrue(r_out["single_outlier_driven"])
        self.assertGreater(r_out["max_cooks_d"], 3.0)
        self.assertEqual(r_out["lolo_dropped_orig_idx"], 11)

        self.assertAlmostEqual(nyholt_meff_ddof1(np.ones((4, 4), dtype=np.float64)), 1.0, places=9)
        self.assertAlmostEqual(nyholt_meff_ddof1(np.eye(4, dtype=np.float64)), 4.0, places=9)
        m_half = np.full((3, 3), 0.5, dtype=np.float64)
        np.fill_diagonal(m_half, 1.0)
        self.assertTrue(1.0 < nyholt_meff_ddof1(m_half) < 3.0)

        cojo = cojo_condition_summary_stats(bx=[0.4, 0.3], by=[0.10, 0.08], sy=[0.02, 0.02], R_sub=[[1.0, 0.2], [0.2, 1.0]], R_ic=[[0.7], [0.1]], R_cc=[[1.0]], z_vec=[5.0])
        self.assertGreater(cojo["se_fe"], cojo["unconditioned_se_fe"])
        self.assertGreater(cojo["max_se_inflation_factor"], 1.3)


class TestCitationAndIOGuards(unittest.TestCase):
    def test_require_hit_write_work_json_and_safe_cache(self) -> None:
        from carbon_als.io_guards import build_adversarial_ledger, build_calibration_gate, require_hit, write_safe_cache_json, write_work_json

        with self.assertRaises(LookupError) as ctx_rh:
            require_hit(False, "cond_must_fail")
        self.assertIn("REQUIRED_LOOKUP_FALSE", str(ctx_rh.exception))
        self.assertEqual(require_hit(0, "zero_int_ok"), 0)
        self.assertEqual(require_hit(0.0, "zero_float_ok"), 0.0)
        self.assertIs(require_hit(True, "true_ok"), True)

        with self.assertRaises(ValueError):
            build_adversarial_ledger()

        with self.assertRaises(ValueError) as ctx_cal:
            build_calibration_gate(
                synthetic_self_test_passed=True,
                synthetic_self_test_summary={"ok": True},
                published_benchmark_passed=True,
                published_benchmark_summary={"synthetic_self_test": True, "real_ok": True},
            )
        self.assertIn("SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK", str(ctx_cal.exception))

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            neg0_fp = root / "neg_zero.json"
            led = build_adversarial_ledger(adjusted_nulls=["MND adj p=0.114"])
            write_work_json(neg0_fp, {"z_yates": -0.0, "nested": [-0.0, 1.5]}, script="test.py", controls_passed=True, contradictions_and_exclusions=led)
            raw_bytes = neg0_fp.read_bytes()
            self.assertNotIn(b"\r\n", raw_bytes)
            self.assertTrue(raw_bytes.endswith(b"\n"))
            raw = raw_bytes.decode("utf-8")
            self.assertNotIn("-0.0", raw)
            self.assertTrue(json.loads(raw)["_meta"]["has_adversarial_ledger"])

            bad_cache = root / "bad_cache.json"
            synthetic_oligo = "ACGT" * 5  # 20-nt synthetic sequence assembled without raw literal
            with self.assertRaises(AssertionError) as ctx_bio:
                write_safe_cache_json(bad_cache, {"sgrna_row": synthetic_oligo})
            self.assertIn("BIOSECURITY_GUARD_CACHE_TRIGGERED", str(ctx_bio.exception))
            self.assertFalse(bad_cache.exists())
            ok_cache = write_safe_cache_json(root / "ok_cache.json", {"headers": ["Gene", "log2FC"]})
            self.assertTrue(ok_cache.is_file())
            self.assertNotIn(b"\r\n", ok_cache.read_bytes())

    def test_verify_pmcid_fetch_study_design_and_xml_substrings(self) -> None:
        from carbon_als.io_guards import fetch_study_design_context, intersect_paper_cohort_and_accession_overlaps, verify_pmcid_metadata, verify_xml_substrings

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            calls = {"n": 0}

            def _mock_ncbi(url: str, timeout: int) -> dict[str, object]:
                calls["n"] += 1
                if "id=13710691" in url:
                    return {
                        "result": {
                            "13710691": {
                                "authors": [{"name": "Citrano KJ"}, {"name": "Petrucelli L"}],
                                "title": "Anti-HDGFL2 cryptic protein antibodies...",
                                "pubdate": "2026 Oct 20",
                                "fulljournalname": "Cell reports. Medicine",
                                "articleids": [{"idtype": "pmid", "value": "42854693"}, {"idtype": "doi", "value": "10.1016/j.xcrm.2026.103105"}],
                            }
                        }
                    }
                return {"result": {"99999999": {"authors": [], "title": ""}}}

            cc_fp = root / "ncbi_cache.json"
            m1 = verify_pmcid_metadata("PMC13710691", cache_path=cc_fp, _fetch_json=_mock_ncbi)
            m2 = verify_pmcid_metadata("PMC13710691", cache_path=cc_fp, _fetch_json=_mock_ncbi)
            self.assertEqual(m1["first_author"], "Citrano KJ")
            self.assertEqual(m1["pmid"], "42854693")
            self.assertEqual(m2, m1)
            self.assertEqual(calls["n"], 1)
            with self.assertRaises(LookupError):
                verify_pmcid_metadata("PMC99999999", cache_path=cc_fp, _fetch_json=_mock_ncbi)

            f36 = {"n": 0}

            def _mock_bytes(url: str, timeout: int) -> bytes:
                f36["n"] += 1
                if "efetch.fcgi" in url:
                    return b"<article><abstract>Test ALS GWAS abstract.</abstract><sec><title>Cohort Methods</title></sec></article>"
                if "GSE999999" in url:
                    return gzip.compress(b"!Series_title = Mock Series\n!Series_overall_design = 50 ALS vs 50 CTL\n")
                raise OSError("offline")

            sdc_cache = root / "sdc_cache.json"
            s1 = fetch_study_design_context(pmcid="PMC1234567", geo_id="GSE999999", cache_path=sdc_cache, _fetch_bytes=_mock_bytes)
            s2 = fetch_study_design_context(pmcid="PMC1234567", geo_id="GSE999999", cache_path=sdc_cache, _fetch_bytes=_mock_bytes)
            self.assertEqual(s1["source_coverage"], "PMC_XML_FULL_TEXT+GEO_SOFT_HEADER")
            self.assertEqual(s2, s1)
            self.assertEqual(f36["n"], 2)
            s_off = fetch_study_design_context(pmcid="PMC7654321", geo_id="GSE888888", _fetch_bytes=lambda u, t: (_ for _ in ()).throw(OSError("paywall")))
            self.assertEqual(s_off["source_coverage"], "UNAVAILABLE_MANUAL_VERIFICATION_REQUIRED")

            xml_stub = root / "stub.xml"
            xml_stub.write_text("<article><abstract><p>recalculated Mann-Whitney U-test&#160;<italic>P</italic>&#x2009;values</p></abstract></article>", encoding="utf-8")
            xv_stub = verify_xml_substrings(xml_stub, {"cpg": r"recalculated Mann-Whitney U-test P values"})
            self.assertEqual(xv_stub["xml_scope"], "ABSTRACT_STUB_XML")
            self.assertEqual(xv_stub["checks"]["cpg"]["n_hits"], 1)

            xml_ft = root / "full.xml"
            xml_ft.write_text("<article><body><p>Extracellular cyclophilin A MM218 " + ("word " * 3500) + "</p></body></article>", encoding="utf-8")
            xv_ft = verify_xml_substrings(
                xml_ft,
                {"mentions_cypa": r"cyclophilin A", "mentions_mm218": r"\bMM218\b"},
                required_conjunctive_groups={"eppia_mm218": ["mentions_cypa", "mentions_mm218"]},
            )
            self.assertEqual(xv_ft["xml_scope"], "FULLTEXT_PMC_XML")
            self.assertTrue(xv_ft["conjunctive_claim_parity"]["eppia_mm218"]["passed"])
            with self.assertRaises(ValueError) as ctx_conj:
                verify_xml_substrings(
                    xml_ft,
                    {"mentions_BSG": r"\bBSG\b", "mentions_MCT1": r"\bMCT1\b"},
                    required_conjunctive_groups={"bsg_mct1": ["mentions_BSG", "mentions_MCT1"]},
                )
            self.assertIn("XML_CONJUNCTIVE_CLAIM_PARITY_FAILED", str(ctx_conj.exception))
            with self.assertRaises(FileNotFoundError) as ctx_miss:
                verify_xml_substrings(root / "does_not_exist.xml", {"a": "a"})
            self.assertIn("MISSING_STAGED_XML", str(ctx_miss.exception))

        ov_dis = intersect_paper_cohort_and_accession_overlaps(
            {"PMC1": "Cohort A NCT00000001 GSE123456", "PMC2": "Cohort B NCT00000002 PXD000123"},
            extra_cohort_terms=("BioFINDER", "Nagoya"),
        )
        self.assertFalse(ov_dis["has_shared_clinical_overlap"])
        ov_sh = intersect_paper_cohort_and_accession_overlaps(
            {
                "PMC13734037": "Nagoya ALS bridged with BioFINDER (NCT03174938).",
                "PMC13780967": "Nagoya ALS bridged with BioFINDER (NCT03174938); 10.5281/zenodo.23238345.",
            },
            extra_cohort_terms=("BioFINDER", "Nagoya"),
        )
        self.assertTrue(ov_sh["has_shared_clinical_overlap"])
        self.assertEqual(ov_sh["shared_trial_ids"], {"NCT03174938": ["PMC13734037", "PMC13780967"]})
        self.assertEqual(ov_sh["discovered_zenodo_dois"], ["10.5281/zenodo.23238345"])

    def test_load_locked_citations_extract_and_non_vacuous(self) -> None:
        from carbon_als.io_guards import (
            check_prose_notes_cohort_concordance,
            extract_work_citations,
            load_locked_citations,
            verify_citations_non_vacuous,
        )

        with tempfile.TemporaryDirectory() as td:
            lock_fp = Path(td) / "verified_citations_lock.json"
            lock_fp.write_text(
                json.dumps(
                    {
                        "pmids": {
                            "39548852": {"title": "Longitudinal CSF Proteomics.", "first_author": "Dellar ER", "journal": "Ann Neurol", "pubdate": "2025 Feb", "doi": "10.1002/ana.27133"},
                            "41803120": {"title": "Nuclear TDP-43 depletion drives selective vulnerability.", "first_author": "Ruf WP", "journal": "Nat Commun", "pubdate": "2026 Mar"},
                            "33226425": {"title": "Effect of Ezogabine.", "first_author": "Wainger BJ", "journal": "JAMA Neurol", "pubdate": "2021 Feb", "year": 2021},
                            "99990001": {"title": "Undated Record.", "first_author": "Anon A", "journal": "Preprint", "pubdate": "forthcoming"},
                        },
                        "dois": {
                            "10.1038/s41467-026-69944-6": {"title": "Nuclear TDP-43 depletion drives selective vulnerability.", "first_author": "Ruf WP", "journal": "Nat Commun", "year": 2026},
                            "10.1038/s41593-025-02096-w": {"title": "TDP-43 loss induces KCNQ2 exon 5 skipping.", "first_author": "Joseph BJ", "journal": "Nat Neurosci", "year": 2025},
                        },
                        "ncts": {"NCT04414345": {"sponsor": "Healey", "status": "COMPLETED", "title": "HEALEY Regimen C"}},
                    }
                ),
                encoding="utf-8",
            )
            ok = load_locked_citations(
                {
                    "dellar2025": {"pmid": "39548852"},
                    "ruf2026": {"pmid": "41803120"},
                    "wainger2021": {"pmid": "33226425", "doi": "10.1001/jamaneurol.2020.4300", "doi_live_verified": True},
                    "undated": {"pmid": "99990001"},
                    "trial": {"nct_id": "NCT04414345"},
                },
                lock_path=lock_fp,
            )
            self.assertEqual(ok["dellar2025"]["doi"], "10.1002/ana.27133")
            self.assertEqual(ok["dellar2025"]["year"], 2025)
            self.assertEqual(ok["ruf2026"]["doi"], "10.1038/s41467-026-69944-6")
            self.assertEqual(ok["ruf2026"]["year"], 2026)
            self.assertEqual(ok["wainger2021"]["doi"], "10.1001/jamaneurol.2020.4300")
            self.assertEqual(ok["wainger2021"]["year"], 2021)
            self.assertIsNone(ok["undated"]["year"])

            with self.assertRaises(KeyError):
                load_locked_citations({"bad": {"pmid": "999999999"}}, lock_path=lock_fp)
            with self.assertRaises(ValueError) as ctx_mm:
                load_locked_citations({"dellar2025": {"pmid": "39548852", "doi": "10.1002/acn3.52302"}}, lock_path=lock_fp)
            self.assertIn("CALLER_DOI_MISMATCH_VS_LOCKED_PMID", str(ctx_mm.exception))
            with self.assertRaises(ValueError) as ctx_cp:
                load_locked_citations({"ruf2026": {"pmid": "41803120", "doi": "10.1038/s41593-025-02096-w"}}, lock_path=lock_fp)
            self.assertIn("CALLER_DOI_CROSS_PAPER_MISMATCH", str(ctx_cp.exception))
            with self.assertRaises(KeyError) as ctx_ul:
                load_locked_citations({"ruf2026": {"pmid": "41803120", "doi": "10.1038/s41467-026-70546-3"}}, lock_path=lock_fp)
            self.assertIn("UNLOCKED_CALLER_DOI_ON_PMID", str(ctx_ul.exception))

        ok_g, det_g = verify_citations_non_vacuous(
            {"PMID:1": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "has_retraction_notice": False, "retraction_in_pmids": []}},
            ["PMID:1"],
        )
        self.assertTrue(ok_g)
        self.assertEqual(det_g["retracted"], [])
        self.assertFalse(verify_citations_non_vacuous({"PMID:1": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "has_retraction_notice": True}}, ["PMID:1"])[0])
        self.assertFalse(verify_citations_non_vacuous({"PMID:2": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "retraction_in_pmids": ["999"]}}, ["PMID:2"])[0])
        self.assertFalse(verify_citations_non_vacuous({"PMID:3": {"title": "T", "first_author": "A", "journal": "J"}}, ["PMID:3"])[0])

        lk_ext = {
            "pmids": {
                "28388050": {"doi": "10.1021/retracted.known", "retracted": True, "retraction_notice_pmid": "30717590"},
                "99998888": {"doi": "10.1000/retracted.unexpected", "retracted": True, "retraction_notice_pmid": "99998889"},
                "42906629": {"title": "Crosslink Bug"},
                "36754049": {"title": "Locked Without DOI"},
            },
            "dois": {},
            "ncts": {},
        }
        up_ext = {
            "W0": {
                "citations_verified": {
                    "bug": {"pmid": "42906629", "doi": "10.1016/bug.crosslink", "title": "Crosslink Bug"},
                    "bug_orphan_doi": {"doi": "10.1016/bug.crosslink", "title": "Same Bug DOI"},
                    "admin": {"pmid_live_verified": "40791023", "doi": "10.1002/admin.typo", "title": "Admin Typo"},
                    "err": {"pmid_live_verified": "41581503", "doi": "10.1016/j.cell.err", "title": "Substantive Erratum"},
                    "backfill": {"pmid": "36754049", "doi": "10.1016/j.cell.parent", "title": "Locked Without DOI"},
                }
            },
            "W2": {
                "citations_verified": {
                    "good_new": {"pmid_live_verified": "35750034", "doi": "10.1016/j.cell.tmem", "title": "Hu 2022"},
                    "known_ret": {"pmid": "28388050", "doi": "10.1021/retracted.known", "title": "Rankovic"},
                    "unexp_ret": {"pmid": "99998888", "doi": "10.1000/retracted.unexpected", "title": "Unexpected Retracted"},
                }
            },
        }
        cd = extract_work_citations(
            up_ext,
            lk_ext,
            substantive_erratum_pmids={"41581503"},
            excluded_notice_pmids={"42906629", "40791023"},
            known_non_gating_retracted_pmids={"28388050"},
        )
        self.assertEqual(set(cd["net_new_research_pmids"].keys()), {"35750034"})
        self.assertEqual(set(cd["net_new_erratum_pmids"].keys()), {"41581503"})
        self.assertEqual(set(cd["doi_backfills_for_locked_pmids"].keys()), {"10.1016/j.cell.parent"})
        self.assertNotIn("10.1016/bug.crosslink", cd["net_new_dois_unlocked_papers"])
        self.assertEqual(cd["known_retracted_non_gating_seen"], ["W2:known_ret (PMID:28388050)"])
        self.assertEqual(cd["retracted_primary_seen"], ["W2:unexp_ret"])

        ev = {"PFKP": {"moesm14_arms": ["inhouse"], "liu_padj": 0.798}, "MNAT1": {"moesm14_arms": ["inhouse", "liu"], "liu_padj": 6e-6}}
        preds = {"Liu": lambda e: "liu" in e["moesm14_arms"] or (e["liu_padj"] is not None and e["liu_padj"] < 0.05)}
        bad_prose = check_prose_notes_cohort_concordance({"PFKP_EALS039": "L3 MOESM13 + Liu FACS confirm acute repression."}, ev, preds, context="test94")
        self.assertEqual(len(bad_prose), 1)
        self.assertIn("PROSE_COHORT_UNSUPPORTED_BY_LEAF", bad_prose[0])
        self.assertEqual(
            check_prose_notes_cohort_concordance(
                {"PFKP_EALS039": "Absent from MOESM14 Liu tab; Liu gene DE null padj=0.798.", "MNAT1": "Liu FACS paired shift."},
                ev,
                preds,
                context="test94",
            ),
            [],
        )


class TestGeneLiabilityAndBallot(unittest.TestCase):
    def test_mouse_lethality_toxcast_gene_liability_and_aliases(self) -> None:
        from carbon_als.io_guards import (
            classify_mouse_lethality_tier,
            classify_numeric_concordance,
            filter_adverse_safety_liabilities,
            normalize_hgnc_symbol_with_alias,
            score_gene_liability_5dim,
        )

        self.assertEqual(classify_mouse_lethality_tier(12, ["preweaning lethality, incomplete penetrance"]), (12, "INCOMPLETE_PENETRANCE_LETHAL"))
        self.assertEqual(classify_mouse_lethality_tier(12, ["embryonic lethality, complete penetrance"]), (25, "COMPLETE_PENETRANCE_LETHAL"))
        self.assertEqual(classify_mouse_lethality_tier(12, ["abnormal motor neuron morphology"]), (18, "SEVERE_ORGAN_OR_NEURO_KO"))
        self.assertEqual(classify_mouse_lethality_tier(12, []), (0, "NO_CRITICAL_KO_PHENOTYPE"))
        self.assertEqual(classify_mouse_lethality_tier(0, []), (None, "UNAVAILABLE"))

        adv, nfilt = filter_adverse_safety_liabilities(
            [{"datasource": "ToxCast", "event": "regulation of catalytic activity"}, {"datasource": "ClinPGx", "event": "hepatotoxicity"}]
        )
        self.assertEqual((nfilt, len(adv), adv[0]["event"]), (1, 1, "hepatotoxicity"))

        gtex_high = {"brain_cortex_tpm": 80.0, "brain_spinal_cord_c1_tpm": 90.0, "liver_tpm": 60.0, "heart_left_ventricle_tpm": 55.0}
        gtex_low = {"brain_cortex_tpm": 0.1, "brain_spinal_cord_c1_tpm": 0.1, "liver_tpm": 25.0, "heart_left_ventricle_tpm": 0.01}
        rpl5 = score_gene_liability_5dim(
            "RPL5",
            gnomad_rec={"pLI": 0.999, "LOEUF": 0.18, "mis_z": 4.2},
            gtex_rec=gtex_high,
            ot_rec={"ensembl_id": "ENSG00000122406", "n_mouse_phenotypes": 20, "key_mouse_phenotypes": ["embryonic lethality, complete penetrance"], "depmap_median_gene_effect": -1.4, "depmap_n_screens": 1000, "safety_liabilities": []},
            curated_human_on_target=(20, "T1", "Diamond-Blackfan anemia 6"),
        )
        pcsk9 = score_gene_liability_5dim(
            "PCSK9",
            gnomad_rec={"pLI": 0.0, "LOEUF": 1.15, "mis_z": 0.1},
            gtex_rec=gtex_low,
            ot_rec={"ensembl_id": "ENSG00000169174", "n_mouse_phenotypes": 15, "key_mouse_phenotypes": [], "depmap_median_gene_effect": 0.05, "depmap_n_screens": 1000, "safety_liabilities": []},
            curated_human_on_target=(0, "T1", "Human protective LoF"),
        )
        gof = score_gene_liability_5dim(
            "SYT13",
            gnomad_rec={"pLI": 0.1, "LOEUF": 0.72, "mis_z": 1.1},
            gtex_rec=gtex_high,
            ot_rec={"ensembl_id": "ENSG00000019505", "n_mouse_phenotypes": 5, "key_mouse_phenotypes": [], "depmap_median_gene_effect": 0.0, "depmap_n_screens": 1000, "safety_liabilities": [{"datasource": "ToxCast", "event": "regulation of catalytic activity"}]},
            modality="exogenous_gene_therapy_overexpression_GoF",
        )
        spl = score_gene_liability_5dim("SETD5", gnomad_rec={"pLI": 1.0, "LOEUF": 0.35, "mis_z": 2.5}, gtex_rec=gtex_high, ot_rec={"n_mouse_phenotypes": 5, "key_mouse_phenotypes": [], "depmap_median_gene_effect": -0.2, "depmap_n_screens": 1000, "safety_liabilities": []}, modality="steric_splice_rescue_sso")
        tgof = score_gene_liability_5dim("SPTLC1", gnomad_rec={"pLI": 1.0, "LOEUF": 0.35, "mis_z": 2.5}, gtex_rec=gtex_high, ot_rec={"n_mouse_phenotypes": 5, "key_mouse_phenotypes": [], "depmap_median_gene_effect": -0.2, "depmap_n_screens": 1000, "safety_liabilities": []}, modality="toxic_gof_knockdown")

        self.assertGreaterEqual(rpl5["liability_score_0_100"] or 0.0, 90.0)
        self.assertLessEqual(pcsk9["liability_score_0_100"] or 99.0, 10.0)
        self.assertEqual(gof["rubric_mode"], "GOF_OR_REPLACEMENT_ASSESSMENT")
        self.assertIsNone(gof["liability_score_0_100"])
        self.assertEqual(spl["rubric_mode"], "GOF_OR_REPLACEMENT_ASSESSMENT")
        self.assertEqual(tgof["rubric_mode"], "LOF_INHIBITION_RUBRIC")
        self.assertIsNotNone(tgof["liability_score_0_100"])

        self.assertEqual(normalize_hgnc_symbol_with_alias("MB21D1"), ("CGAS", "MB21D1"))
        self.assertEqual(normalize_hgnc_symbol_with_alias("tmem173"), ("STING1", "TMEM173"))
        self.assertEqual(normalize_hgnc_symbol_with_alias("AARS"), ("AARS1", "AARS"))
        self.assertEqual(normalize_hgnc_symbol_with_alias("C21ORF2"), ("CFAP410", "C21ORF2"))
        self.assertEqual(normalize_hgnc_symbol_with_alias("HDGFRP2"), ("HDGFL2", "HDGFRP2"))
        self.assertEqual(normalize_hgnc_symbol_with_alias("STMN2"), ("STMN2", None))
        self.assertEqual(normalize_hgnc_symbol_with_alias("OLDX", extra_aliases={"OLDX": "NEWX"}), ("NEWX", "OLDX"))

        self.assertEqual(classify_numeric_concordance(1.91, 1.8982)["concordance_class"], "EXACT_OR_WITHIN_5PCT")
        self.assertEqual(classify_numeric_concordance(1.50, 1.36)["concordance_class"], "MINOR_RELEASE_DRIFT")
        c_shift = classify_numeric_concordance(1.50, 1.0356)
        self.assertEqual(c_shift["concordance_class"], "MATERIAL_RELEASE_SHIFT")
        self.assertEqual(c_shift["rel_diff_pct"], -30.96)

    def test_evaluate_candidate_ballot_row_modalities_and_polarity(self) -> None:
        from carbon_als.io_guards import evaluate_candidate_ballot_row

        common = dict(
            gwas_p=1.0e-10,
            replication_same_sign=True,
            ld_or_mhc_resolved=True,
            plof_polarity_concordant=True,
            safety_and_oe_controls_clear=True,
            primary_source_verified_open=True,
        )
        self.assertFalse(evaluate_candidate_ballot_row(candidate="INH_DOWN", modality="small_molecule_inhibition", cns_beta=-0.45, cns_p=1e-4, **common)["eligible"])
        self.assertTrue(evaluate_candidate_ballot_row(candidate="INH_UP", modality="small_molecule_inhibition", cns_beta=0.45, cns_p=1e-4, **common)["eligible"])
        self.assertFalse(evaluate_candidate_ballot_row(candidate="ALLO_NO", modality="small_molecule_inhibition", cns_beta=-0.25, cns_p=0.01, functional_or_allosteric_activation_verified=False, **common)["eligible"])
        self.assertTrue(evaluate_candidate_ballot_row(candidate="ALLO_OK", modality="small_molecule_inhibition", cns_beta=-0.25, cns_p=0.01, functional_or_allosteric_activation_verified=True, **common)["eligible"])

        rep_no = evaluate_candidate_ballot_row(candidate="REP_NO", modality="gene_replacement_restoration", urv_p=0.00169, urv_same_direction=True, cns_beta=-0.32, cns_p=2e-5, open_flip_side_hurdles=[], **common)
        self.assertFalse(rep_no["eligible"])
        self.assertIn("gof_or_replacement_missing_open_flip_side_hurdles", rep_no["failed_gates"])
        rep_ok = evaluate_candidate_ballot_row(candidate="REP_OK", modality="gene_replacement_restoration", urv_p=0.00169, urv_same_direction=True, cns_beta=-0.32, cns_p=2e-5, open_flip_side_hurdles=["AR_CILIOPATHY_DOSAGE_CEILING"], **common)
        self.assertTrue(rep_ok["eligible"])

        tgof = evaluate_candidate_ballot_row(candidate="TGOF", modality="toxic_gof_knockdown", cns_beta=-0.10, cns_p=0.40, functional_or_allosteric_activation_verified=True, **common)
        self.assertEqual(tgof["rubric_mode"], "LOF_INHIBITION_RUBRIC")
        self.assertTrue(tgof["eligible"])

        spl = evaluate_candidate_ballot_row(candidate="SPL", modality="splice_restoration", splice_or_stoichiometry_consistent=True, **common)
        self.assertEqual(spl["rubric_mode"], "SPLICE_BLOCK_OR_MODULATION_RUBRIC")
        self.assertTrue(spl["eligible"])

    def test_nygc_negation_aware_genotype_parser_and_primary_chrom_filter(self) -> None:
        import pandas as pd
        from carbon_als.loaders import (
            filter_primary_assembly_chromosomes,
            parse_nygc_reported_mutation_genotype,
        )

        self.assertEqual(parse_nygc_reported_mutation_genotype("Negative for C9orf72 Repeat Expansion"), "Non_C9_SOD1")
        self.assertEqual(parse_nygc_reported_mutation_genotype("Negative for C9orf72 Repeat Expansion, Negative for SOD1"), "Non_C9_SOD1")
        self.assertEqual(parse_nygc_reported_mutation_genotype("Negative for C9orf72 Repeat Expansion, Positive for SOD1 (A4V)"), "SOD1")
        self.assertEqual(parse_nygc_reported_mutation_genotype("Positive for C9orf72 Repeat Expansion, Negative for SOD1"), "C9orf72")
        self.assertEqual(parse_nygc_reported_mutation_genotype("Unknown"), "Non_C9_SOD1")
        self.assertEqual(parse_nygc_reported_mutation_genotype(None), "Non_C9_SOD1")

        df_gc = pd.DataFrame(
            {
                "Gene stable ID": ["ENSG_ALT", "ENSG_PRIM6", "ENSG_X", "ENSG_M"],
                "Gene name": ["AIF1", "AIF1", "UBQLN2", "MT-CO1"],
                "Chromosome/scaffold name": ["CHR_HSCHR6_MHC_APD_CTG1", "6", "chrX", "chrM"],
            }
        )
        filt = filter_primary_assembly_chromosomes(df_gc)
        self.assertEqual(filt["Gene stable ID"].tolist(), ["ENSG_PRIM6", "ENSG_X", "ENSG_M"])

    def test_wave3_corr_mde80_xml_cleaner_and_diann_protein_group_selector(self) -> None:
        import pandas as pd
        from carbon_als.io_guards import clean_xml_preserving_inline_tokens, compute_corr_mde_80
        from carbon_als.loaders.expansion_loaders import select_diann_protein_group_row

        # Exact noncentral-t correlation MDE80 (Essen n=41 -> |r| = 0.4179) & monotonicity
        r_20 = compute_corr_mde_80(20)
        r_41 = compute_corr_mde_80(41)
        r_100 = compute_corr_mde_80(100)
        self.assertAlmostEqual(r_41, 0.4179, places=3)
        self.assertGreater(r_20, r_41)
        self.assertGreater(r_41, r_100)
        for bad_n in (3, 0, -5, True):
            with self.assertRaises(ValueError):
                compute_corr_mde_80(bad_n)  # type: ignore[arg-type]

        # Inline XML cleaner preserves Kd / subscripts while stripping tags & scripts
        xml_in = "<p>Binding affinity <i>K<sub>d</sub></i> = 12 nM with Ca<sup>2+</sup>.<script>bad()</script></p>"
        cleaned = clean_xml_preserving_inline_tokens(xml_in)
        self.assertIn("Kd = 12 nM", cleaned)
        self.assertIn("Ca2+", cleaned)
        self.assertNotIn("bad()", cleaned)

        # DIA-NN protein-group selector prefers unique rows, recovers non-first shared tokens, excludes keratins
        df_pg = pd.DataFrame(
            [
                {"Protein.Group": "P07196;P07197;P08670;P12036", "Genes": "NEFH;NEFL;NEFM;VIM", "S1": 100.0},
                {"Protein.Group": "P12036", "Genes": "NEFH", "S1": 55.0},
                {"Protein.Group": "P02538;P14136", "Genes": "GFAP;KRT5", "S1": 200.0},
                {"Protein.Group": "P08670;P14136", "Genes": "GFAP;VIM", "S1": 80.0},
                {"Protein.Group": "P42658;Q8N608", "Genes": "DPP10;DPP6", "S1": 40.0},
                {"Protein.Group": "Q8N608", "Genes": "DPP10", "S1": 22.0},
            ]
        )
        r_nefh = select_diann_protein_group_row(df_pg, "NEFH")
        assert r_nefh is not None
        self.assertEqual(r_nefh["protein_group"], "P12036")
        self.assertTrue(r_nefh["is_unique_single_protein_group"])

        r_dpp10 = select_diann_protein_group_row(df_pg, "DPP10")
        assert r_dpp10 is not None
        self.assertEqual(r_dpp10["protein_group"], "Q8N608")
        self.assertTrue(r_dpp10["is_unique_single_protein_group"])

        r_nefl = select_diann_protein_group_row(df_pg, "NEFL")
        assert r_nefl is not None
        self.assertEqual(r_nefl["protein_group"], "P07196;P07197;P08670;P12036")
        self.assertFalse(r_nefl["is_unique_single_protein_group"])
        self.assertIn("SHARED_DIANN_PROTEIN_GROUP", r_nefl["shared_group_caution"])

        r_gfap = select_diann_protein_group_row(df_pg, "GFAP")
        assert r_gfap is not None
        self.assertEqual(r_gfap["protein_group"], "P08670;P14136")
        self.assertFalse(r_gfap["is_unique_single_protein_group"])
        self.assertNotIn("KRT5", r_gfap["genes_in_protein_group"])

    def test_wave4_gtex_normalizer_mgi_het_audit_and_extract_pmid(self) -> None:
        from carbon_als.io_guards import (
            audit_mgi_alleles_for_lof_rubric,
            extract_verified_pmid,
            normalize_gtex_tissue_map,
            score_gene_liability_5dim,
        )

        # GTEx normalizer across heterogeneous cache shapes
        list_gt = [
            {"tissue": "Heart_Left_Ventricle", "median_tpm": 42.5},
            {"tissueSiteDetailId": "Liver", "median": 18.0},
            {"tissue_id": "Brain_Cortex", "tpm": 33.2},
            {"tissue": "Skin_Sun_Exposed", "median_tpm": 5.0},
        ]
        self.assertEqual(normalize_gtex_tissue_map(list_gt)["Heart_Left_Ventricle"], 42.5)
        self.assertEqual(normalize_gtex_tissue_map({"tissues": list_gt})["Liver"], 18.0)
        self.assertEqual(normalize_gtex_tissue_map({"median_tpm": {"Lung": 12.1}})["Lung"], 12.1)

        # MGI allele audit separates het-only GoF knock-ins (NLRP3) and flags homozygous em* (STING1) vs null KO (TGFBR3)
        mgi_rows = [
            {
                "modelPhenotypeLabel": "postnatal lethality, complete penetrance",
                "biologicalModels": [{"id": "MGI:5517789", "allelicComposition": "Nlrp3<tm3.1Hhf>/Nlrp3<+>"}],
            },
            {
                "modelPhenotypeLabel": "decreased interleukin-1 beta secretion",
                "biologicalModels": [{"id": "MGI:1111111", "allelicComposition": "Nlrp3<tm1>/Nlrp3<tm1>"}],
            },
        ]
        aud_nlrp3 = audit_mgi_alleles_for_lof_rubric(mgi_rows)
        self.assertTrue(aud_nlrp3["has_het_only_lethal_flag"])
        self.assertEqual(aud_nlrp3["het_only_lethal_rows"][0]["flag"], "HET_ONLY_LETHAL_VERIFY_LOF_VS_GOF_KNOCKIN")
        self.assertEqual(aud_nlrp3["filtered_lof_labels"], ["decreased interleukin-1 beta secretion"])

        aud_sting = audit_mgi_alleles_for_lof_rubric([
            {
                "modelPhenotypeLabel": "prenatal lethality, complete penetrance",
                "biologicalModels": [{"id": "MGI:6302787", "allelicComposition": "Sting1<em1Jmin>/Sting1<em1Jmin>"}],
            }
        ])
        self.assertFalse(aud_sting["has_het_only_lethal_flag"])
        self.assertTrue(aud_sting["has_homozygous_em_lethal_flag"])
        self.assertEqual(aud_sting["homozygous_em_lethal_rows"][0]["flag"], "HOMOZYGOUS_EM_LETHAL_VERIFY_NULL_VS_GOF_KNOCKIN")

        aud_tgfbr3 = audit_mgi_alleles_for_lof_rubric([
            {
                "modelPhenotypeLabel": "lethality throughout fetal growth and development, complete penetrance",
                "biologicalModels": [{"id": "MGI:7437703", "allelicComposition": "Tgfbr3<tm1.1Jba>/Tgfbr3<tm1.1Jba>"}],
            }
        ])
        self.assertFalse(aud_tgfbr3["has_het_only_lethal_flag"])
        self.assertFalse(aud_tgfbr3["has_homozygous_em_lethal_flag"])
        self.assertEqual(len(aud_tgfbr3["filtered_lof_labels"]), 1)

        # score_gene_liability_5dim auto-unwraps nested gnomAD + list-of-dicts GTEx + raw mouse_phenotypes
        sc = score_gene_liability_5dim(
            "NLRP3",
            gnomad_rec={"gnomad_constraint": {"pli": 0.0, "oe_lof_upper": 0.669, "mis_z": 0.1}},
            gtex_rec=list_gt,
            ot_rec={"ensembl_id": "ENSG00000162711", "mouse_phenotypes": mgi_rows, "depmap_median_gene_effect": 0.05},
        )
        self.assertEqual(sc["dimensions"]["human_genetic_constraint"]["points"], 5)
        self.assertEqual(sc["dimensions"]["critical_organ_expression"]["points"], 12)
        self.assertEqual(sc["dimensions"]["critical_organ_expression"]["n_critical_organs_checked"], 3)
        self.assertEqual(sc["dimensions"]["mammalian_knockout_phenotype"]["points"], 6)
        self.assertTrue(sc["dimensions"]["mammalian_knockout_phenotype"]["mgi_allele_audit"]["has_het_only_lethal_flag"])

        # Explicit empty critical_organs_tpm stays UNAVAILABLE (e.g., MHC zero-artifact UBD)
        sc_empty_gt = score_gene_liability_5dim(
            "UBD",
            gnomad_rec={"pLI": 0.0, "LOEUF": 2.06},
            gtex_rec={"ensembl_id": "ENSG00000213886", "critical_organs_tpm": {}},
            ot_rec=None,
        )
        self.assertEqual(sc_empty_gt["dimensions"]["critical_organ_expression"]["tier"], "UNAVAILABLE")

        # extract_verified_pmid handles pmid, pmid_live_verified, PMID: prefix, and rejects non-digits
        self.assertEqual(extract_verified_pmid({"pmid": "35750034"}), "35750034")
        self.assertEqual(extract_verified_pmid({"pmid_live_verified": "43183117"}), "43183117")
        self.assertEqual(extract_verified_pmid({"pmid": "PMID:28193887"}), "28193887")
        self.assertIsNone(extract_verified_pmid({"pmid": True}))
        self.assertIsNone(extract_verified_pmid({"pmid": "not_indexed"}))
        self.assertIsNone(extract_verified_pmid(None))


if __name__ == "__main__":
    unittest.main()
