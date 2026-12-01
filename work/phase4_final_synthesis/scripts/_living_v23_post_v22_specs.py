"""Specifications for ExploreALS v2.3.0 Living-Evidence Target Intake EALS-056 (L04, DNAJC7) & Portfolio Cross-Links."""
from __future__ import annotations

RUN_P4_009_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-009",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/09_living_intake_v23_dnajc7_eval.py;"
        "work/phase4_final_synthesis/scripts/10_register_living_intake_v23.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_009_living_v23_dnajc7_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/datasets_manifest.csv"
    ),
    "datasets_used": "DS_AF_Q99615;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS001_COUNTS;DS001_META",
    "tools_and_skills_used": (
        "alphafold-database-fetch-and-analyze;gnomad-database;ensembl-database;"
        "clinical-trials-database;tooluniverse-gene-liability;carbon_als.mmcif_parser;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-11-30T21:15:00Z",
    "summary": (
        "Evaluated and registered single-gene DNAJC7 (EALS-056, ENSG00000168259, AF-Q99615-F1, 1,485-bp coding "
        "sequence for AAV chaperone augmentation) in Tier 3 Exploratory Discovery. Recorded four Living Research "
        "Log updates (UPD-2026-11-30-06 through UPD-2026-11-30-09) spanning NAMPT/NAD+/SARM1 3-PDB structural "
        "analysis, cryptic-interferon and JAK1/TYK2 trade-offs, multi-platform cis-pQTL Mendelian randomization "
        "and SCFD1 confounders, four-platform CSF barrier and peripheral Big-tau physics, 8-axis (10-gene) "
        "Mendelian delivery triage, pan-RBP/ferroptosis/retrotransposon/non-ASO modalities, and 20-trial "
        "cross-modality clinical benchmarks."
    ),
}

LIVING_CANDIDATE_L04: dict[str, str] = {
    "living_id": "L04",
    "origin_subcohort": "GENETICS_MENDELIAN_GWAS",
    "gene_or_drug": "DNAJC7",
    "candidate_type": "GENE_DRUG_AXIS",
    "primary_modality_specific": "Intrathecal_AAV_DNAJC7_1485bp_CDS_Chaperone_Augmentation_or_Hsp70_Relay_Stabilizer",
    "mechanism_summary": (
        "Hsp40/J-domain co-chaperone TPR2 (ENSG00000168259, MANE_Select ENST00000457167.9 [-], 14 exons, "
        "UniProt Q99615 494 aa / compact 1,485 bp CDS, AF-Q99615-F1 mean pLDDT=90.31, TPR1-3 + J-domain "
        "Glu425 pLDDT=92.12; gnomAD v4.1 MANE pLI=1.000 [0.99998], LOEUF=0.389, 16/62.52 LoF, mis_z=2.91; "
        "Open Targets / gnomAD v4.1.1 LOEUF=0.396, mis_z=3.353) mediating Hsp70/Hsp90 folding relay; "
        "heterozygous ALS PTV and E425K loss-of-function variants uncouple the Hsp70 chaperone cycle"
    ),
    "causal_vs_reactive_assessment": "MENDELIAN_LOF_CHAPERONE_RELAY_DEFICIT_SPORADIC_AUGMENTATION_UNPROVEN",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_GENETICS_AND_PATHOLOGY",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "SPORADIC_NON_CARRIER_TDP43_AUGMENTATION_SUFFICIENCY_UNPROVEN;"
        "JDOMAIN_STOICHIOMETRY_HSP70_ATPASE_BELL_CURVE_TOXICITY_WINDOW;"
        "ADULT_CNS_AAV_BIODISTRIBUTION_AND_DRG_IMMUNOGENICITY_FOR_1485BP_CDS;"
        "LIVING_HUMAN_CSF_OR_EV_TARGET_ENGAGEMENT_BIOMARKER_GAP"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "[MEASURED] Exome-wide significant ALS rare-variant loss-of-function genetic anchor across 17,919 ALS "
        "exome cases and 200,703 controls in Hop et al. 2026 (PMID:41917433: MOESM6 gene P=8.765e-8 < 2.89e-6; "
        "best bin ultra-rare moderate+high-impact 94 variants OR=2.87 [95% CI 2.008-4.068], P=2.221e-8; "
        "singletons moderate+high 62 variants OR=3.837 [2.253-6.481], P=1.622e-6; singletons high-impact "
        "13 variants OR=7.612 [2.496-24.891], P=4.584e-4; ultra-rare high-impact 16 variants OR=4.662 "
        "[1.852-11.905], P=1.288e-3; top domains TPR-like helical domain superfamily ENST00000457167 P=4.220e-6 "
        "and J-domain superfamily P=7.083e-5; original ALS exome discovery Farhan et al. 2019 PMID:31768050; "
        "Japanese frameshift carrier neuropathology in Nakayama et al. 2026 PMID:42362484, n=1 endemic Kii ALS "
        "p.Lys53Ter among 39 screened), with mechanistic NMR proof that ALS J-domain variant E425K uncouples "
        "DNAJC7 from Hsp70 ATPase activation while retaining TPR-domain TDP-43 holdase and Hsp70 EEVD binding "
        "(Elmaleh et al. 2026 PMID:41531269; AF-Q99615-F1 Glu425 pLDDT=92.12, global mean pLDDT=90.31, TPR1-3 "
        "mean pLDDT=96.74-97.42, J-domain mean pLDDT=84.15), strong human LoF constraint (gnomAD v4.1 MANE "
        "ENST00000457167 pLI=1.000 [0.99998], LOEUF=0.389, 16/62.52 LoF, mis_z=2.91; Open Targets / gnomAD "
        "v4.1.1 LOEUF=0.396, mis_z=3.353) with non-essential dividing-line profile (DepMap pan median=-0.0638, "
        "PNS median=-0.0131), top AAV packaging tractability among strong Mendelian LoF axes (compact 1,485 bp "
        "CDS / 494 aa cleanly fitting ssAAV+Synapsin+WPRE and marginally fitting scAAV ~2.2 kb, vs 3,777-3,861 bp "
        "for NEK1), downward sporadic ALS spatial Visium trends in Barretto et al. 2026 (GSE330224 motor cortex "
        "Layer 5 n=33 vs 8 diff=-0.1625, exact doubled-perm p=0.0200, Welch p=0.0677; lumbar ventral horn "
        "diff=-0.2446, exact doubled-perm p=0.0808, Welch p=0.1201), and zero active ALS clinical trials on "
        "ClinicalTrials.gov as of Nov 2026, "
        "YET bulk sporadic ALS CNS protein is unchanged (Spiteri 2025 all regions +0.0405, p=0.723, adj p=0.871; "
        "Guise 2024 single-MN Q99615 control vs. non-inclusion ALS motor neurons -0.1541, BH q=0.797, ALS-only "
        "Spearman rho=-0.0197, p=0.867), Nakayama et al. 2026 reported elevated DNAJC7 mRNA and protein in "
        "non-mutated ALS tissue compared with controls (PMID:42362484), NYGC bulk DESeq2 (motor cortex +0.015 "
        "FDR=0.448; lumbar +0.019 FDR=0.451) and Ruf 2026 TDP-43-low Exc_LINC00507 (+0.114, exact p=0.555) are "
        "null, ClinGen GCEP stood at Limited prior to Hop 2026, DNAJC7 is absent from Western 7k/Sun 3072/Yang "
        "1.3k cis-pQTL panels (untested due to panel absence, not falsified) with 0 small-molecule or antibody "
        "tractability flags and 0 experimental human PDBs, inhibition is strictly contraindicated by LoF polarity, "
        "chaperone augmentation does not directly prevent nuclear TDP-43 cryptic splicing, and supraphysiologic "
        "J-domain overexpression risks stoichiometry-dependent Hsp70 ATPase bell-curve toxicity and AAV DRG/CSF "
        "immunogenicity."
    ),
    "discriminating_next_test": (
        "(1) Execute a graded dose-response DNAJC7 cDNA / AAV-Synapsin rescue titration (0.5x, 1x, 2x, 5x "
        "endogenous stoichiometry) across both DNAJC7-PTV/E425K patient iPSC-MNs (testing partial competitive "
        "client binding in E425K vs pure haploinsufficiency in PTVs) and non-carrier sporadic TDP-43-stressed "
        "human iPSC-MNs measuring Hsp70/Hsp90 client folding, insoluble pTDP-43 clearance, neuronal survival, "
        "and the upper stoichiometry ceiling for J-domain Hsp70 ATPase bell-curve toxicity; "
        "(2) Benchmark intrathecal ssAAV vs scAAV 1,485-bp DNAJC7 cervical/BA4 transduction, DRG histopathology, "
        "and living-CSF / neuron-derived EV DNAJC7 protein or client-folding pharmacodynamic biomarkers ahead "
        "of carrier-first versus sporadic clinical stratification."
    ),
    "supporting_living_evidence_ids": "EV-LIV-007;EV-LIV-008",
    "analysis_run_id": "RUN-P4-009",
}

LIVING_V23_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-007",
        "carbon_id": "L04",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-009",
        "source_type": "GENETIC_STRUCTURAL_AND_GENE_LIABILITY_SYNTHESIS",
        "source_id_or_locator": (
            "DS_AF_Q99615;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
            "PMID:41917433;PMID:31768050;PMID:41531269;PMID:42362484"
        ),
        "cohort_and_stratum": (
            "Hop 2026 17,919 ALS exome cases (vs 200,703 controls) rare-variant burden + gnomAD v4.1 MANE "
            "ENST00000457167.9 + GENCODE v46 CDS + AlphaFold DB v6 AF-Q99615-F1"
        ),
        "assay_and_contrast": (
            "Exome-wide gene/domain rare-variant LoF burden (URV moderate+high & singletons high-impact), "
            "gnomAD v4.1 constraint, DepMap essentiality, and AF-Q99615-F1 domain pLDDT / 1,485-bp AAV payload verification"
        ),
        "effect_direction": "EXOME_WIDE_LOF_RISK_AUGMENTATION_ONLY_COMPACT_AAV_PAYLOAD",
        "effect_estimate": (
            "Hop 2026 gene P=8.765e-8 (exome-wide threshold 2.89e-6; URV mod+high 94 vars OR=2.87 [2.008-4.068], "
            "P=2.221e-8; singletons high 13 vars OR=7.612 [2.496-24.891], P=4.584e-4); gnomAD v4.1 MANE pLI=1.000 "
            "(0.99998), LOEUF=0.389 (16/62.52 LoF; OT/v4.1.1 0.396); DepMap pan=-0.0638; AF-Q99615-F1 494 aa / 1,485 bp CDS, E425 pLDDT=92.12"
        ),
        "p_value": "2.221e-8",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "17919",
        "epistemic_weight": "HIGH_GENETIC_STRUCTURAL",
        "notes": (
            "Hop et al. 2026 (PMID:41917433) across 17,919 ALS exome cases and 200,703 controls establishes DNAJC7 "
            "(ENSG00000168259.17, chr17:41976421-42021376(-), MANE Select ENST00000457167.9, 14 exons, 1,485 bp CDS "
            "with stop) as exome-wide significant (MOESM6 raw gene omnibus P=8.765e-8 < 2.89e-6 threshold; URV "
            "moderate+high-impact 94 variants OR=2.87 [2.008-4.068], P=2.221e-8; singletons high-impact 13 variants "
            "OR=7.612 [2.496-24.891], P=4.584e-4; top domains TPR-like helical domain superfamily P=4.220e-6 and "
            "J-domain superfamily P=7.083e-5; Farhan 2019 PMID:31768050; Nakayama 2026 PMID:42362484 n=1 endemic "
            "Kii ALS p.Lys53Ter carrier vs elevated DNAJC7 mRNA/protein in non-mutated ALS; ClinGen GCEP Limited pre-Hop 2026). "
            "Elmaleh et al. 2026 (PMID:41531269) NMR proved E425K uncouples J-domain Hsp70 activation while retaining "
            "TPR TDP-43 holdase and Hsp70 EEVD binding; AF-Q99615-F1 (DS_AF_Q99615) resolves Glu425 at pLDDT=92.12 "
            "(global mean 90.31, TPR1 97.36, TPR2 96.74, TPR3 97.42, J-domain 84.15; 0 experimental human PDBs on RCSB). "
            "Compact 1,485 bp CDS fits ssAAV+Synapsin+WPRE and marginally fits scAAV (~2.2 kb, vs NEK1 3,777-3,861 bp)."
        ),
    },
    {
        "evidence_id": "EV-LIV-008",
        "carbon_id": "L04",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-009",
        "source_type": "MULTI_COHORT_SPATIAL_AND_PROTEOMIC_CONCORDANCE",
        "source_id_or_locator": "DS001_COUNTS;DS001_META;GSE330224;PMID:41028049;PMID:38183652;PMID:41803120",
        "cohort_and_stratum": (
            "Barretto 2026 Visium MTC Layer 5 (n=33 ALS vs 8 Ctrl) & LSC Ventral Horn (n=24 vs 8) + "
            "Spiteri 2025 4-region TMTpro + Guise 2024 single-MN + Ruf 2026 Exc_LINC00507 + NYGC bulk DESeq2"
        ),
        "assay_and_contrast": (
            "Sporadic ALS CNS spatial RNA (DESeq2 non-MT exact doubled-permutation) vs bulk/single-MN proteomics, "
            "sorted TDP-43-low nuclei, and cis-pQTL panel coverage check"
        ),
        "effect_direction": "NOMINAL_SPATIAL_DOWNWARD_TREND_WITH_NULL_BULK_PROTEOMICS",
        "effect_estimate": (
            "Barretto MTC_L5 diff=-0.1625 (exact perm2 p=0.0200, Welch p=0.0677; LSC_VH -0.2446 p_perm2=0.0808); "
            "Spiteri 4-region protein +0.0405 (p=0.723, adj p=0.871); Guise Q99615 control vs non-inclusion -0.1541 "
            "(BH q=0.797); NYGC bulk DESeq2 MCX +0.015 (FDR=0.448) & LSC +0.019 (FDR=0.451); cis-pQTL panel absent"
        ),
        "p_value": "0.0200",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "41",
        "epistemic_weight": "MODERATE",
        "notes": (
            "Sporadic non-carrier ALS CNS omics show a nominal downward spatial trend in Barretto et al. 2026 "
            "DESeq2 non-MT Visium (GSE330224 MTC Layer 5 n=33 vs 8 diff=-0.1625, exact doubled-permutation "
            "p=0.0200, Welch p=0.0677; LSC Ventral Horn n=24 vs 8 diff=-0.2446, exact doubled-permutation "
            "p=0.0808, Welch p=0.1201; nominal only, not transcriptome-wide FDR-significant), while bulk sporadic "
            "CNS protein is unchanged in Spiteri 2025 (PMID:41028049 all +0.0405 p=0.723 adj p=0.871; Mcx +0.0865 "
            "adj p=0.700; cervical -0.0393 adj p=0.984) and Guise 2024 single-MN proteomics (PMID:38183652 Q99615 "
            "control vs non-inclusion ALS motor neurons -0.1541, BH q=0.797, ALS-only Spearman rho=-0.0197 p=0.867). "
            "NYGC bulk DESeq2 (MCX +0.015 FDR=0.448; LSC +0.019 FDR=0.451) and Ruf 2026 TDP-43-low Exc_LINC00507 "
            "(+0.114, exact p=0.555, PMID:41803120) are null, Nakayama 2026 (PMID:42362484) reported elevated DNAJC7 "
            "in non-mutated ALS tissue, and DNAJC7 is absent from Western 7k / Sun 3072 / Yang 1.3k cis-pQTL panels "
            "(untested due to panel absence, keeping non-carrier sporadic augmentation sufficiency unproven)."
        ),
    },
]

LIVING_V23_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-007",
        "analysis_run_id": "RUN-P4-009",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "human_exome_case_and_3d_structure",
        "n_statistical_units": "17919",
        "n_unique_donors_or_participants": "17919",
        "exact_contrast": (
            "Hop 2026 17,919 ALS exome cases (vs 200,703 controls) URV moderate+high-impact rare-variant burden "
            "& MOESM6 gene omnibus P + staged DS_GNOMAD_V41_CONSTRAINT MANE ENST00000457167, DS_GENCODE_V46_COMP_GTF "
            "1,485-bp CDS, & DS_AF_Q99615 domain pLDDT verification"
        ),
        "model_formula_or_test": (
            "Published rare-variant collapsing burden test (Hop 2026 PMID:41917433 URV moderate+high bin & MOESM6 "
            "gene omnibus vs 2.89e-6 threshold) + deterministic GENCODE v46 CDS, gnomAD v4.1 constraint, and mmCIF CA-pLDDT extraction (RUN-P4-009)"
        ),
        "effect_metric": "rare_variant_OR_and_AF_pLDDT",
        "effect_estimate": (
            "Hop 2026 URV mod+high OR=2.87 (95% CI 2.008-4.068, P=2.221e-8; raw MOESM6 gene omnibus P=8.765e-8 < 2.89e-6 "
            "threshold; singletons high OR=7.612, P=4.584e-4); gnomAD v4.1 LOEUF=0.389 (pLI=0.99998; OT/v4.1.1 0.396); AF-Q99615-F1 E425 pLDDT=92.12 (1,485 bp CDS)"
        ),
        "se_or_ci95": "95% CI [2.008, 4.068]",
        "unadjusted_or_primary_nominal_p": "2.221e-8",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "Hop 2026 exome-wide gene-burden Bonferroni threshold (P < 2.89e-6 across ~17,300 genes; raw gene omnibus P=8.765e-8 reported in estimate/notes)",
        "missingness_or_exclusion_rule": (
            "MANE Select ENST00000457167.9 verified 1-based closed against DS_GENCODE_V46_COMP_GTF and 494-aa "
            "AF-Q99615-F1 CA trace; RefSeq NM_003315.4 companion identical in gnomAD v4.1; 17,919 reflects ALS exome cases (vs 200,703 controls)"
        ),
        "overlap_group_id": "NONE_INDEPENDENT_OR_EXTERNAL",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_009_living_v23_dnajc7_eval.json",
    },
    {
        "evidence_id": "EV-LIV-008",
        "analysis_run_id": "RUN-P4-009",
        "inference_class": "PRIMARY_FREQUENTIST_RECOMPUTE",
        "statistical_unit": "unique_human_donor",
        "n_statistical_units": "41",
        "n_unique_donors_or_participants": "41",
        "exact_contrast": (
            "Barretto 2026 GSE330224 DESeq2 non-MT Visium motor cortex Layer 5 (33 ALS vs 8 Ctrl) DNAJC7 donor "
            "contrast (corroborated by LSC ventral horn 24 vs 8, Spiteri 2025 4-region TMTpro, Guise 2024 single-MN, "
            "Ruf 2026 Exc_LINC00507, and NYGC bulk DESeq2 null checks in RUN-P4-009 JSON)"
        ),
        "model_formula_or_test": (
            "Exact symmetric doubled permutation (primary on unbalanced small-N) + Welch t-test on Barretto 2026 "
            "GSE330224 DESeq2 non-MT donor pseudobulk (n=41: 33 ALS vs 8 Ctrl)"
        ),
        "effect_metric": "donor_mean_log2_diff",
        "effect_estimate": (
            "Barretto MTC_L5 -0.1625 (exact perm2 p=0.0200, Welch p=0.0677; LSC_VH -0.2446, p_perm2=0.0808); "
            "corroborating null Spiteri 4-region protein +0.0405 (p=0.723, adj p=0.871) & Guise Q99615 -0.1541 (BH q=0.797)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "0.0200",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "Nominal exact doubled-permutation test on Barretto 2026 motor cortex Layer 5 (n=41; corroborating proteome BH-FDR reported separately in notes)",
        "missingness_or_exclusion_rule": (
            "Barretto Table S5 25 failed MTC arrays excluded prior to DESeq2 non-MT normalization; corroborating "
            "Guise 2024 anchored strictly to verified UniProt Q99615 tables"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_009_living_v23_dnajc7_eval.json",
    },
]

# Targeted v2.3.0 portfolio cell enrichments (zero rank/tier changes on existing 55 hypotheses)
V23_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C009": {
        "key_quantitative_anchor_replacements": [
            (
                "and ~8-9% blood NfL increases observed with the named selective eIF2B activators ABBV-CLS-7262 (Dose 1 p=0.0253; Dose 2 p=0.1364, NCT05740813) and DNL343 (p=0.03, NCT05842941) at their tested regimens",
                "and HEALEY eIF2B failures with Fosigotifator (ABBV-CLS-7262, NCT05740813: 120 mg DRR=1.06, independent regimen-only NfL +0.107 p=0.01 vs 240 mg null p=0.1364) and DNL343 (NCT05842941, PMID:42771346: DRR=1.05; shared-placebo p=0.03 collapses to null regimen-only NfL +0.058, p=0.15 once 90.6% shared-placebo overlap is removed)",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor": (
            "[MEASURED] Human iMGLs (261 initial lines from 254 donors -> published post-QC cohorts n=189 untreated, "
            "n=188 IFN-gamma & n=188 LPS eQTL donors [inferred nominal SCFD1 fit n=186/185/185]) show sole chr14q12 "
            "formal SCFD1 colocalization PP.H4=0.8764-0.8899 (same rs229143-A allele beta=-0.2955 untreated, -0.2164 "
            "IFN-gamma, -0.3107 LPS vs Answer ALS MN eQTL-GWAS overlap +0.0476 [Tsitkov 2026 preprint Table S8 "
            "Bonferroni adj p=1.93e-32, motif-suggested ISL1 footprint]; shared rs229194-A/rs229195-A "
            "-0.2920/-0.2237/-0.3061; targeted 251-gene NeuroKO FDR=0.9284 null, PMID:43045849, EV-P4-007); "
            "multi-cohort SCFD1 confounder audit refutes solubility sequestration in Feneberg 2025 (CTX soluble "
            "-0.3212 & insoluble -0.3315; SPC soluble -0.369 & insoluble depletion), flags Spiteri 2025 Subject 6 "
            "PMI=655h extreme statistical leverage (0.9921 vs 2p/n=0.667) and rank-deficient Diagnosis+Onset (6/7), "
            "confirms matched-bank PMI/age/sex-adjusted Munich BA6 SCFD1 is a non-significant positive trend (n=79, "
            "beta=+0.1095, p=0.0862; within primary brain bank +0.1737; PD&MS bank has 18 Controls / 0 ALS, chi2 "
            "p=1.50e-5), notes Guise single-MN depletion (control vs non-inclusion -2.0272, n=3 vs 2 exploratory) "
            "and SCFD1 present on Western/Sun panels without qualifying cis-pQTLs, while GSE330224 DESeq2 non-MT "
            "MTC Layer 5 is null (+0.015, p=0.729); G2E3 (AF-Q7L622-F1 only; active PHD2/3 RINGs PMID:18511420) "
            "remains excluded from 3-plex on Alu 0-mm/ELOC off-targets."
        ),
    },
    "C019": {
        "key_quantitative_anchor": (
            "[MEASURED] EALS-019 unbundles two distinct JAK/TYK2 arms: (1) Arm A (Oral Baricitinib 2-4 mg QD, "
            "CHEMBL2105759) is formally retired/dropped due to human CNS PK and thrombotic safety limits (NADALS "
            "NCT05189106 4 mg QD ALS CSF 3.804 nM at 2 h yields 15.03% IL-6 / 16.32% IL-2 / 7.27-10.62% IFN-alpha "
            "unbound whole-blood JAK1 occupancy vs 89.99% Cmax / 77.01% Cavg / 53.76% Cmin peripheral TPO-JAK2 "
            "occupancy under FDA thrombosis Boxed Warning; 1 PE SAE, 1 Hypersensitivity SAE, 1 DVT AE, 4/9 non-completion, "
            "flat CSF NfL/CCL2, null Dellar CSF CXCL10 p=0.643, null Ruf neuronal ISGs); "
            "(2) Arm B (Brain-penetrant JAK2-sparing JAK1-only vs dual TYK2/JAK1; BHV-8000 PD-only NCT06976268, 0 ALS "
            "trials as of Nov 2026) remains parked in Tier 4 with no single class winner: 6-receptor profiling shows "
            "Sakai 2026 (PMID:42834122) neuronal TBK1->IFN-beta->IFNAR->PSMB8 monomeric TDP-43 clearance is hit by "
            "both JAK1-selective and TYK2-JH2 inhibitors, Wass 2026 whole-blood JAK1/JAK2 selectivity is 1.0x for "
            "Upadacitinib vs 10.3x Povorcitinib / 16.3x Abrocitinib (JAK1 hits IL-2R/Treg at 8-10 nM, IL-10R, gp130), "
            "Hobson 2026 meningeal 8 vs 4 CD45+ DE yields 0/10 FDR hits with GZMB depleted (-1.361 p=0.016 in CD3+ "
            "T cells) and null rarefied TCR clonality vs Ctrl (p=0.234), and Michaelis 2025 IL-10 survival "
            "(ENCALS-predicted survival, MWU p=0.038, exact perm p=0.273) adds protective IL-10R caution alongside "
            "failed RIPK1 HIMALAYA (NCT05237284, PMID:42716044, N=305, ALSFRS-R -0.414 p=0.529, NfL ratio 0.961 p=0.236)."
        ),
    },
    "C007": {
        "key_quantitative_anchor": (
            "[MEASURED] Edinburgh donor-collapsed non-C9 endothelial +3.11 log2CPM (p=0.00698, n=28: 21 non-C9 vs 7 Ctrl, "
            "XIST/UTY-verified PMID:42551425; vs null Pineda BA4 vascular +0.075 log2CPM, p=0.918, n=31 PMID:38521060, "
            "Omar BA10 Capillary +1.071 p=0.194, and Barretto lumbar Endothelial -0.999 p=0.494) + Zhang 55-um MN-niche "
            "Visium spots +3.76 (spot-level MAST BH=1.85e-9 across n=14/18 sections, exploratory); multi-platform "
            "cis-pQTL Wald MR shows 4-table, 2-platform, 2-tissue concordant nominal negative (protective) fluid IL1RL1 "
            "polarity (Western CSF -0.023 p=0.026, Sun Plasma -0.040 p=0.017, Yang CSF -0.079 p=0.027, Yang Plasma -0.219 "
            "p=0.025; sub-FDR 0.27-0.49; spinal eQTL PP.H4=0.060), flagging an isoform sST2-vs-ST2L sign-inversion hazard "
            "requiring isoform-specific CNS colocalization and tri-culture directionality; Zone 1 PAS #1 "
            "chr2:102346045-102346062(+) (mRNA/50bp-SS 0/0; Caution on 25bp-SS 2mm=1) spares Zone 2 Exon-8 5'SS; "
            "PDB 4KC3 10-Cys/5-SS leaves Cys327 in 324-SKECF-328 unpaired (+ SLC3A2 -SKEDF 4/5 match), demoting "
            "intact-FcRn sweeping mAb to backup; GTEx Lung 140.1 TPM & pan-ST2 astegolimab (ARNASA p=0.068 PMID:42150581) excluded."
        ),
    },
    "S09": {
        "key_quantitative_anchor": (
            "[MEASURED] Selected May 2025 for Phase 2/3 HEALEY ALS Platform Trial following mixed N=42 C9orf72 ALS/FTD "
            "NCT04993755 (randomized 24-wk ALSFRS-R -7.2 vs -6.7 NS alongside slower SVC decline & CSF IL-6/NfL signals) "
            "& PSP NCT04993768; cortical ALS-TE=13.40% (41/306 all motor-ALS; 13.53%=41/303 non-discordant; 11.52%=22/191 "
            "C9-neg ALS+ALS/FTD; spinal ALS-TE not estimable under O'Neill 2-class spinal classifier, N=331). Re-analysis "
            "of GSE272624 NYGC motor cortex (n=123 ALS donors) confirms tightly correlated L1HS and HERVK_int (r=0.8315, "
            "p=1.10e-32; motor ALS-TE vs ALS-Ox L1HS +0.709, HML-2 +0.392) with continuous unimodal distributions "
            "(Hartigan dip raw p=0.990 and technical-residualized p=0.619 for L1HS; raw p=0.710 and residualized p=0.930 "
            "for HERVK_int), alongside Chang & Dubnau 2026 (10.64898/2026.11.16.767080 [preprint], non-RT HERV-K "
            "RNA->PETANS toxicity) and Ann Neurol Nov 2026 non-randomized HML-2 cART trial (PMID:43104703); gates MN vs "
            "glial TPN-101-TP phosphorylation & ALS-validated ORF1p/L1HS enrichment."
        ),
    },
}
