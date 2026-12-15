"""v2.12.5 Living Research Log entries (UPD-2026-12-15-01..02) and RUN-P4-034 metadata."""
from __future__ import annotations

RUN_P4_034_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-034",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/35a_refresh_citations_lock_v2125.py;"
        "work/phase4_final_synthesis/scripts/35b_v2125_it_aso_csf_and_mune_calibration_eval.py;"
        "work/phase4_final_synthesis/scripts/35_register_living_intake_v2125.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "registries/clinical_trials_ledger.csv;"
        "work/phase4_final_synthesis/outputs/run_p4_034_v2125_it_aso_csf_and_mune_calibration_eval.json;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS045_TRAUT",
    "tools_and_skills_used": "pubmed-database;clinical-trials-database;source-provenance-verification;living-evidence-intake",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-15T00:55:00Z",
    "summary": (
        "Executed v2.12.5 Living Research Log synthesis, live trial refresh, and targeted monograph/card "
        "synchronization installing the 2-Axis Intrathecal PS-ASO CSF Sentinel (UPD-2026-12-15-01: "
        "undepleted DS045_TRAUT TMT/DIA same-direction concordance with VALOR non-Ig hits after removing "
        "high-leverage treatment-induced IGHM/JCHAIN, N=34 quantitative adult SMA 12 mg steric 2'-MOE "
        "nusinersen Axis A module replication across Heidelberg Cebulla 2025 and Milan Faravelli 2023 plus "
        "Essen Lu 2024 Cohort 2 n=10 unaltered 6-mo comparator vs selective VALOR IGHM t_pred=+4.136 / "
        "JCHAIN Axis B sentinel anchored to 3-yr VALOR+OLE safety) and Human Post-Arrest Motor-Unit Recovery "
        "Calibration (UPD-2026-12-15-02: 3-yr VALOR+OLE HHD vs 1M-trial 1-yr EMPOWER simulation, Vermeer "
        "2026 36-mo ATEND, Bjelica 2025 4.5-yr CMAP, Kariyawasam 2020 MScanFit MUNE vs flat LSMUP, Ros 2025 "
        "baseline RNS 38% overall / 51% non-sitters, Ebersbach 2023 cross-sectional M50 13.8-mo lead in "
        "83.8%, and Wolff 2026 ROCK-ALS MUNIX-10): locked 9 net-new peer-reviewed PMIDs plus 2 PMID-record "
        "DOI backfills and 2 net-new plus 2 refreshed CT.gov records to 1,076 PMIDs, 946 DOIs, and 258 "
        "ClinicalTrials.gov records (283 total studies) with 0 portfolio additions and 0 frozen-CSV changes "
        "across all 58 hypotheses."
    ),
}

V2125_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-15-01",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.5",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-017",
        "decision_impact": (
            "Installs a 2-Axis Intrathecal PS-ASO CSF Sentinel across EALS-001, EALS-002, EALS-006, and "
            "EALS-017 without changing tiers or ranks: Axis A shared macrophage/endolysosomal module "
            "remodeling is not a steric-SSO kill-switch, while Axis B selective IgM/JCHAIN tracks "
            "3-year gapmer neuroinflammation under chemistry, dose, and disease confounding."
        ),
        "headline": "Two-Axis Intrathecal PS-ASO CSF Sentinel: Shared Macrophage Remodeling vs. Selective IgM/JCHAIN",
        "prior_state_or_assumption": (
            "Intrathecal PS-ASO CSF remodeling had not been partitioned into benign shared myeloid/synaptic "
            "clearance versus selective IgM/JCHAIN neuroinflammation across human ALS and SMA proteomes, "
            "nor had undepleted Trautwig TMT/DIA concordance been evaluated after removing IgM/JCHAIN leverage."
        ),
        "new_evidence_or_revision": (
            "(1) Axis A Shared Non-Blood Module & Undepleted Trautwig Concordance: Joining undepleted "
            "DS045_TRAUT (PMID:40375307; 50 uL neat TMT and site-imbalanced DIA) to VALOR Day-113 CSF "
            "(PMID:41850233, NCT02623699; intrathecal vehicle-LP placebo; 1,106 proteins, 51 padj<0.05, "
            "56 padj<0.10) shows unstratified TMT Sporadic-Control collapses (r=+0.0978, p=0.495) because "
            "treatment-induced VALOR IGHM (+3.5435) and JCHAIN (+1.7155) contrast with flat untreated sALS "
            "baselines (-0.2044, -0.0814); excluding IGHM/JCHAIN (n=49 TMT, n=48 DIA) restores same-direction "
            "concordance with untreated ALS remodeling in both TMT (Sporadic r=+0.7369 p=1.58e-9, 39/49; C9 "
            "r=+0.6997 p=2.22e-8) and DIA (ALS r=+0.8216 p=8.36e-13, 44/48; UMilan 0 Controls, MGH 0 ALS). "
            "Across N=34 adult SMA patients on 12 mg steric 2'-MOE nusinersen (pediatric efficacy ENDEAR "
            "NCT02193074 [stopped early for efficacy], CHERISH NCT02292537; Heidelberg Cebulla 2025 "
            "PMID:40085221 n=24 [n=11 at 42 mo; Kessler 2020 PMID:31903607 n=10 overlap separated] plus "
            "Milan Faravelli 2023 PMID:37543540 n=10 r=+0.3549 p=0.0543 / MOESM10 r=+0.3820 p=0.0372; "
            "Essen Lu 2024 PMID:38750052 Cohort 2 n=10 unaltered at 6 mo), Cebulla TMT replicates 46/49 "
            "(10 mo) to 49/49 (42 mo, n=11; zero plasma-leak donors TMT r=+0.7139, LFQ r=+0.9038), marking "
            "Axis A remodeling (incl. VALOR GPNMB 4.62x MS) as non-lethal class biology. "
            "(2) Axis B Selective IgM/JCHAIN Sentinel: VALOR elevates IGHM 11.66x (padj=4.68e-6) and JCHAIN "
            "3.28x (padj=0.0163; IGHA1/2, IGHG1-4, ALB padj=1.0) vs nusinersen IGHM (0.86x-1.30x; "
            "studentized t_pred=+4.136, leverage 0.7215, p=1.45e-4), tracking 3-yr VALOR+OLE (NCT03070119, "
            "Miller 2026 PMID:41661214) CSF WBC>10 (79.8%, 83/104), baseline-normal high protein shift "
            "(88.2%, 60/68; 26.9% TEAE), and serious neuro AEs (8.7%, 9/104), confounded by 8.3x dose, "
            "chemistry, disease, and equal-volume vs equal-mass prep."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001 (UNC13A), EALS-002 (STMN2), EALS-006 (KCNQ2), shared intrathecal 2'-MOE "
            "platform priors, and EALS-017 (GPNMB/CHIT1) with the 2-Axis CSF Sentinel and adds pediatric "
            "ENDEAR (NCT02193074) plus CHERISH (NCT02292537) comparators (0 tier, rank, or frozen-CSV changes)."
        ),
        "primary_sources": (
            "PMID:40375307;PMID:41850233;PMID:40085221;PMID:37543540;PMID:38750052;PMID:31903607;"
            "PMID:41661214;NCT02193074;NCT02292537;NCT02623699;NCT03070119"
        ),
        "verification_anchor": "RUN-P4-034",
    },
    {
        "update_id": "UPD-2026-12-15-02",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.5",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-030",
        "decision_impact": (
            "Calibrates Phase 2/3 functional and neurophysiology horizons across EALS-001, EALS-002, "
            "EALS-006, and EALS-030 to >=18-36 months paired with MScanFit MUNE/MUNIX-10 and NfL "
            "stratification, showing post-arrest recovery tracks dormant motor-unit reactivation "
            "rather than rapid collateral sprouting (0 tier or rank changes)."
        ),
        "headline": "Human Post-Arrest Motor-Unit Recovery Envelopes & >=18-36-Month Neurophysiology Trial Calibration",
        "prior_state_or_assumption": (
            "Phase 2/3 duration and motor-unit biomarker gates on intrathecal splice-rescue leads and "
            "EALS-030 (SARM1) had not been calibrated against multi-year post-arrest human SOD1-ALS and "
            "SMA motor-unit recovery envelopes or ROCK-ALS MUNIX-10 attrition kinetics."
        ),
        "new_evidence_or_revision": (
            "(1) Multi-Year Human Post-Arrest Motor-Unit Recovery Envelopes: In 3-year VALOR+OLE "
            "(NCT03070119, Miller 2026 PMID:41661214), early-start tofersen achieved 27.3% ITT HHD "
            "stability/gain (>=0) at 148 weeks (0% simulated probability across 1 million 72-patient 1-year "
            "EMPOWER-modeled untreated trials of observing >=27.3%, p<0.001; EMPOWER HHD measured only to "
            "1 year; randomized early- vs delayed-start ALSFRS-R p=0.14). Across adult severe 5q-SMA on "
            "36-month risdiplam (Vermeer 2026 PMID:42534524), low-floor ATEND median shifted from 24 to 25 "
            "(p=0.0023, distinct from uncontrolled post-hoc +1-pt 33/55 = 60.0%; 10/11 persistent RULM=0 "
            "completers gained on ATEND vs 16/72 baseline RULM=0). Over 4.5 years of adult SMA nusinersen "
            "(Bjelica 2025 PMID:41174958), net distal CMAP showed no significant gain (peroneal p=0.056, "
            "median p=0.059 [7.8 to 8.4 mV at 18 mo then decline], ulnar p=0.366). Pediatric SMA MScanFit "
            "MUNE (p=0.001) and CMAP (p=0.005) rose with flat sprouting LSMUP (p=0.99; Kariyawasam 2020 "
            "PMID:33106369), while cross-sectional pre-DMT SMA (>=12 yr; Ros 2025 PMID:41369146) showed "
            "38% (39/102) >=5% RNS decrement overall (51%, 27/53 non-sitters; reversibility untested). "
            "(2) ALS MUNIX Lead Time & ROCK-ALS Attrition: Cross-sectional D50-model MUNIX M50 (14.9 mo) "
            "preceded D50 (28.4 mo) by 13.8 months in 83.8% (186/222, reported 84%; Ebersbach 2023 "
            "PMID:36894607). In ROCK-ALS (Wolff 2026 PMID:42235092), fasudil/placebo-pooled MUNIX-10 fell "
            "831 to 705 to 637 (fasudil attenuated MUNIX decline; informative dropout p=0.002), while "
            "age/sex/fasudil-adjusted log(NfL/MUNIX-10) AUC=0.80 (95% CI 0.70-0.91 vs NfL 0.74 [0.62-0.86]; "
            "5-fold CV 0.73 [0.45-0.98]), calibrating pivotal horizons to >=18-36 months."
        ),
        "portfolio_and_gate_consequence": (
            "Syncs EALS-001 (UNC13A), EALS-002 (STMN2), EALS-006 (KCNQ2), and EALS-030 (SARM1) monographs "
            "and portfolio anchors with multi-year human motor-unit recovery envelopes and MUNIX-10 "
            "attrition calibration (0 tier, rank, or frozen-CSV changes), locking 5 net-new PMIDs."
        ),
        "primary_sources": (
            "PMID:41661214;PMID:42534524;PMID:41174958;PMID:33106369;PMID:41369146;"
            "PMID:36894607;PMID:42235092;NCT03070119"
        ),
        "verification_anchor": "RUN-P4-034",
    },
]
