"""ExploreALS v2.3.0 Living Research Log Updates (UPD-2026-11-30-06 through UPD-2026-11-30-09)."""
from __future__ import annotations

UPD_2026_11_30_06: dict[str, str] = {
    "update_id": "UPD-2026-11-30-06",
    "date_iso": "2026-11-30",
    "release_tag": "v2.3.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-030;EALS-054;EALS-019;EALS-053",
    "decision_impact": (
        "Keeps NAD+ salvage exploratory under 3-PDB and multi-omic audits, and holds EALS-019 Arm B parked "
        "under dual JAK1/TYK2 IFNAR-PSMB8 trade-offs."
    ),
    "headline": (
        "NAMPT/NAD+/SARM1 3-PDB & Multi-Omic Salvage Audit, Plus Cryptic-IFN / CD8 / JAK1-TYK2-JAK2 Trade-Offs"
    ),
    "prior_state_or_assumption": (
        "Whether small-molecule intracellular NAMPT activators such as SIR4156 (CTR20253552) could safely boost "
        "neuronal NAD+ without elevating axonal NMN to trigger SARM1 (EALS-030) remained untested across human "
        "CNS snRNA, proteomics, and 3D structures. Likewise, whether selective JAK1 versus TYK2-JH2 inhibition "
        "offered a clean EALS-019 Arm B class winner without disrupting protective TBK1-IFN-beta-PSMB8 TDP-43 "
        "clearance remained unresolved."
    ),
    "new_evidence_or_revision": (
        "(1) NAD+ Clinical Calibration: Catalytic gold-nanocrystal suspension CNM-Au8 failed primary ALSFRS-R and "
        "mortality in HEALEY Regimen C (NCT04414345, N=161, DRR=0.98, 95% CrI 0.797-1.188, Pr=0.5906; PMID:40067821). "
        "Oral NAD+ precursor trials NO-ALS (NCT04562831, N=380) and EH301 (NCT03489200, N=32) have no posted "
        "ClinicalTrials.gov efficacy results as of Nov 30, 2026; "
        "(2) Human NAMPT/NMNAT Salvage Omics: NAMPT is strongly LoF-intolerant (pLI=1.0, LOEUF=0.224, missense Z=5.313, "
        "DepMap pan-lineage median Chronos=-0.316) with dual intracellular salvage versus extracellular TLR4 inflammatory signaling "
        "(NYGC TLR4 cervical +0.305 FDR=2.00e-6; lumbar +0.257). Across 8 neuronal snRNA checks, somatic NMNAT2 "
        "mRNA is 0/8 downregulated (Ruf L2/3 excitatory neurons [Exc_LINC00507] +0.145, exact p=0.0234), whereas nuclear NMNAT1 drops in "
        "8/8 paired TDP-43-low donors (-0.5066, exact p=0.00781). Labile axonal NMNAT2 protein is undetected across "
        "all four human CNS proteomes (0/4 detected; assay ceiling). Spiteri 2025 shows spinal NAMPT elevation (+0.711 all, p=0.0232) "
        "alongside NADSYN1 (-0.561, adjusted p=0.00519) and NAPRT (-1.332, p=0.0235) depletion, while Guise 2024 "
        "single-MN PARP1 correlates negatively with ALS severity (rho=-0.370, p=0.00108, verified via UniProt-mapped "
        "supplementary tables excluding unsorted index columns); "
        "(3) Human 3-PDB NAMPT Crystallography: Activator NP-A3 (PDB 8TM7, 1.79 Å, PMID:38352833) binds 3.692 Å from nicotinamide (NAM) "
        "without steric clash, contrasting with competitive dual PAK4/NAMPT inhibitor KPT-7523 (PDB 9WDD, "
        "PMID:42473948, 0.379 Å NAM clash) and rear-channel inhibitor PF-403 (PDB 8Y55, PMID:40486861, 7.774 Å from "
        "NAM, 0.157 Å overlap with NP-A3). SIR4156's structure remains undisclosed as of Nov 30, 2026, and (-)-hopeaphenol "
        "(DOI:10.1038/s41419-026-09384-8) is a 906.94 Da BBB-impermeant in vitro tool hit (TPSA=220.76 Å², 10 OH donors, "
        "Wager CNS MPO v2=1.000); "
        "(4) Neuroimmune and JAK1/TYK2/JAK2 6-Receptor Profiling: HIMALAYA RIPK1 inhibitor SAR443820 (NCT05237284, N=305, "
        "PMID:42716044) failed primary ALSFRS-R (-0.414, p=0.5289) and serum NfL (ratio 0.961, p=0.2356). Hobson "
        "2026 human meningeal CD45+ differential expression (8 ALS vs. 4 control donors, GSE288856) yields 0/10 panel-FDR hits with GZMB depleted "
        "in ALS (CD3+ T cells -1.361, exact permutation p=0.0162), and TCR clonality rarefied to 55 receptors per donor is null versus controls "
        "(0.0978 vs. 0.1633, permutation p=0.234; age/sex-adjusted p=0.573; higher only versus AD at 0.0412, p=0.0066). "
        "Cropper 2026 (GSE315777) yields 0 IFN hits, Barretto 2026 GSE330130 lumbar lymphocytes (11 ALS vs. 9 controls) yield "
        "0 FDR hits (pure microglia IRF1 +1.215, permutation p=0.0042, FDR=0.0966), cross-cohort PBMC concordance is 0/4 "
        "FDR (1 concordant vs. 12 discordant nominal), and Michaelis 2025 C9orf72 IL-10 survival (PMID:41034581; "
        "ENCALS-modeled predicted survival, Mann-Whitney U p=0.0382, exact permutation p=0.273) cautions against IL-10R blockade. "
        "Across 6 receptors, Sakai 2026 (PMID:42834122) neuronal TBK1-IFN-beta-IFNAR-PSMB8 monomeric TDP-43 "
        "clearance is disrupted by both JAK1-selective and TYK2-JH2 inhibitors. Wass 2026 whole-blood JAK1/JAK2 "
        "selectivity is 1.0x for upadacitinib versus 10.3x for povorcitinib and 16.3x for abrocitinib, while JAK1 "
        "also blocks IL-2R/Treg (8-10 nM), IL-10R, and gp130, leaving no single EALS-019 Arm B class winner."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves EALS-030 (#4/56), EALS-054 (#16/56), EALS-053 (#26/56), and EALS-019 Arm B (Tier 4 Parked) "
        "without tier changes. Keeps intracellular versus extracellular NAMPT and axonal NMNAT2/SARM1 coupling "
        "wet-lab-gated, and frames EALS-019 Arm B around an explicit dual-class JAK1/TYK2 safety trade-off."
    ),
    "primary_sources": (
        "NCT04414345;NCT04562831;NCT03489200;NCT05237284;PMID:40067821;PMID:38352833;PMID:42473948;PMID:40486861;"
        "PMID:33657413;PMID:25921090;PMID:42716044;PMID:42834122;PMID:41034581;PMID:31375130;"
        "PMID:40667053;10.1038/s41419-026-09384-8"
    ),
    "verification_anchor": "RUN-P4-009;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030",
}

UPD_2026_11_30_07: dict[str, str] = {
    "update_id": "UPD-2026-11-30-07",
    "date_iso": "2026-11-30",
    "release_tag": "v2.3.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-015;EALS-007;EALS-017;EALS-031;EALS-043;EALS-044;EALS-045",
    "decision_impact": (
        "Refutes SCFD1 solubility sequestration, flags an IL1RL1 cis-pQTL polarity hazard, rejects discrete "
        "CSF Alpha/Beta bimodality (0/5 cohorts), and traces serum p-tau217 to peripheral Big-tau."
    ),
    "headline": (
        "Multi-Platform cis-pQTL MR & SCFD1 (EALS-015) Confounder Audit, Plus CSF BCSFB Axis & Peripheral Big-Tau p-tau217"
    ),
    "prior_state_or_assumption": (
        "Portfolio genes had not been systematically audited against harmonized CSF and plasma cis-pQTL Mendelian "
        "randomization across Western 2024, Sun 2023, and Yang 2021. SCFD1's cross-cohort protein sign flip had "
        "been hypothesized to reflect insoluble sequestration, Tzeplaeff 2026 proposed discrete Alpha/Beta ALS CSF "
        "subtypes, and elevated serum p-tau217 in ALS was often interpreted as cortical Alzheimer-like tauopathy."
    ),
    "new_evidence_or_revision": (
        "(1) Multi-Platform cis-pQTL Wald MR (GCST90027164): Across 954 harmonized Western 2024 CSF SOMAscan 7k "
        "proteins (0 FDR<0.05), 1,456 Sun 2023 UKB-PPP plasma Olink 3072 proteins (2 FDR<0.05; 1 non-protein-altering "
        "cis-pQTL at TNIP1 rs12518386 MR beta=-1.330, p=8.21e-7, FDR=0.00120 in the multi-gene 5q33.1 GPX3/TNIP1 "
        "locus where human excitatory-neuron eQTL colocalization favored GPX3 [PP.H4=0.910] over TNIP1 [PP.H4=0.213]), "
        "and Yang 2021 (26 Brain / 155 CSF / 69 Plasma), 43/59 evaluated portfolio and Mendelian watch genes sit "
        "behind an intracellular assay ceiling (18 panel-present without cis-pQTLs including SCFD1, STMN2, UNC13A, "
        "ATG4B, and GPX3; 25 absent including SARM1, KCNQ2, YKT6, and DNAJC7). Single-SNP Wald MR cannot separate "
        "colocalized causality from LD confounding. Strong-instrument null susceptibility MR for CHIT1, CHI3L1, "
        "CHI3L2, GPNMB, C1QA, GRN, TMEM106B, and EPHA4 (p=0.15-0.98) aligns with reactive microglial clearance "
        "(Fogh 2016 progression summary statistics GCST003632 are unavailable in the GWAS Catalog as of Nov 30, 2026); "
        "(2) IL1RL1 (EALS-007) Fluid MR Polarity: IL1RL1 is the sole portfolio gene with 4-table, 2-platform, 2-tissue "
        "concordant nominal protective polarity (Western CSF -0.023 p=0.026; Sun Plasma -0.040 p=0.017; Yang CSF "
        "-0.079 p=0.027; Yang Plasma -0.219 p=0.025; below study-wide FDR significance, FDR=0.27-0.49), flagging an sST2-versus-ST2L sign-inversion "
        "hazard; "
        "(3) SCFD1 (EALS-015) Confounder Review: Feneberg 2025 refutes solubility sequestration because both soluble "
        "(-0.3212) and insoluble (-0.3315) cortical fractions are depleted. Spiteri 2025 Subject 6 (postmortem interval 655 h) "
        "carries extreme statistical leverage (0.9921 vs. 2p/n threshold 0.667) with rank-deficient Diagnosis+Onset (6/7). "
        "Matched-bank PMI/age/sex-adjusted Munich BA6 SCFD1 is a non-significant positive trend (n=79, beta=+0.1095, "
        "p=0.0862; within the primary brain bank +0.1737; Parkinson's/MS brain bank has 18 Controls and 0 ALS, chi-squared p=1.50e-5), "
        "opposing exploratory Guise single-MN loss (-2.0272, n=3 ALS vs. 2 controls); "
        "(4) Four-Platform CSF Proteomics and BCSFB Permeability Axis: Hartigan dip testing fails discrete Alpha/Beta "
        "bimodality across 5/5 independent ALS CSF cohorts (0/5 dip p<0.05). Disjoint Blood-CSF-Barrier (BCSFB) "
        "plasma-permeability proteins correlate at r=0.7604, 0.9061, and 0.9373 with Tzeplaeff Alpha inside "
        "healthy controls alone (and r=0.6859, 0.8928, and 0.9432 in ALS), reclassifying it as a continuous BCSFB "
        "permeability versus synaptic axis present in controls. Yasui 2026 (PMC13321115) demonstrates asymmetric "
        "platform physics: TMTpro MS detects 297 differentially expressed CSF proteins (148 downregulated, 46.6% CNS-derived) versus 40 on Olink "
        "Explore HT (0 downregulated; 12 common), while EARLY-ALS is verified as a prodromal clinical questionnaire "
        "rather than CSF proteomics; "
        "(5) Peripheral Big-Tau Origin of Serum p-tau217: Re-analysis of Abu-Rumeileh & Otto 2026 (PXD079878, "
        "PMC13691104) confirms muscle p-tau217 immunoprecipitation detects Big-tau in 4/4 ALS and 4/4 control "
        "muscles versus 0/4 brain-derived tau (BD-tau) in both arms. BD-tau depletion collapses serum p-tau217 "
        "ALS-versus-control AUC from 0.799 to 0.582 (DeLong p=0.001), and WT brain Iso-Seq (GSE324361) carries "
        "only 0.45-0.50% Big-tau, tracing direct serum p-tau217 to non-brain-derived peripheral muscle and/or "
        "lower-motor-neuron Big-tau rather than cortical AD tauopathy (alongside 12/44 Chia 2025 markers mapped to "
        "peripheral skeletal muscle in PXD060425, 5 ALS vs. 5 controls)."
    ),
    "portfolio_and_gate_consequence": (
        "Preserves EALS-015 (Keep · Exploratory) pending isogenic 14q12 LD-block editing (rs229143/rs10139154) and "
        "genotype-stratified targeted PRM mass spectrometry, adds the 4-table fluid cis-pQTL sign-inversion check to EALS-007, rejects "
        "unadjusted discrete Alpha/Beta CSF subtyping for trial enrollment, and embeds BD-tau-IP specificity and "
        "skeletal-muscle leakage controls for blood tau and Olink ALS biomarkers."
    ),
    "primary_sources": (
        "PMID:34873335;PMID:37794186;PMID:39528825;PMID:34239129;PMID:40826370;PMID:41028049;PMID:38183652;"
        "PMID:38849340;PMID:40375307;PMID:39548852;PMID:41776751;PMID:40713859;PMID:42698373;PMID:42396333;"
        "PMID:42854356;PMID:42918778;PMID:42473039;PMID:40830661"
    ),
    "verification_anchor": "RUN-P4-009;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-007;FLAGSHIP-EALS-031",
}

UPD_2026_11_30_08: dict[str, str] = {
    "update_id": "UPD-2026-11-30-08",
    "date_iso": "2026-11-30",
    "release_tag": "v2.3.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-056;EALS-033;EALS-001;EALS-002;EALS-022",
    "decision_impact": (
        "Expands the portfolio from 55 to 56 hypotheses by adding DNAJC7 (EALS-056) at #24/56 in Tier 3, "
        "keeping 7 other Mendelian axes and emerging upstream modalities in the research log."
    ),
    "headline": (
        "Portfolio Expansion (55 to 56): DNAJC7 (EALS-056) Added via 8-Axis Mendelian Review, Plus Pan-RBP, "
        "Ferroptosis, Glial Screens, Cortical TE & Non-ASO Modalities"
    ),
    "prior_state_or_assumption": (
        "DNAJC7 was tracked solely in the Living Research Log pending symmetric comparison against 7 other "
        "Mendelian ALS axes (NEK1, KIF5A, GRN/TMEM106B, SPTLC1/2, NUP50, EPHA4, and VCP). Pan-RBP convergence "
        "(TARDBP/FUS/SFPQ), ferroptosis/PUFA rescue, glial CRISPRbrain suppressors, spliceosome and kinase "
        "modifiers (SYF2, HIPK2, MAP2K7, OGT), cortical HML-2 versus L1HS bimodality, and emerging non-ASO "
        "modalities (XL20, VTx-002, M102, tU7, oral U1 modifiers) had not been systematically stress-tested."
    ),
    "new_evidence_or_revision": (
        "(1) Single-Gene DNAJC7 (EALS-056) Portfolio Addition and 8-Axis Mendelian Review: Symmetric triage across "
        "8 Mendelian axes (de-bundled into 10 single genes) ranks NEK1 first on human genetics (Hop 2026 "
        "P=6.49e-13, ClinGen Definitive), but its 3,777-3,861 bp coding sequence exceeds scAAV and leaves <840 bp "
        "in ssAAV, sporadic CNS NEK1 protein is elevated (+0.548, adjusted p=0.044), and PXD079815 (Agarwal 2026 "
        "PMID:42947405) is a U-2 OS and recombinant kinase assay rather than postmortem CNS proteomics. DNAJC7 "
        "ranks first on translational AAV delivery readiness: Hop 2026 P=8.765e-8 (ultra-rare moderate- and high-impact variants OR=2.87, "
        "P=2.221e-8), Elmaleh 2026 NMR proof that E425K uncouples J-domain Hsp70 activation while retaining TPR "
        "holdase binding (PMID:41531269), Nakayama 2026 Kii ALS frameshift carrier vs. elevated DNAJC7 in "
        "non-mutated ALS (PMID:42362484), compact 1,485-bp coding sequence (494 aa; AF-Q99615-F1 E425 pLDDT=92.12) fitting "
        "ssAAV and marginally scAAV, and a nominal downward Barretto motor cortex (MTC) Layer 5 spatial trend (-0.163, permutation "
        "p=0.020) against unchanged bulk proteomics; "
        "(2) Seven Remaining Mendelian Axes Kept in the Research Log: KIF5A Delta-Exon27 sporadic cryptic splicing is "
        "undetected across all evaluated Iso-Seq and splicing cohorts (0/6 NYGC Iso-Seq, 0/2 TDP-43-KD i3Neuron Iso-Seq, and 0 Rummens/Brown/Kozareva hits). "
        "GRN/TMEM106B failed FTD-GRN Phase 3 INFRONT-3 latozinemab (NCT04374136, N=102 FAS, CDR+NACC FTLD-SB "
        "+1.509, p=0.2278 despite 2.645x plasma PGRN; motor-ALS Hop P=0.522). SPTLC1/2 (PDB 7K0M, 2.82 Å, Exon 2-ORMDL3 interface) "
        "is already downregulated in sporadic ALS CNS and SPTLC2 knockdown impairs microglial phagocytosis (-0.670). "
        "NUP50 (Hop P=0.679; PDB 7MO0 53-residue RanBD interface), EPHA4 (Hop P=0.902; inducible knockout null "
        "PMID:32973290), and pan-essential VCP (DepMap -2.673) remain watch items; "
        "(3) Pan-RBP, Ferroptosis, Glial Screens, Modifiers, and Cortical TE: In GSE349169 (4 human control iPSC-MN "
        "lines; DESeq2 non-mitochondrial normalization; 45.86% exon-overlapping introns excluded; Untreated-vs-Scramble effect-filtered FPR 1.72% "
        "vs. 23.96% nominal), triple TARDBP+FUS+SFPQ convergence is 0 up / 0 down (both full n=4 and FUS leave-one-out n=3), "
        "whereas clean pairwise TARDBP+SFPQ yields 9 up / 19 down genes and 29 pure intron-retention up events. "
        "Giblin 2025 XML contains 0 ferroptosis mentions (FAT1 C9 excitotoxicity -29.27%, permutation p=0.00433, 6 ALS vs. 6 controls), "
        "while Tian 2021 CRISPRi confirms GPX4 oxidative essentiality (-16.94 without antioxidants, p=0.00293). Strict non-essential "
        "glial CRISPRbrain suppressors yield 55 Drager microglia and 55 Leng astrocyte hits with 2 clean overlaps "
        "(ADRA2B, NAGLU). SYF2 fails cellular essentiality screening (DepMap pan-lineage median Chronos=-1.012, peripheral nervous system [PNS]=-0.980; 39-polymer "
        "spliceosome PDB 9S2E PMID:42844479; noting gnomAD LOEUF=0.924 for partial ASO titration), HIPK2 shows a "
        "peer-reviewed in vivo polarity conflict (Lee 2016 PMID:27321923 vs. Valente 2026 "
        "DOI:10.1038/s41419-026-09284-x), and OGT is excluded on pleiotropic essentiality. GSE272624 NYGC motor "
        "cortex (n=123 ALS donors) shows tightly correlated HML-2 and L1HS (r=0.8315) with unimodal continuous "
        "distributions (Hartigan dip p>=0.619); "
        "(4) Emerging Non-ASO Upstream Modalities: XL20 (PMID:42399370) shows a 0.665 h spinal cord half-life (<15% "
        "weekly target coverage at three-times-weekly dosing) without TDP-43 splicing rescue. M102 (PMID:41188870) carries a catechol PAINS "
        "structural alert (RDKit catechol_A) and rapid COMT clearance (Wager v1 5.185 / Rankovic v2 5.000). VTx-002 (NCT07287397) "
        "is open-label uncontrolled as of Nov 30, 2026, dual tandem U7 snRNA (tU7) preprints (PMID:41573891, PMID:41394711) face adult AAV DRG limits, "
        "and oral U1 modifiers face VIBRANT-HD neurotoxicity."
    ),
    "portfolio_and_gate_consequence": (
        "Expands ExploreALS from 55 to 56 hypotheses by adding single-gene DNAJC7 (EALS-056) at #24/56 "
        "(Tier 3 · Keep · Exploratory; 4 validation hurdles). Ranks #1-#23 including all 8 Flagship Monographs "
        "remain unchanged while prior ranks #24-#55 shift by +1 to #25-#56, and the remaining 7 Mendelian axes "
        "and upstream non-ASO modalities stay tracked as Living Research Log benchmarks."
    ),
    "primary_sources": (
        "PMID:41917433;PMID:31768050;PMID:41531269;PMID:42362484;PMID:42947405;PMID:32973290;PMID:42844479;"
        "PMID:27321923;PMID:36736291;PMID:40067829;PMID:42399370;PMID:41188870;PMID:41573891;PMID:41394711;"
        "NCT04374136;NCT07287397;NCT07660614;10.1038/s41419-026-09284-x"
    ),
    "verification_anchor": "RUN-P4-009;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-001;FLAGSHIP-EALS-002",
}

UPD_2026_11_30_09: dict[str, str] = {
    "update_id": "UPD-2026-11-30-09",
    "date_iso": "2026-11-30",
    "release_tag": "v2.3.0",
    "update_category": "CLINICAL_TRIAL",
    "affected_ids": "EALS-031;EALS-033;EALS-009;EALS-030;EALS-001;EALS-002;EALS-056",
    "decision_impact": (
        "Refines cross-modality NfL and shared-placebo trial calibration across 20 ALS benchmark trials, "
        "confirms 0/26 portfolio trial status flips, and logs 9 pipeline drugs plus 4 Oct-Nov 2026 ALS trials."
    ),
    "headline": (
        "20-Trial Cross-Modality Benchmark Audit (eIF2B Regimen-Only NfL, PrimeC, DAZALS, Usnoflast/NUZ-001) & "
        "Nov 30, 2026 Trial Sweep"
    ),
    "prior_state_or_assumption": (
        "Cross-modality ALS Phase 2/3 benchmarks, including HEALEY eIF2B shared-placebo overlap, PrimeC JAMA "
        "Neurology 2026 primary tables and footnotes, DAZALS open-label survival-bias mechanics, and Usnoflast / "
        "monepantel-sulfone CNS MPO zwitterion and TPSA physics, had not been integrated alongside a live "
        "Nov 30, 2026 sweep of all 26 monitored portfolio trials and late-2026 ALS trial publications."
    ),
    "new_evidence_or_revision": (
        "(1) Twenty-Trial Cross-Modality Benchmark Review (19 unique drugs; 7 with posted ClinicalTrials.gov results and 13 unposted as of Nov 30, 2026): "
        "Six trials with structured results (N=1,285: CNM-Au8 DRR 0.98, HIMALAYA -0.414 p=0.529, BIIB105 -0.2 "
        "p=0.920, fosigotifator 120 mg DRR 1.06, DNL343 DRR 1.05, SLS-005 DRR 0.87) unanimously failed primary "
        "clinical endpoints. For neurofilament calibration, SOD1-targeting tofersen lowered plasma NfL GMR to 0.33 "
        "in VALOR (NCT02623699), whereas MIROCALS low-dose IL-2 (NCT03039673, PMID:40354799, N=220) achieved "
        "covariate-adjusted survival separation (HR=0.32, p=0.0070; low-pNfH HR=0.52, p=0.016) without a large "
        "early neurofilament (CSF pNfH) collapse, demonstrating that early neurofilament thresholds are modality-scoped; "
        "(2) HEALEY eIF2B Shared-Placebo Decomposition: Across Regimens F and G (combined N=559), 126/139 (90.6%) of "
        "DNL343's shared placebo overlaps fosigotifator's placebo (analytic rho=0.5349). Once shared placebo is "
        "removed, independent regimen-only (ERO) serum NfL is null for DNL343 (PMID:42771346; +0.058, 95% CI "
        "-0.022 to 0.139, P=0.15), while fosigotifator 120 mg ERO rose (+0.107, P=0.01) alongside a non-significant "
        "shared-placebo 240 mg shift (ratio 1.073, p=0.1364; see UPD-2026-12-01-06 for full peer-reviewed CIs); "
        "(3) PrimeC, DAZALS, and Medicinal-Chemistry Reviews: In PrimeC PARADIGM (NCT05357950, PMID:41837970, "
        "PMC12993734; 69 randomized, 68 ITT), the prespecified primary biomarker (neuron-derived EV [NDE] TDP-43/prostaglandin J2) was unreported, "
        "Month-6 and Month-18 NfL were null (GMR 0.99 and 0.91), and Table 2 footnote b reports 2 potentially "
        "drug-related SAEs (1 acute pancreatitis, 1 acute coronary syndrome; Methods confirm original assignment "
        "remained blinded during the open-label extension). For DAZALS (NCT05407324), 1,000-replicate Monte Carlo "
        "simulations calibrated to 6.1% Week-24 placebo mortality under a true null HR=1.00 (valid ITT median "
        "HR=1.0108) show severe bias under both t=0 healthy-crossover exclusion (median HR=0.495, 46.8% p<0.05 "
        "false positives) and Week-24 informative censoring (median HR=0.7968). Medicinal-chemistry profiling flags "
        "usnoflast (NCT07023835) as a pH-7.4 zwitterion (Wager CNS MPO v1 scores 5.132, 5.032, and 4.582 across basic pKa values 7.5, 8.2, and 9.1; "
        "CSF ng/mL paywalled in PMID:40511876) and NUZ-001 active metabolite monepantel sulfone (NCT07410806) "
        "with high polar surface area (Wager v1 2.372 vs. parent 3.023; TPSA 120.05 Å² [N/O-only] vs. 128.43 Å² [N/O/S/P-inclusive]; "
        "lactating blood-milk transport does not establish BBB penetration); "
        "(4) Portfolio Trial Sweep, 9-Drug Pipeline Watch, and Oct-Nov 2026 ALS Trials: Live Nov 30, 2026 ClinicalTrials.gov "
        "verification confirms 0/26 monitored portfolio trial triggers changed status (0/8 Tier 1 promotion triggers, "
        "0/6 unposted Tier 4 trials; 12 completed or past-primary trials have no posted results as of Nov 30, 2026 including "
        "QRL-201 ANQUR NCT05633459; CONQUR, PrimeC PARAGON, DAZALS Phase 3, and DNAJC7 trials are not yet registered as of Nov 30, 2026; "
        "NCT06365216 is confirmed Axoltis NX210c, not IL-2/Treg). Five non-US registry trials (CTR20253552, "
        "ACTRN12626000441314, ACTRN12626000650392, ACTRN12622000927729, ISRCTN15525855) and 9 pipeline drugs "
        "(11 NCTs) remain logged, including pridopidine HEALEY Regimen D (NCT04615923, N=163, DRR=0.99 [0.801-1.207], "
        "PMID:40067755, null across 7/7 secondaries with verbatim CT.gov typo 'verdiperstat' [sic]), Phase 3 "
        "NCT07322003 (ongoing as of Nov 30, 2026), ibudilast NCT04057898, NO-ALS NCT04562831, VTx-002 NCT07287397, orelabrutinib NCT07875972, "
        "LY3873862 NCT07883590, BIIB147 NCT07855211, LY4256984 NCT07100119/NCT07571200, and INS1202 NCT07290062. "
        "Four newly published Oct-Nov 2026 ALS trials are logged: ADORE oral edaravone (PMID:43051186), "
        "non-randomized HML-2 combination antiretroviral therapy (cART, PMID:43104703, relevant to EALS-033 retrotransposon therapy), Mecasin KCHO-1 "
        "Phase 2b (PMID:43091108), and KETO-ALS (PMID:42990966)."
    ),
    "portfolio_and_gate_consequence": (
        "Confirms 0 tier or decision changes across all 55 existing hypotheses (and 0 active ClinicalTrials.gov trials as of Nov 30, 2026 for "
        "EALS-056 DNAJC7), syncs DNL343's null regimen-only NfL contrast onto EALS-009, tracks all "
        "9 pipeline drugs and 4 late-2026 ALS trials in the Living Research Log, and embeds modality-scoped NfL "
        "calibration, shared-placebo decomposition, and crossover-bias guards into clinical evaluation."
    ),
    "primary_sources": (
        "NCT02623699;NCT03039673;NCT05740813;NCT05842941;NCT05136885;NCT05237284;NCT05357950;NCT05407324;NCT07023835;"
        "NCT07410806;NCT04615923;NCT07322003;NCT04057898;NCT07875972;NCT07290062;NCT05633459;NCT06365216;"
        "PMID:40354799;PMID:40067821;PMID:42716044;PMID:42771346;PMID:41837970;PMID:40067755;PMID:40511876;"
        "PMID:43051186;PMID:43104703;PMID:43091108;PMID:42990966"
    ),
    "verification_anchor": "RUN-P4-009;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-031;FLAGSHIP-EALS-002",
}

V23_LIVING_UPDATES: list[dict[str, str]] = [
    UPD_2026_11_30_09,
    UPD_2026_11_30_08,
    UPD_2026_11_30_07,
    UPD_2026_11_30_06,
]
