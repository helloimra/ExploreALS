"""v2.11.0 Living Research Log entries (UPD-2026-12-13-04 & UPD-2026-12-13-05) and RUN-P4-028 metadata."""
from __future__ import annotations

RUN_P4_028_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-028",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/29a_refresh_citations_lock_v2110.py;"
        "work/phase4_final_synthesis/scripts/29b_v2110_horizon_2026_and_trials_eval.py;"
        "work/phase4_final_synthesis/scripts/29_register_living_intake_v2110.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_028_v2110_horizon_2026_and_governance_eval.json;"
        "registries/clinical_trials_ledger.csv;"
        "registries/phase4_unified_portfolio.csv;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GNOMAD_V41_CONSTRAINT",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;gnomad-database;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-13T22:55:00Z",
    "summary": (
        "Implemented v2.11.0 structural governance and late-2026 horizon updates: moved EALS-034 (ATG4B) "
        "from Tier 2 to Tier 3 Exploratory Discovery while preserving its standalone monograph pending "
        "empirical human iPSC-MN rescue (5 Tier 2, 21 Tier 3), switched deterministic within-tier sorting "
        "to evidence-basis first ahead of unweighted hurdle counts, decoupled EALS-030 SARM1 target "
        "support from unproven non-covalent T-lock chemistry (0/57 RCSB co-crystals), locked 8 live-verified "
        "2026 ALS papers (7 human/translational horizon leads + 1 mouse-only mechanistic benchmark; 0 "
        "portfolio additions), and added 5 live ClinicalTrials.gov v2 ALS trials (238 CT.gov / 263 total)."
    ),
}

V2110_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-13-04",
        "date_iso": "2026-12-13",
        "release_tag": "v2.11.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-034;EALS-030;EALS-058;EALS-057;EALS-020",
        "decision_impact": (
            "Moves EALS-034 (ATG4B) from Tier 2 to Tier 3 (retaining its full monograph pending human "
            "iPSC-MN rescue; 5 Tier 2, 21 Tier 3), switches within-tier ordering to evidence-first ahead "
            "of unweighted hurdle counts, and decouples EALS-030 SARM1 target support from unproven T-lock chemistry."
        ),
        "headline": "ATG4B Moved to Tier 3, Evidence-First Ordering & SARM1 Modality Decoupling",
        "prior_state_or_assumption": (
            "EALS-034 (ATG4B) sat in Tier 2 under Retention-Gate Watch without human ALS genetics or "
            "human neuronal SSO rescue; within-tier sorting placed unweighted hurdle count ahead of "
            "evidence basis; EALS-030 grouped SARM1 biology with unproven non-covalent T-lock chemistry."
        ),
        "new_evidence_or_revision": (
            "(1) Symmetric Tier 2 Gate & Evidence-First Band Ordering (EALS-034/058/057/020): "
            "Moving EALS-034 (ATG4B; 0 human ALS genetics, 6/8 neuronal cohorts null, 0 human iPSC-MN "
            "ASO rescue, 4 hurdles) from Tier 2 to Tier 3 aligns Tier 2 (5 leads: UNC13A, SARM1, STMN2, "
            "KCNQ2, Aldesleukin) on human genetics, human neuronal rescue, or randomized Phase 2b survival "
            "data while preserving EALS-034's full monograph alongside EALS-037 (CELF5). Reordering "
            "within-tier sorting to evaluate evidence basis ahead of unweighted hurdle count groups all 5 "
            "Tier 3 entries with human genetic anchors (unresolved chr14q12 SCFD1/G2E3 locus, CFAP410, YKT6, DNAJC7, TBK1) together "
            "and elevates Phase 2a C9orf72-ALS PD-positive EALS-020 (Apilimod, NCT05163886, PMID:38606777) "
            "to the top of Tier 4 ahead of nutraceuticals while keeping Tier 3 and Tier 4 labeled as "
            "evidence bands rather than cardinal scores. "
            "(2) EALS-030 Target-Biology vs. Modality Separation & Model Rounding: "
            "SARM1 target biology remains Keep Core (supported by rare ALS GoF genetics, 122/122 BEXi "
            "sensitized cellular activation in PMID:42380237, and 3-chain TIR adduct cryo-EM PDB 9TZY in PMID:42156967), whereas the named non-covalent "
            "ARM-TIR T-lock modality is explicitly qualified as preclinical and chemically unproven "
            "(0/57 RCSB PDB human SARM1 entries are non-covalent ARM-inhibitor co-crystals), with "
            "illustrative MWC priors explicitly disclosed and rounded."
        ),
        "portfolio_and_gate_consequence": (
            "Tier distribution updates to 0 Tier 1, 5 Tier 2, 21 Tier 3, 8 Tier 4, 1 Protocol, "
            "7 Benchmark/Biomarker (3 Clinical Benchmarks, 4 Candidate Biomarkers), and 16 Drop across "
            "58 hypotheses (0 frozen-ledger edits)."
        ),
        "primary_sources": "PMID:38606777;PMID:42156967;PMID:42380237;NCT05163886",
        "verification_anchor": "RUN-P4-028",
    },
    {
        "update_id": "UPD-2026-12-13-05",
        "date_iso": "2026-12-13",
        "release_tag": "v2.11.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-031;EALS-053",
        "decision_impact": (
            "Logs 8 live-verified 2026 ALS papers (7 human/translational horizon leads + 1 mouse-only "
            "context benchmark; 0 portfolio additions) and adds 5 live ClinicalTrials.gov v2 ALS trials "
            "(238 CT.gov / 263 total studies; 1,023 locked PMIDs)."
        ),
        "headline": "Late-2026 ALS Mechanistic & Modality Horizon & 5 Net-New Trials",
        "prior_state_or_assumption": (
            "The 1,015-PMID lock and 233-NCT ClinicalTrials.gov ledger omitted several May-December 2026 "
            "ALS proteostasis, R-loop, siRNA, and biomarker papers and five 2025-2026 interventional ALS "
            "studies (while already tracking parent trials NCT04569084, NCT05021536, NCT03792490, and NCT03280056)."
        ),
        "new_evidence_or_revision": (
            "(1) Late-2026 Modality, Proteostasis & Biomarker Horizon (7 Human/Translational + 1 Mouse): "
            "Locks seven human/translational 2026 studies on Living Watch: short RNA TDP-43 chaperones "
            "(Science May 2026 PMID:42096556; upstream RRM-to-helix solubilization), CNS-penetrant HDAC6 "
            "inhibitor EKZ-438 (Brain May 2026 PMID:41061670; Kp,uu>=0.55, preclinical, 0 HDAC6 ALS "
            "genetics), RAG-17 SOD1 siRNA-conjugate Phase 1 (Nat Med Jul 2026 PMID:42458007, NCT05903690), "
            "SFPQ repeat-containing introns and R-loops (Nat Neurosci Dec 8 2026 PMID:43155131; 828 iPSC-MNs, "
            "1,256 CNS samples), CSF AcTau174 (Nat Med Jun 2026 PMID:41986736; FTLD-TDP discrimination, "
            "sALS untested), LRSAM1 E3 ligase (Brain Sep 2026 PMID:42803299; n=5 cords, n=3 ALS iPSC-MNs), "
            "and emergent DM alpha-MN state (Cell Aug 2026 PMID:42335888; SOD1-G93A mouse multiome with "
            "human spinal snRNA conservation and GWAS enrichment). Postnatal mouse microglial TDP-43 Tyrobp "
            "cryptic exon (Nat Neurosci Aug 2026 PMID:42420559) is logged strictly as mouse-only context. "
            "(2) Five Net-New ClinicalTrials.gov v2 ALS Trials (233 to 238 CT.gov): "
            "Adds MT-1186 oral edaravone Phase 3b extension NCT05151471 (N=202, terminated for parent "
            "futility with posted results, complementing parent NCT04569084), intranasal Foralumab "
            "BANYAN Phase 2 anti-CD3 Treg trial NCT07688239 (planned N=44, EALS-031 comparator), Lenzumestrocel "
            "Phase 3 NCT04745299 (N=123, completed), RAG-17 NCT05903690 (N=6), and CuraSen CST-210 Phase 2 "
            "NCT07987694 (planned N=50)."
        ),
        "portfolio_and_gate_consequence": (
            "Holds all 2026 horizon mechanisms off-portfolio pending human genetic/clinical validation, "
            "expands Clinical Trials to 263 verified studies (238 CT.gov + 25 international) with explicit "
            "scope documentation, and brings verified citations to 1,023 PMIDs and 893 DOIs."
        ),
        "primary_sources": (
            "PMID:42096556;PMID:41061670;PMID:42458007;PMID:43155131;PMID:41986736;PMID:42803299;"
            "PMID:42335888;PMID:42420559;NCT05151471;NCT07688239;NCT04745299;NCT05903690;NCT07987694;"
            "NCT04569084;NCT05021536;NCT03792490;NCT03280056"
        ),
        "verification_anchor": "RUN-P4-028",
    },
]
