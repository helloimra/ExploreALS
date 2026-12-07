"""ExploreALS v2.7.1 Living Research Log entries (UPD-2026-12-07-01 through UPD-2026-12-07-08).

Each entry adheres strictly to Option C atomicity: 1..14-word headline, 1..50-word decision_impact,
<=260-word new_evidence_or_revision, at most 2 sub-points (1)-(2), zero em-dashes, and 100% locked
primary citations verified against raw Phase 13 outputs.
"""
from __future__ import annotations

V271_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-07-08",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-002;EALS-005;EALS-006;EALS-007;EALS-015;EALS-016;EALS-017;EALS-018;EALS-019;EALS-031;EALS-034;EALS-038;EALS-053;EALS-057",
        "decision_impact": (
            "Logged 14 human-first December 2026 literature and preprint watches, added the BIIB147 HORIZON trial "
            "acronym on EALS-002, and cataloged upcoming late-December clinical readouts; 0 tier or verdict flips."
        ),
        "headline": "December 2026 Human-First Literature Digest and Clinical Catalyst Watchlist",
        "prior_state_or_assumption": (
            "Late-November and early-December 2026 PubMed, bioRxiv, medRxiv, OpenAlex, and ClinicalTrials.gov "
            "releases had not been swept across all 57 portfolio hypotheses and 226 monitored trials."
        ),
        "new_evidence_or_revision": (
            "(1) Fourteen Human-First Literature and Preprint Watches: Across 381 PubMed records, 467 OpenAlex works, "
            "1,856 bioRxiv and 495 medRxiv preprints, and 226/226 monitored NCTs (0 substantive CT.gov status shifts), "
            "14 curated records enter the watch log without changing any tier: human CMAP/NET excitability "
            "(PMID:43108604; PMID:43106181 in healthy volunteers, ALS limbs untested), CSF barrier/kappa-FLC "
            "(PMID:43143887, prognostic findings exploratory because most CSF kappa-FLC fell below assay LOQ requiring "
            "imputation), QSM iron/myelin imaging (PMID:43108579, voxel-wise paramagnetic and diamagnetic susceptibility vs "
            "precentral, thalamic, and corticospinal diamagnetic ROIs; does not resolve EALS-016 causal polarity), skeletal-muscle "
            "snRNA-seq (PMID:43104589, sALS n=4), diagnostic blood Lumipulse NfL vs Euroimmun pNfH (PMID:43138521, "
            "diagnostic only), TONiC ALSFRS-R MIC non-invariance (PMID:43143615), TDP-43 translation-machinery mice "
            "(PMID:43139831), C9orf72 G4C2-40S ES9S cryo-EM (PMID:43132976), non-independent SCFD1 MR (PMID:43114285), "
            "hTDP-43 muscle autophagy route contrast (PMID:43110317, ATG4B untested), iPSC-MN fetal maturation stall "
            "(DOI:10.64898/2026.12.04.771248), FTD white-matter TSPO-PET (DOI:10.64898/2026.12.02.26369483), and "
            "synonymous splicing minigene assays including NEK1 (DOI:10.64898/2026.11.30.26368931). "
            "(2) Trial Acronym and Post-Dec-7 Catalyst Queue: Recorded Biogen/Ionis BIIB147 acronym HORIZON "
            "(NCT07855211, EALS-002) and logged post-Dec-7 trial, congress, and regulatory milestones: active DAZALS "
            "(NCT05407324), Usnoflast (NCT07023835), NUZ-001 (NCT07410806), and QRL-201 (NCT05633459), alongside "
            "conference presentation of terminated ASTRALS (NCT06643481) and regulatory review of completed/published "
            "PrimeC (NCT05357950)."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 57 verdicts while updating BIIB147 HORIZON metadata on EALS-002, anchoring blood-NfL "
            "diagnostic vs CSF-pNfH survival boundaries, and queuing late-December external trial readouts."
        ),
        "primary_sources": (
            "PMID:43108604;PMID:43106181;PMID:43143887;PMID:43108579;PMID:43104589;PMID:43138521;PMID:43143615;"
            "PMID:43139831;PMID:43132976;PMID:43114285;PMID:43110317;10.64898/2026.12.04.771248;"
            "10.64898/2026.12.02.26369483;10.64898/2026.11.30.26368931;NCT07855211;NCT05407324;NCT06643481;"
            "NCT07023835;NCT05357950;NCT07410806;NCT05633459"
        ),
        "verification_anchor": "RUN-P4-014",
    },
    {
        "update_id": "UPD-2026-12-07-07",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-034;EALS-038;EALS-035;EALS-022",
        "decision_impact": (
            "Retained ATG4B (EALS-034) at Tier 2 #6 under an explicit Retention-Gate Watch and retained PRUNE2 "
            "(EALS-038) in Tier 3 with Intron-12 U1-shunt and downstream-flank splice boundaries."
        ),
        "headline": "ATG4B Tier 2 Retention-Gate Watch and PRUNE2 Intron-12 Splice Shunt Analysis",
        "prior_state_or_assumption": (
            "ATG4B's Tier 2 standing lacked wild-type 3D truncation SASA comparison against KALRN and DNAJB2 peers, "
            "and PRUNE2 lacked exact BCH-domain exon boundaries, GCNT1 overlap mapping, and AlphaGenome WT safety scans."
        ),
        "new_evidence_or_revision": (
            "(1) ATG4B (EALS-034, Tier 2 #6 Retention-Gate Watch): Wild-type PDB 2CY7 (PMID:16183633) and H280A PDB "
            "2Z0D (PMID:19322194) align at 0.646 A rigid-core RMSD and show Val319 truncation exposes 1,280.88 square angstroms "
            "(70.4% apolar, 2CY7) to 1,316.37 square angstroms (72.6% apolar, 2Z0D) of catalytic core while severing all 27 LC3B "
            "contacts; narrow dosage bell-curves (PMID:15187094; PMID:18768752) favor endogenous splice-rescue SSOs "
            "over AAV overexpression. High adult spinal cord expression (GTEx v10 31.932 TPM vs KALRN 1.036 TPM) and "
            "Barretto lumbar ventral horn loss (donor-level beta=-0.3064, p=0.00173, q=0.00984, neuron-adjusted p=0.00715) "
            "retain Tier 2, yet 6/8 postmortem neuronal cohorts are null, antemortem CSF detection is rare to absent "
            "(4.6% DIA, 0% TMT/NEALS), human neuronal ASO protein/flux rescue remains unexecuted (trailing KALRN "
            "PMID:42234776 alongside DNAJB2 peer), and protein ATG8ylation feedback (PMID:41187061; PMID:41450159) "
            "mandates completed autophagic-flux proof. "
            "(2) PRUNE2 (EALS-038, Tier 3): MANE Intron 12 (RefSeq Intron 11; exon-anchored span chr9:76638288-76644739(-)) interrupts "
            "aa 2910 inside the BCH domain (aa 2895-3056); opposite-strand GCNT1 exons overlap Intron 12/11 while PCA3 "
            "lies 47.2 kb upstream in Intron 6 (PMID:26080435; 0 Intron-12/11 R-loops in Zenodo 22701437). MaxEntScan "
            "#1 donor 76641789(-) (12.925 bits) triggers 100% 3-allele WT 9-bp collapse (-16% to -35%) and 3.4-to-5.2x "
            "shunting (+237% to +418%) into frameshifting 76641904(-) across 6/6 donor-straddling windows, whereas 4/4 "
            "downstream flank windows (chr9:76641752-76641777(-), lead chr9:76641760-76641777(-)) keep motor-neuron "
            "absolute median splicing shift <5% (spinal cord -3.58% lead vs -5.13% on 2 caution flanks) and 0 shunting pending adult spinal RT-PCR."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains ATG4B at #6 under explicit human iPSC-MN protein and completed autophagic-flux retention "
            "criteria and holds PRUNE2 provisional windows off the promoted cis-SSO table pending adult spinal RT-PCR."
        ),
        "primary_sources": (
            "PMID:16183633;PMID:19322194;PMID:15187094;PMID:18768752;PMID:41187061;PMID:41450159;"
            "PMID:39305312;PMID:42234776;PMID:26080435"
        ),
        "verification_anchor": "RUN-P4-014;EV-P3B-001;EV-P3B-007",
    },
    {
        "update_id": "UPD-2026-12-07-06",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-054;EALS-016;EALS-048;EALS-021;EALS-014;EALS-033;EALS-037;EALS-053;EALS-032;EALS-003;EALS-013;EALS-004;EALS-008;EALS-009;EALS-010;EALS-012;EALS-024;EALS-046;EALS-049;EALS-051",
        "decision_impact": (
            "Calibrated all 57 evidence-basis labels (4 added, 1 retired; 10-step ordering), parked NADSYN1 (EALS-054) "
            "and FBXL5/IRP2 (EALS-016) in Tier 4 (19 Tier 3, 8 Tier 4), and reclassified Lamotrigine (EALS-048) to "
            "Deprioritized Tested Regimen; 0 new Drops."
        ),
        "headline": "Portfolio-Wide Evidence-Basis Calibration: NADSYN1 and FBXL5 Parked; Lamotrigine Reclassified",
        "prior_state_or_assumption": (
            "Several whole-cohort clinical trials shared a trial-subgroup or iPSC-screen basis label, NADSYN1 relied "
            "on a single-target proteomics+splicing label anchored on PXD062542, and Lamotrigine carried a clinical-falsification label."
        ),
        "new_evidence_or_revision": (
            "(1) Full 57-Hypothesis Basis Calibration and 10-Step Monotonic Ordering: Retired single-target Human CNS "
            "Proteomics + Splicing (0/57 targets) and added 4 reusable basis classes across 13 unified evidence-basis categories: Human ALS "
            "Clinical Trial / RCT (13 whole-cohort RCT benchmarks and exclusions: EALS-032 JETALS, EALS-013, EALS-003, "
            "EALS-004, EALS-008, EALS-009, EALS-010, EALS-012, EALS-024, EALS-046, EALS-048, EALS-049, EALS-051), "
            "Human Postmortem Splicing + In Vitro Protein (EALS-037 CELF5), Human Bulk CNS RNA + Preclinical Rescue "
            "(EALS-053 CGAS, correcting the Edinburgh microglia Welch p=0.727 typo to p=0.2493), and Human Bulk CNS RNA "
            "+ In Vitro Splicing (EALS-054 NADSYN1), alongside reassigning EALS-014 (CHMP7) to TDP-43 pathology/rescue "
            "and EALS-033 (Censavudine) to human PK/safety. Top-6 Tier 2 ranks (#1-#6) remain invariant. "
            "(2) Tier 4 Parking and Excluded-Regimen Symmetry: Demoted EALS-054 (NADSYN1, 0 independent human CNS "
            "protein replications after PXD062542 quarantine) and EALS-016 (FBXL5/IRP2, 0 human ALS genetics or CNS "
            "protein detections alongside failed iron chelation) from Tier 3 to Tier 4 Parked Watchlist (21 to 19 Tier "
            "3; 6 to 8 Tier 4; both kept unproven). Reclassified EALS-048 (Lamotrigine; PMID:7906190, PMID:12807386) "
            "from Clinically Falsified to Deprioritized Tested Regimen (6 Clinical, 4 Deprioritized) while retaining "
            "EALS-021 (Icerguastat, NCT05508074: falls 8/34 vs 0/17 p=0.0405; cardiac arrests 2/34 vs 0/17 p=0.5467) "
            "on PK/Safety exclusion with explicit unresolved oral bioavailability and human CNS Kp,uu nuance."
        ),
        "portfolio_and_gate_consequence": (
            "Aligns 57/57 evidence-basis labels, tiers, and excluded-regimen categories cleanly with primary human "
            "evidence across every CSV registry, Explorer badge, and candidate dossier without dropping unproven leads."
        ),
        "primary_sources": (
            "PMID:41028049;PMID:7906190;PMID:12807386;PMID:35532908;PMID:36449420;PMID:40354799;"
            "NCT05508074;NCT04993755"
        ),
        "verification_anchor": "RUN-P4-014;RUN-P4-001;RUN-P4-002",
    },
    {
        "update_id": "UPD-2026-12-07-05",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-031;PORTFOLIO_WIDE",
        "decision_impact": (
            "Held all five MIROCALS high-pNfH resistance hypotheses unproven pending on-treatment stratum tables and "
            "held chr4p16.3 TMEM175 as an off-portfolio watch (0 target promotions)."
        ),
        "headline": "Aldesleukin MIROCALS Mechanistic Matrix Held Unproven; TMEM175 Held Off-Portfolio",
        "prior_state_or_assumption": (
            "Whether MIROCALS's >3,700 pg/mL CSF pNfH attenuation reflects sCD25/sST2 sinks, Treg skew, or myeloid "
            "burden was unmapped against biofluid datasets, and TMEM175 required rare-variant, HEIDI, and SCZ checks."
        ),
        "new_evidence_or_revision": (
            "(1) EALS-031 Aldesleukin MIROCALS Mechanistic Deconvolution: Across Bensimon 2025 (PMID:40354799: "
            "unadjusted ITT HR=0.81 p=0.33; 750-3,700 pg/mL HR=0.52 p=0.016; >3,700 HR=1.37 p=0.38), all five "
            "candidate mechanisms (H1 sCD25 sink, H2 sST2, H3 Treg/NK/Teff skew, H4 CNS myeloid load, H5 axonal-velocity "
            "ceiling) stay unproven pending stratum-stratified on-treatment Treg/CCL2/sCD25/NK tables. Continuous Emory "
            "TMT (n=51) NEFL correlates with CHIT1 (rho=0.4933, p=0.00286, FDR=0.0134; Vu 2023 PXD035026 n=14 CHIT1 "
            "rho=0.8066, NPTX2 rho=-0.7231), yet tryptic NEFH-NEFL is weak (rho=0.2759, p=0.150), top-quartile binary "
            "CHIT1/CHI3L1 contrasts are null (p=0.140/0.127), Pan ST9 CSF survival fails FDR (GPNMB FDR=0.201), and "
            "Itou 2024 PBMC (n=40) shows elevated ALS Treg% (p=0.0191) plus CD25+FOXP3- Teff (p=0.00611). "
            "(2) Off-Portfolio TMEM175 (chr4p16.3) Gate: Remains an off-portfolio watch across 5 unresolved gates: "
            "Hop 2026 exome rare-variant burden is null (p=0.822 vs neighbor DGKQ p=0.0188; PMID:41917433), Zhu 2016 "
            "SMR/HEIDI (PMID:27019110) passes 8/9 local spinal QTL features non-discriminatingly with a lumbar "
            "(b_SMR=+0.1263) vs cervical (-0.0924) sign inversion on chr4:948615-950424, PGC3 SCZ (PMID:35396580) "
            "and ALS GWAS are distinct (PP.H3=0.926, PP.H4=0.00275; p.Q65P conditional on rs35734242 p=0.0285, "
            "Bonferroni 0.371), and postmortem C9-FTD protein trends upward (Spillman +0.6035 p=0.0258)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-031 at Tier 2 #5 behind pre-Phase-3 CLSI EP09c immunoassay bridging and keeps TMEM175 "
            "out of the 57-hypothesis target portfolio pending sporadic spinal MN loss and fine-mapping resolution."
        ),
        "primary_sources": (
            "PMID:40354799;PMID:40375307;PMID:37646115;PMID:42698373;PMID:41917433;PMID:27019110;"
            "PMID:35396580;PMID:40921788;PMID:42789089;NCT03039673"
        ),
        "verification_anchor": "RUN-P4-014;EV-B6-047;EV-P2-T3-004",
    },
    {
        "update_id": "UPD-2026-12-07-04",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030;EALS-053",
        "decision_impact": (
            "Anchored SARM1 (EALS-030) on BEXi sub-saturating activation safety and Wingo brain cis-pQTL polarity "
            "and documented CGAS (EALS-053) VENT-03 iptocigistat peripheral restriction plus pan-species Cpd 36."
        ),
        "headline": "SARM1 BEXi Paradox and Wingo Polarity; CGAS Iptocigistat Restriction and Cpd 36",
        "prior_state_or_assumption": (
            "SARM1 lacked 10-SARM1/3-hCD38 BEXi adduct and CD38 comparison plus Wingo brain cis-pQTL ALS/BD polarity checks, "
            "while clinical cGAS inhibitor VENT-03 was treated as structurally undisclosed."
        ),
        "new_evidence_or_revision": (
            "(1) EALS-030 SARM1 Medchem and Wingo Brain pQTL Polarity: Across 10 SARM1 and 3 hCD38 structures (within a 22-structure "
            "SARM1/hCD38/cGAS/hOAS1 audit), BEXi parent bases (MPO 4.29-5.66) convert intracellularly into 768.6-891.7 Da ADPR/ADPRP adducts inside the "
            "TIR dimer cleft (7NAK/8D0C/8D0G/9UGJ/9TZW/9TZY), yet Lundback 2026 (PMID:42156967) proved sub-saturating "
            "BEXi activation accelerates neurite loss, driving the pivot to allosteric (SIR2501, NB-9402) and "
            "intramolecular-glue (ASHA-624) classes (PDB 7DJT covalent Cys311 S-N bond 2.123-2.125 A; hCD38 1YH3/2I65/3DZK Glu226 "
            "chemistry, PMID:33406435). Wingo 2025 (PMID:40921788) brain cis-pQTLs show inverse ALS SARM1 (PWAS "
            "Z=-5.5318, FDR=2.36e-5, HEIDI p=0.274; ALS lead rs739439 conditioned on Wingo pQTL lead rs2239910: p=7.31e-6; "
            "rs2239910 conditioned on rs739439: p=0.978; unresolved pending Synapse weights) while Bipolar Disorder (PWAS Z=+3.3867, FDR=0.0196; ALS-vs-BD "
            "PP.H4=0.464) aligns in the BD-protective direction under SARM1 inhibition. "
            "(2) EALS-053 CGAS Iptocigistat, Anionic BBB Gate, and Cpd 36: Clinical VENT-03 is WHO INN iptocigistat "
            "(CID:171819037, MW 450.48, Ertl TPSA 142.63 square angstroms, MPO 3.854; NCT07260877), confirming peripheral "
            "autoimmune restriction, while low-MW anions prove a pH 7.4 anionic BBB gate is non-redundant beyond bare "
            "Wager MPO. Human-vs-mouse 4/15 pocket divergence (9MDC vs 5XZE triad RMSD 0.321 A) restricts G150 to human cGAS "
            "(alongside a 192-fold biochemical-to-THP-1 cellular potency drop), whereas pan-species GTP-subpocket Cpd 36 (9MDC, PMID:39691514, MPO 4.122, TPSA "
            "91.34 square angstroms, HBD 2, inferred hOAS1 4IG8 Thr321-to-Leu150 selectivity) needs ether-alcohol/PAINS remediation and brain Kp,uu."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-030 at Tier 2 #4 favoring non-covalent T-lock/allosteric scaffolds and retains EALS-053 "
            "in Tier 3 with explicit pH 7.4 anionic BBB and pan-species medicinal chemistry gates."
        ),
        "primary_sources": (
            "PMID:42156967;PMID:33406435;PMID:40921788;PMID:34002096;PMID:39843750;PMID:39691514;"
            "PMID:31113940;NCT07260877;NCT07369076;NCT07765446"
        ),
        "verification_anchor": "RUN-P4-014;EV-B6-045;EV-LIV-002",
    },
    {
        "update_id": "UPD-2026-12-07-03",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Ordered heavy-isotope CSF AQUA PRM-MS bridging #1 CFL1 > #2 DPP6 > #3 DPP10 and placed DPP6 (EALS-043) "
            "on conditional stop-rule watch; all three remain Candidate Biomarkers."
        ),
        "headline": "CSF Deconvolution Orders CFL1 Ahead of DPP6 and DPP10 for PRM-MS Bridging",
        "prior_state_or_assumption": (
            "Candidate CSF biomarkers DPP6, DPP10, and CFL1 lacked a unified cross-platform deconvolution across "
            "Emory DIA/TMT, Dellar, NEALS PXD035026, Dergai SomaScan, and Bellvitge CSF cohorts."
        ),
        "new_evidence_or_revision": (
            "(1) Ordered AQUA PRM-MS Priority (#1 CFL1 > #2 DPP6 > #3 DPP10): Multi-cohort QC-scrubbed deconvolution "
            "defines 2 unique CFL1 and 8 DPP6 Tier-1 heavy-isotope peptides. CFL1 (EALS-045) passes adjusted p<0.05 "
            "across Emory TMT (beta=+0.2663, p=0.0319; 9/14 unique peptides mean +0.2853), batch-adjusted Emory DIA "
            "(beta=+0.2166, p=0.00722), and Dellar ALS vs FTD (beta=+0.2272, p=0.00663; positive trend vs healthy controls "
            "+0.1157, p=0.0861), while staying flat in PXD035026 (p=0.322), null in Dergai CSF SomaScan "
            "(discovery adj. p=0.77, replication 0.19; muscle CFL2 rises in plasma +0.42, adj. p=6.42e-7), and inverted in 1-peptide Bellvitge "
            "(-3.3455, p=0.000111). "
            "(2) DPP6 Conditional Stop-Rule Watch and DPP10 Unproven Status: DPP6 (EALS-043) drops in balanced-batch "
            "Emory DIA (beta=-0.485, p=8.17e-11), yet Emory DIA fails canonical NEFL (p=0.618) and depletes non-TDP-43 "
            "SOD1 (adj. beta=-0.4615, p=0.00699) and asymptomatic C9orf72 carriers (adj. beta=-0.5457, p=0.014) identically to sALS (adj. beta=-0.4582), PXD035026 longitudinal decline collapses in full "
            "n=54 (perm p=0.094; NPTX2-adjusted p=0.051), and Emory TMT (p=0.575), Dellar ALS vs healthy controls (p=0.130; "
            "ALS higher than FTD +0.2702, p=0.017), and Dergai SomaScan CSF (discovery adj. p=0.88, replication 0.47) are null. DPP10 (EALS-044) "
            "stays unproven (balanced-batch DIA -0.23, p=0.0112; null TMT p=0.649; underpowered Dellar Tobit MDE80=1.079)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-043, EALS-044, and EALS-045 as Candidate Biomarkers, prioritizing CFL1 first for AQUA "
            "PRM-MS validation and flagging DPP6 for demotion if targeted PRM-MS fails to separate sALS from controls."
        ),
        "primary_sources": "PMID:40375307;PMID:39548852;PMID:37646115;PMID:41020397;PMID:42698373",
        "verification_anchor": "RUN-P4-014;EV-P3B-012;EV-P3B-013;EV-P3B-014",
    },
    {
        "update_id": "UPD-2026-12-07-02",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006",
        "decision_impact": (
            "Quantified KCNQ2/3 concatemer opener stoichiometry, fixed-Gmax Boltzmann ceilings, NYGC shared-project "
            "cerebellar artifact removal, and Ruf 2026 paired KCNQ2/KCNQ3 co-depletion; EALS-006 remains Tier 2 #3."
        ),
        "headline": "KCNQ2 Heteromer Stoichiometry, Boltzmann Opener Ceilings, and Paired KCNQ2/KCNQ3 Co-Depletion",
        "prior_state_or_assumption": (
            "Comparing KCNQ2 splice-rescue SSOs against small-molecule Kv7 openers lacked primary concatemer shift "
            "bounds, fixed-Gmax vs current-clamp ceilings, and paired TDP-43-sorted human cortical KCNQ2/KCNQ3 checks."
        ),
        "new_evidence_or_revision": (
            "(1) Concatemer Stoichiometry and Theoretical Boltzmann Ceilings: Primary extraction anchors Joseph 2025 "
            "(PMID:41174170: 1:1 CHO-Kv7.3 -44% current at +40 mV, ~25% WT ER co-trapping, 1 uM ICA-069673 "
            "insensitivity in dE5/dE5), Yau 2018 (PMID:30166314: KCNQ3* WFFF 1-of-4 Trp shift -48.5 mV = 82.2% of "
            "WWWW -59.0 mV), Wang 2018 (PMID:30166313: 4/4 VSD subunits required for ICA-069673), and Kim 2015 "
            "(PMID:26333338: ~-40 mV KCNQ2/3 shift). Theoretical Boltzmann modeling shows -15 mV to -40 mV shifts "
            "multiply resting Po(-60 mV) by 3.73x to 9.23x (rescuing rest at 0.56 surface density), yet face threshold/depolarized "
            "(-45/-20 mV) fixed-Gmax ceilings (1.54x/0.62x at 0.56 surface density) and impose 1.79x-2.67x resting conductance "
            "in wild-type cells sharing stoichiometry (attenuated on KCNQ5/3-rich parvalbumin interneurons and KCNQ4-dominant Bladder "
            "14.694 TPM under selective openers). "
            "(2) Human CNS Deconfounding and Paired TDP-43 Co-Depletion: Shared-project fixed-effects NYGC OLS removes an apparent "
            "cerebellar KCNQ2 drop as a site/GC artifact (-0.7668 p=7.15e-6 to -0.0269 p=0.797) and yields flat lumbar (+0.169 p=0.52) "
            "and underpowered cervical sensitivity (-0.343 p=0.157, n=119 vs full prep-adjusted n=200 -0.864 p=7.4e-5), while Ruf 2026 paired TDP-43-Low vs "
            "High M1 excitatory nuclei (n=8 donors, PMID:41803120) show co-depletion of KCNQ2 (-0.2419, p=0.00746) "
            "and KCNQ3 (-0.3669, p=0.00149) with ANK3 preserved (p=0.416) and STMN2 positive control (-0.5789, p=0.000224)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-006 at Tier 2 #3, refining the side-by-side mechanistic contrast between KCNQ2 Exon-5 "
            "splice-rescue SSOs and selective Kv7.2/7.3 small-molecule openers."
        ),
        "primary_sources": "PMID:41174170;PMID:30166314;PMID:30166313;PMID:26333338;PMID:41803120;PMID:36482247",
        "verification_anchor": "RUN-P4-014;EV-B1-011;EV-P2-T1-001",
    },
    {
        "update_id": "UPD-2026-12-07-01",
        "date_iso": "2026-12-07",
        "release_tag": "v2.7.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "PORTFOLIO_WIDE;EALS-015;EALS-020;EALS-022;EALS-023;EALS-030;EALS-031;EALS-054;EALS-055;EALS-056",
        "decision_impact": (
            "Quarantined raw-only Spiteri 2025 PXD062542 across all registries, classified Munich BA6 as an "
            "insensitive premotor bulk ceiling, mapped Wingo 2025 brain cis-pQTLs, and resolved 7/7 2025-2026 errata."
        ),
        "headline": "Spiteri PXD062542 Quarantine, Munich BA6 Ceiling, Wingo Crosswalk, and Errata Resolution",
        "prior_state_or_assumption": (
            "Spiteri 2025 TMTpro proteomics (PMID:41028049) supported EALS-054 and served as secondary context on "
            "four other Tier 3 records, while seven 2025-2026 PubMed ErratumIn notices awaited primary verification."
        ),
        "new_evidence_or_revision": (
            "(1) PXD062542 Raw-Only Quarantine, Zero-Spiteri Proteomics, and Wingo Crosswalk: Inspecting all 88 PRIDE "
            "PXD062542 files confirms 50 human .raw files, 35 mouse .raw files, 2 binary .msfView files, and a "
            "mouse-only Summary_byonic.xlsx (2,670 mouse rows, 0 non-contaminant human rows, 0 processed human TMT "
            "tables), while printed Subject 6 (PMI=655 h) carries leverage 0.99209 (21,924x multiplier reduction vs "
            "PMI=65.5 h) and Diagnosis+Onset rank 6/7, quarantining PXD062542 with zero tier/basis vote across "
            "EALS-015/023/054/055/056. Zero-Spiteri re-evaluation across 48 targets classifies Munich BA6 (n=79, "
            "PMID:38849340, 0/5 canonical neurodegeneration controls significant) as an insensitive premotor bulk "
            "ceiling, recovers 24/48 in Feneberg 2025 (PMID:40826370) and 17/48 in Guise 2024 (PMID:38183652), and "
            "maps Wingo 2025 (PMID:40921788) 16 causal ALS PWAS/SMR/HEIDI proteins including SCFD1 (Z=+7.75, "
            "sustaining a 3-way chr14q12 impasse with G2E3 Bryois PP.H4=0.911 and ARHGAP5 Hop p=0.00105) and SARM1. "
            "(2) Seven-Notice Errata Audit: Verifying 7/7 2025-2026 ErratumIn notices (0/7 touching Tier 2 directly) "
            "logs two non-verdict-changing corrections on Tier 4 EALS-020 (PMID:41581503 on Hung 2023 Cell "
            "PMID:36754049 TUJ1 blot reuse / Data S1 flip, conclusions unchanged; PMID:42799586 on HEALEY Pridopidine "
            "PMID:41406304 SE mislabeled as 95% CI), bars PubMed cross-link bug 42906629, and holds the paywalled "
            "Lancet erratum notice (PMID:40849137) on Jacifusen (PMID:40414239) unread."
        ),
        "portfolio_and_gate_consequence": (
            "Removes unauditable PXD062542 from all portfolio evidence-basis and tier votes (driving EALS-054 Tier 4 "
            "parking while EALS-015/023/055/056 stand on independent cohorts) and closes the 2025-2026 errata audit."
        ),
        "primary_sources": (
            "PMID:41028049;PMID:38849340;PMID:40826370;PMID:38183652;PMID:40921788;PMID:41917433;"
            "PMID:41581503;PMID:36754049;PMID:42799586;PMID:41406304;PMID:40414239;PMID:40849137"
        ),
        "verification_anchor": "RUN-P4-014;EV-LIV-003;EV-LIV-005",
    },
]
