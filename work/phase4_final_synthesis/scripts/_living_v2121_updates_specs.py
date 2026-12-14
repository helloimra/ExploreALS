"""v2.12.1 Living Research Log entries (UPD-2026-12-14-03 & UPD-2026-12-14-04) and RUN-P4-030 metadata."""
from __future__ import annotations

RUN_P4_030_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-030",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/31a_refresh_citations_lock_v2121.py;"
        "work/phase4_final_synthesis/scripts/31b_v2121_audit_remediation_eval.py;"
        "work/phase4_final_synthesis/scripts/31_register_living_intake_v2121.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "cache/api_snapshots/international_trials_ledger.json;"
        "work/phase4_final_synthesis/outputs/run_p4_029_v2120_gnomad_biophysics_and_horizon_eval.json;"
        "work/phase4_final_synthesis/outputs/run_p4_030_v2121_audit_remediation_eval.json;"
        "registries/statistical_models_and_contrasts.csv;"
        "registries/datasets_manifest.csv;"
        "registries/phase4_unified_portfolio.csv;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_GNOMAD_V41_CONSTRAINT;DS029_SPILL;DS_PDB_EAAT2_KCC2",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;gnomad-database;chembl-database;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-14T09:50:00Z",
    "summary": (
        "Executed v2.12.1 clinical/safety, attribution, biophysical-uncertainty, and verification remediation: "
        "added dated EU CTIS 2025-522580-15-00 9-country temporary enrollment halt for Phase 2b UNITE-ALS "
        "(NCT07023835 hepatic safety review, 2026-11-06) and AXN-027 Netherlands target N=64 / recruitment start "
        "2026-07-03; corrected EALS-002 ANQUR OLE plasma NfL comparators and MAD/OLE counts, EALS-053 mouse TDI-6570 "
        "vs human SS-1386 split, EALS-056/057/058 Hop 2026 discovery denominators (13,138 vs 69,775) and "
        "Supplementary Data 3/4 labels alongside Farhan 2019 PTVs, EALS-034 ChEMBL 995 records/665 molecules, "
        "EALS-046 Freedman relative PET blockade, EALS-020 VRG50635 registered termination reason, EALS-030 "
        "WO2023235719A2 patent and modeled cADPR sensitivity framing, EALS-006 3-recording KCNQ2 span (12.8-31.0%), "
        "DS_PDB_EAAT2_KCC2 KCC3/mKCC2 manifest wording, and dynamic RUN-P4-029/030 benchmark flags; removed and banned "
        "an orphan Arabidopsis DOI alias (retaining Wingo DOI 10.1038/s41588-025-02291-2); synchronized JS/Python MWC and KCNQ2 sandboxes plus 9 "
        "remaining active gnomAD v4.1.1 projections; and logged 3 Dec-2026 plasma-proteomics Living Watch leads "
        "(1,033 PMIDs, 903 DOIs, 274 trials; 0 portfolio or frozen-CSV changes)."
    ),
}

V2121_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-14-03",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-002;EALS-053;EALS-056;EALS-057;EALS-058;EALS-030;EALS-006;EALS-020;EALS-034;EALS-046",
        "decision_impact": (
            "Adds EU CTIS UNITE-ALS hepatic halt notice, repairs clinical/compound/genetic attributions and "
            "verification flags across active surfaces, synchronizes JS/Python biophysical sandboxes and "
            "active gnomAD v4.1.1 values, and removes an orphan DOI alias (0 verdict or frozen-CSV changes)."
        ),
        "headline": "EU UNITE-ALS Halt, Attribution Precision, Dynamic Verification & JS Parity",
        "prior_state_or_assumption": (
            "Active summaries compressed ANQUR OLE comparators and MAD/OLE counts, merged TDI-6570 with SS-1386, "
            "paired Hop 2026 discovery stats with study totals, lacked the EU CTIS UNITE-ALS halt, used static "
            "RUN-P4-029 pass flags and legacy JS MWC/KCNQ2 sandboxes, and held an orphan Arabidopsis DOI."
        ),
        "new_evidence_or_revision": (
            "(1) Clinical Safety & Attribution Precision: EU CTIS 2025-522580-15-00 logs a 2026-11-06 9-country "
            "temporary halt on screening and randomization in Phase 2b UNITE-ALS (NCT07023835, planned N=240; US "
            "CT.gov active, not recruiting) pending HSAC/DSMB hepatic safety review (75 enrolled continuing; planned "
            "2026-12-15 restart unconfirmed, causality unestablished). AXN-027 EUCT:2025-524019-35-00 updates to "
            "planned N=64 (NL) and 2026-07-03 recruitment start. Corrects EALS-002 ANQUR (NCT05633459) 3 mg OLE "
            "plasma NfL (former 3 mg Day-337 -18% vs baseline p<0.01 and -31% vs placebo p=0.069, n=6; former "
            "10 mg Day-421 -36% vs baseline p=0.01, n=5; 52 MAD and 41 OLE participants) and nominal C9-FTD STMN2 "
            "adj. p=0.113; splits EALS-053 mouse TDI-6570 from human SS-1386 (PMC12970331); separates Farhan 2019 "
            "PTVs (PMID:31768050) from Hop 2026 discovery stats (PMID:41917433; 13,138 vs 69,775; Data 3 MOESM6 / "
            "Data 4 MOESM7) on EALS-056/057/058; updates EALS-020 VRG50635 (NCT06215755) stopping reason, EALS-046 "
            "Freedman relative PET blockade (PMID:16204711), EALS-034 995 ChEMBL rows/665 molecules, EALS-030 "
            "WO2023235719A2 and stylized cADPR prior, and DS_PDB_EAAT2_KCC2 KCC3/mKCC2 manifest wording. "
            "(2) Verification & Model Parity: RUN-P4-029/030 compute published_benchmark_passed dynamically with "
            "live retrieval timestamps, 59/69 comparable gnomAD v4.1.1 shifts (72 queried), PGAM5 Spillman adj. "
            "p=0.158 (synaptosome p=0.148), total plasma EV-CFL1 vs L1CAM+ separation (PMID:42677823), and KCNQ2 "
            "Joseph 3-recording span (12.8-31.0%, PMID:41174170). Removes/bans an orphan Arabidopsis DOI alias "
            "and aligns JS MWC/KCNQ2 sandboxes."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 58 candidate tiers, ranks, and verdicts and all 13 frozen historical CSVs (0 diffs); "
            "hardens active provenance, EU safety tracking, and permanent Layer-1 code gates."
        ),
        "primary_sources": "NCT07023835;NCT05633459;NCT06215755;PMID:31768050;PMID:41917433;PMID:16204711;PMID:41174170;PMID:42677823",
        "verification_anchor": "RUN-P4-030",
    },
    {
        "update_id": "UPD-2026-12-14-04",
        "date_iso": "2026-12-14",
        "release_tag": "v2.12.1",
        "update_category": "LITERATURE_INGESTION",
        "affected_ids": "EALS-043;EALS-044;EALS-045;EALS-002",
        "decision_impact": (
            "Logs 3 December 2026 plasma-proteomics stratification and longitudinal biomarker studies on Living "
            "Watch (0 portfolio additions; 1,033 PMIDs, 903 DOIs), adding an APOE e4 plasma confounder check "
            "and explicit cohort-overlap flags."
        ),
        "headline": "December 2026 Plasma Proteomics Confounder & Longitudinal Biomarker Watch",
        "prior_state_or_assumption": (
            "Biofluid biomarker caveats tracked hemolysis, platelet lysis, and CSF-to-plasma matrix separation "
            "without logging late-2026 Answer ALS APOE e4 plasma confounding or longitudinal pre-symptomatic "
            "and systemic progression SomaScan cohorts."
        ),
        "new_evidence_or_revision": (
            "(1) APOE e4 Systemic Plasma Confounder (Peer-Reviewed): Shvetcov et al. (eBioMedicine Dec 9, 2026, "
            "PMID:43159808; Answer ALS cohort, overlapping OVL_ANSWERALS_IPSC) identify a 44-protein immune-enriched "
            "plasma signature that classifies APOE e4 genotype (AUC 0.98 in ALS, 0.86 in non-ALS MND) rather than "
            "diagnosing ALS, is already elevated at baseline in unimpaired carriers, and is absent in iPSC motor-neuron "
            "multi-omics, while PHGDH, TBCA, and NfL track decline. Plasma biomarker panels on EALS-043/044/045 "
            "and EALS-002 require APOE e4 genotype and systemic-inflammation sensitivity checks. "
            "(2) Longitudinal Plasma Preprints (Overlap-Flagged; 0 Additions): Two December/November 2026 medRxiv "
            "SomaScan preprints are logged strictly as preprints with cohort-overlap boundaries: Pre-fALS "
            "(DOI:10.64898/2026.12.08.26369462; 517 CSF and 1,649 plasma samples across 38 phenoconverters, 70 ALS, "
            "137 pre-symptomatic carriers, 163 controls; overlaps OVL_CREATE_BENATAR_PREFALS, non-independent) "
            "suggests compensatory systemic shifts precede neuroaxonal injury, and Answer ALS serial plasma "
            "(DOI:10.64898/2026.11.15.26368153; overlaps OVL_ANSWERALS_IPSC) finds progression-tracking plasma "
            "proteins are largely systemic and motor-neuron-independent, reinforcing separation of prognostic "
            "baseline NfL from longitudinal PD endpoints. Mechanistic C/EBPgamma bioRxiv preprint "
            "(10.64898/2026.12.01.770603) is deferred pending peer review."
        ),
        "portfolio_and_gate_consequence": (
            "Holds all 3 biomarker studies on Living Watch (0 portfolio additions, 58 hypotheses unchanged), "
            "locks 1,033 PMIDs and 903 DOIs, and enforces APOE e4 and shared-cohort overlap hygiene on plasma panels."
        ),
        "primary_sources": "PMID:43159808;10.64898/2026.12.08.26369462;10.64898/2026.11.15.26368153",
        "verification_anchor": "RUN-P4-030",
    },
]
