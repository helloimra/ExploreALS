"""Unit tests for carbon_als.finemapping, carbon_als.allostery_pkpd, and synthetic expansion_loaders math."""

from __future__ import annotations

import math
import unittest

import numpy as np
from scipy import stats

from tests._bootstrap import ensure_paths

ensure_paths()


class TestFinemappingMath(unittest.TestCase):
    def test_rss_diagnostics_susie_coloc_and_anti_cancellation(self) -> None:
        from carbon_als.finemapping import (
            coloc_abf,
            coloc_from_log_abfs,
            estimate_s_rss_null_mle,
            finite_sample_z_adjust,
            kriging_rss_diagnostics,
            susie_rss,
            wakefield_log_abf,
        )

        rng = np.random.default_rng(75)
        p = 60
        idx = np.arange(p)
        R = np.power(0.85, np.abs(idx[:, None] - idx[None, :]))
        L = np.linalg.cholesky(R + 1e-8 * np.eye(p))
        b = np.zeros(p)
        b[20] = 7.5
        z_clean = R @ b + 0.4 * (L @ rng.standard_normal(p))
        self.assertLessEqual(estimate_s_rss_null_mle(z_clean, R), 0.05)
        self.assertEqual(kriging_rss_diagnostics(z_clean, R, s_hat=0.01)["n_flip_outliers"], 0)

        z_flip = z_clean.copy()
        z_flip[1::2] *= -1.0
        self.assertGreaterEqual(estimate_s_rss_null_mle(z_flip, R), 0.30)
        self.assertGreaterEqual(kriging_rss_diagnostics(z_flip, R, s_hat=0.01)["n_flip_outliers"], 1)
        self.assertLess(float(finite_sample_z_adjust(np.array([6.0]), 100)[0]), 6.0)
        self.assertEqual(float(finite_sample_z_adjust(np.array([6.0]), None)[0]), 6.0)

        # Collinear r=0.985 LD mismatch blow-up MUST be blocked
        R_col = np.eye(20)
        R_col[5, 6] = R_col[6, 5] = 0.985
        z_can = np.zeros(20)
        z_can[5], z_can[6] = 4.2, 0.2
        su_can = susie_rss(z_can, R_col, L=5, s_hat=0.01)
        self.assertEqual(len(su_can["credible_sets"]), 0)
        self.assertTrue(any(any("ld_cancellation" in rs for rs in r.get("rejection_reasons", [])) for r in su_can["rejected_credible_sets"]))

        # Genuine 2-signal locus preserves both credible sets
        b_two = np.zeros(p)
        b_two[15], b_two[20] = 10.0, 6.5
        su_two = susie_rss(R @ b_two, R, L=5, s_hat=0.01)
        self.assertTrue(su_two["converged"])
        self.assertEqual({cs["top_idx"] for cs in su_two["credible_sets"]}, {15, 20})

        # Off-window distinct QTL peak drives PP.H3 > 0.80
        se = np.full(p, 0.05)
        off_l1 = np.zeros(50)
        off_l2 = np.zeros(50)
        off_l2[10] = 25.0
        pp_off = coloc_from_log_abfs(
            wakefield_log_abf((R[:, 20] * 6.0) * se, se, 0.04),
            wakefield_log_abf((R[:, 20] * 2.5) * se, se, 0.0225),
            off_l1=off_l1,
            off_l2=off_l2,
        )
        self.assertGreater(pp_off["PP.H3"], 0.80)
        self.assertLess(pp_off["PP.H4"], 0.20)
        self.assertAlmostEqual(sum(pp_off.values()), 1.0, places=4)

        # Exact coloc_abf & wakefield_log_abf checks: shared causal variant -> PP.H4 > 0.95; null -> PP.H0 > 0.95
        b1_shared = (R[:, 20] * 7.0) * se
        b2_shared = (R[:, 20] * 6.0) * se
        pp_h4 = coloc_abf(b1_shared, se, b2_shared, se)
        self.assertGreater(pp_h4["PP.H4"], 0.95)
        self.assertAlmostEqual(sum(pp_h4.values()), 1.0, places=4)

        pp_h0 = coloc_abf(np.zeros(p), se, np.zeros(p), se)
        self.assertGreater(pp_h0["PP.H0"], 0.95)
        self.assertAlmostEqual(sum(pp_h0.values()), 1.0, places=4)

        # Closed-form Wakefield log-ABF identity check at beta=0.2, se=0.05, W=0.04
        w, v, z2 = 0.04, 0.05**2, (0.2 / 0.05) ** 2
        r_shrink = w / (w + v)
        exp_labf = 0.5 * (math.log(1.0 - r_shrink) + r_shrink * z2)
        self.assertAlmostEqual(float(wakefield_log_abf(np.array([0.2]), np.array([0.05]), w)[0]), exp_labf, places=10)

    def test_harmonize_cojo_exact_math_smr_bound_and_dprime(self) -> None:
        from carbon_als.finemapping import (
            check_smr_gwas_lower_bound,
            cojo_conditional_one,
            compute_dprime_bound,
            harmonize_beta_strict,
            resolve_cp5_qtl_sign_key,
        )

        self.assertEqual(harmonize_beta_strict("A", "G", "A", "G", 0.25), 0.25)
        self.assertEqual(harmonize_beta_strict("A", "G", "G", "A", 0.25), -0.25)
        self.assertEqual(harmonize_beta_strict("A", "G", "T", "C", 0.25), 0.25)
        self.assertEqual(harmonize_beta_strict("A", "G", "C", "T", 0.25), -0.25)
        self.assertEqual(harmonize_beta_strict("A", "T", "A", "T", 0.25, f_ref=0.20, f_src=0.22), 0.25)
        self.assertEqual(harmonize_beta_strict("A", "T", "T", "A", 0.25, f_ref=0.20, f_src=0.79), -0.25)
        self.assertIsNone(harmonize_beta_strict("A", "T", "A", "T", 0.25, f_ref=0.49, f_src=0.49))
        self.assertIsNone(harmonize_beta_strict("A", "T", "A", "T", 0.25, f_ref=None, f_src=0.20))
        self.assertIsNone(harmonize_beta_strict("A", "T", "A", "T", 0.25, f_ref=0.20, f_src=0.80))

        # Exact closed-form 2-SNP COJO parity (equal N & unequal N weighting)
        r_ld = 0.5
        R2 = np.array([[1.0, r_ld], [r_ld, 1.0]])
        b2 = np.array([0.08, 0.04])
        s2 = np.array([0.02, 0.01])
        z0, z1 = b2[0] / s2[0], b2[1] / s2[1]  # 4.0, 4.0
        cojo_eq = cojo_conditional_one(0, [1], b2, s2, np.array([50_000.0, 50_000.0]), R2)
        exp_denom = 1.0 - r_ld**2
        exp_beta_eq = s2[0] * (z0 - r_ld * z1) / exp_denom
        exp_se_eq = s2[0] / math.sqrt(exp_denom)
        self.assertEqual(cojo_eq["status"], "OK")
        self.assertAlmostEqual(cojo_eq["beta_cond"], exp_beta_eq, places=5)
        self.assertAlmostEqual(cojo_eq["se_cond"], exp_se_eq, places=5)

        # Unequal N shrinks effective correlation by sqrt(n_min / n_max)
        n_uneq = np.array([25_000.0, 100_000.0])  # sqrt(0.25) = 0.5 -> r_eff = 0.25
        cojo_uneq = cojo_conditional_one(0, [1], b2, s2, n_uneq, R2)
        r_eff = r_ld * 0.5
        exp_beta_uneq = s2[0] * (z0 - r_eff * z1) / (1.0 - r_eff**2)
        self.assertAlmostEqual(cojo_uneq["beta_cond"], exp_beta_uneq, places=5)
        self.assertNotAlmostEqual(cojo_uneq["beta_cond"], cojo_eq["beta_cond"], places=3)

        # Collinear VIF >= 5 refusal
        R_nested = np.array([[1.0, 0.5438, -0.5200], [0.5438, 1.0, 0.4400], [-0.5200, 0.4400, 1.0]])
        c_hi = cojo_conditional_one(0, [1, 2], np.array([0.08, 0.04, -0.01]), np.array([0.015, 0.014, 0.016]), np.array([60000.0] * 3), R_nested)
        self.assertEqual(c_hi["status"], "BLOCKED_HIGH_VIF_GE_5")
        self.assertIsNone(c_hi["beta_cond"])
        self.assertEqual(cojo_conditional_one(1, [1], b2, s2, np.array([60000.0, 60000.0]), np.eye(2))["status"], "IS_CONDITIONING_SNP")

        # SMR lower bound
        lb = check_smr_gwas_lower_bound(1.930153e-7, {"L1_rs2239910": 2.93, "rs739439": 5.35})
        self.assertTrue(5.20 < lb["strict_min_abs_z_gwas"] < 5.21)
        self.assertFalse(lb["candidates"]["L1_rs2239910"]["can_drive_smr_alone"])
        self.assertTrue(lb["candidates"]["rs739439"]["can_drive_smr_alone"])

        # QTL sign keys & signed |D'| bound (both r > 0 and r < 0 branches!)
        self.assertEqual(resolve_cp5_qtl_sign_key("Bryois_Microglia"), "bry_sign")
        self.assertEqual(resolve_cp5_qtl_sign_key("MiGA_THA"), "hum_sign")
        self.assertEqual(resolve_cp5_qtl_sign_key("Humphrey_Lumbar_splicing"), "hum_sign")
        with self.assertRaises(ValueError):
            resolve_cp5_qtl_sign_key("UnknownResource")

        dp_pos = compute_dprime_bound(0.5438, 0.1978, 0.4304)
        self.assertTrue(dp_pos is not None and 0.90 < dp_pos <= 1.0)
        dp_neg = compute_dprime_bound(-0.20, 0.25, 0.30)
        exp_neg = abs(-0.20 * math.sqrt(0.25 * 0.75 * 0.30 * 0.70)) / min(0.25 * 0.30, 0.75 * 0.70)
        self.assertAlmostEqual(dp_neg or 0.0, exp_neg, places=9)
        self.assertEqual(compute_dprime_bound(-0.40, 0.25, 0.30), 1.0)
        self.assertIsNone(compute_dprime_bound(0.5, 0.0, 0.5))


class TestAllosteryPKPD(unittest.TestCase):
    def test_mwc_calibration_hetero_octamer_and_synergy_sweep(self) -> None:
        from carbon_als.allostery_pkpd import (
            calibrate_bexi_mwc_to_empirical,
            compute_cd38_cadpr_dilution_and_audit_bound,
            hetero_octamer_tlock_inhibition,
            sarm1_octamer_mwc_biphasic_schematic,
            sweep_sarm1_mwc_threshold_synergy,
        )

        # Single-Kd 8-protomer MWC schematic: true baseline-referenced IC50 = 0.5 * y0, monotonic at L0=0
        sch = sarm1_octamer_mwc_biphasic_schematic(l0=8.0, c_kr_over_kt=0.01, n_protomers=8)
        self.assertAlmostEqual(sch["baseline_activity_y0"], 1.0 / 9.0, places=4)
        self.assertAlmostEqual(sch["ic50_activity_over_baseline"], 0.5, places=3)
        self.assertGreater(sch["peak_fold_activation"], 4.0)
        self.assertGreater(sch["ic50_to_peak_dose_ratio"], 20.0)
        sch_zero = sarm1_octamer_mwc_biphasic_schematic(l0=0.0, c_kr_over_kt=0.01, n_protomers=8)
        self.assertEqual(sch_zero["peak_fold_activation"], 1.0)
        self.assertAlmostEqual(sch_zero["true_ic50_conc_over_kr"], 1.0, places=3)

        cal = calibrate_bexi_mwc_to_empirical(target_ic50_over_peak_ratio=8.6, target_peak_fold=2.8, n_sites=6)
        self.assertLess(abs(cal["ic50_to_peak_dose_ratio"] - 8.6), 0.4)
        self.assertGreater(cal["peak_fold_activation"], 2.4)

        # Zero-concentration boundary invariant: treated == baseline, 0% inhibition
        zero_inh = hetero_octamer_tlock_inhibition(0.0, gof_allele_fraction=0.5)
        self.assertEqual(zero_inh["treated_fractional_activity"], zero_inh["baseline_fractional_activity"])
        self.assertEqual(zero_inh["percent_inhibition"], 0.0)

        wt_hom = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=0.0)
        het_gof = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=0.5)
        hom_gof = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=1.0)
        self.assertGreater(wt_hom["percent_inhibition"], het_gof["percent_inhibition"])
        self.assertGreater(het_gof["percent_inhibition"], hom_gof["percent_inhibition"])
        self.assertEqual(hom_gof["percent_inhibition"], 0.0)

        het_rev = hetero_octamer_tlock_inhibition(100.0, gof_allele_fraction=0.5, d_lock=6.5)
        self.assertTrue(0.30 <= het_rev["treated_fractional_activity"] <= 0.40)

        # Synergy sweep computes real empirical intrinsic_relative_ic90_fold_shift (not hardcoded 1.0)
        mwc_sw = sweep_sarm1_mwc_threshold_synergy()
        rel_vals = [float(r["relative_ic90_fold_shift"]) for r in mwc_sw["grid"]]
        self.assertAlmostEqual(mwc_sw["intrinsic_relative_ic90_fold_shift"], round(float(np.median(rel_vals)), 4), places=4)
        self.assertTrue(0.95 <= mwc_sw["intrinsic_relative_ic90_fold_shift"] <= 1.15)
        self.assertGreaterEqual(mwc_sw["n_active_threshold_combinations"], 10)
        self.assertTrue(2.0 <= float(mwc_sw["threshold_sparing_median_fold"]) <= 12.0)

        cd38_b = compute_cd38_cadpr_dilution_and_audit_bound(0.10, 0.90, 0.50)
        self.assertEqual(cd38_b["selective_sarm1_fluid_cadpr_drop_pct"], 9.0)
        self.assertAlmostEqual(cd38_b["min_offtarget_cd38_inhibition_pct_if_cell_free_plasma"], 44.44, places=2)

    def test_pulsed_pkpd_casm_ode_and_zero_dose_conservation(self) -> None:
        from carbon_als.allostery_pkpd import (
            simulate_coupled_pikfyve_casm_pkpd,
            simulate_pulsed_vs_continuous_pkpd,
            sweep_coupled_pikfyve_casm_sensitivity,
            sweep_pulsed_pkpd_sensitivity,
        )

        # Zero-dose conservation invariant: zero drug -> zero occupancy, zero stress, 0% substrate reduction
        zero_pk = simulate_pulsed_vs_continuous_pkpd([], 72.0, 0.0, 4.5, 1.5)
        self.assertEqual(zero_pk["mean_target_occupancy"], 0.0)
        self.assertEqual(zero_pk["end_vacuolation_stress_index"], 0.0)
        self.assertEqual(zero_pk["end_substrate_pct_reduction"], 0.0)
        zero_casm = simulate_coupled_pikfyve_casm_pkpd([], 72.0, 0.0, 4.5, 1.5)
        self.assertEqual(zero_casm["end_casm_stress_index"], 0.0)
        self.assertEqual(zero_casm["peak_casm_stress_index"], 0.0)

        cont = simulate_pulsed_vs_continuous_pkpd([float(h) for h in range(0, 336, 12)], 336.0, 4.0, 5.0, 4.5)
        pulsed = simulate_pulsed_vs_continuous_pkpd([0.0, 12.0, 24.0, 36.0, 168.0, 180.0, 192.0, 204.0], 336.0, 4.0, 5.0, 4.5)
        self.assertLess(pulsed["end_vacuolation_stress_index"], cont["end_vacuolation_stress_index"])

        sw_q48 = sweep_pulsed_pkpd_sensitivity([float(h) for h in range(0, 336, 48)], 336.0, 6.5, 4.5, 1.5)
        sw_bid = sweep_pulsed_pkpd_sensitivity([float(h) for h in range(0, 336, 12)], 336.0, 3.89, 4.5, 1.5)
        self.assertEqual(sw_q48["n_parameter_combinations"], 81)
        self.assertGreater(sw_q48["killgate_pass_rate"], 0.75)
        self.assertLess(sw_q48["end_vac_median"], 0.05)
        self.assertEqual(sw_bid["killgate_pass_rate"], 0.0)
        self.assertGreater(sw_bid["end_vac_median"], 0.40)

        casm_q48 = sweep_coupled_pikfyve_casm_sensitivity([float(h) for h in range(0, 336, 48)], 336.0, 6.5, 4.5, 1.5)
        casm_q72 = sweep_coupled_pikfyve_casm_sensitivity([0.0, 72.0, 144.0, 216.0, 288.0], 336.0, 8.0, 4.5, 1.5)
        self.assertEqual((casm_q48["n_parameter_combinations"], casm_q48["killgate_pass_rate"]), (81, 0.0))
        self.assertGreater(casm_q48["end_casm_min"], 0.05)
        self.assertEqual((casm_q72["n_parameter_combinations"], casm_q72["killgate_pass_rate"]), (81, 0.0))

        casm_decay = simulate_coupled_pikfyve_casm_pkpd([0.0], 168.0, 8.0, 4.5, 1.5, ec50_casm=0.22, tau_casm_repair_h=24.0)
        self.assertLess(casm_decay["end_casm_stress_index"], 0.02 * casm_decay["peak_casm_stress_index"])


class TestExpansionLoadersSyntheticMath(unittest.TestCase):
    def test_deseq2_size_factors_mt_ribo_exclusion_and_scale_recovery(self) -> None:
        from carbon_als.loaders import expansion_loaders as el

        rng = np.random.default_rng(123)
        n_hk = 220
        true_sf = np.array([0.5, 1.0, 2.0, 4.0], dtype=np.float64)
        true_sf = true_sf / float(np.exp(np.mean(np.log(true_sf))))
        base_expr = rng.uniform(50.0, 500.0, size=(n_hk, 1))
        hk_counts = base_expr * true_sf[None, :]
        # Inject massive MT- / RPL spike ONLY in sample 0 (must be excluded by exclude_mt_ribo=True!)
        mt_spike = np.array([[500_000.0, 100.0, 100.0, 100.0], [400_000.0, 100.0, 100.0, 100.0]])
        counts = np.vstack([hk_counts, mt_spike])
        genes = [f"GENE{i}" for i in range(n_hk)] + ["MT-CO1", "RPL13"]

        sf_est, method = el._compute_deseq2_size_factors(counts, genes, exclude_mt_ribo=True)
        self.assertEqual(method, "deseq2_mor_no_mt_ribo")
        self.assertAlmostEqual(float(np.exp(np.mean(np.log(sf_est)))), 1.0, places=9)
        self.assertTrue(np.allclose(sf_est, true_sf, rtol=1e-6), (sf_est, true_sf))

        # Small-gene fallback returns raw_cpm_fallback cleanly
        _, fb = el._compute_deseq2_size_factors(counts[:10], genes[:10])
        self.assertEqual(fb, "raw_cpm_fallback")

    def test_welch_mwu_zero_variance_separation_and_identical_groups(self) -> None:
        from carbon_als.loaders import expansion_loaders as el

        # Separated zero-variance arms (e.g. [5,5,5] vs [0,0,0]) MUST return p_welch=NaN (never 1.0 or 0.0!)
        sep = el._welch_mwu(np.array([5.0, 5.0, 5.0]), np.array([0.0, 0.0, 0.0]))
        self.assertEqual(sep["diff"], 5.0)
        self.assertTrue(math.isnan(sep["p_welch"]), sep)
        self.assertTrue(math.isnan(sep["t_welch"]), sep)

        # Identical zero-variance arms cleanly return diff=0, t_welch=0.0, p_welch=1.0
        ident = el._welch_mwu(np.array([3.0, 3.0, 3.0]), np.array([3.0, 3.0, 3.0]))
        self.assertEqual((ident["diff"], ident["t_welch"], ident["p_welch"]), (0.0, 0.0, 1.0))

    def test_covariate_adjusted_ols_exact_recovery_cooks_d_and_loo(self) -> None:
        from carbon_als.loaders import expansion_loaders as el

        rng = np.random.default_rng(42)
        n = 12
        is_case = np.array([1.0] * 6 + [0.0] * 6)
        age = np.array([-2.0, -1.0, 0.0, 1.0, 2.0, 0.0, -2.0, -1.0, 0.0, 1.0, 2.0, 0.0])  # orthogonal to is_case
        y = 1.0 + 2.5 * is_case + 0.5 * age + rng.normal(0.0, 0.15, size=n)
        res = el._covariate_adjusted_ols(y, is_case, {"age": age}, max_case_vif=5.0)

        # Verify against manual OLS normal equations
        X = np.column_stack([np.ones(n), is_case, age])
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        resid = y - X @ coef
        df = n - 3
        s2 = float((resid @ resid) / df)
        se = float(math.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]))
        exp_p = float(2.0 * stats.t.sf(abs(float(coef[1]) / se), df=df))

        self.assertAlmostEqual(res["beta_case_adj"], round(float(coef[1]), 4), places=4)
        self.assertAlmostEqual(res["se_case_adj"], round(se, 4), places=4)
        self.assertAlmostEqual(res["covariate_adjusted_nominal_p"], exp_p, places=8)
        self.assertEqual(res["df_resid_adj"], df)
        self.assertTrue(math.isfinite(res["max_cooks_d"]) and math.isfinite(res["loo_max_p"]))
        self.assertLess(res["loo_max_p"], 1e-4)


if __name__ == "__main__":
    unittest.main()
