"""ExploreALS v2.2.0 specifications: RUN-P4-008 empirical wave updates, 6 new GRCh38 cis-regulatory windows,
EALS-019 Arm A/B unbundling, CTR20253552 erratum fix, and Living Research Log UPD-2026-11-30-01..05.

Preserves zero edits on all 12 frozen historical upstream CSV ledgers (plus phase3_execution_readiness.csv and
phase3b_denovo_candidates.csv) and preserves all 55 portfolio accessions and 8 monograph URLs intact.
"""
from __future__ import annotations

RUN_P4_008_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-008",
    "phase_batch": "Phase4_Living_Evidence_v2_2",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/03b_apply_nov2026_retrospective_registries.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py"
    ),
    "output_artifacts": (
        "registries/living_evidence_updates.csv;"
        "registries/evidence_ledger.csv;"
        "registries/statistical_models_and_contrasts.csv;"
        "registries/phase4_unified_cis_intervals.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": "DS_GENCODE_V46_TX;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT",
    "tools_and_skills_used": (
        "offtarget_scanner;alphagenome-single-variant-analysis;alphagenome-variant-impact-score;"
        "clinical-trials-database;pdb-database;rdkit-core;scripts.phase4_gates;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-11-30T02:20:00Z",
    "summary": (
        "Integrated 5 post-v2.1 empirical checkpoints (CP-1 through CP-5): appended 6 GENCODE v46 + AlphaGenome "
        "verified GRCh38 cis-regulatory windows (35 windows total: 9 Pass Clean, 16 Caution, 5 Warn, 5 Fail; "
        "12 promoted Clean/Caution leads incl. KCNQ2 #5, DNAJB2 #1, and ELK1 steric distal-PAS #3, plus backup "
        "Pass-Clean 19-mers for UNC13A #4 and STMN2 #4 and KCNQ2 ASO 13 trim #4), applied v2.2.0 EALS-019 Arm A/B "
        "unbundling (retiring oral Baricitinib 2-4 mg QD as PK/safety-falsified while keeping brain-penetrant "
        "JAK2-sparing JAK1/TYK2 in Tier 4 Parked), corrected the v2.1 CTR20253552 erratum (SIR4156 NAMPT activator "
        "vs SIR2501 ACTRN12626000441314/NCT07765446), logged YKT6 p.Y64C LoF restoration-only and DNAJC7 "
        "chaperone-augmentation Living Research Log watch updates, and recorded UPD-2026-11-30-01..05 across "
        "Cryo-EM, European/muscle proteomics, GSE330224 Visium, non-NYGC snRNA, and late-2026 clinical/preprint audits."
    ),
}

# Six provenance-verified v2.2.0 cis-regulatory windows appended to phase4_unified_cis_intervals.csv
# (source_offtarget_run_id='RUN-P4-008'), leaving all frozen upstream cis CSVs 100% untouched.
V22_NEW_CIS_ROWS: list[dict[str, str]] = [
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "C006",
        "subnode_or_cand_id": "C006",
        "gene_symbol": "KCNQ2",
        "program_role": "CORE_3PLEX",
        "rank_within_gene": "4",
        "interval_id": "chr20:63442120-63442137(-)",
        "chrom": "chr20",
        "grch38_start": "63442120",
        "grch38_end": "63442137",
        "strand": "-",
        "length_bp": "18",
        "cis_mechanism_or_mode": "INCLUDE_CONSTITUTIVE_EXON",
        "gc_pct": "50.0",
        "tm_phys_pops_c": "58.99",
        "dg37_kcal": "-19.7",
        "cpg_dinucs": "0",
        "max_self_stem_bp": "3",
        "ese_motifs": "0",
        "mean_avi_phred": "3.77",
        "max_avi_phred": "11.02",
        "boundary_dist_bp": "269",
        "composite_score": "-34.02",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "7",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "11",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "4",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "C006",
        "subnode_or_cand_id": "C006",
        "gene_symbol": "KCNQ2",
        "program_role": "CORE_3PLEX",
        "rank_within_gene": "5",
        "interval_id": "chr20:63442048-63442065(-)",
        "chrom": "chr20",
        "grch38_start": "63442048",
        "grch38_end": "63442065",
        "strand": "-",
        "length_bp": "18",
        "cis_mechanism_or_mode": "INCLUDE_CONSTITUTIVE_EXON",
        "gc_pct": "55.6",
        "tm_phys_pops_c": "65.96",
        "dg37_kcal": "-22.68",
        "cpg_dinucs": "0",
        "max_self_stem_bp": "4",
        "ese_motifs": "0",
        "mean_avi_phred": "1.63",
        "max_avi_phred": "4.98",
        "boundary_dist_bp": "341",
        "composite_score": "-28.94",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "5",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "3",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "0",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "PASS_CLEAN_GE2MM",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "C001",
        "subnode_or_cand_id": "C001",
        "gene_symbol": "UNC13A",
        "program_role": "CORE_3PLEX",
        "rank_within_gene": "4",
        "interval_id": "chr19:17642553-17642571(-)",
        "chrom": "chr19",
        "grch38_start": "17642553",
        "grch38_end": "17642571",
        "strand": "-",
        "length_bp": "19",
        "cis_mechanism_or_mode": "SKIP_CRYPTIC_EXON",
        "gc_pct": "52.6",
        "tm_phys_pops_c": "62.64",
        "dg37_kcal": "-22.67",
        "cpg_dinucs": "1",
        "max_self_stem_bp": "0",
        "ese_motifs": "0",
        "mean_avi_phred": "7.21",
        "max_avi_phred": "23.1",
        "boundary_dist_bp": "12",
        "composite_score": "7.35",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "0",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "0",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "0",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "PASS_CLEAN_GE2MM",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "C002",
        "subnode_or_cand_id": "C002",
        "gene_symbol": "STMN2",
        "program_role": "CORE_3PLEX",
        "rank_within_gene": "4",
        "interval_id": "chr8:79616821-79616839(+)",
        "chrom": "chr8",
        "grch38_start": "79616821",
        "grch38_end": "79616839",
        "strand": "+",
        "length_bp": "19",
        "cis_mechanism_or_mode": "SKIP_CRYPTIC_EXON",
        "gc_pct": "57.9",
        "tm_phys_pops_c": "73.65",
        "dg37_kcal": "-26.61",
        "cpg_dinucs": "1",
        "max_self_stem_bp": "3",
        "ese_motifs": "1",
        "mean_avi_phred": "14.48",
        "max_avi_phred": "23.57",
        "boundary_dist_bp": "0",
        "composite_score": "19.14",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "0",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "0",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "0",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "PASS_CLEAN_GE2MM",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "DN-08",
        "subnode_or_cand_id": "DN-08",
        "gene_symbol": "ELK1",
        "program_role": "DENOVO_SINGLE_ENTITY",
        "rank_within_gene": "3",
        "interval_id": "chrX:47631600-47631618(-)",
        "chrom": "chrX",
        "grch38_start": "47631600",
        "grch38_end": "47631618",
        "strand": "-",
        "length_bp": "19",
        "cis_mechanism_or_mode": "DISTAL_3UTR_EXT_PAS_WINDOW",
        "gc_pct": "52.6",
        "tm_phys_pops_c": "65.29",
        "dg37_kcal": "-23.84",
        "cpg_dinucs": "0",
        "max_self_stem_bp": "3",
        "ese_motifs": "0",
        "mean_avi_phred": "5.96",
        "max_avi_phred": "14.55",
        "boundary_dist_bp": "7",
        "composite_score": "6.99",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "1",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "0",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "0",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "PASS_CLEAN_GE2MM",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
    {
        "origin_phase": "LIVING_V22_CIS_AUDIT",
        "portfolio_id": "C022",
        "subnode_or_cand_id": "C022",
        "gene_symbol": "DNAJB2",
        "program_role": "CURATED_DISCOVERY_SINGLE_ENTITY",
        "rank_within_gene": "1",
        "interval_id": "chr2:219285574-219285591(+)",
        "chrom": "chr2",
        "grch38_start": "219285574",
        "grch38_end": "219285591",
        "strand": "+",
        "length_bp": "18",
        "cis_mechanism_or_mode": "INCLUDE_INTRON9_ISS_COMPETITION",
        "gc_pct": "55.6",
        "tm_phys_pops_c": "65.28",
        "dg37_kcal": "-22.49",
        "cpg_dinucs": "0",
        "max_self_stem_bp": "3",
        "ese_motifs": "0",
        "mean_avi_phred": "20.17",
        "max_avi_phred": "24.58",
        "boundary_dist_bp": "396",
        "composite_score": "5.39",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "1",
        "spliced_wobble_only_pc_genes": "0",
        "premRNA_0mm_sense_genes": "0",
        "premRNA_1mm_sense_genes": "4",
        "premRNA_1mm_splice50bp_genes": "0",
        "premRNA_wobble_only_splice50bp_pc_genes": "0",
        "premRNA_2mm_splice25bp_pc_genes": "0",
        "bulge_1nt_steric_pc_genes": "0",
        "sub18_core_steric_pc_genes": "0",
        "flagged_constrained_neuronal_hits": "NONE",
        "offtarget_safety_status": "PASS_CLEAN_GE2MM",
        "source_offtarget_run_id": "RUN-P4-008",
        "analysis_run_id": "RUN-P4-001",
    },
]

# Portfolio prose & modality synchronization applied ONLY to phase4_unified_portfolio.csv (after V21 overrides)
# so all 12 frozen upstream historical ledgers (+ phase3_execution_readiness.csv & phase3b_denovo_candidates.csv)
# remain 100% untouched while eliminating intra-row v2.2 contradictions.
V22_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, str]] = {
    "C006": {
        "primary_modality_specific": (
            "Intrathecal Mixed-PO/PS 2'-O-MOE Steric SSO Exon-5 Inclusion (Promoted Pass-Clean Window #5 "
            "chr20:63442048-63442065(-) & ASO 13 Trim #4 Microwalk Anchor)"
        ),
        "unsolved_hurdles_structured": (
            "HEAD_TO_HEAD_IPSC_MN_EXON5_MICROWALK_BENCHMARKING_WINDOW5_AND_ASO13_TRIM_WITH_WT_PV_DRG_SAFETY;"
            "NHP_CERVICAL_PHRENIC_AND_BA4_CORTICAL_EC80_LE_3MG_STRAND_6_TO_9MG_MULTIPLEX_CA2_DRG_GLP_IT_TOX;"
            "HUMAN_EXCITABILITY_PD_LINKED_TO_C005_TMS_SICI_SDTC_AND_CSF_NPTX2_COMPANION_CUTOFFS"
        ),
        "key_quantitative_anchor": (
            "[MEASURED] v2.2 audit across all 17 Joseph 2025 smASOs (PMID:41174170) & 40-window Intron-4/5 microwalk "
            "retains retirement of initial #1-#3 while promoting Clean Window #5 chr20:63442048-63442065(-) "
            "(Pass-Clean >=2 mismatches, 18 bp, 341 bp downstream of Exon 5 5'SS, GC=55.6%, Tm=65.96C, dG37=-22.68 kcal, "
            "CpG=0, max AVI=4.98, hnRNP A1/A2 ISS, CLIP-free, WT AlphaGenome safe [-0.35% worst canon incl], 0 bp "
            "null-ASO overlap; classified strictly as a WT-ISE- and off-target-safe microwalk anchor, not potency-proven) "
            "alongside #4 chr20:63442120-63442137(-) (Caution, 18-nt trim of active Joseph ASO 13 [-57.8% skip], "
            "WT-safe -0.18%, 0 bp null-ASO overlap); Joseph ASO 2 (smKCNQ2) fails on 65 pre-mRNA 0-mm genes, and ASO 9 "
            "(-90.1% skip) triggers a -4.31% WT canonical-inclusion hazard at Exon 5 +6..+15 bp resolved by shifted "
            "16-mer chr20:63442383-63442398(-) (-1.50% WT safe, ISS-concordant 5/5) (prior art: WO2023102548A1 & "
            "WO2024206195A1)."
        ),
        "discriminating_next_test": (
            "(1) Execute a Stage 1 head-to-head TDP-43-CRISPRi (30%/60%/90%) and TDP-43-intact WT human neuron "
            "(iPSC-MN, PV+ interneuron [DEE7 guard], primary human DRG) microwalk benchmarking promoted Clean anchor "
            "#5 chr20:63442048-63442065(-) (Pass-Clean >=2 mismatches, 341 bp downstream of Exon 5 5'SS, max AVI=4.98, "
            "WT-safe -0.35%, hnRNP A1/A2 ISS) and #4 18-nt ASO 13 trim chr20:63442120-63442137(-) (Caution, WT-safe "
            "-0.18%) against intact 21-nt ASO 13 (-57.8%, deep-intronic only), shifted 16-mer ASO 9 "
            "chr20:63442383-63442398(-) (avoiding ASO 9's -4.31% WT ISE drop), and smKCNQ2 comparator (PMID:41174170; "
            "noting initial #1-#3 remain retired); "
            "(2) Pair Ca2+/Mg2+-formulated Ca2+-oscillation/TLR9/DRG neurotox counter-screens against Kv7 openers "
            "(PDB 7CR2 Trp236 surface-density ceiling) with NHP C3-C5 phrenic and BA4 Betz EC80 bridging (testing "
            "<=3 mg lumbar IT reach) and single-entity ICH M3(R2) GLP IT tox; "
            "(3) Gate Stage 2 21 CFR 300.50 genotype-stratified 2-plex vs 3-plex testing on EALS-005 TMS SICI "
            "(<=5.5% RMT, PMID:42592079) + SDTC + CSF NPTX2 and an EC80<=3 mg/strand (6-9 mg Q8W-Q12W) margin."
        ),
    },
    "S06": {
        "key_quantitative_anchor": (
            "[MEASURED] 4-bucket 10-structure SARM1 Cryo-EM audit (apo-modeled autoinhibited 7CM5 [40% BB-loop "
            "resolved] & 9UGA [0 modeled NAD+ atoms in deposited coordinates, PMID:41138726], NAD+-bound 7CM6/33GI "
            "[2.25A HEK293F 100% resolved, 0.43 deg ARM hinge vs 7ANW]/7ANW, covalent dHNN 7DJT, activated 9UGJ "
            "[12.59A BB shift, 0.597A TIR RMSD vs 9TZY]) confirms primary ARM-TIR cavity variation across 7CM5-7ANW "
            "(62.4-201.2 A^3) is resolution/refinement-confounded rather than apo-pocket proof (apo MD required) and "
            "pre-formed secondary BB-loop bridge (148.9-170.9 A^3); 15/15 Lundback Table 2 (PMID:42156967; 31.6x "
            "Fig. 4i shift) & 122/122 Leahey BEIs (PMID:42380237; 8.6x med IC50/C_act, illustrative 39.9-79.7 h "
            "10x-band washout dwell [~37-75 h at median 8.6x]) confirm sub-IC50 activation (all 5 isolated TIR PDBs "
            "10RA/10RB/10RC/9MW1/9MW2 resolve 1-chain vs 3-chain filament 9TZW/9TZY/9UGJ); GoF 3D seam clustering is "
            "NULL after multiplicity (MWU p=0.0534, BH q=0.0783; missense-only p=0.1285, q=0.1713; Hop 2026 P=0.8592). "
            "Clinical landscape spans 4 molecules across 3 sponsors: LY3873862 (NCT07883590), NB-4746 (NCT07369076) + "
            "HV NB-9402 (ACTRN12626000650392), and SIR2501 (open-label ALS/CIPN ACTRN12626000441314 & CIPN Ph2 "
            "NCT07765446; v2.2 erratum: CTR20253552 is Sironax SIR4156 NAMPT activator, not SIR2501) plus preclinical "
            "ASHA-624; gated on Cys311Ala + intact-MS non-covalency, CD38-aware PD, 48-72h washout, MUNE/CMAP+NPTX2, "
            "& <1% GoF sequencing."
        ),
        "discriminating_next_test": (
            "Prioritize CNS-penetrant reversible non-covalent inter-protomer ARM-TIR T-lock glues (verifying Cys311Ala "
            "independence & intact-protein MS non-covalency vs PDB 7DJT, benchmarking clinical allosteric SIR2501 "
            "[ACTRN12626000441314 open-label ALS/CIPN Ph1b/2a, NCT07765446 CIPN Ph2, SfN 2026 PSTR091; distinct from "
            "SIR4156 CTR20253552] and preclinical ASHA-624) head-to-head against Disarm-lineage 3-chain BEXi prodrugs "
            "(PDB 9TZY, LY3873862 NCT07883590) and reversible orthosteric NB-4746 (NCT07369076) across 48-72 h "
            "simulated oral washout curves (5x -> 0.03x IC50; guarding against the illustrative 39.9-79.7 h 10x-band "
            "[~37-75 h at median 8.6x] sub-IC50 activation dwell window at t1/2=12-24 h) in WT, Cys311Ala, and "
            "p.L223P ARM-GoF human sALS motor axons +/- STMN2 rescue, paired with NAD+-stripped apo MD, enzymatic "
            "ecto-CD38 counter-screening, unbound CSF Ctrough,u >= IC80 (Kp,uu >= 0.30), MScanFit MUNE/CMAP + CSF "
            "NPTX2, and SARM1 KD ASO backup (PMID:40473123) for <1% ARM-broken GoF carriers."
        ),
    },
    "C019": {
        "primary_modality_specific": (
            "Brain-Penetrant JAK2-Sparing JAK1 or Dual TYK2/JAK1 (Arm B Exploratory, Tier 4 Parked; "
            "Oral Baricitinib 2-4 mg QD Arm A Retired on CNS PK/VTE)"
        ),
        "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY",
        "model_prior_dependency": (
            "COARSE_PRIOR_ONLY:Matched_basis_unbound_CSF_JAK1_15_to_16pct_IL6_IL2_7_to_11pct_IFNa_and_CSF_p80_to_ALS_Glia_mapping"
        ),
        "unsolved_hurdle_count": "3",
        "unsolved_hurdles_structured": (
            "HUMAN_IPSC_MN_MICROGLIA_TDP43_CLEARANCE_AND_JAK1_VS_TYK2_SELECTIVITY_GATE;"
            "HUMAN_UNBOUND_CSF_KPUU_AND_ENDOTHELIAL_VS_PARENCHYMAL_PD_PROOF;"
            "CALIBRATED_LIVING_CSF_GLIAL_STRATIFICATION_BEYOND_NULL_CXCL10_AND_VTE_FREE_SAFETY"
        ),
        "key_quantitative_anchor": (
            "[MEASURED] v2.2 unbundling separates EALS-019 into two arms: "
            "(1) Arm A (Oral Baricitinib 2-4 mg QD, CHEMBL2105759) is formally retired/dropped due to human CNS PK and "
            "thrombotic safety limits: NADALS (NCT05189106) 4 mg QD reached only 3.804 nM ALS CSF at 2 h (unbound "
            "whole-blood JAK1 occupancy 15.03% IL-6 / 16.32% IL-2 / 7.27-10.62% primary IFN-alpha pSTAT1 / "
            "1.13-2.72% cellular dsRNA-IFN vs peripheral 89.99% Cmax / 77.01% Cavg / 53.76% Cmin TPO-JAK2 "
            "thrombopoietic occupancy under FDA Boxed Warning for thrombosis/MACE; 1 PE SAE + 1 Hypersensitivity "
            "SAE + 1 DVT AE [binom p=0.087 for k=1 if concurrent DVT+PE in 1 patient / p=0.0035 for k=2 if 2 distinct "
            "patients vs 1.01% Hamad 24-wk ALS baseline] and 4/9 [44%] non-completion; flat CSF NfL -0.35% & CCL2 "
            "-4.95%; CSF CXCL10 fell -38.1% ALS / -29.8% AD / -25.6% AGC via endothelial/blood-CSF interface while "
            "Dellar 2025 UK ALS CSF DIA CXCL10 is null (plate-adj beta=+0.157, p=0.643; unadj p=0.595) and Ruf 2026 TDP-43-low neuronal ISGs are null); "
            "(2) Arm B (Brain-penetrant JAK2-sparing JAK1-only vs dual TYK2/JAK1, e.g., BHV-8000 PD-only NCT06976268, "
            "0 ALS trials) remains exploratory in Tier 4 Parked, gated on neuronal TBK1->IFN-beta->PSMB8 monomeric "
            "TDP-43 turnover safety (Sakai 2026 PMID:42834122; lumbar ventral horn IRF1 +1.144 p=0.00250 & PSMB8 elevated)."
        ),
        "discriminating_next_test": (
            "With Arm A (oral Baricitinib 2-4 mg QD) formally retired due to human CNS PK and thrombotic safety limits, "
            "test Kp,uu-verified brain-penetrant JAK2-sparing selective JAK1 vs dual TYK2/JAK1 inhibitors (and CRISPRi "
            "JAK1/TYK2/JAK2 comparators; BHV-8000 remains PD-only NCT06976268 with 0 ALS trials) across paired human "
            "TDP-43-stressed sALS iPSC-MN + reactive microglia co-cultures, co-measuring glial cytokine suppression "
            "against cell-autonomous neuronal TBK1->IFN-beta->IFNAR->PSMB8 monomeric TDP-43 turnover (Sakai 2026 "
            "PMID:42834122; excluding germline TBK1 LoF carriers PMID:25700176 / PMID:25803835) and pairing calibrated "
            "European/US chitinase-axis CSF glial stratification (CHIT1/GPNMB/CHI3L1/CHI3L2, NOT null CSF CXCL10) "
            "before any VTE-screened Phase 2."
        ),
    },
    "C022": {
        "key_quantitative_anchor": (
            "[MEASURED] Recessive Mendelian dHMN5/juvenile-ALS Hsp40 co-chaperone (OMIM 614881; 25/25 single-gene "
            "GRCh38 ClinVar P/LP variants in shared Exons 2-9 vs 0/25 in Zone A; 0/6 TDP-43 cryptic/APA events) "
            "depleted in Ruf 2026 TDP-43-low Exc_LINC00507 nuclei (-0.234, paired p=0.0244), Pineda BA4 oligos, "
            "NYGC cord, and C9-FTD homogenate DIA (-0.450, FDR=0.018; synaptosome -0.378, p=0.0081, FDR=0.224). "
            "v2.2 Intron-9 scan promotes Clean Window #1 chr2:219285574-219285591(+) (Pass-Clean >=2 mismatches, "
            "18 bp, GC=55.6%, Tm=65.28C, dG37=-22.49 kcal, CpG=0, max AVI=24.58 [Top 0.35% splicing], 2 ISS motifs "
            "[hnRNP A1/A2 + PTBP1], CLIP-free, WT AlphaGenome safe [-0.07% mean / -2.79% worst; 0/6 WT gain hits]), "
            "sparing 5'SS, Zone A CDS, and BP/PPT/3'SS chr2:219285940-219285986(+)."
        ),
        "discriminating_next_test": (
            "(1) Quantify cytosolic DNAJB2a vs ER-prenylated DNAJB2b ratios by targeted PRM/RT-ddPCR in sporadic ALS "
            "human spinal cord (gating zero-sum ERAD DNAJB2b depletion risk); "
            "(2) Benchmark intrathecal pan-CNS AAV-DNAJB2a cDNA (ENST00000392086.8, 277 aa; PMID:24023695 / "
            "PMID:26936937) head-to-head against promoted Clean Intron-9 ISS/IPA-competition Window #1 "
            "chr2:219285574-219285591(+) (Pass-Clean >=2 mismatches, max AVI=24.58, CLIP-free, WT-safe) and flanking "
            "Intron-9 microwalk oligos (strictly sparing 3'SS chr2:219285940-219285986(+)) with mature DNAJB2b 3'-UTR "
            "stability and BiP/HSPA5 + CHOP/DDIT3 ER-stress counter-screens in sALS iPSC-MN/oligo co-cultures."
        ),
    },
    "C023": {
        "key_quantitative_anchor_replacements": [
            (
                "cis-Golgi SNARE partners (NSF/STX5) pan-essential",
                "homozygous human YKT6 p.Y64C causes neurodevelopmental disorder with optic atrophy (while homozygous "
                "p.Y185C causes severe developmental delay and progressive infantile liver disease; both partial LoF "
                "disrupting autophagic flux, PMID:38522068) & pan-essential DepMap Chronos=-1.546 (25Q3, PNS=-1.490; "
                "-1.5425 across 1,258 lines; inhibition strictly contraindicated; modest Spiteri +0.217 p=0.00486 & "
                "Miedema +0.261 q=4.08e-4 bulk protein rises reflect stalled-autophagy accumulation while Ruf "
                "Exc_LINC00507 +0.225 p_sf=0.445 is null; scoped strictly to autophagy-fusion restoration/WT rescue); "
                "cis-Golgi SNARE partners (NSF/STX5) pan-essential",
            ),
        ],
        "discriminating_next_test": (
            "(1) Execute allele-split 19F-NMR/DSF ternary pocket-stabilizer screening in YKT6 p.Tyr64Cys "
            "(rs138273846, chr7:44206388:A>G, AVI=24.53; gnomAD v4.1 AF=0.061%, NFE AF=0.071%; Hop 2026 PMID:41917433 "
            "discovery case allele frequency 48/26,276=0.183%) knock-in human iPSC-MNs (rat DPC-bound PDB 3KYQ "
            "+85.1 A^3 cavity expansion + 3.46A Cys64-Cys66 disulfide trap PMID:20159557 vs human open PDB 6J74 "
            "PMID:32128853), verifying ternary [YKT6-Cys195-farnesyl + fragment] co-occupancy without ejecting "
            "endogenous Cys195-farnesyl, blocking PTAR1, or locking YKT6 in its closed autoinhibited state (requiring "
            "explicit conformational-opening and autophagosome-lysosome fusion-activity counter-screens given "
            "homozygous p.Y64C partial-LoF neurodevelopmental/optic-atrophy pathology PMID:38522068); "
            "(2) In non-carrier WT YKT6 sALS, test exterior Longin exosite stabilizers or PTAR1 170-bp Exon-2 "
            "skipping rescue (chr9:69750781-69750950(-)) while counter-screening cis-Golgi SNARE assembly "
            "(STX5/GOSR1/SEC22B/NSF)."
        ),
    },
    "DN-08": {
        "primary_modality_specific": (
            "Intrathecal 19-nt steric distal-PAS/DSE 2'-MOE SSO (Promoted Clean Window #3 chrX:47631600-47631618(-), "
            "Pass-Clean >=2 mismatches, Tm=65.29C; 0/9 direct PAS hexamer overlap) & cytoplasmic 3'Ext siRNA "
            "(initial gapmer #1 retired on CTNNB1/GTF3C1/XPO4 Warn)"
        ),
        "unsolved_hurdles_structured": (
            "PROAPOPTOTIC_DENDRITIC_VS_NEUROPROTECTIVE_SRF_SIGN_TEST;"
            "DISTAL_PAS_3RACE_AND_EXON1_6_QPCR_COUNTERSCREEN;"
            "PINEDA_VS_EDINBURGH_COHORT_REPLICATION"
        ),
        "key_quantitative_anchor": (
            "[MEASURED] TDP-43-selective 3.90-kb 3'Ext increases ELK1 FACS cortical neuronal nuclei (+76%), Ribo-seq "
            "(+1.12), and Western blot protein (PMID:41120751; Humphrey 2023 PMID:36482247); v2.2 steric distal-PAS "
            "microwalk replaces retired Warn gapmers (#1 CTNNB1/GTF3C1/XPO4, #2 ERBB4/KCND3/DAB1) by promoting Clean "
            "19-nt steric DSE Window #3 chrX:47631600-47631618(-) (Pass-Clean >=2 mismatches, GC=52.6%, Tm=65.29C, "
            "dG37=-23.84 kcal, CpG=0, max AVI=14.55, CLIP-free, WT AlphaGenome RNA_SEQ-neutral; note 0/9 clean/caution "
            "steric windows overlap canonical ATTAAA/AATAAA hexamers directly, requiring 3'-RACE verification), YET "
            "Pineda BA4_Exc is null (p=0.3675), HeLa ELK1_unique vs ELK4_unique regulons show 0 divergence across "
            "6 contrasts, and hemizygous Xp11.23 constraint (LOEUF=0.341) mandates canonical Exon 1-6 counter-screening."
        ),
        "discriminating_next_test": (
            "Benchmark promoted Clean 19-nt steric distal-PAS/DSE Window #3 chrX:47631600-47631618(-) "
            "(Pass-Clean >=2 mismatches, Tm=65.29C, CLIP-free; confirming distal-PAS suppression via 3'-RACE given "
            "0/9 direct ATTAAA/AATAAA overlap) and cytoplasmic 3'Ext siRNA in hemizygous XY TDP-43-KD human iPSC-MNs, "
            "requiring canonical Exon 1-6 qPCR and total/pSer383-ELK1 immunoblot counter-screens (ruling out premature "
            "transcription termination or 3'->5' exosome trimming of proximal ELK1) to adjudicate dendritic "
            "pro-apoptotic vs nuclear SRF-trophic directionality."
        ),
    },
    "L03": {
        "key_quantitative_anchor_replacements": [
            (
                "complete-covariate gc+sex+age+pmi OLS n=25 [20 ALS vs 5 Ctrl] adj_beta=-0.8613, adj p=0.00777 without neuronal-proportion adjustment)",
                "complete-covariate gc+sex+age+pmi OLS n=25 [20 ALS vs 5 Ctrl] adj_beta=-0.8613, adj p=0.00777 without "
                "neuronal-proportion adjustment; v2.2 DESeq2 non-MT normalization confirms lumbar ventral horn depletion "
                "[-0.719 p=0.00143 q=0.0083; neuronal-mass-adjusted -0.345 p=0.0180])",
            ),
        ],
    },
    "C001": {
        "key_quantitative_anchor_replacements": [
            (
                "<=25bp 2-mm pre-mRNA count=4 triggering Caution)",
                "<=25bp 2-mm pre-mRNA count=4 triggering Caution; v2.2 adds backup Pass-Clean 19-mer #4 "
                "chr19:17642553-17642571(-) [0 hits all tiers, CpG=1 (5mC req.), WT-safe] alongside promoted #2 "
                "and Nature 2026 Keuss et al. PMID:43015463)",
            ),
        ],
    },
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "<=25bp 2-mm pre-mRNA count=2 triggering Caution;",
                "<=25bp 2-mm pre-mRNA count=2 triggering Caution; v2.2 adds backup Pass-Clean 19-mer #4 "
                "chr8:79616821-79616839(+) [0 hits all tiers, CpG=1 (5mC req.), max AVI=23.57, WT-safe], DESeq2 "
                "non-MT Visium lumbar ventral horn depletion [-2.048 p=5.09e-4 q=0.0059; neur-adj -0.777 p=0.00222, "
                "GSE330224], & Liang 2026 GRN-STMN2 rescue PMID:43043758;",
            ),
        ],
    },
    "DN-01": {
        "key_quantitative_anchor_replacements": [
            (
                "0 pLI flags, max_AVI=16.16)",
                "0 pLI flags, max_AVI=16.16; v2.2 full-Intron-10 MaxEntScan confirms 0 proximal (<250 bp) downstream "
                "donors >=5 bits [6 distal full-Intron-10 donors, 0 IPA PAS hexamers; 0.575% AlphaGenome UG-ablated "
                "floor] and excludes 4/4 cryptic 3'SS windows on WT splicing perturbation)",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "within-donor causality & sALS treatment direction open);",
                "within-donor causality & sALS treatment direction open; v2.2 GSE330224 DESeq2 non-MT motor cortex "
                "Layer 5 null [+0.015 p=0.729] & Feneberg CTX soluble [-0.321 p=0.00182] vs Spiteri [+0.308 adj "
                "p=0.0437] protein-sign flip);",
            ),
        ],
    },
    "DN-19": {
        "key_quantitative_anchor_replacements": [
            (
                "single-arm Phase 2 NCT03580616 N=43 terminated for IRB noncompliance)",
                "single-arm Phase 2 NCT03580616 N=43 terminated for IRB noncompliance; posted uncontrolled results "
                "report 12/37 [32.4%] all-cause SAEs, no concurrent placebo)",
            ),
        ],
    },
    "S09": {
        "key_quantitative_anchor_replacements": [
            (
                "Selected May 2025 for Phase 2/3 HEALEY ALS Platform Trial",
                "Selected May 2025 for Phase 2/3 HEALEY ALS Platform Trial (v2.2 note: Chang & Dubnau 2026 "
                "10.64898/2026.11.16.767080 [preprint] implicates non-RT HERV-K RNA->PETANS toxicity alongside "
                "LINE-1 RT blockade)",
            ),
        ],
    },
}

UPD_2026_11_30_01: dict[str, str] = {
    "update_id": "UPD-2026-11-30-01",
    "date_iso": "2026-11-30",
    "release_tag": "v2.2.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-006;EALS-001;EALS-002;EALS-041;EALS-022;EALS-034",
    "decision_impact": (
        "Splice-Window Registry Expanded to 35 GRCh38 Windows (12 Promoted Clean/Caution Leads): "
        "Promotes Pass-Clean KCNQ2 #5, DNAJB2 #1 & Steric Distal-PAS ELK1 #3; Adds Pass-Clean Backup "
        "19-Mers for UNC13A #4 & STMN2 #4 and KCNQ2 ASO 13 Trim #4; Excludes 4/4 ATG4B 3'SS Windows"
    ),
    "headline": (
        "Joseph 2025 All-17 KCNQ2 smASO Audit, 6 New Pass-Clean/Anchored GRCh38 Splice Windows "
        "(KCNQ2, DNAJB2, ELK1, UNC13A, STMN2) & ATG4B Full-Intron-10 MaxEntScan Shunting Gate"
    ),
    "prior_state_or_assumption": (
        "After v2.1 retired all 3 initial KCNQ2 windows and both ELK1 gapmer windows, KCNQ2 (EALS-006), "
        "ELK1 (EALS-041), and DNAJB2 (EALS-022) lacked off-target-clean promoted GRCh38 search windows; "
        "UNC13A (#2) and STMN2 (#2) carried Caution status on <=25-bp 2-mm splice hits; and ATG4B (EALS-034) "
        "downstream donor shunting had not been scanned across full Intron 10 or tested against 3'SS alternatives."
    ),
    "new_evidence_or_revision": (
        "(1) KCNQ2 (EALS-006) All-17 Joseph 2025 Analysis & 40-Window Microwalk: Coordinate-only GENCODE v46 scanning "
        "across all 17 smASOs in Joseph et al. 2025 (PMID:41174170) shows functional lead ASO 2 (smKCNQ2) fails "
        "with 65 exact 0-mm pre-mRNA gene hits, ASO 9 (-90.1% skip; Caution) hits a -4.31% WT AlphaGenome "
        "canonical-inclusion ISE hazard across Exon 5 +6..+15 bp (resolved by shifted 16-mer "
        "chr20:63442383-63442398(-): -1.50% WT safe, 5/5 ISS-concordant), and active ASO 13 (-57.8% skip; "
        "Warn solely on deep-intronic non-gapmer hits) is WT-neutral (-0.18%). Appends 2 new KCNQ2 windows "
        "(keeping #1-#3 retired): #4 chr20:63442120-63442137(-) (18-nt ASO 13 trim, Caution, Tm=58.99C, "
        "max AVI=11.02, WT-safe -0.18%, 0 bp null-ASO overlap) and promoted Clean anchor #5 "
        "chr20:63442048-63442065(-) (Pass-Clean >=2 mismatches, 18 bp, 341 bp downstream of Exon 5 5'SS, "
        "GC=55.6%, Tm=65.96C, dG37=-22.68 kcal, CpG=0, max AVI=4.98, hnRNP A1/A2 ISS, CLIP-free, WT-safe -0.35%, "
        "0 bp null-ASO overlap; explicitly classified as a WT-ISE- and off-target-safe microwalk anchor pending "
        "head-to-head TDP-43-KD cellular potency vs ASO 13 and shifted 16-mer ASO 9); "
        "(2) DNAJB2 (EALS-022), ELK1 (EALS-041) & Backup UNC13A/STMN2 Pass-Clean Windows: Promotes DNAJB2 "
        "Intron-9 ISS/IPA-competition Window #1 chr2:219285574-219285591(+) (Pass-Clean >=2 mismatches, 18 bp, "
        "GC=55.6%, Tm=65.28C, CpG=0, max AVI=24.58 [Top 0.35% splicing], 2 ISS motifs, CLIP-free, WT-safe "
        "-0.07% mean / -2.79% worst; 0/6 WT splicing gain hits) and steric distal-PAS/DSE ELK1 Window #3 "
        "chrX:47631600-47631618(-) (Pass-Clean >=2 mismatches, 19 bp, GC=52.6%, Tm=65.29C, CpG=0, max AVI=14.55, "
        "CLIP-free, RNA_SEQ-neutral; note 0/9 clean/caution steric windows directly overlap ATTAAA/AATAAA "
        "hexamers, requiring 3'-RACE + Exon 1-6 counter-screens). Adds 19-nt Pass-Clean backup windows (0 hits "
        "all tiers, CpG=1 [5mC required], WT-safe) for UNC13A #4 chr19:17642553-17642571(-) (Tm=62.64C, "
        "max AVI=23.10) and STMN2 #4 chr8:79616821-79616839(+) (Tm=73.65C, max AVI=23.57) while retaining "
        "promoted Caution #2 leads; "
        "(3) ATG4B (EALS-034) Full-Intron-10 MaxEntScan & 3'SS Exclusions: Scanning full Intron 10 finds 0 "
        "proximal (<250 bp) downstream 5'SS donors >=5 bits (6 distal full-Intron-10 donors, 2 upstream "
        "cryptic-exon donors, 0 IPA PAS hexamers; AlphaGenome UG-ablated max cryptic PSI=0.575% below 5% "
        "calibration floor, Arm 2A donor KO max downstream donor prob=0.00044), while 4/4 tested cryptic 3'SS "
        "windows are excluded on WT AlphaGenome splicing perturbation, confirming 5'SS Window #2 as lead."
    ),
    "portfolio_and_gate_consequence": (
        "Expands the unified GRCh38 splice-window registry from 29 to 35 windows (9 Pass Clean, 16 Caution, "
        "5 Warn, 5 Fail; 12 promoted Clean/Caution leads, 0 Warn/Fail leads) across KCNQ2, DNAJB2, ELK1, UNC13A, "
        "and STMN2 while keeping all 55 portfolio ranks and verdicts unchanged."
    ),
    "primary_sources": "PMID:41174170;PMID:35197628;PMID:36927019;PMID:39305312;PMID:41120751;PMID:15285897",
    "verification_anchor": (
        "RUN-P4-008;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-006;FLAGSHIP-EALS-001;FLAGSHIP-EALS-002;FLAGSHIP-EALS-034"
    ),
}

UPD_2026_11_30_02: dict[str, str] = {
    "update_id": "UPD-2026-11-30-02",
    "date_iso": "2026-11-30",
    "release_tag": "v2.2.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-019;EALS-030",
    "decision_impact": (
        "v2.2.0 EALS-019 Unbundling (Oral Baricitinib 2-4 mg QD Arm A Retired on CNS PK/VTE Limits; "
        "Brain-Penetrant JAK2-Sparing JAK1/TYK2 Arm B Retained in Tier 4 Parked); SARM1 4-Bucket 10-Structure "
        "Cryo-EM, 15/15 Lundback BEXi & Null GoF Seam Clustering Adjudicated"
    ),
    "headline": (
        "EALS-019 Arm A/B Split (Oral Baricitinib Retired; JAK1/TYK2 Parked) & SARM1 (EALS-030) "
        "10-Structure Cryo-EM, BEXi Washout Dwell & GoF Clustering Adjudication"
    ),
    "prior_state_or_assumption": (
        "EALS-019 bundled oral Baricitinib (2-4 mg QD) together with untested brain-penetrant JAK2-sparing "
        "JAK1/TYK2 inhibitors inside a single Tier 4 Parked entry; and SARM1 (EALS-030) primary ARM-TIR "
        "seam breathing, full Lundback Table 2 BEXi windows, isolated TIR monomer vs filament crystallography, "
        "and rare ALS GoF variant 3D seam enrichment had not been evaluated across all 10 PDB entries."
    ),
    "new_evidence_or_revision": (
        "(1) v2.2.0 EALS-019 Arm A/B Unbundling: Matching NADALS "
        "(NCT05189106) 4 mg QD ALS CSF (3.804 nM at 2 h) to matched-basis human whole-blood assays yields "
        "only 15.03% unbound IL-6 / 16.32% unbound IL-2 / 7.27-10.62% primary IFN-alpha pSTAT1 / 1.13-2.72% "
        "cellular dsRNA-IFN occupancy (46.37% biochemical JAK1 IC50=4.4 nM) against peripheral 89.99% Cmax / "
        "77.01% Cavg / 53.76% Cmin TPO-JAK2 thrombopoietic occupancy under FDA Boxed Warning for thrombosis "
        "and MACE, alongside 1 PE SAE, 1 Hypersensitivity SAE, 1 DVT AE (binomial p=0.087 for k=1 if concurrent "
        "DVT+PE in 1 patient / p=0.0035 for k=2 if 2 distinct patients vs 1.01% Hamad 24-wk ALS baseline), "
        "4/9 (44%) non-completion, and flat ALS CSF NfL (-0.35%) and CCL2 (-4.95%). Because CSF CXCL10 dropped "
        "across ALS (-38.1%), AD (-29.8%), and AGC (-25.6%) via endothelial/blood-CSF exposure while Dellar 2025 "
        "UK ALS CSF DIA CXCL10 is null (plate-adj beta=+0.157, p=0.643; unadj p=0.595) and Ruf 2026 neuronal ISGs are null, Arm A (oral Baricitinib "
        "2-4 mg QD) is formally retired/dropped due to human CNS PK and thrombotic safety limits, while Arm B "
        "(brain-penetrant JAK2-sparing JAK1-only vs dual TYK2/JAK1, e.g., BHV-8000 PD-only NCT06976268, 0 ALS "
        "trials) remains exploratory in Tier 4 Parked (#27/55) gated on Sakai 2026 (PMID:42834122) neuronal "
        "TBK1->IFN-beta->PSMB8 monomeric TDP-43 turnover; "
        "(2) SARM1 (EALS-030) 4-Bucket 10-Structure Cryo-EM Analysis: Aligning 10 Cryo-EM entries across "
        "apo-modeled autoinhibited 7CM5 (40.0% BB-loop resolved) & 9UGA (0 modeled NAD+ atoms in deposited "
        "coordinates, PMID:41138726), NAD+-bound 7CM6/33GI (2.25A HEK293F 100% ARM/TIR/BB resolved, 0.43 deg "
        "hinge vs 7ANW)/7ANW, covalent dHNN 7DJT, and activated 9UGJ (12.59A max BB shift vs 7ANW, 0.597A TIR "
        "RMSD vs 9TZY, 3-chain SIR3-ADPR bridge) demonstrates that primary ARM-TIR bridge volumes (7CM5=201.2, "
        "7CM6=175.5, 9UGA=157.4, 33GI=79.3, 7ANW=62.4, 7DJT=226.5 A^3) are resolution- and refinement-confounded "
        "across studies (prohibiting apo-pocket claims without NAD+-stripped apo MD), whereas the secondary "
        "BB-loop bridge is consistently pre-formed (170.9 A^3 in 33GI / 148.9 A^3 in 7ANW); "
        "(3) BEXi Activation Dwell, Isolated TIR & Null GoF Clustering: Parsing all 15 Lundback Table 2 "
        "compounds (PMID:42156967; 31.6x Fig. 4i cross-system shift; NB-3 hNGN2 vs Leahey 12.6x) alongside "
        "122/122 Leahey BEIs (PMID:42380237; 8.6x median IC50/C_act, IQR 5.1-9.7x) maps an illustrative "
        "39.9-79.7 h oral washout dwell across a 10x sub-IC50 activation band (~37-75 h at median 8.6x, "
        "t1/2=12-24 h); all 5 isolated TIR crystal structures (10RA/10RB/10RC/9MW1/9MW2, C-alpha RMSD "
        "0.479-0.604A vs 9TZY) bridge only 1 TIR chain vs 3 chains in active filaments (9TZW/9TZY/9UGJ); and "
        "rare ALS GoF 3D seam clustering is downgraded to NULL after multiplicity/sensitivity controls (combined "
        "MWU p=0.0534, BH q=0.0783; missense-only p=0.1285, q=0.1713; Hop 2026 MOESM6 P=0.8592, best domain "
        "Bonferroni P=0.4358)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves EALS-019 at #27/55 (Tier 4 Parked) scoped strictly to untested brain-penetrant JAK2-sparing "
        "Arm B while formally retiring oral Baricitinib 2-4 mg QD Arm A on CNS PK and thrombotic safety limits "
        "(keeping all 55 portfolio accessions unchanged), and tightens EALS-030 3D Cryo-EM, BEXi washout dwell, "
        "and GoF clustering claims."
    ),
    "primary_sources": (
        "NCT05189106;NCT06976268;PMID:42834122;PMID:42156967;PMID:42380237;PMID:41138726;PMID:33185189;"
        "PMID:33944777;PMID:41917433;PMID:38371336;PMID:33053563;PMID:39441150;PMID:40846996;"
        "PMID:41948869;PMID:40529094;PMID:20363976;PMID:24727309"
    ),
    "verification_anchor": "RUN-P4-008;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030",
}

UPD_2026_11_30_03: dict[str, str] = {
    "update_id": "UPD-2026-11-30-03",
    "date_iso": "2026-11-30",
    "release_tag": "v2.2.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-002;EALS-015;EALS-017;EALS-019;EALS-022;EALS-030;EALS-031;EALS-055",
    "decision_impact": (
        "Independent European/UK CSF, Sorted-Nuclei & Muscle-Origin Analyses Replicate Symptomatic Glial "
        "CHIT1/GPNMB/CHI3L1/CHI3L2 (Null CXCL10 & Null Neuronal ISGs), Flag Orthopedic Hemolysis & "
        "Skeletal-Muscle Plasma Enrichment (OR=3.38), and Yield 0 Blind Multi-Cohort Target Promotions"
    ),
    "headline": (
        "Ruf 2026 Sorted-Nuclei Calibration, Feneberg/Spiteri/Miedema Multi-Cohort Proteomics, "
        "Dellar UK 4-Arm CSF DIA, Roca-Pereira Hemolysis Audit & PXD060425 Skeletal-Muscle Filter"
    ),
    "prior_state_or_assumption": (
        "Sorted TDP-43-low neuronal nuclei (Ruf 2026) had not been checked for layer-composition, UMI "
        "collapse, or length-matched CLIP-negative false-positive inflation; SCFD1 and HDAC6 lacked "
        "cross-compartment Feneberg vs Spiteri protein checks; European CSF glial markers (Dellar 2025, "
        "Roca-Pereira 2026) lacked plate/hemolysis controls; and pre-diagnostic UK Biobank ALS plasma "
        "proteome hits (Ran 2026) had not been filtered for skeletal-muscle denervation release."
    ),
    "new_evidence_or_revision": (
        "(1) Ruf 2026 Sorted-Nuclei Calibration & Blind Proteome Triage: Across n=10,662 QC-clean B2 nuclei "
        "(8 paired donors in homogeneous Exc_LINC00507; DESeq2 non-MT/ribo median-of-ratios), TDP-43-low "
        "nuclei show 0.554x median UMI collapse and L2/3 enrichment (77.6% vs 47.0% in TDP-43-high), driving "
        "a 26.3% genome-wide p<0.05 rate (36.5% pooled Exc; 36.0% on length-matched CLIP-negative genes; "
        "unbiased S6 cAPA vs neg-50 p=0.896). STMN2 (-0.445, exact sign-flip p=0.00781), DNAJB2 (-0.234, "
        "paired p=0.0244), and CYFIP2 (-0.111, p=0.0193) replicate loss, whereas neuronal STAT1 (+0.212), "
        "PSMB8 (-0.202), and ISGs are null (separating Kozareva S7 STAT1 inferred TF activity from direct "
        "neuronal mRNA induction). Cross-referencing Feneberg Oxford 4-fraction proteomics (SCFD1 CTX soluble "
        "-0.321 p=0.00182 vs Spiteri +0.308 adj p=0.0437 sign flip; HDAC6 null; TARDBP CTX insoluble +0.449 "
        "p=0.0120) against Spiteri, Munich BA6, Miedema FTLD-TDP-C, and Dargan GSE299341 yields 0 blind "
        "target promotions (2/723 S11 concordant hits PREX1/PDE1C fail ALS-specific replication/druggability); "
        "(2) Dellar 2025 UK 4-Arm CSF DIA (PMID:39548852, N=140: 48 CH_C9, 39 CH_NEG, 29 ALS, 24 FTD; median "
        "pool CV=12.5%): Plate-adjusted models strongly replicate symptomatic ALS elevation of CHIT1 "
        "(+2.435, p=1.76e-6), GPNMB (+0.689, p=9.94e-8), CHI3L1 (+0.868, p=1.60e-10), and CHI3L2 (+1.440, "
        "p=2.33e-11) in symptomatic ALS vs CH_NEG while CH_C9 presymptomatic carriers show modest UCHL1 "
        "elevation (+0.261, p=0.00429, high pool CV=29.2%); CSF CXCL10 is null (det=36.4%, plate-adj beta=+0.157, "
        "p=0.643; unadj +0.176, p=0.595) and NEFL/NEFH sit below untargeted DIA LOQ (0.0% detected); "
        "(3) Roca-Pereira 2026 Spain CSF SWATH-MS (PMID:41776751) & Muscle-Origin Plasma Filter (PXD060425): "
        "Orthopedic spinal-anesthesia controls in Roca-Pereira carry severe blood/hemolysis contamination "
        "(blood index ALS-minus-CTL z=-1.331, p=4.69e-6; PPBP r=0.765, blood-adj p=6.20e-14), whereas "
        "synaptic NPTX2 survives blood adjustment (-1.529, p=4.56e-4; CHIT1 blood-adj p=0.0593). Intersecting "
        "Ran 2026's 137 UK Biobank plasma hits against human ALS skeletal muscle proteomics (PXD060425, "
        "n=5v5; MYH1 -1.023, MAPT detected in muscle) reveals 41/137 (29.9%) muscle-expressed proteins vs "
        "328/2,922 (11.2%) UKB Olink background (Fisher OR=3.378, one-sided p=7.94e-9), showing denervated "
        "skeletal-muscle leakage heavily enriches plasma biomarkers."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves all 55 portfolio verdicts (0 blind additions), validates EALS-017 symptomatic CSF glial "
        "markers across independent UK DIA while confirming null CSF CXCL10 (supporting EALS-019 Arm A "
        "retirement), documents SCFD1 protein-sign discordance on EALS-015, and adds hemolysis and "
        "skeletal-muscle leakage gates for blood/CSF biomarker triage."
    ),
    "primary_sources": (
        "PMID:41803120;PMID:41028049;PMID:40713859;PMID:40737092;PMID:39548852;PMID:41776751;"
        "PMID:42509371;PMID:40826370;PMID:41256508"
    ),
    "verification_anchor": "RUN-P4-008;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-002;FLAGSHIP-EALS-031",
}

UPD_2026_11_30_04: dict[str, str] = {
    "update_id": "UPD-2026-11-30-04",
    "date_iso": "2026-11-30",
    "release_tag": "v2.2.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-002;EALS-007;EALS-015;EALS-017;EALS-019;EALS-054;EALS-055",
    "decision_impact": (
        "GSE330224 Visium QC + DESeq2 Non-MT Normalization Retracts MTC Layer 5 Hits (0 FDR<0.05) "
        "While Preserving LSC Ventral Horn STMN2/CYFIP2/CHIT1/GPNMB/NAMPT/IRF1/PSMB8; Non-NYGC snRNA "
        "Confirms 0/1,580 Exact-Perm FDR Hits, Zelic Venular/Capillary Remodeling & 0/7 Oral OATP1A2 Hits"
    ),
    "headline": (
        "Barretto GSE330224 Spatial Visium QC & DESeq2 Non-MT Re-Analysis + Takeuchi/Zelic Non-NYGC "
        "snRNA Vascular Zonation & Human BBB OATP1A2/ABCC5 Drug-Transport Audit"
    ),
    "prior_state_or_assumption": (
        "Companion spatial transcriptomics (GSE330224) had not been filtered for Barretto Table S5 excluded "
        "arrays or tested for mitochondrial-fraction denominator drift under raw total-UMI CPM; non-NYGC "
        "snRNA cohorts (Takeuchi 2026, Zelic 2025) had not been audited with exact small-N permutation tests "
        "and endothelial zonation checks; and Omar 2025's SLCO1A2/ABCC5 BBB mRNA drops had not been checked "
        "against human BBB QTAP protein levels and ChEMBL oral ALS drug substrate data."
    ),
    "new_evidence_or_revision": (
        "(1) GSE330224 Spatial Visium QC & DESeq2 Non-MT Normalization (LSC n=24v8, MTC post-QC n=33v8, "
        "18 paired donors; max VIF=1.084, min df=27): Applying Barretto Table S5 exclusions removes 25 failed "
        "MTC arrays (6 fully excluded donors). Raw total-UMI CPM induced severe genome-wide positive inflation "
        "in MTC Layer 5 (median +0.244, 89.9% of 11,414 non-MT genes positive) via ALS mitochondrial drop; "
        "switching to DESeq2 non-MT median-of-ratios centers the genome (median +0.025, 55.4% pos) and retracts "
        "MTC Layer 5 to 0/70 within-domain panel FDR<0.05 hits (SCFD1 +0.015 p=0.729; IL1RL1 +0.984 p=0.195), "
        "while preserving 35/70 panel FDR<0.05 hits in LSC Ventral Horn including STMN2 (-2.048 p=5.09e-4 "
        "q_panel=0.0059, q_4d=0.0149; neur-adj -0.777 p=0.00222), CYFIP2 (-0.719 p=0.00143 q_panel=0.0083, "
        "q_4d=0.0234; neur-adj -0.345 p=0.0180), CHIT1 (+2.275 p=9.69e-4 q_panel=0.0075, q_4d=0.0195), GPNMB "
        "(+1.089 p=0.00394 q_panel=0.0131, q_4d=0.0355), NAMPT (+1.127 p=0.00427 q_panel=0.0136, q_4d=0.0372), "
        "IRF1 (+1.144 p=0.00250 q_panel=0.0103), and PSMB8 (+0.625 p=0.00322 q_panel=0.0113; IL1RL1 remains "
        "isoform-blind in 3'-Visium, and limb vs bulbar differences are flagged strictly as exploratory "
        "mediator/collider sensitivities); "
        "(2) Non-NYGC snRNA (Takeuchi 2026 Japanese LSC/M1 & Zelic 2025 human cervical spinal cord; GSE314526 "
        "excluded as NYGC/Edinburgh human bulk motor cortex sharing 15 donors with GSE330224; 3 Zelic donors "
        "5951/6314/6350 overlap Omar MOESM3): Across 1,580 disjoint lineage x gene tests, "
        "exact doubled-permutation yields 0/1,580 study-wide FDR<0.05 hits (vs 12 anticonservative Welch "
        "FDR<0.05 hits; Takeuchi Oligo-4 diff=-0.088, exact perm p=0.0476). Takeuchi endothelial nuclei fail "
        "donor power (<25 nuclei), while Zelic pure endothelial nuclei (8v4 donors) show severe vascular "
        "zonation remodeling (capillary fraction drops 1.85x from 0.125->0.067 while venular ACKR1 surges "
        "13.9x from 23.9->333.2 CPM) plus oligodendrocyte ambient RNA (strict zero-oligo gate failed), "
        "classifying endothelial replication as unproven due to vascular-zonation remodeling and oligodendrocyte "
        "ambient RNA confounding; "
        "(3) BBB OATP1A2/ABCC5 Transport Physics: Zelic cervical cord shows glia-wide SLCO1A2 downregulation "
        "across Endothelial (-3.555, exact perm p=0.00808; attenuates to -1.803, p=0.099 after ambient_oligo_z "
        "adjustment), Astrocyte (-1.326, p=0.00404), and Microglia (-0.852, p=0.00404), "
        "primary human BBB QTAP proteomics places OATP1A2 below LLOQ, and ChEMBL querying yields 0/7 active "
        "oral portfolio ALS drugs as OATP1A2 or ABCC5 substrates (hepatic OATP1B1/1B3 governs ICH M12 DDI)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves all 55 portfolio verdicts (0 changes), retracts spurious raw-CPM MTC Layer 5 inflation "
        "while reinforcing LSC Ventral Horn STMN2/CYFIP2/CHIT1/GPNMB/NAMPT/IRF1/PSMB8 signals, prevents "
        "over-claiming endothelial replication in small-N venule-shifted snRNA, and retires SLCO1A2/ABCC5 "
        "BBB mRNA shifts as an active PK barrier for current oral portfolio drugs."
    ),
    "primary_sources": (
        "10.64898/2026.07.24.740361;PMID:40087396;PMID:41218062;PMID:40132594;PMID:21291474;"
        "PMID:21707071;PMID:30735053"
    ),
    "verification_anchor": "RUN-P4-008;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-002;FLAGSHIP-EALS-007",
}

UPD_2026_11_30_05: dict[str, str] = {
    "update_id": "UPD-2026-11-30-05",
    "date_iso": "2026-11-30",
    "release_tag": "v2.2.0",
    "update_category": "CLINICAL_TRIAL",
    "affected_ids": "EALS-030;EALS-023;EALS-001;EALS-002;EALS-033;EALS-052;EALS-019;EALS-056",
    "decision_impact": (
        "Prior v2.1 CTR20253552 Erratum Corrected (SIR4156 vs SIR2501); YKT6 (EALS-023) Upgraded to Restoration-Only "
        "(p.Y64C LoF Syndrome); DNAJC7 Logged on Chaperone-Augmentation Watch; 0/34 Pre-Docking Essentiality/3D/MPO "
        "Survivors & 0/20 Tracked CT.gov Trial Status Flips"
    ),
    "headline": (
        "v2.1 CTR20253552 Erratum (SIR4156 vs SIR2501), YKT6 & DNAJC7 Updates, Pre-Docking Small-Molecule Triage "
        "(0/34 Survivors) & Late-2026 Clinical/Preprint Delta Review"
    ),
    "prior_state_or_assumption": (
        "Prior v2.1 release notes cited Chinese registry ID CTR20253552 as Sironax's SARM1 inhibitor SIR2501; "
        "YKT6 (EALS-023) lacked the homozygous p.Y64C human neurodevelopmental/optic-atrophy LoF phenotype; "
        "Hop 2026, Ryan 2025, and Kim 2022 screens had not been gated through human essentiality, 3D pocket, "
        "and RDKit CNS MPO triage; and late-2026 clinical trials, preprints, and Caggiano supplemental tables "
        "needed live verification before v2.2.0 release."
    ),
    "new_evidence_or_revision": (
        "(1) v2.1 Erratum Fix (CTR20253552 = SIR4156, NOT SIR2501): Primary registry verification establishes that "
        "CTR20253552 is Sironax's NAMPT activator SIR4156, whereas SARM1 allosteric inhibitor SIR2501 is "
        "registered under ANZCTR ACTRN12626000441314 (SIR2501-GLB-201 open-label ALS/CIPN) and US CIPN Phase 2 "
        "NCT07765446 (SfN 2026 PSTR091/PSTR357), corrected across all active v2.2 surfaces (while preserving "
        "frozen historical archive tables untouched); "
        "(2) YKT6 (EALS-023) Restoration-Only Upgrade & DNAJC7 Chaperone-Augmentation Watch: Homozygous "
        "YKT6 p.Y64C causes human neurodevelopmental disorder with optic atrophy (while homozygous p.Y185C "
        "causes severe developmental delay and progressive infantile liver disease; both partial LoF disrupting "
        "autophagic flux, PMID:38522068) atop DepMap Chronos=-1.546 (25Q3, PNS=-1.490; -1.5425 across 1,258 "
        "lines; Hop 2026 meta P=1.50e-9, disc OR=2.84, rep OR=2.54), strictly contraindicating YKT6 inhibition "
        "and scoping EALS-023 to autophagy-fusion restoration/WT rescue. DNAJC7 (ENSG00000168259) is logged on "
        "chaperone-augmentation watch in the Living Research Log: sole non-portfolio exome-wide Bonferroni hit "
        "in Hop 2026 (MOESM6 P=8.77e-8 < 2.89e-6; singletons high-impact OR=7.61, P=4.58e-4; Farhan 2019 "
        "PMID:31768050; pLI=1.000, LOEUF=0.396, DepMap=-0.064), where LoF risk polarity contraindicates "
        "inhibition and 0 experimental human PDBs exist; "
        "(3) Pre-Docking Triage of 34 Non-Portfolio Candidates (0/34 Small-Molecule Docking Survivors): CAPN2 (ENSG00000162909; "
        "druggable, Hop nominal protective LoF OR=0.382 P=0.0164 but p.I530V failed replication P=0.169; "
        "opposite-sign Ruf Exc_LINC00507 -0.521 p_sf=0.0234 vs Miedema +1.007; CAPN1/SPG76 selectivity hurdle), "
        "VPS35 (retromer stabilizer chemistry failed CNS MPO: R55 MPOv1/v2=3.78/2.78, 2 Brenk; 2a/XFZ "
        "3.40/2.40, 3 Brenk, Site A contacts Asp620 at 3.29A in 8R0J & sits 4.33A from 8RKS arch F, while "
        "Site B bridges VPS29-B 2.96A to VPS35-D 2.56A in 8R02; 9Q8M lacks VPS29; "
        "TPT-172 4.27/3.43, 2 Brenk), ATIC (all 5/5 human PDBs 5UZ0/5UY8/1P4R/1PL0/1PKX catalytic antifolate; "
        "Lometrexol TPSA=187.5 q=-2 MPOv2=2.40; recessive AICA-ribosiduria PMID:15114530/PMID:32557644; "
        "Feneberg SPC insol AD vs non-AD [Alzheimer's disease contrast] +0.457 p=0.0176 & Ruf +0.204 p_sf=0.117 "
        "implicating gliosis), AK4 "
        "(sub-threshold Hop P=7.96e-6 OR=18.88 LoF risk, Spiteri MCx -0.362 adj p=0.0196, Feneberg SPC insol "
        "ALS vs non-ALS -0.560 p=0.0178 / ALS vs CTL -0.469 p=0.149, Ruf -0.498 p_sf=0.0234), Ryan 2025 "
        "(11 Halo-Up/IF-Down artifacts; concordant Down BORCS2/6/7 vs discordant obligate heterodimer NAE1 "
        "[IF Down] / UBA3 [IF Up]; LoF-tolerant METTL21A lacks human ALS anchor, Hop gene-level MOESM6 "
        "P=0.066 [nominal opposite-sign URV OR=3.83, P=0.028]), and Kim 2022 (HeLa carcinoma model STMN2=0; ATP6V1A "
        "pLI=1.00 Chronos=-1.964 DEE93 PMID:40225911/PMID:38837572; Etidronate q=-3 MPOv2=3.0; ATXN2 ASO "
        "BIIB105 NCT04494256 TERMINATED) yield 0 new small-molecule 3D docking promotions; "
        "(4) Late-2026 Clinical/Preprint Delta & Supplemental Check: 0/20 tracked CT.gov trials changed status "
        "(0 Tier 1 promotions, 0 Tier 4 unparkings; CONQUR & MIROCALS Ph3 not yet on CT.gov; BHV-8000 0 ALS "
        "trials; pilot Abatacept+IL-2 NCT06307301 N=5 completed without posted results; uncontrolled L-Serine "
        "NCT03580616 posted 12/37 [32.4%] all-cause SAEs). Logs Keuss 2026 Nature UNC13A (PMID:43015463), "
        "Liang 2026 Cell Rep GRN-STMN2 (PMID:43043758), Chang & Dubnau 2026 HERV-K RNA->PETANS "
        "(10.64898/2026.11.16.767080 [preprint], non-RT tension on EALS-033), Lahaije 2026 "
        "(10.21203/rs.3.rs-11738177/v1 [preprint]), and Caggiano supplemental tables (8 tables, no per-patient arm maps)."
    ),
    "portfolio_and_gate_consequence": (
        "Corrects CTR20253552 across all active EALS-030 surfaces, upgrades EALS-023 (YKT6) to restoration-only "
        "with PMID:38522068, adds DNAJC7 as a Living Research Log chaperone-augmentation watch (0 new portfolio rows), "
        "and confirms 0 Tier 1 promotions or Tier 4 unparkings across 20 live-verified clinical trials."
    ),
    "primary_sources": (
        "ACTRN12626000441314;NCT07765446;NCT04494256;NCT03580616;NCT06307301;PMID:38522068;PMID:31768050;"
        "PMID:41917433;PMID:43015463;PMID:43043758;PMID:15114530;PMID:32557644;PMID:40225911;PMID:38837572;"
        "10.64898/2026.11.16.767080;10.21203/rs.3.rs-11738177/v1"
    ),
    "verification_anchor": (
        "RUN-P4-008;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030;FLAGSHIP-EALS-001;FLAGSHIP-EALS-002"
    ),
}
