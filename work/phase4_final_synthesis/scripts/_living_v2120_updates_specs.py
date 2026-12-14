"""v2.12.0 Living Research Log entries (UPD-2026-12-14-01 & UPD-2026-12-14-02) and RUN-P4-029 metadata."""
from __future__ import annotations

RUN_P4_029_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-029",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/30a_refresh_citations_lock_v2120.py;"
        "work/phase4_final_synthesis/scripts/30b_v2120_gnomad_v411_biophysics_and_pgam5_eval.py;"
        "work/phase4_final_synthesis/scripts/30_register_living_intake_v2120.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json;"
        "work/phase4_final_synthesis/outputs/run_p4_029_v2120_gnomad_biophysics_and_horizon_eval.json;"
        "registries/clinical_trials_ledger.csv;"
        "registries/phase4_unified_portfolio.csv;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GNOMAD_V41_CONSTRAINT;DS029_SPILL;DS001_COUNTS",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;gnomad-database;pubchem-database;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-14T03:50:00Z",
    "summary": (
        "Executed v2.12.0 governance, biophysical calibration, live gnomAD v4.1.1 synchronization, "
        "late-2026 literature/trial intake, and schema/UX hardening: decoupled EALS-030 (SARM1) unproven "
        "non-covalent ARM-TIR T-lock chemistry to preclinical Keep Exploratory (Tier 2 #4; stylized single-Kd "
        "8-protomer MWC schematic with true 0.5x baseline IC50; unadjusted n=3 vs 3 iPSC-neuron SARM1 contrast "
        "weighted low), reclassified EALS-021 (Icerguastat) "
        "from PK/safety exclusion to Tier 4 Parked Watchlist (3 open hurdles), calibrated EALS-006 (KCNQ2) "
        "heteromer interpolation to Joseph 2025 1:1 CHO-KCNQ3 43.8% pooled loss (pooled 18.7-20.8% / 3-recording "
        "span 12.8-31.0% at LSV 1; pooled 14.9-16.7% at LSV 2), reframed EALS-020 ODE sweeps qualitatively, synced live "
        "gnomAD v4.1.1 across 72 queried genes (59/69 comparable shifts, 6 qualitative flips), added 9 live 2026 PMIDs "
        "(1,032 PMIDs, 902 DOIs) plus 11 CT.gov v2 ALS "
        "trials (249 CT.gov / 274 total), and triaged PGAM5 (PMID:41819100) on Living Watch."
    ),
}

V2120_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-01",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-030;EALS-021;EALS-006;EALS-020;EALS-015;EALS-023",
        "decision_impact": (
            "Decouples EALS-030 (SARM1) unproven T-lock chemistry to preclinical Keep Exploratory (Tier 2 #4), "
            "moves EALS-021 (Icerguastat) from Drop to Tier 4 Parked Watchlist, calibrates EALS-006 (KCNQ2) "
            "heteromer loss to Joseph 2025, reframes EALS-020 ODE regimes, and syncs live gnomAD v4.1.1 across 72 genes."
        ),
        "headline": "SARM1 Readiness & Icerguastat Reclassification, KCNQ2 Calibration & gnomAD v4.1.1 Sync",
        "prior_state_or_assumption": (
            "EALS-030 retained Keep Core and competitor Phase 1 readiness despite 0/57 non-covalent T-lock co-crystals; "
            "EALS-021 sat in PK/safety Drop despite unmeasured human CSF PK and identical 23.5% SAEs; "
            "EALS-006 headlined uncalibrated 61.8% poisoning; 72-gene constraints mixed Apr-2024 gnomAD v4.1.0 TSVs."
        ),
        "new_evidence_or_revision": (
            "(1) Epistemic Governance & Biophysical Calibration (EALS-030, EALS-021, EALS-006, EALS-020): "
            "Decouples EALS-030 non-covalent ARM-TIR T-lock chemistry (0/57 RCSB PDB co-crystals, 0 verified "
            "leads) to preclinical discovery and Keep Exploratory (Tier 2 #4 behind UNC13A, STMN2, and KCNQ2; "
            "stylized single-Kd 8-protomer MWC schematic using true 0.5x baseline IC50 alongside Leahey 2025 "
            "empirical 8.6x median IC50/C_act, PMID:42380237, and 3-chain TIR filament cryo-EM PDB 9TZY, "
            "PMID:42156967; the unadjusted n=3 vs 3 iPSC-neuron SARM1 contrast is prospectively weighted low). "
            "Moves EALS-021 (icerguastat; NCT05508074, Brain PMID:43152665: identical 23.5% SAEs, mortality "
            "5/34 vs 2/17 p=1.00, unmeasured human CSF Kp,uu) into Tier 4 Parked Watchlist behind 3 open hurdles "
            "(CSF PK, 2-sudden-death cardiac monitoring, disputed PPP1R15A mechanism). Retires uncalibrated "
            "EALS-006 complete poisoning (61.8% 4:0) for Joseph 2025 partial-penetrance heteromer interpolation "
            "(pooled 18.7-20.8% / 3-recording span 12.8-31.0% at LSV 1 dPSI=0.2139; pooled 14.9-16.7% at LSV 2 "
            "dPSI=0.1697, anchored to 43.8% pooled 1:1 CHO-KCNQ3 loss, PMID:41174170; RNA proxy, not a CI) "
            "and reframes EALS-020 ODE sweeps as qualitative decoupled-osmotic vs "
            "coupled-LRRK2/CASM regimes. (2) Live 72-Gene gnomAD v4.1.1 Constraint Sync: Queries live gnomAD "
            "v4.1.1 GraphQL across all 72 portfolio, subunit, and watch genes, superseding Apr-2024 gnomAD v4.1.0 "
            "flat-TSV artifacts on 59/69 comparable genes among 72 queried (>=0.01 LOEUF shift; ELK1, MAOB, OMA1 "
            "lack eligible v4.1.0 MANE rows) and 6 qualitative flips (SCFD1 pLI 0.232 to "
            "0.996, SEC22B 0.047 to 0.939, G2E3 0.888 to 0.939, GDI2 LOEUF 0.774 to 0.580, SLC1A2 pLI 0.837 "
            "to 0.995, STX5 0.869 to 0.913) with zero frozen-CSV diffs."
        ),
        "portfolio_and_gate_consequence": (
            "Updates portfolio counts across 58 hypotheses to 3 Keep Core, 33 Keep Exploratory, 7 Benchmark "
            "or Biomarker, and 15 Drop (0 Tier 1, 5 Tier 2 [UNC13A, STMN2, KCNQ2, SARM1, Aldesleukin], "
            "21 Tier 3, 9 Tier 4, 1 Protocol, 7 Benchmark/Biomarker, 15 Drop; 0 frozen-CSV edits)."
        ),
        "primary_sources": "PMID:41174170;PMID:43152665;PMID:42156967;PMID:42380237;NCT05508074",
        "verification_anchor": "RUN-P4-029",
    },
    {
        "update_id": "UPD-2026-12-14-02",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-045;EALS-033;EALS-031;EALS-001;EALS-002;EALS-006;EALS-034",
        "decision_impact": (
            "Adds 11 live ClinicalTrials.gov v2 ALS trials (249 CT.gov / 274 total) and 9 verified 2026 "
            "PubMed studies (1,032 PMIDs, 902 DOIs), adding a Parkinson plasma-EV counter-screen on "
            "EALS-045 (CFL1), transgenic caveat on EALS-033, and empirical PGAM5 triage held on Living Watch."
        ),
        "headline": "11 Net-New ALS Trials, 9 Late-2026 Studies & PGAM5 Living Watch",
        "prior_state_or_assumption": (
            "The 1,023-PMID lock and 238-NCT ClinicalTrials.gov ledger omitted nine Jun-Dec 2026 ALS "
            "biomarker, PGAM5, TOP1, and HML-2 papers and eleven 2025-2026 interventional ALS trials "
            "(including CTx1000 AAV9, Novabio intrathecal Tregs, RAG-17/RAG-21 siRNAs, and n-Lorem TARDBP ASOs)."
        ),
        "new_evidence_or_revision": (
            "(1) Late-2026 Biomarker Caveats, Horizon Papers & PGAM5 Triage (9 PMIDs; 0 Additions): "
            "Locks Chandran 2026 (Ann Neurol, PMID:42677823: total plasma EV-CFL1 PD-specific "
            "AUC 0.87 vs controls and 0.914 vs PSP, with L1CAM+ EV enrichment reported separately; distinct matrix from total CSF PRM-MS, adding a "
            "PD/synucleinopathy counter-screen on EALS-045) and Lee 2026 (Brain, PMID:41830063: circular "
            "HML-2 Env transgene knockdown in mice on EALS-033). Evaluates Zheng 2026 PGAM5 mitochondrial ISR "
            "(Neuron, PMID:41819100; preview PMID:42309005): Hop 2026 exome burden is null (PGAM5 P=0.292, "
            "OMA1 P=0.106), NYGC CSC (3/3 positive controls passed) dips nominally (-0.127, p=0.039; unadjusted "
            "MTC/LSC failed 3/3 controls, bulk ceiling), Spillman C9-FTD homogenate DIA rises nominally (+0.308, p=0.025, publisher adj. p=0.158; "
            "synaptosomes non-significant -0.166, p=0.148, adj. p=0.482), and telmisartan (MW 514.6, >99.5% plasma bound, AT1R hypotension ceiling) "
            "plus TAT-PO1 peptide lack human CNS PK proof, holding PGAM5 on Living Watch alongside "
            "Zhou 2026 TOP1 sIndels (PMID:42385702), Benatar 2026 reviews (PMID:42636000; PMID:42736600), "
            "Kasper 2026 AD co-pathology (PMID:42112660), and Grassano 2026 sex burden (PMID:41665049). "
            "(2) Eleven Net-New CT.gov v2 ALS Trials (238 to 249 CT.gov / 274 Total): Links Celosia "
            "CTx1000 AAV9 TDP-43 Phase 1b (NCT07401121, planned N=15) to EALS-001, EALS-002, EALS-006, and EALS-034 and Novabio "
            "intrathecal Treg Phase 1 (NCT06671236, planned N=12) to EALS-031; adds RAG-17 (NCT06556394), "
            "RAG-21 (NCT07080801), n-Lorem TARDBP ASOs (NCT07095712, NCT07743268), WashU non-SOD1 "
            "tofersen (NCT07294144), NurOwn ENDURANCE (NCT06973629), SNUG01 (NCT07169175), FHND1002 "
            "(NCT07138014), and terminated WVE-004 OLE (NCT05683860, posted results); refreshes "
            "timestamps on NCT04856982, NCT07088159, and NCT07290062."
        ),
        "portfolio_and_gate_consequence": (
            "Expands Clinical Trials to 274 verified studies (249 CT.gov + 25 international), locks "
            "1,032 PMIDs and 902 DOIs (0 unexpected retractions), adds EALS-045 PD counter-screen "
            "and EALS-033 circularity caveats, and holds PGAM5 off-portfolio."
        ),
        "primary_sources": (
            "PMID:42677823;PMID:41830063;PMID:41819100;PMID:42309005;PMID:42385702;PMID:42636000;"
            "PMID:42736600;PMID:42112660;PMID:41665049;NCT07401121;NCT06671236;NCT06556394;"
            "NCT07080801;NCT07095712;NCT07743268;NCT07294144;NCT06973629;NCT07169175;NCT07138014;"
            "NCT05683860;NCT04856982;NCT07088159;NCT07290062"
        ),
        "verification_anchor": "RUN-P4-029",
    },
]
