"""Specifications for ExploreALS v2.5.0 Living-Evidence Target Intake EALS-057 (L05, CFAP410) & Targeted Portfolio Precision Refinements."""
from __future__ import annotations

RUN_P4_011_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-011",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/11_living_intake_v25_cfap410_eval.py;"
        "work/phase4_final_synthesis/scripts/12_register_living_intake_v25.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_011_living_v25_cfap410_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/datasets_manifest.csv;registries/cohort_overlap_map.csv;registries/clinical_trials_ledger.csv"
    ),
    "datasets_used": "DS_PDB_CFAP410;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS001_COUNTS;DS001_META;DS001_ONEILL",
    "tools_and_skills_used": (
        "alphafold-database-fetch-and-analyze;pdb-database;gnomad-database;gtex-database;"
        "clinical-trials-database;opentargets-database;carbon_als.mmcif_parser;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-03T11:30:00Z",
    "summary": (
        "Evaluated and registered single-gene CFAP410 (EALS-057, ENSG00000160226, PDB 8AXR + AF-O43822-F1, "
        "768-bp coding sequence for ssAAV ciliary and DNA-damage-response restoration) in Tier 3 Exploratory "
        "Discovery (#27/57, without altering existing ranks or verdicts). "
        "Expanded cohort_overlap_map.csv from 8 to 14 verified donor-overlap clusters, compiled a synchronized "
        "192-trial ClinicalTrials.gov v2 ledger (clinical_trials_ledger.csv), and recorded 12 focused Living "
        "Research Log entries (UPD-2026-12-03-01 through UPD-2026-12-03-12) across biofluid deconvolution, "
        "trial-design statistics, cis-regulatory off-target screens, AAV packaging, structural pharmacology, "
        "drug-interaction boundaries, negative safety benchmarks, and cell-of-origin controls."
    ),
}

LIVING_CANDIDATE_L05: dict[str, str] = {
    "living_id": "L05",
    "origin_subcohort": "GENETICS_MENDELIAN_GWAS",
    "gene_or_drug": "CFAP410",
    "candidate_type": "GENE_DRUG_AXIS",
    "primary_modality_specific": "Intrathecal_ssAAV_CFAP410_768bp_CDS_Ciliary_DDR_Restoration_or_NEK1_Complex_Stabilizer",
    "mechanism_summary": (
        "Basal-body ciliary and DNA-damage-response adaptor CFAP410 (C21ORF2; ENSG00000160226.16, "
        "chr21:44328944-44339402(-), MANE Select ENST00000339818.9, 7 exons, 256 aa, compact 768-bp coding "
        "sequence [771 bp with stop]) that partners with NEK1 in primary cilia and double-strand break repair. "
        "ALS risk anchors in replicated GWAS rs75087725 (p.V58L) and concordant ultra-rare pLoF burden "
        "(PDB 8AXR 1.50 \u00c5 C-terminal tetrameric helical bundle, UniProt aa 213-245 construct, 60 modeled residues across "
        "chains A/B [UniProt aa 215-245; PDB author 214-244; chain A 215-245, chain B 215-243], PMID:39255848; "
        "AF-O43822-F1 Val58 pLDDT=94.00; gnomAD v4.1 MANE pLI=1.80e-6, LOEUF=1.453, gnomAD v4.1.1 LOEUF=1.449)."
    ),
    "causal_vs_reactive_assessment": "MENDELIAN_GWAS_AND_URV_PLOF_CILIARY_DDR_DEFICIT_STOICHIOMETRY_OPEN",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_GENETICS_AND_PATHOLOGY",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "3",
    "unsolved_hurdles_structured": (
        "AUTOSOMAL_RECESSIVE_CILIOPATHY_AND_RETINAL_DOSAGE_CEILING;"
        "V58L_FBXO3_STABILIZATION_AND_NEK1_STOICHIOMETRY_AAV_TITRATION;"
        "SINGLE_MN_PROTEIN_VERIFICATION_BEYOND_BULK_NYGC_ATTRITION"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "[MEASURED] CFAP410 (C21ORF2) combines genome-wide significant European ALS GWAS risk at rs75087725 "
        "(p.V58L, beta=+0.4179, SE=0.0627, P=2.65e-11, N_eff=69,810, GCST90027164, PMID:34873335) with "
        "independent Hop et al. 2026 ultra-rare high-impact pLoF burden (7 variants, OR=7.17 [95% CI "
        "2.18-24.14], P=0.00169; Suppl. Data 6 gene P=0.00334; leucine-rich repeat domain P=0.00476, "
        "PMID:41917433) and 3-region NYGC bulk CNS RNA downregulation (cervical cord n=238, -0.428 log2(DESeq2 norm + 1), "
        "p=6.66e-5; lumbar cord n=223, -0.459, p=1.03e-5; motor cortex n=206, -0.348, p=0.00766). "
        "Its compact 768-bp coding sequence (771 bp with stop, 256 aa; GTEx v10 BA9 20.46, cortex 20.48, "
        "cervical cord 16.16 TPM) fits 4.0-4.4 kb CpG-free ssAAV cassettes (vs 3,777-3,861 bp for partner "
        "NEK1), backed by heterozygous LoF tolerance (gnomAD v4.1 pLI=1.80e-6, LOEUF=1.453; gnomAD v4.1.1 LOEUF=1.449; "
        "DepMap pan-cancer median=-0.0926 across 1,258 lines, 0.16% <-1.0), crystal structure PDB 8AXR (1.50 \u00c5, "
        "UniProt aa 213-245 construct, 60 modeled residues across chains A/B [UniProt aa 215-245; PDB author 214-244], "
        "Stadler 2024 PMID:39255848), AlphaFold AF-O43822-F1 (Val58 pLDDT=94.00, global 77.62), and human iPSC motor-neuron "
        "NEK1/DNA-damage-repair/cilia rescue (Zelina 2024 PMID:39227882; De Decker 2025 PMID:39703094; "
        "complemented by mouse ESC-derived neuron Cfap410 V20M/R73P Nek1-binding and DDR vulnerability without "
        "cilia-frequency loss in Ferguson 2025 PMID:40933646; 0 clinical ALS trials as of Dec 2026). "
        "Three mandatory biological hurdles bar premature advancement: (1) biallelic CFAP410 variants cause "
        "autosomal-recessive Mendelian ciliopathies including cone-rod retinal dystrophy (Sangermano 2024 "
        "PMID:39516462), axial spondylometaphyseal dysplasia, and Jeune thoracic dystrophy; (2) variant p.V58L "
        "displays hybrid loss-of-function versus SCF-FBXO3-resistant NEK1-hyperphosphorylated stabilization risk "
        "(Watanabe 2020 PMID:32891887), requiring an AAV-overexpression titration counter-screen; and (3) bulk "
        "NYGC downregulation may partly reflect neuronal attrition while acute Ryan 2025 (PMID:40970386) TDP-43 "
        "CRISPRi is null (p=0.18-0.82), leaving single-motor-neuron protein stoichiometry and sporadic rescue unproven."
    ),
    "discriminating_next_test": (
        "(1) Execute a graded ssAAV-CFAP410 dose-response titration (0.5x, 1x, 2x, 5x endogenous stoichiometry) "
        "across p.V58L, pLoF-carrier, and sporadic TDP-43-stressed human iPSC motor neurons co-measuring primary "
        "cilia length, gamma-H2AX DNA-damage repair, NEK1 protein levels, and FBXO3-dependent turnover (testing "
        "the Watanabe 2020 PMID:32891887 hyper-stabilization risk); "
        "(2) Verify single-motor-neuron CFAP410 protein abundance in sporadic ALS versus control spinal cord "
        "and define intrathecal CpG-free ssAAV retinal/DRG safety margins before preclinical lead nomination."
    ),
    "supporting_living_evidence_ids": "EV-LIV-009;EV-LIV-010",
    "analysis_run_id": "RUN-P4-011",
}

LIVING_V25_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-009",
        "carbon_id": "L05",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-011",
        "source_type": "GENETIC_STRUCTURAL_AND_GENE_LIABILITY_SYNTHESIS",
        "source_id_or_locator": (
            "DS_PDB_CFAP410;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
            "PMID:34873335;PMID:41917433;PMID:39255848;PMID:39516462"
        ),
        "cohort_and_stratum": (
            "van Rheenen 2021 EUR ALS GWAS (N_eff=69,810, GCST90027164) + Hop 2026 17,919 ALS exomes + "
            "GENCODE v46 MANE ENST00000339818.9 + gnomAD v4.1/v4.1.1 + PDB 8AXR & AF-O43822-F1"
        ),
        "assay_and_contrast": (
            "GWAS rs75087725 (p.V58L) + concordant ultra-rare variant (URV) high-impact pLoF burden, "
            "GENCODE v46 768-bp CDS, gnomAD/DepMap safety, and 1.50 \u00c5 PDB 8AXR + AF-O43822-F1 structural verification"
        ),
        "effect_direction": "REPLICATED_GWAS_AND_URV_PLOF_RISK_COMPACT_SSAAV_PAYLOAD",
        "effect_estimate": (
            "GWAS rs75087725 beta=+0.4179 (SE=0.0627, P=2.65e-11); Hop 2026 URV high-impact pLoF OR=7.17 "
            "(95% CI 2.18-24.14, P=0.00169; Suppl. Data 6 gene P=0.00334); gnomAD v4.1 pLI=1.80e-6, LOEUF=1.453 "
            "(gnomAD v4.1.1 1.449); PDB 8AXR 1.50 \u00c5 (UniProt aa 213-245 construct, 60 modeled residues across "
            "chains A/B; UniProt 215-245 / PDB author 214-244) + AF-O43822-F1 Val58 pLDDT=94.00 (768-bp CDS)"
        ),
        "p_value": "2.65e-11",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "69810",
        "epistemic_weight": "HIGH_GENETIC_STRUCTURAL",
        "notes": (
            "van Rheenen et al. 2021 (PMID:34873335, GCST90027164, N_eff=69,810) identifies rs75087725 "
            "(CFAP410 p.V58L, effect allele frequency EAF=0.0122, beta=+0.4179, SE=0.0627, P=2.65e-11), corroborated "
            "in Hop et al. 2026 (PMID:41917433: 17,919 ALS exomes vs 200,703 controls; concordant ultra-rare variant "
            "[URV] high-impact pLoF 7 variants OR=7.17 [2.18-24.14], P=0.00169; Suppl. Data 6 P=0.00334; leucine-rich "
            "repeat domain P=0.00476). GENCODE v46 verifies ENSG00000160226.16 (chr21:44328944-44339402(-), "
            "ENST00000339818.9, 7 exons, 768-bp CDS without stop / 771 bp with stop, 256 aa). PDB 8AXR (1.50 \u00c5, "
            "Stadler 2024 PMID:39255848) resolves the C-terminal basal-body tetrameric helical bundle (UniProt aa 213-245 "
            "construct, 60 modeled residues across chains A/B; UniProt 215-245 / PDB author 214-244) and AF-O43822-F1 resolves Val58 at "
            "pLDDT=94.00 (global 77.62). Biallelic CFAP410 variants cause autosomal-recessive retinal ciliopathy "
            "(Sangermano 2024 PMID:39516462), axial spondylometaphyseal dysplasia (SMDAX), and Jeune thoracic dystrophy."
        ),
    },
    {
        "evidence_id": "EV-LIV-010",
        "carbon_id": "L05",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-011",
        "source_type": "MULTI_COHORT_CNS_PATHOLOGY_AND_SCREEN_CONCORDANCE",
        "source_id_or_locator": (
            "DS001_COUNTS;DS001_META;PMID:32891887;PMID:39227882;PMID:39703094;PMID:40933646;PMID:40970386"
        ),
        "cohort_and_stratum": (
            "NYGC postmortem lumbar spinal cord (n=223: 180 ALS vs 43 controls), cervical spinal cord (n=238: 197 vs 41), "
            "and motor cortex (n=206: 176 vs 30) bulk RNA-seq + Ryan 2025 TDP-43 CRISPRi + human iPSC-MN and mESC studies"
        ),
        "assay_and_contrast": (
            "3-region NYGC CNS ALS vs control differential expression, Ryan 2025 nuclear-TDP-43 CRISPRi robust rank "
            "aggregation (RRA), and primary-literature p.V58L LoF vs SCF-FBXO3 stabilization polarity review"
        ),
        "effect_direction": "THREE_REGION_NYGC_DOWNREGULATION_WITH_V58L_STOICHIOMETRY_OPEN",
        "effect_estimate": (
            "NYGC lumbar cord n=223 -0.459 log2(DESeq2 norm + 1) (p=1.03e-5), cervical cord n=238 -0.428 (p=6.66e-5), "
            "motor cortex n=206 -0.348 (p=0.00766); Ryan 2025 TDP-43 CRISPRi null (RRA p=0.18-0.82); "
            "GTEx v10 BA9 20.46 / cervical cord C1 16.16 TPM"
        ),
        "p_value": "1.03e-5",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "223",
        "epistemic_weight": "MODERATE",
        "notes": (
            "NYGC postmortem bulk RNA-seq shows consistent 3-region CFAP410 downregulation across lumbar spinal cord "
            "(n=223 [180 ALS vs 43 controls], -0.459 log2(DESeq2 norm + 1), Welch p=1.03e-5), cervical spinal cord (n=238 [197 vs 41], "
            "-0.428, p=6.66e-5), and motor cortex (n=206 [176 vs 30], -0.348, p=0.00766), requiring single-motor-neuron "
            "protein confirmation against bulk neuronal attrition. Acute nuclear-TDP-43 CRISPRi in Ryan 2025 "
            "(PMID:40970386) is null (robust rank aggregation p=0.18-0.82 across both assays). Human iPSC motor-neuron "
            "models link C21ORF2/CFAP410 variants to DDR, mitochondrial metabolism, excitability, NEK1, primary "
            "cilia, SHH/CRABP1, and NMJ deficits with C21ORF2 overexpression rescue (Zelina 2024 PMID:39227882; "
            "De Decker 2025 PMID:39703094); mouse ESC-derived neuron knock-in of Cfap410 V20M/R73P independently "
            "impaired Nek1 interaction and increased genotoxic DDR vulnerability while showing unchanged primary-cilia "
            "frequency (Ferguson 2025 PMID:40933646). Conversely, Watanabe 2020 (PMID:32891887) showed p.V58L "
            "resists SCF-FBXO3 degradation via NEK1-mediated hyperphosphorylation, requiring graded AAV stoichiometry counter-screening."
        ),
    },
]

LIVING_V25_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-009",
        "analysis_run_id": "RUN-P4-011",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "human_gwas_exome_and_3d_structure",
        "n_statistical_units": "69810",
        "n_unique_donors_or_participants": "69810",
        "exact_contrast": (
            "van Rheenen 2021 EUR ALS GWAS rs75087725 (p.V58L, N_eff=69,810, GCST90027164) & Hop 2026 "
            "17,919-case ultra-rare variant (URV) high-impact pLoF burden + staged DS_GENCODE_V46_COMP_GTF 768-bp CDS, "
            "DS_GNOMAD_V41_CONSTRAINT, and DS_PDB_CFAP410 (8AXR + AF-O43822-F1) verification"
        ),
        "model_formula_or_test": (
            "Published EUR ALS GWAS summary association (PMID:34873335) & rare-variant collapsing burden "
            "(PMID:41917433) + deterministic GENCODE v46 CDS, gnomAD v4.1 constraint, and mmCIF parsing"
        ),
        "effect_metric": "gwas_beta_plof_OR_and_AF_pLDDT",
        "effect_estimate": (
            "GWAS rs75087725 beta=+0.4179 (P=2.65e-11); Hop 2026 URV high-impact pLoF OR=7.17 (95% CI "
            "2.18-24.14, P=0.00169; Suppl. Data 6 P=0.00334); gnomAD v4.1 LOEUF=1.453 (gnomAD v4.1.1 1.449); "
            "PDB 8AXR 1.50 \u00c5 (UniProt aa 213-245 construct, 60 modeled residues across chains A/B; UniProt "
            "215-245 / PDB author 214-244) + AF-O43822-F1 Val58 pLDDT=94.00 (768-bp CDS)"
        ),
        "se_or_ci95": "SE=0.0627 (GWAS); 95% CI [2.18, 24.14] (URV pLoF)",
        "unadjusted_or_primary_nominal_p": "2.65e-11",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "Genome-wide ALS GWAS threshold (P < 5e-8; concordant exome URV pLoF P=0.00169)",
        "missingness_or_exclusion_rule": (
            "MANE Select ENST00000339818.9 verified 1-based closed against DS_GENCODE_V46_COMP_GTF (768-bp "
            "CDS without stop / 771 bp with stop) and 256-aa AF-O43822-F1 CA trace; PDB 8AXR verified UniProt aa 213-245 "
            "construct (60 modeled residues across chains A/B; UniProt 215-245 / PDB author 214-244)"
        ),
        "overlap_group_id": "NONE_INDEPENDENT_OR_EXTERNAL",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_011_living_v25_cfap410_eval.json",
    },
    {
        "evidence_id": "EV-LIV-010",
        "analysis_run_id": "RUN-P4-011",
        "inference_class": "PRIMARY_FREQUENTIST_RECOMPUTE",
        "statistical_unit": "unique_human_donor",
        "n_statistical_units": "223",
        "n_unique_donors_or_participants": "223",
        "exact_contrast": (
            "NYGC postmortem donor-unique CNS bulk RNA-seq CFAP410 ALS vs control in lumbar spinal cord "
            "(primary contrast n=223: 180 ALS vs 43 controls), cervical spinal cord (n=238: 197 vs 41), and motor "
            "cortex (n=206: 176 vs 30), corroborated by Ryan 2025 CRISPRi null (PMID:40970386)"
        ),
        "model_formula_or_test": (
            "Two-sided Welch t-test on unique-donor NYGC log2(DESeq2 median-of-ratios non-MT normalized counts + 1) expression across lumbar cord (n=223), "
            "cervical cord (n=238), and motor cortex (n=206)"
        ),
        "effect_metric": "donor_mean_log2_diff",
        "effect_estimate": (
            "NYGC lumbar cord n=223 -0.459 log2(DESeq2 norm + 1) (p=1.03e-5), cervical cord n=238 -0.428 (p=6.66e-5), "
            "motor cortex n=206 -0.348 (p=0.00766); Ryan 2025 nuclear-TDP-43 CRISPRi null (RRA p=0.18-0.82)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "1.03e-5",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "Nominal 3-region NYGC CNS replication (lumbar n=223, cervical n=238, motor cortex n=206; single-motor-neuron protein confirmation required)",
        "missingness_or_exclusion_rule": (
            "1 observation per unique NYGC donor per region (deduplicated by donor); bulk CNS "
            "attrition confounding explicitly flagged pending single-motor-neuron verification"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_011_living_v25_cfap410_eval.json",
    },
]

# Targeted v2.5.0 precision annotations for existing portfolio records (tiers, decisions, ranks, and hurdle counts unchanged)
V25_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_replacements": [
            (
                "alongside promoted #2 and Nature 2026 Keuss et al. PMID:43015463)",
                "alongside promoted #2 and Nature 2026 Keuss et al. PMID:43015463; common 5'-donor chr19:17642405-17642423(-) and +/-1-2 nt shifts fail 5/5 on NOX3 0-mismatch and exonic DNAL1 off-targets; mouse spinal-MN Unc13a-only insufficiency 10.64898/2026.09.11.751082 [preprint] supports multi-target testing; CSF NPTX2 is scoped as an exploratory marker per PMC12682945 / PMID:40781905)",
            ),
        ],
    },
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "WO2023102242A2)",
                "WO2023102242A2; IT ASO biomarker gating anchored against FUSION NCT04768972 and ANQUR NCT05633459 kinetics, barring premature Week 4-16 NfL futility stops)",
            ),
        ],
    },
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "(prior art: WO2023102548A1 & WO2024206195A1).",
                "(prior art: WO2023102548A1 & WO2024206195A1; offers pathology-conditional specificity over Kv7 openers, with CSF NPTX2 scoped as an exploratory marker per PMID:40781905).",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "CD38-aware PD, 48-72h washout, MUNE/CMAP+NPTX2, & <1% GoF sequencing.",
                "CD38-aware PD, 48-72h washout, co-primary intersection-union sizing (N=152 total enrolled [64 completers/arm]; decoupled NfL-only readouts trigger 96.4-99.97% false-positive go rates, O'Brien-Fleming harm boundary z=2.9626, and CSF NPTX2 is exploratory per PMID:40781905), <1% GoF sequencing, and NR/NMN-to-SARM1 interaction caution (PMID:39352636; NOPARK PMID:42848371).",
            ),
        ],
    },
    "S07": {
        "key_quantitative_anchor_replacements": [
            (
                "higher platforms over-exclude 36-86%)",
                "higher platforms over-exclude 36-86%). Two-look O'Brien-Fleming group-sequential sizing requires 150 interim and 249 final deaths (80.01% power at HR=0.70, vs 247 in a single-look design; 38/40 bridging agreement gives 83.08% lower 95% confidence bound), whereas winner's-curse shrinkage cuts final power to 61.75% at HR=0.75 and 41.73% at HR=0.80; baseline CSF pNfH >3,700 pg/mL (HR=1.37) remains an open mechanistic risk, PMID:40354799 and PMID:42836993 analyze the same N=220 cohort, and exploratory intrathecal CMV antibody-index readouts (Reiber AI_CMV) require polyspecific measles-rubella-zoster (MRZ) negative controls",
            ),
        ],
    },
    "DN-01": {
        "key_quantitative_anchor_replacements": [
            (
                "mandating ChAT/SMI-32/TDP-43 LCM + BaseScope ISH.",
                "mandating ChAT/SMI-32/TDP-43 LCM + BaseScope ISH; basal cortical TBK1-KO iNeurons show unchanged global ATG4B (+0.064, p=0.328; Ser316 undetected) despite canonical TBK1-substrate drops.",
            ),
        ],
    },
    "C022": {
        "key_quantitative_anchor_replacements": [
            (
                "sparing 5'SS, Zone A CDS, and BP/PPT/3'SS chr2:219285940-219285986(+).",
                "sparing 5'SS, Zone A CDS, and BP/PPT/3'SS chr2:219285940-219285986(+). Intrathecal CpG-free ssAAV-DNAJB2a is favored over scAAV to avoid TLR9/snapback immunogenicity, Bolger i3Neuron Iso-Seq DNAJB2a/2b reads are too sparse for isoform calls (6-14/arm, CPM-discordant), and Wingo 2025 (PMID:40921788) maps shared chr2q35 signals across CYP27A1, DNAJB2, ATG9A, and TUBA4A.",
            ),
        ],
    },
    "DN-02": {
        "key_quantitative_anchor_replacements": [
            (
                "low GTEx v8 cervical cord expression (1.50 TPM vs BA9 22.00 TPM; cortical-only FTD-MND BaseScope in Guo 2026)",
                "low GTEx v10 cervical spinal cord C1 expression (1.04 TPM vs BA9 15.45 TPM, 14.9x cortical-to-spinal gradient; cortical-only FTD-MND BaseScope in Guo 2026)",
            ),
        ],
    },
    "DN-08": {
        "key_quantitative_anchor_replacements": [
            (
                "hemizygous Xp11.23 constraint (LOEUF=0.341) mandates canonical Exon 1-6 counter-screening.",
                "hemizygous Xp11.23 constraint (lacks expected LoF counts in gnomAD v4.1.1 chrX; missense Z=2.784, missense o/e=0.666; prior gnomAD v2.1.1 LOEUF=0.341) mandates canonical Exon 1-6 counter-screening.",
            ),
        ],
    },
    "L02": {
        "key_quantitative_anchor_replacements": [
            (
                "leaving metabolic non-redundancy and steric-SSO tractability on intron retention unproven.",
                "leaving metabolic non-redundancy and steric-SSO tractability on intron retention unproven. In addition, NYGC bulk spinal NADSYN1 ALS-Glia depletion collapses after 4-lineage cell-type composition adjustment (cervical p=0.325, lumbar p=0.629), while upstream cord NMRK1 rises (+0.473, separating dual-substrate nicotinic acid riboside [NaR] from competing NR-to-SARM1 risk).",
            ),
        ],
    },
    "L04": {
        "key_quantitative_anchor_replacements": [
            (
                "risks stoichiometry-dependent Hsp70 ATPase bell-curve toxicity",
                "risks stoichiometry-dependent Hsp70/Hsp90 ATPase bell-curve toxicity (PMID:12853476; PMID:18620420; alongside <1% rare carrier prevalence and biallelic LoF Yamashita 2025 PMID:40802071)",
            ),
        ],
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "and CNS HSV-1 antiviral caution (MGI:4435548, PMID:27830700).",
                "and CNS HSV-1 antiviral caution (MGI:4435548, PMID:27830700). High-resolution human co-crystals PDB 9MDC (1.25 \u00c5, Mn2+, PMID:39691514) and 9C8T (1.47 \u00c5, Mg2+, PMID:40121343, C-alpha RMSD=0.423 \u00c5) reveal ATP-to-GTP ligand relocation contacting human-specific Thr321 (2.624 \u00c5 vs 7.634 \u00c5 in 6MJW). Separately, peripheral serum cfDNA CpG-island methylation fails as a DNA-damage biomarker (0/24,874 Welch FDR hits; nested AUC=0.600 vs non-nested 0.997, PMID:42222887).",
            ),
        ],
    },
    "C020": {
        "key_quantitative_anchor_replacements": [
            (
                "mandating 14-day human iPSC-MN washout + secreted DPR mass-balance gate",
                "mandating 14-day human iPSC-MN washout + secreted DPR mass-balance gate; NYGC confirms GPNMB surge (cervical cord +2.726), 3-region FIG4 induction (+0.179 to +0.334; ALS11 PMID:19118816), VAC14/CLCN7 loss, and a shared CLCN7 p.Y715C GoF disinhibition/vacuolation trade-off",
            ),
        ],
    },
    "C019": {
        "key_quantitative_anchor_replacements": [
            (
                "NfL ratio 0.961 p=0.236).",
                "NfL ratio 0.961 p=0.236). TYK2-JH2 inhibitor A-005 (NCT07442149, N=135 healthy volunteers, completed with no posted ClinicalTrials.gov results as of Dec 2026 and 0 peer-reviewed CSF PK) leaves selective brain-penetrant JAK1/TYK2 inhibitors parked alongside Drager 2022 (PMID:35953545) nominal TYK2-KD microglial activation/phagocytosis shifts (p=0.039/0.027) and GSE234297 blood SIGLEC1 collapse after 5-lineage leukocyte deconvolution (p=0.526).",
            ),
        ],
    },
    "DN-14": {
        "key_quantitative_anchor_replacements": [
            (
                "Fung, Lee & Woodruff 2025 DOI:10.1016/j.imbio.2025.153003,",
                "Fung, Lee & Woodruff 2025 DOI:10.1016/j.imbio.2025.153003 [conference abstract only],",
            ),
            (
                "PMX-53 in PDB 6C1R, PMID:29867214]) deconvolution.",
                "PMX-53 in PDB 6C1R, PMID:29867214]) deconvolution. Additionally, NYGC spinal cord C5AR1 rises (cervical +1.089, lumbar +0.694 vs flat motor cortex p=0.799) amid surging local C3 (75.8 TPM)/C1QB (111.3 TPM) and proximal C3-over-C5 efficacy (PMID:42492371), Drager 2022 LPS stimulation leaves C5AR1 flat (adjusted p=0.407; absent from CRISPRi library), and a third systemic complement trial failed (pegcetacoplan MERIDIAN NCT04579666).",
            ),
        ],
    },
    "DN-17": {
        "key_quantitative_anchor_replacements": [
            (
                "precluding single-agent NAC attribution.",
                "precluding single-agent NAC attribution; redox-assay QC highlights thiol auto-oxidation and collection artifacts (PMID:23928499; PMID:37034095; PMID:36840949).",
            ),
        ],
    },
    "C005": {
        "key_quantitative_anchor_replacements": [
            (
                "CLSI EP09c-bridged CSF NPTX2 (dropping unvalidated CSF GRIA4)",
                "exploratory CLSI EP09c-bridged CSF NPTX2 (scoped as exploratory on SOD1 blood-up versus CSF-down divergence in PMC12682945 / PMID:40781905 and SomaScan platform gaps; excludes unvalidated CSF GRIA4; paired with threshold-tracking SICI / MScanFit PMID:33166726)",
            ),
        ],
    },
    "DN-10": {
        "key_quantitative_anchor_replacements": [
            (
                "did not replicate in Project MinE GWAS (PMID:34873335).",
                "did not replicate in Project MinE GWAS (PMID:34873335). Companion synaptic marker CSF NPTX2 is exploratory only (PMID:40781905), and longitudinal SomaScan biofluid proteomics (PMID:41020397, PMC12894501) replicates 5/21 CSF markers while missing MS-replicated NPTX2, UCHL1, and CHI3L1.",
            ),
        ],
    },
}
