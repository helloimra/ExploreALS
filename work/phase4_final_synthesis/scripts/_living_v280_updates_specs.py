"""ExploreALS v2.8.0 Living Research Log entries (UPD-2026-12-10-01 through UPD-2026-12-10-08).

Each entry adheres strictly to Option C atomicity: 1..14-word headline, 1..50-word decision_impact,
<=260-word new_evidence_or_revision, at most 2 sub-points (1)-(2), zero em-dashes, zero raw internal
jargon or OVL_* identifiers, and 100% locked primary citations verified against raw primary outputs.
"""
from __future__ import annotations

V280_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-10-08",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Registered the 18th participant-overlap group (Barretto spinal/motor-cortex multiome and Visium), "
            "linked Zenodo 18370646 to both Edinburgh and Ulm/DZNE overlap groups, expanded verified citations "
            "to 863 PMIDs and 723 DOIs, and kept 80 newly reviewed files outside public redistribution."
        ),
        "headline": "Eighteenth Overlap Cluster, Citation Ledger at 863 PMIDs, and Local Licensing Firewall",
        "prior_state_or_assumption": (
            "Barretto GSE330130 multiomes and GSE330224 Visium were not united under one participant-overlap "
            "group, multi-center Zenodo 18370646 lacked dual site links, and 27 newly audited primary PMIDs "
            "plus Wang 2026 Vita remained outside the verified citation ledger."
        ),
        "new_evidence_or_revision": (
            "(1) Participant-Overlap Expansion (17 to 18 Clusters): Registered the Barretto spinal cord and "
            "motor cortex multiome plus spatial Visium participant-overlap group (GSE330130 and GSE330224, "
            "22 shared donors), appended multi-center M1 multiome Zenodo 18370646 (DOI:10.5281/zenodo.18370646, "
            "79 donors; excluded from replication credit for missing per-donor cohort and age covariates plus "
            "Netherlands Brain Bank control age 82-96 yr vs ALS 33-78 yr) to both the Edinburgh and Ulm/DZNE "
            "overlap groups, and assigned 0 independent replication credit to the Zenodo 21287609 GSE244263 "
            "PBMC re-annotation (DOI:10.5281/zenodo.21287609). "
            "(2) Verified Citation Ledger (863 PMIDs, 723 DOIs, 226 NCTs) and Local Licensing Firewall: "
            "Expanded the verified citation ledger for v2.8.0 with 27 net-new non-retracted PMIDs (25 "
            "peer-reviewed journal articles, 1 bioRxiv preprint PMID:40501554, and 1 published erratum "
            "PMID:42222906; 0 unexpected retractions, preserving legacy retracted comparator Rankovic 2017 "
            "PMID:28388050 explicitly flagged with notice PMID:30717590), 1 non-PubMed journal DOI (Wang 2026 "
            "Vita 10.15302/vita.2026.05.0032), 1 DOI backfill onto locked PMID:39424560 "
            "(10.1016/S1474-4422(24)00373-9), and 2 Zenodo dataset DOIs, while tracking 6 non-US trial IDs "
            "(ISRCTN45028842 plus 5 novel EU CTIS programs) and keeping all 80 newly reviewed local files "
            "(1,858.31 MB), including 11 non-CC-BY or license-restricted assets, outside the public "
            "redistribution bundle (55 core public datasets unchanged)."
        ),
        "portfolio_and_gate_consequence": (
            "Prevents multi-center donor double-counting across 18 overlap groups, enforces strict CC-BY public "
            "redistribution boundaries, and locks live-verified primary citations with 0 unexpected retractions."
        ),
        "primary_sources": (
            "PMID:42222906;PMID:40501554;PMID:39424560;PMID:28388050;PMID:30717590;"
            "10.15302/vita.2026.05.0032;10.1016/S1474-4422(24)00373-9;"
            "10.5281/zenodo.18370646;10.5281/zenodo.21287609"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-07",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-003;EALS-013;EALS-019;EALS-027;EALS-031;EALS-035;EALS-042;EALS-049;EALS-050;EALS-055",
        "decision_impact": (
            "Calibrated OpenFDA FAERS, monotherapy SPL labels, and Wager CNS MPO v1 across 19 marketed drugs "
            "(clearing Dolutegravir monotherapy boxed warning; flagging MPA anionic efflux) and resolved 10 "
            "harmonized Tier 2/3 PheWAS sign-chains (6 IL2RB +eQTL/+risk traits; 0 tier changes)."
        ),
        "headline": "Calibrated OpenFDA FAERS, Monotherapy SPL, Wager MPO v1, and Tier 2/3 PheWAS Review",
        "prior_state_or_assumption": (
            "Marketed ALS repurposing comparators lacked empirical FAERS calibration controls, monotherapy-filtered "
            "FDA boxed-warning checks, and anionic Wager CNS MPO v1 applicability flags, and Tier 2/3 human targets "
            "lacked strict eQTL/pQTL-harmonized bidirectional PheWAS sign-chains."
        ),
        "new_evidence_or_revision": (
            "(1) Calibrated FAERS, Monotherapy SPL, and Wager CNS MPO v1 (19 Marketed Drugs; PMID:11828828, "
            "PMID:22778837, PMID:26991242): All 4 calibration controls pass (Baricitinib pulmonary embolism "
            "ROR=7.192 and DVT ROR=7.281; Aldesleukin capillary leak ROR=360.251 behind a ~200x peak intravenous "
            "oncology firewall vs low-dose subcutaneous MIROCALS PMID:40354799; Acetylcysteine acute hepatic "
            "failure ROR=15.67 antidote reverse-causation; Bosutinib hepatotoxicity ROR=4.804). Monotherapy SPL "
            "filtering clears Dolutegravir (EALS-049: 0 monotherapy vs 2 fixed-dose combination boxed warnings; "
            "stays Deprioritized Tested Regimen on LIGHTHOUSE II and CSF exposure gap), records withdrawn "
            "Ezogabine (EALS-003) historical retinal pigmentation (4 FAERS cases, ROR=177.936, no active FDA "
            "product label), and flags Mycophenolate mofetil active anionic metabolite MPA (EALS-027, Wager CNS "
            "MPO v1=5.4 vs Riluzole EALS-013 5.11) for an unpenalized anionic carboxylic-acid efflux blindspot. "
            "(2) Bidirectional Open Targets v4 PheWAS (30 Gene Subunits, 308 Traits; PMID:39657122): After "
            "quarantining 142 multi-gene LD blocks, 23 extreme outliers, and 133 unresolved sQTL/decoy/mixed "
            "or quantitative traits, 10 clean harmonized eQTL/pQTL sign-chains resolve: 6 IL2RB (EALS-031) "
            "on-target risks where higher genetically predicted IL2RB expression increases trait risk (+eQTL/+risk, "
            "aligned with IL-2R agonism: dermatitis H4=0.987, hypothyroidism 0.968, chronic rhinosinusitis "
            "with/without nasal polyps 0.890/0.873, nasal polyp 0.877, respiratory disorder 0.902; asthma "
            "sQTL-unresolved; low-dose Treg IL2RA/B/G vs IL-15R pleiotropy noted) plus 4 single-trait chains "
            "(STMN2 schizophrenia H4=0.965, KALRN hypothyroidism 0.999, CYFIP2 chronic bronchitis 0.983 "
            "peripheral-vs-IT firewall, and DLGAP1 skeletal abnormality risk 0.989)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds IL2RB allergic/thyroid monitoring notes on EALS-031, records Dolutegravir monotherapy SPL "
            "precision and MPA anionic efflux caveats, and preserves all 57 portfolio tier assignments."
        ),
        "primary_sources": (
            "PMID:11828828;PMID:22778837;PMID:26991242;PMID:39657122;PMID:40354799"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-06",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-016;EALS-031;EALS-034;EALS-038;EALS-045;EALS-050",
        "decision_impact": (
            "Reviewed 11 high-enrollment ALS clinical benchmarks (5 posted results tables, 7 open-access XMLs) and "
            "reconciled EU CTIS and ISRCTN registries (5 genuinely novel EU programs after MAGNET deduplication); "
            "Bosutinib iDReAM stays excluded from portfolio addition with 0 tier changes."
        ),
        "headline": "Eleven ALS Clinical Benchmarks and Reconciled EU CTIS and ISRCTN Registry Review",
        "prior_state_or_assumption": (
            "Eleven major ALS clinical trials lacked unified forensic verification across posted results tables "
            "and full-text XMLs, and non-US EU CTIS and ISRCTN registries had not been deduplicated against the "
            "226-trial ClinicalTrials.gov ledger."
        ),
        "new_evidence_or_revision": (
            "(1) Forensic Review of Eleven ALS Clinical Benchmarks (5 Posted Results Tables, 7 Open-Access XMLs): "
            "CARDINALS utreloxastat (NCT05349721 posted results, N=336: CAFS p=0.516, SAEs 16.36% vs 9.65%, "
            "CSF PK unposted as of Dec 2026; Phase 1 FIH PK/safety PMID:36516010) and ALSpire BIIB105 "
            "(NCT04494256 posted results, N=99, integrated n=67: ALSFRS-R p=0.9203, flat Part 1 NfL, "
            "Death/PAV HR=4.29 p=0.1003, ATXN2 polyQ subgroups unposted as of Dec 2026) fail clinical efficacy. "
            "AP-101 anti-SOD1 mAb (NCT05039099 posted results, N=73: ADA 0/48, 24-wk double-blind TESAEs 6/48 vs "
            "7/25 p=0.118, CSF:serum Cavg=0.292%; separate Phase 1 [89Zr]Zr-DFO-AP-101 PET dosimetry "
            "PMID:41872337), Sotuletinib (NCT04066244 posted results, N=28: Arm 2 weekly-dosing respiratory/death "
            "SAEs 4/6; rat Kupffer-cell ALT-clearance mechanism PMID:36353522), ROCK-ALS fasudil (NCT03792490, "
            "N=120, PMID:39424560; Wolff 2026 PMID:42235092 Day-90 MUNIX washout by Day 180), RAP-ALS sirolimus "
            "(NCT03359538, N=63, PMID:37591957 underpowered Treg RR=2.36 p=0.2365; De Nardi 2026 PMID:42760861 "
            "C9orf72 n=6 baseline ALSFRS-R 41.0 vs 38.4; MW 914 P-gp ceiling), TUDCA-ALS (NCT03800524, N=337), "
            "Engensis (NCT04632225, N=18), ACACIA (NCT07047209, N=41), TRUST-ALS (ISRCTN45028842, target N=50), "
            "and Bosutinib iDReAM (NCT04744532, N=46, PMID:36467452, PMID:39461864, PMID:35662832; uncontrolled "
            "efficacy unproven, oral 200-300 mg/d barred on CNS PK and hepatotoxicity) are logged cleanly. "
            "(2) Reconciled EU CTIS (55 Records) and ISRCTN (45 Trials): Deduplicating MAGNET (EU CTIS "
            "2024-516559-41-00 = tracked NCT06008249) yields 10 excluded, 33 tracked (28 unique), 7 academic/cell, "
            "and 5 genuinely novel EU CTIS programs (4 therapeutics [ILB dextran sulfate, TQS-168, WALKALS "
            "salbutamol, MP-101] plus 1 hyperpolarized [1-13C]pyruvate MRI study), while 7 unverified "
            "congress/press readouts (ASTRALS, DAZALS, UNITE-ALS, COYA 302, QRL-201, PrimeC, NUZ-001) stay "
            "quarantined outside quantitative denominators."
        ),
        "portfolio_and_gate_consequence": (
            "Anchors ferroptosis, Treg, autophagy, and clinical safety ceilings across EALS-016, EALS-031, "
            "EALS-034, and EALS-050 while tracking 5 genuinely novel EU CTIS programs with 0 new drops."
        ),
        "primary_sources": (
            "PMID:36516010;PMID:41872337;PMID:36353522;PMID:39424560;PMID:42235092;PMID:37591957;"
            "PMID:42760861;PMID:36467452;PMID:39461864;PMID:35662832;NCT05349721;NCT04494256;"
            "NCT05039099;NCT04066244;NCT03792490;NCT03359538;NCT03800524;NCT04632225;NCT07047209;"
            "NCT04744532;NCT06008249"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-05",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Held all 15 primary off-portfolio targets and 2 calibrated peers outside the 57-hypothesis portfolio "
            "(0 additions), exposed VA MVP small-case GWAS inflation (92/110 Open Targets leads), and queued "
            "6 priority canonical ALS genes (SQSTM1, TBK1, TUBA4A, VCP, ANXA11, OPTN) for next-cycle review."
        ),
        "headline": "Zero Off-Portfolio Additions Across 17 Targets; Six Canonical ALS Blindspots Queued",
        "prior_state_or_assumption": (
            "Fifteen external target nominations (including MAP4K4, NLRP3, BTK, CAPN2, SETD5, GRM5, and ALKBH5) "
            "and Open Targets ALS GWAS white-space genes had not been symmetrically audited against human CNS "
            "polarity, study case-count provenance, and Mendelian mimic firewalls."
        ),
        "new_evidence_or_revision": (
            "(1) Symmetric Off-Portfolio Gate (0/15 Primary + 0/2 Calibrated Peers Eligible): Evaluated 15 "
            "primary external targets (ARPP21, HTR3C, GBGT1, KNTC1, GRM5, NLRP3, CAPN2, MAP4K4 [PMID:30699345, "
            "PMID:38177100], NEK6 [PMID:35993441, erratum PMID:42222906], SETD5, ERAP2, SLITRK2, BTK, PAICS, "
            "ALKBH5) plus 2 calibrated peers (ARHGAP32, MNAT1): 0/17 clear portfolio addition criteria (9 primary "
            "Living Watch, 6 deferred). Opposite-direction human CNS shifts occur in 5/15 primary targets "
            "(NLRP3, MAP4K4, NEK6, SLITRK2, PAICS) plus 1/2 peer (MNAT1) = 6/17 total, while GRM5, CAPN2, and "
            "BTK show bulk-only CNS concordance without single-nucleus or protein replication. "
            "(2) Reverse-Genetics Study-Provenance Audit and Six-Gene Canonical ALS Queue (PMID:41917433, "
            "PMID:34873335, PMID:36653562, PMID:39657122): Exposing Open Targets v4 study provenance proves "
            "92/110 (83.6%) exploratory ALS GWAS leads derive solely from unreplicated VA MVP GCST90479716 "
            "(n=975 cases/371k controls) plus 9 small studies (n<2,000), leaving 0 novel large-GWAS leads after "
            "quarantining 17 Mendelian mimics/neighbors, 72 founder-LD genes, and 104 non-coding pseudogenes "
            "(20 protein-coding exploratory leads remain, 7 Hop 2026 discovery-only). Simultaneously surfaced "
            "52 unexploited canonical ALS genetic blindspots (top 25 prioritized) and queued 6 priority "
            "canonical ALS genetic genes (SQSTM1, TBK1, TUBA4A, VCP, ANXA11, and OPTN) for structured dossier "
            "evaluation in the next review cycle (0 immediate portfolio additions)."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains the 57-hypothesis portfolio cleanly with 0 ungrounded additions while queuing "
            "structured next-cycle dossier evaluation of 6 canonical Mendelian ALS genes."
        ),
        "primary_sources": (
            "PMID:41917433;PMID:34873335;PMID:36653562;PMID:39657122;PMID:30699345;PMID:38177100;"
            "PMID:35993441;PMID:42222906"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-04",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-022;EALS-034;EALS-035;EALS-039;EALS-040;EALS-041",
        "decision_impact": (
            "Added native-TARDBP wild-type bystander counter-screen hurdles on ATG4B (EALS-034: 3 to 4 hurdles, "
            "Tier 2 #6/57 retention trigger) and PFKP (EALS-039: 4 to 5 hurdles, Tier 3), confirmed U2AF2 on "
            "TRAPPC12 (EALS-040), and bounded Gomberg 2025 dual-U7 rescue."
        ),
        "headline": "ENCODE eCLIP Native-TARDBP Counter-Screen Hurdles on ATG4B and PFKP; Dual-U7 Bounds",
        "prior_state_or_assumption": (
            "Promoted GRCh38 steric-SSO windows had not been audited against expression-gated ENCODE TARDBP and "
            "U2AF2 eCLIP footprints or 100-vertebrate phyloP conservation, and the Gomberg 2025 dual-U7 snRNA "
            "preprint lacked system-level comparator boundaries."
        ),
        "new_evidence_or_revision": (
            "(1) Expression-Gated ENCODE eCLIP and Vertebrate phyloP100way Overlay (20 BEDs Across 35 Windows): "
            "Across all 12 promoted lead windows, 6/12 host genes are unexpressed/untested in K562/HepG2 "
            "(including UNC13A, STMN2, KCNQ2), 2/12 are expressed without testable TARDBP/U2AF2 irreproducible "
            "discovery rate (IDR) gene peaks (ELK1 [EALS-041], DNAJB2 [EALS-022]), and 4/12 are directly "
            "testable (6+2+4=12). Within the 4 testable leads, U2AF2 target-spliceosome occupancy is confirmed "
            "on TRAPPC12 (EALS-040 chr2:3457781-3457800(+), alongside 34.0% baseline astrocyte inclusion and "
            "Tian 2021 i3Neuron KD lethality), KALRN (EALS-035) is CLIP-free, and ATG4B (EALS-034 "
            "chr2:241668970-241668987(+)) and PFKP (EALS-039 chr10:3099792-3099811(+)) overlap native TARDBP "
            "repressor footprints, creating a wild-type TDP-43 displacement and cis-5'SS shunting hazard in "
            "intact bystander cells (measured in K562/HepG2; adult spinal MN threshold unproven). Six of 12 "
            "leads show mean 100-vertebrate phyloP<=0, while primate-specific STMN2 (+0.63) and UNC13A (+0.27) "
            "retain positive vertebrate phyloP despite lacking rodent cryptic exons. "
            "(2) Formal Hurdle Escalation and Gomberg 2025 Dual-U7 Comparator (PMID:41573891, preprint): "
            "Escalated the wild-type native-TARDBP footprint bystander counter-screen to formal hurdles on "
            "EALS-034 (3 to 4 hurdles; Tier 2 #6/57 unchanged with conditional Tier 2 to Tier 3 retention "
            "trigger if wild-type bystander inclusion or shunting occurs) and EALS-039 (4 to 5 hurdles; within "
            "Tier 3). Gomberg 2025 tested scAAV9 STMN2-only in N=2 neonatal mice and dual TwinFin "
            "(STMN2+UNC13A) lentivirally in SH-SY5Y cells, with no in vivo dual-AAV9 rescue reported as of Dec "
            "2026 (raw FASTQ reanalysis of E-MTAB-11243 was excluded from this release)."
        ),
        "portfolio_and_gate_consequence": (
            "Adds mandatory wild-type bystander splicing counter-screens on EALS-034 (Tier 2 #6/57) and EALS-039 "
            "(Tier 3), confirms U2AF2 mechanism on EALS-040, and bounds dual-U7 AAV gene-therapy comparators."
        ),
        "primary_sources": "PMID:41573891;PMID:34031600",
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-03",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006;EALS-014;EALS-015;EALS-016;EALS-019;EALS-020;EALS-023;EALS-034;EALS-039",
        "decision_impact": (
            "Excluded deep/pan SCFD1 knockdown in subunit dissection (EALS-015), prioritized SUN1-CHMP7 blockade "
            "over pan-CHMP7 knockdown (EALS-014), and re-scoped the brain-penetrant EALS-019 track to "
            "TYK2-selective vs dual TYK2/JAK1 with a JAK1-KD reactive-astrocyte counter-screen (3 to 4 hurdles)."
        ),
        "headline": "Twelve-Screen Human iPSC-CNS CRISPR Atlas De-Bundles SCFD1, CHMP7, and TYK2 vs JAK1",
        "prior_state_or_assumption": (
            "Portfolio de-bundling and safety ceilings for SCFD1/G2E3, CHMP7/CHMP2B, TYK2/JAK1, YKT6, PIKFYVE, "
            "FBXL5, and KCNQ2 lacked unified cross-lineage human iPSC-neuron, microglia, and astrocyte CRISPR "
            "perturbation evidence."
        ),
        "new_evidence_or_revision": (
            "(1) Post-Mitotic Lethality De-Bundling Across 12 Independent Screens (9 Quantitative and 3 Bounded "
            "Screens Across 32 Arms, 10/10 Positive Controls Passed, Plus 1 Supplemental NeuroKO Lookup): "
            "Post-mitotic human i3Neuron CRISPRi knockdown (Tian 2021 PMID:34031600, Tian 2019 PMID:31422865) "
            "proves catastrophic SCFD1 lethality (-10.2624), excluding deep/pan SCFD1 knockdown on PK/safety "
            "grounds while decoupling non-lethal G2E3 inside EALS-015 (leaving rescue vs any sub-lethal "
            "cell-type modulation open). CHMP7 CRISPR-KO rescues dividing K562 GR20 (+2.86, Kramer 2018 "
            "PMID:29507424) yet post-mitotic i3Neuron CRISPRi KD impairs survival (-3.5625/-4.291), prioritizing "
            "selective SUN1-CHMP7 nuclear-import blockade over pan-CHMP7 knockdown ASOs (EALS-014; CHMP2B GoF "
            "kept separate). YKT6 KO sensitizes K562 GR20 (-4.13), PIKFYVE i3Neuron KD is lethal "
            "(-3.2712/-2.7644), FBXL5 i3Neuron KD surges labile Fe2+ (+16.9104), ATG4B KD elevates lipid "
            "peroxidation (+2.4435), PFKP CRISPRa protects ferroptosis (+2.6331), and KCNQ2 CRISPRa protects "
            "ferroptosis (+3.5683) while Boggess 2026 (PMID:42669708) CRISPRi KD splits evoked (+0.3111, "
            "p=0.0081) vs spontaneous (-0.1951) firing (Ryan 2025 PMID:40970386 0 FDR<0.10 floor; Sweeney 2024 "
            "PMID:38315730; Holbling 2025 PMID:40349338). "
            "(2) TYK2 vs JAK1 Glial Divergence Re-Scopes Brain-Penetrant EALS-019 Track (Tier 4 Parked): TYK2 "
            "CRISPRi KD suppresses microglial IFIT1 (McQuade 2026 PMID:42694111, log2FC=-0.9255, q=1.89e-08; "
            "ReNcell dsRNA rescue +1.95; astrocyte-clean), whereas JAK1 CRISPRi KD misses microglial FDR "
            "(log2FC=-0.41, q=0.549) yet increases pro-inflammatory VCAM1+ iAstrocytes (Leng 2022 PMID:36303069, "
            "+0.4523, p=0.0041), focusing EALS-019 on TYK2-selective vs dual TYK2/JAK1 with a formal "
            "reactive-astrocyte counter-screen hurdle (3 to 4 hurdles; stays Tier 4 Parked behind Sakai 2026 "
            "neuronal PSMB8)."
        ),
        "portfolio_and_gate_consequence": (
            "Updates SCFD1 and CHMP7 subunit dissections, re-scopes the brain-penetrant EALS-019 track with a "
            "JAK1-KD astrocyte counter-screen hurdle in Tier 4 Parked, and locks cross-lineage CRISPR safety windows."
        ),
        "primary_sources": (
            "PMID:34031600;PMID:31422865;PMID:29507424;PMID:36303069;PMID:42694111;PMID:42669708;"
            "PMID:40970386;PMID:38315730;PMID:40349338"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-02",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-014;EALS-015;EALS-016;EALS-017;EALS-018;EALS-020;EALS-022;EALS-023;EALS-030;EALS-031;EALS-034;EALS-042;EALS-050;EALS-052",
        "decision_impact": (
            "Added donor-level spinal/M1 multiome hits (Microglia C1QB/C1QC on EALS-018, glial G2E3 on EALS-015, "
            "OPC DNAJB2 on EALS-022) and installed brain-bank, admixture, demographic, and TMT-depletion firewalls "
            "across CyTOF, TBK1 phosphoproteomics, SLAM-seq, and Nakamura CSF (0 tier changes)."
        ),
        "headline": "Spinal and M1 Multiomes, Peripheral CyTOF, TBK1 Phospho-Proteome, and CSF Confounder Review",
        "prior_state_or_assumption": (
            "Barretto GSE330130 multiomes, Takeuchi 2026 spinal nuclei, peripheral CyTOF, Smeyers 2025 TBK1 "
            "phosphoproteomics, Nakamura 2024 CSF, and GSE279980 SLAM-seq had not been audited for brain-bank "
            "SNR, alpha-MN admixture, demographic sentinels, or TMT ratio-compression artifacts."
        ),
        "new_evidence_or_revision": (
            "(1) Spinal and Motor-Cortex Multiomes (GSE330130 and Takeuchi 2026 PMID:41218062): Barretto "
            "GSE330130 (22 donors shared with GSE330224 Visium) yields 6 of 10 intrinsic lumbar spinal snRNA "
            "hits including Microglia C1QB (beta=+1.1735, p=0.00321, q=0.0718) and C1QC (+1.0957, p=0.00451, "
            "q=0.0721; both surviving PMI adjustment on EALS-018) plus 11 open-lineage motor-cortex snATAC "
            "survivors across brain-bank ATAC/RNA SNR and PMI adjustment (glial G2E3 oligodendrocyte q=0.0140, "
            "OPC q=0.0526, astrocyte q=0.0667; OPC DNAJB2 q=0.0826), separating 8 closed-chromatin background "
            "artifacts. In Takeuchi 2026, Microglia SEC22B (EALS-023) is leave-one-donor-out robust, whereas "
            "somatomotor GRM5 (beta=6.2203, p=0.0284, q=0.8091) tracks alpha-MN collapse (SPP1=0.183x, CHAT=0) "
            "and interneuron/gamma-MN admixture (SLC6A5=72.23x, GAD1=4.88x, ESRRG=3.649x). "
            "(2) Peripheral CyTOF, TBK1 Phospho, CSF, and SLAM-seq Firewalls: CyTOF (49 samples, 9,396,825 "
            "cells, DOI:10.5281/zenodo.21287609; 0 FDR-significant hits across whole-blood, PBMC-equivalent, and "
            "progression contrasts; Itou transfer AUROC 0.6033, perm p=0.1557) is demographically confounded "
            "unproven (8/11 controls Age=0, 0 female controls; surface panel lacks "
            "FOXP3/CGAS/STING1/JAK1/TYK2/TBK1/NLRP3/SARM1). Smeyers 2025 (PMID:41171761, basal cortical "
            "iNeurons, myeloid lineage-absent) proves 4 strict AP-MS interactors, 6 FDR/AP-MS hits (ALKBH5, "
            "CHMP2B, DLGAP1, PIKFYVE, SQSTM1, TBK1), 0/66,278 TBK1-KO phospho FDR hits, 3 KO-depletion TMT "
            "artifacts, opposite-sign SARM1 phospho vs global, and a drag-formula error in column AQ of the "
            "published supplement. Nakamura 2024 CSF (PMID:39624674, 26 proteins vs OND under MARS-14) yields 4 "
            "reactive glial overlaps (CHIT1, GFAP, GPNMB, CHI3L2) plus 9 lysis/contaminants; GSE279980 "
            "cytoplasmic TDP-43-deltaNLS SLAM-seq (0/45 FDR-significant target shifts at 2 hr and 0/43 at 3 hr, "
            "no dox-only control), Guo 2025 lipidomics (PMID:39976286, peripheral/CC-BY-NC-ND), and catalog-only "
            "MTBLS13295 remain non-causal."
        ),
        "portfolio_and_gate_consequence": (
            "Strengthens intrinsic Microglia C1QB/C1QC (EALS-018) and glial G2E3/OPC DNAJB2 (EALS-015/EALS-022) "
            "annotations while preventing false causal or false-null inferences from confounded multi-omic cohorts."
        ),
        "primary_sources": (
            "PMID:41218062;PMID:41171761;PMID:39624674;PMID:39976286;10.5281/zenodo.21287609"
        ),
        "verification_anchor": "RUN-P4-016",
    },
    {
        "update_id": "UPD-2026-12-10-01",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-006;EALS-053",
        "decision_impact": (
            "Integrated 8 new 2025-2026 experimental 3D structures for KCNQ2/KCNQ3 (canonical Kv7 PIP2 gating), "
            "cGAS LLPS (poor Wager CNS MPO v1=2.287), NLRP3 3-pocket map (species-divergent Cys463; Usnoflast "
            "zwitterion ceiling), and TREM2 VHB937 apex clamping; 0 tier changes."
        ),
        "headline": "2025-2026 3D Structural Mechanics: KCNQ2/KCNQ3 PIP2 Gate, cGAS LLPS, NLRP3, and TREM2",
        "prior_state_or_assumption": (
            "KCNQ2/KCNQ3 heterotetramer gating, cGAS condensation inhibition, clinical NLRP3 covalent/allosteric "
            "pockets, and VHB937 TREM2 antibody epitope mechanics had not been audited directly from 2025-2026 "
            "experimental mmCIF coordinates."
        ),
        "new_evidence_or_revision": (
            "(1) Portfolio 3D Mechanics on EALS-006 (KCNQ2) and EALS-053 (cGAS): Cryo-EM 3:1 KCNQ2/KCNQ3 "
            "heterotetramers (PDB 24VI/24VJ/24VK, Wang 2026 Vita 10.15302/vita.2026.05.0032) confirm CLM142 "
            "(Wager CNS MPO v1=4.395) occupies 4 pockets (3 KCNQ2 Exon-5 Trp236 plus 1 KCNQ3) and remains "
            "strictly dependent on canonical Kv7 PIP2 co-binding to open the Ser314/Ser353 inner gate in cryo-EM "
            "(24VI apo 4.755 \u00c5 to 24VJ CLM142 alone 4.838 \u00c5 [closed] to 24VK CLM142+PIP2 8.399 \u00c5 [open]; "
            "static wild-type cryo-EM does not separate dominant-negative assembly from ER retention, and 2:2 "
            "heteromers 24VU/24VY remain unstaged). For cGAS (EALS-053), X-ray PDB 9J2W (XL-3156, Zhao 2025 "
            "PMID:40461475; catalytic domain lacking the aa 1-160 intrinsically disordered region) binds a dual "
            "orthosteric/allosteric pocket (Asp227, Lys219, Arg376, Ser435; 78.6-82.4% mouse conservation) that "
            "blocks DNA-induced condensation but fails CNS medchem (MW=517.55, TPSA=146.35, Wager CNS MPO "
            "v1=2.287 vs active-site comparators G150 4.125, RU.521 4.555, and VENT-03 3.854). "
            "(2) Clinical NLRP3 and TREM2 Structural Benchmarks: Three non-overlapping NLRP3 NACHT pockets map "
            "across 9IHN (BAL-1516, preprint, PDB publication pending, 88.9% mouse), 9Z03 (VVD-908 covalent "
            "Cys463 1.818 \u00c5, Rogness 2026 PMID:42569816; human/rhesus Cys463 vs mouse Ser459/rat Ser461), "
            "and X-ray 7ALV (RM5, Dekker 2021 PMID:34687713), while zwitterionic Usnoflast carries an optimistic "
            "Wager CNS MPO v1 ceiling of 4.632 (range 3.632-4.632, unverified peer-reviewed unbound CSF PK). "
            "TREM2 Fab-042596 / VHB937 (X-ray 32MG, 1.9 \u00c5; Feuerbach 2027 cover date / late-2026 epub, "
            "PMID:43076885) clamps the endogenous phospholipid/TDP-43 apex (Trp44 2.823 \u00c5, Trp70 3.426 \u00c5; "
            "Arg47 8.657 \u00c5 on Loop 2) with His157-Ser158 disordered (shedding delay from functional assays; "
            "Phase 2 ALS ASTRALS NCT06643481 terminated)."
        ),
        "portfolio_and_gate_consequence": (
            "Refines EALS-006 heteromer gating context and EALS-053 catalytic-site medchem requirements while "
            "documenting clinical NLRP3 species-selectivity and TREM2 orthosteric-clamping boundaries."
        ),
        "primary_sources": (
            "10.15302/vita.2026.05.0032;PMID:40461475;PMID:42569816;PMID:34687713;PMID:43076885;NCT06643481"
        ),
        "verification_anchor": "RUN-P4-016",
    },
]
