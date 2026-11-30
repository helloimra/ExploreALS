"""ExploreALS v2.1.0 specifications: RUN-P4-007 hardened cis-interval re-audit + Living Research Log UPD-2026-11-29-01..04.

Preserves zero edits on all 12 frozen historical upstream CSV ledgers (including phase2_multiplex_intervals.csv,
phase3_sso_offtarget_audit.csv, phase3b_denovo_sso_intervals.csv, phase3_execution_readiness.csv,
phase3b_denovo_candidates.csv, and candidate_decisions.csv) and preserves all 55/55 portfolio verdicts, tiers, and ranks intact.
"""
from __future__ import annotations

RUN_P4_007_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-007",
    "phase_batch": "Phase4_Living_Evidence_v2_1",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/03b_apply_nov2026_retrospective_registries.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py"
    ),
    "output_artifacts": (
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_cis_intervals.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": "DS_GENCODE_V46_TX;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT",
    "tools_and_skills_used": (
        "offtarget_scanner;alphagenome-single-variant-analysis;"
        "clinical-trials-database;openfda-database;scripts.phase4_gates;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-11-29T00:15:00Z",
    "summary": (
        "Hardened the shared off-target scanner (locus-deduplicated unrestricted 18-mer 0-mm cores, "
        "RNase H1 gapmer all-distance CNS constraint branching, header-resolved 1-based Kozareva TDP-43 CLIP "
        "footprints), updated 5 regressed cis-regulatory windows (KCNQ2 #1/#3 failed & retired, PFKP #22 failed, "
        "ELK1 #25 warned & retired, CELF5 #19 cautioned) + added promoted TRAPPC12 window chr2:3457781-3457800(+) "
        "(29 windows total, 9 promoted clean/caution leads), and logged UPD-2026-11-29-01..04 across clinical, "
        "3D Cryo-EM, multi-omic, genetic, snATAC multiome, and TBK1 proteomics checks."
    ),
}

# Provenance-verified v2.1.0 cis-interval updates applied directly to phase4_unified_cis_intervals.csv
# (source_offtarget_run_id='RUN-P4-007'), leaving the frozen Phase 2 / 3A / 3B historical CSVs 100% untouched.
V21_CIS_AUDIT_OVERRIDES: dict[str, dict[str, str]] = {
    "chr20:63442595-63442616(-)": {
        "sub18_core_steric_pc_genes": "14",
        "flagged_constrained_neuronal_hits": (
            "KIF1A(sub18:0mm,d=999bp);DLGAP1(sub18:0mm,d=1357bp);ZFAT(sub18:0mm,d=131bp);"
            "SORCS2(sub18:0mm,d=199bp);RRM2(sub18:0mm,d=8259bp);CACNG2(sub18:0mm,d=22093bp);"
            "+8 more protein-coding 18-mer genes"
        ),
        "offtarget_safety_status": "FAIL_EXACT_0MM_OFFTARGET",
        "source_offtarget_run_id": "RUN-P4-007",
    },
    "chr20:63442302-63442319(-)": {
        "flagged_constrained_neuronal_hits": (
            "PPA2(premRNA:0mm,d=3142nt);KCNQ2(WT_ISE:3/3,Ex4-6 skip +16.2% to +89.2% rel)"
        ),
        "offtarget_safety_status": "FAIL_EXACT_0MM_OFFTARGET",
        "source_offtarget_run_id": "RUN-P4-007",
    },
    "chr19:3278299-3278318(+)": {
        "flagged_constrained_neuronal_hits": "ENSG00000257060(sub18:0mm,lncRNA,d=697bp)",
        "offtarget_safety_status": "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED",
        "source_offtarget_run_id": "RUN-P4-007",
    },
    "chr10:3099663-3099680(+)": {
        "flagged_constrained_neuronal_hits": (
            "ENSG00000267737(premRNA:0mm,lncRNA,d=3290nt);"
            "ARHGEF11(spliced:1mm,d=51nt,pLI=1.00,LOEUF=0.336);"
            "CLK3(premRNA:1mm,d=21nt,pLI=0.97,LOEUF=0.505);"
            "DENR(spliced:1mm,d=0nt,pLI=0.92,LOEUF=0.570);"
            "ETV3(1nt-bulge:1mm,d=0nt,pLI=1.00,LOEUF=0.447);"
            "KCNQ3(1nt-bulge:1mm,d=50nt,pLI=1.00,LOEUF=0.458)"
        ),
        "offtarget_safety_status": "FAIL_EXACT_0MM_OFFTARGET",
        "source_offtarget_run_id": "RUN-P4-007",
    },
    "chrX:47631681-47631698(-)": {
        "flagged_constrained_neuronal_hits": (
            "CTNNB1(premRNA:2mm,d=158nt,pLI=1.00,LOEUF=0.139);"
            "CTNNB1(spliced:2mm,d=926nt,pLI=1.00,LOEUF=0.139);"
            "GTF3C1(premRNA:2mm,d=551nt,pLI=1.00,LOEUF=0.356);"
            "XPO4(premRNA:2mm,d=42nt,pLI=1.00,LOEUF=0.363)"
        ),
        "offtarget_safety_status": "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL",
        "source_offtarget_run_id": "RUN-P4-007",
    },
}

# Portfolio prose & modality synchronization applied ONLY to phase4_unified_portfolio.csv so all
# 12 frozen upstream historical ledgers remain 100% untouched while preventing intra-row v2.1 contradictions.
V21_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, str]] = {
    "C006": {
        "primary_modality_specific": "Intrathecal_Mixed_POPS_2OMOE_Steric_SSO_Exon5_Inclusion_Fresh_Microwalk_vs_smKCNQ2_Initial_3_Windows_Retired",
        "model_prior_dependency": "COARSE_PRIOR_ONLY:Binomial_tetramer_upper_bound_SantaLucia_Tm_and_WT_AlphaGenome_Intron5_ISE_flag_on_retired_window3",
        "unsolved_hurdles_structured": (
            "FRESH_INTRON4_EXON5_INTRON5_MICROWALK_AFTER_RETIREMENT_OF_INITIAL_3_WINDOWS;"
            "NHP_CERVICAL_PHRENIC_AND_BA4_CORTICAL_EC80_LE_3MG_STRAND_6_TO_9MG_MULTIPLEX_CA2_DRG_GLP_IT_TOX;"
            "HUMAN_EXCITABILITY_PD_LINKED_TO_C005_TMS_SICI_SDTC_AND_CSF_NPTX2_COMPANION_CUTOFFS"
        ),
        "key_quantitative_anchor": (
            "[MEASURED] v2.1 audit retired all 3 initial exploratory KCNQ2 windows (0 active promoted leads): "
            "#1 chr20:63442595-63442616(-):FAIL_EXACT_0MM_OFFTARGET(14 protein-coding 18-mer 0-mm genes incl. KIF1A, DLGAP1, ZFAT, SORCS2, RRM2, CACNG2 + 1 Kozareva core TDP-43 CLIP footprint) | "
            "#2 chr20:63442565-63442582(-):WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL(PTCH1 1-nt bulge pLI=1.0, LOEUF=0.146 + 2 core CLIP footprints) | "
            "#3 chr20:63442302-63442319(-):FAIL_EXACT_0MM_OFFTARGET(retired lead; PPA2 pre-mRNA 0-mm d=3,142 nt + 3/3 WT AlphaGenome 131-kb Intron-5 ISE hazard +16.2%..+89.2% rel Ex4-6 skip over ~3.0% WT baseline) "
            "(prior art: QurAlis WO2023102548A1 SEQ IDs 758/759 [#3], 465 [#1], 460 [17/22 #1, Tables 7-9] & Northwestern/UMass WO2024206195A1; Joseph 2025 PMID:41174170 functional rescue used smKCNQ2/ASO2)"
        ),
    },
    "DN-04": {
        "key_quantitative_anchor_replacements": [
            (
                "PASS_CLEAN_GE2MM",
                "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED (zero protein-coding <=1-mm/wobble/25bp-SS hits; 1 non-constrained lncRNA ENSG00000257060 18-mer match d=697 bp)",
            ),
        ],
    },
    "DN-07": {
        "primary_modality_specific": "Intrathecal 20-nt steric SSO (Promoted Window #3 chr2:3457781-3457800(+), [MODEL_PRIOR] 2'-MOE PO/PS Tm=55.07C, GC=40.0%) blocking dual-site primary + 4-bp shunt 3'SS chr2:3457795(+) + secondary CE chr2:3458462-3458515(+) check",
        "key_quantitative_anchor": (
            "[MEASURED] #1 Bryce-Smith 2025 gene-level Ribo-seq loss (-1.4873, padj=3.30e-17, PMID:41120751 ST6), "
            "v2.1 long-read sequencing (Bolger GSE310723 BambuTx8770, +42.0%) demonstrating that the 721-bp exon (chr2:3457795-3458515(+)) functions as an internal 13-exon cassette rather than solely a terminal ALE, "
            "Newton et al. 2026 (DOI:10.1186/s44477-025-00013-w: postmortem qPCR), Kozareva 2025 C9-FTLD cortex trend (-0.6156, p=0.0121, FDR=0.0502, PMID:41256508 [PREPRINT]), and Bye 2025 ID-MND sALS iPSC-MN LeafCutter cluster chr2:clu_29117_+ (padj=0.01532, N=77, PMID:41286450 Table 6; coordinates unreported pending RT-PCR); "
            "v2.1 promoted Window #3 chr2:3457781-3457800(+) achieves PASS_CLEAN_GE2MM (GC=40.0%, modeled Tm=55.07C, 0 protein-coding 18-mer hits, blocking both primary and 4-bp shunt 3'SS, superseding legacy Caution Window #1 chr2:3457774-3457793(+) [Tm=49.97C, 6 PC 18-mer hits]), "
            "YET Bryce-Smith ST5 classifies this annotated exon as non-selective (82.9% TDP+ vs 34.0% non-TDP NYGC CNS libraries), flanking Kozareva TDP-43 CLIP sits 11 bp away, no gnomAD v4.1 pLoF depletion is observed (LOEUF=1.192; recessive PEBAS OMIM 617669), Spillman C9-FTD DIA is null (homogenate p=0.8377, synaptosome p=0.2816, PMID:42789089), and secondary CE chr2:3458462-3458515(+) co-occurs."
        ),
        "discriminating_next_test": (
            "Test promoted clean 20-nt 2'-O-MOE Window #3 chr2:3457781-3457800(+) (PASS_CLEAN_GE2MM, GC=40.0%, modeled Tm=55.07C, dual primary + 4-bp shunt 3'SS blockade) head-to-head against legacy Window #1 chr2:3457774-3457793(+) in Bye sALS & TDP-43-KD/WT iPSC-MNs on endogenous multi-exon transcripts, "
            "checking flanking Kozareva TDP-43 CLIP (d=11 bp) and 34.0% basal control isoform preservation alongside full-length vs ~60-kDa N-terminal aa 1-544 immunoblot, TRAPPIII/Golgi/ATG9A flux assays, and secondary CE chr2:3458462-3458515(+) shunting."
        ),
    },
    "DN-08": {
        "primary_modality_specific": "Exploratory 3'-extension suppression walk (steric distal-PAS SSO & cytoplasmic 3'Ext siRNA vs RNase-H gapmer; initial gapmer Window #1 retired from promoted lead on CTNNB1/GTF3C1/XPO4 Warn)",
        "key_quantitative_anchor": (
            "[MEASURED] TDP-43-selective 3.90-kb 3'Ext increases ELK1 FACS cortical neuronal nuclei (+76%), Ribo-seq (+1.12), and Western blot protein (PMID:41120751; Humphrey 2023 PMID:36482247); "
            "v2.1 RNase H1 all-distance gapmer rules downgraded Window #1 chrX:47631681-47631698(-) to WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL (CTNNB1 2-mm d=158 nt pLI=1.00 LOEUF=0.139, GTF3C1 pLI=1.00, XPO4 pLI=1.00) and retired its promoted-lead flag (0 Clean/Caution gapmer leads; #2 also Warn on ERBB4/KCND3/DAB1), "
            "YET Pineda BA4_Exc is null (GC-adj p=0.3675, PMID:38521060), Bryce-Smith ST7 ChIP-Atlas HeLa ELK1_unique vs paralog ELK4_unique target sets show 0 divergence across all 6 contrasts (Edinburgh p=0.8285, Pineda p=0.3440, Zhang MN p=0.0805), 10x 3'-snRNA-seq sparsity limits single-nucleus 3'APA capture (van Dijk 2026 10.64898/2026.08.07.743523), and hemizygous Xp11.23 constraint (gnomAD v2.1.1 LOEUF=0.341) risks premature transcription termination (PMID:31924448), requiring canonical Exon 1-6 counter-screening."
        ),
        "discriminating_next_test": (
            "Benchmark steric UGUA/DSE distal-PAS blockade (spanning ATTAAA 47631641-47631646(-) / AATAAA 47631630-47631635(-)) and Ago2-seed cytoplasmic 3'Ext siRNA against gapmer comparators (counter-screening CTNNB1, GTF3C1, and XPO4 if testing retired Warn Window #1 chrX:47631681-47631698(-)) in hemizygous XY TDP-43-KD human iPSC-MNs, "
            "requiring canonical Exon 1-6 qPCR and total/pSer383-ELK1 immunoblot counter-screens (ruling out premature transcription termination or 3'->5' exosome trimming of proximal ELK1) to adjudicate dendritic pro-apoptotic vs nuclear SRF-trophic sign."
        ),
    },
}

# Row #29 appended to phase4_unified_cis_intervals.csv: promoted clean TRAPPC12 dual-site 3'SS + 4-bp shunt window
V21_NEW_CIS_ROWS: list[dict[str, str]] = [
    {
        "origin_phase": "LIVING_V21_CIS_AUDIT",
        "portfolio_id": "DN-07",
        "subnode_or_cand_id": "DN-07",
        "gene_symbol": "TRAPPC12",
        "program_role": "DENOVO_SINGLE_ENTITY",
        "rank_within_gene": "3",
        "interval_id": "chr2:3457781-3457800(+)",
        "chrom": "chr2",
        "grch38_start": "3457781",
        "grch38_end": "3457800",
        "strand": "+",
        "length_bp": "20",
        "cis_mechanism_or_mode": "CRYPTIC_ALE_3SS_ACCEPTOR_BLOCK",
        "gc_pct": "40.0",
        "tm_phys_pops_c": "55.07",
        "dg37_kcal": "-18.64",
        "cpg_dinucs": "0",
        "max_self_stem_bp": "3",
        "ese_motifs": "0",
        "mean_avi_phred": "8.48",
        "max_avi_phred": "20.92",
        "boundary_dist_bp": "0",
        "composite_score": "10.98",
        "spliced_0mm_genes": "0",
        "spliced_1mm_genes": "0",
        "spliced_2mm_pc_genes": "2",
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
        "source_offtarget_run_id": "RUN-P4-007",
        "analysis_run_id": "RUN-P4-001",
    },
]

UPD_2026_11_29_01: dict[str, str] = {
    "update_id": "UPD-2026-11-29-01",
    "date_iso": "2026-11-29",
    "release_tag": "v2.1.0",
    "update_category": "CLINICAL_TRIAL",
    "affected_ids": (
        "EALS-001;EALS-002;EALS-006;EALS-030;EALS-031;EALS-020;EALS-019;"
        "EALS-026;EALS-047;EALS-050;EALS-052"
    ),
    "decision_impact": (
        "All 6 Tier 4 Parked Drugs Retained; Tier 2 Trial Registry Refreshed; "
        "Citrano 2026 Autopsy HDGFL2 Separated From Irwin 2024 Living CSF; "
        "SARM1 Cryo-EM Two-Seam Plasticity Calibrated"
    ),
    "headline": (
        "Multi-Registry Trial Check, Citrano 2026 vs. Irwin 2024 HDGFL2 Attribution Fix & "
        "SARM1 (EALS-030) Two-Seam Cryo-EM Plasticity"
    ),
    "prior_state_or_assumption": (
        "Tier 4 parked drugs awaited posted Phase 2 clinical outcomes across US and non-US registries; "
        "autopsy frontal-cortex HDGFL2 tables in PMC13710691 were informally grouped with living-CSF HDGFL2 assays; "
        "and SARM1 (EALS-030) inter-protomer ARM-TIR molecular-glue seam plasticity had not been calibrated "
        "across NAD+-bound autoinhibited (PDB 7ANW), covalent dHNN (PDB 7DJT), NMN-activated (PDB 7NAL), "
        "and orthosteric BEXi filament (PDB 9TZY) Cryo-EM octamers."
    ),
    "new_evidence_or_revision": (
        "(1) PIKfyve (EALS-020) Continuous-Dosing Ceiling: Continuous daily VRG50635 (NCT06215755; CT.gov WhyStopped: "
        "'lack of risk-benefit data') reported 8/50 (16.0%) drug-related SAEs and plasma NfL/GFAP rises at AAN2026-003396; "
        "in posted LAM-002A Phase 2a results (NCT05163886, N=15, posted 2026-09-29; Part B terminated by sponsor with 6/6 withdrawn, "
        "1/10 pancreatitis SAE, 1/5 respiratory failure SAE), Wk 12 CSF Poly(GP) fell 74.4% (raw mean ratio; Babu 2024 mixed model -73%) "
        "with flat Wk 1-12 CSF NfL (6,707->6,373 vs placebo 6,302->6,876) and flat sGPNMB (2,012->1,990), BUT double-blind Wk 1-12 plasma NfL "
        "rose +39.2% (102->142 vs placebo 71.9->62.0 pg/mL) and continuous-arm Wk 24 CSF NfL rose +49.7% (6,707->10,041, n=4; crossover Wk 24 drop "
        "to 2,932 reflects only n=3 completers after 1 death and 1 progression); pulsed dosing remains untested in Tier 4; "
        "(2) Baricitinib (EALS-019) & Other Parked Agents: Open-label NADALS (NCT05189106, posted 2026-06-30; distinct from NAC+EH-301 NCT07414212) "
        "lowered ALS CSF CXCL10 by -38.1% (635.9->435.8 [2 mg]->393.5 [4 mg]), yet reached only 3.80 nM CSF (~9% modeled whole-cell JAK1 pSTAT "
        "occupancy against ~35-50 nM cellular IC50, suggesting blood-CSF/endothelial-interface CXCL10 engagement), left CSF NfL and CCL2 flat, and "
        "recorded 1 PE SAE, 1 Hypersensitivity SAE, 1 DVT AE, and 4/9 (44%) non-completion in n=9 ALS (kept bundled in Tier 4 pending selective "
        "brain-penetrant JAK1/TYK2 evaluation); CuATSM (EALS-026), PMX 205 (EALS-047), Acetylcysteine (EALS-050; NCT07414212 uses 600 mg/d oral NAC), "
        "and L-Serine (EALS-052) lack positive posted ALS efficacy readouts; "
        "(3) Active Tier 2 Pipeline & HDGFL2 Attribution Fix: STMN2 (EALS-002) QRL-201 (ANQUR NCT05633459, CT.gov results unposted; FDA Phase 3 CONQUR "
        "IND clearance 2026-11-16 per sponsor disclosure) sits alongside recruiting Biogen BIIB147 (HORIZON NCT07855211, n=69); UNC13A (EALS-001) "
        "TRCN-1023 is recruiting (NCT07674667, n=30); KCNQ2 opener QRL-101 (NCT06714396, n=12, CT.gov results unposted) reported mNETT engagement "
        "with 0 SAEs (sponsor disclosure; BHV-7000 confirmed not in ALS); COYA 302 (NCT07161999, CT.gov planned N=120 / SEC actual N=137) awaits "
        "Q2 2027 topline while MIROCALS has no registered Phase 3; and SARM1 (EALS-030) spans 4 clinical molecules (NB-4746 NCT07369076, LY3873862 "
        "ALS + 5-drug CYP450 DDI cocktail NCT07883590, SIR2501 ACTRN12626000441314 [v2.2 erratum: prior CTR20253552 is Sironax SIR4156 NAMPT activator, not SIR2501] & 30/45/60 mg CIPN NCT07765446, NB-9402) alongside BEXi sub-IC50 "
        "activation warnings (PMID:42380237). Primary NCBI metadata verifies PMC13710691 (PMID:42854693, DOI:10.1016/j.xcrm.2026.103105) is "
        "Citrano/Petrucelli 2026 (Mayo Clinic LP087 autopsy brain cohort N=450: robustly positive and survival-linked in FTLD-TDP n=222 and "
        "FTLD-TDP/MND n=89; pure-MND frontal cortex unadjusted p<0.05 but age/sex-adjusted p=0.114, AUC=0.591, reflecting frontal sparing relative "
        "to BA4/cord, with CSF spike-in only), distinct from Irwin et al. 2024 Nature Medicine (PMID:38278991, DOI:10.1038/s41591-023-02788-5), "
        "which detected endogenous cryptic HDGFL2 in living sporadic ALS and presymptomatic C9orf72 CSF; "
        "(4) SARM1 (EALS-030) Two-Seam Cryo-EM Plasticity: Aligning the central SAM wheel (aa 405-545) shows NMN (PDB 7NAL) swings ARM by 21.31 deg "
        "(13.64 A shift), while covalent dHNN (PDB 7DJT, Cys311 adduct 2.12 A) locks ARM within 0.67 deg of NAD+-bound autoinhibited PDB 7ANW "
        "(PMID:33185189) and opens a 293-306 A^3 cryptic pocket vs 19-54 A^3 in NAD+-bound 7ANW; clamping neighboring TIR against ARM (1,565.4 A^2 "
        "BSA; intra-chain 0.0 A^2) buries 5 TIR residues shared with 9TZY BEXi (PMID:42156967) and shifts the BB-loop (aa 594-608) by 4.60 A. "
        "The primary ARM(A)-TIR(B/H) T-lock seam (0.0% catalytic overlap, 10.98 A from Cys311) expands 62.4->226.5 A^3 in 7DJT through direct dHNN "
        "wedging of P220/A221/L223/R224/L266 (requiring NAD+-stripped apo MD to test spontaneous breathing), whereas the secondary ARM(A)-TIR(C) "
        "BB-loop seam is pre-formed in NAD+-bound 7ANW (148.9 A^3 strict bridge; 29.7% F603 rim proximity requiring positive ARM cooperativity alpha > 1)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves all 55 portfolio verdicts and all 6 Tier 4 Parked boundaries (EALS-019 kept bundled with explicit 3.80 nM CSF, "
        "hypersensitivity/VTE, and 44% dropout bounds; EALS-020 continuous daily neurofilament rises separated from untested pulsed dosing), "
        "separates autopsy Citrano 2026 LP087 from living-CSF Irwin 2024 HDGFL2 assays, and adds NAD+-stripped apo primary-seam MD plus "
        "secondary-seam ARM-cooperativity (alpha > 1) criteria to EALS-030."
    ),
    "primary_sources": (
        "NCT06215755;AAN2026-003396;NCT05163886;NCT05189106;NCT07414212;NCT05633459;NCT07855211;"
        "NCT07674667;NCT07369076;NCT07883590;NCT07765446;NCT07161999;NCT06714396;"
        "PMID:42854693;PMID:38278991;PMID:42380237;PMID:42156967;PMID:33185189"
    ),
    "verification_anchor": (
        "RUN-P4-007;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030;FLAGSHIP-EALS-002;"
        "FLAGSHIP-EALS-001;FLAGSHIP-EALS-006;FLAGSHIP-EALS-031"
    ),
}

UPD_2026_11_29_02: dict[str, str] = {
    "update_id": "UPD-2026-11-29-02",
    "date_iso": "2026-11-29",
    "release_tag": "v2.1.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-034;EALS-037;EALS-038;EALS-039;EALS-040;EALS-041;EALS-042",
    "decision_impact": (
        "Splice-Window Registry Expanded to 29 Windows (9 Promoted Clean/Caution Leads): "
        "KCNQ2 #1/#3 Failed & Retired, ELK1 #1 Warned & Retired, PFKP #2 Failed, CELF5 #1 Cautioned, "
        "TRAPPC12 #3 Promoted Clean, and PRUNE2 Rescued Framing Retracted"
    ),
    "headline": (
        "Full-Length Isoform Phasing & Unified Off-Target Safety Parity Across 25 Active Splice Windows "
        "(18-Mer Sub-Cores, All-Distance Gapmer Rules, AlphaGenome & Neuronal TDP-43 CLIP)"
    ),
    "prior_state_or_assumption": (
        "Prior splice-window statuses checked 18-nt sub-cores only within steric splice zones (<=50 bp), applied "
        "splice-proximity filters uniformly to RNase H1 3'-extension gapmers (ELK1), kept backup PFKP Window #2 at "
        "Warn despite a full-length pre-mRNA 0-mm hit, lacked unified WT AlphaGenome and Kozareva neuronal TDP-43 "
        "CLIP parity across all 25 active windows, and treated TRAPPC12's 721-bp exon primarily as a terminal ALE "
        "while viewing shifted PRUNE2 chr9:76641908-76641927(-) as a candidate rescue lead."
    ),
    "new_evidence_or_revision": (
        "(1) Full-Length Long-Read Isoform Phasing: Pure TDP-43-KD long-read sequencing (Bolger GSE310723: STMN2 +66.7%; "
        "Exeter UNC13A +21.4% / STMN2 -83.1%; U2OS POLDIP3 +34.1% & ATG4B 3/3) demonstrated that TRAPPC12's 721-bp cryptic "
        "exon (chr2:3457795-3458515(+), +42.0%) functions as an internal 13-exon cassette (BambuTx8770 to 3479572) rather "
        "than solely a terminal ALE, and showed Exeter's +12.9% PRUNE2 isoform (f0206e1d) is already 21-26% basal in controls; "
        "(2) KCNQ2 (EALS-006) Safety Catch & Full Lead Retirement: All 3 initial exploratory KCNQ2 windows carry verified "
        "liabilities and are retired from promoted-lead status (0 active promoted leads): Window #3 (chr20:63442302-63442319(-)) "
        "Failed on a PPA2 pre-mRNA 0-mm hit plus a 3/3 WT AlphaGenome 131-kb SPLICE_JUNCTIONS Intron-5 enhancer hazard "
        "(all 3 substitutions at 63442302 increase predicted WT Exon 4-6 skipping +16.2%..+89.2% relative over ~3.0% WT baseline "
        "[ref 0.163 -> alt 0.269-0.308], canonical inclusion -3.5%..-4.0%, flanking 63442299 3 bp outside #3 reaching +2.78 pp dPSI); "
        "Window #1 (chr20:63442595-63442616(-), 22 nt) Failed on 14 unique protein-coding 18-mer 0-mm genes (KIF1A, DLGAP1, ZFAT, "
        "SORCS2, RRM2, CACNG2, etc.) plus 1 Kozareva core TDP-43 CLIP footprint (10.1101/2025.09.29.679403 [preprint]); and Window #2 "
        "remains Warn (PTCH1 + 2 core CLIP footprints). Tiling mapped a CLIP-free, ISE-free Intron-5 corridor (chr20:63442320-63442355(-)), "
        "but it lacks canonical ISS motifs and carries warm Tm=70.6-76.0C, requiring an empirical TDP-43-KD microwalk benchmarked against "
        "smKCNQ2/ASO2 (PMID:41174170); "
        "(3) Harmonized Off-Target Rules Across 25 Active Windows: All 3 UNC13A and 3 STMN2 (PMID:36927019) windows are 100% WT-safe "
        "and core-CLIP-free. Under harmonized steric vs RNase H1 rules (full-length 0-mm hits OR protein-coding 18-mer 0-mm sub-cores "
        "trigger Fail; deep-intronic non-coding lncRNA 18-mer sub-cores at >=2 full-length steric mismatches trigger Caution + empirical "
        "lncRNA check): ELK1 Window #1 (chrX:47631681-47631698(-)) is downgraded Caution->Warn under RNase H1 all-distance gapmer rules "
        "(CTNNB1 2-mm d=158 nt pLI=1.00 LOEUF=0.139, GTF3C1, XPO4) and retired from promoted-lead status (0 Clean/Caution leads; both ELK1 "
        "windows are unmeasured in splicing-modality AlphaGenome); CELF5 Window #1 (chr19:3278299-3278318(+)) shifts Pass->Caution "
        "(0 protein-coding <=1-mm/wobble/25bp-SS hits; 1 non-constrained lncRNA ENSG00000257060 18-mer sub-core at d=697 bp); PFKP backup "
        "Window #2 (chr10:3099663-3099680(+)) shifts Warn->Fail on its full-length 18/18 pre-mRNA 0-mm match plus 5 constrained CNS hits "
        "(Window #1 remains Pass Clean); ATG4B Window #2 stays lead (Caution) with its merged 70-bp Kozareva CLIP footprint "
        "(chr2:241668943-241669012, 6 entries) scoped to a WT cis-5'SS shunting counter-screen; and TRAPPC12 Window #3 "
        "(chr2:3457781-3457800(+), GC=40.0%, Tm=55.07C, Pass Clean >=2 mismatches, dual primary + 4-bp shunt 3'SS blockade) is appended "
        "as window #29 and promoted over Window #1 (flanking CLIP d=11 bp & 34.0% basal isoform caveats); "
        "(4) PRUNE2 (EALS-038) Retraction of Rescued Framing: Although chr9:76641908-76641927(-) clears MYT1L/N4BP2 0-mm sub-cores, "
        "perturbing interior positions (76641908, 76641914) increases the 76638288-76641904 cryptic junction +117.3% to +255.3% "
        "(ESS-like derepression) while 76641908:C>A reduces the physiological 9-bp microexon (-6.13% MN / -7.73% cervical cord), "
        "restricting it strictly to a provisional off-target-clean seed gated on Ex11-Ex12 RT-PCR and WT 9-bp microexon counter-screening."
    ),
    "portfolio_and_gate_consequence": (
        "Updates the unified cis-regulatory window registry to 29 windows (4 Pass Clean, 15 Caution, 5 Warn, 5 Fail; "
        "9 promoted Clean/Caution leads after retiring both KCNQ2 Window #3 and Warn-flagged ELK1 Window #1 and promoting "
        "TRAPPC12 Window #3) with zero portfolio verdict or rank changes, and enforces a permanent gate barring Warn/Fail leads."
    ),
    "primary_sources": "PMID:41174170;PMID:36927019;PMID:35197628;10.1101/2025.09.29.679403",
    "verification_anchor": (
        "RUN-P4-007;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-001;FLAGSHIP-EALS-002;"
        "FLAGSHIP-EALS-006;FLAGSHIP-EALS-034;FLAGSHIP-EALS-037"
    ),
}

UPD_2026_11_29_03: dict[str, str] = {
    "update_id": "UPD-2026-11-29-03",
    "date_iso": "2026-11-29",
    "release_tag": "v2.1.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-033;EALS-053;EALS-007;EALS-031;EALS-030",
    "decision_impact": (
        "Multi-Omic Confound Audits Sharpen Boundary Conditions on Spinal TE/ISG Coupling (EALS-033/EALS-053), "
        "Omar 2025 Vascular IL1RL1 & BBB Transporters (EALS-007), Itou 2024 PBMC Baselines (EALS-031), "
        "and Caggiano 2025 cfDNA Sub-Cohorts (0 Verdict Changes)"
    ),
    "headline": (
        "Four Multi-Omic Confound Audits: Unimodal Spinal Retroelement-ISG Coupling (GSE272626), "
        "Omar 2025 Vascular Attribution & SLCO1A2/ABCC5, Itou 2024 PBMC & Caggiano 2025 cfDNA"
    ),
    "prior_state_or_assumption": (
        "Spinal cord retroelement activation was hypothesized to form a discrete bimodal ALS-TE subgroup linked to "
        "bulk CGAS expression; Omar 2025 frontal-cortex endothelial supplemental tables had swapped AD and ALS "
        "labels; Itou et al. 2024 PBMC scRNA-seq (GSE244263) had not been reconciled across within-Treg FOXP3 "
        "expression vs Treg cell proportion with non-circular QC controls; and plasma cfDNA methylation in GSE307705 "
        "had not been harmonized across UCSF non-CpG vs UQ CpG deposits or embedded OND/PLS sub-cohorts."
    ),
    "new_evidence_or_revision": (
        "(1) NYGC Spinal Cord Retroelements (O'Neill 2025, PMID:40067829): Across 266 NovaSeq files (GSE272626: 120 ALS / 11 CTL "
        "Cervical, 110 ALS / 8 CTL Lumbar), sequencing-site (R^2=0.167/0.236, p<=0.0069) and run-batch (R^2=0.424/0.464) heavily "
        "confound raw counts, and Hartigan AS 217 dip tests confirm unimodality across residualized ALS (p=0.817 Cervical, "
        "p=0.757 Lumbar; HERV-K batch-adjusted p=0.951/0.996; published spinal subtypes define only ALS-Glia-cord and ALS-Ox-cord). "
        "Adjusted case-control shifts are null (p=0.535/0.110), while continuous within-ALS L1HS+HERV-K (92 paired cervical-lumbar "
        "donors, r=0.599/0.565) strongly tracks antiviral ISGs and restriction factors (OAS1, DDX58, MX1, IFIT3, ZBP1, TREX1, CHIT1, "
        "GPNMB; primary q<=0.012, +GFAP q<=0.014, batch-adjusted q<=0.034 in both segments), whereas within-ALS TE-to-bulk-CGAS "
        "co-expression is null (p=0.90/0.45, distinct from EALS-053's case-control ALS-Glia cord elevation +0.48, p=1.7e-6); "
        "postmortem co-expression cannot resolve retroelement->IFN vs IFN/IRF1->HERV-K directionality, keeping EALS-033 and EALS-053 open; "
        "(2) Omar 2025 Vascular inCITE-seq (PMID:40087396, BA10, N=92): Correcting the swapped AD vs ALS endothelial tables and "
        "verifying REV1 (6,297 nuclei) vs homeostatic HC (4,507 nuclei) confirms orthogonal nuclear TDP-43 protein drops inside REV1 "
        "(PanND n=17, -0.0644, p=0.00038). IL1RL1 (EALS-007) is null in full-cohort ALS Capillary (+1.071, p=0.194, q=0.765) and "
        "Artery (-0.269, p=0.841), nominal only in Vein (+1.661, p=0.0165, q=0.302), and ranks pan-neurodegeneratively across n=42 "
        "inCITE-seq donors in mean log2CPM as FTD (6.98) > AD (6.23) > ALS (5.15) >> Controls (2.64-3.15). Genome-wide FDR-passing "
        "BBB transporters in ALS vs OldCtrl (N=20v20) are restricted to SLCO1A2 (-1.445, q=0.0109) and ABCC5 (-0.711, q=0.0151), "
        "while ABCB1 (p=0.172) and ABCG2 (q=0.314) are null genome-wide (mRNA != functional CNS Kp,uu); "
        "(3) Itou & Izumi 2024 PBMC scRNA-seq (Tokushima Univ., PMID:39731185): Across GSE244263 (N=40 untreated PBMCs; %MT<15% "
        "and doublet/CD8-free QC), 9/9 non-circular NK and strict FOXP3+ Treg controls pass across 40/40 donors (p=1.82e-12), "
        "confirming 15.4x higher IL2RA on FOXP3+ Tregs vs 10.3x higher IL2RB on CD56bright NK. Reconciling prior within-Treg FOXP3 "
        "expression downregulation (OLS beta=-0.375, p=0.030) against cell-proportion metrics shows NonRapid ALS (n=23) carries "
        "compensatory Treg cell-proportion elevation over Controls (n=10, strict p=0.024), while Rapid ALS (n=7) does not differ "
        "significantly from NonRapid (strict p=0.131, CD56dim/bright p=0.532; 0/44 BH-FDR) and is confounded by Table 1 age "
        "(69.8 vs 60.7 yr), sex (42.9% vs 73.9% male), and cognitive/FTD (42.9% vs 8.7%) imbalance (EALS-031 clinical PD hurdle unchanged); "
        "(4) Caggiano 2025 Plasma cfDNA (PMID:41094691, GSE307705, N=192): Primary PMC/GEO reconciliation uncovered three pre-analytical "
        "confounds: 15 OND neurological mimics sit unlabeled inside UQ's 48 Control deposits and 14 PLS cases inside the 98 ALS deposits; "
        "20 mL blood was drawn from controls/OND vs 10 mL from cases; and raw UCSF GEO files carry ~1.3M unmethylated non-CpG (CHH/CHG) "
        "cytosines absent from UQ, producing a spurious raw UCSF global-beta AUC=0.7358 that collapses to AUC=0.4951 (p=0.938) on the "
        "harmonized 911,392 UQ CpG set (FOXP3 TSDR CNS2 coverage 0.0%; cross-site gene-body ML AUC 0.454-0.556, leaving Caggiano's "
        "primary CelFiE 4-atlas TIM deconvolution classifier untested rather than falsified)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves all 55 portfolio verdicts (0 drops, 0 rank shifts), fixes Omar 2025 AD/ALS table attribution and logs SLCO1A2/ABCC5 "
        "BBB transporter shifts, reconciles Itou 2024 Treg proportion vs within-Treg FOXP3 expression, adds reverse-causality and "
        "assay-ceiling bounds to EALS-033, EALS-053, EALS-007, and EALS-031, and logs GSE307705 cfDNA confounds."
    ),
    "primary_sources": "PMID:40067829;PMID:40087396;PMID:39731185;PMID:41094691",
    "verification_anchor": "RUN-P4-007;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-007;FLAGSHIP-EALS-031;FLAGSHIP-EALS-030",
}

UPD_2026_11_29_04: dict[str, str] = {
    "update_id": "UPD-2026-11-29-04",
    "date_iso": "2026-11-29",
    "release_tag": "v2.1.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-015;EALS-030;EALS-053;EALS-007;EALS-025",
    "decision_impact": (
        "0 Novel Targets Added From Blind Exome/CRISPRi/QTL Discovery; SCFD1 Confirmed Sole Modality-Pure "
        "Opposite-Sign eQTL With Adult Spinal MN Chromatin Unresolved; Smeyers 2025 TBK1 Confounder Sensitivity "
        "& Zero Constitutive TBK1-Bound Phosphatases Logged"
    ),
    "headline": (
        "GRCh38 EUR COLOC/SuSiE/HEIDI, Blind CRISPRi x Hop 2026 Exome Screen, Barretto 2026 GSE330130 "
        "Multiome snATAC-seq & Smeyers 2025 TBK1 Allelic Phosphoproteomics/AP-MS"
    ),
    "prior_state_or_assumption": (
        "It remained open whether genome-wide GRCh38 EUR colocalization, blind intersection of CRISPRBrain "
        "functional screens with Hop 2026 rare-variant exomes, adult human spinal/cortical snATAC multiome "
        "(GSE330130), or TBK1-mutant iNeuron phosphoproteomics and AP-MS (Smeyers 2025) would nominate a novel "
        "druggable inhibition target or resolve SCFD1 (EALS-015) adult spinal motor neuron chromatin polarity."
    ),
    "new_evidence_or_revision": (
        "(1) GRCh38 EUR COLOC/SuSiE/HEIDI & Blind Non-ASO Screen: Exact hg19->hg38 liftover (100.0%) of van Rheenen 2021 "
        "(PMID:34873335) with canonical 1000G Phase 3 unrelated EUR (n=503) and 2,000-trial peak-preserving shift nulls exposed "
        "narrow-window sQTL FPR inflation (7.70% at p12=1e-5; 44.2 expected FP vs 46 observed across 574 pairs vs wide-window "
        "eQTL 2.10% / 0.80% at p12=5e-6). Separating LeafCutter competing introns confirms SCFD1 (EALS-015) is the sole "
        "modality-pure opposite-sign eQTL gene (risk + in Bryois PMID:35915177 ExN/InhN/Oligo vs protective - in two independent "
        "microglia cohorts Bryois + MiGA, PP.H4=0.805-0.930, HEIDI p=0.186-0.991; SARM1 colocalization null PP.H4=0.106; GAK "
        "fails HEIDI p=0.0262). Intersecting CRISPRBrain with Hop 2026 exomes (PMID:41917433; SARM1 burden null P=0.8592) and "
        "Spiteri/Munich proteomics yields weak/null global enrichment (p=0.0749 excl. Mendelian/basal lethal) and 0 novel "
        "concordant inhibition targets after separating CRISPRa overexpression toxicity (FKBP15/WASL), 0-case Firth artifacts, "
        "and pLI>=0.90 / recessive CNS OMIM LoF liabilities (ATIC and VPS35 remain restoration/chaperone leads only); "
        "(2) Barretto 2026 Multiome & snATAC-seq (10.64898/2026.07.24.740361 [preprint]): Across GSE330130 (companion Visium "
        "GSE330224; 20 LSC / 23 MTC / 16 paired / 27 unique donors), 13/27 donors (48.1%) overlap NYGC Flagship (Humphrey 2023 "
        "PMID:36482247) and 11/27 overlap O'Neill 2025, while medical-examiner coroner controls (NY7 bank: 0/11 vs 7/9 LSC "
        "p=0.000464, 0/15 vs 6/8 MTC p=0.000277) confound cross-sectional contrasts (leaving n=2 low-depth non-coroner controls "
        "where zero-count separation triggers Hauck-Donner Wald collapse, e.g. KCTD2 Wald p=0.9985 vs nested NB LRT p=3.10e-7 "
        "or null LRT p=0.279 under leave-one-control-out sensitivity). LSC Motor Neurons fail >=25 nuclei/donor QC (2/20 donors, "
        "median 2.0), leaving adult spinal MN chromatin unresolved. Symmetric +-150 kb SuSiE-RSS (292 CS SNPs, 286 matched) maps "
        "7 regulatory GWS loci to lineage peaks (0/12 lineages FDR<0.05 under 1,000-shift LD-preserving unique-peak null; top MTC "
        "Oligodendrocytes p=0.034, q=0.276): at chr14q12 SCFD1/G2E3, only 5.08% of cumulative PIP falls in adult snATAC peaks, "
        "rs229237 is highest in Pure Microglia (median 6.21 LSC / 5.06 MTC CPM vs 3.18 InhN / 2.46 ExN CPM) yet donor-level "
        "cis-linkage is underpowered/ungenotyped (0/189 Bryois microglial promoter eQTL pairs passing FDR<0.05 under ALS+coroner "
        "adjustment; SCFD1 promoter rs229143 null r=+0.181 p=0.472), and rs229231 (2.3 kb away) is cortical-neuron-specific "
        "(median 3.56/2.84 vs 0.48 Micro CPM). Paired n=16 LSC-vs-MTC interaction top peak chr19:7903336-7904195 maps to MAP2K7 "
        "(-78 bp), fails study-wide BH-FDR across 4-5 glial/vascular lineages (q=0.166-0.208), and shows zero LSC peak-to-RNA "
        "correlation (r=-0.108, p=0.652); "
        "(3) Smeyers 2025 TBK1 Proteomics & AP-MS (PMID:41171761, 10.1016/j.celrep.2025.116494): Confounder sensitivity reanalysis "
        "of KOLF2.1J Day-28 NGN2 cortical iNeuron global/phospho TMT proteomics (n=3-4 replicates per genotype; separate hiPSC "
        "G217R dataset) revealed anti-correlated un-centered TMT channel medians (r=-0.8815, p=1.34e-6; absent in hiPSC G217R "
        "r=-0.304) and genotype-correlated maturation PC2 (VIF=2.42; noting PC2 adjustment can attenuate genuine differentiation "
        "effects alongside batch drift), reducing raw E696K/+ drops from 811 raw to 63 median-centered (led by UTF1 pluripotency "
        "drift) and 0 after maturation PC2 adjustment while attenuating SMCR8 pS492 from raw -0.293 (p=0.00024) to -0.109 "
        "(p=0.244); 0/11 OPTN phosphopeptides drop in E696K, and basal Day-28 TARDBP pS409|410 sits near background with negative "
        "point shifts. Coiled-coil E696K spares basal OPTN-independent substrates (HOM median -0.0189 vs KO -1.1857; 12 KO down "
        "sites across 11 loci, 8/12 strict +1 [F/L/I] motif; SARM1 shifts 40-90% maturation-confounded) while impairing OPTN-dependent "
        "RAB7A pS72 across all 4 edited lines (-0.490 to -0.853). Respecting TBK1 haploinsufficiency and Sakai 2026 (PMID:42834122), "
        "scanning 264 Swiss-Prot phosphatases (separating direct TBK1 pS172 PPM1B PMID:22750291 from endogenous LRRK2/Rab8/10 vs "
        "overexpressed Rab7A PPM1H PMID:31663853 / PMID:33459343) and Day-17 TBK1 AP-MS against CRAPome 2.0 (716 expts, PMID:23921808; "
        "stripping 117 non-human contaminants and verifying MSANTD4=KIAA1826 0/716) recovers Smeyers' exact 6 high-confidence "
        "interactors (TBK1, TANK, AZI2, TBKBP1, FTH1, JPH1) and 0 specifically dysregulated or constitutively bound catalytic "
        "phosphatases (IKBKE undetected in global proteomics; CGAS, STING1, IL1RL1, and basal SARM1 remain unstimulated iNeuron ceilings)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves all 55 portfolio hypotheses (0 novel targets added), sharpens EALS-015 (SCFD1) toward "
        "genotype-stratified/CRISPRi testing of rs229237 vs rs229231 across iMicroglia and iMNs, confirms "
        "SARM1 GWAS/exome nulls alongside Smeyers maturation confounding, and scopes TBK1 substrate-rescue "
        "phosphatase/IKBKE hypotheses strictly to mitophagy- or STING-stimulated human MNs."
    ),
    "primary_sources": (
        "PMID:34873335;PMID:35915177;PMID:36482247;PMID:41917433;10.64898/2026.07.24.740361;"
        "PMID:41171761;10.1016/j.celrep.2025.116494;PMID:23921808;PMID:31663853;"
        "PMID:33459343;PMID:22750291;PMID:42834122"
    ),
    "verification_anchor": "RUN-P4-007;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030;FLAGSHIP-EALS-007;EV-P4-005;EV-P4-007",
}
