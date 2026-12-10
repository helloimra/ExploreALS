"""ExploreALS v2.8.1 Option 1 Living Research Log & Trial Intake Specs (RUN-P4-017, UPD-2026-12-10-09).

Strictly Option 1 (0 portfolio count changes; 57 hypotheses unchanged): logs the primary-source
forensic audit of metformin across sporadic/unstratified ALS and C9orf72 ALS/FTD, expands the
ClinicalTrials.gov ledger from 226 to 228 verified NCTs (251 verified studies total including
23 non-US trials) by adding NCT04220021 and NCT05966038, and locks 6 net-new PMIDs / 7 DOIs
in schemas/verified_citations_lock.json (869 PMIDs, 730 DOIs, 228 NCTs; 0 unexpected retractions).
"""
from __future__ import annotations

RUN_P4_017_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-017",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/18_register_living_intake_v281.py;"
        "scripts/build_clinical_trials_ledger.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;registries/clinical_trials_ledger.csv;"
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv"
    ),
    "datasets_used": "DS005_BYE",
    "tools_and_skills_used": (
        "pubmed-database;literature-search-europepmc;clinical-trials-database;"
        "openfda-database;carbon_als.medchem;carbon_als.loaders;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-10T18:00:00Z",
    "summary": (
        "Executed forensic primary-source audit of metformin across sporadic/unstratified ALS "
        "and C9orf72 ALS/FTD (UPD-2026-12-10-09; 88 total log entries), expanding clinical_trials_ledger.csv "
        "from 226 to 228 verified NCTs (251 verified studies total including 23 non-US trials) via NCT04220021 "
        "(University of Florida open-label C9orf72 Phase 2 with posted 2025-12-02 results) and NCT05966038 "
        "(ALS/MND Natural History Study Data Repository) and expanding schemas/verified_citations_lock.json to "
        "869 PMIDs, 730 DOIs, and 228 NCTs (6 net-new non-retracted PMIDs, 0 unexpected retractions). "
        "Preserves all 57 hypotheses and 12 frozen historical ledgers with 0 tier, rank, or verdict shifts."
    ),
}

V281_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-10-09",
        "date_iso": "2026-12-10",
        "release_tag": "v2.8.1",
        "update_category": "CLINICAL_TRIAL",
        "affected_ids": "PORTFOLIO_WIDE",
        "decision_impact": (
            "Added NCT04220021 (posted C9orf72 Phase 2 results) and NCT05966038 to Clinical Trials "
            "(226 to 228 NCTs; 251 studies total), locked 6 PMIDs (869 total), and held metformin "
            "off-portfolio across all 57 hypotheses (0 tier changes)."
        ),
        "headline": "Metformin Forensic Analysis: Sporadic Null vs. Unproven C9orf72 PKR Axis",
        "prior_state_or_assumption": (
            "Metformin had been noted only via the Aug 2026 UK EXPERTS-ALS blood-NfL futility halt "
            "(ISRCTN15525855), without forensic analysis of Geller 2026 real-world survival, posted C9orf72 "
            "Phase 2 results (NCT04220021), human CSF exposure, or ALS safety."
        ),
        "new_evidence_or_revision": (
            "(1) Sporadic/Unstratified ALS vs. Uncontrolled C9orf72 Phase 2 (PMID:43038719, NCT04220021, NCT05966038): "
            "Unstratified ALS shows no clinical benefit: UK EXPERTS-ALS (ISRCTN15525855, 1,000 mg/day QD) halted "
            "metformin on 4 Aug 2026 for blood-NfL futility, Geller 2026 (NCT05966038) failed to reject the 18-month "
            "RMST null (naive 14.57-14.87 vs 13.97-14.59 months, p=0.191-0.391, N=279-301; principal stratification "
            "p=0.201-0.458), Bye 2025 sALS iPSC-MNs ranked metformin #84/107 (-0.288 days, p=0.345, q=0.541; "
            "PMID:41286450), Wan 2024 MR showed null aggregate (OR=1.61 p=0.081) and nominal unadjusted Complex I risk "
            "(OR=1.83, p=0.047; PMID:39767639), and Kaneb 2011 familial SOD1-G93A female mice worsened (onset "
            "p=0.0236, progression p=0.0362; PMID:21909419). Open-label single-arm C9orf72 NCT04220021 (up to 2,000 "
            "mg/day [1,000 mg BID] SR, N=41) had 43.9% dropout (18/41), declined -4.48 ALSFRS-R (n=23), and showed "
            "CSF poly(GP) median -27.93% (IQR -43.98% to -1.91%, one-tailed p=0.0245, two-tailed p=0.0490) in 17/41 "
            "(41.5%) without placebo, NfL, PK, or p-PKR proof (BIIB078 NCT03626012 PMID:39059407; WVE-004 NCT04931862 "
            "failed). (2) Human CNS Exposure Gap and ALS Safety (PMID:28538088, PMID:32690681, PMID:39893000): "
            "At 2,000 mg/day (1,000 mg BID) (Koenig 2017), fasting plasma was 951.9 ng/mL (7.37 uM) and CSF was "
            "95.6 ng/mL (0.740 uM; ratio 0.100), 6,755-fold below Zu 2020's 5 mM HEK293T assay (mouse 5 mg/mL "
            "targeted ~10 uM plasma, brain unmeasured; Sharma 2025 mouse Kin=1.87 uL/g/min, Kp,uu,brain 0.63-0.18 "
            "with brain > CSF, ~1,100-3,800x below 5 mM). Hydrophilic cationic metformin (logD7.4=-5.964; unpenalized "
            "Wager v1=4.00) carries an FDA lactic-acidosis Boxed Warning, raised lactate and lowered BMI (Koenig 2017, "
            "p<0.05), and showed 0/41 unexpected TEAEs yet 1/41 all-cause acute renal failure SAE, 39.0% diarrhea, "
            "19.5% decreased appetite, and 12.2% weight loss in NCT04220021."
        ),
        "portfolio_and_gate_consequence": (
            "Expands Clinical Trials to 228 NCTs (251 studies total) and citation lock to 869 PMIDs while "
            "keeping metformin off-portfolio (sporadic ALS deprioritized; C9orf72 PKR/RAN hypothesis unproven "
            "pending controlled human CNS p-PKR and NfL proof; 0 tier changes across 57 hypotheses)."
        ),
        "primary_sources": (
            "PMID:43038719;PMID:32690681;PMID:21909419;PMID:28538088;PMID:39893000;"
            "PMID:39767639;PMID:41286450;PMID:39059407;NCT04220021;NCT05966038;NCT03626012;NCT04931862"
        ),
        "verification_anchor": "RUN-P4-017",
    },
]
