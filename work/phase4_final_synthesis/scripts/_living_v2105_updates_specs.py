"""v2.10.5 Living Research Log entry (UPD-2026-12-13-03) and RUN-P4-027 metadata.

Covers independent external audit verifications:
  - F-001: EALS-004 ceftriaxone CHEMBL161 x human EAAT2 (CHEMBL5130945, PMID:36262387)
    is a 5-min acute MDCK catalytic reuptake assay (>10 uM), not NF-kB astrocyte transcription.
  - F-002: All 14 genes previously labeled 'Open Targets v2.1.1' (22 HTML instances) verified
    live as gnomAD v4.1.1 via Open Targets v4 (correcting v4.1.0 TSV underestimates on SCFD1,
    G2E3, SEC22B, and GDI2).
  - F-011: Dec 8, 2026 Brain Phase 2 TRIALS icerguastat publication (PMID:43152665, NCT05508074)
    confirming 2 unexplained sudden deaths (EALS-021 DROP reinforced) and exploratory
    EV-associated DNAJC7 pharmacodynamic shifts (EALS-056).
"""
from __future__ import annotations

RUN_P4_027_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-027",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/28a_refresh_citations_lock_v2105.py;"
        "work/phase4_final_synthesis/scripts/28b_v2105_external_audit_gnomad_chembl_icerguastat_eval.py;"
        "work/phase4_final_synthesis/scripts/28_register_living_intake_v2105.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_027_v2105_external_audit_gnomad_chembl_icerguastat.json;"
        "registries/living_evidence_updates.csv;"
        "registries/datasets_manifest.csv;"
        "schemas/dataset_files_lock.json"
    ),
    "datasets_used": "DS_GNOMAD_V41_CONSTRAINT",
    "tools_and_skills_used": "chembl-database;opentargets-database;gnomad-database;pubmed-database;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-13T22:45:00Z",
    "summary": (
        "Verified three external review findings against live ChEMBL, Open Targets v4, gnomAD v4.1.1/v2.1.1, "
        "and PubMed APIs: corrected EALS-004 ceftriaxone CHEMBL5130945 (PMID:36262387) to 5-min acute MDCK "
        "catalytic EAAT2 reuptake (>10 uM), relabeled 14 genes (22 active instances) from 'Open Targets v2.1.1' "
        "to gnomAD v4.1.1 (reversing v4.1.0 TSV underestimates on SCFD1, G2E3, SEC22B, and GDI2), ingested "
        "Dec 8, 2026 Brain Phase 2 TRIALS icerguastat (PMID:43152665, NCT05508074: 2 unexplained sudden deaths "
        "on EALS-021 and exploratory EV-DNAJC7 shifts on EALS-056), and normalized DS001_FEAT/DS_ELIG_BED "
        "checksums to canonical LF."
    ),
}

V2105_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-13-03",
        "date_iso": "2026-12-13",
        "release_tag": "v2.10.5",
        "affected_ids": "EALS-004;EALS-014;EALS-015;EALS-016;EALS-018;EALS-021;EALS-023;EALS-053;EALS-056",
        "update_category": "MODEL_REVISION",
        "decision_impact": (
            "Zero tier, rank, or verdict shifts across all 58 hypotheses; prospectively corrects "
            "EALS-004 ChEMBL assay wording, 14-gene gnomAD v4.1.1 labels, EALS-053 TBK1-inhibition "
            "phrasing, LF dataset locks, and logs Brain 2026 Phase 2 icerguastat safety and EV-DNAJC7 shifts."
        ),
        "headline": "EALS-004 Assay Fix, 14-Gene gnomAD v4.1.1 Provenance & Brain 2026 Icerguastat",
        "prior_state_or_assumption": (
            "Active summaries labeled ceftriaxone CHEMBL5130945 as EAAT2 transcriptional potency, "
            "14 Open Targets v4 constraints as v2.1.1, EALS-053 as excluding TBK1 without specifying "
            "inhibition, and tracked NCT05508074 via registry summary only."
        ),
        "new_evidence_or_revision": (
            "(1) Primary ChEMBL & 14-Gene gnomAD v4.1.1 Corrections (EALS-004/014/015/016/018/023/053): "
            "Live ChEMBL confirms ceftriaxone (CHEMBL161) has one human EAAT2 activity (CHEMBL5130945, "
            "PMID:36262387: EC50 > 10 uM in a 5-min acute MDCK reuptake assay), which tests direct catalytic "
            "activation rather than 24-72 h NF-kB astrocyte transcription (PMID:18326497); EALS-004 remains "
            "excluded on Phase 3 futility (NCT00349622, PMID:25297012). Across all 14 genes previously labeled "
            "'Open Targets v2.1.1' (SCFD1, G2E3, SEC22B, STX5, GOSR1, NSF, GDI2, C1QA/B/C, CHMP7, CHMP2B, "
            "FBXL5, IREB2), live Open Targets v4 matches gnomAD v4.1.1 (14/14 within 0.001; 0/14 match legacy "
            "v2.1.1), correcting v4.1.0 TSV underestimates on SCFD1 (LOEUF 0.809 to 0.472, pLI 0.996), SEC22B "
            "(1.829 to 0.541, pLI 0.939), G2E3 (0.600 to 0.500), and GDI2 (0.774 to 0.580). Active EALS-053 "
            "prose specifies excluded TBK1 inhibition (distinct from EALS-058 restoration), and bundled git "
            "datasets DS001_FEAT and DS_ELIG_BED are re-locked to canonical LF SHA-256 digests. "
            "(2) Brain 2026 Phase 2 Icerguastat Readout & EV-DNAJC7 Shift (EALS-021/056): "
            "The Dec 8, 2026 Brain TRIALS publication (PMID:43152665, NCT05508074; N=51 bulbar ALS, 41 at 6 mo) "
            "confirms null ITT ALSFRS-R, baseline imbalance, and 5/34 (14.7%) vs. 2/17 (11.8%) deaths including "
            "2 unexplained sudden deaths prompting cardiac monitoring (reinforcing EALS-021 DROP), while "
            "reporting exploratory between-arm shifts in EV-associated DNAJC7, plasma TGF-beta1, and urinary "
            "p75ECD/creatinine (logged as unvalidated pharmacodynamic readouts on EALS-056)."
        ),
        "portfolio_and_gate_consequence": (
            "All 58 decisions and frozen historical CSVs remain unchanged; active web projections, "
            "subnode cards, and LF dataset verifiers now match live primary sources, with EALS-021 "
            "cardiac safety and EALS-056 exploratory EV-DNAJC7 context synchronized."
        ),
        "primary_sources": "PMID:36262387;PMID:18326497;PMID:25297012;PMID:43152665;NCT05508074;NCT00349622",
        "verification_anchor": "RUN-P4-027",
    }
]
