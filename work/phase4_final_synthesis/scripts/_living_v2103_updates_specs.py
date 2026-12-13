"""Specifications for ExploreALS v2.10.3 Living Research Log update (UPD-2026-12-13-01) and RUN-P4-025.

Compiles the independently verified extraocular-muscle motor-unit resilience review:
  - Byte-verified NCBI GEO GSE249484 mouse satellite-cell TPM profiles (12 primary unreplicated
    profiles, 4 excluded sodium-butyrate files) separating eye-limb collapse from eye-diaphragm
    Cxcl12 ratios and exploratory cell-state marker sensitivity in SOD1-G93A differentiation.
  - Byte-verified eLife.92644.4 (PMID:38661532, Version 1 of the Version of Record as of Dec 2026)
    Figure 7 Source Data 4 (Growth) vs. Source Data 5 (Differentiation) qRT-PCR discrepancy
    (288/288 identical paired numeric/text entries across eLife and PMC mirrors; intent not inferred).
  - Maintenance-vs-repair experimental design boundaries (Martineau 2018, Sleutjes 2026,
    confounders Allodi 2019, Vemula 2024, Tremblay 2026; human iPSC-NMJ models Ting 2025 and
    Chen 2024 preprint), regimen-specific Phase 2a MuSK agonist futility (ARGX-119 NCT06441682,
    4 arms, N=60 enrolled, terminated on interim futility), and ExploreALS human ALS genetics and
    CNS/CSF-vs-peripheral-muscle firewall checks holding CXCL12, MUSK, ALDH3A1, miR-206, and
    miR-126 off-portfolio (0 portfolio additions, 0 frozen-ledger diffs).
"""
from __future__ import annotations

RUN_P4_025_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-025",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/26a_refresh_citations_lock_v2103.py;"
        "work/phase4_final_synthesis/scripts/26b_v2103_motor_unit_resilience_eval.py;"
        "work/phase4_final_synthesis/scripts/26_register_living_intake_v2103.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_025_v2103_motor_unit_resilience_eval.json;"
        "registries/living_evidence_updates.csv;"
        "registries/analysis_runs.csv;"
        "schemas/verified_citations_lock.json"
    ),
    "datasets_used": (
        "DS045_TRAUT;DS029_SPILL;DS001_COUNTS;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;source-provenance-verification;living-evidence-intake;carbon_als.loaders;uv-python",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-13T02:15:00Z",
    "summary": (
        "Independently verified extraocular-muscle (EOM) motor-unit resilience primary files (Li 2024 eLife.92644.4 "
        "PMID:38661532, GSE249484: 12 unreplicated mouse satellite-cell TPM profiles, n=1 per condition, 4 sodium-"
        "butyrate files excluded; SOD1-G93A EOM/hindlimb Cxcl12 13.58x-16.45x reflects hindlimb collapse from WT "
        "growth 40.39 to G93A growth 6.52 TPM vs. EOM/diaphragm 2.26x-4.11x shifting 0.61x-8.03x in differentiation "
        "under exploratory marker scaling) and confirmed 288/288 identical paired numeric and text entries between "
        "Figure 7 Source Data 4 (Growth) and Source Data 5 (Differentiation) across eLife and PMC mirrors (Version 1 "
        "of the Version of Record unresolved as of Dec 2026; intent not inferred). Paired NMJ maintenance-vs-repair "
        "boundaries (Liu 2013, Behzadi 2023, Martineau 2018 13/19 arbors, Sleutjes 2026 human CMAP-scan MUNE, "
        "confounders Allodi 2019, Vemula 2024, Tremblay 2026; human iPSC NMJ models Ting 2025 and Chen 2024 preprint) "
        "with regimen-specific Phase 2a IV MuSK agonist futility (ARGX-119 NCT06441682, 4 arms, N=60 enrolled, "
        "terminated on interim futility) and ExploreALS human cross-checks (exome-wide null Hop 2026 11-gene "
        "P=0.017-0.979 / focal 5-gene 0.017-0.942; CNS/CSF-vs-peripheral-muscle firewalls on null Trautwig CSF CXCL12 "
        "n=121 p=0.346 and glial/vascular-attenuated NYGC spinal CXCL12 LSC +0.258 p=0.053 vs. raw +0.545; unassayed "
        "miR-206/miR-126 unproven). Locked 16 net-new PMIDs (14 peer-reviewed primary + 1 preprint + 1 corrigendum "
        "PMID:31471201; 1,005 PMIDs, 877 DOIs, 233 NCTs; 0 retractions) with zero shifts across all 58 hypotheses."
    ),
}

V2103_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-13-01",
        "date_iso": "2026-12-13",
        "release_tag": "v2.10.3",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-005;EALS-030;EALS-054",
        "decision_impact": (
            "Re-checks unreplicated GSE249484 profiles and an unresolved 288/288 eLife 92644 qRT-PCR "
            "table match, logs interim-futility termination of Phase 2a ARGX-119 (NCT06441682), and "
            "holds CXCL12, MUSK, ALDH3A1, miR-206, and miR-126 off-portfolio (16 new PMIDs; 1,005 "
            "total). All 58 verdicts hold."
        ),
        "headline": "Extraocular-Muscle Motor-Unit Resilience Review, GSE249484/eLife Check and Human NMJ Bounds",
        "prior_state_or_assumption": (
            "Prior public summaries tracked neuromuscular junction and oculomotor references across EALS-001, "
            "EALS-002, EALS-005, and EALS-030 without testing whether eye-muscle support transfers to "
            "established limb motor-unit synapses, re-checking GSE249484 and eLife 92644 qRT-PCR supplements, "
            "or linking mouse MuSK studies to terminated Phase 2a ARGX-119 (NCT06441682)."
        ),
        "new_evidence_or_revision": (
            "(1) GSE249484 & eLife 92644 qRT-PCR Check (EALS-001, EALS-002, EALS-030, EALS-054): "
            "Li 2024 (PMID:38661532, GSE249484; 12 unreplicated mouse profiles, n=1 each; 4 sodium-butyrate "
            "excluded) shows SOD1-G93A eye/hindlimb Cxcl12 ratios (13.58x growth: 88.55 vs. 6.52 TPM; 16.45x "
            "differentiation: 78.64 vs. 4.78) reflect hindlimb collapse (WT growth 40.39 to G93A 6.52). "
            "Eye/diaphragm ratios (2.26x growth: 88.55 vs. 39.17; 4.11x differentiation: 78.64 vs. 19.14) "
            "vary in G93A differentiation under exploratory markers (0.61x Notch3, 1.07x Pax7, 1.54x Hmga2, "
            "8.03x Actn3). Across eLife and PMC mirrors (Version 1, Dec 2026), Figure 7 Source Data 4 "
            "(Growth) and 5 (Differentiation) have distinct checksums yet 288/288 identical numeric/text "
            "entries (72 rows, 24 batches; intent not inferred), keeping compartment-RNA leads such as EALS-054 "
            "secondary. "
            "(2) Maintenance vs. Repair, ARGX-119 & Human Checks (0 Additions; EALS-005): "
            "Human eye muscles remodel (Liu 2013 PMID:23468993: 23 eye/10 limb, 7 ALS donors; Behzadi 2023 "
            "PMID:37200039); staining misses turnover (Martineau 2018 PMID:30320556: 13/19 arbors; Sleutjes "
            "2026 PMID:42434198 CMAP-scan motor-unit tracking). Mouse MuSK splits (Cantor 2018 PMID:29460776; "
            "Sengupta-Ghosh 2019 PMID:30528255, Corrigendum PMID:31471201) sit beside terminated 4-arm Phase "
            "2a IV ARGX-119 (NCT06441682, N=60 enrolled, interim futility; regimen-specific, results "
            "unposted). Confounders (Allodi 2019 PMID:31080111 mouse ESCs; Vemula 2024 PMID:38767908; "
            "Tremblay 2026 PMID:42095090 Schwann glia), human iPSC NMJ models (Ting 2025 PMID:39863573; Chen "
            "2024 preprint PMID:38260655), exome-wide null Hop 2026 (11-gene P=0.017-0.979; 5-gene "
            "0.017-0.942), and CNS/CSF-vs-muscle firewalls (null Trautwig CSF CXCL12 n=121 p=0.346; "
            "composition-attenuated NYGC LSC +0.258 p=0.053 vs. raw +0.545) hold CXCL12, MUSK, ALDH3A1 "
            "(Li 2026 PMID:41831802), and unassayed miR-206 (Williams 2009 PMID:20007902) and miR-126 "
            "(Maimon 2018 PMID:29773756; Ionescu 2025 PMID:41044342) off-portfolio."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps all 58 candidate tiers, ranks, verdicts, hurdle counts, and historical ledgers unchanged. "
            "Records a matched human limb-muscle NMJ maintenance comparison across sister axonal branches "
            "with medium-only, within-arbor branch-redistribution, and nerve-evoked versus direct-muscle "
            "controls alongside 1,005 locked PMIDs and 877 DOIs (0 retractions)."
        ),
        "primary_sources": (
            "PMID:38661532;PMID:23468993;PMID:37200039;PMID:30320556;PMID:42434198;PMID:29460776;"
            "PMID:30528255;PMID:31471201;PMID:31080111;PMID:38767908;PMID:42095090;PMID:39863573;"
            "PMID:38260655;PMID:41831802;PMID:20007902;PMID:29773756;PMID:41044342;NCT06441682;GSE249484"
        ),
        "verification_anchor": "RUN-P4-025",
    },
]
