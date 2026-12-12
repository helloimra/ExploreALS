"""ExploreALS v2.9.1 Living Research Log Specs (RUN-P4-020, UPD-2026-12-11-08..10).

Strictly preserves all 58 hypotheses and 12 frozen historical ledgers with zero tier, rank, verdict,
evidence-basis, or hurdle changes:
  - UPD-2026-12-11-08 (EALS-030, SARM1): Exhaustive 57/57 RCSB Q6SZW1 closed ligand partition (0 atomic
    non-covalent ARM-inhibitor co-crystals), 33GI/34BH E642Q-only vs 9L2G S379C/Q423C & state-switching
    Arg216-Glu689 / Asp325-Arg403 locks, Ro 2026 (PMID:43106601) cooperative NAD+ co-binding with Genentech
    Compound 1 (WO2026080488A1), symmetric unproven tonic CNS safety (Lin 2014, Li 2025, Uccellini 2020,
    Ademi 2022), and peripheral-vs-CNS trial bifurcation (0 net-new CT.gov trials).
  - UPD-2026-12-11-09 (EALS-050, Acetylcysteine / CNS Cysteine-Prodrug Hydrolases): 12-hydrolase human ALS
    multi-omic, 5-cohort snRNA, Oligodendrocyte-adjusted NYGC OLS, proteomics, splicing, and FAAH rs324420
    pharmacogenetic analysis.
  - UPD-2026-12-11-10 (EALS-002;EALS-001;EALS-006, FUSION Phase 3 Ulefnersen Benchmark): Dec 9, 2026 37th
    ALS/MND Symposium Phase 3 FUSION (NCT04768972, N=73 Part 1 ITT / N=89 enrolled) readout, live CT.gov
    refresh (NCT04768972, NCT07862959), and monogenic FUS constraint + Wingo 2025 brain-pQTL scope boundary.
"""
from __future__ import annotations

RUN_P4_020_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-020",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "scripts/build_clinical_trials_ledger.py;"
        "work/phase4_final_synthesis/scripts/21_register_living_intake_v291.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;registries/clinical_trials_ledger.csv;"
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv"
    ),
    "datasets_used": (
        "DS001_COUNTS;DS001_META;DS001_ONEILL;DS003_PB;DS031_ZHANG;"
        "DS029_SPILL;DS045_TRAUT;DS_PXD054548_NEURITE;DS_CRYPTIC;DS_GENCODE_V46_COMP_GTF;"
        "DS_PDB_7DJT;DS_PDB_7NAL;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pdb-database;pubmed-database;literature-search-europepmc;clinical-trials-database;"
        "gnomad-database;gtex-database;opentargets-database;carbon_als.mmcif_parser;"
        "carbon_als.medchem;carbon_als.loaders;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-11T21:15:00Z",
    "summary": (
        "Completed three focused translational analyses (UPD-2026-12-11-08 on EALS-030 SARM1, UPD-2026-12-11-09 "
        "on EALS-050 CNS cysteine-prodrug hydrolases, and UPD-2026-12-11-10 on Phase 3 FUSION ulefnersen "
        "NCT04768972 / monogenic FUS benchmark; 102 total log entries), refreshed NCT04768972 and NCT07862959 "
        "in clinical_trials_ledger.csv, and synchronized schemas/verified_citations_lock.json to v2.9.1 "
        "(923 PMIDs, 789 DOIs, 231 NCTs; 16 net-new verified PMIDs including 2 errata, 0 retractions). Preserves "
        "all 58 hypotheses and 12 frozen historical ledgers with zero tier, rank, verdict, or hurdle shifts."
    ),
}

V291_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-11-08",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.1",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-030",
        "decision_impact": (
            "Retains EALS-030 (SARM1, #4/58 Tier 2) with 0 rank or verdict shifts; documents 0/57 atomic "
            "non-covalent ARM-inhibitor co-crystals, Ro 2026 NAD+ co-binding validation, and symmetric "
            "unproven adult CNS safety gates."
        ),
        "headline": "SARM1 57-Structure Partition, Ro 2026 NAD+ Cooperativity, and Tonic CNS Safety",
        "prior_state_or_assumption": (
            "EALS-030 modeled 10 SARM1 cryo-EM structures and orthosteric BEXi activation without an "
            "exhaustive all-RCSB ligand partition, Ro 2026 allosteric SPR cooperativity benchmarks, or "
            "symmetric appraisal of constitutive knockout neurobehavioral studies."
        ),
        "new_evidence_or_revision": (
            "(1) Exhaustive 57/57 RCSB Q6SZW1 Partition & T-State Bridges (PMID:39964720, PMID:33944777, "
            "PMID:36564647, PMID:36814037, PMID:42380237): All 57 deposited human SARM1 entries partition "
            "cleanly into 24 TIR orthosteric/BEXi complexes, 3 ARM NMN-mimic agonists (9L2D/9L2F/9L2G), "
            "1 covalent Cys311 dHNN (7DJT, modified VI3 resolved; aryl-nitroso electrophile), 1 unmodeled "
            "4.02 A duplex (7QG0, 0 ligand coordinates), 8 buffer/crosslinker-only, 20 NAD/NMN/apo, and 0 "
            "atomic non-covalent ARM-inhibitor co-crystals. Cryo-EM 33GI (2.25 A) and its focused sub-map "
            "34BH (2.46 A) carry E642Q only (WT S379/Q423; 9L2G carries S379C/Q423C). Inter-protomer locks "
            "Arg216-Glu689 (2.672-3.254 A in inactive 33GI/34BH/7DJT/9L2D; relaxed 4.134 A in 9L2G) and "
            "Asp325-Arg403 (2.740-2.759 A in 33GI/34BH) break in intermediate/active 9L2E/9L2F/7NAL (>8 A), "
            "whereas SAM-ring Arg468-Asp439 (2.721-3.695 A) remains static across all 8 structures. (2) Ro 2026 "
            "NAD+ Co-Binding & Symmetric Tonic CNS Safety (PMID:43106601, PMID:24744698, PMID:39489288, "
            "PMID:32268088, PMID:35974060): Ro 2026 SPR proves Genentech allosteric Compound 1 "
            "(WO2026080488A1; Wager v1=3.792 driven by cLogP=4.15/MW=425.2, TPSA=77.75 A^2) co-binds "
            "positively with NAD+, tightening allosteric NAD+ KD 10.7x (96.3 to 9.0 uM; matching kinetic "
            "KI=6.6 uM) while weakening NMN KD to 4.7 uM (5.9x-19.6x weaker). Adult human CNS safety of "
            "reversible T-state locking stays unproven symmetrically: Lin 2014 used developmental shRNA "
            "knockdown, paywalled Li 2025 constitutive KO showed peripheral inflammation (echoing Uccellini "
            "2020 chr11 passenger-gene confounding), and Ademi 2022 tested unphenotyped ultra-rare gnomAD "
            "alleles; 0/4 CT.gov trials have posted results while industry spans peripherally restricted "
            "(TNV108) and CNS-penetrant programs (NB-4746 NCT07369076; LY3873862 NCT05492201/NCT07883590; "
            "SIR2501 CIPN NCT07765446 & ALS ACTRN12626000441314)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-030 at #4/58 (Tier 2 Core) with zero rank or hurdle-count changes; validates "
            "NAD+-cooperative non-covalent T-state locking while prioritizing adult WT C57BL/6 reversible "
            "tool-compound neurobehavioral and mGluR-LTD safety profiling."
        ),
        "primary_sources": (
            "PMID:43106601;PMID:39964720;PMID:33944777;PMID:36564647;PMID:36814037;PMID:42380237;"
            "PMID:24744698;PMID:39489288;PMID:32268088;PMID:35974060;"
            "NCT07765446;NCT07369076;NCT05492201;NCT07883590"
        ),
        "verification_anchor": "RUN-P4-020",
    },
    {
        "update_id": "UPD-2026-12-11-09",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-050",
        "decision_impact": (
            "Retains EALS-050 (Acetylcysteine, #27/58 Tier 4 Parked) with 0 tier or rank shifts; maps "
            "12 human CNS prodrug hydrolases across 4 snRNA studies (5 tissue datasets), Oligo-adjusted "
            "NYGC OLS, proteomics, splicing, and FAAH rs324420."
        ),
        "headline": "Human ALS Prodrug Hydrolase Atlas: Oligodendrocyte FAAH, FAAH2, and rs324420",
        "prior_state_or_assumption": (
            "CNS cysteine and glutathione prodrug delivery (EALS-050 context) lacked a human ALS "
            "cell-type, Oligodendrocyte-adjusted spinal cord, TDP-43 splicing, and pharmacogenetic "
            "evaluation of brain-enriched bioactivating hydrolases such as FAAH and FAAH2."
        ),
        "new_evidence_or_revision": (
            "(1) Oligodendrocyte-Dominated Spinal FAAH & Artifact Traps (PMID:35197628, PMID:38890465, "
            "PMID:40067829, PMID:17015445): Across 5 human CNS snRNA datasets from 4 studies (Takeuchi "
            "LSC/BA4, Barretto LSC, NIH GSE287257 CSC, Pineda BA4), GTEx v10 spinal FAAH (66.86 TPM, "
            "1.92x liver 34.84 TPM) is predominantly oligodendrocytic (Barretto Oligo 43.80 vs Ctrl MN "
            "2.09 CPM; NIH Oligo 35.13 vs CHAT+ MN 3.63 CPM). Adding an Oligodendrocyte covariate "
            "(MOG/PLP1/MBP, max VIF <= 2.02) plus Prep collapses NYGC ALS spinal FAAH depletion from raw "
            "-0.506 to CSC +0.045 (p=0.569, q=0.812) and LSC +0.180 (p=0.032, q=0.100; all 6 spinal O'Neill "
            "subtypes null, p>=0.116), matching Pineda BA4 Oligo (-0.004, p=0.983), Spillman C9-FTD DIA "
            "null, and Brown 2022 TDP-43 KD Ribo-seq null (-0.133, padj=0.999). Apparent Barretto ALS MN "
            "FAAH elevation (2.09 to 12.35 CPM, Mann-Whitney p=0.147) tracks myelin ambient soup (MOG "
            "7.6x, adj_p=0.00205). FAAH2 (204 kb) is inflated 72.2x in snRNA by intron length, 5.4x "
            "liver-skewed (8.31 TPM), and absent in mouse/rat (Wei 2006). (2) Subcellular "
            "Topology, rs324420 PK & Wet-Lab Gates (PMID:15254019, PMID:26036940, PMID:28596366, "
            "PMID:30237167, PMID:33571455, PMID:2185543): ER-luminal/non-cytosolic ABHD12 (PHARC) and "
            "extracellular ACHE (pLI=0.948, extracellular L-cysteine NMDA excitotoxicity risk, Olney 1990) "
            "constrain cytosolic release. FAAH rs324420 (p.Pro129Thr; gnomAD v4.1.1 exomes global AF 21.52%, "
            "AFR 36.40% / 13.45% hom; Chiang 2004 <50% homozygote activity; Boileau 2015 23% lower A-carrier "
            "brain [11C]CURB PET) is a germline PK modulator alongside well-stirred hepatic extraction, leaving "
            "FAAH-activated CNS prodrugs unproven pending human S9/hepatocyte CL_int, FAAH2-silence, P129T "
            "bridging, serine-hydrolase ABPP (van Esbroeck 2017), and glia-to-MN transfer assays."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-050 in Tier 4 Parked Watchlist (#27/58, Keep Exploratory, 0 tier changes) and "
            "defines empirical human S9, FAAH2-silence, P129T, ABPP, and glia-to-MN GSH transfer gates "
            "for any next-generation CNS cysteine prodrug."
        ),
        "primary_sources": (
            "PMID:15254019;PMID:26036940;PMID:17015445;PMID:28596366;PMID:30237167;"
            "PMID:33571455;PMID:2185543;PMID:35197628;PMID:38890465;PMID:40067829"
        ),
        "verification_anchor": "RUN-P4-020",
    },
    {
        "update_id": "UPD-2026-12-11-10",
        "date_iso": "2026-12-11",
        "release_tag": "v2.9.1",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "EALS-002;EALS-001;EALS-006",
        "decision_impact": (
            "Holds all 58 hypotheses and tiers unchanged; upgrades Regime (ii) FUS-ASO from uncontrolled EAP to "
            "Phase 3 RCT PD proof (NCT04768972) while noting unposted ClinicalTrials.gov tables and extreme "
            "pLI=1.0 WT FUS constraint."
        ),
        "headline": "Ulefnersen Phase 3 FUSION Readout, Intrathecal ASO PD, and Monogenic FUS Scope",
        "prior_state_or_assumption": (
            "ExploreALS tracked FUS-ALS ulefnersen (ION363/jacifusen) only via the 12-patient Lancet EAP case "
            "series (PMID:40414239, commentary PMID:40414240, erratum PMID:40849137) and September 2026 FUSION "
            "topline reports without Dec 9, 2026 quantitative Phase 3 endpoints or FUS brain-pQTL and DepMap "
            "constraint bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Dec 9, 2026 FUSION Phase 3 Congress Readout (NCT04768972, N=89 enrolled, updated 2026-12-11, "
            "hasResults=false; EAP NCT07862959; DOI:10.1080/21678421.2026.2732361): At the 37th ALS/MND "
            "Symposium, 72-week (Day 505) Part 1 ITT results (N=73, Cohorts A+B) for Q12W intrathecal ulefnersen "
            "(Moens 2025 PMID:39862884 [Review]; prior EAP PMID:40414239, PMID:40414240, PMID:40849137) showed a "
            "primary joint-rank LS mean difference of 28.7 vs placebo (p=0.0005), 72% composite risk reduction "
            "(death, permanent ventilation, rescue, or progression withdrawal: HR=0.28, p=0.0022), 50% Day-505 "
            "serum NfL reduction (p<0.0001), severe TEAEs 21.4% vs 39.3%, and SAEs 28.6% vs 53.6%. Per-arm event "
            "splits, standalone ALSFRS-R deltas, and CSF FUS protein tables remain unposted on ClinicalTrials.gov "
            "and unpublished in peer-reviewed journals. (2) Intrathecal ASO PD & Monogenic FUS Scope "
            "(PMID:36129998, NCT02623699, NCT05633459, PMID:40921788): Paired with tofersen VALOR "
            "(PMID:36129998, NCT02623699), FUSION upgrades Regime (ii) FUS-ASO in the 6-regime PD matrix to "
            "Phase 3 RCT proof, reinforcing >=16-24 wk post-loading NfL gating on EALS-002 (STMN2, cf. ANQUR "
            "NCT05633459), EALS-001 (UNC13A), and EALS-006 (KCNQ2). FUS stays an external monogenic benchmark "
            "(0 portfolio additions) given extreme WT LoF constraint (gnomAD v4.1.1 MANE pLI=1.0, LOEUF=0.127, "
            "missense Z=3.138; v4.1 LOEUF=0.104, missense Z=2.835; 32 MGI mouse phenotypes including neonatal "
            "lethality despite DepMap median Chronos=-0.0447 across 1,257 cancer lines) and untested sporadic "
            "brain cis-pQTL causality in Wingo 2025 (PMID:40921788, 0 Table S2/S11/S14 brain cis-pQTL or "
            "PWAS/SMR/PMR-Egger rows; Table S27 UKB plasma-unique pGene without FDR<5% brain cis-pQTL)."
        ),
        "portfolio_and_gate_consequence": (
            "Refreshes NCT04768972 and NCT07862959 in Clinical Trials, upgrades Regime (ii) FUS-ASO clinical PD "
            "benchmarking across intrathecal ASO leads EALS-002, EALS-001, and EALS-006, and retains monogenic "
            "FUS outside the 58-hypothesis sporadic discovery portfolio."
        ),
        "primary_sources": (
            "NCT04768972;NCT07862959;DOI:10.1080/21678421.2026.2732361;PMID:39862884;"
            "PMID:40414239;PMID:40414240;PMID:40849137;PMID:36129998;NCT02623699;NCT05633459;PMID:40921788"
        ),
        "verification_anchor": "RUN-P4-020",
    },
]
