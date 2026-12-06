"""ExploreALS v2.7.0 Living Research Log entries (UPD-2026-12-05-01 through UPD-2026-12-05-10).

Each entry adheres strictly to Option C atomicity: 1..14-word headline, 1..50-word decision_impact,
<=260-word new_evidence_or_revision, at most 2 sub-points (1)-(2), zero em-dashes, and 100% locked
primary citations verified against raw Phase 12 outputs.
"""
from __future__ import annotations

V27_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-05-10",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE;EALS-002;EALS-031",
        "decision_impact": (
            "Expanded the ClinicalTrials.gov ledger from 208 to 226 enrolled or active ALS trials alongside 4 "
            "net-new regional interventional trials and documented dual STMN2 ASO clinical crowding; 0 verdict changes."
        ),
        "headline": "Clinical Trials Ledger Expanded to 226 Trials; Dual STMN2 ASO Crowding",
        "prior_state_or_assumption": (
            "The 208-trial clinical ledger had not reconciled OpenTargets ALS drug-to-trial mappings, 9 "
            "international trial registries via automated literature sweeps, or Biogen BIIB147 target identity."
        ),
        "new_evidence_or_revision": (
            "(1) Expanded 226-Trial Registry & Active Modality Rivals: Added 18 enrolled or active ClinicalTrials.gov "
            "ALS trials (208 to 226 verified NCTs; excluding 4 zero-enrollment withdrawn/unavailable OpenTargets stubs "
            "and holding 3 overdue Not Yet Recruiting studies [debamestrocel ENDURANCE Phase 3b, tideglusib, and "
            "nerve growth factor] pending enrollment verification). Biogen disclosures and SEC filings (not the CT.gov "
            "record text) confirm Biogen/Ionis BIIB147 (NCT07855211, N=69, recruiting as of Dec 2026, 12-20 wk MAD + OLE) "
            "is an intrathecal STMN2 ASO creating dual-ASO crowding on EALS-002 alongside QRL-201 (NCT05633459), joined "
            "by pan-TDP-43 VectorY intra-cisterna magna (ICM) AAV5 intrabody VTx-002 (NCT07287397, N=36), INS1202 IT "
            "AAV9-shRNA SOD1 (NCT07290062, N=23, sALS and SOD1-ALS), LTX-002 IT SPTLC1 ASO (NCT07660614, N=56), and "
            "ALN-SOD C16-siRNA (NCT06351592, N=54); preprints ACE-339 (DOI:10.64898/2026.11.14.766688) and circT3 "
            "(DOI:10.64898/2026.06.01.729436) stay preclinical watches. "
            "(2) OpenTargets Review & 9-Registry Sweep: Reviewing all 61 OpenTargets ALS (MONDO_0004976) drugs caught "
            "3 unrelated code collisions (e.g., tamuzimod to VTx-002; alendronate to ALN-SOD) and added debamestrocel "
            "Phase 3 failure (NCT03280056, N=196, FDA Refusal-to-File / 17-1 Advisory Committee / BLA withdrawal; "
            "PMID:38593477), sotuletinib termination (NCT04066244, N=28, 5/28 serious adverse events), DSMB-terminated "
            "corticotropin (NCT03068754, N=143), MGH digoxin (NCT07047209, N=41), tegoprubart (NCT04322149, "
            "PMID:39480764), IC14 (NCT03487263, PMID:34678870; PMID:36533976), IPL-344 (NCT03652805/NCT03755167, "
            "PMID:40105198), and DNL343 Ph1b (NCT05006352). Nine-registry sweeping classified 13/13 net-new ALS IDs: "
            "DRKS00030948 rituximab (N=52, PMID:42902402) cross-registers EUCT:2022-502743-35-00, plus 4 net-new "
            "interventional trials (ChiCTR2400091754 SVF cell therapy PMID:41987881, ACTRN12621000514808 NUN-004, "
            "ChiCTR2100044085 Huoling Shengji granule PMID:37228252, ChiCTR2200060149 primidone PMID:38086800)."
        ),
        "portfolio_and_gate_consequence": (
            "Expands clinical_trials_ledger.csv to 226 verified NCTs, surfaces dual STMN2 ASO clinical crowding on "
            "EALS-002 (#2/57), and keeps post-15 Dec 2026 conference/CTIS readouts decoupled for a future update."
        ),
        "primary_sources": (
            "NCT07855211;NCT05633459;NCT07287397;NCT07290062;NCT07660614;NCT06351592;NCT03280056;NCT04066244;"
            "NCT03068754;NCT07047209;NCT04322149;PMID:39480764;PMID:42902402;PMID:41987881;PMID:37228252;PMID:38086800"
        ),
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-09",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-052",
        "decision_impact": (
            "Symmetric five-gene expansion review returned 0/5 unconditional additions, holding the portfolio at 57 "
            "hypotheses while designating SPTLC1 and TMEM175 as top off-portfolio non-splicing watches."
        ),
        "headline": "Symmetric Five-Gene Screen Holds Portfolio at 57; SPTLC1 and TMEM175 Watches",
        "prior_state_or_assumption": (
            "Newly surfaced 2025-2026 ALS mechanisms (TMEM175, SPTLC1, SETD5, OTUB2, NECAB2) and net-new priority "
            "papers had not been evaluated under symmetric population-genetics, stoichiometry, and safety-rubric criteria."
        ),
        "new_evidence_or_revision": (
            "(1) Five-Gene Symmetric Triage & Top Watches: Across 5 primary candidates plus negative benchmark PAICS "
            "(PMID:41810938) and 20 non-portfolio proteomics watches, 0/5 cleared unconditional portfolio promotion (all "
            "5 stay unproven, 0 dropped). SPTLC1 carries definitive Mendelian Exon-2 gain-of-function ALS genetics "
            "(PMID:34059824), heterozygous tolerance (gnomAD v4.1 pLI=0.0, LOEUF=1.00), and active Phase 1/2 IT ASO "
            "LTX-002 (NCT07660614, opposite polarity to EALS-052 L-serine), yet stays an off-portfolio watch due to "
            "complete-ablation lethality (DepMap median -0.7343) and sporadic spinal stoichiometry (cervical/lumbar "
            "log2FC: SPTLC1 rises +0.147/+0.163 while partner SPTLC2 drops -0.256/-0.302 and brake ORMDL1 rises "
            "+0.237/+0.284). TMEM175 shows concordant ALS and Parkinson's disease bi-directional coding alleles "
            "(protective p.Q65P rs34884217 tagged by rs873786 p=1.26e-7 vs. risk p.M393T rs34311866 p=5.84e-7, "
            "r2=0.0022; PMID:31701892; PMID:38155330) plus Exons 2-4 pore skipping (aa 1-96; agonists TUG-891/DCY1040 "
            "bind outside Exons 2-4, PMID:40865534; PMID:35608336; PMID:36279431; PMID:37390818; PMID:39116214), yet "
            "stays off-portfolio pending genome-wide p<5e-8 replication, chr4p16.3 pleiotropy checks, and sporadic "
            "spinal protein measurement. "
            "(2) Additional Monitors & Recent Literature: SETD5, OTUB2, and NECAB2 remain monitors (with joint >=20-read "
            "gating filtering 23.1% of naive iMN-selective cryptic hits, leaving 10 pure iMN-enriched genes of which 6/10 "
            "invert in astrocyte co-culture). Archived CHCHD10 R15L (PMID:41911331), PIK3R1 (PMID:43076871), neuronal "
            "cell-cycle trajectories (PMID:43021436), adult neurologic gene screening (PMID:43038492), innate immune "
            "subtypes (PMID:42296226), and FTLD CSF proteomics preprint (DOI:10.64898/2026.09.29.755483)."
        ),
        "portfolio_and_gate_consequence": (
            "Holds the active portfolio strictly at 57 hypotheses, logs SPTLC1 and TMEM175 as top non-splicing watches "
            "with explicit promotion gates, and prevents modality bloat."
        ),
        "primary_sources": (
            "PMID:34059824;NCT07660614;PMID:40865534;PMID:35608336;PMID:36279431;PMID:37390818;PMID:39116214;"
            "PMID:31701892;PMID:38155330;PMID:41810938;PMID:41911331;PMID:43076871;PMID:43021436;PMID:43038492;PMID:42296226"
        ),
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-08",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-019;EALS-033;EALS-053;PORTFOLIO_WIDE",
        "decision_impact": (
            "Adds a protective TBK1-IFN-beta-PSMB8 clearance caution across EALS-053 CGAS and EALS-019 JAK1/TYK2, "
            "logs null C9orf72 R-loop contrasts on EALS-033, and registers 2 CC BY 4.0 datasets; 0 tier changes."
        ),
        "headline": "Protective Neuroimmune Clearance Trade-Off, C9orf72 R-Loops, and Upstream TDP-43 Mechanisms",
        "prior_state_or_assumption": (
            "Innate immune inhibition hypotheses (cGAS, JAK1/TYK2, BTK, OTUB2) and C9orf72 R-loop tracks lacked "
            "symmetric protective-clearance counter-checks, Konig CRISPRi cross-checks, and RNase H-controlled DRIP-seq reviews."
        ),
        "new_evidence_or_revision": (
            "(1) Protective TBK1-IFN-beta-PSMB8 Clearance Trade-Off & Benchmarks: Sakai et al. 2026 (EMBO Rep, "
            "PMID:42834122) demonstrated that neuronal TBK1-STING-IRF3-IFN-beta-IFNAR/JAK (tofacitinib-sensitive) "
            "signaling drives PSMB8 immunoproteasome clearance of monomeric TDP-43 (siSting abolishes clearance; cGAS "
            "knockdown untested). This creates a direct safety collision for EALS-019 JAK1/TYK2 (despite TYK2 rank #3 "
            "in Konig et al. 2026 CRISPRi [PMID:41832177, PXD043641; Alzheimer's disease with TDP-43 pathology, "
            "extrapolated to ALS; 19,363 genes], NYGC bulk TYK2 is downregulated across motor cortex -0.391 and spinal "
            "cord -0.277/-0.270) and requires neuronal PSMB8 counter-screening for EALS-053 CGAS (where PDB 22UK NF023 "
            "[PMID:42810574] is a CNS-impermeant polyanion and VENT-03 NCT07260877 remains lupus-only as of Dec 2026). "
            "BTK inhibition (PMID:41710977; orelabrutinib NCT07875972 N=18; multiple sclerosis drug-induced liver "
            "injury [DILI] partial hold) and GREM2/TGF-beta (NCT07321860; NYGC ALS-Glia GREM2 cervical cord -1.077 "
            "log2FC) stay comparative watches. "
            "(2) C9orf72 R-Loops & Upstream TDP-43/FUS Mechanisms: Zenodo 22701437 DRIP-seq (DOI:10.5281/zenodo.22701437, "
            "19 GRCh38 BEDs) confirms S9.6 RNase H specificity (99.47% ablation in matched iPSC [ipsAls2] and 94.84% "
            "in matched neural stem-cell [nsAls3] samples) yet yields null disease contrasts (iPSC p=0.286, neural stem "
            "cells p=0.933, 0 vs. 0 C9orf72 locus peaks). Upstream literature shows dual-polarity eIF5A hypusination "
            "(Piol 2026 PMID:41430470 rescue vs. Desai 2026 preprint DOI:10.21203/rs.3.rs-11750062/v1 toxicity), ATXN2 "
            "metabolic rewiring (PMID:42886553), GEMIN5 FUS transport (PMID:42955945), TDP-43 motor transport "
            "(PMID:42853422), stress-granule redox (PMID:42995892), and amyloid conversion (DOI:10.64898/2026.10.15.759291)."
        ),
        "portfolio_and_gate_consequence": (
            "Registers CC BY 4.0 datasets DS_PXD043641_KONIG and DS_ZENODO_22701437, adds neuronal PSMB8 counter-screens "
            "to EALS-053 and EALS-019, and keeps all 57 tiers unchanged."
        ),
        "primary_sources": (
            "PMID:42834122;PMID:41832177;PMID:42810574;PMID:41710977;DOI:10.5281/zenodo.22701437;PMID:41430470;"
            "PMID:42886553;PMID:42955945;PMID:42853422;PMID:42995892;DOI:10.21203/rs.3.rs-11750062/v1;DOI:10.64898/2026.10.15.759291"
        ),
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-07",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-031;EALS-027;PORTFOLIO_WIDE",
        "decision_impact": (
            "Quantifies multi-draw blood-NfL power gains, modeled amyloid/synuclein co-pathology event sensitivity on "
            "EALS-031 Phase 3 sizing, and PRO-ACT/Piemonte trial benchmarks; 0 portfolio tier changes."
        ),
        "headline": "Biomarker Assay Physics, Co-Pathology Event Sensitivity, and Trial Methodology Benchmarks",
        "prior_state_or_assumption": (
            "Phase 2/3 neurofilament sizing lacked log-normal multi-draw blood-NfL power curves, commercial ECLIA "
            "scale bridges, co-pathology survival mixture bounds, and PRO-ACT placebo adverse-event reference rates."
        ),
        "new_evidence_or_revision": (
            "(1) Blood-NfL Assay Physics & Modeled Co-Pathology Sensitivity: Across 7 reviewed 2026 biomarker studies "
            "(incl. commercial Elecsys ECLIA serum NfL/GFAP PMID:42698124 [fast vs. slow mean 17.10 vs. 4.64 pg/mL; "
            "6.566x Simoa-to-Elecsys scale factor], Olink Target 96 Danish EPIC prediagnostic plasma NfL PMID:42825398, "
            "and CSF inflammatory profiling PMID:42829893), log-normal fits to Schmitt Cohort A/B serum NfL volatility "
            "(PMID:43104715; log-scale intra-individual SD sigma=0.259/0.195, strictly blood NfL rather than CSF pNfH) "
            "show 1 to 3 blood draws per timepoint cut 80%-power Phase 2a sample size per arm for a 30% blood-NfL drop "
            "from 23 to 12 (within-timepoint correlation rho=0) or 15 (rho=0.3). For EALS-031 Aldesleukin, modeled "
            "mixture survival sensitivity across overlapping Nagoya, Bologna, and BioFINDER cohorts (14% amyloid-beta "
            "PMID:42901819; 5.4% strong alpha-synuclein preprint PMID:42990486; assuming independent prevalence and "
            "complete/partial IL-2 non-response, while noting MIROCALS did not exclude co-pathology) bounds Phase 3 "
            "event inflation at +39.3% (14% amyloid-beta non-responsive), +65.2% (combined 18.6% non-responsive), and "
            "+30.0% (combined partial response HR=0.85), alongside 247-death (HR=0.70) to 380-death (Winner's Curse "
            "HR=0.75) sizing and opposite-polarity 4-class / 5-drug immunosuppression comparator basiliximab "
            "(NCT01884571, linked to EALS-027 and EALS-031). "
            "(2) Clinical Trial Methodology Anchors: Extracted PRO-ACT placebo adverse-event reference frequencies "
            "(N=1,388 across ALS trials, PMID:42160473) and Piemonte/Emilia-Romagna ALSFRS-R functional decline "
            "shape phenotypes (N=1,686, PMID:42937037) to anchor Phase 2/3 safety and trajectory assumptions."
        ),
        "portfolio_and_gate_consequence": (
            "Refines EALS-031 Phase 3 co-pathology sensitivity and blood-vs-CSF assay firewalls, links basiliximab "
            "NCT01884571 to EALS-027 and EALS-031, and locks PRO-ACT and Piemonte methodology references."
        ),
        "primary_sources": "PMID:42698124;PMID:42825398;PMID:42829893;PMID:43104715;PMID:42901819;PMID:42990486;NCT01884571;PMID:42160473;PMID:42937037",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-06",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-007;EALS-017;EALS-031;EALS-037",
        "decision_impact": (
            "Demonstrates that proposed CSF alpha/beta subtypes collapse to a unimodal blood-CSF barrier continuum, "
            "registers the NEALS CSF overlap group (16th cluster) and PXD035026 slopes, and preserves EALS-007's unproven Tier 3 status."
        ),
        "headline": "Unimodal CSF Continuum, NEALS Overlap Cluster, and Vascular IL1RL1 Checks",
        "prior_state_or_assumption": (
            "Proposed discrete CSF proteomic alpha/beta subtypes, longitudinal NEALS CSF slopes, rapid-autopsy upper "
            "motor neuron dying-back RNA-seq, and 2026 spinal vascular profiling had not been jointly evaluated."
        ),
        "new_evidence_or_revision": (
            "(1) Unimodal CSF Continuum & NEALS CSF Overlap Group: Across 4 ALS CSF proteomic strata (Trautwig Emory "
            "TMT n=51, zero-overlap non-Emory DIA n=57, all-DIA n=115, PMID:40375307; independent Dellar DIA n=29, "
            "PMID:39548852), the proposed 5-protein alpha/beta score (preprint DOI:10.21203/rs.3.rs-8731842/v1) is "
            "unimodal (Hartigan dip p=0.292-0.859; Ward bootstrap Adjusted Rand Index ARI=-0.021) and tracks constitutive "
            "out-of-panel blood-CSF barrier (BCSFB) plasma transudation equally in ALS (AUC=0.780-0.871, R2=0.576-0.663) "
            "and healthy controls (AUC=0.803-0.878; independent random-noise control AUC=0.490; 35/35 marginal signs "
            "concordant), with DIA-only non-BCSFB VGF residual (beta=-0.275, p=1.57e-6). Longitudinal top-6 abundant-protein "
            "immunodepleted (Agilent Hu-6) NEALS CSF PXD035026 (PMID:37646115, 14 patients / 54 visits, 0 healthy "
            "controls; registered as DS_PXD035026_NEALS_CSF and 16th overlap cluster OVL_NEALS_CSF with Oh 2023) shows "
            "stable 5-protein intraclass correlation (ICC=0.709, slope p=0.511) but robust longitudinal synaptic decline "
            "in NPTX2 (slope=-0.267, perm p=0.001) and VGF (-0.108, p=0.002). "
            "(2) Upper Motor Neuron Dying-Back & Vascular IL1RL1: Rapid-autopsy non-FTD sALS GSE315777 (Cropper 2026 "
            "PMID:42141072, 10 donors, 0 healthy controls, CC BY-NC-ND non-exportable) yields 0/46 powered portfolio "
            "genome-wide FDR hits (nominal medulla bulbar shift for CELF5). Liao 2026 vascular profiling (PMID:42864685; "
            "0 IL1RL1 mentions in main text, untested/not highlighted rather than confirmed null DE) plus donor-level "
            "NYGC endothelial/agonal OLS (cervical cord p=0.851, lumbar cord p=0.092; IL33 surge p=6.72e-11) preserve "
            "EALS-007's unproven Tier 3 status pending normoxic isoform-resolved CSF proof."
        ),
        "portfolio_and_gate_consequence": (
            "Expands cohort_overlap_map.csv to 16 clusters (OVL_NEALS_CSF), registers DS_PXD035026_NEALS_CSF, keeps "
            "CC BY-NC-ND GSE315777 non-exportable, and leaves all 57 tiers unchanged."
        ),
        "primary_sources": "PMID:40375307;PMID:39548852;DOI:10.21203/rs.3.rs-8731842/v1;PMID:37646115;PMID:42141072;PMID:42864685",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-05",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-001;EALS-002;EALS-015;EALS-023",
        "decision_impact": (
            "Reanalyzes 4 seeded-TDP-43, aggregate, neurite, and compartment proteomics datasets, quarantines "
            "PXD061429 for bait failure, and defers G2E3 non-Alu SSOs on 0/6 shotgun-MS detectability; 0 tier changes."
        ),
        "headline": "Four Seeded-TDP-43, Aggregate, Neurite, and Compartment Proteomics Cohorts Reanalyzed",
        "prior_state_or_assumption": (
            "Seeded TDP-43 aggregation, brain aggregate pulldown, neurite local-translation, and nucleo-cytoplasmic "
            "fractionation proteomics had not been evaluated jointly across portfolio genes without Perseus imputation."
        ),
        "new_evidence_or_revision": (
            "(1) Seeded TDP-43, Neurite & Compartment Partitioning: Reanalyzed 4 open PRIDE proteomics cohorts "
            "(registered as direct-fetch pointers) across 46 mapped portfolio genes plus 20 watches without "
            "missing-not-at-random (MNAR) imputation. In seeded TDP-43 SH-SY5Y DIA-NN (PXD058981, PMID:40157355, 7,976 "
            "clean protein groups), TARDBP shRNA knockdown (-1.990 log2FC) and neoaggregate STMN2 loss (-0.976 log2FC) "
            "replicate as positive controls. Baseline WT iNeuron Boyden-chamber tSILAC/QUANCAT (PXD054548, "
            "PMID:40737092, 7,364 genes) confirms neurite enrichment for 13 portfolio genes (incl. UNC13A, STMN2, "
            "SARM1, KCNQ2, YKT6, CFAP410), while iNeuron TDP-43-deltaNLS fractionation (PXD063188, "
            "DOI:10.1101/2025.04.20.648873; 4,483 cytoplasmic and 5,378 nuclear groups) confirms cytoplasmic TARDBP "
            "shift (+3.000) and separates 8 TDP-43/spinal protein-depletion targets without confirmed capture (ATG4B, "
            "CHMP2B, CHMP7, DLGAP1, DNAJB2, NECAB2, PTPRT, STMN2) from 3 cytoplasmic-redistribution hits (DNAJC7, "
            "TARDBP, YKT6). "
            "(2) PXD061429 Bait Failure & G2E3 MS Ceiling: Human BA9 CAP1 aggregate pulldown PXD061429 (Cox 2025 "
            "PMID:40985163, 1,898 clean groups; verified 0/10 overlap with Edinburgh snRNA-seq) fails its own "
            "positive-control bait (input-normalized TARDBP log2FC=-0.193, p=0.791; 0 proteome-wide FDR hits; no "
            "bead-only IP control; 2/3 Controls labeled Alzheimer's disease [AD]), quarantining PXD061429 as "
            "artifact-confounded for TDP-43 specificity. EALS-015 G2E3 is detected in 0/6 untargeted shotgun proteomics "
            "cohorts (mass-spectrometry detectability ceiling), requiring targeted PRM-MS or IP-immunoblot before "
            "non-Alu SSO design."
        ),
        "portfolio_and_gate_consequence": (
            "Registers 4 PRIDE open proteomics pointers (DS_PXD058981_SCIALO, DS_PXD061429_COX, DS_PXD054548_NEURITE, "
            "DS_PXD063188_NUCCYTO), records 0 Edinburgh overlap on PXD061429, and gates G2E3 SSO work on targeted MS."
        ),
        "primary_sources": "PMID:40157355;PMID:40985163;PMID:40737092;DOI:10.1101/2025.04.20.648873",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-04",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-034",
        "decision_impact": (
            "Quantifies Tier-2 intrathecal ASO divalent-cation stoichiometry, Poisson NDEV target-engagement ceilings, "
            "5-methylcytosine CpG mapping, and clinical Kv7 W236L mutagenesis gaps; 0 portfolio tier changes."
        ),
        "headline": "Tier-2 Intrathecal ASO Delivery, NDEV Detection Physics, and Kv7 Gaps",
        "prior_state_or_assumption": (
            "Tier-2 intrathecal multiplex dosing, neuron-derived extracellular vesicle (NDEV) target-engagement "
            "feasibility, 57-hypothesis splicing closure, and clinical Kv7 Trp236 mutagenesis status were unquantified."
        ),
        "new_evidence_or_revision": (
            "(1) Tier-2 IT-ASO Stoichiometry & NDEV Poisson Ceilings: Across the 4 Tier-2 steric SSO leads "
            "(EALS-001 UNC13A, EALS-002 STMN2, EALS-006 KCNQ2, EALS-034 ATG4B), only STMN2 Window #2 carries a "
            "CpG dinucleotide (CpG=1 requiring 5-methylcytosine). Exact molecular-weight stoichiometry gives an "
            "8.536:1 divalent-cation margin for 9 mg 3-plex in 5 mL artificial CSF versus 1.601:1 at 48 mg/5 mL, "
            "whereas tofersen 100 mg/15 mL Q28D passes acute chelation (2.352:1) yet showed 7% (7/104) neurologic "
            "SAEs and 5/8 autopsy meningeal infiltrates, proving chronic CSF neuroinflammation rather than acute "
            "chelation bounds BA4-engaging multiplex doses (0.15-0.58 mg-equivalent per strand at BA4 for 6-9 mg). "
            "Exact Poisson NDEV dPCR modeling shows 12/120 scenarios clear >=95% limit of detection "
            "(LoD) and 4/120 clear <=20% limit-of-quantitation CV (1 mL CSF at 5 copies/mL, 5% recovery yields 77.9% "
            "zero-copy dropout and 0.00216 probability of >=3 copies), requiring >=5-10 mL pre-reverse-transcription "
            "NDEV capture or targeted PRM-MS neo-peptides (CSF HDGFL2 stays baseline stratification only; SCG10 covers "
            "STMN2 only). "
            "(2) Portfolio-Wide Splicing Closure & Clinical Kv7 Review: Across all 46 unique portfolio genes in Costa "
            "2026 iPSC-neuron splicing (Mendeley rd8kt4brt5.2), 10/16 neuronal TDP-43 targets plus exploratory watch "
            "EALS-043 DPP6 replicate (pure iPSC motor-neuron well-mean dPSI=+0.479 across 8/32, 6/32, and 6/6 KD vs. "
            "0/52, 0/28, and 0/4 NT reads; read-pooled +0.286; omitting the 6-read well +0.219); E-MTAB-15653 "
            "separates STMN2 nuclear decay from cytosolic NMD targets (ATG4B, CELF5, DPP6, ELK1, KALRN, PFKP, "
            "TRAPPC12, UNC13A). Primary literature review confirms all 4 clinical Kv7 openers (XEN1101 "
            "PMID:39853501/PMID:42396991, BHV-7000, CB03-154 NCT07082192, QRL-101) lack peer-reviewed W236L mutagenesis."
        ),
        "portfolio_and_gate_consequence": (
            "Sharpens Phase 1b NDEV sampling volumes and chronic CSF safety gates across EALS-001/002/006/034 and "
            "documents W236L mutagenesis gaps across clinical Kv7 comparators."
        ),
        "primary_sources": "PMID:36129998;PMID:41634391;PMID:42026265;PMID:38158550;PMID:39853501;PMID:42396991;NCT07082192;NCT07674667",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-03",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030",
        "decision_impact": (
            "Extends SARM1 fitted dimeric allostery into a modeled octameric washout sensitivity confirming 0.0 h "
            "paradoxical dwell for T-lock/state-neutral classes versus 163.2 h BEXi dwell; Tier 2 (#4/57) unchanged."
        ),
        "headline": "SARM1 Dimer-to-Octamer Allosteric Washout Bounds State-Neutral and T-Lock Kinetics",
        "prior_state_or_assumption": (
            "Measured dimeric (n=2) MWC constants from Ro et al. 2026 had not been scaled consistently to octameric "
            "(n=8) washout dynamics or tested for T-lock residual floors and NYGC SLC25A51 co-expression."
        ),
        "new_evidence_or_revision": (
            "(1) Cooperative Dimer-to-Octamer Washout Bounds: Scaling Ro et al. 2026 fitted dimeric SARM1 MWC "
            "parameters (PMID:43106601; L2=73 +/- 71, NMN KA=0.51 uM, NAD+ KI=6.6 uM; modeled extrapolation without "
            "octamer refit) across cooperative subunit states (n_eff = 2, 4, 6, or 8) and stressed 1:4 to catastrophic "
            "1:1 NMN:NAD+ regimes (48 modeled parameter regimes) shows 0.0 h paradoxical dwell across 48/48 regimes for "
            "both ARM-TIR T-locks and theoretical state-neutral orthosteric inhibitors (state-preference ratio c=1.0; "
            "algebraic property of pure 2-state MWC, human non-ideal washout unmeasured). By contrast, across 28 "
            "physiologically viable switching regimes (>=+2% full-scale excess), base-exchange inhibitors (BEXi) "
            "activate in 28/28 regimes (median 163.2 h full-curve dwell, distinct from illustrative 39.9-79.7 h 10x "
            "sub-IC50 band at t1/2=12-24 h) and R-state-preferring orthosteric scaffolds (c=0.10) activate in 20/28 "
            "regimes (median 83.88 h). Counterbalancing T-lock sensitivity shows low-cooperativity reversible T-locks "
            "(n_eff=2, T-state lock ratio d_lock=6.5) retain a 3.13% residual floor under catastrophic 1:1 stress that "
            "compresses to 0.0% at n_eff=8, d_lock=25. "
            "(2) NYGC SLC25A51 Co-Expression Check: Following Barbar et al. 2026 (preprint PMID:42926506), complete-case "
            "NYGC ALS-only OLS shows an underpowered negative SLC25A51-SARM1 trend (0/3 regions p<0.05 under "
            "heteroskedasticity-robust HC3 OLS; cervical beta=-0.137, p=0.064; 80%-power minimum detectable effect "
            "MDE80=0.19-0.21) paired with positive SLC25A51-NAMPT coupling in 3/3 regions (motor cortex beta=+0.201, "
            "p=0.00162; cervical p=0.00409; lumbar p=0.0243)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-030 at Tier 2 (#4/57), requires high-cooperativity d_lock or covalent Cys311 washout "
            "benchmarks against reversible state-neutral scaffolds, and tracks SLC25A51 as a resilience modifier."
        ),
        "primary_sources": "PMID:43106601;PMID:42926506;PMID:42156967;PMID:42380237",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-02",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-015;EALS-030;EALS-031",
        "decision_impact": (
            "Downgrades SARM1 cortical cis-eQTL colocalization on initial cis-eQTL FDR failure, confirms null CNS CD247 "
            "colocalization, and preserves EALS-015 intact in Tier 3 with dual sub-node gating; 0 tier changes."
        ),
        "headline": "Cross-Ancestry Fine-Mapping Downgrades SARM1 eQTL and Gates chr14q12 Dissection",
        "prior_state_or_assumption": (
            "Multi-region NYGC colocalization had not applied strict initial cis-eQTL FDR thresholds, African-ancestry "
            "LD separation across chr14q12 and chr17q11.2, or full-credible-set 3D Hi-C loop enrichment."
        ),
        "new_evidence_or_revision": (
            "(1) SARM1 Cortical eQTL Downgrade & Null Bulk CNS CD247: Unified 9-region NYGC coloc.abf and contiguous "
            "1000G European (n=503) SuSiE-RSS across 14 expressed locus genes (van Rheenen 2021 PMID:34873335, matching "
            "prior NYGC runs exactly) downgrades lateral motor cortex SARM1 cis-eQTL colocalization because PP.H4=0.9712 "
            "fails the initial cis-eQTL FDR threshold (q=0.2099, 0 SuSiE QTL credible sets). Across all 5 regionally FDR-passing "
            "chr17q11.2 locus genes, 3/5 (SARM1, POLDIP2, TMEM199) are spinal PP.H3-distinct (spinal SARM1 PP.H3=0.883), "
            "2/5 (VTN, NLK) are spinal low or null, and 0/5 colocalize in spinal cord, decoupling common-variant mRNA "
            "pleiotropy from catalytic SARM1 biology. On chr1q24.2, bulk CNS CD247 colocalization is null (PP.H4=0.07755, "
            "unproven for peripheral Tregs on EALS-031), and on chr2q35 RESP18 colocalizes (PP.H4=0.971) while DNAJB2 "
            "(PP.H4=0.151) and TUBA4A (PP.H4=0.079) remain bulk-eQTL null. "
            "(2) chr14q12 EALS-015 Gating & 3D Hi-C Loops: On chr14q12, rs229243-to-rs10142331 LD drops from European "
            "r2=0.895 to African r2=0.2361, yet G2E3 and SCFD1 share lead rs10142331 with opposite cortical signs; "
            "G2E3 spinal eQTL fails the initial cis-eQTL FDR threshold in both cervical (q=0.5112) and lumbar (q=0.1997) "
            "cord, SCFD1 spinal colocalization is null (cervical PP.H4=0.015, lumbar PP.H4=0.106) despite opposite-direction "
            "iMGL colocalization (PP.H4=0.876-0.890, PMID:43045849), and Zenodo 17467446 Hi-C (DOI:10.5281/zenodo.17467446, "
            "2.09x TSS enrichment, 60-70 kb min span) is underpowered null across 52 chr14q12 credible-set SNPs."
        ),
        "portfolio_and_gate_consequence": (
            "Registers DS_ZENODO_17467446, downgrades EALS-030 cortical eQTL support, holds EALS-015 intact in Tier 3 "
            "(tracking G2E3/SCFD1 separately in subnode_dissection.csv), and defers G2E3 SSOs pending targeted MS + CRISPRi/a."
        ),
        "primary_sources": "PMID:34873335;PMID:43045849;DOI:10.5281/zenodo.17467446;DOI:10.5281/zenodo.20596444",
        "verification_anchor": "RUN-P4-013",
    },
    {
        "update_id": "UPD-2026-12-05-01",
        "date_iso": "2026-12-05",
        "release_tag": "v2.7.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-001;EALS-002;EALS-007;EALS-020;EALS-055",
        "decision_impact": (
            "Reviews 744 unique citations with 0 unexpected retractions, locks 5 substantive 2025-2026 "
            "erratum notices, and flags 7 paywalled erratum stubs for manual check; 0 portfolio tier changes."
        ),
        "headline": "Retraction and Errata Review Across 744 Citations Confirms Zero New Retractions",
        "prior_state_or_assumption": (
            "All 725 locked literature PMIDs and 19 queued external studies had not been systematically swept against "
            "2025-2026 PubMed RetractionIn, ExpressionOfConcernIn, and ErratumIn notices or preprint journal upgrades."
        ),
        "new_evidence_or_revision": (
            "(1) Retraction Sweep & Five Substantive Errata Locked: Programmatic NCBI PubMed XML parsing across all "
            "744 unique citations (725 locked plus 19 net-new external studies; 0 missing) confirmed 0 unexpected "
            "retractions (sole flagged retraction remains previously logged PMID:28388050), 0 expressions of concern, "
            "and 0/12 Crossref preprint journal upgrades. Full-text PMC XML inspection of 16 recent 2025-2026 ErratumIn "
            "notices classified 4 benign author/affiliation typos, 4 data or figure corrections, 1 terminology correction, "
            "and 7 paywalled unverified stubs. All 5 substantive notices are now locked: DEVOTE high-dose nusinersen "
            "NfL table/p-value correction (PMID:42026265 on PMID:41634391: ENDEAR sham 30% to 32%, P=0.0075/0.0047; "
            "EALS-001/002), CD98hc/TfR1 BBB shuttle micrograph scale-bar correction (PMID:41986322 on PMID:39979268; "
            "EALS-007), Miedema semantic dementia immunohistochemistry wording fix (PMID:41137098 on PMID:40713859; "
            "EALS-055), Malik LRRK1 Fig. 9 blot replacement (PMID:40219994 on PMID:33459343), and Lopez-Blanch "
            "Fig. 2b panel replacement (PMID:42697153 on PMID:38241160). "
            "(2) Seven Paywalled Erratum Stubs Flagged: Seven publisher-gated erratum notices without open PMC full "
            "text are flagged unverified for manual PDF review, prioritizing 3 active-portfolio citations: PIKFYVE "
            "mitigation (PMID:36754049, EALS-020), HEALEY pridopidine subgroup analyses (PMID:41406304), and "
            "jacifusen FUS-ALS case series (PMID:40414239)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds all 5 substantive erratum PMIDs to the verified citation lock (bringing the v2.7.0 release lock to "
            "771 PMIDs total across UPD-2026-12-05-01..10), flags priority paywalled stubs, and holds all 57 ranks."
        ),
        "primary_sources": (
            "PMID:41634391;PMID:42026265;PMID:39979268;PMID:41986322;PMID:40713859;PMID:41137098;"
            "PMID:33459343;PMID:40219994;PMID:38241160;PMID:42697153;PMID:36754049;PMID:41406304;PMID:40414239"
        ),
        "verification_anchor": "RUN-P4-013",
    },
]
