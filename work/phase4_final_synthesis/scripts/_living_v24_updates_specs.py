"""ExploreALS v2.4.0 Living Research Log Updates (UPD-2026-12-01-01 through UPD-2026-12-01-06)."""
from __future__ import annotations

UPD_2026_12_01_01: dict[str, str] = {
    "update_id": "UPD-2026-12-01-01",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "LITERATURE_INGESTION",
    "affected_ids": "EALS-015;EALS-022;EALS-030;EALS-056;EALS-007;EALS-023",
    "decision_impact": (
        "Retains all 56 hypotheses with zero new additions: brain mass-spectrometry cis-pQTLs yield 0 clean "
        "tractable inhibition targets, deduplicated MetaBrain MR yields 8 Lead-SNP Wald FDR hits (only 4/12 "
        "initial uncorrelated IVW hits survive plus 4 newly resolved lead-SNP pairs) and 4 1000G EUR r^2<0.01 "
        "clumped survivors, and Hop 2026 exome hits plus DNAJC7 Hsp70-relay structures remain exploratory watches."
    ),
    "headline": (
        "Human Brain MS cis-pQTLs (Wingo 2025), LD-Clumped MetaBrain MR, NYGC Batch Analysis & Hop 2026 Exomes + DNAJC7 Relay"
    ),
    "prior_state_or_assumption": (
        "Whether multi-ancestry human brain mass-spectrometry cis-pQTLs (Wingo 2025), MetaBrain druggable-genome "
        "MR, blood methylation survival loci (EBioMedicine 2026), or unmined Hop 2026 rare-variant exome hits "
        "yielded tractable ALS inhibition targets or immediate portfolio additions beyond EALS-056 (DNAJC7) "
        "had not been verified at primary-table and LD-clumped resolution."
    ),
    "new_evidence_or_revision": (
        "(1) Human Brain MS cis-pQTLs (Wingo 2025, PMID:40921788, PMC12425806): Across N=1,362 DLPFC proteomes "
        "(ALS Tables S11 and S14 non-Hispanic White n=1,013; overlapping ROSMAP/Banner), 20 ALS PWAS/SMR "
        "proteins (16 stringent SMR FDR<0.05; 7 positive-Z risk, 13 negative-Z loss-of-function) yield 0 clean "
        "small-molecule-tractable inhibition targets. SCFD1 (EALS-015) and CAMLG are essential; SPATA2 "
        "(PWAS Z=+6.48, SMR p=1.04e-6, HEIDI p=0.189) is an intracellular non-enzymatic LUBAC/CYLD adapter "
        "(0 small-molecule or antibody tractability flags, pLI=0.9994, LOEUF=0.403, unresolved chr20q13.13 "
        "LD with SLC9A8, and opposite-direction spinal depletion). Table S21 lists 8 wrong-sign TBK1 "
        "inhibitors against protective TBK1, and Western 2026 (PMID:42054495) confirms under 30% plasma-CSF "
        "pQTL overlap. Table S14 DNAJB2 (EALS-022) PMR-Egger (beta=-0.08886, p=1.18e-4, FDR=0.0219, "
        "pleiotropy p=0.394) shares chr2q35 LD with stronger opposite-direction CYP27A1 (beta=+0.298, "
        "p=1.38e-5) and ATG9A (beta=-0.569), requiring conditional chr2q35 colocalization; "
        "(2) MetaBrain Druggable MR & Blood Epigenetics: Harmonizing Zenodo 19135141 (DOI:10.5281/zenodo.19135141) "
        "removes 7 upstream duplicate SNP rows (collapsing hippocampal IL1RL1 [EALS-007] below FDR) and "
        "quarantines 9 cross-gene CHI3L1/CHIT1 cloned exposures. Against van Rheenen 2021 (PMID:34873335), "
        "8 of 12 initial uncorrelated r^2<0.4 IVW hits fail LD-immune Lead-SNP Wald FDR (4/12 survive plus 4 "
        "new lead-SNP pairs = 8 Lead-SNP Wald FDR<0.05 hits across 63 non-cloned gene-tissue pairs: EHMT2 "
        "spinal cord beta=+0.0803, p=1.63e-6; TBK1 cortex -0.2122; ANO5 cerebellum +0.0853; NEK1 "
        "cortex/cerebellum -0.0636/-0.0610; SARM1 spinal cord/cerebellum +0.0459/+0.0706; EHMT2 cortex "
        "+0.0908). Of those 8, only 4 survive 1000G EUR r^2<0.01 LD-clumped IVW FDR<0.05 (EHMT2 spinal cord, "
        "NEK1 cortex and cerebellum, and SARM1 spinal cord). In EBioMedicine 2026 (PMID:41380476, PMC12754208; "
        "blood WGS n=511 [389 alive, 122 deceased], blood EPIC methylation n=459, 88 Bonferroni CpGs across "
        "40 genes), BAG6 cg27014438 replicates in PUTH-ALS blood (n=204, HR=1.148, 95% CI 1.01-1.304, p=0.031). "
        "TargetALS Table S11 tested BAG6 mRNA only (0/5 CNS tissues replicated, p=0.320-0.898; mQTL rs28732154 "
        "survival p=0.56), scoping BAG6 as a peripheral prognostic marker; "
        "(3) NYGC Batch Separation & Hop 2026 Exomes + DNAJC7 Relay: Re-analysis of 1,246 unambiguous NYGC "
        "samples (326 donors; Jung 2026 PMID:42794442) reproduces complete consortium-diagnosis separation in "
        "Lateral Motor, Medial Motor, and Occipital Cortex (lumbar genome-wide non-mitochondrial median "
        "log2FC=+0.0063). In Hop 2026 (PMID:41917433; 17,919 cases, 200,703 controls), 5 novel Table 1 "
        "single-variant hits (GBGT1 p.R152L meta p=1.99e-11, YKT6 p.Y64C p=1.50e-9, CAPN2 p.I530V p=1.18e-8, "
        "HTR3C p.T186A p=1.71e-8, KNTC1 p.W287R p=2.96e-8) and GCEP Limited genes CFAP410 and ARPP21 require "
        "replication or polarity resolution. For EALS-056 (DNAJC7; Hop p=8.77e-8, OR=2.87; Yamashita 2025 "
        "PMID:40802071; Elmaleh 2026 PMID:41531269), comparing J-domain-bound DnaK structure PDB 5NRO "
        "(PMID:29290615; 0 Glu44 intermolecular contacts <=4.5 Å) against apo-J-domain human Hsc70/HSPA8 "
        "ATPase NBD + ADP/Ca2+ PDB 6ZYJ (PMID:33295873) shows 2.374-3.965 Å conformational lobe RMSD. All "
        "CASA co-chaperones (DNAJC7, BAG3, DNAJB6, HSPB8) are barred from inhibition, and GSE289053 DNAJC7 "
        "R156X/+ iPSC-MNs (Fleming 2024 PMID:39651147, preprint; single donor N=1, descriptive DESeq2 ratio "
        "0.55) show severe WT differentiation-purity drift."
    ),
    "portfolio_and_gate_consequence": (
        "Requires conditional chr2q35 colocalization before claiming DNAJB2 (EALS-022) brain-MS causality, "
        "bars inhibition across all CASA co-chaperones, and flags DNAJC7 TPR-EEVD stoichiometry bounds for "
        "gene-augmentation dosing across EALS-015, EALS-022, EALS-030, EALS-056 (#24/56), EALS-007, and EALS-023."
    ),
    "primary_sources": (
        "PMID:40921788;PMID:42054495;PMID:41380476;PMID:42794442;PMID:34873335;PMID:41917433;"
        "PMID:31768050;PMID:39651147;PMID:40802071;PMID:41531269;PMID:41728998;PMID:29290615;"
        "PMID:33295873;10.5281/zenodo.19135141;GSE289053"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-030",
}

UPD_2026_12_01_02: dict[str, str] = {
    "update_id": "UPD-2026-12-01-02",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-030;EALS-054",
    "decision_impact": (
        "Keeps SLITRK2, XL20, and JRMS/INI-43 as exploratory watches without portfolio promotion, confirms "
        "Scramble-masked TARDBP-SFPQ intron retention, documents RT-qPCR UNC13A cryptic-exon ceilings, and "
        "maps obligate NAMPT homodimer rear-channel physics."
    ),
    "headline": (
        "Scramble-Masked TARDBP-SFPQ Intron Retention, Cryptic RT-qPCR Ceilings, SLITRK2 Scoped to FUS-ALS & TDP-43/NAMPT 3D Analysis"
    ),
    "prior_state_or_assumption": (
        "Shared exon-level loss between TARDBP and SFPQ knockdown, spinal axonal SLITRK2 upregulation in "
        "FUS-ALS, small-molecule TDP-43 disaggregators (XL20 and KPNB1 modulator JRMS/INI-43), and NAMPT "
        "allosteric activators had been proposed as broadly applicable sporadic ALS splicing or proteostasis "
        "mechanisms without Scramble-stress masking, sporadic-CNS replication checks, or obligate homodimer analysis."
    ),
    "new_evidence_or_revision": (
        "(1) Scramble-Masked TARDBP-SFPQ Overlap & Cryptic Splicing Ceilings: In GSE349169 (public GEO series, "
        "unlinked to PubMed as of Dec 2026), removing untreated-vs-Scramble transfection stress genes (238 "
        "FDR<0.05; 1,108 broad stress genes) collapses TARDBP-SFPQ exonic downregulation overlap to null under "
        "continuous gene-length plus expression logistic LRT (broad-clean OR=1.696, p=0.109). By contrast, "
        "constitutive intron retention remains enriched (FDR-clean continuous-length OR=3.637, p=6.00e-4; "
        "broad-clean OR=4.968, p=1.64e-4; cf. Taylor 2022 PMID:36414621). Because SFPQ is pan-essential, "
        "total knockdown is barred and work is restricted to altSFPQ isoform (Neeves 2025 PMID:40845103) or "
        "axonal transport rescue. In the Koide 2026 RT-qPCR dataset (PMID:41121980, DOI:10.5281/zenodo.17053632; "
        "94 qPCR table wells at Cq>=35, 62 undetermined, and 0 deposited non-template controls), cryptic STMN2 "
        "(42.04x, exact p=0.00433; Fig. 4b LoD 0.109-0.130% TDP-43 loss) and ACTL6B (3.85x, p=0.0303) separate "
        "ALS from controls, whereas cryptic UNC13A fails separation (1.11x, p=0.874). That assay ceiling "
        "contrasts with strong postmortem TDP-43 subtype correlations in Ikegami 2026 (PMID:42983891; UNC13A "
        "rho=0.895, tSTMN2 rho=0.870); "
        "(2) SLITRK2 Scoped to FUS-ALS: Although GSE308345 FUS-mutant axons show SLITRK2 elevation (+2.414 log2FC, "
        "exact p=0.00952; de Jongh 2026 PMID:43020779), sporadic ALS evidence fails replication across GSE349169 "
        "TARDBP-KD (q=0.0810, driven by 1 line at +2.016 vs. -0.128 to +0.142 in 3 lines), NYGC 5-marker "
        "cell-type deconvolved bulk (0/5 regions significant; lumbar beta=-0.118, p=0.0671), and Hop 2026 exomes "
        "(p=0.981; only Ruf 2026 PMID:41803120 cortical TDP-43-low neurons +0.273 log2FC, p=0.0313). Given positive "
        "FUS-ASO FUSION Phase 3 topline reports (NCT04768972, unposted on ClinicalTrials.gov as of Dec 2026), "
        "SLITRK2 is scoped strictly to FUS-ALS; "
        "(3) Non-ASO TDP-43 Small Molecules & 6-PDB NAMPT Homodimer: XL20 (Gao 2026 PMID:42399370; Asinex "
        "BDF34019555, MW 352.44 Da, TPSA 93.09 Å², Wager 2010/2016 Pfizer CNS MPO 4.614 [pKa sweep 4.314-5.064]) "
        "reaches 0.0653 uM mouse brain Cmax at 5 mg/kg and 4.577 uM total at 50 mg/kg vs. 6.25-20 uM cellular "
        "rescue (2.61-4.24% weekly cord coverage above 1 uM on 3x/wk dosing). While authors reported preserved "
        "basal splicing, XL20 has not demonstrated human STMN2/UNC13A/KCNQ2 cryptic-exon rescue and carries a "
        "Trp334 condensation-dependent splicing-loss hazard (Hallegger 2021 PMID:34380047). JRMS (Shenouda 2026 "
        "PMID:41549027; structurally identical to nuclear-import inhibitor INI-43, van der Watt 2016 "
        "PMID:26832790; Wager CNS MPO 4.004 [pKa sweep 3.654-4.139]) targets pan-essential KPNB1 (pLI=1.0, "
        "LOEUF=0.119, DepMap median Chronos -2.511), creating a chronic endogenous TDP-43 nuclear re-import "
        "hazard; PRIDE PXD062725 deposits raw mass-spectrometry files only (untested). Across 6 verified human "
        "NAMPT obligate homodimers (<=3.2 Å: activators PDB 8TM7 [PMID:38352833] and PDB 8F7L [Ratia & Thatcher "
        "2023 PMID:36746631], rear-channel inhibitor PF-403 in PDB 8Y55 [PMID:40486861], dual inhibitor PDB 9WDD "
        "[PMID:42473948], and PDB 8IVU/9IWT), Phe193 forms a shared aromatic tunnel wall and PF-403 bridges "
        "the dimer via Chain B Gln92. Balanced-bank covariate-adjusted lumbar NAMPT mRNA (beta=+0.207, "
        "p=0.271; raw +0.585 log2FC) flips negative after 5-marker cell-type deconvolution (beta=-0.287, "
        "p=0.189). Bidirectional NAMPT risks (NMN-driven SARM1 "
        "activation and TLR4 inflammation vs. systemic inhibition toxicity) and recessive LCA9 blindness for "
        "NMNAT1 (PMID:22842230) reinforce EALS-030 (SARM1) and EALS-054 (NADSYN1)."
    ),
    "portfolio_and_gate_consequence": (
        "Gates XL20 and JRMS on verified human STMN2/UNC13A/KCNQ2 cryptic splicing rescue and unbound CNS PK, "
        "and scopes SLITRK2 strictly to FUS-ALS while keeping EALS-001 (#1/56), EALS-002 (#2/56), EALS-006 "
        "(#3/56), EALS-030 (#4/56), and EALS-054 (#16/56) in place."
    ),
    "primary_sources": (
        "PMID:43020779;PMID:36414621;PMID:40845103;PMID:41121980;PMID:42983891;PMID:41803120;"
        "PMID:42399370;PMID:41549027;PMID:26832790;PMID:34380047;PMID:38352833;PMID:36746631;"
        "PMID:40486861;PMID:42473948;PMID:22842230;PMID:22778837;PMID:26991242;NCT04768972;"
        "10.5281/zenodo.17053632;GSE349169;GSE308345;PXD062725"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-001;FLAGSHIP-EALS-002;FLAGSHIP-EALS-030",
}

UPD_2026_12_01_03: dict[str, str] = {
    "update_id": "UPD-2026-12-01-03",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-053;EALS-019;EALS-017",
    "decision_impact": (
        "Holds NLRP3, STING1, BTK, and GRM5 as exploratory watches pending human efficacy and selectivity data, "
        "separates STING 9XGR taxifolin polyphenol vs. 9XHG structures, and confirms EALS-017 GPNMB biomarker status."
    ),
    "headline": (
        "Human Microglial NLRP3 Null vs. Rival NLRC4 Elevation, STING 9XGR vs. 9XHG Structures, BTK & Spinal MN GRM5 Analysis"
    ),
    "prior_state_or_assumption": (
        "Brain-penetrant NLRP3 inhibition (usnoflast, UNITE-ALS), STING1 antagonism, BTK blockade, and "
        "metabotropic glutamate receptor 5 (GRM5) negative allosteric modulation had been nominated from "
        "preclinical neuroinflammation or excitotoxicity models without an 8-cohort human spinal microglia "
        "sibling-sensor screen, crystallographic symmetry-mate verification, or clinical glutamate-class calibration."
    ),
    "new_evidence_or_revision": (
        "(1) Human Spinal Microglial Inflammasome Analysis Across 8 CNS Cohorts: Phase 2b UNITE-ALS "
        "(NCT07023835, N=240, active, not recruiting as of Dec 2026) tests brain-penetrant NLRP3 inhibitor "
        "usnoflast (Wager CNS MPO 5.032, 5-parameter zwitterion score 4.032; NACHT pocket PDB 7ALV 2.83 Å, "
        "20 residues, PMID:34687713). Across human spinal microglia, however, NLRP3 mRNA is flat or reduced "
        "in Barretto 2026 NYGC lumbar pure microglia (GSE330130, 11 ALS vs. 9 controls: +0.234 log2FC, exact "
        "p=0.787; covariate-adjusted beta=+0.140, p=0.842), Takeuchi 2025 lumbar microglia (PMID:41218062: "
        "+0.062 log2FC, p=0.883), Zelic 2025 cervical microglia (PMID:40132594: -0.836 log2FC, p=0.00404), "
        "Edinburgh microglia (-0.510 log2FC, p=0.0444), and NYGC 5-marker deconvolved lumbar bulk (beta=-0.020, "
        "p=0.867). Genetic support is absent (0 genome-wide significant GWAS SNPs; min p=1.91e-5), "
        "and obligate NLRP3 partner NEK7 is downregulated (-0.363 log2FC, p=0.0278). Although mRNA abundance "
        "does not directly measure post-translational ASC-speck inflammasome activation, rival sensor NLRC4 "
        "rises in lumbar pure microglia (+0.798 log2FC, p=0.00760; covariate-adjusted beta=+0.781, p=0.0256) "
        "and macrophages (+0.946 log2FC, p=0.0372) alongside CASP1 (covariate-adjusted beta=+0.762, p=2.00e-6) "
        "and spinal IL18 (cervical beta=+0.552, p=5.08e-6; lumbar beta=+0.451, p=3.62e-5; Hummel 2021 "
        "PMID:33781799). In leptomeningeal CD3+ T cells (Hobson 2026 PMID:41593242), cytotoxic effectors GZMB "
        "(-1.362 log2FC, p=0.0162), PRF1 (-0.918 log2FC, p=0.0121), and GNLY (-1.499 log2FC, p=0.0242) are depleted; "
        "(2) STING1 Structural Separation, BTK & RIPK1 Calibration: Symmetry-mate inspection in space group "
        "C 2 2 21 separates STING-CTD agonist complex PDB 9XGR (2.27 Å, DOI:10.1016/j.rechem.2026.103456; "
        "1 ASU + 8 assembly-1 symmetry-mate contacts, 132 atom pairs; ligand DH2 / 09-B11 is taxifolin, a "
        "catechol flavanonol polyphenol carrying a PAINS alert) from PDB 9XHG (1.476 Å, benzofuran-2-carboxylic "
        "acid ligand 1IL / F8W, 6 ASU contacts at 0.50 occupancy, 84 atom pairs; unpublished RCSB release as of "
        "Dec 2026). BTK rises in activated lumbar microglia (+1.721 log2FC, p=0.00962) and NYGC cervical bulk "
        "(beta=+0.554, q=2.14e-6; Hop chrX omnibus p=0.0403) but is gated by X-linked agammaglobulinemia safety "
        "(pLI=1.0; orelabrutinib Phase 2 NCT07875972 not yet recruiting as of Dec 2026). HIMALAYA (NCT05237284, "
        "PMID:42716044, N=305) confirms RIPK1 clinical futility; "
        "(3) Spinal MN GRM5 Discordance & Confirmatory GPNMB/HIPK2: Although GRM5 rises in Takeuchi 2025 lumbar "
        "somatomotor neurons (PMID:41218062: +4.082 log2FC, p=0.00216, panel FDR=0.0498) and Barretto 2026 NYGC "
        "lumbar motor neurons (GSE330130, 7 ALS vs. 5 controls post-UMI filter: +2.141 log2FC, p=0.0126, panel "
        "FDR=0.316), Barretto lumbar ventral horn Visium (GSE330224) moves in the opposite direction (-1.212 "
        "log2FC, p=0.00120; motor cortex Layer 5 +0.342 log2FC, p=0.00180). Ruf 2026 TDP-43-low neurons "
        "(PMID:41803120: +0.0215 log2FC, p=0.766) and NYGC deconvolved lumbar bulk (beta=+0.125, p=0.264) "
        "are null, GWAS has 0 genome-wide SNPs within +/-250 kb (min p=3.83e-4), and glutamate-antagonist "
        "comparators failed (MND-SMART memantine NCT04302870 PMID:39307154 one-sided p=0.36; perampanel 8 mg "
        "worsening -8.4 points, p=0.015). Confirmatory GSE282665 VCP-mutant microglia (Clarke 2024 PMID:39593143, "
        "n=3 vs. 4) elevate GPNMB (+1.088 log2FC, Welch p=0.00263, exact permutation floor p=0.0571) independently "
        "of NLRP3 (p=0.575), reinforcing EALS-017 biomarker status. HIPK2 remains split across opposing Lee 2016 "
        "(PMID:27321923) vs. Valente 2026 (DOI:10.1038/s41419-026-09284-x) directionality under pLI=1.0 constraint."
    ),
    "portfolio_and_gate_consequence": (
        "Tracks UNITE-ALS (NCT07023835, PCD 2028-03) as an exploratory watch while flagging NLRC4 bypass and "
        "spinal-MN GRM5 replication plus tolerability gates, keeping EALS-053 (#26/56), EALS-019 (Tier 4 "
        "Parked Arm B), and EALS-017 (Benchmark / Biomarker) in place."
    ),
    "primary_sources": (
        "PMID:33781799;PMID:42716044;PMID:39307154;PMID:41593242;PMID:39593143;PMID:27321923;"
        "PMID:34687713;PMID:36442502;PMID:40511876;PMID:39074525;PMID:42834122;PMID:41218062;"
        "PMID:40132594;PMID:41803120;NCT07023835;NCT05237284;NCT04302870;NCT07875972;"
        "10.1016/j.rechem.2026.103456;10.1038/s41419-026-09284-x;10.1016/S1474-4422(26)00277-2;"
        "GSE330130;GSE330224;GSE282665"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002",
}

UPD_2026_12_01_04: dict[str, str] = {
    "update_id": "UPD-2026-12-01-04",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-020",
    "decision_impact": (
        "Keeps PC-OxPL AAV-scFv, NFE2L2/ferroptosis modulation, and SIGMAR1/VAPB ER-mitochondrial tethering "
        "as exploratory watches (0 new additions) after small-RNA batch collapse, multi-TSS lethality checks, "
        "and HEALEY Regimen D/E clinical calibration."
    ),
    "headline": (
        "GSE324010 Small-RNA Batch Collapse (PC-OxPL/SOD1 Null), Multi-TSS Ferroptosis Hazards & SIGMAR1/VAPB Calibration"
    ),
    "prior_state_or_assumption": (
        "AAV-delivered anti-oxidized-phospholipid scFv (hE06), NFE2L2/PUFA ferroptosis targeting, and "
        "SIGMAR1/VAPB ER-mitochondrial tethering agonists had shown striking preclinical survival or "
        "transcriptomic reversal signals without symmetric small-RNA batch adjustment, multi-TSS CRISPRi/a "
        "neuron-lethality checks, or shared-placebo HEALEY Regimen D/E correlation accounting."
    ),
    "new_evidence_or_revision": (
        "(1) GSE324010 Small-RNA Batch Collapse (PMID:42614391): Re-analysis of all 90 samples (66 single-donor "
        "WT motor neuron progenitor wells + 24 SOD1-mutant/WT wells; 60,345 unique genes) uncovers a dominant "
        "non-coding small-RNA technical factor (PC1 of 261/312 non-coding SRP/snRNA/snoRNA genes accounting "
        "for 47.87% global WT variance and 47.46% within-arm residual variance; Pearson r=0.7868, p=5.12e-6 "
        "with SOD1 global PC1). Applying this RUVg-style batch adjustment symmetrically across the companion "
        "SOD1-mutant cohort collapses unadjusted hE06 reversal (Spearman r=-0.4602, p=0.00113 across 47 DEGs) "
        "to null (r=+0.0438, p=0.475 across 268 RUVg DEGs; 0 FDR<0.05 DEGs reversed by hE06 beyond control AAV "
        "in both WT PONPC and SOD1). Furthermore, WT PONPC DEGs fail human sALS lumbar motor neuron concordance "
        "(Barretto 2026 NYGC lumbar motor neurons GSE330130: 24 shared DEGs, Spearman r=+0.3574, p=0.0864, only "
        "29.17% same-sign); "
        "(2) Multi-TSS Ferroptosis & PUFA Paradox: Preserving all multi-TSS rows in Tian 2021 human i3Neuron "
        "CRISPRi/a survival screens (PMID:34031600) exposes severe antioxidant/desaturase safety hazards: "
        "NFE2L2 activation reduces antioxidant-free survival (phenotype -0.935, p=0.0364), NQO1 CRISPRa is "
        "strongly lethal (phenotype -13.878, Gene Score=-34.637), and FADS1 (-3.780, p=0.0207) plus FADS2 "
        "(-2.051, p=0.0220) show bidirectional lethality. Comparing Giblin 2025 (PMID:40000803, where neuronal "
        "PUFAs protect C9/TDP-43 sensory/motor neurons) against Tian 2021 exposes a direct PUFA-ferroptosis "
        "tension alongside failed broad oral edaravone redox scavenging (ADORE PMID:43051186, p=0.49); "
        "(3) SIGMAR1/VAPB Structures & Non-Independent HEALEY Regimens D/E: Biallelic SIGMAR1 LoF causes "
        "ALS16/dHMN2 and VAPB p.P56S causes ALS8, barring inhibition for both. Tethering partner RMDN3 "
        "(PTPIP51) CRISPRi is lethal in human i3Neurons (phenotype -3.014, p=0.00296, Gene Score=-7.623), "
        "and GSK3B inhibition carries pLI=1.0 and 14 Open Targets safety liabilities. Antagonist co-crystals "
        "PDB 5HK1 (2.50 Å, PD144418, PMID:27042935) and PDB 6DJZ (PMID:30291362) capture antagonist geometry, "
        "whereas cryo-EM PDB 9QYM (4.32 Å) resolves stoichiometry only. Both clinical HEALEY comparators were "
        "null on primary progression: pridopidine Regimen D (NCT04615923, PMID:40067755; DRR=0.99, 95% CrI "
        "0.80-1.21, Pr<1=0.55; Wager CNS MPO 5.119; confirmatory PREVAiLS Phase 3 NCT07322003 pending as of "
        "Dec 2026) and trehalose Regimen E (NCT05136885, PMID:40409314; DRR=0.87, Pr<1=0.877), with shared "
        "platform placebos creating analytic correlation rho=0.089-0.352 across regimens."
    ),
    "portfolio_and_gate_consequence": (
        "Requires multi-donor human sALS motor-neuron concordance and batch-adjusted vector subtraction for "
        "PC-OxPL, plus human pharmacodynamic proof beyond PREVAiLS before reconsidering SIGMAR1/VAPB, leaving "
        "EALS-020 (endolysosomal clearance) and all 56 hypotheses in place."
    ),
    "primary_sources": (
        "PMID:42614391;PMID:34031600;PMID:40000803;PMID:42036719;PMID:41188870;PMID:42738830;"
        "PMID:42210413;PMID:27042935;PMID:30291362;PMID:40067755;PMID:41406304;PMID:40409314;"
        "PMID:43051186;PMID:42560467;NCT04615923;NCT07322003;NCT05136885;NCT05178810;GSE324010;GSE330130"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002",
}

UPD_2026_12_01_05: dict[str, str] = {
    "update_id": "UPD-2026-12-01-05",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "MODEL_REVISION",
    "affected_ids": "EALS-017;EALS-031;EALS-043;EALS-044;EALS-045",
    "decision_impact": (
        "Flags severe batch and biorepository confounding in published GLAST+ plasma EV studies, confirms 3/3 "
        "CSF chitinase replication across sex and albumin models, exposes TMT constant-sum closure physics, "
        "and establishes a 6-regime Modality-Scoped Pharmacodynamic Matrix."
    ),
    "headline": (
        "Antemortem GLAST+ EV & CSF-Neuron Confounding, TMT Constant-Sum Closure, NPTX2 Heterogeneity & 6-Regime Pharmacodynamic Matrix"
    ),
    "prior_state_or_assumption": (
        "Plasma GLAST+ astrocyte-derived extracellular vesicles (ADEVs), acute patient-CSF exposure in i3LMNs "
        "(GSE291052), and unadjusted CSF proteomics (including synaptic NPTX2 and TMT albumin correlations) "
        "were frequently treated as interchangeable antemortem CNS pharmacodynamic readouts alongside NfL/pNfH "
        "across diverse ALS therapeutic modalities."
    ),
    "new_evidence_or_revision": (
        "(1) Plasma GLAST+ EV Confounding & Ratio-Normalizer Collapse: Paired plasma GLAST+ EV RNA-seq "
        "(GSE346896/GSE346895; 60 samples, overall median 249,157 mRNA reads, no linked peer-reviewed PMID "
        "as of Dec 2026) is 100% batch-confounded: all 45 ALS samples sit in Study 1 while all 15 controls sit "
        "in Study 2 (n=9), Study 4 (n=1), and Study 5 (n=5 carrying autoimmune-registry sample prefixes "
        "REGSSC/REGRA; Fisher p=1.88e-14). Within controls alone, Study 5 vs. Study 2 yields 885 FDR<0.05 genes "
        "(27.53% nominal p<0.05; control PC1 permutation p=0.010; global PC1 vs. library depth r=-0.796) "
        "alongside endothelial PECAM1/VWF co-capture. In PMC13663675 (PMID:42722112), ADEV pTDP-43 ELISA "
        "controls are 100% whole-blood and 51.16% plasma biorepository-confounded (0 NEALS-only sensitivity "
        "reported), and direct ACSA-1 immunoprecipitation enriches neuronal NEFL 244.83x and SYP 44.73x over "
        "total EVs. The study also shows paradoxical ALSFRS-R beta=+3.19, and case-control collapse of the "
        "CD81 normalizer (OR=0.97 p=0.002 and OR=0.95 p=5e-5) flips raw plasma TDP-43 (OR=0.34, p=0.02) into "
        "elevated TDP-43/CD81 ratios (OR=3.37, p=0.0001); "
        "(2) Antemortem ALS CSF on i3LMNs (GSE291052, PMID:40250093): Individual donor CSF treatments were "
        "applied to a single host i3LMN line, and the 4 control samples come from Normal Pressure Hydrocephalus "
        "(NPH) patients with elevated HMOX1/HSPA1A stress markers rather than healthy volunteers. Comparing ALS "
        "CSF vs. NPH yields 0 batch-adjusted FDR<0.05 genes across all 28 donor-CSF samples (23 batch-adjusted / "
        "584 unadjusted Welch DEGs for ALS CSF vs. media alone; 0 unadjusted Welch for NPH vs. media at n=4 "
        "vs. 5; shared-media diagnostic correlation r=0.5265, 75.17% same-sign), and canonical Salmon "
        "quantification is blind to unannotated cryptic exons; "
        "(3) CSF BCSFB Physics, TMT Closure & NPTX2 Heterogeneity: Across Trautwig Emory TMT (n=51 ALS vs. 44 "
        "controls; excluding bovine serum albumin [BSA] contaminant ALB P02769), Trautwig multi-center DIA "
        "(n=58 vs. 54), and Dellar UK DIA (n=29 vs. 39; PMID:40375307, PMID:39548852), CHIT1 and CHI3L2 "
        "replicate at FDR<0.05 in 3/3 cohorts after sex, CSF albumin (P02768), and disjoint non-albumin BCSFB "
        "PC1 adjustment. However, Trautwig TMT is constant-sum normalized across all 95 channels (channel-sum "
        "CV=0.0000) with human albumin representing 20.11-40.67% (median 29.89%) of total reporter intensity, "
        "clamping r(CSF albumin, BCSFB PC1) to 0.0903 vs. 0.7899 (Trautwig DIA) and 0.8311 (Dellar DIA). "
        "Untargeted DIA fails NEFL/NEFH capture, and cross-sectional MS NPTX2 is heterogeneous after CSF "
        "albumin adjustment (Dellar beta=-0.2364, p=0.00747; Trautwig DIA beta=-0.1526, p=0.0758; Trautwig "
        "TMT beta=-0.1077, p=0.364; cf. Yasui 2026 TMTpro vs. Olink preprint PMID:42396333); "
        "(4) 6-Regime Modality-Scoped Pharmacodynamic Matrix: Empirical clinical pharmacodynamic behavior "
        "partitions into six distinct regimes: (i) monogenic SOD1 ASO success (tofersen VALOR PMID:36129998; "
        "CNS distribution PMID:42406382), (ii) provisional FUS ASO (ulefnersen EAP PMID:40414239, erratum "
        "PMID:40849137), and (iii) modifier ASO target engagement without NfL or clinical benefit (BIIB105 "
        "ALSpire NCT04494256). The remaining three regimes span (iv) non-NfL-collapse immune survival "
        "(MIROCALS IL-2 PMID:40354799), (v) CNS target engagement with paradoxical NfL rise and futility "
        "(fosigotifator PMID:43071379; DNL343 PMID:42771346), and (vi) unconfirmed OLE or post-hoc NfL claims "
        "(CNM-Au8 PMID:40067821; KETO-ALS PMID:42990966)."
    ),
    "portfolio_and_gate_consequence": (
        "Bars using unvalidated plasma GLAST+ EV ratios or constant-sum TMT albumin correlations as standalone "
        "CNS target-engagement surrogates, while reinforcing EALS-017 (CHIT1/CHI3L2/GPNMB), EALS-031 "
        "(MIROCALS pNfH stratification), and CSF markers EALS-043/044/045."
    ),
    "primary_sources": (
        "PMID:42722112;PMID:40250093;PMID:40375307;PMID:39548852;PMID:42396333;PMID:42918778;"
        "PMID:36129998;PMID:42406382;PMID:40354799;PMID:40414239;PMID:40849137;PMID:43071379;"
        "PMID:42771346;PMID:40067821;PMID:42990966;NCT04494256;GSE346896;GSE291052"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-031",
}

UPD_2026_12_01_06: dict[str, str] = {
    "update_id": "UPD-2026-12-01-06",
    "date_iso": "2026-12-01",
    "release_tag": "v2.4.0",
    "update_category": "CLINICAL_TRIAL",
    "affected_ids": "EALS-033;EALS-009;EALS-031;EALS-001;EALS-002;EALS-006;EALS-030;EALS-056",
    "decision_impact": (
        "Retires broad oral edaravone and HIV-repurposed HML-2 cART regimens while keeping EALS-033 (LINE-1 "
        "RT) exploratory, sharpens EALS-009 fosigotifator dose-CI interpretation, and confirms 0/26 portfolio "
        "trigger changes across 51 live-checked trials."
    ),
    "headline": (
        "Late-2026 Clinical Trial Review: Oral Edaravone (ADORE), HML-2 cART vs. EALS-033, Fosigotifator Regimen-Only Analysis & 51-Trial Refresh"
    ),
    "prior_state_or_assumption": (
        "Broad daily oral edaravone, HIV-repurposed HML-2 antiretroviral regimens, Fosigotifator's 240 mg "
        "versus 120 mg serum NfL arm contrast, and late-2026 metabolic/botanical/OLE readouts (KETO-ALS, "
        "Mecasin, DAZALS, CNM-Au8) required primary full-text and live ClinicalTrials.gov reconciliation "
        "against all 26 active portfolio triggers."
    ),
    "new_evidence_or_revision": (
        "(1) Oral Edaravone Class Review: Phase 3 ADORE (NCT05178810, Lancet Neurology Dec 2026, "
        "PMID:43051186; 313 randomized, 302 mITT [205 FNP122/FAB122 100 mg daily vs. 97 placebo], 247 Week-48 "
        "ALSFRS-R evaluable) failed its primary 48-week ALSFRS-R endpoint (LSM diff +0.78, 95% CI -1.44 to "
        "+3.00, p=0.49), triggering termination of ADOREXT (NCT05866926). Active-comparator schedule trial "
        "MT-1186-A02 (NCT04569084, Rothstein 2025 PMID:40474686, N=384, no placebo arm) confirmed once-daily "
        "105 mg does not outperform cyclic dosing (Wk-48 CAFS 187.2 vs. 184.2, p=0.777). Together, these RCTs "
        "falsify broad daily oral edaravone (distinct from the narrow MCI186-19 IV subgroup); "
        "(2) HML-2 cART Futility vs. EALS-033 (Censavudine): Phase 3 LIGHTHOUSE II (NCT05193994, N=419) "
        "terminated for unstratified Triumeq survival futility. Single-arm NIH 4-drug cART (NCT02437110, "
        "PMID:43104703; 34 started Period 2, 30 treated, 20 completed 24 weeks; 33.3% on-drug attrition [3 AE, "
        "3 protocol violation, 4 withdrawal], 0 deaths/SAEs) lowered peripheral HML-2 RNA by 30.7% (p=0.0001) "
        "with zero significant movement in serum NfL, GFAP, cytokines, or ALSFRS-R. That uncontrolled study "
        "reported exploratory 24-week reductions in serum NDE HML-2 RNA (p=0.02) and NDE TDP-43 (p=0.03) "
        "amidst poor unbound CNS penetration of tenofovir alafenamide (TAF) and darunavir/ritonavir. Although "
        "lamivudine, abacavir, and TAF carry weaker or CNS-limited NRTI activity against LINE-1 RT, neither "
        "trial tested biomarker-enriched, potent CNS LINE-1 ORF2p blockade; EALS-033 (Censavudine/TPN-101; "
        "NCT04993755 N=42 completed with unposted results as of Dec 2026) remains exploratory; "
        "(3) Fosigotifator Peer-Reviewed Regimen-Only & Shared-Placebo Analysis: Full JAMA Network Open "
        "publication of HEALEY Regimen F (NCT05740813, PMID:43071379, PMC13794046; N=310 randomized: 155 at "
        "120 mg, 79 randomized / 78 primary-analyzed at 240 mg, 76 regimen-only placebo, 126 shared placebo) "
        "confirms primary futility at 120 mg (DRR=1.06; survival DRR 1.29 [95% CrI 0.54-1.96]) and 240 mg "
        "(DRR=0.96; nominal unadjusted 240 mg upper-limb HHD +12.3%, p=0.0144, null ALSFRS-R/SVC) despite "
        "CSF FGF21 reduction (-6.8 +/- 28.6 and -8.3 +/- 15.9 vs. +0.6 +/- 11.1 pg/mL; GDF15 unchanged). Live "
        "ClinicalTrials.gov shared-placebo serum NfL shifted positively in both arms with overlapping 95% CIs "
        "(120 mg ratio 1.092 [1.011-1.179], p=0.0253 [regimen-only +11.29%, p=0.01] vs. smaller n=78 240 mg "
        "ratio 1.073 [0.978-1.175], p=0.1364), refuting an inverted dose-response claim. Regimens F and G "
        "(DNL343 NCT05842941, PMID:42771346: peer-reviewed DRR=1.04 [95% CrI 0.83-1.32] / CT.gov DRR=1.05 "
        "[0.84-1.31], regimen-only NfL p=0.15) share 126/139 (90.6%) placebo participants (analytic correlation "
        "rho=0.5349 at 120 mg, 0.4471 at 240 mg); "
        "(4) Late-2026 Trial Readouts & 51-Trial Refresh (as of Dec 2026): KETO-ALS (NCT04820478, PMID:42990966, "
        "PMC13734945, N=81; n=34 vs. 37 evaluable slopes) was null on unadjusted NfL slope (p=0.094), per-protocol "
        "(n=59, p=0.058), and mixed-effects (p=0.30). Faster unadjusted ALSFRS-R decline in the D-BHB "
        "ketone-ester arm (-1.4 vs. -0.8 points/month, p=0.020; adjusted p=0.30) opposes its explicitly "
        "post-hoc one-sided "
        "4-covariate NfL regression (p=0.014). Mecasin (PMID:43091108, PMC13804616; 2-arm N=50 botanical extract, "
        "72.0% attrition [14/50 completers], LOCF) was null on K-ALSFRS-R (one-sided p=0.4146); nominal "
        "secondary respiratory shifts (FEV1/FVC +7.69 percentage points ANCOVA p=0.0036, ETCO2 -3.92 mmHg "
        "p=0.0076, orthopnea p=0.0212) carry an obstructive vs. restrictive ALS spirometry caveat atop 72% "
        "attrition. DAZALS (NCT05407324, N=279, active, not recruiting as of Dec 2026; 2-year OLE HR 0.13 "
        "reflects non-crossover selection bias) and FUSION (NCT04768972, N=89, active, not recruiting as of "
        "Dec 2026) remain unposted as of Dec 2026. CNM-Au8 (HEALEY DRR=0.98 [0.797-1.188], PMID:40067821; "
        "Oct 2026 accelerated-approval NDA), CONQUR (QRL-201), PARAGON (PrimeC), and DNAJC7 have no registered "
        "confirmatory Phase 3 ALS trials on ClinicalTrials.gov as of Dec 2026. Across 51 live-verified trials "
        "(including 6 newly surfaced 2026 studies: ALT001 NCT07833618, ACALS acamprosate NCT07204977, ranolazine "
        "NCT06527222, AMT-162 SOD1 gene therapy NCT06100276, focused ultrasound IVIG NCT07193953, and "
        "orelabrutinib NCT07875972), 0/26 portfolio tier or decision triggers flipped."
    ),
    "portfolio_and_gate_consequence": (
        "Updates EALS-009 (#43/56 Excluded) and EALS-033 (#20/56 Keep · Exploratory) portfolio anchors with "
        "full peer-reviewed Fosigotifator and LIGHTHOUSE II / NCT02437110 context while leaving all 6 Tier 2 "
        "leads and EALS-056 (#24/56) in place."
    ),
    "primary_sources": (
        "PMID:43051186;PMID:40474686;PMID:43104703;PMID:43071379;PMID:42771346;PMID:42990966;"
        "PMID:43091108;PMID:40067821;PMID:37396808;NCT05178810;NCT05866926;NCT04569084;"
        "NCT05193994;NCT02437110;NCT04993755;NCT05740813;NCT05842941;NCT04820478;NCT05407324;"
        "NCT04768972;NCT07833618;NCT07204977;NCT06527222;NCT06100276;NCT07193953;NCT07875972"
    ),
    "verification_anchor": "RUN-P4-010;RUN-P4-001;RUN-P4-002;FLAGSHIP-EALS-031;FLAGSHIP-EALS-002",
}

V24_LIVING_UPDATES: list[dict[str, str]] = [
    UPD_2026_12_01_01,
    UPD_2026_12_01_02,
    UPD_2026_12_01_03,
    UPD_2026_12_01_04,
    UPD_2026_12_01_05,
    UPD_2026_12_01_06,
]
