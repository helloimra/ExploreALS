"""Unit tests for carbon_als.stats_utils statistical primitives and stdlib layering invariants."""
from __future__ import annotations

import ast
import json
import math
import unittest
from pathlib import Path

from scipy import stats

import carbon_als
from carbon_als import stats_utils as su


class TestStatsUtils(unittest.TestCase):
    def test_lazy_export_and_pure_stdlib_layering(self) -> None:
        self.assertIn("stats_utils", carbon_als.__all__)
        self.assertIs(carbon_als.stats_utils, su)
        # Layering invariant: pure-stdlib modules must never import stats_utils
        pkg_dir = Path(su.__file__).resolve().parent
        for mod_name in ("io_guards.py", "fastq_forensics.py", "public_apis.py"):
            tree = ast.parse((pkg_dir / mod_name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn("stats_utils", alias.name, f"{mod_name} must not import stats_utils")
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    self.assertNotIn("stats_utils", mod, f"{mod_name} must not import from stats_utils")
                    for alias in node.names:
                        self.assertNotEqual(alias.name, "stats_utils", f"{mod_name} must not import stats_utils")

    def test_clean_p_underflow_precision_and_validation(self) -> None:
        self.assertEqual(su.clean_p(0.1234567), (0.123457, False))
        self.assertEqual(su.clean_p(1.23456e-7), (1.2346e-7, False))
        self.assertEqual(su.clean_p(0.0), (1e-300, True))
        self.assertEqual(su.clean_p(1e-320), (1e-300, True))
        self.assertEqual(su.clean_p(None), (None, False))
        self.assertEqual(su.clean_p(float("nan")), (None, False))
        with self.assertRaises(ValueError):
            su.clean_p(True)
        with self.assertRaises(ValueError):
            su.clean_p(-0.01)
        with self.assertRaises(ValueError):
            su.clean_p(1.01)

    def test_bh_fdr_index_preservation_monotonicity_and_validation(self) -> None:
        pvals = [0.001, None, 0.04, float("nan"), 0.5, 0.02]
        qs = su.bh_fdr(pvals)
        self.assertEqual(len(qs), len(pvals))
        self.assertIsNone(qs[1])
        self.assertIsNone(qs[3])
        # m = 4 valid p-values: sorted [0.001, 0.02, 0.04, 0.5] -> q = [0.004, 0.04, 0.0533333..., 0.5]
        self.assertAlmostEqual(qs[0], 0.004, places=10)
        self.assertAlmostEqual(qs[5], 0.04, places=10)
        self.assertAlmostEqual(qs[2], 0.04 * 4 / 3, places=10)
        self.assertAlmostEqual(qs[4], 0.5, places=10)
        for p, q in zip(pvals, qs):
            if p is not None and math.isfinite(p):
                assert q is not None
                self.assertGreaterEqual(q, p - 1e-15)
        self.assertEqual(su.bh_fdr([None, float("nan")]), [None, None])
        with self.assertRaises(ValueError):
            su.bh_fdr([0.05, False])
        with self.assertRaises(ValueError):
            su.bh_fdr([0.05, 1.2])

    def test_clopper_pearson_ci95_bounds_and_zero_n(self) -> None:
        lo0, hi0 = su.clopper_pearson_ci95(0, 10)
        assert lo0 is not None and hi0 is not None
        self.assertEqual(lo0, 0.0)
        self.assertAlmostEqual(hi0, 1.0 - 0.025 ** (1.0 / 10.0), places=5)
        lo1, hi1 = su.clopper_pearson_ci95(10, 10)
        assert lo1 is not None and hi1 is not None
        self.assertEqual(hi1, 1.0)
        self.assertAlmostEqual(lo1, 0.025 ** (1.0 / 10.0), places=5)
        with self.assertRaises(ValueError):
            su.clopper_pearson_ci95(0, 0)
        self.assertEqual(su.clopper_pearson_ci95(0, 0, allow_zero_n=True), (None, None))
        with self.assertRaises(ValueError):
            su.clopper_pearson_ci95(True, 5)

    def test_exact_fisher_2x2_zero_marginal_infinite_and_normal(self) -> None:
        # 1. Zero row/column marginal -> null OR/CI, never fake Haldane ratio!
        zm = su.exact_fisher_2x2(0, 0, 5, 10)
        self.assertTrue(zm["zero_marginal"])
        self.assertIsNone(zm["odds_ratio_exact"])
        self.assertIsNone(zm["odds_ratio_haldane"])
        self.assertIsNone(zm["ci95_haldane"])
        self.assertEqual(zm["p_fisher_two_sided"], 1.0)

        zm_col = su.exact_fisher_2x2(0, 8, 0, 12)
        self.assertTrue(zm_col["zero_marginal"])
        self.assertIsNone(zm_col["odds_ratio_haldane"])

        # 2. Infinite exact OR (b*c == 0, all marginals > 0) -> strict RFC-8259 safe (None + flag, no Infinity!)
        inf_res = su.exact_fisher_2x2(10, 0, 0, 10)
        self.assertFalse(inf_res["zero_marginal"])
        self.assertIsNone(inf_res["odds_ratio_exact"])
        self.assertTrue(inf_res["odds_ratio_exact_is_infinite"])
        self.assertIsNotNone(inf_res["odds_ratio_haldane"])
        self.assertGreater(inf_res["odds_ratio_haldane"], 100.0)
        # Strict JSON serialization check (allow_nan=False rejects Inf/NaN)
        json.dumps(inf_res, allow_nan=False)

        # 3. Normal 2x2 table
        norm = su.exact_fisher_2x2(12, 3, 2, 13)
        self.assertFalse(norm["zero_marginal"])
        self.assertFalse(norm["odds_ratio_exact_is_infinite"])
        self.assertAlmostEqual(norm["odds_ratio_exact"], 26.0, places=3)
        self.assertLess(norm["p_fisher_two_sided"], 0.002)
        self.assertLess(norm["ci95_haldane"][0], norm["odds_ratio_haldane"])
        self.assertGreater(norm["ci95_haldane"][1], norm["odds_ratio_haldane"])

        with self.assertRaises(ValueError):
            su.exact_fisher_2x2(-1, 2, 3, 4)

    def test_exact_two_group_perm_unbalanced_fsum_and_mc(self) -> None:
        # 1. Unbalanced 2v3 completely separated -> exact doubled one-sided p_min = 2 / C(5,2) = 0.20
        r_2v3 = su.exact_two_group_perm([10.0, 11.0], [1.0, 2.0, 3.0])
        self.assertEqual(r_2v3["method"], "EXACT_DOUBLED_ONE_SIDED")
        self.assertAlmostEqual(r_2v3["min_possible_p"], 0.2, places=6)
        self.assertAlmostEqual(r_2v3["exact_perm_p"], 0.2, places=6)

        # 2. IEEE-754 summation-order invariance check (tied groups with 0.1/0.2/0.3 representation)
        r_tie = su.exact_two_group_perm([0.1, 0.2, 0.3], [0.3, 0.1, 0.2])
        self.assertEqual(r_tie["exact_perm_p"], 1.0)

        # 3. Underpowered n < 2
        r_u = su.exact_two_group_perm([1.0], [2.0, 3.0])
        self.assertEqual(r_u["method"], "UNDERPOWERED_N_LT_2")
        self.assertIsNone(r_u["exact_perm_p"])

        # 4. Seeded Monte Carlo fallback when C(n, na) > max_exact_perms -> exact_perm_p MUST be None!
        r_mc = su.exact_two_group_perm([10, 11, 12, 13, 14], [1, 2, 3, 4, 5], max_exact_perms=10, n_mc=500, seed=7)
        self.assertEqual(r_mc["method"], "MONTE_CARLO_500")
        self.assertFalse(r_mc["is_exact"])
        self.assertIsNone(r_mc["exact_perm_p"])
        self.assertIsNotNone(r_mc["perm_p"])
        self.assertTrue(r_2v3["is_exact"])
        self.assertEqual(r_2v3["perm_p"], r_2v3["exact_perm_p"])
        self.assertGreaterEqual(r_mc["perm_p"], r_mc["min_possible_p"] - 1e-12)
        self.assertLess(r_mc["perm_p"], 0.05)

    def test_exact_paired_sign_flip_perm_and_scale_safe_welch(self) -> None:
        # 1. Paired sign-flip: 4 positive + 2 exact zeros -> floor is 2 / 2**4 = 0.125 (NOT 2/64!)
        sf = su.exact_paired_sign_flip_perm([1.5, 2.0, 0.5, 3.0, 0.0, 0.0])
        self.assertEqual(sf["n_pairs"], 6)
        self.assertEqual(sf["n_nonzero"], 4)
        self.assertTrue(sf["is_exact"])
        self.assertAlmostEqual(sf["min_possible_p"], 0.125, places=6)
        self.assertAlmostEqual(sf["exact_perm_p"], 0.125, places=6)
        self.assertEqual(sf["perm_p"], sf["exact_perm_p"])

        # All-zero deltas -> clean null, never crash
        sf0 = su.exact_paired_sign_flip_perm([0.0, 0.0, 0.0])
        self.assertEqual(sf0["n_nonzero"], 0)
        self.assertEqual(sf0["method"], "ZERO_NONZERO_DELTAS")
        self.assertEqual(sf0["exact_perm_p"], 1.0)
        self.assertEqual(sf0["perm_p"], 1.0)

        # MC fallback -> exact_perm_p is None, is_exact is False
        sf_mc = su.exact_paired_sign_flip_perm([1.0, 2.0, 3.0, 4.0, 5.0, 6.0], max_exact_nonzero=4, n_mc=500, seed=11)
        self.assertEqual(sf_mc["method"], "MONTE_CARLO_500")
        self.assertFalse(sf_mc["is_exact"])
        self.assertIsNone(sf_mc["exact_perm_p"])
        self.assertIsNotNone(sf_mc["perm_p"])
        self.assertGreaterEqual(sf_mc["perm_p"], sf_mc["min_possible_p"] - 1e-12)

        # 2. Scale-safe welch_test: log2 rejects |x| > 50; linear omits log2fc across all 3 paths
        with self.assertRaises(ValueError):
            su.welch_test([100.0, 120.0], [10.0, 15.0], input_scale="log2")
        for args in (([100.0, 120.0, 110.0], [10.0, 15.0, 12.0]), ([5.0, 5.0], [1.0, 1.0]), ([1.0], [2.0, 3.0])):
            lin = su.welch_test(args[0], args[1], input_scale="linear")
            self.assertEqual(lin["input_scale"], "linear")
            self.assertNotIn("log2fc", lin)
            self.assertIn("delta_mean", lin)
            self.assertIn("mde80_linear", lin)

        # 3. welch_rpm_log2 transforms linear RPMs to log2(rpm + pc)
        w_rpm = su.welch_rpm_log2([10.0, 12.0, 14.0], [1.0, 1.5, 2.0], pseudocount=0.1)
        self.assertEqual(w_rpm["status"], "TESTED")
        self.assertGreater(w_rpm["log2fc"], 2.5)
        self.assertLess(w_rpm["log2fc"], 3.5)
        self.assertAlmostEqual(w_rpm["delta_rpm"], 10.5, places=4)
        with self.assertRaises(ValueError):
            su.welch_rpm_log2([-0.5, 1.0], [1.0, 2.0])
        with self.assertRaises(ValueError):
            su.welch_rpm_log2([1.0, 2.0], [1.0, 2.0], pseudocount=0.0)

    def test_welch_test_noncentral_mde80_and_zero_variance(self) -> None:
        # 1. Exact noncentral-t MDE80 strictly exceeds naive central-t sum on small df
        res = su.welch_test([1.0, 1.2, 1.4], [0.1, 0.2, 0.3])
        self.assertEqual(res["status"], "TESTED")
        naive_central_mde = res["se"] * (stats.t.ppf(0.975, res["df"]) + stats.t.ppf(0.80, res["df"]))
        self.assertGreater(res["mde80"], naive_central_mde)
        self.assertLess(res["welch_p"], 0.01)

        # 2. Zero-variance separated arms -> never fake welch_p=1.0!
        sep = su.welch_test([5.0, 5.0, 5.0], [1.0, 1.0, 1.0])
        self.assertEqual(sep["status"], "ZERO_VARIANCE_SEPARATED")
        self.assertIsNone(sep["welch_p"])
        self.assertIsNone(sep["mde80"])

        ident = su.welch_test([2.0, 2.0], [2.0, 2.0])
        self.assertEqual(ident["status"], "ZERO_VARIANCE_IDENTICAL")
        self.assertIsNone(ident["welch_p"])
        self.assertEqual(ident["mde80"], 0.0)

        # 3. Single-arm zero variance -> finite df = n_nonzero - 1
        one_zero = su.welch_test([0.0, 0.0, 0.0], [1.0, 2.0, 3.0, 4.0])
        self.assertEqual(one_zero["status"], "TESTED")
        self.assertEqual(one_zero["df"], 3.0)

    def test_calibrated_union_attribution(self) -> None:
        cases = {
            "c1": ["flag_a"],
            "c2": ["flag_a", "flag_b"],
            "c3": ["flag_b"],
            "c4": [],
        }
        ctrls = {
            "n1": ["flag_b"],
            "n2": [],
            "n3": [],
            "n4": [],
        }
        out = su.calibrated_union_attribution(cases, ctrls, flag_order=["flag_a", "flag_b", "flag_empty"])
        u = out["union"]
        self.assertEqual(u["case_hits"], 3)
        self.assertEqual(u["ctrl_hits"], 1)
        self.assertAlmostEqual(u["case_rate"], 0.75, places=4)
        self.assertAlmostEqual(u["ctrl_rate"], 0.25, places=4)
        self.assertAlmostEqual(u["risk_diff_case_minus_ctrl"], 0.5, places=4)
        # (0.75 - 0.25) / 0.75 = 0.6667
        self.assertAlmostEqual(u["excess_attributable_fraction_cases"], 0.6667, places=4)
        self.assertEqual(u["case_residual_unflagged_n"], 1)
        self.assertEqual(u["ctrl_residual_unflagged_n"], 3)
        # Empty flag (0 hits in cases and controls) -> excess AF is None, zero_marginal Fisher!
        fe = out["per_flag"]["flag_empty"]
        self.assertIsNone(fe["excess_attributable_fraction_cases"])
        self.assertTrue(fe["fisher_2x2"]["zero_marginal"])
        self.assertIsNone(fe["fisher_2x2"]["odds_ratio_haldane"])

    def test_compare_two_group_panel_donor_collapse_small_n_and_guards(self) -> None:
        # 1. Small-N near-zero-variance Welch blowup (n=2 vs n=4 donors; 2 reps/donor -> exact perm floor 2/15=0.1333)
        recs = [
            {"arm": "Case", "donor_id": "D1", "TBK1": 50.0, "ISG15": 0.0},
            {"arm": "Case", "donor_id": "D1", "TBK1": 50.02, "ISG15": 0.0},
            {"arm": "Case", "donor_id": "D2", "TBK1": 50.01, "ISG15": 0.0},
            {"arm": "Ctrl", "donor_id": "C1", "TBK1": 10.0, "ISG15": 0.0},
            {"arm": "Ctrl", "donor_id": "C2", "TBK1": 10.01, "ISG15": 0.0},
            {"arm": "Ctrl", "donor_id": "C3", "TBK1": 10.02, "ISG15": 0.5},
            {"arm": "Ctrl", "donor_id": "C4", "TBK1": 9.99, "ISG15": 0.0},
        ]
        res = su.compare_two_group_panel(
            recs, group_key="arm", group_a="Case", group_b="Ctrl",
            value_keys=["TBK1", "ISG15"], scale="log2_rpm", pseudocount=0.1,
        )
        self.assertEqual(res["n_records_a"], 3)
        self.assertEqual(res["n_units_a"], 2)
        self.assertEqual(res["n_units_b"], 4)
        self.assertEqual(res["unit_of_inference"], "UNIT_COLLAPSED_INDEPENDENT")
        tbk = res["features"]["TBK1"]
        # Welch p is tiny (< 1e-4), yet small_n_perm_cutoff forces exact_perm -> bh_fdr_q >= min_possible_p > 0.05!
        self.assertLess(tbk["welch_p"], 1e-3)
        self.assertEqual(tbk["p_primary_source"], "exact_perm")
        self.assertAlmostEqual(tbk["min_possible_p"], 2.0 / 15.0, places=5)
        self.assertTrue(tbk["underpowered_for_alpha_05"])
        self.assertGreaterEqual(tbk["bh_fdr_q"], tbk["min_possible_p"] - 1e-6)
        self.assertEqual(res["n_fdr_lt_05"], 0)
        self.assertEqual(res["features"]["ISG15"]["frac_zero_a"], 1.0)
        self.assertEqual(res["features"]["ISG15"]["frac_zero_b"], 0.75)

        # 2. Linear mode omits log2fc and emits delta_mean + mde80_linear
        res_lin = su.compare_two_group_panel(
            recs, group_key="arm", group_a="Case", group_b="Ctrl", value_keys=["TBK1"], scale="linear",
        )
        self.assertNotIn("log2fc", res_lin["features"]["TBK1"])
        self.assertIn("delta_mean", res_lin["features"]["TBK1"])
        self.assertIn("mde80_linear", res_lin["features"]["TBK1"])

        # 3. Larger-N separated zero-variance falls back p_primary to perm_p (never dropped!)
        big_recs = (
            [{"arm": "A", "donor_id": f"A{i}", "G1": 10.0} for i in range(6)]
            + [{"arm": "B", "donor_id": f"B{i}", "G1": 1.0} for i in range(6)]
        )
        res_big = su.compare_two_group_panel(
            big_recs, group_key="arm", group_a="A", group_b="B", value_keys=["G1"], scale="log2_rpm",
        )
        g1 = res_big["features"]["G1"]
        self.assertEqual(g1["welch_status"], "ZERO_VARIANCE_SEPARATED")
        self.assertIsNone(g1["welch_p"])
        self.assertEqual(g1["p_primary_source"], "exact_perm")
        self.assertLess(g1["bh_fdr_q"], 0.01)

        # 4. Fail-loud guards: overlapping donors, blank unit_key, zero-match group
        paired_recs = [
            {"arm": "Pre", "donor_id": "P1", "X": 1.0}, {"arm": "Pre", "donor_id": "P2", "X": 2.0},
            {"arm": "Post", "donor_id": "P1", "X": 5.0}, {"arm": "Post", "donor_id": "P2", "X": 6.0},
        ]
        with self.assertRaises(ValueError):
            su.compare_two_group_panel(paired_recs, group_key="arm", group_a="Pre", group_b="Post", value_keys=["X"])
        ov = su.compare_two_group_panel(
            paired_recs, group_key="arm", group_a="Pre", group_b="Post", value_keys=["X"], allow_shared_units=True,
        )
        self.assertEqual(ov["n_shared_units"], 2)
        with self.assertRaises(ValueError):
            su.compare_two_group_panel(
                [{"arm": "A", "donor_id": "", "X": 1.0}, {"arm": "B", "donor_id": "B1", "X": 2.0}],
                group_key="arm", group_a="A", group_b="B", value_keys=["X"],
            )
        with self.assertRaises(ValueError):
            su.compare_two_group_panel(recs, group_key="arm", group_a="MissingArm", group_b="Ctrl", value_keys=["TBK1"])

    def test_post_wave6b_sign_divergence_and_parent_donor_nesting(self) -> None:
        # 1. linear_vs_log2_sign_divergent on welch_rpm_log2 (outlier heavy tail vs underpowered/tie)
        div = su.welch_rpm_log2([0.0, 0.0, 0.0, 100.0], [5.0, 5.0, 5.0, 5.0], pseudocount=0.1)
        self.assertGreater(div["delta_rpm"], 0.0)
        self.assertLess(div["log2fc"], 0.0)
        self.assertTrue(div["linear_vs_log2_sign_divergent"])

        conc = su.welch_rpm_log2([10.0, 12.0, 14.0], [1.0, 2.0, 3.0], pseudocount=0.1)
        self.assertFalse(conc["linear_vs_log2_sign_divergent"])

        under = su.welch_rpm_log2([10.0], [1.0], pseudocount=0.1)
        self.assertIsNone(under["log2fc"])
        self.assertIs(under["linear_vs_log2_sign_divergent"], False)

        # 2. compare_two_group_panel omits parent_donor_* when parent_donor_key is None
        base_recs = [
            {"arm": "Case", "well_id": "W1", "donor": "D1", "G1": 0.0},
            {"arm": "Case", "well_id": "W2", "donor": "D1", "G1": 0.0},
            {"arm": "Case", "well_id": "W3", "donor": "D2", "G1": 0.0},
            {"arm": "Case", "well_id": "W4", "donor": "D2", "G1": 100.0},
            {"arm": "Ctrl", "well_id": "W5", "donor": "D3", "G1": 5.0},
            {"arm": "Ctrl", "well_id": "W6", "donor": "D3", "G1": 5.0},
            {"arm": "Ctrl", "well_id": "W7", "donor": "D4", "G1": 5.0},
            {"arm": "Ctrl", "well_id": "W8", "donor": "D4", "G1": 5.0},
        ]
        no_pdk = su.compare_two_group_panel(
            base_recs, group_key="arm", group_a="Case", group_b="Ctrl", value_keys=["G1"], unit_key="well_id",
        )
        self.assertNotIn("parent_donor_key", no_pdk)
        self.assertNotIn("donor_level_achievable_p_floor", no_pdk["features"]["G1"])
        self.assertTrue(no_pdk["features"]["G1"]["linear_vs_log2_sign_divergent"])

        # 3. Disjoint nested replicates fail loud unless allow_nested_replicates=True
        with self.assertRaisesRegex(ValueError, "NESTED_REPLICATES_USE_DONOR_COLLAPSE"):
            su.compare_two_group_panel(
                base_recs, group_key="arm", group_a="Case", group_b="Ctrl",
                value_keys=["G1"], unit_key="well_id", parent_donor_key="donor",
            )
        ok_nested = su.compare_two_group_panel(
            base_recs, group_key="arm", group_a="Case", group_b="Ctrl",
            value_keys=["G1"], unit_key="well_id", parent_donor_key="donor", allow_nested_replicates=True,
        )
        self.assertEqual(ok_nested["unit_of_inference"], "PSEUDOREPLICATED_NESTED_REPLICATES_OVERRIDE")
        self.assertTrue(ok_nested["pseudoreplicated_below_donor_level"])
        self.assertEqual(ok_nested["n_parent_donors_a"], 2)
        self.assertEqual(ok_nested["n_parent_donors_b"], 2)
        # Disjoint 2 vs 2 donor permutation floor = 2/C(4,2) = 0.333333, distinct from well-level 2/C(8,4) = 0.028571
        self.assertAlmostEqual(ok_nested["features"]["G1"]["donor_level_achievable_p_floor"], 1.0 / 3.0, places=5)
        self.assertAlmostEqual(ok_nested["features"]["G1"]["min_possible_p"], 2.0 / 70.0, places=5)

        # 4. Single-donor / shared-parent replicates raise SHARED_PARENT_DONORS and emit paired donor floor=1.0
        single_donor_recs = [
            {"arm": "KD", "well_id": f"K{i}", "donor": "WTC11", "G1": 10.0 + i} for i in range(4)
        ] + [
            {"arm": "Ctrl", "well_id": f"C{i}", "donor": "WTC11", "G1": 1.0 + i * 0.1} for i in range(4)
        ]
        with self.assertRaisesRegex(ValueError, "SHARED_PARENT_DONORS_USE_PAIRED_OR_EXPLICIT_OVERRIDE"):
            su.compare_two_group_panel(
                single_donor_recs, group_key="arm", group_a="KD", group_b="Ctrl",
                value_keys=["G1"], unit_key="well_id", parent_donor_key="donor",
            )
        ok_sd = su.compare_two_group_panel(
            single_donor_recs, group_key="arm", group_a="KD", group_b="Ctrl",
            value_keys=["G1"], unit_key="well_id", parent_donor_key="donor", allow_nested_replicates=True,
        )
        self.assertEqual(ok_sd["unit_of_inference"], "PSEUDOREPLICATED_SHARED_PARENT_DONORS_OVERRIDE")
        self.assertEqual(ok_sd["n_shared_parent_donors"], 1)
        self.assertEqual(ok_sd["features"]["G1"]["donor_level_achievable_p_floor"], 1.0)

        # 5. Inconsistent unit->parent donor mapping fails unconditionally even with override
        bad_map = [
            {"arm": "A", "well_id": "W1", "donor": "D1", "G1": 1.0},
            {"arm": "A", "well_id": "W1", "donor": "D2", "G1": 2.0},
            {"arm": "B", "well_id": "W2", "donor": "D3", "G1": 3.0},
        ]
        with self.assertRaisesRegex(ValueError, "INCONSISTENT_UNIT_TO_PARENT_DONOR_MAP"):
            su.compare_two_group_panel(
                bad_map, group_key="arm", group_a="A", group_b="B",
                value_keys=["G1"], unit_key="well_id", parent_donor_key="donor", allow_nested_replicates=True,
            )

        # 6. SINGLE_UNIT_UNDERPOWERED precedence preserved even with parent_donor_key
        under_recs = [
            {"arm": "A", "well_id": "W1", "donor": "D1", "G1": 1.0},
            {"arm": "B", "well_id": "W2", "donor": "D1", "G1": 2.0},
            {"arm": "B", "well_id": "W3", "donor": "D1", "G1": 3.0},
        ]
        u_res = su.compare_two_group_panel(
            under_recs, group_key="arm", group_a="A", group_b="B",
            value_keys=["G1"], unit_key="well_id", parent_donor_key="donor", allow_nested_replicates=True,
        )
        self.assertEqual(u_res["unit_of_inference"], "SINGLE_UNIT_UNDERPOWERED")
        self.assertEqual(u_res["bh_fdr_status"], "OMITTED_ZERO_ELIGIBLE_TESTS")
        self.assertNotIn("bh_fdr_q", u_res["features"]["G1"])
        self.assertNotIn("min_possible_fdr_single_hit", u_res["features"]["G1"])

    def test_annotate_bh_fdr_rows_and_all_null_underflow_guards(self) -> None:
        """Verify annotate_bh_fdr_rows clean omission, tiny-p monotone formatting, and check_work_outputs parity."""
        # 1. Tiny p < 5e-7 must NEVER round q to 0.0 < p_primary (prevents BH_FDR_LESS_THAN_P)
        rows_map = {
            "G1": {"perm_p": 1.2e-7, "ok": True},
            "G2": {"perm_p": 0.04, "ok": True},
            "G3": {"perm_p": 0.001, "ok": False},
        }
        m_t, st = su.annotate_bh_fdr_rows(rows_map, eligible_fn=lambda r: bool(r["ok"]))
        self.assertEqual((m_t, st), (2, "BH_FDR_COMPUTED"))
        self.assertGreaterEqual(rows_map["G1"]["bh_fdr_q"], 1.2e-7)
        self.assertAlmostEqual(rows_map["G1"]["bh_fdr_q"], 2.4e-7, places=12)
        self.assertAlmostEqual(rows_map["G2"]["bh_fdr_q"], 0.04, places=6)
        self.assertIsNone(rows_map["G3"]["bh_fdr_q"])

        # 2. m_tested == 0 pops stale/all-null bh_fdr_q cleanly across all rows
        suppressed_rows = [{"perm_p": 0.01, "bh_fdr_q": 0.99, "ok": False} for _ in range(10)]
        m0, st0 = su.annotate_bh_fdr_rows(
            suppressed_rows, eligible_fn=lambda r: bool(r["ok"]), suppress_reason="SUPPRESSED_CEILING",
        )
        self.assertEqual((m0, st0), (0, "SUPPRESSED_CEILING"))
        self.assertTrue(all("bh_fdr_q" not in r for r in suppressed_rows))

        # 3. Missing p_key across all rows fails loud (zero silent typo masking)
        with self.assertRaisesRegex(KeyError, "BH_FDR_MISSING_P_KEY"):
            su.annotate_bh_fdr_rows([{"other_p": 0.05}], p_key="perm_p")
        with self.assertRaises(TypeError):
            su.annotate_bh_fdr_rows(["not_a_dict"])  # type: ignore[list-item]

        # 4. Underpowered 10-feature compare_two_group_panel passes check_work_outputs ALL_NULL_EMITTED_COLUMN (0 errors!)
        import importlib.util
        from pathlib import Path

        repo_root = Path(__file__).resolve().parents[2]
        spec = importlib.util.spec_from_file_location("cwo_stats_test", repo_root / "scripts" / "check_work_outputs.py")
        assert spec and spec.loader
        cwo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cwo)

        vkeys = [f"G{i}" for i in range(10)]
        under10 = [
            {"arm": "A", "u": "U1", **{g: 10.0 + i for i, g in enumerate(vkeys)}},
            {"arm": "B", "u": "U2", **{g: 1.0 + i for i, g in enumerate(vkeys)}},
            {"arm": "B", "u": "U3", **{g: 2.0 + i for i, g in enumerate(vkeys)}},
        ]
        panel10 = su.compare_two_group_panel(
            under10, group_key="arm", group_a="A", group_b="B", value_keys=vkeys, unit_key="u",
        )
        self.assertEqual(panel10["bh_fdr_status"], "OMITTED_ZERO_ELIGIBLE_TESTS")
        errs: list[str] = []
        cwo._check_table_all_null_rows(list(panel10["features"].values()), "dummy.json", "features", errs)
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
