"""v2.12.0 prospective portfolio overrides (zero diff on frozen historical CSVs).

Applies Package C governance & biophysical revisions (EALS-030 SARM1 modality/TRL decoupling,
EALS-021 Icerguastat reclassification to TIER_4_PARKED_INSUFFICIENT_EVIDENCE, EALS-006 KCNQ2
Joseph-2025-calibrated heteromer interpolation, EALS-020 Apilimod qualitative ODE reframing),
Package B gnomAD v4.1.1 active constraint synchronization, and Package D late-2026 caveats
(EALS-045 Chandran 2026 PMID:42677823 PD-vs-ALS plasma EV counter-screen; EALS-033 Lee 2026
PMID:41830063 HML-2 AAV9 transgenic-mouse circularity note).
"""
from __future__ import annotations

V2120_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "S06": {
        "decision": "KEEP_EXPLORATORY_UNPROVEN",
        "epistemic_state": "UNPROVEN_UNTESTED",
        "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
        "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
        "model_prior_dependency": "COARSE_PRIOR_ONLY:Single_Kd_8protomer_qualitative_MWC_schematic_and_1x_parallel_Bliss_to_2_to_7x_epistatic_bounds",
        "key_quantitative_anchor_append": (
            " [Modality & constraint calibration: SARM1 target biology in axonal Wallerian degeneration is supported, "
            "but the named non-covalent ARM-TIR T-lock chemistry has 0/57 RCSB PDB human co-crystals and 0 verified leads, "
            "decoupling this modality to preclinical discovery (Keep Exploratory) rather than borrowing competitor Phase 1/NCE readiness; "
            "stylized single-Kd 8-protomer MWC schematic (L0=8, c=0.01; true 0.5x baseline IC50) illustrates biphasic activation alongside "
            "Leahey 2025's empirical 122/122 median 8.6x IC50/C_act separation (PMID:42380237); "
            "live gnomAD v4.1.1 MANE LOEUF=1.143 (60/65.1 LoF); "
            "unadjusted n=3 vs 3 iPSC-neuron SARM1 contrast prospectively weighted low]"
        ),
    },
    "C021": {
        "decision": "KEEP_EXPLORATORY_UNPROVEN",
        "epistemic_state": "UNPROVEN_UNTESTED",
        "scientific_actionability_tier": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
        "clinical_readiness_trl": "TRL_4_ACTIVE_PH1_CLASS_OR_NCE",
        "next_gate_experimental_class": "TRANSLATIONAL_BIOMARKER_OR_PH1B_PKPD_GATE",
        "primary_modality_specific": "Oral_Small_Molecule_Proteostasis_Modulator_Icerguastat_IFB088",
        "unsolved_hurdle_count": "3",
        "unsolved_hurdles_structured": (
            "UNMEASURED_HUMAN_CSF_KPUU_AND_LOW_PLASMA_CMAX_25MG_BID;"
            "UNRESOLVED_TWO_SUDDEN_DEATH_CARDIAC_SAFETY_SIGNAL_IN_NCT05508074;"
            "DISPUTED_PPP1R15A_TARGET_ENGAGEMENT_AND_NULL_ITT_ALSFRSR"
        ),
        "key_quantitative_anchor": (
            "Tier 4 Parked Watchlist (held unproven rather than falsified to preserve symmetric PK/safety standards "
            "with EALS-020): in exploratory bulbar-onset Phase 2 TRIALS (NCT05508074, N=51, 88.2% sporadic; Attarian et al. "
            "Brain Dec 8, 2026 PMID:43152665), 25 mg BID oral icerguastat recorded identical overall SAE incidence versus "
            "placebo (23.5%: 8/34 vs 4/17), non-significant all-cause mortality (5/34 [14.7%] vs 2/17 [11.8%], Fisher p=1.00), "
            "and baseline severity imbalance favoring placebo (lower ALSFRS-R, faster progression, higher NfL in active arm), "
            "with exploratory between-arm PD shifts in plasma TGF-beta1, urinary p75ECD/creatinine, and EV-DNAJC7 alongside "
            "null ITT ALSFRS-R (p=0.923), flat GDF15, and null NfL (p=0.609). However, human CSF PK/Kp,uu remains unmeasured "
            "(total plasma geometric mean Cmax 61.0 nM in ALS and 35.2 nM in healthy volunteers NCT03610334, CL/F 580-1,388 L/h, "
            "41-71x below 2.5 uM before protein binding; modeled unbound brain exposure ~5-20 nM), reconstituted assays "
            "refute direct PPP1R15A inhibition (PMID:28447936; alternative GluN2B/PHB2 activity requires 1-5 uM, PMID:43036320), "
            "and 2/34 unexplained sudden/cardiac arrests (vs 0/17, p=0.547; one confounded by concomitant amphotericin B, "
            "tramadol, and escitalopram) plus elevated falls (8/34 vs 0/17, p=0.0405) remain an unresolved safety signal "
            "prompting added cardiac monitoring."
        ),
        "discriminating_next_test": (
            "(1) Measure paired human plasma and lumbar CSF unbound icerguastat PK (Kp,uu and steady-state Ctrough,u) against "
            "cellular proteostasis potency; (2) adjudicate cardiac/QT arrhythmic safety prospectively (ECG/Holter monitoring "
            "following the 2 unexplained sudden deaths in NCT05508074, PMID:43152665); and (3) establish reproducible target "
            "engagement beyond disputed PPP1R15A biochemistry before any adequately powered efficacy trial."
        ),
    },
    "C006": {
        "model_prior_dependency": (
            "COARSE_PRIOR_ONLY:Joseph2025_calibrated_heteromer_interpolation_SantaLucia_Tm_and_WT_AlphaGenome_Intron5_ISE"
        ),
        "key_quantitative_anchor_append": (
            " [Joseph 2025 calibrated channel-loss bound: anchoring partial dominant-negative penetrance to Joseph et al. 2025 "
            "PMID:41174170 Fig. 3h 1:1 CHO-KCNQ3 heteromer loss (43.8% at p=0.50; 117.3 vs 208.6 pA/pF) yields 18.7-20.8% "
            "interpolated M-current loss at Brown LSV 1 dPSI=0.2139 (14.9-16.7% at LSV 2 dPSI=0.1697), retiring uncalibrated "
            "complete single-subunit poisoning; live gnomAD v4.1.1 MANE LOEUF=0.258, pLI=1.000]"
        ),
    },
    "C020": {
        "model_prior_dependency": (
            "COARSE_PRIOR_ONLY:Qualitative_pulsed_PKPD_regime_bifurcation_osmotic_deadzone_vs_coupled_PI3P_LRRK2_CASM"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "[MODEL_PRIOR] q48h/q72h passes ~79% (64/81) in decoupled osmotic Model 1 vs ~30% (24/81) at matched 10-20h repair and 0% (0/81) at 24-48h postmitotic repair in zero-dead-zone coupled +PI(3)P->LRRK2/CASM Model 2 (PMID:42900584; PMID:42994990)",
                "qualitative pulsed-PK/PD regime analysis separates a wider decoupled osmotic vacuolation window (Model 1) from a narrow or absent window under zero-dead-zone coupled +PI(3)P->LRRK2/CASM stress kinetics (Model 2; PMID:42900584; PMID:42994990)",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "resolving the [MODEL_PRIOR] ODE sensitivity where 6.5-8.0 nM unbound Cmax passes ~79% [64/81] in decoupled dead-zone Model 1 vs ~30% [24/81] at matched 10-20h repair and 0% [0/81] at 24-48h postmitotic repair in zero-dead-zone coupled +PI(3)P->LRRK2/CASM Model 2",
                "empirically distinguishing decoupled osmotic vacuolation kinetics (Model 1) from zero-dead-zone coupled +PI(3)P->LRRK2/CASM repair limits (Model 2) across pulsed 6.5-8.0 nM unbound exposure without relying on unmeasured ODE rate constants",
            ),
        ],
    },
    "DN-12": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 MANE ENST00000308162 LOEUF=0.408, pLI=0.990, mis_z=3.38",
                "gnomAD v4.1.1 MANE ENST00000308162 LOEUF=0.387, pLI=0.993, missense Z=4.018",
            ),
        ],
        "key_quantitative_anchor_append": (
            " Cross-disease specificity caveat: Chandran et al. 2026 (Ann Neurol, PMID:42677823) reported plasma EV "
            "(L1CAM+-enriched) CFL1 is elevated specifically in Parkinson's disease versus healthy controls (AUC=0.87) "
            "and progressive supranuclear palsy (AUC=0.914) with specificity tested against ALS; while plasma EV-CFL1 is "
            "analytically distinct from total CSF AQUA PRM-MS, this mandates a Parkinson's/synucleinopathy counter-screen."
        ),
        "discriminating_next_test_append": (
            " Include a Parkinson's disease and synucleinopathy disease-specificity counter-screen separating total CSF "
            "PRM-MS CFL1 from plasma EV (L1CAM+-enriched) CFL1 (Chandran et al. 2026 Ann Neurol, PMID:42677823)."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " Separately, Lee et al. 2026 (Brain, PMID:41830063) showed ICV AAV9-amiRNA HERV-K HML-2 env knockdown "
            "attenuates motor deficits in an HML-2 Env transgenic mouse model, a circular transgene-knockdown paradigm "
            "that does not establish endogenous human sporadic ALS HERV-K causality."
        ),
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 LOEUF=1.529, 26/23.6 obs/exp LoF",
                "gnomAD v4.1.1 MANE LOEUF=1.231, 31/34.0 obs/exp LoF",
            ),
        ],
    },
    "L02": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 MANE LOEUF=1.010",
                "gnomAD v4.1.1 MANE LOEUF=0.970",
            ),
        ],
    },
    "L03": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 MANE ENST00000620254: pLI=1.000, LOEUF=0.274, 29/144.5 obs/exp LoF, missense Z=6.94",
                "gnomAD v4.1.1 MANE ENST00000620254: pLI=1.000, LOEUF=0.249, 29/158.7 obs/exp LoF, missense Z=8.295",
            ),
        ],
    },
    "L06": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1.1 pLI=0.978, LOEUF=0.487; gnomAD v4.1 LOEUF=0.505",
                "gnomAD v4.1.1 MANE pLI=0.978, LOEUF=0.487",
            ),
        ],
    },
    "DN-02": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 LOEUF=0.231, pLI=1.00",
                "gnomAD v4.1.1 MANE LOEUF=0.241, pLI=1.000",
            ),
        ],
    },
    "DN-04": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 pLI=1.00/LOEUF=0.248",
                "gnomAD v4.1.1 MANE pLI=1.000/LOEUF=0.216",
            ),
        ],
    },
    "DN-05": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 population constraint is LOEUF=0.689",
                "gnomAD v4.1.1 MANE population constraint is LOEUF=0.741",
            ),
        ],
    },
    "DN-07": {
        "key_quantitative_anchor_replacements": [
            (
                "no gnomAD v4.1 pLoF depletion is observed (LOEUF=1.192",
                "no gnomAD v4.1.1 MANE pLoF depletion is observed (LOEUF=1.091",
            ),
        ],
    },
    "DN-06": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 pLoF depletion (LOEUF=1.286, pLI=3.04e-26, 72/68.14 obs/exp)",
                "gnomAD v4.1.1 MANE pLoF depletion (LOEUF=1.264, pLI=0.000, 101/94.3 obs/exp)",
            ),
        ],
    },
    "DN-11": {
        "key_quantitative_anchor_replacements": [
            (
                "ENST00000410059 LOEUF=0.378, pLI=1.000",
                "gnomAD v4.1.1 MANE ENST00000410059 LOEUF=0.365, pLI=1.000",
            ),
        ],
    },
    "DN-10": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 MANE ENST00000377770 LOEUF=0.751",
                "gnomAD v4.1.1 MANE ENST00000377770 LOEUF=0.688",
            ),
        ],
    },
}
