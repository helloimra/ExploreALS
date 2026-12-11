"""Specifications for ExploreALS v2.9.0 Living-Evidence Target Intake EALS-058 (L06, TBK1) & Registry Hygiene."""
from __future__ import annotations

RUN_P4_019_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-019",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/20_living_intake_v290_tbk1_eval.py;"
        "work/phase4_final_synthesis/scripts/20_register_living_intake_v290.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_019_living_v290_tbk1_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/datasets_manifest.csv;registries/cohort_overlap_map.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_PDB_TBK1;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS001_COUNTS;DS001_META;DS003_PB;DS_EDIN_PB;DS029_SPILL",
    "tools_and_skills_used": (
        "pdb-database;gnomad-database;gtex-database;clinical-trials-database;"
        "opentargets-database;pubmed-database;carbon_als.mmcif_parser;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-11T12:30:00Z",
    "summary": (
        "Evaluated and registered single-gene TBK1 (EALS-058, ENSG00000183735, PDB 5EOA + 6NT9 + 6RSU, "
        "2,187-bp coding sequence for neuron-restricted physiological ssAAV restoration) in Tier 3 Exploratory "
        "Discovery as a Pre-Safety-Clearance Restoration Hypothesis (57 to 58 hypotheses; existing verdicts "
        "unchanged across EALS-001 through EALS-057). Recorded 7 atomic Living Research Log entries "
        "(UPD-2026-12-11-01 through UPD-2026-12-11-07; 99 total log entries) covering NMD splicing preprints, "
        "human neuronal TDP-43 eCLIP and GSE254209 CHMP7 Control IP quarantine, cervical spinal snRNA "
        "(GSE287257) and organ-chips (GSE255606), Ulm CSF native peptidomics (PXD062419), Chia 2025 Olink "
        "plasma, GSE204704 microglia, and an 8-gene Mendelian ALS parity sweep (promoting TBK1 while holding "
        "OPTN, KIF5A, SQSTM1, VCP, NEK1, TUBA4A, and ANXA11). Expanded verified_citations_lock.json to "
        "v2.9.0 (907 PMIDs, 772 DOIs, 231 NCTs; 0 retractions), clinical_trials_ledger.csv to 231 CT.gov "
        "entries (254 total studies), and cohort_overlap_map.csv to 19 overlap clusters."
    ),
}

LIVING_CANDIDATE_L06: dict[str, str] = {
    "living_id": "L06",
    "origin_subcohort": "GENETICS_MENDELIAN_GWAS",
    "gene_or_drug": "TBK1",
    "candidate_type": "GENE_DRUG_AXIS",
    "primary_modality_specific": "Neuron_Restricted_Physiological_ssAAV_TBK1_2187bp_Restoration_Pre_Safety_Clearance",
    "mechanism_summary": (
        "Autophagy-adaptor and RIPK1-restraining serine/threonine kinase TBK1 (ENSG00000183735.11, "
        "gene chr12:64452090-64502114(+), MANE Select ENST00000331710.10 chr12:64452120-64502114(+), "
        "729 aa, 2,187-bp coding sequence [2,190 bp with stop]; requires ssAAV or non-scAAV delivery, "
        "exceeding scAAV <1.8 kb limits). TBK1 phosphorylates OPTN/p62 to drive mitophagy/autophagy and "
        "phosphorylates human RIPK1 T189 (PMID:30146158) to restrain necroptosis. Anchored by Tier-1 Mendelian "
        "haploinsufficiency (Hop 2026 PMID:41917433 ACAT P=1e-16 [reported table floor], singleton PTV "
        "OR=38.84; Cirulli 2015 PMID:25700176; Freischmidt 2015 PMID:25803835; 104 ClinVar P/LP) AND dual "
        "sporadic human DLPFC brain pQTL causality (Wingo 2025 PMID:40921788 Table S11 PWAS Z=-7.317, SMR "
        "beta=-0.2247 p=0.000930, HEIDI p=0.745, passes SMR causal filter; Table S14 PMR-Egger -0.1414, "
        "FDR=2.81e-8; van Rheenen 2021 PMID:34873335 rs61931525 P=1.12e-8). Direct kinase inhibition "
        "(BAY-985 CID:145925685 / PDB 6RSU compound 35 analog KJB PMID:31859507) is genetically contraindicated."
    ),
    "causal_vs_reactive_assessment": "MENDELIAN_LOF_AND_DUAL_BRAIN_PQTL_DEPLETION_VS_GLIAL_INFLAMMATORY_INDUCIBILITY",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_GENETICS_AND_PATHOLOGY",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "NEURON_RESTRICTED_GOF_IRF3_IFNI_TOXICITY_SAFETY_CEILING;"
        "IFNAR_INDEPENDENT_TDP43_RESCUE_VS_EALS019_EALS053_COLLISION;"
        "UNPROVEN_SPORADIC_ALS_MOTOR_NEURON_TBK1_PROTEIN_ABUNDANCE;"
        "SSAAV_2187BP_PHYSIOLOGICAL_STOICHIOMETRY_DELIVERY_MARGIN"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "[MEASURED] Across 8 evaluated canonical Mendelian ALS genes, TBK1 is the sole gene clearing BOTH "
        "Tier-1 human LoF genetics (Hop et al. 2026 PMID:41917433: 17,919 ALS exomes vs 200,703 controls, "
        "ACAT P=1e-16 [reported table floor], URV high-impact pLoF 27 variants OR=18.47 [8.98-42.36] P=1e-16, "
        "singleton high-impact 19 variants OR=38.84 [11.94-196.97] P=3.45e-12, protein kinase domain "
        "P=5.13e-11, CCD1 P=4.05e-8, ULD P=7.95e-7; 104 ClinVar P/LP [94 single-gene: 61 nonsense/frameshift, "
        "18 canonical splice]; Cirulli 2015 PMID:25700176; Freischmidt 2015 PMID:25803835) AND dual sporadic "
        "human DLPFC brain pQTL causality in Wingo et al. 2025 (PMID:40921788: Table S11 PWAS Z=-7.317 "
        "FDR=4.73e-10, SMR beta=-0.2247 p=0.000930, HEIDI p=0.745, passes SMR causal filter; Table S14 "
        "PMR-Egger effect=-0.1414, P=1.51e-11, FDR=2.81e-8, pleiotropy p=0.496; van Rheenen 2021 "
        "PMID:34873335 rs61931525 P=1.12e-8, N_eff=80,713). Human constraint (gnomAD v4.1.1 pLI=0.978, "
        "LOEUF=0.487; gnomAD v4.1 LOEUF=0.505; MGI complete-penetrance lethality: embryonic E14.5 fetal liver "
        "degeneration in Tbk1-/- and postnatal lethality in MGI allele models; biallelic human TNF "
        "autoinflammation Taft 2021 PMID:34363755) proves small-molecule TBK1 inhibition (BAY-985 PubChem "
        "CID:145925685 Wager v1=2.27; PDB 6RSU compound 35 analog KJB PMID:31859507) is genetically "
        "contraindicated, while PDB 5EOA (2.50 Å OPTN E50K-TBK1 CCD2, PMID:27620379) anchors the autophagy-"
        "adaptor interface. Four unresolved hurdles make TBK1 strictly a Pre-Safety-Clearance Restoration "
        "Hypothesis, reinforced by Phase 2 HIMALAYA (NCT05237284, Cudkowicz 2026 PMID:42716044, N=305) where "
        "unstratified oral RIPK1 inhibition (SAR443820 20 mg BID) failed (Week 24 ALSFRS-R LS diff=-0.414 "
        "[-1.706, 0.878], p=0.5289; CAFS p=0.6999; Part A Hepatic Enzyme Increased 5/202 serious and 30/202 "
        "other vs 0/102 and 2/102 placebo): (1) uncontrolled TBK1 overexpression risks lethal cGAS-STING/IRF3/"
        "IFN-I and NF-kB neuroinflammation, while NYGC bulk CNS RNA rises (+0.204 to +0.433 log2FC, "
        "p=1.16e-4 to 9.17e-7) and GSE287257 cervical astrocytes (8 ALS vs 4 Ctrl) rise (sex-adjusted HC3 "
        "beta=+0.3509, p=0.00156), mandating neuron-restricted promoters; (2) Sakai 2026 (PMID:42834122) "
        "shows TBK1 clears monomeric TDP-43 via IFN-beta->IFNAR->PSMB8 while human ALS spinal MNs downregulate "
        "IFNAR, colliding with EALS-019 (JAK1/TYK2) and EALS-053 (CGAS; PDB 6NT9 human TBK1 D135N + chicken "
        "STING PMID:30842653); (3) direct sporadic ALS CNS motor-neuron TBK1 protein depletion is unproven "
        "(absent in Guise single-MN nanoPOTS, Trautwig CSF DIA/TMT, and PXD062419 native CSF peptidomics; "
        "weak non-sALS FTD proteomics in Spillman C9-FTD synaptosomes padj=0.212 and Miedema FTLD-TDP-C "
        "q=0.0249, not differentially abundant); and (4) 2,187-bp CDS requires ssAAV/non-scAAV physiological "
        "titration (0 direct TBK1 ALS trials as of Dec 2026)."
    ),
    "discriminating_next_test": (
        "(1) Execute a graded neuron-restricted ssAAV-TBK1 stoichiometry titration (0.5x, 1x, 2x endogenous levels, "
        "excluding astrocyte/microglial expression) in TBK1-LoF and sporadic TDP-43-stressed human iPSC motor "
        "neurons with and without IFNAR blockade, co-measuring RIPK1-pT189 restraint, OPTN/mitophagy flux, "
        "monomeric TDP-43 turnover, and IRF3/ISG/NF-kB toxicity ceilings (resolving the Sakai 2026 PMID:42834122 "
        "collision with EALS-019 and EALS-053); "
        "(2) Quantify direct TBK1 protein abundance in sporadic non-C9 ALS spinal motor neurons versus controls "
        "(currently unproven) before nominating any preclinical restoration lead."
    ),
    "supporting_living_evidence_ids": "EV-LIV-011;EV-LIV-012",
    "analysis_run_id": "RUN-P4-019",
}

LIVING_V290_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-011",
        "carbon_id": "L06",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-019",
        "source_type": "GENETIC_STRUCTURAL_AND_GENE_LIABILITY_SYNTHESIS",
        "source_id_or_locator": (
            "DS_PDB_TBK1;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
            "PMID:41917433;PMID:40921788;PMID:34873335;PMID:27620379;PMID:30842653;PMID:31859507"
        ),
        "cohort_and_stratum": (
            "Hop 2026 17,919 ALS exomes vs 200,703 controls + Wingo 2025 brain pQTL PWAS/SMR/PMR-Egger + "
            "van Rheenen 2021 EUR ALS GWAS (N_eff=80,713) + GENCODE v46 ENST00000331710.10 + gnomAD v4.1/v4.1.1 + "
            "PDB 5EOA/6NT9/6RSU"
        ),
        "assay_and_contrast": (
            "Exome collapsing ACAT/URV burden, dual Table S11 SMR+HEIDI and Table S14 PMR-Egger brain pQTL causality, "
            "GENCODE v46 2,187-bp CDS, gnomAD/MGI safety liability, and 3-structure TBK1 mmCIF verification"
        ),
        "effect_direction": "TIER1_MENDELIAN_LOF_AND_DUAL_SPORADIC_BRAIN_PQTL_CAUSAL_DEPLETION",
        "effect_estimate": (
            "Hop 2026 ACAT P=1e-16 [table floor] (URV high-impact OR=18.47 P=1e-16; singleton PTV OR=38.84 "
            "P=3.45e-12); Wingo 2025 DLPFC Table S11 PWAS Z=-7.317 (FDR=4.73e-10), SMR beta=-0.2247 "
            "(p=0.000930, HEIDI p=0.745, passes causal filter) & Table S14 PMR-Egger -0.1414 (FDR=2.81e-8); "
            "van Rheenen rs61931525 P=1.12e-8; gnomAD v4.1.1 pLI=0.978, LOEUF=0.487 (gnomAD v4.1 LOEUF=0.505); "
            "2,187-bp CDS; PDB 5EOA 2.50 Å / PDB 6NT9 3.30 Å / PDB 6RSU 2.75 Å"
        ),
        "p_value": "1e-16",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "218622",
        "epistemic_weight": "HIGH_GENETIC_STRUCTURAL",
        "notes": (
            "Hop et al. 2026 (PMID:41917433; 17,919 ALS exomes vs 200,703 controls) establishes TBK1 ACAT P=1e-16 "
            "(27 URV high-impact pLoFs OR=18.47 [8.98-42.36]; 19 singleton pLoFs OR=38.84 [11.94-196.97]; protein "
            "kinase domain P=5.13e-11, CCD1 P=4.05e-8, ULD P=7.95e-7; 104 ClinVar P/LP). Wingo et al. 2025 "
            "(PMID:40921788) confirms lower brain TBK1 protein increases sporadic ALS risk across BOTH Table S11 "
            "PWAS+SMR+HEIDI (Z=-7.317, SMR beta=-0.2247, p=0.000930, HEIDI p=0.745, passes SMR causal filter) "
            "AND Table S14 PMR-Egger (effect=-0.1414, P=1.51e-11, FDR=2.81e-8, pleiotropy p=0.496), anchored by "
            "van Rheenen 2021 rs61931525 (P=1.12e-8, N_eff=80,713). GENCODE v46 verifies ENST00000331710.10 "
            "(2,187-bp CDS, 729 aa; exceeds scAAV <1.8 kb). PDB 5EOA (2.50 Å X-ray OPTN E50K-TBK1 CCD2, "
            "PMID:27620379), PDB 6NT9 (3.30 Å cryo-EM human TBK1 D135N + chicken STING, PMID:30842653), and "
            "PDB 6RSU (2.75 Å X-ray + compound 35 analog KJB, distinct from BAY-985 CID:145925685, "
            "PMID:31859507) anchor structural boundaries."
        ),
    },
    {
        "evidence_id": "EV-LIV-012",
        "carbon_id": "L06",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-019",
        "source_type": "MULTI_COHORT_CNS_PATHOLOGY_AND_CLINICAL_BOUNDARY",
        "source_id_or_locator": (
            "DS001_COUNTS;DS001_META;DS003_PB;DS_EDIN_PB;DS029_SPILL;"
            "NCT05237284;PMID:42716044;PMID:42834122;PMID:30146158;PMID:34363755"
        ),
        "cohort_and_stratum": (
            "NYGC 3-region bulk CNS RNA + Pineda BA4 / Edinburgh / GSE287257 cervical snRNA + Spillman C9-FTD / "
            "Miedema FTLD-TDP-C proteomics + Phase 2 HIMALAYA (NCT05237284, N=305) + Sakai 2026 IFNAR axis"
        ),
        "assay_and_contrast": (
            "Multi-cohort CNS RNA/snRNA/proteomics polarity audit, HIMALAYA RIPK1i clinical efficacy/hepatotoxicity "
            "readout, and neuron-restricted restoration vs glial IRF3/IFN-I and IFNAR-loss collision checks"
        ),
        "effect_direction": "GLIAL_RNA_INDUCIBLE_WITH_UNPROVEN_SPORADIC_PROTEIN_AND_HIMALAYA_FUTILITY",
        "effect_estimate": (
            "HIMALAYA Wk24 ALSFRS-R LS diff=-0.414 (p=0.5289; Part A serious liver enzyme 5/202 vs 0/102 "
            "placebo); NYGC bulk HC3 OLS cervical +0.2044 (p=1.16e-4), lumbar +0.3035 (p=6.06e-5), motor "
            "cortex +0.4327 (p=9.17e-7); GSE287257 cervical astrocyte (8 ALS vs 4 Ctrl) sex-adj HC3 "
            "beta=+0.3509 (p=0.00156) vs neuron -0.2138 (p=0.196); Spillman C9-FTD synaptosome padj=0.212; "
            "Miedema FTLD-TDP-C q=0.0249 (not differentially abundant)"
        ),
        "p_value": "0.5289",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "305",
        "epistemic_weight": "HIGH_SAFETY_AND_COLLISION_BOUNDARY",
        "notes": (
            "Unstratified Phase 2 HIMALAYA (NCT05237284, Cudkowicz 2026 PMID:42716044, N=305 randomized, N=304 "
            "safety, N=256 Part A ALSFRS-R) proved oral CNS-penetrant RIPK1 inhibitor SAR443820 (20 mg BID, Wager "
            "v1=6.0) futile on Week 24 ALSFRS-R (LS diff=-0.414 [-1.706, 0.878], p=0.5289) and CAFS (p=0.6999) with "
            "treatment-limiting hepatotoxicity (5/202 serious and 30/202 other Hepatic Enzyme Increased vs 0/102 "
            "and 2/102 placebo, plus 1/202 DILI SAE). Across postmortem human CNS, NYGC bulk RNA (+0.204 to +0.433) "
            "and GSE287257 cervical astrocytes (sex-adj HC3 +0.3509, p=0.00156) reflect glial inflammatory induction, "
            "cortical snRNA is null (Pineda BA4 Exc p=0.150; Edinburgh Exc p=0.315), direct sporadic ALS CNS motor-"
            "neuron TBK1 protein is unmeasured/undetected (Guise, Trautwig, PXD062419), and Sakai 2026 "
            "(PMID:42834122) shows human ALS spinal MNs downregulate IFNAR, requiring IFNAR-independent neuron-"
            "restricted physiological rescue without glial IFN-I neuroinflammation."
        ),
    },
]

LIVING_V290_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-011",
        "analysis_run_id": "RUN-P4-019",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "human_exome_gwas_pqtl_and_3d_structure",
        "n_statistical_units": "218622",
        "n_unique_donors_or_participants": "218622",
        "exact_contrast": (
            "Hop 2026 ALS exome collapsing (17,919 cases vs 200,703 controls), Wingo 2025 brain pQTL Table S11 "
            "PWAS+SMR+HEIDI & Table S14 PMR-Egger, van Rheenen 2021 EUR GWAS rs61931525 (N_eff=80,713), plus "
            "staged DS_GENCODE_V46_COMP_GTF 2,187-bp CDS, DS_GNOMAD_V41_CONSTRAINT, and DS_PDB_TBK1 (5EOA/6NT9/6RSU)"
        ),
        "model_formula_or_test": (
            "Published rare-variant ACAT/URV collapsing (PMID:41917433), brain pQTL SMR/HEIDI & PMR-Egger "
            "(PMID:40921788), GWAS (PMID:34873335), and deterministic GENCODE v46, gnomAD v4.1, & mmCIF parsing"
        ),
        "effect_metric": "exome_OR_pqtl_SMR_PMR_and_mmCIF_contacts",
        "effect_estimate": (
            "Hop 2026 ACAT P=1e-16 [table floor] (URV pLoF OR=18.47; singleton PTV OR=38.84); Wingo S11 SMR "
            "beta=-0.2247 (p=0.000930, HEIDI p=0.745, passes causal filter) & S14 PMR-Egger -0.1414 "
            "(FDR=2.81e-8); van Rheenen rs61931525 P=1.12e-8; gnomAD v4.1.1 pLI=0.978, LOEUF=0.487 (gnomAD v4.1 "
            "0.505); 2,187-bp CDS; PDB 5EOA/6NT9/6RSU verified"
        ),
        "se_or_ci95": "95% CI [8.98, 42.36] (URV high-impact pLoF); 95% CI [11.94, 196.97] (singleton PTV); SE=0.0173 (GWAS)",
        "unadjusted_or_primary_nominal_p": "1e-16",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "Exome-wide ACAT, brain proteome-wide PWAS/PMR-Egger FDR, and genome-wide GWAS",
        "missingness_or_exclusion_rule": (
            "MANE Select ENST00000331710.10 verified 1-based closed against DS_GENCODE_V46_COMP_GTF (2,187-bp "
            "coding / 2,190 bp with stop, 729 aa); PDB 6NT9 non-human chicken STING & D135N mutant and PDB 6RSU "
            "KJB compound-35 analog (distinct from BAY-985) explicitly disclosed"
        ),
        "overlap_group_id": "OVL_ROSMAP_BANNER_DLPFC",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_019_living_v290_tbk1_eval.json",
    },
    {
        "evidence_id": "EV-LIV-012",
        "analysis_run_id": "RUN-P4-019",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "human_clinical_trial_and_postmortem_donor",
        "n_statistical_units": "305",
        "n_unique_donors_or_participants": "305",
        "exact_contrast": (
            "Phase 2 HIMALAYA (NCT05237284, N=305 randomized, N=256 Part A ALSFRS-R, N=304 safety) oral SAR443820 "
            "RIPK1i efficacy/hepatotoxicity paired with NYGC 3-region bulk HC3 OLS, GSE287257 cervical snRNA, "
            "Spillman C9-FTD & Miedema FTLD-TDP-C proteomics, and Sakai 2026 IFNAR-loss collision"
        ),
        "model_formula_or_test": (
            "Published HIMALAYA Part A MMRM Week 24 ALSFRS-R & CAFS Wilcoxon (PMID:42716044) + donor-level HC3 OLS "
            "and snRNA/proteomics cross-cohort boundary audit"
        ),
        "effect_metric": "alsfrs_r_ls_diff_and_cns_log2_beta",
        "effect_estimate": (
            "HIMALAYA Wk24 ALSFRS-R LS diff=-0.414 (p=0.5289; CAFS p=0.6999; serious liver enzyme 5/202 vs "
            "0/102 placebo); NYGC bulk +0.204..+0.433 (p<=1.16e-4); GSE287257 astrocyte sex-adj HC3 +0.3509 "
            "(p=0.00156) vs neuron -0.2138 (p=0.196); Spillman C9-FTD synaptosome padj=0.212; Miedema "
            "FTLD-TDP-C not differentially abundant"
        ),
        "se_or_ci95": "95% CI [-1.706, 0.878] (HIMALAYA Week 24 ALSFRS-R LS mean diff)",
        "unadjusted_or_primary_nominal_p": "0.5289",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": "HIMALAYA primary Part A MMRM endpoint & multi-cohort CNS boundary audit",
        "missingness_or_exclusion_rule": (
            "Non-sALS FTD cohorts (Spillman C9-FTD, Miedema FTLD-TDP-C) and control-free GSE204704 microglia are "
            "quarantined from sporadic ALS tissue protein proof; sporadic ALS MN TBK1 protein remains unproven"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_019_living_v290_tbk1_eval.json",
    },
]
