"""ExploreALS v2.16.0 atomic Living Research Log entries (UPD-2026-12-19-01..07)."""
from __future__ import annotations

V2160_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-19-01",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-024;EALS-018;EALS-047;EALS-010;EALS-001;EALS-002;EALS-006;EALS-030",
        "decision_impact": (
            "Parks EALS-018 (C1q) from Tier 3 to Tier 4 alongside EALS-047 after peer-reviewed MERIDIAN "
            "completes 3/3 systemic complement failures (keeping Unproven status), logs UNITE-ALS safety "
            "termination, DAZALS attrition, ASTRALS futility, and syncs 11 net-new plus 4 shifted CT.gov trials."
        ),
        "headline": "Dec 2026 Clinical Catalysts: MERIDIAN, UNITE-ALS Halt & C1q Tier 4 Parking",
        "prior_state_or_assumption": (
            "EALS-018 (C1q) sat in Tier 3 while MERIDIAN pegcetacoplan awaited peer-reviewed publication "
            "and late-2026 EU CTIS and ClinicalTrials.gov catalyst updates remained unsynced."
        ),
        "new_evidence_or_revision": (
            "(1) Systemic Complement Sweep & C1q Tier 4 Symmetry: Peer-reviewed MERIDIAN Phase 2 C3 "
            "results (Maragakis Dec 2026, PMID:43183117; NCT04579666, N=249: 169 pegcetacoplan vs 80 "
            "placebo) confirm CAFS futility, completing 3/3 systemic complement ALS trial failures "
            "alongside ravulizumab and zilucoplan and permanently reinforcing EALS-024 exclusion. "
            "Accordingly, EALS-018 (C1q) is parked symmetrically from Tier 3 to Tier 4 beside EALS-047 "
            "(PMX 205), strictly preserving Unproven status and historical archive tables unchanged. "
            "(2) Safety Halts, Futility Benchmarks & Registry Sync: EU CTIS 2025-522580-15-00 "
            "(UNITE-ALS, usnoflast) moved from a Nov 6 temporary halt (75 continuing) to Nov 30 "
            "safety early termination across 9/9 Member States on liver toxicity, disqualifying the "
            "sulfonylurea scaffold while leaving non-sulfonylurea CNS NLRP3 unproven off-portfolio. "
            "DAZALS glucocorticoid receptor open-label attrition (54.7% TEAE discontinuation; NR3C1 "
            "off-portfolio) and negative ASTRALS Phase 2 TREM2 agonist VHB937 (Feuerbach PMID:43076885) "
            "add safety and CNS IgG bounds. KA-2301 PMDA filing does not reinstate EALS-010; MAGNET "
            "confirms lithium fails to rescue UNC13A risk; DEVOTE extension NCT04729907 (N=115) and "
            "salanersen NCT07444476 calibrate IT steric ASOs on EALS-001/002/006; CNM-Au8 dates "
            "(NCT04414345, NCT05299658) sync beside EALS-030 alongside NCT07290062, NCT07987694, "
            "NCT07989228, NCT07118319, NCT07017946, NCT04654689, and NCT07268833."
        ),
        "portfolio_and_gate_consequence": (
            "Parks EALS-018 to Tier 4 Parked Watchlist beside EALS-047 (historical archive tables unchanged), "
            "reconfirms EALS-024 and EALS-010 exclusions, syncs EALS-001/002/006/018/030/047 cards, and updates "
            "clinical_trials_ledger.csv (306 CT.gov plus 26 international = 332 total studies)."
        ),
        "primary_sources": (
            "PMID:43183117;PMID:43076885;NCT04579666;NCT04729907;NCT07444476;NCT04414345;NCT05299658;"
            "NCT07290062;NCT07987694;NCT07989228;NCT07118319;NCT07017946;NCT04654689;NCT07268833"
        ),
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-02",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-031",
        "decision_impact": (
            "Logs Dec 2026 ALS immune and Treg profiling studies alongside Abeta/TDP-43 co-pathology "
            "stratification context on EALS-031 (Low-Dose Aldesleukin), keeping Tier 2 status and the "
            "pre-Phase-3 CLSI EP09c pNfH bridging hurdle unchanged."
        ),
        "headline": "Low-Dose IL-2 Immune Re-Audit: RAP-ALS, Treg Profiling & Co-Pathology",
        "prior_state_or_assumption": (
            "EALS-031 focused on MIROCALS Phase 2b pNfH stratification without integrating late-2026 "
            "RAP-ALS secondary immune analyses, CyTOF Treg profiling, or Abeta co-pathology watches."
        ),
        "new_evidence_or_revision": (
            "(1) RAP-ALS Secondary & Peripheral Treg/HLA-DR Profiling: Secondary immune analyses from "
            "RAP-ALS (following Mandrioli et al. PMID:37591957), peripheral Treg/HLA-DR immunophenotyping, "
            "and a CyTOF plus single-cell RNA-seq preprint (DOI:10.1101/2025.08.26.672381 [preprint]) "
            "document heterogeneous peripheral adaptive immune activation in ALS without substituting "
            "for randomized survival confirmation beyond MIROCALS. "
            "(2) Abeta Co-Pathology, Neuronal Senescence & Large-Cohort NfL Context: Kasper et al. "
            "2026 (PMID:42112660) highlights Alzheimer Abeta co-pathology as a confounder in older "
            "sporadic ALS cohorts, while Doyle et al. 2026 (DOI:10.64898/2026.08.28.747944 [preprint]) "
            "maps region-specific TDP-43-independent neuronal senescence signatures by spatial proteomics. "
            "The 6,000-participant Neurofilament Light Chain observational study (NCT06201650) expands "
            "longitudinal neurofilament reference infrastructure without resolving BioVendor ELISA versus "
            "Simoa/Ella pNfH cutpoint transfer for low-dose IL-2."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-031 in Tier 2 Validation Gate (0 tier or verdict change), syncs its "
            "monograph and dossier anchor, links NCT06201650, and retains the mandatory CLSI EP09c "
            "CSF pNfH bridging gate."
        ),
        "primary_sources": "PMID:37591957;PMID:42112660;NCT06201650",
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-03",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Holds P2RX7 (JNJ-54175446, NCT07990970) and RILP off-portfolio on symmetric human ALS "
            "genetics and spinal cord pathology nulls (0 tier changes), logging both as external watches."
        ),
        "headline": "P2RX7 (JNJ-54175446) & RILP Held Off-Portfolio Under Symmetric Gate",
        "prior_state_or_assumption": (
            "Newly registered Phase 1 ALS P2RX7 inhibitor trial NCT07990970 and late-2026 lysosomal "
            "adaptor RILP preclinical signals had not been tested under uniform human ALS criteria."
        ),
        "new_evidence_or_revision": (
            "(1) P2RX7 (JNJ-54175446) Clinical Watch & Human Genetics/CNS Null: Phase 1 ALS trial "
            "NCT07990970 (N=66, not yet recruiting; following MDD study NCT04116606, status unknown) "
            "evaluates CNS-penetrant P2RX7 antagonist JNJ-54175446. However, human ALS genetics are "
            "null across Hop 2026 exomes (P=0.8447, PMID:41917433), van Rheenen 2021 GWAS (minP=0.0028, "
            "PMID:34873335), and Wingo 2025 brain PWAS (absent), while glial-adjusted NYGC lumbar spinal "
            "cord RNA-seq is flat (beta=+0.0664, p=0.5468; oligodendrocyte-adjusted p=0.2975; gnomAD v4.1.1 "
            "LOEUF=1.0703, DepMap -0.1123), failing human ALS genetic and spinal pathology admission criteria. "
            "(2) RILP Preclinical Signal Held Off-Portfolio: Lysosomal transport adaptor RILP lacks "
            "human ALS exome or brain PWAS support (van Rheenen minP=7.40e-4) and rises rather than "
            "falls in glial-adjusted NYGC lumbar cord bulk RNA (beta=+0.1445, p=0.0246; DepMap -0.1907), "
            "failing human ALS genetic and spinal pathology admission criteria despite preclinical trafficking biology."
        ),
        "portfolio_and_gate_consequence": (
            "Holds both P2RX7 and RILP off-portfolio (log-only external watch), locks NCT07990970 and "
            "NCT04116606 in clinical_trials_ledger.csv, and records gnomAD v4.1.1 constraint benchmarks "
            "in RUN-P4-045."
        ),
        "primary_sources": "PMID:41917433;PMID:34873335;NCT07990970;NCT04116606",
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-04",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-062",
        "decision_impact": (
            "Admits single-gene TMEM175 (EALS-062) into Tier 3 Exploratory Discovery (61 to 62 "
            "hypotheses; Unproven) with mandatory chr4p16.3 DGKQ fine-mapping and Hu 2022 LyPAP "
            "lysosomal pH-window safety hurdles, staging Tier-A PDB 7UNL/7UNM and AF-Q9BSA9-F1."
        ),
        "headline": "TMEM175 (EALS-062) Admitted to Tier 3 With chr4p16.3 DGKQ & LyPAP Gates",
        "prior_state_or_assumption": (
            "Lysosomal ion channel TMEM175 at chr4p16.3 was absent from ExploreALS pending multi-gene "
            "locus deconvolution against DGKQ, GAK, IDUA, and CPLX1 and lysosomal pH safety review."
        ),
        "new_evidence_or_revision": (
            "(1) Convergent Brain PWAS, Cryo-EM & TDP-43 Exon-Skip Signals: Wingo 2025 brain PWAS/SMR "
            "(PMID:40921788) calls stringent ALS causality uniquely for TMEM175 across chr4p16.3 "
            "(Z=-4.2759, FDR=0.00590, SMR beta=-0.1309 p=0.00261, HEIDI p=0.459; PMR-Egger P=1.47e-7), "
            "paired with channel discovery (Cang 2015 PMID:26317472), Parkinson's lysosomal deficiency "
            "(Jinn 2017 PMID:28193887), p.M393T proton-leak LoF (Hu 2022 PMID:35750034), human cryo-EM "
            "PDB 7UNL/7UNM (ILE271 constricting 10.65 to 9.76 A; Oh 2022 PMID:35608336; AF-Q9BSA9-F1 "
            "Met393 pLDDT 95.19), and 1 physical Brown 2022 TDP-43 exon-skipping junction "
            "chr4:932540-951207(+) splicing Exon 1 to Exon 5 (skipping Exons 2-4, 321 nt / canonical "
            "Exon-2 ATG; dPSI=+0.1435/+0.1743; RNA-seq -0.1522 p=0.0184; Ribo-seq null +0.3802, "
            "PMID:35197628). "
            "(2) Mandatory chr4p16.3 DGKQ Fine-Mapping & Ubiquitous LyPAP Hurdles: TMEM175 carries 0 "
            "multi-ancestry MESuSiE fine-mapped brain cis-pQTLs (Tables S3/S23) vs DGKQ (PIP=0.9999) and "
            "CPLX1 (PIP=0.9986); GENCODE v46 intervening gaps are 13 bp (GAK) and 230 bp (DGKQ; "
            "258-bp/105-bp Ensembl UTR overlaps); 5-ND coloc (DOI:10.1186/s12920-026-02535-y) maps ALS+PD "
            "to cerebellar DGKQ eQTL (PP=0.944); ALS GWAS alone (1.26e-7, PMID:34873335) is sub-genome-wide; "
            "glial-adjusted NYGC lumbar RNA-seq (p=0.1190), Visium (p=0.0717), and Guise proteomics are "
            "null; and Hu 2022 Cell (PMID:35750034) defines ubiquitous LyPAP H+-leak alkalinization risk "
            "(>=30 TPM in 6/10 GTEx v10 critical organs)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds EALS-062 (TMEM175) to living_evidence_candidates.csv (Tier 3 Exploratory Discovery, "
            "4 hurdles; 62 total hypotheses, historical archive tables unchanged) and stages Tier-A DS_PDB_TMEM175_LYPAP."
        ),
        "primary_sources": (
            "PMID:40921788;PMID:28193887;PMID:26317472;PMID:35608336;PMID:35197628;PMID:34873335;"
            "PMID:35750034"
        ),
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-05",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-019;EALS-053;EALS-058",
        "decision_impact": (
            "Stages Dec 2026 RCSB PDB structures 23QZ (STING agonist), 32SR (NLRP3), and 47NH (JAK1) "
            "and tightens cGAS-STING-TBK1-TIA1 polarity and safety guardrails across EALS-019, EALS-053, "
            "and EALS-058 (0 tier changes)."
        ),
        "headline": "Dec 2026 3D Structures (23QZ, 32SR, 47NH) & cGAS-TBK1-TIA1 Firewall",
        "prior_state_or_assumption": (
            "Dec 2026 RCSB PDB releases for STING1 (23QZ), NLRP3 (32SR), and JAK1 (47NH) plus new "
            "TIA1-cGAS and ER-phagy studies had not been integrated into EALS-053/058/019 bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Dec 2026 Cryo-EM/Crystal Polarity & Medchem Audit: Re-verifying PDB 23QZ "
            "(STING1+cGAMP+C92, Banerjee 2026 PMID:42336656) confirms C92 blocks the STING proton "
            "channel while acting as a STING agonist, making it opposite in polarity to EALS-053 "
            "(CGAS) inhibition while tightening the autophagy boundary on EALS-058 (TBK1). PDB 32SR "
            "captures a Roche pyridazino-indole NLRP3 series discontinued for hERG liability (holding "
            "NLRP3 off-portfolio alongside usnoflast DILI). PDB 47NH (1.90 A human JAK1 JH1 plus "
            "Zemprocitinib; vs 6N7A RMSD 0.806 A, Wager MPO 5.411, TPSA 92.67 A^2, 0 ALS trials) "
            "anchors a bounded structural comparator for EALS-019 under whole-blood selectivity bounds. "
            "(2) TIA1 Translational Derepression vs Protective ER-Phagy: Zhao 2026 (PMID:43199567) "
            "shows ALS TIA1 p.P362L derepresses cGAS 3'-UTR translation (holding global TIA1 "
            "inhibition off-portfolio while highlighting RNA-to-protein decoupling on EALS-053), balanced "
            "against PFN1-regulated protective cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009 [preprint]) and "
            "UBQLN2 mtDNA mitophagy (DOI:10.64898/2026.12.11.773339 [preprint]) on EALS-053 and EALS-058."
        ),
        "portfolio_and_gate_consequence": (
            "Stages Tier-A DS_PDB_DEC2026_IMMUNE (70 total datasets), syncs EALS-019, EALS-053, and "
            "EALS-058 cards, holds TIA1, STING1, and NLRP3 off-portfolio, and locks PMID:42336656 and "
            "PMID:43199567."
        ),
        "primary_sources": "PMID:42336656;PMID:43199567",
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-06",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": (
            "EALS-001;EALS-002;EALS-006;EALS-014;EALS-020;EALS-022;EALS-033;EALS-035;EALS-036;"
            "EALS-037;EALS-038;EALS-039;EALS-040;EALS-041;EALS-042;EALS-055;EALS-057;EALS-059;"
            "EALS-060;EALS-061"
        ),
        "decision_impact": (
            "Integrates van Zuiden Nature 2026 20-RBP co-sequestration, PI(3,5)P2-ClC-7 GoF vacuolation "
            "mechanics on EALS-020, WRC partner NCKAP1 on EALS-055, and off-portfolio safety/reanalysis "
            "firewalls across 20 portfolio loci (0 tier changes)."
        ),
        "headline": "TDP-43 20-RBP Sequestration, ClC-7 GoF Flip-Side & Splicing Firewalls",
        "prior_state_or_assumption": (
            "ExploreALS splicing targets lacked the finalized Nature 2026 20-RBP condensate map, "
            "PI(3,5)P2-ClC-7 structural inhibition bounds on EALS-020, and late-2026 partner triage."
        ),
        "new_evidence_or_revision": (
            "(1) Cytoplasmic TDP-43 20-RBP Co-Sequestration & Secondary Reanalysis Firewall: van Zuiden "
            "Nature 2026 (PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873 [preprint]; "
            "final Nature tables paywalled) identifies CELF1 among 20 co-sequestered RBPs (alphabetical "
            "list, paralog context for EALS-037), including SRSF1/2/4/5/6, CPSF7, and mature-MN PTBP2 "
            "(with HNRNPA1, HNRNPA2B1, and PTBP1 absent from the 20-RBP preprint list) across "
            "EALS-001/002/006/022 and splicing loci EALS-035 to EALS-042 and EALS-059 to EALS-061. "
            "Research Square rs-11909606 (DOI:10.21203/rs.3.rs-11909606/v1 [preprint], n=15) is a secondary "
            "reanalysis of Liu+Ruf with zero net-new donors; Kanagawa 2026 (PMID:43166555) WRC partner "
            "NCKAP1 routes as an obligate companion to EALS-055 (CYFIP2); and Corti Brain 2026 "
            "(PMID:43150867) is classified strictly as a narrative review on EALS-057. "
            "(2) PI(3,5)P2-ClC-7 GoF Flip-Side & Off-Portfolio Safety Holds: Hilton 2026 "
            "(PMID:43161380) shows PI(3,5)P2 tonically inhibits lysosomal ClC-7, linking chronic "
            "PIKfyve inhibition (EALS-020) to human dominant CLCN7 GoF p.Tyr715Cys HOD vacuolation "
            "(Nicoli 2019 PMID:31155284). Frontiers PFN1-SUN1 (DOI:10.3389/fcell.2026.2017258) stays "
            "scoped to HEK293/mouse on EALS-014; C9orf72-SMCR8 RAB5 GAP restraining RAB27A microglial sEVs "
            "(DOI:10.64898/2026.12.08.771807 [preprint]; canonical GAP in Su 2020 PMID:32848248) plus "
            "Cas12a (PMID:43190383) and dCas9-Dnmt3a (DOI:10.64898/2026.12.11.773356 [preprint]) sync "
            "on EALS-033 while holding TGFB2, TGFBR3, MOBP, CCT6A, KIF5A, and ZNHIT3 off-portfolio."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001/002/006/014/020/022/033/037/055/057 cards and 10 splicing context matrices "
            "(0 tier changes; historical archive tables unchanged) and locks cited PMIDs and DOIs in RUN-P4-045."
        ),
        "primary_sources": (
            "PMID:43199574;PMID:43166555;PMID:43150867;PMID:43161380;PMID:31155284;PMID:32848248;"
            "PMID:43190383"
        ),
        "verification_anchor": "RUN-P4-045",
    },
    {
        "update_id": "UPD-2026-12-19-07",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-005;EALS-017;EALS-033;EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Reconciles NPTX2 strictly as a non-therapeutic biomarker watch on EALS-005, quarantines "
            "Research Square rs-11874900 on opposite-sign CHI3L1 failure, and adds WRAP preclinical-AD "
            "HDGFL2 and Tear NULISA firewalls across EALS-017/033/043/044/045 (0 tier changes)."
        ),
        "headline": "Cross-Biofluid Biomarker Firewall: NPTX2, Tear NULISA & WRAP HDGFL2",
        "prior_state_or_assumption": (
            "Late-2026 synaptic NPTX2 reports, AAIC 2026 CSF HDGFL2 abstracts, paywalled Tear NULISA "
            "biomarkers, and a conflicting CSF reanalysis preprint lacked unified assay firewalls."
        ),
        "new_evidence_or_revision": (
            "(1) NPTX2 Non-Therapeutic Reconciliation & Pre-Diagnostic Plasma Null: Across staged CSF "
            "proteomics, NPTX2 is reduced in Trautwig DIA (ALS -0.3332, p=4.60e-4; C9 -0.4915) and "
            "Dellar 2024/2025 (-0.4599/-0.2566), yet prognostic utility remains unproven (Essen n=41/11 "
            "MDE80=0.97 SD; within-ALS ALSFRS-R slope correlation MDE80 |r|=0.4179; Pan 2026 UKB ST7 "
            "pre-diagnostic plasma null p=0.1890, FDR=1.00, PMID:42698373; AAIC 2026 conference abstracts "
            "only: CSF ALLFTD PMID:43183387 and blood-based BIOMIND PMID:43203776). NPTX2 stays strictly "
            "a non-therapeutic biomarker watch alongside EALS-005 and NCT01925196, paired with KIF5A "
            "hyperexcitability specificity (DOI:10.1101/2025.10.31.685813 [preprint]) and Spence 2026 "
            "TDP-43 PNA aptamer biofluid watch (DOI:10.64898/2026.12.07.26355857 [preprint]). "
            "(2) WRAP HDGFL2 LATE/AD Firewall, Tear NULISA & rs-11874900 Quarantine: Research Square "
            "rs-11874900 (DOI:10.21203/rs.3.rs-11874900/v1 [preprint]) is quarantined on opposite-sign "
            "non-replication and CHI3L1 canonical positive-control failure; Tear NULISA (PMID:43166386, "
            "paywalled) is gated behind an ocular-surface/bulbar reverse-causation firewall across "
            "EALS-017/043/044/045 (with unique DIA-NN protein group Q8N608 verified on EALS-044 DPP10); "
            "and WRAP AAIC 2026 conference abstract PMID:43184217 (29.0% preclinical-AD CSF HDGFL2) "
            "enforces a LATE/AD TDP-43 co-pathology specificity firewall on EALS-033."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-005, EALS-017, EALS-033, EALS-043, EALS-044, and EALS-045 cards (0 tier changes; "
            "historical archive tables unchanged), links NCT01925196, and locks PMID:43166386 plus 3 AAIC "
            "conference abstracts (tagged Conference Abstract Supplement) in RUN-P4-045."
        ),
        "primary_sources": "PMID:42698373;PMID:43183387;PMID:43203776;PMID:43166386;PMID:43184217;NCT01925196",
        "verification_anchor": "RUN-P4-045",
    },
]
