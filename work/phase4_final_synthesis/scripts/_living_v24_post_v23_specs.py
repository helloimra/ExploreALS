"""Specifications for ExploreALS v2.4.0 Living-Evidence Synthesis (RUN-P4-010) & Targeted Portfolio Cross-Links."""
from __future__ import annotations

RUN_P4_010_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-010",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/03b_apply_nov2026_retrospective_registries.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py"
    ),
    "output_artifacts": (
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS001_COUNTS;DS001_META;DS001_ONEILL;DS003_PB;"
        "DS_EDIN_PB;DS045_TRAUT;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "clinical-trials-database;literature-search-europepmc;pdb-database;"
        "gnomad-database;opentargets-database;scripts.phase4_gates;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-01T17:15:00Z",
    "summary": (
        "Compiled six Living Research Log entries (UPD-2026-12-01-01 through UPD-2026-12-01-06; 35 total entries) "
        "while preserving all 56 hypothesis ranks, tiers, and triage verdicts. Analyses span brain mass-spectrometry "
        "cis-pQTLs (Wingo 2025), LD-clumped MetaBrain Mendelian randomization, NYGC batch/deconvolution structure, "
        "Hop 2026 exome hits and DNAJC7 Hsp70-relay structures, Scramble-masked TARDBP-SFPQ intron retention, "
        "Koide/Ikegami cryptic splicing ceilings, SLITRK2 FUS-ALS scoping, XL20/JRMS TDP-43 small-molecule and "
        "6-PDB NAMPT homodimer evaluations, human spinal microglial NLRP3 vs. rival NLRC4 and STING 9XGR/9XHG "
        "structures, GSE324010 small-RNA batch collapse, multi-TSS ferroptosis and SIGMAR1/VAPB calibration, "
        "antemortem GLAST+ EV/CSF confounding and TMT constant-sum closure, and late-2026 clinical trial reviews "
        "(ADORE, MT-1186-A02, LIGHTHOUSE II, NCT02437110, Fosigotifator PMC13794046 regimen-only analysis, "
        "KETO-ALS, Mecasin, and 6 newly surfaced 2026 studies)."
    ),
}

# Targeted v2.4.0 evergreen portfolio cross-links (0 tier, decision, rank, or hurdle changes across all 56 rows)
V24_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C009": {
        "key_quantitative_anchor_replacements": [
            (
                "and HEALEY eIF2B failures with Fosigotifator (ABBV-CLS-7262, NCT05740813: 120 mg DRR=1.06, independent regimen-only NfL +0.107 p=0.01 vs 240 mg null p=0.1364) and DNL343 (NCT05842941, PMID:42771346: DRR=1.05; shared-placebo p=0.03 collapses to null regimen-only NfL +0.058, p=0.15 once 90.6% shared-placebo overlap is removed)",
                "and HEALEY eIF2B failures with Fosigotifator (ABBV-CLS-7262, NCT05740813, PMID:43071379, PMC13794046, N=310 randomized: 120 mg DRR=1.06 and 240 mg DRR=0.96 despite CSF FGF21 reduction [-6.8 +/- 28.6 and -8.3 +/- 15.9 vs +0.6 +/- 11.1 pg/mL]; shared-placebo serum NfL rose in both arms with overlapping 95% CIs at 120 mg ratio 1.092 [1.011-1.179, p=0.0253; regimen-only +11.29%, p=0.01] and smaller n=78 primary-analyzed 240 mg ratio 1.073 [0.978-1.175, p=0.1364], consistent with same-direction elevation rather than an inverted dose-response) and DNL343 (NCT05842941, PMID:42771346: peer-reviewed DRR=1.04 [0.83-1.32] / CT.gov DRR=1.05 [0.84-1.31]; shared-placebo p=0.03 collapses to null regimen-only NfL +0.058, p=0.15 once 126/139 [90.6%] shared-placebo overlap [analytic rho=0.5349 at 120 mg, 0.4471 at 240 mg] is removed)",
            ),
        ],
    },
    "S09": {
        "key_quantitative_anchor_replacements": [
            (
                "and Ann Neurol Nov 2026 non-randomized HML-2 cART trial (PMID:43104703); gates MN vs glial TPN-101-TP phosphorylation & ALS-validated ORF1p/L1HS enrichment.",
                "while Phase 3 LIGHTHOUSE II (NCT05193994, N=419, terminated for unstratified Triumeq survival futility) and the single-arm NIH 4-drug cART study (NCT02437110, PMID:43104703: 30 treated, 33.3% on-drug attrition [3 AE, 3 protocol violation, 4 withdrawal], -30.7% peripheral HML-2 RNA drop p=0.0001 with null serum NfL, GFAP, cytokines, and ALSFRS-R alongside exploratory uncontrolled 24-week reductions in serum NDE HML-2 RNA [p=0.02] and NDE TDP-43 [p=0.03]) refute HIV-repurposed HML-2 cART without testing biomarker-enriched, potent CNS LINE-1 ORF2p blockade (Censavudine/TPN-101); gates MN vs glial TPN-101-TP phosphorylation & ALS-validated ORF1p/L1HS enrichment.",
            ),
        ],
    },
}
