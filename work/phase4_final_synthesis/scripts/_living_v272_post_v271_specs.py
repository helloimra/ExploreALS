"""Specifications for ExploreALS v2.7.2 Synthesis (RUN-P4-015) & Targeted Portfolio Precision Refinements."""
from __future__ import annotations

RUN_P4_015_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-015",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/16_register_living_intake_v272.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "registries/cohort_overlap_map.csv;registries/living_evidence_updates.csv;"
        "registries/analysis_runs.csv;registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS001_COUNTS;DS001_META;DS001_ONEILL;DS029_SPILL;DS031_ZHANG;DS045_TRAUT;"
        "DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS_PXD035026_NEALS_CSF;DS_CRYPTIC"
    ),
    "tools_and_skills_used": (
        "pubmed-database;literature-search-europepmc;literature-search-biorxiv;"
        "gnomad-database;opentargets-database;carbon_als.release_guards;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-07T18:00:00Z",
    "summary": (
        "Compiled five focused Living Research Log entries (UPD-2026-12-07-09 through UPD-2026-12-07-13; 79 total "
        "entries), registered the 17th participant-overlap group (UK AMBRoSIA/Oxford CSF network "
        "OVL_OXFORD_AMBROSIA_UK_CSF uniting Sheffield PXD053927 and Oxford PXD044274 / PXD051859), and expanded "
        "the verified citation ledger to 836 PMIDs, 692 DOIs, and 226 NCTs while preserving all 57 hypotheses "
        "with 0 tier/rank/decision changes, 0 new Drops, 0 off-portfolio additions across 10 symmetrically scored "
        "splicing and CSF watches, and strict local-only quarantine of all 30 non-CC-BY and PRIDE matrices (55 "
        "core public datasets unchanged). Adds an explicit astrocyte bystander counter-screen hurdle to TRAPPC12 "
        "(EALS-040, retained in Tier 3 #16/57), documents CELF5 (EALS-037) exact-locus FTLD-TDP frontal cortex "
        "survival, PRUNE2 two-locus boundaries, Phase 3 VALOR tofersen CSF GPNMB and PTPRT trajectories, "
        "EALS-002 soluble SCG10 lysis caveat, EALS-044 DPP10 conditional stop-rule watch matching DPP6, and "
        "Sheffield CSF redox sign inversion, delayed-thiol firewall, and 79-month survivor outlier collapse."
    ),
}

# Targeted v2.7.2 precision annotations (0 tier, rank, decision, or evidence-basis flips across all 57 rows)
V272_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "and DEVOTE erratum PMID:42026265 is noted)",
                "and DEVOTE erratum PMID:42026265 is noted; Oxford DIA CSF PXD044274 [PMID:38087504] detects STMN2 [Q93045, 39/40 ALS vs 14/15 control] shifting upward after covariate adjustment [+0.2482, robust HC3 p=0.0376; homoscedastic p=0.127; BH-FDR=0.188; unadjusted +0.0908, p=0.456] alongside cytosolic lysis [rho=+0.3522, p=0.00538], flagging an opposite-direction soluble tryptic SCG10 lysis caveat)",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "under Wingo protein polarity; ALS-vs-BD PP.H4=0.464].",
                "under Wingo protein polarity; ALS-vs-BD PP.H4=0.464]; single-donor Oxford Nanopore (ONT) TDP-43 knockdown [Tanaka 2025 PMID:40670663] shows whole-gene SARM1 depletion [-1.0054 log2FC, adj. p=4.85e-49] with 0 concordant cryptic exons.",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "and ARHGAP5 [Hop p=0.00105].",
                "and ARHGAP5 [Hop p=0.00105]; unquantified healthy cortical sorted-nuclei (FANS) Iso-Seq [10.5281/zenodo.20301473, 8 tracks: 5 OFC + 3 DLPFC] detects SCFD1 in 8/8 populations, G2E3 in 4/4 glial vs 1/4 neuronal, and ARHGAP5 in 3/8.",
            ),
        ],
    },
    "C017": {
        "key_quantitative_anchor_replacements": [
            (
                "and PXD057586 PMID:39593143 opposite isogenic VCP GPNMB shifts).",
                "and PXD057586 PMID:39593143 opposite isogenic VCP GPNMB shifts; Phase 3 VALOR SOD1-ALS tofersen CSF proteomics [Guise 2026 PMID:41850233, NCT02623699] shows CSF GPNMB induction independent of CSF white blood cell count [4.62x TMT-MS3; 3.03x (2.30-3.99) Part C ELISA vs intrathecal vehicle placebo (no control ASO); baseline GPNMB-NfL Spearman r=0.65 with opposite group impacts and null within-arm delta], supporting reactive microglial/lysosomal response biology rather than an inhibition target [with SOD1-lowering vs phosphorothioate ASO lysosomal processing unresolved under vehicle placebo]).",
            ),
        ],
    },
    "C020": {
        "key_quantitative_anchor_replacements": [
            (
                "Figs. 2-4 SE mislabeled as 95% CI]",
                "Figs. 2-4 SE mislabeled as 95% CI]; Phase 3 VALOR SOD1-ALS tofersen CSF GPNMB induction [4.62x TMT-MS3, 3.03x Part C ELISA; PMID:41850233, NCT02623699] contrasts with flat CSF sGPNMB [0.92x, p=0.352] vs elevated plasma sGPNMB [2.31x] under oral AIT-101 in C9orf72-ALS [NCT05163886]",
            ),
        ],
    },
    "DN-03": {
        "key_quantitative_anchor_replacements": [
            (
                "pro-survival MN pSTAT3-Tyr705 signaling (PMID:17360477).",
                "pro-survival MN pSTAT3-Tyr705 signaling (PMID:17360477); in Phase 3 VALOR non-TDP-43 SOD1-ALS CSF [Guise 2026 PMID:41850233, NCT02623699], tofersen-treated CSF PTPRT drops across all 4 visits [-41.22% Day 29 to -47.04% Week 16; published family-wise error rate FWER=1.0, proteome-wide BH-FDR=0.0363, targeted FDR=0.0139, blood-CSF barrier correlation rho=-0.2531; ectodomain-shedding and barrier-drift ambiguity in non-TDP-43 SOD1-ALS].",
            ),
        ],
    },
    "DN-04": {
        "key_quantitative_anchor_replacements": [
            (
                "confirm cytosolic NMD clearance.",
                "confirm cytosolic NMD clearance; in cell-type-adjusted Mayo FTLD-TDP frontal cortex LeafCutter [Faura 2025 PMID:40478310], CELF5 is the sole [1 of 14] TDP-43 splicing target surviving at its exact locus as a cryptic splicing event [Type A |dPSI|=0.0751, adj. p=0.0351, clearing Faura's FDR<0.05 cryptic criterion below general |dPSI|>0.10 vs pooled 0.0305; healthy sorted-nuclei (FANS) Iso-Seq 10.5281/zenodo.20301473 detected in 1/4 neuronal and 0/4 glial populations].",
            ),
        ],
    },
    "DN-05": {
        "key_quantitative_anchor_replacements": [
            (
                "(all windows held provisional pending primary adult spinal RT-PCR).",
                "(all windows held provisional pending primary adult spinal RT-PCR); FTLD-TDP long-read and LeafCutter splicing analyses [Belchikov 2025 PMID:40913764; Faura 2025 PMID:40478310] separate the Intron-12 target [LeafCutter cluster clu_8229_- |dPSI|=0.2177, adj. p=1.56e-7, annotated 9-bp microexon vs Fig. S11 cryptic exon] from astrocyte Exons 17-18 skipping [79% to 30%, FDR=0.09, non-neuronal NeuN- RT-sqPCR p<0.001; qualitatively detected in 2 of 8 healthy FANS cortical tracks 10.5281/zenodo.20301473, absent in orbitofrontal cortex astrocytes].",
            ),
        ],
    },
    "DN-06": {
        "key_quantitative_anchor_replacements": [
            (
                "Herrero-Mendez & Bolanos 2009 PMID:19448625).",
                "Herrero-Mendez & Bolanos 2009 PMID:19448625); single-donor Oxford Nanopore (ONT) TDP-43 knockdown [Tanaka 2025 PMID:40670663] detects PFKP as the sole active internal cassette-exon target passing LeafCutter/SUPPA2 concordant splicing [2 rows] and 5 ONT transcripts [short-read gene -1.5241 log2FC, adj. p=1.30e-72; terminating cryptic-exon lead STMN2 (EALS-002) is reconstructed across 6/6 long-read tools in Table 1 / Fig. 4B], while Sheffield CSF redox data [Pham 2025 PMID:40624572] sustain the pentose phosphate pathway (PPP)/NADPH antioxidant safety check.",
            ),
        ],
    },
    "DN-07": {
        "unsolved_hurdles_structured": (
            "SECONDARY_CE_3458462_SHUNTING_CHECK;"
            "HIGH_NON_TDP_BASELINE_34PCT_AND_ASTROCYTE_BYSTANDER_COUNTER_SCREEN;"
            "CORTICAL_PROTEIN_LOSS_CONFIRMATION"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "and secondary CE chr2:3458462-3458515(+) co-occurs.",
                "and secondary CE chr2:3458462-3458515(+) co-occurs; Bolger 2026 long-read transcript BambuTx8770 [0.0 to 18.527 CPM, 10.64898/2026.01.09.698641] matches a qualitatively detected healthy orbitofrontal cortex astrocyte cassette exon at chr2:3457795-3458515(+) in unquantified sorted-nuclei (FANS) Iso-Seq [10.5281/zenodo.20301473], adding an explicit astrocyte bystander counter-screen hurdle in Tier 3.",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "and secondary CE chr2:3458462-3458515(+) shunting.",
                "secondary CE chr2:3458462-3458515(+) shunting, and a mandatory primary human astrocyte bystander splicing and Golgi/TRAPPIII counter-screen on chr2:3457795-3458515(+).",
            ),
        ],
    },
    "DN-10": {
        "key_quantitative_anchor_replacements": [
            (
                "PXD035026 full n=54 collapses [perm p=0.094; NPTX2-adj p=0.051], and Emory TMT [p=0.575], Dellar ALS vs healthy controls [p=0.130; ALS higher than FTD +0.2702 p=0.017], and Dergai SomaScan CSF [discovery adj. p=0.88, replication adj. p=0.47] are null.",
                "in US NEALS PXD035026 [PMID:37646115], a clean single-injection fixed-effects longitudinal slope [n=52, -0.125, BH-FDR=0.0451] attenuates in full n=54 permutation [p=0.094] and NPTX2-adjusted [p=0.051] testing, and Emory TMT [p=0.575], prior plate-adjusted Dellar PXD051859 pooled controls plus asymptomatic C9orf72 carriers [p=0.130; ALS higher than FTD +0.2702 p=0.017], and Dergai SomaScan CSF [discovery adj. p=0.88, replication adj. p=0.47] are null; across the UK AMBRoSIA/Oxford CSF network, DPP6 replicates in 1 of 3 UK cohorts [Sheffield Pham 2025 PMID:40624572 Visit 1 -0.3495 p=0.0421, with dropouts showing lower baseline DPP6 than completers at -0.5419; null in Oxford Dellar 2024 PMID:38087504 p=0.806 and PXD051859 mutation-negative controls n=39 p=0.689].",
            ),
        ],
    },
    "DN-11": {
        "key_quantitative_anchor_replacements": [
            (
                "and null Dergai SomaScan CSF discovery adj. p=0.94, replication adj. p=0.99].",
                "and null Dergai SomaScan CSF discovery adj. p=0.94, replication adj. p=0.99]; across the UK AMBRoSIA/Oxford CSF network, DPP10 is 0 of 3 across UK cohorts [Sheffield Pham 2025 PMID:40624572 Visit 1 p=0.122; Oxford Dellar 2024 PMID:38087504 p=0.213; PXD051859 mutation-negative controls p=0.903] and absent in NEALS PXD035026, placing DPP10 under a conditional stop-rule watch matching DPP6.",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "alongside Simoa/Ella immunoassay pNfH.",
                "alongside Simoa/Ella immunoassay pNfH under a conditional stop-rule watch matching DPP6 (demote from Candidate Biomarker if targeted PRM-MS fails to separate sporadic ALS from controls).",
            ),
        ],
    },
    "DN-12": {
        "key_quantitative_anchor_replacements": [
            (
                "positive trend vs healthy controls +0.1157 p=0.0861; flat in PXD035026 p=0.322, null in Dergai SomaScan CSF discovery adj. p=0.77, replication adj. p=0.19 with plasma muscle CFL2 +0.42 adj. p=6.42e-7, and inverted in 1-peptide Bellvitge -3.3455].",
                "positive trend vs prior pooled PXD051859 controls plus asymptomatic C9orf72 carriers +0.1157 p=0.0861; flat in PXD035026 p=0.322, null in Dergai SomaScan CSF discovery adj. p=0.77, replication adj. p=0.19 with plasma muscle CFL2 +0.42 adj. p=6.42e-7, and inverted in 1-peptide Bellvitge -3.3455]; across the UK AMBRoSIA/Oxford CSF network, unpooling PXD051859 mutation-negative controls [n=39] shifts CFL1 from 0 of 2 to 1 of 2 UK cohorts [beta=+0.1724, p=0.00860, BH-FDR=0.0358; null in Sheffield Pham 2025 PMID:40624572 p=0.733], whereas Oxford Dellar 2024 [PMID:38087504, paralog-ambiguous CFL1;CFL2, cytosolic lysis rho=+0.6854] and VALOR [PMID:41850233, +41.83%, BH-FDR=0.0949] track leukocyte/cytosolic lysis.",
            ),
        ],
    },
    "DN-17": {
        "key_quantitative_anchor_replacements": [
            (
                "(PMID:23928499; PMID:37034095; PMID:36840949).",
                "(PMID:23928499; PMID:37034095; PMID:36840949); raw Sheffield CSF redox reconstruction [Pham 2025 PMID:40624572] verifies Supplementary Table S2D=log2(IAM)-log2(NEM) [0 Visit 1 / 0 longitudinal and 3 more-reduced Visit 2 cysteine sites], flags delayed-thiol baseline oxidation [healthy-control GSSG/GSH=1.60], and collapses all three GSH-duration OLS fits on one 79-month survivor [Cook's D=3.381 to 6.673, leave-one-donor-out p=0.689, 0.905, and 0.408]; oxidation-invariant total GSH elevation [1.33-1.50x] argues against simple bulk CSF cysteine depletion while elevated GSSG [1.54-2.0x; reduced GSH p=0.941] remains confounded by ex vivo auto-oxidation pending immediate bedside-NEM trapping.",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "and 7T/3T MRS cortical/cervical GSH target-engagement proof at high-dose (>=50-70 mg/kg) dosing before efficacy testing.",
                "with immediate bedside-NEM thiol trapping plus 7T/3T MRS cortical/cervical GSH target-engagement proof at high-dose (>=50-70 mg/kg) dosing before efficacy testing.",
            ),
        ],
    },
}
