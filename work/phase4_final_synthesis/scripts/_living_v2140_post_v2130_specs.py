"""Specifications for ExploreALS v2.14.0 Living-Evidence Option-2 Target Intakes EALS-060 (L08, ACTL6B)
and EALS-061 (L09, INSR)."""
from __future__ import annotations

RUN_P4_042_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-042",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/43a_refresh_citations_lock_v2140.py;"
        "work/phase4_final_synthesis/scripts/43b_v2140_actl6b_insr_and_orbital_eval.py;"
        "work/phase4_final_synthesis/scripts/43_register_living_intake_v2140.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;schemas/dataset_files_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_042_v2140_actl6b_insr_and_orbital_eval.json;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/statistical_models_and_contrasts.csv;registries/datasets_manifest.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv"
    ),
    "datasets_used": (
        "DS_PDB_ACTL6B_BAF;DS_PDB_INSR_IRA;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;"
        "DS_CRYPTIC;DS029_SPILL;DS_GSE296716_SLAMSEQ;DS_PXD058981_SCIALO;DS_GSE190442_YADAV"
    ),
    "tools_and_skills_used": (
        "pdb-database;alphafold-database-fetch-and-analyze;gnomad-database;gtex-database;"
        "clinical-trials-database;pubmed-database;carbon_als.mmcif_parser;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-17T14:55:00Z",
    "summary": (
        "Executed v2.14.0 oculomotor-versus-spinal TDP-43 cryptic-splicing, trophic, excitability, and "
        "safety-firewall synthesis, staging two Tier-A structural datasets DS_PDB_ACTL6B_BAF "
        "(AlphaFold DB v6 AF-O94805-F1 mean pLDDT 91.01 plus paralog ACTL6A cryo-EM PDB 9UXC 2.74 Å, "
        "PMID:41657245; 0 experimental human ACTL6B PDB entries) and DS_PDB_INSR_IRA (PDB 8VJB 3.60 Å "
        "cryo-EM human neuronal INSR-A dimer + four IGF-2 chains, +27 signal-peptide offset, PMID:38521788), "
        "registering net-new single-gene candidates ACTL6B (EALS-060, ENSG00000077080, Tier 3 Exploratory "
        "Discovery, 4 hurdles) and INSR (EALS-061, ENSG00000171105, Tier 3 Exploratory Discovery, 4 hurdles; "
        "59 to 61 hypotheses; 0 tier or verdict changes to EALS-001 through EALS-059 and 0 diffs on "
        "historical archive tables), and logging four atomic Living Research Log entries "
        "(UPD-2026-12-17-01..04; 154 total log entries; 1,191 PMIDs [+26 net-new], 1,063 DOIs [+26], "
        "284 ClinicalTrials.gov records [+6: NCT00068913, NCT00690118, NCT00954642, NCT04903509, "
        "NCT05021991, NCT05122650] / 309 total studies; 68 datasets; 0 retractions). Verified GENCODE v46 "
        "ACTL6B 69-nt Phase-0 in-frame cryptic exon chr7:100650575-100650643(-) between Exons 4 and 5 "
        "(+23 aa after Pro123 pLDDT 96.38; paralog Trp128 6.924 Å to ATP in PDB 9UXC), Brown 2022 "
        "MOESM11/12/13 (dPSI=+0.395/+0.426, RNA -0.544 adjusted p=6.18e-27), GSE296716 12h total RNA "
        "readcount log2FC=-0.982, Kozareva 2025 preprint i3N protein -1.702 (adj. p=3.22e-7) and Scialo "
        "2025 Neuron PXD058981 (-0.9165 KD n=2 vs 3; -1.0055 seeded n=3 vs 3) with reciprocal ACTL6A +0.882 "
        "swap, NYGC M1 74/174 (42.5%) vs 5/32 (15.6%) covariate-adjusted OR=4.059 p=0.00946, Koide 2026 "
        "RT-qPCR 3.85x p=0.0303, and Roche WO2023104693 ASO FTO preemption; verified GENCODE v46 INSR "
        "112-nt Phase-1 frameshift cryptic exon chr19:7169720-7169831(-) between Exons 6 and 7 (TGA PTC at "
        "codon 500, 2,409/2,406 nt upstream of last EJC, PDB 8VJB Ser467; Brown i3N 0/123 Exon-11-inclusion "
        "[INSR-B] reads = 100% Exon-11-skipping INSR-A), Brown MOESM11/12/13 (dPSI=+0.506, RNA -0.651 "
        "adjusted p=2.89e-23, Ribo-seq -1.298 p=0.0077 adjusted p=0.211 vs IGF1R +0.750 p=0.0026), "
        "GSE296716 12h total RNA readcount log2FC=-1.589 (12h NTR saturated 0.970 to 0.955), NYGC M1 "
        "42/174 (24.1%) vs 1/32 (3.1%) covariate-adjusted OR=11.337 p=0.0198, Spillman 2026 C9-FTD "
        "synaptosome -0.389 nominal p=0.0110 BH-adjusted p=0.2336, lumbar control 9/44 (20.5%) acceptor-only "
        "background with 9.2x spinal INSR-B ratio, and UCL Business WO2023237638A1 U7 prior art; and "
        "logged orbital excitability/trophic IGF2 LCM unmasking plus non-splicing vulnerability safety "
        "limits and CSF biomarker watches."
    ),
}

LIVING_CANDIDATE_L08: dict[str, str] = {
    "living_id": "L08",
    "origin_subcohort": "TDP43_CRYPTIC_SPLICING",
    "gene_or_drug": "ACTL6B",
    "candidate_type": "GENE_CIS_SPLICE",
    "primary_modality_specific": "FTO_Differentiated_ACTL6B_Cryptic_Exon_Splice_Rescue_Pre_Mechanism_Gate",
    "mechanism_summary": (
        "Neuron-specific SWI/SNF (nBAF) chromatin-remodeling subunit ACTL6B (BAF53b; ENSG00000077080, "
        "chr7 minus strand, MANE Select ENST00000160382.10, 14 exons, 426 aa, UniProt O94805; ultra-CNS-"
        "restricted with GTEx BA9 66.83 vs Heart 0.00 and Kidney 0.01 TPM; Yadav spinal MN 27.24 CPM, "
        "4.26x all-10 non-neuronal max [Lymphocytes 6.01, OPC 4.85] and 14.99x mature glia/vascular max). "
        "Nuclear TDP-43 depletion induces a 69-nt Phase-0 in-frame cryptic cassette exon "
        "chr7:100650575-100650643(-) between MANE Exon 4 and Exon 5 (pre-CE CDS 369 nt), inserting 23 "
        "residues strictly after Pro123 (AF-O94805-F1 Pro123 pLDDT 96.38 / Trp124 pLDDT 95.88; 0 human "
        "ACTL6B PDBs; paralog ACTL6A cryo-EM PDB 9UXC 2.74 Å PMID:41657245 places conserved Trp128 "
        "6.924 Å from ATP). Induces severe neuronal protein collapse (Kozareva 2025 preprint i3N -1.702 "
        "log2FC, adj. p=3.22e-7, exceeding STMN2 -1.309) and replicates in human ALS motor cortex (NYGC "
        "M1 42.5% vs 15.6%, covariate-adjusted OR=4.059; Koide 2026 RT-qPCR 3.85x), but is gated by Roche ASO patent "
        "WO2023104693, non-TDP-43 baseline leakiness, reciprocal ACTL6A +0.882 subunit-swap biology, "
        "and paralog selectivity."
    ),
    "causal_vs_reactive_assessment": "TDP43_INFRAME_CRYPTIC_EXON_PROTEIN_COLLAPSE_VS_ACTL6A_SWAP_AND_FTO_PREEMPTION",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "ROCHE_WO2023104693_ASO_FTO_PREEMPTION;"
        "NON_TDP43_BASELINE_LEAKINESS_AND_FLAT_BULK_POSTMORTEM_PROTEIN;"
        "DEPLETION_VS_DOMINANT_NEGATIVE_23AA_AND_ACTL6A_SUBUNIT_SWAP_RIVAL;"
        "PARALOG_SELECTIVITY_SPARING_ESSENTIAL_ACTL6A"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "ACTL6B combines replicated human postmortem TDP-43 cryptic splicing, ultra-CNS-restricted "
        "expression (GTEx BA9 66.83, Heart 0.00, Kidney 0.01, Muscle 0.00 TPM; Yadav spinal MN 27.24 CPM, "
        "4.26x all-10 non-neuronal max [Lymphocytes 6.01, OPC 4.85] and 14.99x mature glia/vascular with "
        "+0.5 pseudocount; oculomotor-enriched recount3 G026 +2.66 q=0.038, "
        "GSE93939 author counts +1.63), and the sharpest neuronal TDP-43-depletion protein drop among "
        "new exploratory targets: (1) GENCODE v46 ENST00000160382.10 verifies that 69-nt cryptic exon "
        "chr7:100650575-100650643(-) sits between Exon 4 (100655019-100655119) and Exon 5 "
        "(100650038-100650135) after 369 nt of Phase-0 CDS, inserting 23 in-frame residues after Pro123 "
        "(AF-O94805-F1 mean pLDDT 91.01, Pro123 96.38, Trp124 95.88; paralog ACTL6A PDB 9UXC 2.74 Å "
        "PMID:41657245 places conserved ALA126-PRO127-TRP128-ASN129 6.924 Å from ATP and 14.793-16.947 Å "
        "from SMARCA4). (2) Brown 2022 (DS_CRYPTIC, PMID:35197628) detects robust Ex4-CE/CE-Ex5 splicing "
        "(MOESM11 dPSI=+0.3946/+0.4262, source MAJIQ 'FDR'=1.47e-20/1.36e-19; MOESM11 prints a merged 88-nt "
        "[89-nt 1-based] span absorbing a 2.2% minor upstream 3'SS 100650663 adjacent to the dominant 69-nt "
        "exon), RNA loss (MOESM12 log2FC=-0.544, p=4.67e-29, adjusted p=6.18e-27), and nominal Ribo-seq decline "
        "(MOESM13 -0.529, p=0.0025, adjusted p=0.097), matched by GSE296716 12h total RNA readcount log2FC "
        "(-0.982; delta NTR +0.060; mechanism of total mRNA drop despite 0 internal PTCs in the dominant 69-nt "
        "exon remains unresolved across transcriptional ACTL6A/nBAF autoregulation, nuclear retention, or minor-isoform "
        "NMD) and direct neuronal protein collapse in Kozareva 2025 preprint i3Neurons (PMID:41256508, -1.702 log2FC, "
        "adj. p=3.22e-7, exceeding STMN2 -1.309) and peer-reviewed Scialo 2025 Neuron PXD058981 (PMID:40157355, "
        "DS_PXD058981_SCIALO: TDP-43 KD -0.9165 n=2 vs 3; seeded TDP-43 -1.0055 n=3 vs 3). (3) Human postmortem "
        "ALS motor cortex replicates ACTL6B cryptic inclusion in NYGC M1 (74/174 [42.5%] ALS-TDP vs 5/32 [15.6%] "
        "controls, Fisher p=0.00497, covariate-adjusted OR=4.059 p=0.00946; 0/7 M1 SOD1/FUS; 0/44 healthy lumbar "
        "controls), Liu 2019 FANS (4/4 pairs with >=1 denominator read, 0% to 90.9%, paired t p=0.00213, exact "
        "Wilcoxon p=0.125, PMID:31042469), Koide 2026 RT-qPCR (3.85x, p=0.0303, PMID:41121980), and Spillman 2026 "
        "homogenate RNA (-0.498, nominal p=0.0355, adjusted p=0.306; homogenate protein -0.327 p=0.0953, "
        "BH-adjusted p=0.322, DS029_SPILL PMID:42789089). Four unresolved "
        "hurdles bar premature advancement: (1) Roche patent WO2023104693 (PCT/EP2022/084365) preempts "
        "canonical steric-blocking ASO FTO; (2) NYGC Frontal SOD1/FUS (2/5 = 40.0%) and M1 controls "
        "(15.6%) show non-TDP-43 baseline leakiness while bulk postmortem C9-FTLD (-0.091 p=0.64) and "
        "Miedema 2025 FTLD-TDP-C (0.000 p=1.0, PMID:40713859) proteins are flat; (3) Bell 2019 "
        "(PMID:31031012) separates recessive LoF DEE76 (gnomAD v4.1.1 pLI=6.99e-13, LOEUF=0.964, "
        "missense Z=3.96, 57 ClinVar P/LP) from dominant-negative missense IDDCA, leaving proteasome "
        "depletion versus +23-aa dominant-negative nBAF incorporation and reciprocal ACTL6A protein "
        "upregulation (+0.882 q=3.33e-6 in glia-free i3N; +0.933 q=0.0139 C9-FTLD; Spillman MOESM2 RNA "
        "+0.686 p=0.0072) unresolved; and (4) rescue must strictly spare ubiquitously essential paralog "
        "ACTL6A (gnomAD v4.1.1 pLI=1.000, LOEUF=0.178, missense Z=4.50)."
    ),
    "discriminating_next_test": (
        "(1) Resolve in TDP-43-depleted human iPSC motor neurons whether ACTL6B 69-nt inclusion acts "
        "via proteasome-mediated BAF53b depletion (DEE76 phenocopy) or dominant-negative +23-aa nBAF "
        "complex incorporation (IDDCA phenocopy) via targeted proteomics/co-IP and test whether "
        "reciprocal ACTL6A (+0.882) upregulation compensates or drives neuronal dedifferentiation; "
        "(2) Map FTO-differentiated splice-rescue modalities (non-Roche-overlapping regulatory windows, "
        "small-molecule splicing modulators, or engineered U7 snRNA) with strict counter-screening "
        "against essential paralog ACTL6A (LOEUF=0.178) and baseline leakiness in TDP-43-intact neurons."
    ),
    "supporting_living_evidence_ids": "EV-LIV-015;EV-LIV-016",
    "analysis_run_id": "RUN-P4-042",
}

LIVING_CANDIDATE_L09: dict[str, str] = {
    "living_id": "L09",
    "origin_subcohort": "TDP43_CRYPTIC_SPLICING",
    "gene_or_drug": "INSR",
    "candidate_type": "GENE_CIS_SPLICE",
    "primary_modality_specific": "Motor_Neuron_Specific_INSR_CE_Splice_Rescue_Pre_Spinal_Origin_Gate",
    "mechanism_summary": (
        "Insulin receptor INSR (ENSG00000171105, chr19 minus strand, MANE Select ENST00000302850.10, "
        "22 exons, 1,382 aa INSR-B; neuronal short isoform INSR-A ENST00000341500, 21 exons skipping "
        "36-bp Exon 11 chr19:7150497-7150532(-), UniProt P06213-2, 1,370 aa; high-affinity receptor for "
        "both insulin and paracrine IGF-2 resolved in 3.60 Å cryo-EM PDB 8VJB PMID:38521788). Nuclear "
        "TDP-43 loss induces a 112-nt Phase-1 frameshift cryptic exon chr19:7169720-7169831(-) between "
        "MANE Exon 6 and Exon 7 (pre-CE CDS 1,483 nt), introducing a TGA stop at codon 500 (2,409/2,406 nt "
        "upstream of the last EJC -> canonical NMD, truncating at PDB 8VJB Ser467 prior to the "
        "transmembrane and tyrosine-kinase domains). Replicates in NYGC ALS motor cortex (24.1% vs 3.1%, "
        "covariate-adjusted OR=11.337) and Liu 2019 FANS (7/7 pairs), but is strictly gated by constitutive 20.5% "
        "acceptor-only background in healthy lumbar spinal cord (9/44 controls, 9.2x spinal INSR-B ratio), "
        "ubiquitous metabolic/endothelial expression, reciprocal IGF1R upregulation, and UCL U7 prior art."
    ),
    "causal_vs_reactive_assessment": "TDP43_NMD_INSRA_TROPHIC_LOSS_VS_LUMBAR_CONTROL_BACKGROUND_AND_IGF1R_BUFFER",
    "epistemic_state": "UNPROVEN_UNTESTED",
    "decision": "KEEP_EXPLORATORY_UNPROVEN",
    "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
    "next_gate_experimental_class": "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE",
    "primary_evidence_basis": "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING",
    "model_prior_dependency": "NONE",
    "unsolved_hurdle_count": "4",
    "unsolved_hurdles_structured": (
        "CONSTITUTIVE_HEALTHY_LUMBAR_ACCEPTOR_BACKGROUND_AND_9X_SPINAL_INSRB;"
        "UBIQUITOUS_METABOLIC_ENDOTHELIAL_TOXICITY_AND_NO_FDR_MN_PROTEIN_PROOF;"
        "RECIPROCAL_IGF1R_UPREGULATION_BUFFERING_RIVAL;"
        "UCL_WO2023237638A1_U7_SNRNA_PRIOR_ART"
    ),
    "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
    "factual_justification": (
        "INSR provides a direct molecular bridge between nuclear TDP-43 cryptic splicing and neurotrophic "
        "insulin/IGF-2 signaling via the constitutively neuron-dominant short isoform INSR-A (Brown "
        "i3Neurons 0/123 Exon-11-inclusion [INSR-B] reads = 100% Exon-11-skipping INSR-A [89 Ctrl + 34 KD]; "
        "3.60 Å cryo-EM PDB 8VJB PMID:38521788 resolves "
        "symmetric INSR-A dimers Chains A/B [+27 signal-peptide offset from preproreceptor; mature His1 = "
        "His28] bound symmetrically to four IGF-2 chains C/D/E/F with Site-1 chains D/F making 10-13 "
        "contacts <=4.0 Å across both protomers): (1) GENCODE v46 ENST00000302850.10 confirms that "
        "112-nt cryptic exon chr19:7169720-7169831(-) sits between Exon 6 (7170537-7170751) and Exon 7 "
        "(7167968-7168094) after 1,483 nt of Phase-1 CDS, generating 5 novel residues plus a TGA PTC at "
        "1-based codon 500 located 2,409 nt (5'-start) / 2,406 nt (3'-end) upstream of the last EJC "
        "(truncating at PDB 8VJB Ser467, 23.50 Å from IGF-2 chain F, ahead of the transmembrane "
        "and tyrosine-kinase domains; SMG1-11j NMD sensitivity logged in UPD-2026-12-04-05). (2) Brown "
        "2022 (DS_CRYPTIC, PMID:35197628) measures strong cryptic splicing (MOESM11 dPSI=+0.5062, "
        "0.4% to 51.9%, source MAJIQ 'FDR'=1.40e-13), mRNA loss (MOESM12 -0.651, p=2.61e-25, "
        "adjusted p=2.89e-23), and nominal Ribo-seq depletion (MOESM13 -1.298, p=0.0077, adjusted p=0.211, "
        "baseMean=13.2), matched by GSE296716 12h total RNA readcount log2FC (-1.589; 12h NTR saturated "
        "at 0.970 to 0.955, decay rate unresolvable at 12h), Klim 2019 hMN RNA (-0.482, "
        "q=6.34e-4, PMID:30643292), and Dargan 2025 GSE299341 RNA (Soma -1.473 p=1.82e-7, Neurite "
        "-0.984 p=0.0011, PMID:40737092). (3) Human postmortem cortical TDP-43 cohorts replicate the INSR "
        "112-nt cryptic exon in NYGC M1 (42/174 [24.1%] vs 1/32 [3.1%] controls, Fisher p=0.00429, "
        "covariate-adjusted OR=11.337 p=0.0198, "
        "0/7 M1 SOD1/FUS, co-occurring with STMN2 cryptic exon >=2 OR=4.17 p=0.00014; donor junction 5/5 in "
        "STMN2-positive ALS p=0.0138), Liu 2019 FANS (7/7 pairs with >=1 denominator read, 0% to 81.8%, exact "
        "Wilcoxon p=0.0156, PMID:31042469), and Spillman 2026 C9-FTD cortical synaptosomes (synaptosome-"
        "enriched +1.354 BH-adjusted p=1.47e-6; C9-FTD drop -0.389 nominal p=0.0110, BH-adjusted p=0.2336, "
        "DS029_SPILL PMID:42789089). Four major hurdles restrict INSR to exploratory discovery: (1) Healthy NYGC "
        "lumbar spinal controls show 9/44 (20.5%) acceptor-only cryptic-exon positivity (0/44 dual acceptor+donor; "
        "pooled 1.007% vs 0.865% in n=181 ALS, p=0.66; decoupled from STMN2 cryptic exon OR=1.25 p=0.67) alongside "
        "a 9.2x higher spinal non-neuronal INSR-B (+Ex11) ratio (0.0644 vs 0.0070 M1, p=2.35e-6), scaling "
        "with canonical INSR depth (rho=+0.413, p=0.0053), library depth (67.6M vs 25.4M), and lower RIN "
        "(4.87 vs 5.66, rho=-0.311, p=0.0396); (2) Ubiquitous peripheral/vascular expression (GTEx Spleen "
        "90.9, Pancreas 43.1, Nerve Tibial 35.0, Heart 15.4, Kidney 14.5 vs BA9 9.0 TPM; Yadav spinal "
        "endothelial 394.7 vs MN 116.9 CPM; gnomAD v4.1.1 LOEUF=0.576, missense Z=5.83, 77 ClinVar P/LP) "
        "and lack of FDR-passing human MN protein loss (Spillman BH-adjusted p=0.234; Kozareva C9-FTLD -0.047 "
        "p=0.83; Miedema +0.051 p=0.47) bar systemic or unverified spinal modulation; (3) Reciprocal IGF1R "
        "upregulation (Brown RNA +0.276, Ribo-seq +0.750 p=0.0026; Dargan Soma +0.394 / Neurite +0.917; "
        "Miedema +0.445 reported q=0.0) may buffer INSR-A loss; and (4) UCL Business WO2023237638A1 "
        "(PCT/EP2023/065308) already discloses INSR in modified U7 snRNA claims."
    ),
    "discriminating_next_test": (
        "(1) Resolve the cellular origin of the INSR 112-nt cryptic exon in healthy versus ALS human lumbar spinal cord "
        "(vascular endothelial/glial INSR-B versus motor-neuron INSR-A) via single-MN or spatial "
        "long-read splicing, confirming dual acceptor+donor TDP-43-dependent inclusion inside human "
        "spinal motor neurons before any intrathecal splice-modulation program; "
        "(2) Measure INSR-A protein abundance and insulin/IGF-2-evoked p-IR/p-AKT signaling under "
        "TDP-43 depletion in human iPSC motor neurons while testing whether reciprocal IGF1R "
        "upregulation (+0.750 Ribo-seq) functionally buffers or fails to compensate INSR-A loss."
    ),
    "supporting_living_evidence_ids": "EV-LIV-017;EV-LIV-018",
    "analysis_run_id": "RUN-P4-042",
}

LIVING_V2140_EVIDENCE_ROWS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-015",
        "carbon_id": "L08",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-042",
        "source_type": "SPLICING_PROTEOMICS_AND_STRUCTURAL_SYNTHESIS",
        "source_id_or_locator": (
            "DS_CRYPTIC;DS_PDB_ACTL6B_BAF;DS_GENCODE_V46_COMP_GTF;DS_GSE296716_SLAMSEQ;DS029_SPILL;"
            "DS_PXD058981_SCIALO;DS_GSE190442_YADAV;PMID:31042469;PMID:35197628;PMID:36731429;"
            "PMID:40157355;PMID:41121980;PMID:41256508;PMID:41657245;PMID:42789089"
        ),
        "cohort_and_stratum": (
            "Primary contrast: Brown 2022 MOESM12 human i3Neuron TDP-43 KD RNA-seq (DS_CRYPTIC) + "
            "MOESM11 MAJIQ, GSE296716 12h total RNA, Kozareva preprint & Scialo Neuron PXD058981 proteomics, "
            "NYGC M1 (174 ALS-TDP vs 32 Ctrl), Koide 2026 RT-qPCR, Yadav spinal snRNA, AF-O94805-F1 & PDB 9UXC"
        ),
        "assay_and_contrast": (
            "Primary contrast: DESeq2 differential expression of ACTL6B under TDP-43 KD (Brown 2022 "
            "MOESM12), paired with 69-nt Phase-0 cryptic splicing chr7:100650575-100650643(-), "
            "direct neuronal proteomics, human ALS motor cortex replication, and 3D nBAF geometry"
        ),
        "effect_direction": "REPLICATED_HUMAN_M1_CRYPTIC_SPLICING_AND_NEURONAL_PROTEIN_COLLAPSE",
        "effect_estimate": (
            "Primary Brown MOESM12 RNA log2FC=-0.544 (p=4.67e-29, adjusted p=6.18e-27); MOESM11 MAJIQ "
            "dPSI=+0.3946/+0.4262 (source MAJIQ 'FDR'=1.47e-20/1.36e-19); MOESM13 Ribo-seq -0.529 "
            "(p=0.0025, adjusted p=0.097); GSE296716 12h readcount log2FC=-0.982; Kozareva 2025 preprint i3N "
            "protein -1.702 (adj. p=3.22e-7); Scialo 2025 PXD058981 -0.9165 (KD) / -1.0055 (seeded); NYGC M1 "
            "74/174 (42.5%) vs 5/32 (15.6%) covariate-adjusted OR=4.059 p=0.00946; Koide 2026 RT-qPCR 3.85x "
            "p=0.0303; AF-O94805 Pro123 pLDDT 96.38; PDB 9UXC Trp128 6.924 Å to ATP"
        ),
        "p_value": "4.67e-29",
        "fdr_or_adjusted_p": "6.18e-27",
        "sample_size_n": "",
        "epistemic_weight": "MODERATE_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN",
        "notes": (
            "Primary frequentist scalar columns (p_value=4.67e-29, fdr_or_adjusted_p=6.18e-27) are bound "
            "strictly to Brown et al. 2022 MOESM12 DESeq2 RNA-seq (DS_CRYPTIC, PMID:35197628; in vitro "
            "i3Neuron replicate contrast, sample_size_n left blank matching EV-LIV-003/013). GENCODE v46 "
            "ENST00000160382.10 verifies that 69-nt chr7:100650575-100650643(-) sits between Exon 4 and "
            "Exon 5 after 369-nt Phase-0 CDS (+23 in-frame aa after Pro123, 0 internal PTCs; MOESM11 prints "
            "a merged 88-nt [89-nt 1-based] span absorbing a 2.2% minor upstream 3'SS 100650663, and the "
            "mechanism of -0.544/-0.982 total mRNA loss despite 0 internal PTCs remains unresolved). Replicates "
            "across NYGC M1 (74/174 vs 5/32, Fisher p=0.00497, covariate-adjusted OR=4.059 p=0.00946; 0/7 M1 "
            "SOD1/FUS; 0/44 healthy lumbar controls), Liu 2019 FANS (4/4 pairs with >=1 denominator read, 0% "
            "to 90.9%, paired t p=0.00213, Wilcoxon p=0.125, PMID:31042469), Koide 2026 RT-qPCR (3.85x, "
            "p=0.0303, PMID:41121980), Spillman 2026 MOESM2 homogenate RNA (-0.498 p=0.0355, DS029_SPILL "
            "PMID:42789089), Yadav 2023 spinal snRNA (MN 27.24 CPM: 4.26x all-10 non-neuronal max, "
            "14.99x mature glia/vascular, DS_GSE190442_YADAV PMID:36731429), and neuronal proteomics "
            "(Kozareva 2025 preprint PMID:41256508 -1.702 adj. "
            "p=3.22e-7; peer-reviewed Scialo 2025 Neuron PXD058981 PMID:40157355 -0.9165 KD n=2 vs 3 and "
            "-1.0055 seeded n=3 vs 3). Zero human experimental ACTL6B PDBs exist; AF-O94805-F1 (mean pLDDT "
            "91.01, Pro123 96.38, Trp124 95.88) and paralog ACTL6A PDB 9UXC (2.74 Å, PMID:41657245, Trp128 "
            "6.924 Å to ATP) place the +23-aa insertion directly adjacent to the actin-fold ATP pocket."
        ),
    },
    {
        "evidence_id": "EV-LIV-016",
        "carbon_id": "L08",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-042",
        "source_type": "SAFETY_PARALOG_LEAKINESS_AND_FTO_BOUNDARY",
        "source_id_or_locator": (
            "DS_GNOMAD_V41_CONSTRAINT;DS029_SPILL;PMID:31031012;PMID:40713859;PMID:41256508;"
            "PMID:41917433;PMID:42789089;WO2023104693"
        ),
        "cohort_and_stratum": (
            "gnomAD v4.1.1/v4.1.0 ACTL6B vs ACTL6A constraint + Bell 2019 Mendelian DEE76/IDDCA + "
            "NYGC Frontal SOD1/FUS (n=5) & M1 controls (n=32) + Spillman/Kozareva/Miedema postmortem "
            "proteomics + Roche WO2023104693 FTO"
        ),
        "assay_and_contrast": (
            "Dual-Mendelian LoF/dominant-negative constraint, paralog ACTL6A subunit-swap proteomics, "
            "non-TDP-43 baseline splicing specificity, bulk postmortem protein concordance, and patent FTO"
        ),
        "effect_direction": "ASO_FTO_PREEMPTED_PARALOG_SWAP_AND_NON_TDP43_LEAKINESS_BOUNDARY",
        "effect_estimate": (
            "ACTL6B gnomAD v4.1.1 pLI=6.99e-13, LOEUF=0.964, missense Z=3.96 (57 ClinVar P/LP) vs essential "
            "paralog ACTL6A pLI=1.000, LOEUF=0.178, missense Z=4.50; ACTL6A protein swap +0.882 q=3.33e-6 "
            "(i3N) & +0.933 q=0.0139 (C9-FTLD), Spillman MOESM2 RNA +0.686 p=0.0072; NYGC Frontal "
            "SOD1/FUS 2/5 (40.0%) & M1 Ctrl 5/32 (15.6%); bulk protein flat (C9-FTLD -0.091 p=0.64; "
            "Spillman hom -0.327 BH-adjusted p=0.322; Miedema 0.000 p=1.0); Roche WO2023104693 ASO preemption"
        ),
        "p_value": "",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "",
        "epistemic_weight": "HIGH_SAFETY_AND_CONFOUNDING_BOUNDARY",
        "notes": (
            "Multi-cohort safety, specificity, and FTO boundary synthesis (frequentist scalar columns "
            "left blank matching EV-LIV-014 to avoid cross-cohort scalar mixing). Roche WO2023104693 "
            "(PCT/EP2022/084365) preempts canonical ACTL6B cryptic-exon ASOs. Bell 2019 (PMID:31031012) "
            "demonstrates recessive LoF DEE76 alongside dominant-negative de novo missense IDDCA, "
            "matching low LoF constraint (LOEUF=0.964) paired with strong missense constraint (missense Z=3.96). "
            "Reciprocal ACTL6A surge (+0.882 in glia-free Kozareva i3N preprint PMID:41256508; +0.686 "
            "Spillman MOESM2 RNA PMID:42789089) raises an unresolved compensation-versus-dedifferentiation "
            "rival, while bulk postmortem proteins (Spillman hom -0.327 BH-adjusted p=0.322, synaptosome -0.137 "
            "BH-adjusted p=0.807; Kozareva C9-FTLD -0.091 p=0.64; Miedema FTLD-TDP-C 0.000 p=1.0 PMID:40713859) "
            "and Hop 2026 exome burden (Cauchy p=0.090, q=0.314, PMID:41917433) remain null."
        ),
    },
    {
        "evidence_id": "EV-LIV-017",
        "carbon_id": "L09",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-042",
        "source_type": "SPLICING_STRUCTURAL_AND_SYNAPTOSOME_SYNTHESIS",
        "source_id_or_locator": (
            "DS_CRYPTIC;DS_PDB_INSR_IRA;DS_GENCODE_V46_COMP_GTF;DS_GSE296716_SLAMSEQ;DS029_SPILL;"
            "PMID:35197628;PMID:38521788;PMID:30643292;PMID:31042469;PMID:40737092;PMID:42789089"
        ),
        "cohort_and_stratum": (
            "Primary contrast: Brown 2022 MOESM12 human i3Neuron TDP-43 KD RNA-seq (DS_CRYPTIC) + "
            "MOESM11/13, GSE296716 SLAM-seq, Klim 2019 hMN, Dargan 2025 GSE299341, NYGC M1 (174 vs 32), "
            "Liu 2019 FANS (7 pairs), Spillman 2026 synaptosomes (10 vs 10) & PDB 8VJB cryo-EM"
        ),
        "assay_and_contrast": (
            "Primary contrast: DESeq2 differential expression of INSR under TDP-43 KD (Brown 2022 "
            "MOESM12), paired with 112-nt Phase-1 NMD cryptic exon chr19:7169720-7169831(-), cortical "
            "ALS replication, synaptosome proteomics, and 3.60 Å INSR-A + IGF-2 cryo-EM structure"
        ),
        "effect_direction": "REPLICATED_CORTICAL_INSR_NMD_SPLICING_AND_3P6A_INSRA_IGF2_STRUCTURE",
        "effect_estimate": (
            "Primary Brown MOESM12 RNA log2FC=-0.651 (p=2.61e-25, adjusted p=2.89e-23); MOESM11 MAJIQ "
            "dPSI=+0.5062 (source MAJIQ 'FDR'=1.40e-13); MOESM13 Ribo-seq -1.298 (p=0.0077, adjusted p=0.211); "
            "GSE296716 12h readcount log2FC=-1.589 (12h NTR saturated 0.970 to 0.955); Klim hMN -0.482 q=6.34e-4; "
            "Dargan Soma -1.473 / Neurite -0.984; NYGC M1 42/174 (24.1%) vs 1/32 (3.1%) covariate-adjusted "
            "OR=11.337 p=0.0198 (STMN2 co-occur OR=4.17 p=0.00014); Liu FANS 7/7 (0% to 81.8% Wilcoxon p=0.0156); "
            "Spillman synaptosome -0.389 p=0.0110 BH-adjusted p=0.2336; PDB 8VJB 3.60 Å INSR-A + 4 IGF-2 "
            "(+27 offset, Ser467 = preproreceptor Ser494, 23.502 Å to IGF-2 F)"
        ),
        "p_value": "2.61e-25",
        "fdr_or_adjusted_p": "2.89e-23",
        "sample_size_n": "",
        "epistemic_weight": "MODERATE_SPLICING_STRUCTURAL",
        "notes": (
            "Primary frequentist scalar columns (p_value=2.61e-25, fdr_or_adjusted_p=2.89e-23) are bound "
            "strictly to Brown et al. 2022 MOESM12 DESeq2 RNA-seq (DS_CRYPTIC, PMID:35197628; in vitro "
            "i3Neuron replicate contrast, sample_size_n left blank matching EV-LIV-003/013/015). GENCODE "
            "v46 ENST00000302850.10 confirms that 112-nt chr19:7169720-7169831(-) sits between Exon 6 and "
            "Exon 7 (pre-CE CDS 1,483 nt, Phase 1), creating a TGA PTC at codon 500 situated 2,409 nt "
            "(5'-start) / 2,406 nt (3'-end) upstream of the last EJC (canonical NMD, independently verified "
            "by SH-SY5Y SMG1-11j in E-MTAB-15653 logged in UPD-2026-12-04-05). Cryo-EM PDB 8VJB (3.60 Å, "
            "PMID:38521788) resolves short neuronal INSR-A (-Exon 11; 0/123 Exon-11-inclusion [INSR-B] "
            "reads = 100% Exon-11-skipping INSR-A in Brown i3N [89 Ctrl + 34 KD]) bound "
            "to four IGF-2 chains (Site-1 chains D/F 10-13 contacts <=4.0 Å; +27 signal-peptide offset "
            "mapping preproreceptor Ser494 to PDB 8VJB Ser467, 23.502 Å from IGF-2 chain F). Replicates in "
            "NYGC M1 (42/174 vs 1/32, covariate-adjusted OR=11.337, 0/7 M1 SOD1/FUS), Liu 2019 FANS (7/7 pairs, "
            "PMID:31042469), and Spillman 2026 C9-FTD synaptosomes (-0.389 nominal p=0.0110, BH-adjusted p=0.2336, "
            "synaptosome-enriched +1.354 BH-adjusted p=1.47e-6, DS029_SPILL PMID:42789089)."
        ),
    },
    {
        "evidence_id": "EV-LIV-018",
        "carbon_id": "L09",
        "subnode_id": "",
        "analysis_run_id": "RUN-P4-042",
        "source_type": "LUMBAR_BACKGROUND_METABOLIC_SAFETY_AND_IGF1R_RIVAL",
        "source_id_or_locator": (
            "DS_GNOMAD_V41_CONSTRAINT;DS_CRYPTIC;DS029_SPILL;DS_GSE190442_YADAV;PMID:35197628;PMID:36731429;"
            "PMID:40713859;PMID:40737092;PMID:41256508;PMID:41917433;WO2023237638A1"
        ),
        "cohort_and_stratum": (
            "NYGC lumbar spinal cord (181 ALS-TDP vs 44 healthy controls) + GTEx v8 / Yadav 2023 spinal "
            "snRNA + gnomAD v4.1.1/v4.1.0 + Brown/Dargan/Miedema IGF1R buffering + UCL WO2023237638A1"
        ),
        "assay_and_contrast": (
            "Spinal control acceptor-only background dissection, non-neuronal INSR-B (+Ex11) ratio, "
            "peripheral metabolic/endothelial toxicity floor, reciprocal IGF1R buffering, and U7 prior art"
        ),
        "effect_direction": "LUMBAR_CONTROL_BACKGROUND_UBIQUITOUS_METABOLIC_AND_IGF1R_BUFFER_BOUNDARY",
        "effect_estimate": (
            "NYGC lumbar healthy controls 9/44 (20.5%, 0/44 dual acc+don) vs ALS 28/181 (15.5%, pooled "
            "1.007% vs 0.865% p=0.66; STMN2 OR=1.25 p=0.67); 9.2x spinal INSR-B ratio (0.0644 vs 0.0070 "
            "M1 p=2.35e-6); control positivity scales with INSR depth (rho=+0.413 p=0.0053), library "
            "depth (67.6M vs 25.4M), and lower RIN (4.87 vs 5.66 rho=-0.311 p=0.0396); GTEx Spleen 90.9 / "
            "Pancreas 43.1 vs BA9 9.0 TPM; Yadav Endothelial 394.7 vs MN 116.9 CPM; gnomAD v4.1.1 "
            "LOEUF=0.576 missense Z=5.83 (77 ClinVar P/LP); IGF1R UP (Brown Ribo-seq +0.750 p=0.0026; Dargan "
            "Neurite +0.917; Miedema +0.445 reported q=0.0); UCL WO2023237638A1 U7 prior art"
        ),
        "p_value": "",
        "fdr_or_adjusted_p": "",
        "sample_size_n": "",
        "epistemic_weight": "HIGH_SAFETY_AND_CONFOUNDING_BOUNDARY",
        "notes": (
            "Multi-cohort boundary synthesis (frequentist scalar columns left blank matching EV-LIV-014/016 "
            "to prevent cross-cohort scalar mixing). Healthy NYGC lumbar spinal cords carry constitutive "
            "low-level acceptor-only INSR cryptic-exon reads in 9/44 (20.5%, 0/44 dual acceptor+donor) alongside a "
            "9.2x higher spinal non-neuronal INSR-B ratio (0.0644 vs 0.0070 M1) and 3.4x higher endothelial "
            "expression in Yadav 2023 (DS_GSE190442_YADAV, PMID:36731429; 394.7 vs 116.9 CPM), swamping bulk ALS lumbar cord "
            "(28/181 = 15.5%, p=0.66). Direct FDR-passing human MN protein loss remains unproven (Spillman "
            "synaptosome BH-adjusted p=0.234; Kozareva C9-FTLD -0.047 p=0.83 PMID:41256508; Miedema FTLD-TDP-C "
            "+0.051 p=0.47 PMID:40713859; Hop 2026 exome Cauchy p=0.069 q=0.314 PMID:41917433). Reciprocal "
            "IGF1R induction (Brown MOESM13 Ribo-seq +0.750 p=0.0026 PMID:35197628; Dargan Neurite +0.917 "
            "PMID:40737092; Miedema +0.445 reported q=0.0) provides a functional buffering rival, and UCL Business "
            "WO2023237638A1 (PCT/EP2023/065308) already names INSR in modified U7 snRNA claims."
        ),
    },
]

LIVING_V2140_STAT_SPECS: list[dict[str, str]] = [
    {
        "evidence_id": "EV-LIV-015",
        "analysis_run_id": "RUN-P4-042",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "in_vitro_perturbation_replicate",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "Primary contrast: Brown 2022 MOESM12 human i3Neuron TDP-43 KD vs Control ACTL6B DESeq2 RNA "
            "(DS_CRYPTIC), paired with MOESM11 69-nt chr7:100650575-100650643(-) splicing, GSE296716 "
            "12h total RNA readcount, Kozareva preprint & Scialo Neuron PXD058981 proteomics, NYGC M1 "
            "(174 ALS-TDP vs 32 Ctrl), Koide 2026 RT-qPCR, Yadav spinal snRNA, GENCODE v46, AF-O94805-F1, "
            "and paralog PDB 9UXC"
        ),
        "model_formula_or_test": (
            "Published Brown 2022 DESeq2 Wald test & BH-FDR (MOESM12, PMID:35197628) paired with "
            "deterministic GENCODE v46 / mmCIF parsing, GSE296716 12h readcount LFC, Scialo PXD058981 "
            "MaxLFQ recomputation, Yadav snRNA CPM ratio, NYGC M1 logistic regression, and Kozareva preprint DIA"
        ),
        "effect_metric": "deseq2_log2FC_dPSI_prot_log2FC_adjOR_and_mmCIF_dist",
        "effect_estimate": (
            "Primary Brown MOESM12 RNA log2FC=-0.544 (p=4.67e-29, adjusted p=6.18e-27); MOESM11 MAJIQ "
            "dPSI=+0.3946/+0.4262 (source MAJIQ 'FDR'=1.47e-20/1.36e-19); MOESM13 Ribo-seq -0.529 "
            "(p=0.0025, adjusted p=0.097); GSE296716 12h readcount log2FC=-0.982; Kozareva 2025 preprint i3N "
            "-1.702 (adj. p=3.22e-7); Scialo 2025 PXD058981 -0.9165 (KD) / -1.0055 (seeded); NYGC M1 "
            "74/174 vs 5/32 covariate-adjusted OR=4.059 p=0.00946; Koide 2026 3.85x p=0.0303; "
            "AF-O94805 Pro123 pLDDT 96.38; PDB 9UXC Trp128 6.924 Å to ATP"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "4.67e-29",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "6.18e-27",
        "multiple_testing_family": "Transcriptome-wide Brown 2022 MOESM12 DESeq2 BH-FDR (PMID:35197628)",
        "missingness_or_exclusion_rule": (
            "Structured p-values strictly bound to Brown 2022 MOESM12 DESeq2 (n_statistical_units and "
            "n_unique_donors left blank for in vitro replicate contrast matching EV-LIV-003/013); Kozareva "
            "2025 (PMID:41256508) explicitly tagged as bioRxiv preprint while Scialo 2025 PXD058981 "
            "(PMID:40157355) is peer-reviewed Neuron 2025; PDB 9UXC explicitly labeled as paralog ACTL6A "
            "(0 human ACTL6B experimental PDB entries)"
        ),
        "overlap_group_id": "OVL_IN_VITRO_TDP43_KD",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_042_v2140_actl6b_insr_and_orbital_eval.json",
    },
    {
        "evidence_id": "EV-LIV-016",
        "analysis_run_id": "RUN-P4-042",
        "inference_class": "DESCRIPTIVE_PK_OR_3D_MEASUREMENT",
        "statistical_unit": "multi_cohort_safety_paralog_and_fto_synthesis",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "gnomAD v4.1.1/v4.1.0 ACTL6B vs ACTL6A constraint, Bell 2019 Mendelian DEE76/IDDCA, "
            "reciprocal ACTL6A proteomics/RNA swap (Kozareva/Spillman), NYGC non-TDP-43 leakiness "
            "(Frontal SOD1/FUS n=5; M1 Ctrl n=32), bulk postmortem protein nulls, and Roche WO2023104693"
        ),
        "model_formula_or_test": (
            "Deterministic gnomAD constraint parsing paired with multi-cohort specificity counts, "
            "Spillman/Miedema/Kozareva postmortem protein summaries, and patent FTO boundary check"
        ),
        "effect_metric": "LOEUF_misZ_paralog_swap_log2FC_and_control_positivity_pct",
        "effect_estimate": (
            "ACTL6B gnomAD v4.1.1 LOEUF=0.964 missense Z=3.96 vs ACTL6A gnomAD v4.1.1 LOEUF=0.178 "
            "missense Z=4.50; ACTL6A swap +0.882 q=3.33e-6 (i3N) & +0.933 q=0.0139 (C9-FTLD); Spillman "
            "MOESM2 ACTL6A RNA +0.686 p=0.0072; NYGC Frontal SOD1/FUS 2/5 (40.0%) & M1 Ctrl 5/32 (15.6%); "
            "bulk protein flat (C9-FTLD -0.091 p=0.64; Spillman hom -0.327 BH-adjusted p=0.322; Miedema "
            "0.000 p=1.0); Roche WO2023104693"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": (
            "Multi-cohort safety, specificity, and FTO boundary synthesis (frequentist scalars left blank "
            "to prevent cross-cohort mixing)"
        ),
        "missingness_or_exclusion_rule": (
            "Frequentist scalar columns left blank matching EV-LIV-014; bulk postmortem homogenate "
            "nulls and non-TDP-43 baseline leakiness reported alongside Roche WO2023104693 FTO limit"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_042_v2140_actl6b_insr_and_orbital_eval.json",
    },
    {
        "evidence_id": "EV-LIV-017",
        "analysis_run_id": "RUN-P4-042",
        "inference_class": "PUBLISHED_TRIAL_OR_GENETIC_INFERENCE",
        "statistical_unit": "in_vitro_perturbation_replicate",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "Primary contrast: Brown 2022 MOESM12 human i3Neuron TDP-43 KD vs Control INSR DESeq2 RNA "
            "(DS_CRYPTIC), paired with MOESM11 112-nt chr19:7169720-7169831(-) splicing, MOESM13 Ribo-seq, "
            "GSE296716 SLAM-seq, Klim/Dargan RNA, NYGC M1 (174 vs 32), Liu FANS (7 pairs), Spillman "
            "synaptosomes (10 vs 10), GENCODE v46, and cryo-EM PDB 8VJB"
        ),
        "model_formula_or_test": (
            "Published Brown 2022 DESeq2 Wald test & BH-FDR (MOESM12, PMID:35197628) paired with "
            "deterministic GENCODE v46 / mmCIF PDB 8VJB parsing, GSE296716 12h readcount LFC, NYGC M1 "
            "logistic regression, Liu exact Wilcoxon, and Spillman synaptosome DIA proteomics"
        ),
        "effect_metric": "deseq2_log2FC_dPSI_riboseq_adjOR_synaptosome_lfc_and_mmCIF",
        "effect_estimate": (
            "Primary Brown MOESM12 RNA log2FC=-0.651 (p=2.61e-25, adjusted p=2.89e-23); MOESM11 MAJIQ "
            "dPSI=+0.5062 (source MAJIQ 'FDR'=1.40e-13); MOESM13 Ribo-seq -1.298 (p=0.0077, adjusted p=0.211); "
            "GSE296716 12h readcount log2FC=-1.589 (12h NTR saturated 0.970 to 0.955); NYGC M1 42/174 vs 1/32 "
            "covariate-adjusted OR=11.337 p=0.0198; Liu FANS 7/7 Wilcoxon p=0.0156; Spillman synaptosome -0.389 "
            "(p=0.0110, BH-adjusted p=0.2336); PDB 8VJB 3.60 Å INSR-A + 4 IGF-2 (+27 offset, Ser467 = preproreceptor "
            "Ser494, 23.502 Å to IGF-2 F)"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "2.61e-25",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "2.89e-23",
        "multiple_testing_family": "Transcriptome-wide Brown 2022 MOESM12 DESeq2 BH-FDR (PMID:35197628)",
        "missingness_or_exclusion_rule": (
            "Structured p-values strictly bound to Brown 2022 MOESM12 DESeq2 (n_statistical_units and "
            "n_unique_donors left blank matching EV-LIV-003/013/015); Spillman 2026 synaptosome nominal "
            "p=0.0110 explicitly paired with failing author BH-FDR adjusted p=0.2336; PDB 8VJB +27 signal-peptide "
            "offset explicitly tracked; GSE296716 12h NTR saturated at 0.970 to 0.955"
        ),
        "overlap_group_id": "OVL_IN_VITRO_TDP43_KD",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_042_v2140_actl6b_insr_and_orbital_eval.json",
    },
    {
        "evidence_id": "EV-LIV-018",
        "analysis_run_id": "RUN-P4-042",
        "inference_class": "DESCRIPTIVE_PK_OR_3D_MEASUREMENT",
        "statistical_unit": "multi_cohort_lumbar_background_safety_and_rival_synthesis",
        "n_statistical_units": "",
        "n_unique_donors_or_participants": "",
        "exact_contrast": (
            "NYGC lumbar spinal cord (181 ALS-TDP vs 44 healthy controls) acceptor-only INSR cryptic exon & "
            "INSR-B ratio, GTEx v8 / Yadav 2023 tissue/endothelial distribution, gnomAD v4.1.1/v4.1.0, "
            "reciprocal IGF1R upregulation (Brown/Dargan/Miedema), and UCL WO2023237638A1 U7 prior art"
        ),
        "model_formula_or_test": (
            "Multi-cohort Fisher/Spearman/Wilcoxon spinal diagnostic paired with deterministic gnomAD, "
            "Yadav snRNA CPM, Brown MOESM12/13 IGF1R, and Spillman/Miedema protein boundary summaries"
        ),
        "effect_metric": "control_positivity_pct_insrB_ratio_LOEUF_and_igf1r_log2FC",
        "effect_estimate": (
            "NYGC lumbar Ctrl 9/44 (20.5%, 0/44 dual) vs ALS 28/181 (15.5%, p=0.66); 9.2x spinal INSR-B "
            "ratio (0.0644 vs 0.0070 M1 p=2.35e-6); Ctrl INSR cryptic exon correlates with canonical depth "
            "(rho=+0.413 p=0.0053) and lower RIN (rho=-0.311 p=0.0396); Yadav Endothelial 394.7 vs MN "
            "116.9 CPM; gnomAD v4.1.1 LOEUF=0.576 missense Z=5.83 (77 ClinVar P/LP); IGF1R UP (Brown Ribo-seq "
            "+0.750 p=0.0026; Dargan Neurite +0.917; Miedema +0.445 reported q=0.0); UCL WO2023237638A1"
        ),
        "se_or_ci95": "",
        "unadjusted_or_primary_nominal_p": "",
        "covariate_adjusted_nominal_p": "",
        "multiplicity_adjusted_p": "",
        "multiple_testing_family": (
            "Multi-cohort spinal background, safety, and receptor-buffering boundary synthesis "
            "(frequentist scalars left blank to prevent cross-cohort mixing)"
        ),
        "missingness_or_exclusion_rule": (
            "Frequentist scalar columns left blank matching EV-LIV-014/016; healthy lumbar acceptor-only "
            "background, ubiquitous peripheral expression, reciprocal IGF1R buffering, and UCL U7 prior "
            "art reported as explicit unresolved hurdles"
        ),
        "overlap_group_id": "OVL_NYGC_POSTMORTEM",
        "anchor_type": "DETERMINISTIC_MODEL_OUTPUT",
        "anchor_relpath": "work/phase4_final_synthesis/outputs/run_p4_042_v2140_actl6b_insr_and_orbital_eval.json",
    },
]
