"""Clean-clone-safe synthetic unit tests for pure helpers in src/carbon_als/loaders/expansion_loaders.py."""

from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from tests._bootstrap import ensure_paths

ensure_paths()

from carbon_als.loaders import expansion_loaders as el  # noqa: E402


class TestExpansionLoaderPureHelpers(unittest.TestCase):
    def test_assert_expansion_modality_and_assay_physics_registry(self) -> None:
        self.assertEqual(
            el.assert_expansion_modality("PROTEOMICS_CSF_OLINK", "DS_TEST"),
            "PROTEOMICS_CSF_OLINK",
        )
        self.assertEqual(
            el.assert_expansion_modality("LONGREAD_ISOSEQ_TRANSCRIPTS", "DS_TEST"),
            "LONGREAD_ISOSEQ_TRANSCRIPTS",
        )
        with self.assertRaisesRegex(ValueError, "Invalid expansion modality"):
            el.assert_expansion_modality("BOGUS_MODALITY_XYZ", "DS_TEST")

        # Assay physics registry sanity: 3'-snRNA cohorts must remain blind to internal cryptic junctions
        self.assertTrue(el.ASSAY_PHYSICS_CAPABILITIES["takeuchi2025_lsc"]["is_3prime_snrna_blind_to_internal_junctions"])
        self.assertFalse(el.ASSAY_PHYSICS_CAPABILITIES["takeuchi2025_lsc"]["can_detect_cryptic_splice"])
        self.assertTrue(el.ASSAY_PHYSICS_CAPABILITIES["DS061_EXETER_TDP43_NANOPORE"]["can_detect_cryptic_splice"])
        self.assertEqual(set(el.RYAN2025_SCREEN_META.keys()), {"supp1", "supp2", "supp3", "supp4"})

    def test_resolve_expansion_file_manifest_and_sha256_gates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            troot = Path(td)
            exp_dir = troot / "data" / "expansion_2026_11"
            exp_dir.mkdir(parents=True)
            payload_fp = exp_dir / "cohort_a_counts.tsv"
            payload_bytes = b"gene\ts1\ts2\nUNC13A\t10\t20\n"
            payload_fp.write_bytes(payload_bytes)
            good_sha = hashlib.sha256(payload_bytes).hexdigest()

            manifest_fp = exp_dir / "EXPANSION_MANIFEST_2026_11.csv"
            manifest_fp.write_text(
                "dataset_id,local_relpath,sha256\n"
                f"DS_A,data/expansion_2026_11/cohort_a_counts.tsv,{good_sha}\n"
                "DS_MISSING,data/expansion_2026_11/missing_file.tsv,deadbeef\n",
                encoding="utf-8",
                newline="\n",
            )

            with (
                mock.patch.object(el, "ROOT", troot),
                mock.patch.object(el, "EXP_DIR", exp_dir),
                mock.patch.object(el, "_MANIFEST_CACHE", None),
            ):
                resolved = el.resolve_expansion_file("cohort_a_counts", dataset_id="DS_A", verify_hash=True)
                self.assertEqual(resolved, payload_fp)

                with self.assertRaisesRegex(FileNotFoundError, "manifest match failed"):
                    el.resolve_expansion_file("nonexistent_pattern", dataset_id="DS_A")

                with self.assertRaisesRegex(FileNotFoundError, "missing on disk"):
                    el.resolve_expansion_file("missing_file", dataset_id="DS_MISSING")

                # Tamper payload -> verify_hash=True must fail loud with SHA-256 mismatch
                payload_fp.write_bytes(payload_bytes + b"TAMPERED\n")
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    el.resolve_expansion_file("cohort_a_counts", dataset_id="DS_A", verify_hash=True)

    def test_assert_contrast_columns_aligned_positive_and_negative(self) -> None:
        df_ok = pd.DataFrame(
            {
                "log2FC_ALS_vs_CTL": [0.8, -0.4, 0.1],
                "pvalue_ALS_vs_CTL": [0.001, 0.04, 0.50],
                "padj_ALS_vs_CTL": [0.003, 0.06, 0.50],
            }
        )
        el.assert_contrast_columns_aligned(
            df_ok,
            "log2FC_ALS_vs_CTL",
            "pvalue_ALS_vs_CTL",
            "padj_ALS_vs_CTL",
            required_token="ALS_vs_CTL",
            context="syn_ok",
        )

        # Wrong contrast token in one column -> CONTRAST_TOKEN_MISMATCH
        with self.assertRaisesRegex(AssertionError, "CONTRAST_TOKEN_MISMATCH"):
            el.assert_contrast_columns_aligned(
                df_ok,
                "log2FC_ALS_vs_CTL",
                "pvalue_ALS_vs_CTL",
                "padj_ALS_vs_CTL",
                required_token="FTD_vs_CTL",
                context="syn_bad_tok",
            )

        # Inverted p > adj_p (mixed contrast columns) -> CONTRAST_MIXING_BLOCKED
        df_mix = pd.DataFrame(
            {
                "log2FC_ALS": [0.5, -0.2],
                "p_ALS": [0.25, 0.01],
                "q_ALS": [0.02, 0.05],
            }
        )
        with self.assertRaisesRegex(AssertionError, "CONTRAST_MIXING_BLOCKED"):
            el.assert_contrast_columns_aligned(
                df_mix, "log2FC_ALS", "p_ALS", "q_ALS", required_token="ALS", context="syn_mix"
            )

        # Empirical permutation q exemption passes cleanly when explicitly requested
        el.assert_contrast_columns_aligned(
            df_mix,
            "log2FC_ALS",
            "p_ALS",
            "q_ALS",
            required_token="ALS",
            context="syn_emp",
            allow_empirical_q=True,
        )

    def test_bh_fdr_with_provenance_guard_exact_math_and_bounds(self) -> None:
        self.assertEqual(el.bh_fdr_with_provenance_guard({}), {})

        res = el.bh_fdr_with_provenance_guard({"G1": 0.001, "G2": 0.02, "G3": 0.03, "G4": 0.40})
        self.assertEqual(set(res.keys()), {"G1", "G2", "G3", "G4"})
        self.assertAlmostEqual(float(res["G1"]["fdr_bh"]), 0.004, places=12)
        # Rank 2: 0.02*4/2 = 0.04; Rank 3: 0.03*4/3 = 0.04 (monotonic cap preserves 0.04)
        self.assertAlmostEqual(float(res["G2"]["fdr_bh"]), 0.04, places=12)
        self.assertAlmostEqual(float(res["G3"]["fdr_bh"]), 0.04, places=12)
        self.assertAlmostEqual(float(res["G4"]["fdr_bh"]), 0.40, places=12)
        for rec in res.values():
            self.assertEqual(rec["n_family"], 4)
            self.assertLessEqual(float(rec["p_value"]), float(rec["fdr_bh"]) + 1e-12)

        for bad_p in (-0.01, 1.05, float("nan"), float("inf")):
            with self.assertRaisesRegex(ValueError, "Non-finite or out-of-"):
                el.bh_fdr_with_provenance_guard({"G_BAD": bad_p})

    def test_classify_pack_c_evidence_epistemic_asymmetry_branches(self) -> None:
        # 1. Assay blind: 3'-snRNA cannot falsify cryptic splice hypothesis
        r_blind_sp = el.classify_pack_c_evidence(
            "takeuchi2025_lsc",
            detected=True,
            concordant_direction=None,
            p_value=0.45,
            hypothesis_requires_cryptic_splice=True,
        )
        self.assertEqual(r_blind_sp["stress_status"], "UNPROVEN_ASSAY_BLIND")
        self.assertIn("ASSAY_BLIND_TO_CRYPTIC_SPLICE", r_blind_sp["epistemic_note"])
        self.assertFalse(r_blind_sp["falsifies_hypothesis"])

        # 2. Assay blind: tryptic MS cannot falsify isoform immunoassay hypothesis
        r_blind_ms = el.classify_pack_c_evidence(
            "DS052_DELLAR_CSF_DIA",
            detected=True,
            concordant_direction=None,
            p_value=0.30,
            hypothesis_requires_immunoassay_isoform=True,
        )
        self.assertEqual(r_blind_ms["stress_status"], "UNPROVEN_ASSAY_BLIND")
        self.assertIn("TRYPTIC_MS_NOT_ISOFORM_IMMUNOASSAY", r_blind_ms["epistemic_note"])

        # 3. Undetected feature -> UNPROVEN_ASSAY_BLIND
        r_undet = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=False, concordant_direction=None, p_value=None
        )
        self.assertEqual(r_undet["stress_status"], "UNPROVEN_ASSAY_BLIND")

        # 4. Non-significant donor-level test -> UNPROVEN_UNDERPOWERED_OR_NULL
        r_null = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=True, concordant_direction=True, p_value=0.18
        )
        self.assertEqual(r_null["stress_status"], "UNPROVEN_UNDERPOWERED_OR_NULL")
        self.assertFalse(r_null["falsifies_hypothesis"])

        # 5. FDR-confirmed concordant: independent vs overlapping cohort
        r_indep = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=True, concordant_direction=True, p_value=0.001, fdr=0.01
        )
        self.assertEqual(r_indep["stress_status"], "CORROBORATED_INDEPENDENT")
        r_xmod = el.classify_pack_c_evidence(
            "nygc_gse330130_lsc", detected=True, concordant_direction=True, p_value=0.001, fdr=0.01
        )
        self.assertEqual(r_xmod["stress_status"], "CORROBORATED_CROSS_MODAL")

        # 6. Nominal concordant (uncorrected or FDR >= 0.05)
        r_nom = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=True, concordant_direction=True, p_value=0.02, fdr=0.12
        )
        self.assertEqual(r_nom["stress_status"], "NOMINAL_CONCORDANT_UNCORRECTED")

        # 7. Opposite-sign significant shift -> CHALLENGED_OR_DISCORDANT (still never single-cohort DROP)
        r_opp = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=True, concordant_direction=False, p_value=0.002, fdr=0.01
        )
        self.assertEqual(r_opp["stress_status"], "CHALLENGED_OR_DISCORDANT")
        self.assertFalse(r_opp["falsifies_hypothesis"])

        # 8. Unspecified directional prior
        r_unspec = el.classify_pack_c_evidence(
            "DS061_EXETER_TDP43_NANOPORE", detected=True, concordant_direction=None, p_value=0.01
        )
        self.assertEqual(r_unspec["stress_status"], "DETECTED_SIGN_UNSPECIFIED")

    def test_fit_composition_or_ambient_ols_excludes_target_and_blocks_high_vif(self) -> None:
        rng = np.random.default_rng(42)
        n_case, n_ctrl = 12, 12
        case_pids = [f"ALS_{i:02d}" for i in range(n_case)]
        ctrl_pids = [f"CTL_{i:02d}" for i in range(n_ctrl)]
        all_pids = case_pids + ctrl_pids
        is_case = np.array([1.0] * n_case + [0.0] * n_ctrl)

        # Unconfounded ambient marker index + true target effect (+1.5 case + 0.8 ambient)
        m1 = rng.normal(5.0, 1.0, size=n_case + n_ctrl)
        m2 = m1 + rng.normal(0.0, 0.2, size=n_case + n_ctrl)
        m3 = m1 + rng.normal(0.0, 0.2, size=n_case + n_ctrl)
        amb = (m1 + m2 + m3) / 3.0
        target = 2.0 + 1.5 * is_case + 0.8 * amb + rng.normal(0.0, 0.05, size=n_case + n_ctrl)

        log2cpm = pd.DataFrame(
            {"SNAP25": m1, "SYT1": m2, "RBFOX3": m3, "UNC13A": target},
            index=all_pids,
        ).T
        meta = pd.DataFrame(
            {
                "sex": ["M", "F"] * 12,
                "age": np.linspace(52, 76, n_case + n_ctrl),
                "pmi": np.linspace(4, 18, n_case + n_ctrl),
            },
            index=all_pids,
        )

        # Passing UNC13A inside marker_genes must auto-exclude it (3 markers used, not 4)
        res = el.fit_composition_or_ambient_ols(
            log2cpm,
            meta,
            case_pids,
            ctrl_pids,
            target_gene="UNC13A",
            marker_genes=["SNAP25", "SYT1", "RBFOX3", "UNC13A"],
            exclude_target=True,
        )
        self.assertTrue(res["target_excluded_from_index"])
        self.assertEqual(res["n_markers_used"], 3)
        self.assertIn("ambient_neur_idx", res["covariates_used"])
        self.assertAlmostEqual(float(res["beta_case_adj"]), 1.5, delta=0.15)
        self.assertLess(float(res["covariate_adjusted_nominal_p"]), 1e-6)

        # Insufficient markers / missing target returns explicit error dict
        err_res = el.fit_composition_or_ambient_ols(
            log2cpm, meta, case_pids, ctrl_pids, target_gene="MISSING_GENE", marker_genes=["SNAP25", "SYT1"]
        )
        self.assertIn("error", err_res)

        # Near-collinear ambient marker with case status gets dropped via VIF guard (bivariate VIF > 5)
        col_m1 = 10.0 * is_case + rng.normal(0.0, 0.05, size=n_case + n_ctrl)
        col_m2 = 10.0 * is_case + rng.normal(0.0, 0.05, size=n_case + n_ctrl)
        log2cpm_col = pd.DataFrame(
            {"M1": col_m1, "M2": col_m2, "UNC13A": target},
            index=all_pids,
        ).T
        res_vif = el.fit_composition_or_ambient_ols(
            log2cpm_col,
            meta,
            case_pids,
            ctrl_pids,
            target_gene="UNC13A",
            marker_genes=["M1", "M2"],
            max_case_vif=5.0,
        )
        self.assertGreater(float(res_vif["bivariate_case_index_vif"]), 5.0)
        self.assertTrue(
            any(str(s).startswith("ambient_neur_idx(") for s in res_vif["collinear_covariates_dropped"]),
            res_vif["collinear_covariates_dropped"],
        )
        self.assertNotIn("ambient_neur_idx", res_vif["covariates_used"])
        self.assertLessEqual(float(res_vif["case_vif_final"]), 5.0)


if __name__ == "__main__":
    unittest.main()
