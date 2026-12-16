"""Specifications for ExploreALS v2.13.0 Living-Evidence Option-2 Target Intake EALS-059 (L07, KCNMA1)."""
from __future__ import annotations

RUN_P4_041_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-041",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/42a_refresh_citations_lock_v2130.py;"
        "work/phase4_final_synthesis/scripts/42b_v2130_kcnma1_and_orbital_pillars_eval.py;"
        "work/phase4_final_synthesis/scripts/42_register_living_intake_v2130.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;schemas/dataset_files_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_041_v2130_kcnma1_and_orbital_pillars_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/statistical_models_and_contrasts.csv;registries/datasets_manifest.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_PDB_KCNMA1;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS_GSE315972_ISOSEQ;DS_BRYCE_APA",
    "tools_and_skills_used": (
        "pdb-database;gnomad-database;gtex-database;clinical-trials-database;"
        "pubmed-database;carbon_als.mmcif_parser;carbon_als.medchem;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-16T23:05:00Z",
    "summary": (
        "Executed v2.13.0 cold-audited excitability, splicing, CSF synaptic, and peripheral NMJ synthesis, "
        "staging Tier-A DS_PDB_KCNMA1 (PDB 9JO3, 2.80 Å cryo-EM human KCNMA1 + compound 10b A1L4E, "
        "PMID:39947888), registering net-new single-gene KCNMA1 (EALS-059, ENSG00000156113, Tier 3 "
        "Exploratory Discovery, 58 to 59 hypotheses; prior verdicts EALS-001 through EALS-058 and all "
        "historical archive tables unchanged), and logging two atomic Living Research Log entries "
        "(UPD-2026-12-16-11 and UPD-2026-12-16-12; 150 total log entries; 1,165 PMIDs [+13 net-new], "
        "1,037 DOIs [+13], 278 ClinicalTrials.gov records [+1: NCT01999803 sNN0029] / 303 total studies; "
        "66 datasets; 0 retractions). Verified KCNMA1 Exon-1 premature ALE (DS_BRYCE_APA Bryce-Smith 2025 "
        "PMID:41120751 4/4 iNeuron cohorts: brown_i3_cortical nominal p=5.82e-10, adj. p=4.03e-8, control "
        "baseline 15.6-54.7% across 4/4 cohorts [35.8-54.7% across Brown/SH-SY5Y/Seddighi]; Bolger 2026 "
        "PMID:41542389 GSE315972 20/22 = 90.9% length-biased control reads), null spinal coloc (PP.H1=0.875, "
        "PP.H4=0.071; Bryois 2022 PMID:35915177 microglial rs34802013 P=1.40e-23 vs excitatory null P=0.275), "
        "gnomAD v4.1.1 constraint (pLI=1.000, LOEUF=0.282, missense Z=7.70; gnomAD v4.1.0 TSV 0.331), "
        "BMS-204352 human covalent plasma-protein binding (t1/2=259 h, PMID:15502007; PMID:12814959), and "
        "NS19504 (PMID:24951278; Wager v1=4.866) vs PDB 9JO3 A1L4E (Wager v1=3.496, 0 strong polar H-bonds "
        "<=3.5 Å; 53.0-59.3 Å to nearest PNKD3 GoF D434/N1053). Corrected UPD-2026-12-03-05 SYT7 90-bp error "
        "via GENCODE v46 ENST00000539008 to a 91-nt frameshift cryptic exon (chr11:61547530-61547620(-), "
        "1-based codon 103 TGA PTC in Exon 4, 1,741 nt upstream of last EJC; Guo 2026 PMID:42234776 "
        "preemption), logged unpooled Dellar 2025 (29 ALS vs 39 non-C9 controls, PMID:39548852) and Dellar "
        "2024 (PMID:38087504) CSF CNTNAP2/ADAM22/ADAM11 biomarker watches (LGI1 off-portfolio with PDB 9KZC "
        "R470A PMID:40601686 and LGI3-ADAM23 PMID:38194969 bounds), and recorded peripheral muscle/NMJ bounds "
        "(Ionescu 2025 PMID:41044342, Da Cruz 2012 PMID:22560226, Varghese 2020 PMID:32414179, Eschbach "
        "2013 PMID:23669350, Ryu 2026 PMID:41596266, Miyoshi 2017 PMID:28490573, NCT06441682 ARGX-119, "
        "NCT01999803 sNN0029)."
    ),
}

LIVING_CANDIDATE_L07: dict[str, str] = {
    "living_id": "L07",
    "origin_subcohort": "TDP43_SPLICING_APA",
    "gene_or_drug": "KCNMA1",
    "candidate_type": "GENE_DRUG_AXIS",
    "primary_modality_specific": "CNS_beta4_Selective_BK_Modulator_or_Exon1_ALE_PAS_Block_Pre_Selectivity_Gate",
    "mechanism_summary": (
        "Large-conductance calcium- and voltage-activated potassium (BK) channel alpha subunit KCNMA1 "
        "(ENSG00000156113, chr10 minus strand, MANE Select ENST00000286628, 28 exons; UniProt Q12791-1, "
        "1,236 aa; experimental 2.80 Å cryo-EM wild-type human homotetramer PDB 9JO3 with activator compound "
        "10b A1L4E, PMID:39947888, +65 residue offset from canonical Q12791-1). TDP-43 depletion induces "
        "proximal Exon-1 alternative last exon (ALE) usage near chr10:77,634,110(-) across 4/4 human neuronal "
        "knockdown cohorts (Bryce-Smith et al. 2025, PMID:41120751; amputating the channel after S0-S1), while "
        "human ALS skeletal muscle downregulates KCNMA1 (GSE215424, PMID:36585921) and oral CNS-penetrant BK "
        "modulation achieved Phase 1 human pharmaco-EEG target engagement in healthy volunteers (KER-0193, "
        "EUCT 2024-511468-94-00, Fragile X syndrome; 0 ALS trials; structure and subunit selectivity undisclosed). "
        "Distinct from crowded Kv7.2/7.3 programs (EALS-006/EALS-003), but strictly gated by null neuronal ALS "
        "genetics, high physiological control ALE baseline (15.6-54.7% across 4/4 cohorts), and bidirectional "
        "PNKD3 gain-of-function and smooth-muscle safety limits."
    ),
    "causal_vs_reactive_assessment": "UNCROWDED_BK_EXCITABILITY_AND_TDP43_ALE_VS_PHYSIOLOGICAL_BASELINE_AND_GOF_CEILING",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "NULL_NEURONAL_ALS_GWAS_COLOC_AND_MICROGLIAL_EQTL_ONLY;"
        "BIDIRECTIONAL_GOF_EPILEPSY_DYSKINESIA_AND_SMOOTH_MUSCLE_SAFETY_CEILING;"
        "HIGH_PHYSIOLOGICAL_CONTROL_EXON1_ALE_BASELINE_PAS_BLOCK_HAZARD;"
        "UNPROVEN_SPORADIC_ALS_MOTOR_NEURON_BK_PROTEIN_AND_CURRENT_LOSS"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "KCNMA1 represents a clinically uncrowded ALS excitability and TDP-43 polyadenylation axis (0 ALS "
        "trials and 0 published KCNMA1 ALE antisense patents as of Dec 2026), anchored by four primary lines "
        "of evidence: (1) TDP-43 knockdown shifts proximal Exon-1 ALE usage (chr10:77,634,110(-)) across 4/4 "
        "human neuronal datasets in Bryce-Smith et al. 2025 (PMID:41120751: brown_i3_cortical nominal "
        "p=5.82e-10, adj. p=4.03e-8; seddighi_i3_cortical adj. p=5.22e-4; zanovello_i3_cortical adj. "
        "p=5.23e-5; zanovello_shsy5y adj. p=1.33e-4); (2) human ALS limb muscle downregulates KCNMA1 "
        "(GSE215424 n=5 vs 5, PMID:36585921: sex-adjusted q=0.025, MYH1-adjusted -2.39 p=6.5e-4; GSE41414 "
        "-0.39 p=0.030); (3) experimental 2.80 Å cryo-EM structure PDB 9JO3 (PMID:39947888) resolves "
        "wild-type human KCNMA1 bound to synthetic opener A1L4E (compound 10b; hydrophobic S0/S1/S4-S6 "
        "pocket, Chain A SER259 3.33 Å steric and TRP203.NE1 3.52 Å borderline polar, 0 strong polar H-bonds "
        "<=3.5 Å; 53.0-59.3 Å from nearest tetramer PNKD3 GoF residues D434/N1053 [auth ASP369/ASN988]); and "
        "(4) selective oral BK modulator KER-0193 completed Phase 1 (EUCT 2024-511468-94-00, n=56 healthy "
        "volunteers) with human pharmaco-EEG cortical excitability proof-of-mechanism in Fragile X syndrome "
        "(chemical structure and beta4-versus-beta1 subunit selectivity remain publicly undisclosed). Four "
        "unresolved hurdles bar premature advancement and exclude legacy regimens: (1) Common ALS GWAS "
        "colocalization is null (Humphrey 2023 PMID:36482247 vs van Rheenen 2021 PMID:34873335 across 1,767 "
        "SNPs: PP.H1=0.875, PP.H4=0.071), Bryois 2022 (PMID:35915177) maps spinal lead rs34802013 to "
        "Microglia (P=1.40e-23) and Astrocytes (P=6.42e-6) while Excitatory neurons are null (P=0.275), and "
        "Hop 2026 (PMID:41917433) exome burden is null. (2) Extreme human constraint (gnomAD v4.1.1 "
        "pLI=1.000, LOEUF=0.282, missense Z=7.70; gnomAD v4.1.0 TSV 0.331, mis_z=6.53) spans both "
        "loss-of-function (Liang-Wang syndrome) and autosomal-dominant gain-of-function epilepsy/paroxysmal "
        "dyskinesia (44 ClinVar single-gene P/LP variants: 17 missense, 24 PTVs, 3 structural/other, incl. "
        "D434G; plus published PNKD3 GoF N1053S [legacy N995S]), while GTEx v8 smooth muscle (Uterus 43.8, "
        "Colon Sigmoid 36.4, Tibial Artery 30.3 TPM) exceeds spinal cord (2.64 TPM) by 11.5- to 16.6-fold. "
        "These safety limits exclude flindokalner (BMS-204352: Wager v1=3.983, human [14C] covalent plasma-protein binding "
        "t1/2=259 h PMID:15502007, CYP ortho-quinone methide PMID:12814959, failed Phase 3 stroke N=1,978 "
        "PMID:12481191) and non-selective systemic alpha-openers (NS19504 11 uM bladder 2-aminothiazole "
        "Wager v1=4.866 PMID:24951278; PDB 9JO3 A1L4E Wager v1=3.496 with aniline/halogenated-ring Brenk "
        "alerts). (3) The Exon-1 ALE maps to pre-existing GENCODE v46 2-exon isoforms ENST00000480683.2, "
        "ENST00000481070.1, and ENST00000618048.2 already present at 15.6-54.7% baseline across 4/4 "
        "Bryce-Smith short-read control neuronal cohorts (35.8-54.7% across Brown/SH-SY5Y/Seddighi; 15.6% "
        "in Zanovello i3 cortical; and 20/22 = 90.9% length-biased reads in n=2 Bolger 2026 GSE315972 "
        "Iso-Seq controls, PMID:41542389), creating a high flip-side PNKD3 GoF risk if blocked "
        "pan-neuronally. (4) Direct sporadic ALS motor-neuron BK protein and patch-clamp current loss are "
        "unproven (Ruf 2026 PMID:41803120 TDP-43-low cortical nuclei rise +0.146 p=0.0234; Spillman 2026 "
        "PMID:42789089 C9-FTD synaptosomes are null adj. p=0.788; primate EOM GSE298102 has n=1 pooled "
        "library per tissue)."
    ),
    "discriminating_next_test": (
        "(1) Quantify length-bias-free RT-ddPCR ratios of full-length ENST00000286628 versus proximal ALE "
        "isoforms ENST00000480683, ENST00000481070, and ENST00000618048 alongside BK protein and whole-cell "
        "patch-clamp BK current density in TDP-43-depleted human iPSC motor neurons and FANS-sorted human "
        "sALS TDP-43-low versus TDP-43-high motor neurons, gating PAS blockade on baseline ALE <25% in "
        "healthy human motor neurons with >=2x TDP-43 induction and <1.5x WT BK current elevation (PNKD3 "
        "GoF guard); "
        "(2) Benchmark CNS neuronal KCNMA1+KCNMB4 (beta4)-selective BK modulators against vascular "
        "alpha+beta1 smooth-muscle counter-screens and Kv7 openers (EALS-006/EALS-003) under TDP-43 "
        "depletion (noting that oral Phase 1 BK modulator KER-0193 provides human pharmaco-EEG precedent, "
        "whereas its chemical structure and beta4-versus-beta1 subunit selectivity remain publicly undisclosed)."
    ),
    "supporting_living_evidence_ids": "EV-LIV-013;EV-LIV-014",
    "analysis_run_id": "RUN-P4-041",
}

LIVING_V2130_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-013",
        "carbon_id": "L07",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-041",
        "source_type": "SPLICING_STRUCTURAL_AND_CONSTRAINT_SYNTHESIS",
        "source_id_or_locator": (
            "DS_BRYCE_APA;DS_PDB_KCNMA1;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
            "PMID:41120751;PMID:39947888;PMID:36585921"
        ),
        "cohort_and_stratum": (
            "Primary contrast: Bryce-Smith 2025 brown_i3_cortical human i3Neuron TDP-43 knockdown (4/4 neuronal "
            "cohorts) + staged PDB 9JO3 cryo-EM, GENCODE v46, gnomAD v4.1.1/v4.1.0, and GSE215424 ALS muscle (n=5 vs 5)"
        ),
        "assay_and_contrast": (
            "Primary contrast: Bryce-Smith 2025 DEXSeq/QAPA proximal Exon-1 ALE usage (chr10:77,634,110(-)) in "
            "brown_i3_cortical, paired with 2.80 Å cryo-EM PDB 9JO3 pocket, gnomAD constraint, and GSE215424 muscle RNA"
        ),
        "effect_direction": "REPLICATED_IN_VITRO_TDP43_ALE_AND_2P8A_CRYOEM_WITH_TIGHT_CONSTRAINT",
        "effect_estimate": (
            "Primary brown_i3_cortical delta_PPAU=+0.189 (0.358 to 0.546; nominal p=5.82e-10, adj. p=4.03e-8; "
            "4/4 cohorts adj. p=4.03e-8 to 5.22e-4, control PPAU 0.156-0.547); PDB 9JO3 2.80 Å (SER259 3.33 Å "
            "steric, TRP203.NE1 3.52 Å, 0 polar <=3.5 Å; 53.0-59.3 Å to nearest D434/N1053); gnomAD v4.1.1 "
            "pLI=1.000, LOEUF=0.282, missense Z=7.70 (gnomAD v4.1.0 TSV 0.331, mis_z=6.53); GSE215424 n=10 "
            "b_sex=-1.73 q=0.025 (MYH1-adj -2.39 p=6.5e-4)"
        ),
        "p_value": "5.82e-10",
        "fdr_or_adjusted_p": "4.03e-8",
        "sample_size_n": "",
        "epistemic_weight": "MODERATE_SPLICING_STRUCTURAL",
        "notes": (
            "Primary frequentist scalar columns (p_value=5.82e-10, fdr_or_adjusted_p=4.03e-8) are bound strictly "
            "to Bryce-Smith et al. 2025 Table S3 (DS_BRYCE_APA, PMID:41120751) brown_i3_cortical proximal Exon-1 "
            "ALE ENSG00000156113.24_1 (chr10:77,634,110(-); in vitro i3Neuron replicate contrast, sample_size_n "
            "left blank matching EV-LIV-003). Replicates across 4/4 human neuronal TDP-43 knockdown cohorts "
            "(seddighi_i3_cortical p=6.36e-5, adj. p=5.22e-4; zanovello_i3_cortical p=2.72e-6, adj. p=5.23e-5; "
            "zanovello_shsy5y p=7.66e-6, adj. p=1.33e-4; control baseline PPAU 0.156-0.547 across 4/4 cohorts, "
            "0.358-0.547 across Brown/SH-SY5Y/Seddighi), mapping to pre-existing GENCODE v46 2-exon isoforms "
            "ENST00000480683.2, ENST00000481070.1, and ENST00000618048.2. Experimental cryo-EM PDB 9JO3 (2.80 Å, "
            "Kim 2025 PMID:39947888, +65 offset from UniProt Q12791-1) resolves wild-type human KCNMA1 homotetramer "
            "bound to A1L4E (compound 10b, Wager v1=3.496, 2 Brenk alerts). Live gnomAD v4.1.1 GraphQL reports "
            "pLI=1.000, LOEUF=0.2824, missense Z=7.695 (staged DS_GNOMAD_V41_CONSTRAINT gnomAD v4.1.0 TSV 0.331, "
            "mis_z=6.53). Selective oral BK modulator KER-0193 completed Phase 1 (EUCT 2024-511468-94-00, n=56 HVs, "
            "FXS; 0 ALS trials; chemical structure and subunit selectivity undisclosed)."
        ),
    },
    {
        "evidence_id": "EV-LIV-014",
        "carbon_id": "L07",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-041",
        "source_type": "GENETIC_NULL_BASELINE_APA_AND_SAFETY_BOUNDARY",
        "source_id_or_locator": (
            "DS_GSE315972_ISOSEQ;DS029_SPILL;PMID:36482247;PMID:34873335;PMID:35915177;PMID:41917433;"
            "PMID:41542389;PMID:41803120;PMID:42789089;PMID:15502007;PMID:12814959;PMID:12481191;PMID:24951278"
        ),
        "cohort_and_stratum": (
            "Humphrey 2023 spinal eQTL vs van Rheenen 2021 GWAS (1,767 SNPs) + Bryois 2022 8-lineage brain eQTL + "
            "Bolger 2026 NYGC Iso-Seq (6 ALS, 2 Ctrl) + Ruf 2026 FANS + Spillman 2026 + BMS-204352/NS19504 DMPK"
        ),
        "assay_and_contrast": (
            "Multi-SNP Bayesian coloc_abf, single-cell eQTL compartment analysis, long-read control baseline ALE "
            "check, CNS proteomics/FANS polarity, and human covalent-adduct / smooth-muscle / PNKD3 GoF safety bounds"
        ),
        "effect_direction": "NULL_NEURONAL_GENETICS_HIGH_CONTROL_ALE_AND_PERIPHERAL_GOF_SAFETY_CEILING",
        "effect_estimate": (
            "Spinal coloc PP.H1=0.875, PP.H4=0.071 (1,767 SNPs); Bryois rs34802013 Microglia P=1.40e-23 vs "
            "Excitatory neurons P=0.275; Bolger Iso-Seq control prox-ALE 20/22 = 90.9% (exact Clopper-Pearson "
            "95% CI 70.8-98.9%, length-biased) vs ALS 50/52 = 96.2%; Ruf TDP-43-low mRNA +0.146 (p=0.0234); "
            "Spillman C9-FTD synaptosome BH-FDR=0.788; GTEx smooth muscle 30.3-43.8 vs spinal cord 2.64 TPM "
            "(11.5-16.6x); BMS-204352 covalent plasma t1/2=259 h"
        ),
        "p_value": "",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "",
        "epistemic_weight": "HIGH_SAFETY_AND_CONFOUNDING_BOUNDARY",
        "notes": (
            "Bayesian colocalization and multi-cohort safety synthesis (frequentist p_value, fdr_or_adjusted_p, "
            "and sample_size_n intentionally left blank matching EV-LIV-002/003/004/006 to prevent cross-cohort "
            "scalar mixing). Multi-SNP coloc_abf (1,767 SNPs, Humphrey 2023 PMID:36482247 vs van Rheenen 2021 "
            "PMID:34873335) rejects common ALS GWAS colocalization (PP.H1=0.875, PP.H4=0.071), Bryois 2022 "
            "(PMID:35915177) confines rs34802013 to Microglia (P=1.40e-23) and Astrocytes (P=6.42e-6) with "
            "Excitatory neurons null (P=0.275), and Hop 2026 (PMID:41917433) exome burden is null. Both "
            "Bryce-Smith ST3 short-read controls (15.6-54.7% across 4/4 cohorts; 35.8-54.7% across "
            "Brown/SH-SY5Y/Seddighi) and Bolger 2026 GSE315972 Iso-Seq controls (20/22 = 90.9% [95% CI "
            "70.8-98.9%], length-biased) prove high constitutive proximal-ALE expression, creating PNKD3 GoF "
            "risk under pan-neuronal PAS block. Spillman 2026 C9-FTD cortical synaptosomes (DS029_SPILL, "
            "PMID:42789089) are null (BH-FDR=0.788). Flindokalner (BMS-204352, Wager v1=3.983) is "
            "regimen-excluded for human [14C] covalent plasma binding (t1/2=259 h, PMID:15502007; CYP "
            "ortho-quinone methide PMID:12814959) and Phase 3 stroke failure (N=1,978, PMID:12481191); "
            "non-selective systemic alpha-openers (NS19504 11 uM bladder 2-aminothiazole Wager v1=4.866 "
            "PMID:24951278; 9JO3 A1L4E Wager v1=3.496) are modality-excluded by 11.5-16.6x smooth-muscle "
            "expression and PNKD3 GoF risk."
        ),
    },
]

LIVING_V2130_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-013",
        "analysis_run_id": "RUN-P4-041",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "in_vitro_perturbation_replicate",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "Primary contrast: Bryce-Smith 2025 brown_i3_cortical human i3Neuron TDP-43 KD vs Control "
            "KCNMA1 Exon-1 ALE ENSG00000156113.24_1 (chr10:77,634,110(-), DS_BRYCE_APA Table S3; replicated in "
            "4/4 cohorts), paired with staged DS_PDB_KCNMA1 (PDB 9JO3 2.80 Å cryo-EM), DS_GENCODE_V46_COMP_GTF, "
            "DS_GNOMAD_V41_CONSTRAINT (gnomAD v4.1.0 TSV & live v4.1.1), and corroborating GSE215424 ALS muscle (n=5 vs 5)"
        ),
        "model_formula_or_test": (
            "Published Bryce-Smith 2025 DEXSeq/QAPA ALE differential polyadenylation (PMID:41120751, "
            "brown_i3_cortical nominal p & BH-FDR) paired with deterministic mmCIF/GENCODE/gnomAD parsing "
            "and corroborating GSE215424 OLS (PMID:36585921)"
        ),
        "effect_metric": "delta_PPAU_mmCIF_contacts_LOEUF_and_muscle_log2FC",
        "effect_estimate": (
            "Primary brown_i3_cortical delta_PPAU=+0.189 (0.358 to 0.546; nominal p=5.82e-10, adj. p=4.03e-8; "
            "4/4 cohorts adj. p=4.03e-8..5.22e-4, baseline PPAU 0.156-0.547); PDB 9JO3 SER259 3.328 Å / "
            "TRP203.NE1 3.516 Å / 53.015-59.260 Å to nearest D434/N1053; gnomAD v4.1.1 pLI=1.000, LOEUF=0.282, "
            "missense Z=7.70 (gnomAD v4.1.0 TSV 0.331, mis_z=6.53); corroborating GSE215424 n=10 b_sex=-1.73 "
            "q=0.025 (MYH1-adj -2.39 p=6.5e-4)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "5.82e-10",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "4.03e-8",
        "multiple_testing_family": "Transcriptome-wide Bryce-Smith 2025 brown_i3_cortical ALE BH-FDR (PMID:41120751 Table S3)",
        "missingness_or_exclusion_rule": (
            "Structured p-values strictly bound to Bryce-Smith brown_i3_cortical (n_statistical_units and "
            "n_unique_donors left blank for in vitro replicate contrast matching EV-LIV-003); PDB 9JO3 A1L4E "
            "(compound 10b, Wager v1=3.496, 2 Brenk alerts) separated from uncomplexed NS19504 (Wager v1=4.866); "
            "GSE298102 primate EOM (n=1 pooled library) excluded from inference"
        ),
        "overlap_group_id": "OVL_IN_VITRO_TDP43_KD",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_041_v2130_kcnma1_and_orbital_pillars_eval.json",
    },
    {
        "evidence_id": "EV-LIV-014",
        "analysis_run_id": "RUN-P4-041",
        "inference_class": "PRIMARY_COLOC_OR_BAYESIAN_RECOMPUTE",
        "statistical_unit": "bayesian_coloc_and_multi_cohort_boundary_synthesis",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "Multi-SNP Bayesian coloc_abf (1,767 SNPs: Humphrey 2023 cervical/lumbar spinal eQTL vs van Rheenen "
            "2021 ALS GWAS), paired with corroborating Bryois 2022 8-lineage brain cis-eQTL (rs34802013), staged "
            "DS_GSE315972_ISOSEQ (6 ALS vs 2 Ctrl), Ruf 2026 FANS (8 paired M1 donors), Spillman 2026 "
            "(DS029_SPILL, 10 vs 10), and BMS-204352 DMPK"
        ),
        "model_formula_or_test": (
            "Approximate Bayes Factor colocalization (coloc_abf, p12=1e-5; non-frequentist posterior PP.H1/PP.H4) "
            "paired with published Bryois 2022 cis-eQTL, deterministic GSE315972 read tally, Spillman BH-FDR, "
            "and human [14C] DMPK synthesis"
        ),
        "effect_metric": "coloc_PP_H1_H4_eqtl_p_isoseq_prox_ALE_pct_and_covalent_t12",
        "effect_estimate": (
            "coloc PP.H1=0.875, PP.H4=0.071 (1,767 SNPs); Bryois rs34802013 Microglia P=1.40e-23 vs Excitatory "
            "P=0.275; Bolger Iso-Seq control prox-ALE 20/22 = 90.9% (exact Clopper-Pearson 95% CI 70.8-98.9%, "
            "length-biased) vs ALS 50/52 = 96.2%; Ruf TDP-43-low mRNA +0.146 (p=0.0234); Spillman BH-FDR=0.788; "
            "BMS-204352 covalent plasma t1/2=259 h"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": (
            "Locus-level Bayesian coloc_abf posterior probability (PP.H1/PP.H4; corroborating Bryois eQTL, "
            "Bolger Iso-Seq, Ruf FANS, and Spillman 9,552-protein BH-FDR reported separately in effect_estimate)"
        ),
        "missingness_or_exclusion_rule": (
            "Frequentist scalar columns left blank matching EV-LIV-002/003/004/006 to avoid mixing SNP windows, "
            "eQTLs, Iso-Seq reads, and proteomics; Bolger 2026 GSE315972 PacBio Iso-Seq favors short 2-exon ALE "
            "transcripts over 28-exon full-length KCNMA1 and is paired with short-read Bryce-Smith ST3 controls "
            "(15.6-54.7% across 4/4 cohorts); flindokalner and non-selective systemic alpha-openers excluded on PK/safety"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_041_v2130_kcnma1_and_orbital_pillars_eval.json",
    },
]
