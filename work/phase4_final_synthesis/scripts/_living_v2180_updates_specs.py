"""Specifications for ExploreALS v2.18.0 Living Research Log:
  - 5 atomic errata patches on UPD-2026-12-19-01, UPD-2026-12-19-05, UPD-2026-12-19-06,
    UPD-2026-12-19-07, and UPD-2026-12-18-03 (retiring unresolvable AAIC PubMed numeric ID
    43203776 while keeping BIOMIND DOI:10.1002/alz71967_000914, correcting UNITE-ALS to live
    EU CTIS temporary enrollment halt, PDB 32SR to phenolic-pyridazine A1KFL, Tear NULISA to
    open-access PMC13885121 CC BY 4.0, WRAP to 32/112 [28.6%], C9orf72 GAP to Su 2020/2021 vs
    Tang 2020, ASTRALS NCT06643481 link, and FDA INFILBRAY NDA221144 Section 5.1/6.1 wording).
  - 3 new atomic v2.18.0 entries: UPD-2026-12-19-10, UPD-2026-12-19-11, UPD-2026-12-19-12.
"""
from __future__ import annotations

V2180_ERRATA_PATCHES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-19-01",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-024;EALS-018;EALS-047;EALS-010;EALS-001;EALS-002;EALS-006;EALS-030",
        "decision_impact": (
            "Parks EALS-018 (C1q) from Tier 3 to Tier 4 alongside EALS-047 after peer-reviewed "
            "MERIDIAN completes 3/3 systemic complement failures (keeping Unproven status), logs "
            "UNITE-ALS EUCT temporary enrollment halt, DAZALS attrition, ASTRALS NCT06643481, "
            "and syncs 11 net-new plus 4 shifted CT.gov trials."
        ),
        "headline": "Dec 2026 Clinical Catalysts: MERIDIAN, UNITE-ALS Halt & C1q Tier 4 Parking",
        "prior_state_or_assumption": (
            "EALS-018 (C1q) sat in Tier 3 while MERIDIAN pegcetacoplan awaited peer-reviewed "
            "publication and late-2026 EU CTIS and ClinicalTrials.gov catalyst updates remained unsynced."
        ),
        "new_evidence_or_revision": (
            "(1) Systemic Complement Sweep & C1q Tier 4 Symmetry: Peer-reviewed MERIDIAN Phase 2 C3 "
            "results (Maragakis Dec 2026, PMID:43183117; NCT04579666, N=249: 169 pegcetacoplan vs "
            "80 placebo) confirm CAFS futility, completing 3/3 systemic complement ALS trial failures "
            "alongside ravulizumab and zilucoplan and permanently reinforcing EALS-024 exclusion. "
            "Accordingly, EALS-018 (C1q) is parked symmetrically from Tier 3 to Tier 4 beside EALS-047 "
            "(PMX 205), strictly preserving Unproven status and historical archive tables unchanged. "
            "(2) Temporary Halts, Benchmarks & Registry Sync: Erratum (RUN-P4-047): Live EU CTIS "
            "2025-522580-15-00 (UNITE-ALS, usnoflast, Zydus Therapeutics Inc., dual-registered with "
            "NCT07023835) records a Nov 6/9 2026 temporary enrollment halt across 9 Member States with "
            "75 participants continuing treatment (isTreatmentStopped=false, no EU/global end date; "
            "causality and final disposition undisclosed in EU CTIS). DAZALS open-label attrition "
            "(54.7% TEAE discontinuation; NR3C1 off-portfolio) and terminated Phase 2 ASTRALS VHB937 "
            "(NCT06643481, N=251; distinct from Phase 1 healthy-volunteer paper Feuerbach PMID:43076885) "
            "add safety and CNS IgG bounds. KA-2301 PMDA filing does not reinstate EALS-010; MAGNET "
            "confirms lithium fails to rescue UNC13A risk; DEVOTE extension NCT04729907 (N=115) and "
            "salanersen NCT07444476 calibrate IT steric ASOs on EALS-001/002/006; CNM-Au8 dates "
            "(NCT04414345, NCT05299658) sync beside EALS-030 alongside NCT07290062, NCT07987694, "
            "NCT07989228, NCT07118319, NCT07017946, NCT04654689, and NCT07268833."
        ),
        "portfolio_and_gate_consequence": (
            "Parks EALS-018 to Tier 4 Parked Watchlist beside EALS-047 (historical archive tables "
            "unchanged), reconfirms EALS-024 and EALS-010 exclusions, syncs EALS-001/002/006/018/030/047 "
            "cards, links NCT06643481 and NCT07023835, and updates clinical_trials_ledger.csv."
        ),
        "primary_sources": (
            "PMID:43183117;PMID:43076885;NCT04579666;NCT06643481;NCT07023835;NCT04729907;"
            "NCT07444476;NCT04414345;NCT05299658;NCT07290062;NCT07987694;NCT07989228;"
            "NCT07118319;NCT07017946;NCT04654689;NCT07268833"
        ),
        "verification_anchor": "RUN-P4-045;RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-19-05",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-019;EALS-053;EALS-058",
        "decision_impact": (
            "Stages Dec 2026 RCSB PDB structures 23QZ (STING agonist), 32SR (NLRP3 phenolic-pyridazine "
            "A1KFL), and 47NH (JAK1) and tightens cGAS-STING-TBK1-TIA1 polarity and safety guardrails "
            "across EALS-019, EALS-053, and EALS-058 (0 tier changes)."
        ),
        "headline": "Dec 2026 3D Structures (23QZ, 32SR, 47NH) & cGAS-TBK1-TIA1 Firewall",
        "prior_state_or_assumption": (
            "Dec 2026 RCSB PDB releases for STING1 (23QZ), NLRP3 (32SR), and JAK1 (47NH) plus new "
            "TIA1-cGAS and ER-phagy studies had not been integrated into EALS-053/058/019 bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Dec 2026 Cryo-EM/Crystal Polarity & Medchem Review: Re-verifying PDB 23QZ "
            "(STING1+cGAMP+C92, Banerjee 2026 PMID:42336656) confirms C92 blocks the STING proton "
            "channel while acting as a STING agonist, making it opposite in polarity to EALS-053 "
            "(CGAS) inhibition while tightening the autophagy boundary on EALS-058 (TBK1). Erratum "
            "(RUN-P4-047): PDB 32SR captures the human NLRP3-NEK7 complex bound to phenolic-pyridazine "
            "ligand A1KFL guiding Roche's pyridazino-indole design, distinct from the later Roche "
            "pyridazino-indole series flagged for hERG channel liability (prompting redesign); NLRP3 stays off-portfolio. "
            "PDB 47NH (1.90 A human JAK1 JH1 plus Zemprocitinib; vs 6N7A RMSD 0.806 A, Wager MPO "
            "5.411, TPSA 92.67 A^2, 0 ALS trials) anchors a bounded structural comparator for "
            "EALS-019 under whole-blood selectivity bounds. (2) TIA1 Translational Derepression vs "
            "Protective ER-Phagy: Zhao 2026 (PMID:43199567) shows ALS TIA1 p.P362L derepresses cGAS "
            "3'-UTR translation (holding global TIA1 inhibition off-portfolio while highlighting "
            "RNA-to-protein decoupling on EALS-053), balanced against PFN1-regulated protective "
            "cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009 (preprint)) and UBQLN2 mtDNA "
            "mitophagy (DOI:10.64898/2026.12.11.773339 (preprint)) on EALS-053 and EALS-058."
        ),
        "portfolio_and_gate_consequence": (
            "Stages Tier-A DS_PDB_DEC2026_IMMUNE (70 total datasets), syncs EALS-019, EALS-053, and "
            "EALS-058 cards, holds TIA1, STING1, and NLRP3 off-portfolio, and locks PMID:42336656 and PMID:43199567."
        ),
        "primary_sources": "PMID:42336656;PMID:43199567",
        "verification_anchor": "RUN-P4-045;RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-19-06",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": (
            "EALS-001;EALS-002;EALS-006;EALS-014;EALS-020;EALS-022;EALS-033;EALS-035;EALS-036;"
            "EALS-037;EALS-038;EALS-039;EALS-040;EALS-041;EALS-042;EALS-055;EALS-057;EALS-059;EALS-060;EALS-061"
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
            "(1) Cytoplasmic TDP-43 20-RBP Co-Sequestration & Secondary Reanalysis Firewall: "
            "van Zuiden Nature 2026 (PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873 "
            "(preprint); final Nature tables paywalled) identifies CELF1 among 20 co-sequestered RBPs "
            "(alphabetical list, paralog context for EALS-037), including SRSF1/2/4/5/6, CPSF7, and "
            "mature-MN PTBP2 (with HNRNPA1, HNRNPA2B1, and PTBP1 absent from the 20-RBP preprint list) "
            "across EALS-001/002/006/022 and splicing loci EALS-035 to EALS-042 and EALS-059 to "
            "EALS-061. Research Square rs-11909606 (DOI:10.21203/rs.3.rs-11909606/v1 (preprint), n=15) "
            "is a secondary reanalysis of Liu+Ruf with zero net-new donors; Kanagawa 2026 "
            "(PMID:43166555) WRC partner NCKAP1 routes as an obligate companion to EALS-055 (CYFIP2); "
            "and Corti Brain 2026 (PMID:43150867) is classified strictly as a narrative review on "
            "EALS-057. (2) PI(3,5)P2-ClC-7 GoF Flip-Side & Off-Portfolio Safety Holds: Hilton 2026 "
            "(PMID:43161380) shows PI(3,5)P2 tonically inhibits lysosomal ClC-7, linking chronic "
            "PIKfyve inhibition (EALS-020) to human dominant CLCN7 GoF p.Tyr715Cys HOD vacuolation "
            "(Nicoli 2019 PMID:31155284). Frontiers PFN1-SUN1 (DOI:10.3389/fcell.2026.2017258) stays "
            "scoped to HEK293/mouse on EALS-014; C9orf72-SMCR8 RAB5 GAP restraining RAB27A microglial "
            "sEVs (DOI:10.64898/2026.12.08.771807 (preprint); Erratum RUN-P4-047: canonical ARF GAP "
            "activity in Su 2020 PMID:32848248 and Su 2021 PMID:34145292 vs Rab8a/Rab11a GAP in "
            "Tang 2020 PMID:32303654) plus Cas12a (PMID:43190383) and dCas9-Dnmt3a "
            "(DOI:10.64898/2026.12.11.773356 (preprint)) sync on EALS-033 while holding TGFB2, "
            "TGFBR3, MOBP, CCT6A, KIF5A, and ZNHIT3 off-portfolio."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001/002/006/014/020/022/033/037/055/057 cards and 10 splicing context matrices "
            "(0 tier changes; historical archive tables unchanged) and locks cited PMIDs and DOIs."
        ),
        "primary_sources": (
            "PMID:43199574;PMID:43166555;PMID:43150867;PMID:43161380;PMID:31155284;"
            "PMID:32848248;PMID:34145292;PMID:32303654;PMID:43190383"
        ),
        "verification_anchor": "RUN-P4-045;RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-19-07",
        "date_iso": "2026-12-19",
        "release_tag": "v2.16.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-005;EALS-017;EALS-033;EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Reconciles NPTX2 strictly as a non-therapeutic biomarker watch on EALS-005, quarantines "
            "Research Square rs-11874900 on opposite-direction CHI3L1 failure, and adds WRAP "
            "preclinical-AD HDGFL2 (32/112, 28.6%) and open-access Tear NULISA firewalls (0 tier changes)."
        ),
        "headline": "Cross-Biofluid Biomarker Firewall: NPTX2, Tear NULISA & WRAP HDGFL2",
        "prior_state_or_assumption": (
            "Late-2026 synaptic NPTX2 reports, AAIC 2026 CSF HDGFL2 abstracts, Tear NULISA biomarkers, "
            "and a conflicting CSF reanalysis preprint lacked unified assay firewalls."
        ),
        "new_evidence_or_revision": (
            "(1) NPTX2 Non-Therapeutic Reconciliation & Pre-Diagnostic Plasma Null: Across staged CSF "
            "proteomics, NPTX2 is reduced in Trautwig DIA (ALS -0.3332, p=4.60e-4; C9 -0.4915) and "
            "Dellar 2024/2025 (-0.4599/-0.2566), yet prognostic utility remains unproven (Essen "
            "n=41/11 MDE80=0.97 SD; within-ALS ALSFRS-R slope correlation MDE80 |r|=0.4179; Pan 2026 "
            "UKB ST7 pre-diagnostic plasma null p=0.1890, FDR=1.00, PMID:42698373; AAIC 2026 "
            "conference abstracts only: CSF ALLFTD PMID:43183387 and blood-based BIOMIND Goossens "
            "DOI:10.1002/alz71967_000914 [PMC13879796; Erratum RUN-P4-047 retired unresolvable PubMed "
            "numeric ID 43203776]). NPTX2 stays strictly a non-therapeutic biomarker watch alongside "
            "EALS-005 and NCT01925196, paired with KIF5A hyperexcitability specificity "
            "(DOI:10.1101/2025.10.31.685813 (preprint)) and Spence 2026 TDP-43 PNA aptamer biofluid "
            "watch (DOI:10.64898/2026.12.07.26355857 (preprint)). (2) WRAP HDGFL2 LATE/AD Firewall, "
            "Tear NULISA & rs-11874900 Quarantine: Research Square rs-11874900 "
            "(DOI:10.21203/rs.3.rs-11874900/v1 (preprint)) is quarantined on opposite-direction "
            "non-replication and CHI3L1 canonical positive-control failure; open-access Tear NULISA "
            "(Demleitner 2026 PMID:43166386, PMC13885121 CC BY 4.0) is gated behind an "
            "ocular-surface/bulbar reverse-causation firewall across EALS-017/043/044/045 (with "
            "unique DIA-NN protein group Q8N608 verified on EALS-044 DPP10); and WRAP AAIC 2026 "
            "conference abstract Wong PMID:43184217 (32/112 [28.6%, rounded 29%] ever-positive "
            "individuals across 68/256 [26.6%] longitudinal CSF samples) enforces a LATE/AD TDP-43 "
            "co-pathology specificity firewall on EALS-033."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-005, EALS-017, EALS-033, EALS-043, EALS-044, and EALS-045 cards (0 tier "
            "changes; historical archive tables unchanged), links NCT01925196, backfills PMC13885121 "
            "on PMID:43166386, and retains BIOMIND DOI:10.1002/alz71967_000914."
        ),
        "primary_sources": "PMID:42698373;PMID:43183387;PMID:43166386;PMID:43184217;DOI:10.1002/alz71967_000914;NCT01925196",
        "verification_anchor": "RUN-P4-045;RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-18-03",
        "date_iso": "2026-12-18",
        "release_tag": "v2.15.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-019;EALS-030;EALS-031;EALS-033;EALS-052;EALS-054",
        "decision_impact": (
            "Installs adjacent clinical and genetic safety bounds around EALS-052 (FDA INFILBRAY "
            "Section 5.1/6.1 label, primate UGCG Tyr196, and GBA2 SPG46/Hop LoF inversion on AMBALS), "
            "EALS-019/EALS-033 (IL6R/IL6ST trials, CSF sgp130, and UKB null), and EALS-030/EALS-054 "
            "(NOPARK PD levodopa separation; 0 tier changes)."
        ),
        "headline": "Adjacent Safety Bounds: UGCG/GBA2 SPG46, IL6R/IL6ST & NOPARK Separation",
        "prior_state_or_assumption": (
            "Downstream sphingolipid (UGCG/GBA2) boundaries around EALS-052, upstream IL6R/IL6ST "
            "clinical-genetic limits beside EALS-019/EALS-033, and NOPARK's PD levodopa confounder "
            "beside EALS-030/EALS-054 had not been reconciled in the active portfolio."
        ),
        "new_evidence_or_revision": (
            "(1) Sphingolipid UGCG & GBA2 SPG46 Polarity Around EALS-052: Downstream of EALS-052 "
            "(L-Serine / LTX-002 SPTLC1 ASO NCT07660614), the Nov 18, 2026 US FDA INFILBRAY "
            "(venglustat, NDA221144, GD3 Study 1 / LEAP2MONO NCT05222906) label carries a Section 5.1 "
            "Suicidal Ideation and Behavior warning, Section 6.1 pooled adult unapproved-population "
            "counts (another venglustat formulation 15 mg/d: depression 28/362 [7.7%] vs 19/340 "
            "[label-reported 5.7%; raw 5.6%] placebo; suicidal ideation/behavior 4/362 [1%] vs 0/340; GD3 Study 1 depression "
            "2/21 [10%] vs 0/22), and Section 5.3 rat embryofetal lethality, alongside terminated "
            "MOVES-PD (NCT02906020 N=273), STAGED-PKD (NCT03523728 N=478), and AMETHIST GM2 "
            "(NCT04221451 N=75), active Fabry PERIDOT (NCT05206773 N=122, unposted), and primate "
            "UGCG Tyr196 (PDB 26QI/26QH/26QJ, Wu 2026 PMID:42649293; 0 ALS patients dosed). "
            "Critically, 52 ClinVar P/LP recessive SPG46 variants plus nominal Hop 2026 GBA2 "
            "singleton LoF risk (OR=4.41, P=0.000729; ACAT P=0.00275, PMID:41917433) invert mouse "
            "GBA2-inhibition polarity for AMBALS (NCT05959850, unposted). (2) Upstream IL6R/IL6ST "
            "Limits & NOPARK PD Confounding: Linking ALS tocilizumab NCT02469896 (N=22) and gMG "
            "LUMINESCE (NCT04963270, PMID:39862880; Wk24 MG-ADL -1.02 p=0.0120) with constrained "
            "IL6ST/ADAM17 (LOEUF 0.370/0.527), Trautwig ALS DIA CSF sgp130 (omnibus p=0.000285: "
            "C9 -0.233, sALS -0.100 p=0.0362, PMID:40375307; TMT/Dellar NS), null rs2228145 "
            "(p=0.322, PMID:34873335), Pan UKB ST7 null, and Edinburgh microglial IL6R/IL6ST loss "
            "sharpens EALS-019/EALS-033 (holding olamkicept NCT03235752 off-portfolio). NOPARK "
            "(PMID:42848371; MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009) reflects PD levodopa/COMT "
            "confounding on EALS-030/EALS-054 (NO-ALS NCT04562831 unposted; 0/4 native-peptide "
            "small-molecule ternary SIRT3 PDBs: 9KTK PMID:40454347, 8V15/8V5U, 8BBK)."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-019, EALS-030, EALS-033, EALS-052, and EALS-054 dossiers/anchors with "
            "RUN-P4-044 and RUN-P4-047 FDA Section 5.1/6.1 erratum (0 tier or historical archive changes)."
        ),
        "primary_sources": (
            "NCT07660614;NCT05222906;NCT02906020;NCT03523728;NCT04221451;NCT05206773;NCT05959850;"
            "NCT02469896;NCT04963270;NCT03235752;NCT04562831;PMID:42649293;PMID:41917433;"
            "PMID:39862880;PMID:40375307;PMID:34873335;PMID:42848371;PMID:40454347"
        ),
        "verification_anchor": "RUN-P4-044;RUN-P4-047",
    },
]

V2180_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-19-10",
        "date_iso": "2026-12-19",
        "release_tag": "v2.18.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Adds registry-native CT.gov v2 enrollment and completion-date type columns across all "
            "311 NCTs, corrects EUCT:2025-522580-15-00 (UNITE-ALS) from live EU CTIS to HALTED "
            "(temporary enrollment halt; 337 records / 336 unique protocols), and links ASTRALS NCT06643481 (0 tier changes)."
        ),
        "headline": "CT.gov Native Type Columns, Live EU CTIS UNITE-ALS Halt & Protocol Dedup",
        "prior_state_or_assumption": (
            "clinical_trials_ledger.csv omitted CT.gov v2 enrollment and completion-date type fields, "
            "EUCT:2025-522580-15-00 was summarized as a safety termination without dual-registration "
            "deduplication against NCT07023835, and ASTRALS lacked its NCT06643481 link."
        ),
        "new_evidence_or_revision": (
            "(1) Registry-Native CT.gov v2 Type Metadata & Deduplication: Added enrollment_type, "
            "primary_completion_date_type, and completion_date_type verbatim from ClinicalTrials.gov "
            "v2 across all 311 tracked NCTs (102 estimated enrollments, 111 estimated primary "
            "completion dates, and 115 estimated completion dates), displaying native ESTIMATED and "
            "ACTUAL badges even when past-due dates have not been updated by sponsors. Paired with "
            "26 international registry entries, ExploreALS tracks 337 registry records corresponding "
            "to 336 unique clinical protocols after deduplicating dual-registered UNITE-ALS "
            "(NCT07023835 / EUCT:2025-522580-15-00). (2) Live EU CTIS UNITE-ALS Audit & ASTRALS "
            "Link: Direct querying of the public EU CTIS API across all 10 tracked EUCT trials "
            "confirms EUCT:2025-522580-15-00 (usnoflast, Zydus Therapeutics Inc.) has overall status "
            "HALTED reflecting a Nov 6/9 2026 temporary enrollment halt across 9 Member States with "
            "75 continuing participants (isTreatmentStopped=false, no EU/global end date; public "
            "fields do not disclose halt causality or final disposition). Linked terminated Phase 2 "
            "ASTRALS (NCT06643481, N=251) separately from healthy-volunteer Phase 1 paper Feuerbach "
            "2026 (PMID:43076885) and added a permanent offline/live EU CTIS status guard."
        ),
        "portfolio_and_gate_consequence": (
            "Extends clinical_trials_ledger.csv with 3 native type columns, updates international "
            "trials snapshot and Explorer Clinical Trials UI (Halted amber badge + native type chips), "
            "and locks live EU CTIS parity in RUN-P4-047 (0 tier or historical archive changes)."
        ),
        "primary_sources": "NCT07023835;NCT06643481;PMID:43076885",
        "verification_anchor": "RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-19-11",
        "date_iso": "2026-12-19",
        "release_tag": "v2.18.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": (
            "EALS-001;EALS-002;EALS-012;EALS-020;EALS-031;EALS-034;EALS-046;EALS-052;"
            "EALS-056;EALS-057;EALS-058;EALS-060;EALS-062"
        ),
        "decision_impact": (
            "Completes an independent primary-source precision pass across splicing, genetics, "
            "pharmacology, and living-registry parity (ATG4B dPSI +0.215, MAJIQ uncertainty labels, "
            "Ma MOESM6, Hop Data 3/5, Farhan stages, Apilimod/MAOB/Perampanel/MIROCALS, EALS-062 Tier 4, "
            "and citation cleanup; 0 tier changes)."
        ),
        "headline": "Primary-Source Precision Pass: Splicing, Genetics, PK & Attribution Cleanup",
        "prior_state_or_assumption": (
            "Active monographs, dossiers, and living-evidence CSVs carried minor numeric, label, and "
            "attribution imprecisions flagged during an independent peer audit of v2.17.0."
        ),
        "new_evidence_or_revision": (
            "(1) Splicing, Genetics & Living-Registry Precision: Re-verified Brown 2022 MOESM11 "
            "(PMID:35197628) ATG4B EALS-034 Exon-10a deltaPSI=+0.215 (+0.2146; KD PSI 0.243, ctrl "
            "0.000) and clarified MAJIQ 'FDR' as the non-changing tail p_d_psi_0_05_per_lsv_junction "
            "alongside P(|deltaPSI|>=0.10). Corrected Ma 2022 MOESM6 (PMID:35197626) UNC13A to "
            "61/860 TDP+, 0/246 non-TDP, and 1/45 ALS/AD (62/1,151 libraries / 413 donors). Updated "
            "Hop 2026 (PMID:41917433) discovery N=82,913 (13,138 vs 69,775) and Data 3 (MOESM6) / "
            "Data 5 (MOESM8) mappings across EALS-056/057/058 plus Farhan 2019/2020 stages "
            "(PMID:31768050; Erratum PMID:31857710), ACTL6B EALS-060 missense proposed GoF and "
            "pending Roche national-phase FTO wording, and EALS-062 living_evidence_candidates.csv Tier 4 "
            "parity while preserving 0 diffs on all 10 pre-living frozen historical CSVs. "
            "(2) Pharmacology, Trial Attribution & Citation Hygiene: Clarified EALS-020 Apilimod "
            "1h Wk12 CSF/total-plasma ratio 0.00576 proxy Kp,uu (~0.72 assuming fu,p=0.008; "
            "PMID:38606777), EALS-046 Witzel 2024 NfL (PMID:37975796, Statland 2 mg n=65 "
            "NCT01786603 PMID:30192007), Schuster 2024 fast-progressor disclosure (PMID:38240416), "
            "relative PET blockade (Freedman PMID:16204711), EALS-012 acute TMS NCT03793868 "
            "(Oskarsson PMID:34008857), EALS-031 MIROCALS continuous interaction HR=1.0003/pg/mL "
            "(p=0.0011; PMID:40354799), hypothetical ANQUR mass-ceiling wording, PDB 32SR A1KFL, "
            "FDA INFILBRAY Section 5.1/6.1, WRAP 32/112 (28.6%, PMID:43184217), Tear NULISA "
            "PMC13885121 CC BY 4.0 (PMID:43166386), Su 2020/2021 (PMID:32848248; PMID:34145292) vs "
            "Tang 2020 (PMID:32303654), and BIOMIND DOI:10.1002/alz71967_000914."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs active monographs, dossiers, living CSVs, datasets_manifest.csv, and Explorer UX "
            "(competition-rank ties, compact release digest, mobile filters, Print/Cite Report label) "
            "with 0 tier changes and 0 diffs on all 10 pre-living frozen historical CSVs."
        ),
        "primary_sources": (
            "PMID:35197628;PMID:35197626;PMID:41917433;PMID:31768050;PMID:31857710;PMID:38606777;"
            "PMID:37975796;PMID:30192007;PMID:38240416;PMID:16204711;PMID:34008857;PMID:40354799;"
            "PMID:43184217;PMID:43166386;PMID:32848248;PMID:34145292;PMID:32303654;NCT01786603;NCT03793868"
        ),
        "verification_anchor": "RUN-P4-047",
    },
    {
        "update_id": "UPD-2026-12-19-12",
        "date_iso": "2026-12-19",
        "release_tag": "v2.18.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-001;EALS-002;EALS-033",
        "decision_impact": (
            "Ingests 7 verified 2025-2026 ALS biology studies and preprints (UNC13A, STMN2, C9orf72 "
            "repeat RNA, cryptic circRNAs, TARDBP) plus 5 net-new ClinicalTrials.gov ALS trials "
            "(NCT03488524, NCT07396818, NCT07703462, NCT07834450, NCT07922031) with 0 tier changes."
        ),
        "headline": "Dec 2026 Horizon Watch: 7 Verified ALS Papers & 5 Net-New CT.gov Trials",
        "prior_state_or_assumption": (
            "Seven late-2025 to Dec 2026 UNC13A, STMN2, C9orf72, and TDP-43 papers/preprints plus "
            "five ALS ClinicalTrials.gov records had not yet been locked in ExploreALS."
        ),
        "new_evidence_or_revision": (
            "(1) Seven Verified UNC13A, STMN2, C9orf72 & TDP-43 Studies: On EALS-001 (UNC13A), "
            "Gao et al. Brain 2025 (PMID:40682810, UK Biobank 490,331 individuals / 701 C9orf72 "
            ">100-repeat carriers) quantifies population risk and UNC13A genotype modification, "
            "He et al. 2026 (Eur J Neurol, PMID:42223334, 1,533 Chinese ALS cases vs 1,405 controls) "
            "identifies two independent UNC13A haplotype blocks shaping severity and survival, and "
            "Dattilo et al. 2026 (DOI:10.64898/2026.09.17.752342 (preprint)) catalogs TDP-43-induced "
            "cryptic circular RNAs in human neuronal models and postmortem ALS/FTD. On EALS-002 "
            "(STMN2), Deng et al. J Cell Biol 2025 (PMID:41171096) shows soluble-tubulin binding "
            "stabilizes STMN2 against ubiquitin-proteasome turnover, Chaudhary & Yao 2026 "
            "(DOI:10.64898/2026.10.27.762172 (preprint); secondary donor-aware reanalysis of "
            "GSE126542 with 0 net-new donors) corroborates nuclear TDP-43-linked STMN2 loss, and "
            "Crowley et al. 2026 (DOI:10.64898/2026.12.16.26369319 (preprint)) maps 86 TARDBP coding "
            "variants. On EALS-033, Liu et al. Neuron 2026 (PMID:41643661) shows C9orf72 repeat RNA "
            "drives transcriptional repression via genome-wide DNA:RNA hybrid G-quadruplexes. "
            "(2) Five Net-New ClinicalTrials.gov ALS Trials: Locked Phase 2 CENTAUR OLE AMX0035 "
            "(NCT03488524, actual N=90, completed with results), Phase 1/2 Kamlanoflast "
            "(NCT07396818, not yet recruiting, estimated N=40), Phase 1/2 n-Lorem TARDBP ASO "
            "(NCT07703462, enrolling by invitation, estimated N=1), Phase 2 CORTEX-ALS "
            "cyclophosphamide (NCT07834450, not yet recruiting, estimated N=60), and Phase NA "
            "Alsum30 pilot (NCT07922031, not yet recruiting, estimated N=15) as external watches."
        ),
        "portfolio_and_gate_consequence": (
            "Expands verified_citations_lock.json to 1,288 PMIDs, 1,179 canonical lowercase DOIs, "
            "and 311 CT.gov NCTs (337 registry records / 336 unique protocols), appending contextual "
            "notes to EALS-001, EALS-002, and EALS-033 with 0 tier or verdict changes."
        ),
        "primary_sources": (
            "PMID:40682810;PMID:42223334;PMID:41171096;PMID:41643661;"
            "DOI:10.64898/2026.09.17.752342;DOI:10.64898/2026.10.27.762172;DOI:10.64898/2026.12.16.26369319;"
            "NCT03488524;NCT07396818;NCT07703462;NCT07834450;NCT07922031"
        ),
        "verification_anchor": "RUN-P4-047",
    },
]
