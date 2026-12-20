"""Specifications for ExploreALS v2.16.0 (Owner Governance Ballot A2 + B2 + C1):
  - Option-2 addition EALS-062 (L10, TMEM175) into Tier 3 Exploratory Discovery (Unproven),
  - Symmetric Tier-4 parking of EALS-018 (C1q) beside EALS-047 (PMX 205) with zero diff on frozen CSVs,
  - Tier-A structural datasets DS_PDB_TMEM175_LYPAP & DS_PDB_DEC2026_IMMUNE,
  - Prospective active-portfolio guardrail syncs across 21 direct-sync targets,
  - RUN-P4-045 metadata.
"""
from __future__ import annotations

RUN_P4_045_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-045",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/46a_refresh_citations_lock_v2160.py;"
        "work/phase4_final_synthesis/scripts/46b_v2160_dec2026_catalysts_and_tmem175_eval.py;"
        "work/phase4_final_synthesis/scripts/46_register_living_intake_v2160.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;schemas/dataset_files_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_045_v2160_dec2026_catalysts_and_tmem175_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/statistical_models_and_contrasts.csv;registries/datasets_manifest.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_PDB_TMEM175_LYPAP;DS_PDB_DEC2026_IMMUNE;DS_GENCODE_V46_COMP_GTF;"
        "DS_CRYPTIC;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;pdb-database;alphafold-database-fetch-and-analyze;"
        "gnomad-database;carbon_als.mmcif_parser;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-19T01:20:00Z",
    "summary": (
        "Executed ExploreALS v2.16.0 Dec 2026 clinical-catalyst, 3D-structure, splicing, biomarker, and "
        "chr4p16.3 synthesis across 5 SHA-256-verified Tier-A open datasets, staging DS_PDB_TMEM175_LYPAP "
        "(human TMEM175 cryo-EM open PDB 7UNL 2.45 A and closed PDB 7UNM 2.61 A, ILE271 CA-CA constricting "
        "10.65 to 9.76 A, PMID:35608336, plus AF-Q9BSA9-F1 504 aa Met393 pLDDT 95.19) and "
        "DS_PDB_DEC2026_IMMUNE (STING1 agonist PDB 23QZ PMID:42336656, NLRP3 PDB 32SR, JAK1 PDB 47NH; "
        "70 total datasets), locking 63 net-new verified PMIDs (1,277 total, 0 v2.16.0 retractions; "
        "including MERIDIAN PMID:43183117, Oh 2022 PMID:35608336, Hu 2022 PMID:35750034, 4 AAIC 2026 "
        "conference-abstract supplements, and Published Erratum PMID:29451032), deduplicating 3 legacy "
        "DOI case-duplicate pairs to 1,164 unique canonical lowercase DOIs, syncing 11 net-new plus 4 "
        "shifted ClinicalTrials.gov records (306 CT.gov plus 26 international including EUCT:2025-522580-15-00 "
        "UNITE-ALS safety early termination = 332 total studies), and refreshing 21 live gnomAD v4.1.1 "
        "genes (114 total). Admitted single-gene TMEM175 (EALS-062, ENSG00000127419) into Tier 3 "
        "Exploratory Discovery (Unproven, 4 mandatory fine-mapping and LyPAP safety hurdles; 61 to 62 "
        "hypotheses), parked EALS-018 (C1q) symmetrically from Tier 3 to Tier 4 Parked Watchlist beside "
        "EALS-047 (PMX 205) after 3/3 systemic complement ALS trial failures culminating in peer-reviewed "
        "MERIDIAN (PMID:43183117, N=249: 169 active vs 80 placebo; strictly preserving Unproven status and "
        "historical archive tables unchanged), synced 21 active-target monographs and triage cards, and "
        "logged 7 atomic Living Research Log entries (UPD-2026-12-19-01 to UPD-2026-12-19-07; 167 total)."
    ),
}

LIVING_CANDIDATE_L10: dict[str, str] = {
    "living_id": "L10",
    "origin_subcohort": "GENETICS_MENDELIAN_GWAS",
    "gene_or_drug": "TMEM175",
    "candidate_type": "GENE_DRUG_AXIS",
    "primary_modality_specific": "Lysosomal_pH_Windowed_TMEM175_Restoration_or_Allosteric_Activation_Pre_Coloc_Gate",
    "mechanism_summary": (
        "Lysosomal K+ and proton-activated H+ leak ion channel TMEM175 (LyPAP; ENSG00000127419, "
        "chr4p16.3 plus strand chr4:932,387-958,656 in GENCODE v46, MANE Select ENST00000264771.9, "
        "11 exons, UniProt Q9BSA9 504 aa; experimental cryo-EM open PDB 7UNL 2.45 A and closed PDB "
        "7UNM 2.61 A, PMID:35608336; AF-Q9BSA9-F1 Met393 pLDDT 95.19; gnomAD v4.1.1 pLI=1.065e-12, "
        "LOEUF=1.302). Anchored by Wingo 2025 brain PWAS/SMR/PMR-Egger causality (Z=-4.2759, "
        "FDR=0.00590, SMR beta=-0.1309, SMR p=0.00261, HEIDI p=0.459), Parkinson's lysosomal deficiency "
        "and p.M393T proton-leak loss-of-function biology (Jinn 2017 PMID:28193887; Hu 2022 PMID:35750034), "
        "and a TDP-43-induced novel exon-skipping junction chr4:932540-951207(+) in Brown 2022 i3Neurons "
        "(PMID:35197628, splicing MANE Exon 1 to Exon 5 and excising canonical Exon-2 ATG/TM1), yet strictly "
        "gated by chr4p16.3 DGKQ fine-mapping competition (0 multi-ancestry MESuSiE fine-mapped TMEM175 "
        "brain cis-pQTLs vs DGKQ PIP=0.9999), null lumbar/single-MN human replication, and ubiquitous "
        "Hu 2022 LyPAP lysosomal alkalinization liability (PMID:35750034)."
    ),
    "causal_vs_reactive_assessment": "CHR4P16_3_BRAIN_PWAS_AND_TDP43_SKIP_VS_DGKQ_COLOC_AND_LYPAP_WINDOW",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "CHR4P16_3_COLOC_SUSIE_TMEM175_VS_DGKQ_105BP_OVERLAP;"
        "UBIQUITOUS_LYPAP_H_LEAK_ALKALINIZATION_SAFETY_WINDOW;"
        "HUMAN_LUMBAR_CORD_AND_SINGLE_MN_PROTEIN_REPLICATION_GAP;"
        "TDP43_CRYPTIC_SKIP_POSTMORTEM_PENETRANCE_AND_LYSOSOMAL_PH_PD_BIOMARKER"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "TMEM175 (LyPAP) is placed in Tier 3 Exploratory Discovery strictly as a gated, unproven hypothesis "
        "balancing four convergent mechanistic signals against four unresolved fine-mapping, replication, "
        "and lysosomal-physiology hurdles: (1) Wingo et al. 2025 brain proteomics PWAS/SMR/PMR-Egger "
        "(PMID:40921788) calls stringent ALS causality uniquely for TMEM175 across chr4p16.3 (Table S11 "
        "PWAS Z=-4.2759, FDR=0.00590, SMR beta=-0.1309, SMR p=0.00261, HEIDI p=0.459; Table S14 PMR-Egger "
        "beta=-0.1231, P=1.47e-7, pleiotropy P=0.183), backed by lysosomal channel discovery (Cang et al. "
        "2015 PMID:26317472), Parkinson's lysosomal deficiency and alpha-synuclein pathology (Jinn et al. "
        "2017 PMID:28193887), p.M393T proton-leak loss-of-function (Hu et al. 2022 PMID:35750034), and "
        "high-resolution human open/closed cryo-EM homodimers PDB 7UNL (2.45 A, ILE46 CA-CA 10.80 A, "
        "ILE271 10.65 A) and PDB 7UNM (2.61 A, ILE46 10.30 A, ILE271 9.76 A, -0.89 A constriction; Oh et "
        "al. eLife 2022 PMID:35608336) plus AF-Q9BSA9-F1 (504 aa, Met393 pLDDT 95.19; gnomAD v4.1.1 "
        "pLI=1.065e-12, LOEUF=1.302, DepMap median +0.0115). (2) Recomputing Brown et al. 2022 human "
        "i3Neuron TDP-43 knockdown (DS_CRYPTIC, PMID:35197628) resolves 1 physical novel exon-skipping "
        "junction chr4:932540-951207(+) across 2 reciprocal MAJIQ LSV views (source dPSI=+0.1435, 0.001 "
        "to 0.167, source MAJIQ 'FDR'=5.40e-9; target dPSI=+0.1743, 0.001 to 0.199, source MAJIQ "
        "'FDR'=1.82e-10), splicing MANE Exon 1 directly to Exon 5 and skipping Exons 2-4 (321 nt total / "
        "290 nt CDS, excising the canonical Exon-2 ATG start codon and TM1/Ile46), paired with nominal "
        "Brown 2022 RNA-seq depletion (-0.1522, p=0.0184, padj=0.0701) and null acute Ribo-seq (+0.3802, "
        "p=0.3259, padj=0.9909). Four mandatory hurdles bar premature advancement: (1) TMEM175 carries "
        "0 multi-ancestry MESuSiE fine-mapped brain cis-pQTLs (Tables S3/S23, PIP>0.50) in Wingo 2025 "
        "whereas all four chr4p16.3 neighbors carry fine-mapped brain cis-pQTLs led by DGKQ (PIP=0.9999) "
        "and CPLX1 (PIP=0.9986); GENCODE v46 places TMEM175 13 intervening bp from GAK (14-bp coordinate "
        "delta) and 230 intervening bp from DGKQ (231-bp delta; with 258-bp GAK and 105-bp DGKQ overlaps "
        "in Ensembl GRCh38 extended UTRs), the cross-ND coloc.abf study (DOI:10.1186/s12920-026-02535-y) "
        "mapped ALS+PD to cerebellar DGKQ eQTL (PP=0.944) while DGKQ shows nominal Hop 2026 burden "
        "(P=0.0188 vs TMEM175 P=0.8222, PMID:41917433) and van Rheenen 2021 ALS GWAS alone (rs873786 "
        "minP=1.26e-7, PMID:34873335) is sub-genome-wide; (2) Hu et al. Cell 2022 (PMID:35750034) "
        "establishes TMEM175 as a ubiquitous proton-activated lysosomal H+ leak channel (LyPAP) expressed "
        ">=30 TPM in 6/10 critical GTEx v10 organs (>=10 TPM in 10/10, max 47.38 TPM), so indiscriminate "
        "systemic activation risks peripheral and CNS lysosomal alkalinization and cathepsin impairment; "
        "(3) human spinal/MN validation is null in glial-adjusted NYGC lumbar spinal cord bulk RNA-seq "
        "(beta=-0.1494, p=0.1190, q=0.2254), Barretto Visium Ventral Horn (p=0.0717), and Guise 2024 "
        "single-MN proteomics (not detected), with only glial-adjusted nominal sub-FDR NYGC cervical cord "
        "depletion (-0.2572, p=0.0366, q=0.0976, matched by neighbor IDUA p=0.0477); and (4) postmortem "
        "human spinal MN penetrance of the chr4:932540-951207(+) skip and an antemortem CSF lysosomal-pH "
        "pharmacodynamic biomarker remain unproven."
    ),
    "discriminating_next_test": (
        "(1) Execute multi-trait chr4p16.3 coloc.susie fine-mapping across ALS GWAS, human spinal/cortical "
        "cis-eQTLs, and brain cis-pQTLs explicitly separating TMEM175 from DGKQ (PIP=0.9999), GAK, IDUA, "
        "and CPLX1, paired with targeted RT-ddPCR and PRM proteomics quantifying chr4:932540-951207(+) "
        "skipping and full-length TMEM175 protein in postmortem sporadic ALS spinal motor neurons; "
        "(2) In human iPSC motor neurons under TDP-43 depletion, titrate TMEM175 restoration or allosteric "
        "channel activation across lysosomal pH (4.5-5.5), cathepsin B/D maturation, and autophagic flux "
        "with peripheral-organ counter-screens to prove a non-alkalinizing LyPAP therapeutic window "
        "(PMID:35750034) before any lead-chemistry nomination."
    ),
    "supporting_living_evidence_ids": "EV-LIV-019;EV-LIV-020",
    "analysis_run_id": "RUN-P4-045",
}

LIVING_V2160_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-019",
        "carbon_id": "L10",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-045",
        "source_type": "GENETICS_SPLICING_AND_STRUCTURAL_SYNTHESIS",
        "source_id_or_locator": (
            "DS_PDB_TMEM175_LYPAP;DS_CRYPTIC;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
            "PMID:26317472;PMID:28193887;PMID:35197628;PMID:35608336;PMID:40921788"
        ),
        "cohort_and_stratum": (
            "Wingo 2025 DLPFC brain PWAS/SMR/PMR-Egger, Brown 2022 i3Neuron TDP-43 KD RNA-seq/Ribo-seq/splicing, "
            "Oh 2022 human cryo-EM open PDB 7UNL / closed PDB 7UNM, and AlphaFold DB v6 AF-Q9BSA9-F1"
        ),
        "assay_and_contrast": (
            "TMEM175 brain PWAS/SMR causality, Brown 2022 novel exon-skipping chr4:932540-951207(+) (Exons 2-4) and "
            "DESeq2 RNA/Ribo-seq, and open-vs-closed ILE46/ILE271 pore-gate cryo-EM geometry"
        ),
        "effect_direction": "MIXED_BRAIN_PWAS_AND_TDP43_EXON_SKIP_WITH_RIBOSEQ_NULL",
        "effect_estimate": (
            "Wingo Table S11 PWAS Z=-4.2759 (FDR=0.00590, SMR beta=-0.1309 p=0.00261, HEIDI p=0.459; PMR-Egger P=1.47e-7); "
            "Brown chr4:932540-951207(+) Exon 1-to-5 skip (321 nt / 290 nt CDS, ATG/TM1 excised) source dPSI=+0.1435 / "
            "target dPSI=+0.1743; RNA-seq log2FC=-0.1522 (p=0.0184, padj=0.0701); Ribo-seq +0.3802 (p=0.3259); "
            "PDB 7UNL->7UNM ILE271 10.65->9.76 A (-0.89 A); AF Met393 pLDDT 95.19"
        ),
        "p_value": "0.0184",
        "fdr_or_adjusted_p": "0.0701",
        "sample_size_n": "",
        "epistemic_weight": "MODERATE_QTL_AND_IN_VITRO_SPLICING_UNPROVEN_IN_HUMAN_MN",
        "notes": (
            "Structured p-values bound strictly to Brown 2022 Suppl. Data 12 DESeq2 RNA-seq (p=0.0184, padj=0.0701); "
            "Suppl. Data 11 reciprocal source/target LSVs capture 1 physical exon-skipping junction chr4:932540-951207(+)."
        ),
    },
    {
        "evidence_id": "EV-LIV-020",
        "carbon_id": "L10",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-045",
        "source_type": "SAFETY_LYPAP_AND_FINE_MAPPING_HURDLE",
        "source_id_or_locator": (
            "DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;PMID:34873335;PMID:35750034;"
            "PMID:40921788;PMID:41917433;DOI:10.1186/s12920-026-02535-y"
        ),
        "cohort_and_stratum": (
            "chr4p16.3 5-gene locus (TMEM175/DGKQ/GAK/IDUA/CPLX1), GTEx v10 10 critical organs, "
            "glial-adjusted NYGC lumbar/cervical cord RNA-seq, Barretto Visium, Guise single-MN proteomics, and Hu 2022 LyPAP"
        ),
        "assay_and_contrast": (
            "chr4p16.3 cis-pQTL/eQTL fine-mapping competition, ubiquitous LyPAP H+-leak expression, "
            "and uniform human spinal cord/MN replication audit"
        ),
        "effect_direction": "CONFOUNDED_LOCUS_COMPETITION_AND_LYPAP_SAFETY_CEILING",
        "effect_estimate": (
            "0 multi-ancestry MESuSiE fine-mapped TMEM175 brain cis-pQTLs (Tables S3/S23) vs DGKQ PIP=0.9999 & "
            "CPLX1 PIP=0.9986; cerebellar DGKQ coloc PP=0.944; van Rheenen rs873786 minP=1.26e-7; Hop TMEM175 P=0.8222 "
            "vs DGKQ P=0.0188; glial-adjusted NYGC lumbar -0.1494 p=0.1190 (cervical -0.2572 p=0.0366, q=0.0976); "
            "GTEx v10 >=30 TPM in 6/10 critical organs (max 47.38)"
        ),
        "p_value": "",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "",
        "epistemic_weight": "HIGH_DECISION_GATING_HURDLE",
        "notes": (
            "Mandatory chr4p16.3 coloc.susie and Hu 2022 LyPAP lysosomal pH-window kill-switches bound to EALS-062."
        ),
    },
]

LIVING_V2160_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-019",
        "analysis_run_id": "RUN-P4-045",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "in_vitro_perturbation_replicate",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "Primary contrast: Brown 2022 Suppl. Data 12 human i3Neuron TDP-43 KD vs Control TMEM175 DESeq2 RNA "
            "(DS_CRYPTIC), paired with Suppl. Data 11 chr4:932540-951207(+) reciprocal source/target LSVs (Exons 2-4 skip), "
            "Suppl. Data 13 Ribo-seq, Wingo 2025 brain PWAS/SMR/HEIDI/PMR-Egger, and cryo-EM PDB 7UNL vs 7UNM"
        ),
        "model_formula_or_test": (
            "Published Brown 2022 DESeq2 Wald test & BH-FDR (Suppl. Data 12, PMID:35197628) paired with "
            "deterministic mmCIF PDB 7UNL/7UNM/AF-Q9BSA9-F1 parsing, GENCODE v46 exon indexing, and "
            "Wingo 2025 PWAS/SMR/HEIDI summary verification"
        ),
        "effect_metric": "deseq2_log2FC_dPSI_pwas_Z_and_mmCIF_pore_distance",
        "effect_estimate": (
            "Brown Suppl. Data 12 RNA log2FC=-0.1522 (p=0.0184, padj=0.0701); Suppl. Data 11 chr4:932540-951207(+) "
            "Exon 1-to-5 skip (321 nt / 290 nt CDS, ATG/TM1 excised) source dPSI=+0.1435 (source MAJIQ 'FDR'=5.40e-9) / "
            "target dPSI=+0.1743 (source MAJIQ 'FDR'=1.82e-10); Suppl. Data 13 Ribo-seq +0.3802 (p=0.3259, padj=0.9909); "
            "Wingo Table S11 PWAS Z=-4.2759 (FDR=0.00590, SMR beta=-0.1309 p=0.00261, HEIDI p=0.459; PMR-Egger P=1.47e-7); "
            "PDB 7UNL open ILE271 10.65 A vs 7UNM closed 9.76 A (-0.89 A)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "0.0184",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "0.0701",
        "multiple_testing_family": "Transcriptome-wide Brown 2022 Suppl. Data 12 DESeq2 BH-FDR (PMID:35197628)",
        "missingness_or_exclusion_rule": (
            "Structured p-values strictly bound to Brown 2022 Suppl. Data 12 DESeq2 (n_statistical_units and "
            "n_unique_donors left blank matching EV-LIV-015/017); acute Suppl. Data 13 Ribo-seq null (+0.3802, "
            "padj=0.9909) co-reported alongside reciprocal source/target MAJIQ LSV views"
        ),
        "overlap_group_id": "OVL_IN_VITRO_TDP43_KD",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_045_v2160_dec2026_catalysts_and_tmem175_eval.json",
    },
    {
        "evidence_id": "EV-LIV-020",
        "analysis_run_id": "RUN-P4-045",
        "inference_class": "DESCRIPTIVE_PK_OR_3D_MEASUREMENT",
        "statistical_unit": "multi_cohort_locus_finemapping_and_safety_synthesis",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "chr4p16.3 5-gene fine-mapping competition (TMEM175 vs DGKQ/GAK/IDUA/CPLX1), GENCODE v46 vs "
            "Ensembl extended-UTR proximity, glial-adjusted NYGC lumbar/cervical RNA-seq & Barretto Visium nulls, "
            "and GTEx v10 ubiquitous LyPAP critical-organ expression (Hu 2022 PMID:35750034)"
        ),
        "model_formula_or_test": (
            "Deterministic GENCODE v46 gene-span and gnomAD v4.1.1 parsing paired with multi-cohort "
            "Wingo brain pQTL PIP, cross-ND coloc.abf, NYGC HC3 OLS, and GTEx v10 TPM safety bounds"
        ),
        "effect_metric": "pqtl_PIP_coloc_PP_gwas_minP_hc3_beta_and_gtex_tpm",
        "effect_estimate": (
            "TMEM175 0 multi-ancestry MESuSiE fine-mapped brain cis-pQTLs (Tables S3/S23) vs DGKQ PIP=0.9999 & "
            "CPLX1 PIP=0.9986; cerebellar DGKQ coloc PP=0.944 (DOI:10.1186/s12920-026-02535-y); GENCODE v46 "
            "13 intervening bp (GAK, 14-bp delta) / 230 intervening bp (DGKQ, 231-bp delta) vs Ensembl "
            "258-bp/105-bp UTR overlaps; van Rheenen rs873786 minP=1.26e-7; glial-adjusted NYGC lumbar "
            "-0.1494 p=0.1190 (cervical -0.2572 p=0.0366, q=0.0976); GTEx v10 >=30 TPM in 6/10 critical organs (max 47.38)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": (
            "Multi-cohort locus fine-mapping, replication, and LyPAP safety synthesis "
            "(frequentist scalars left blank to prevent cross-cohort mixing)"
        ),
        "missingness_or_exclusion_rule": (
            "Frequentist scalar columns left blank matching EV-LIV-016/018; chr4p16.3 DGKQ competition, "
            "null lumbar/Visium/Guise replication, and Hu 2022 LyPAP alkalinization risk tracked as mandatory hurdles"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_045_v2160_dec2026_catalysts_and_tmem175_eval.json",
    },
]

# Prospective active-portfolio cell overrides (zero diff on all frozen historical CSVs)
V2160_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C018": {
        "scientific_actionability_tier": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
        "key_quantitative_anchor_append": (
            " Complement Clinical Sweep & Tier 4 Parking (RUN-P4-045): Peer-reviewed MERIDIAN Phase 2 C3 "
            "null (PMID:43183117; N=249 total: 169 pegcetacoplan vs 80 placebo) completes a 3/3 systemic "
            "complement ALS trial failure sweep alongside ravulizumab and zilucoplan, parking EALS-018 "
            "symmetrically in Tier 4 alongside EALS-047 (PMX 205) while preserving unproven status and "
            "requiring CNS target-engagement and protective-clearance safety verification."
        ),
    },
    "C024": {
        "key_quantitative_anchor_append": (
            " Peer-Reviewed MERIDIAN Confirmation (RUN-P4-045): Maragakis et al. Dec 2026 (PMID:43183117; "
            "N=249 total: 169 pegcetacoplan vs 80 placebo, 2:1; CAFS null) permanently reinforces "
            "clinical futility on EALS-024."
        ),
    },
    "DN-14": {
        "key_quantitative_anchor_append": (
            " Peer-Reviewed MERIDIAN Complement Context (RUN-P4-045): MERIDIAN Phase 2 C3 futility "
            "(PMID:43183117; N=249: 169 active vs 80 placebo) reinforces both CNS exposure requirements "
            "and protective-clearance bounds on parked Tier 4 EALS-047 (aligned symmetrically with EALS-018)."
        ),
    },
    "C010": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Regulatory Status Note (RUN-P4-045): KA-2301 PMDA clinical trial notification "
            "filing without new blinded randomized ALS efficacy data does not alter EALS-010 exclusion."
        ),
    },
    "C001": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Clinical & Splicing Context (RUN-P4-045): MAGNET lithium null confirms UNC13A "
            "genotype risk is not rescued by lithium repurposing; DEVOTE extension NCT04729907 (N=115) "
            "adds IT steric-ASO safety calibration; van Zuiden Nature 2026 (PMID:43199574; bioRxiv 20-RBP "
            "list DOI:10.1101/2025.04.20.648873) maps co-sequestered SRSF1/2/4/5/6 enhancers alongside "
            "Doyle TDP-43-independent neuronal senescence spatial proteomics (DOI:10.64898/2026.08.28.747944)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Trial & RBP Context (RUN-P4-045): QRL-201/CONQUR remains without a posted Phase 3 "
            "NCT as of Dec 2026; DEVOTE extension NCT04729907 (N=115) and salanersen NCT07444476 add IT "
            "steric-ASO safety context alongside van Zuiden Nature 2026 CPSF7/SRSF co-sequestration "
            "(PMID:43199574; bioRxiv DOI:10.1101/2025.04.20.648873)."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Dec 2026 RBP, Reanalysis & Specificity Context (RUN-P4-045): van Zuiden Nature 2026 "
            "(PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873) maps co-sequestered "
            "SRSF1/2/4/5/6 enhancers while Window #5 ISS factors HNRNPA1 and HNRNPA2B1 are absent from the "
            "20-RBP preprint list; Research Square rs-11909606 (DOI:10.21203/rs.3.rs-11909606/v1, n=15) adds "
            "zero net-new donors; and DEVOTE NCT04729907 plus KIF5A hyperexcitability preprint "
            "(DOI:10.1101/2025.10.31.685813) add safety and specificity comparators."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Bioenergetic Comparator Sync (RUN-P4-045): Updated CNM-Au8 registry dates "
            "(NCT04414345, NCT05299658) logged strictly as bioenergetic comparators while ANZCTR "
            "SIR2501/NB-9402 entries remain gate-blocked unverified."
        ),
    },
    "S07": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Immune & Co-Pathology Context (RUN-P4-045): RAP-ALS secondary immune analysis "
            "(following Mandrioli PMID:37591957), Treg/HLA-DR profiling (DOI:10.1101/2025.08.26.672381), "
            "and Kasper 2026 Alzheimer Abeta co-pathology stratification (PMID:42112660) leave the "
            "pre-Phase-3 CLSI EP09c pNfH bridging hurdle unchanged."
        ),
    },
    "L05": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Literature Classification Note (RUN-P4-045): Corti et al. Brain 2026 "
            "(PMID:43150867) logged strictly as a narrative review article (zero impact on tier or hurdles)."
        ),
    },
    "L06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 STING-Autophagy Polarity Guardrail (RUN-P4-045): PDB 23QZ C92 proton-channel-blocking "
            "STING agonist (Banerjee 2026 PMID:42336656) plus PFN1-regulated protective cGAS-STING ER-phagy "
            "(DOI:10.64898/2026.12.10.773009) and UBQLN2 mtDNA mitophagy (DOI:10.64898/2026.12.11.773339) "
            "preprints tighten the neuron-versus-microglia TBK1 polarity boundary."
        ),
    },
    "C014": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Nuclear-Envelope Context (RUN-P4-045): Frontiers PFN1-SUN1 interaction report "
            "(DOI:10.3389/fcell.2026.2017258) scoped strictly to HEK293 and mouse models (zero human "
            "postmortem ALS CNS replication), leaving ESCRT-III/CHMP7 bounds unchanged."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " Dec 2026 C9/sEV & LATE-AD Biomarker Guardrails (RUN-P4-045): Microglial C9orf72-SMCR8 RAB5 GAP "
            "restraining RAB27A sEV release preprint (DOI:10.64898/2026.12.08.771807; primary ARF GAP with ~10x "
            "weaker RAB8A in Su 2020/2021 PMID:32848248/PMID:34145292 vs RAB8A/11A GAP in Tang 2020 PMID:32303654) "
            "flags sporadic sEV confounding; WRAP AAIC 2026 conference abstract (PMID:43184217; 32/112 [28.6%] "
            "at-risk participants ever CSF HDGFL2 positive across 68/256 samples) adds a LATE/AD specificity firewall "
            "alongside Cas12a (PMID:43190383) and dCas9-Dnmt3a (DOI:10.64898/2026.12.11.773356) C9-editing watches."
        ),
    },
    "C022": {
        "key_quantitative_anchor_append": (
            " Dec 2026 RBP Co-Sequestration Context (RUN-P4-045): van Zuiden Nature 2026 (PMID:43199574; "
            "bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873) identifies co-sequestered mature-MN paralog "
            "PTBP2 (while PTBP1 is absent from the 20-RBP preprint list), informing DNAJB2 cytosolic-isoform "
            "splicing watch."
        ),
    },
    "L03": {
        "key_quantitative_anchor_append": (
            " Dec 2026 WRC Partner Companion Link (RUN-P4-045): Kanagawa 2026 (PMID:43166555) WRC partner "
            "NCKAP1 (DepMap -0.4662; 0 Brown cryptic junctions) routed strictly as an obligate subunit "
            "companion to EALS-055 alongside van Zuiden Nature 2026 (PMID:43199574)."
        ),
    },
    "DN-04": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Paralog Co-Sequestration Context (RUN-P4-045): van Zuiden Nature 2026 "
            "(PMID:43199574; bioRxiv alphabetical 20-RBP list DOI:10.1101/2025.04.20.648873; final Nature "
            "tables paywalled) identifies paralog CELF1 among 20 co-sequestered RBPs in cytoplasmic TDP-43 "
            "condensates, strengthening paralog-compensation context on EALS-037."
        ),
    },
    "L01": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Structure & Translational-Derepression Firewall (RUN-P4-045): PDB 23QZ C92 "
            "(Banerjee 2026 PMID:42336656) is a proton-channel-blocking STING agonist (opposite polarity "
            "to cGAS inhibition); TIA1 p.P362L cGAS 3'-UTR translational derepression (PMID:43199567; "
            "confirming RNA-to-protein decoupling) is balanced against PFN1-regulated protective cGAS-STING "
            "ER-phagy (DOI:10.64898/2026.12.10.773009)."
        ),
    },
    "C020": {
        "key_quantitative_anchor_append": (
            " Dec 2026 ClC-7 Mechanistic Genetic Flip-Side (RUN-P4-045): Hilton 2026 (PMID:43161380) "
            "shows PI(3,5)P2 tonically inhibits lysosomal ClC-7 (CLCN7); PI(3,5)P2 depletion via chronic "
            "PIKfyve inhibition de-inhibits ClC-7, phenocopying human dominant CLCN7 GoF p.Tyr715Cys HOD "
            "syndrome (Nicoli 2019 PMID:31155284: lysosomal hyperacidification and giant vacuolation)."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " Dec 2026 JAK1 Structural Comparator (RUN-P4-045): 1.90 A human JAK1 JH1+Zemprocitinib "
            "(PDB 47NH; vs 6N7A RMSD 0.806 A, Wager MPO 5.411, TPSA 92.67 A^2, 0 ALS trials) added as "
            "a bounded structural comparator under whole-blood TYK2/JAK1 selectivity bounds."
        ),
    },
    "C005": {
        "key_quantitative_anchor_append": (
            " Dec 2026 NPTX2 & KIF5A Specificity Calibration (RUN-P4-045): NPTX2 CSF reduction "
            "(Trautwig DIA -0.3332 p=4.60e-4) remains unproven for prognosis (Essen n=41/11 MDE80=0.97 SD, "
            "within-ALS slope MDE80 |r|=0.4179; Pan 2026 UKB ST7 pre-diagnostic plasma null p=0.1890, "
            "FDR=1.00, PMID:42698373; AAIC conference abstracts: CSF ALLFTD PMID:43183387 and blood-based "
            "BIOMIND DOI:10.1002/alz71967_000914 [PMC13879796]), while KIF5A preprint (DOI:10.1101/2025.10.31.685813) adds a "
            "non-TDP-43 excitability comparator."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Cross-Biofluid Biomarker Firewall (RUN-P4-045): Quarantines Research Square "
            "rs-11874900 (DOI:10.21203/rs.3.rs-11874900/v1, opposite-sign CHI3L1 control failure), "
            "logs Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) behind an ocular-surface/bulbar reverse-causation "
            "firewall, and links large-cohort NfL observational trial NCT06201650 (N=6,000)."
        ),
    },
    "DN-10": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Reanalysis & Biofluid Firewall (RUN-P4-045): Flags Research Square rs-11909606 "
            "(DOI:10.21203/rs.3.rs-11909606/v1, n=15) as a zero-new-donor secondary reanalysis and gates "
            "Tear NULISA (PMID:43166386) behind an ocular-surface reverse-causation firewall."
        ),
    },
    "DN-11": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Reanalysis & Biofluid Firewall (RUN-P4-045): Flags Research Square rs-11909606 "
            "(DOI:10.21203/rs.3.rs-11909606/v1, n=15) as zero-new-donor reanalysis, confirms unique "
            "DIA-NN protein group Q8N608 in Dellar 2024 CSF, and gates Tear NULISA (PMID:43166386)."
        ),
    },
    "DN-12": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Cross-Biofluid Firewall (RUN-P4-045): Gates Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) "
            "behind an ocular-surface/bulbar reverse-causation firewall relative to CSF CFL1."
        ),
    },
}
