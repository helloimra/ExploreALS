"""Specifications for ExploreALS v2.10.1 Living Research Log update (UPD-2026-12-12-08) and RUN-P4-023.

Compiles all Owner-approved independent-audit intake items (AUD-B1 through AUD-B7):
  - AUD-B1: EALS-001 monograph fixes (Brown 2022 Motor Cortex OR=3.89 / 3.00x detection ratio vs
            Lumbar OR=0.38; Keuss 2026 Fig. 4e p=0.052 optical Pr vs Fig. 4d VGlut1 autaptic spinal
            iMNs [44-110% control] + non-recovery of active sites ED 11a and synapse density ED 7c,d/11b)
  - AUD-B2: EV-B6-046 and EV-B6-047 linked cleanly to OVL_MIROCALS_N220
  - AUD-B3: Public export of frozen v1.4 53-row phase3_calibration_53_benchmark.csv + small-N caveat
  - AUD-B4: 78 primary-data-verified SE/95% CI intervals backfilled + EV-B3-020 format normalized (22 -> 100/214; primary frequentist 5 -> 83/113)
  - AUD-B5: Balanced 3-paper L1CAM NDEV caveat (PMID:34092791, PMID:38868956, PMID:40210837)
  - AUD-B6: RUN-P4-023 donor-level Spillman 2026 8-protein presynaptic normalization & Trautwig 2025
            ALB BCSFB dilution + Rothstein 2025 Fig. 7a QC / Day-60 split + Ellis 2026 / Watanabe 2025 /
            Ionescu 2025 / Maselli 1993 / Chakraborty 2026 PFKFB3!=PFKP guardrails + 17 new PMIDs locked
  - AUD-B7: Tab 1 deterministic gate-readiness order clarity alongside Evidence Basis sort toggle
"""
from __future__ import annotations

RUN_P4_023_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-023",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/24a_refresh_citations_lock_v2101.py;"
        "work/phase4_final_synthesis/scripts/24b_v2101_external_audit_and_ci_backfill.py;"
        "work/phase4_final_synthesis/scripts/24_register_living_intake_v2101.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_023_v2101_external_audit_verification.json;"
        "work/phase4_final_synthesis/outputs/v2101_verified_se_ci_backfill.json;"
        "work/phase4_final_synthesis/outputs/phase3_calibration_53_benchmark.csv;"
        "work/phase4_final_synthesis/outputs/phase3_calibration_53_benchmark_metadata.json;"
        "registries/statistical_models_and_contrasts.csv;"
        "registries/living_evidence_updates.csv;"
        "schemas/verified_citations_lock.json"
    ),
    "datasets_used": "DS_CRYPTIC;DS029_SPILL;DS045_TRAUT;DS005_BYE;DS001_ONEILL;DS003_PB",
    "tools_and_skills_used": "pubmed-database;source-provenance-verification;living-evidence-intake;uv-python",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-12T17:05:00Z",
    "summary": (
        "Independently verified the December 2026 external scientific review across 11 hash-pinned public sources "
        "and 26 core citations (locking 17 net-new PMIDs to 986 PMIDs / 858 DOIs / 233 NCTs; 0 retractions). "
        "Corrected three EALS-001 monograph attributions (Brown 2022 Motor Cortex OR=3.89 / 3.00x detection ratio "
        "vs Lumbar OR=0.38; Keuss 2026 Fig. 4e p=0.052 optical release probability vs Fig. 4d VGlut1 autaptic spinal iMNs plus "
        "unrescued active synapse number and dendritic synapse density), anchored EV-B1-002 to Brown 2022 Suppl. Data 6, linked EV-B6-046 and EV-B6-047 to OVL_MIROCALS_N220, "
        "exported the frozen 53-row 0/16 calibration benchmark (2/4 Core passing; 17.1% illustrative i.i.d. upper bound), backfilled "
        "78 primary-verified SE and 95% CI records (100/214 total; 83/113 primary frequentist, covering 100% of computable "
        "donor-level frequentist contrasts, plus EV-B3-020 format normalization) with explicit interval notes on all 30 remaining "
        "author-summary-without-SE and non-interval rows, added balanced L1CAM NDEV caveats across EALS-001/002/006, and executed two "
        "donor-level extensions (Spillman 2026 8-protein presynaptic normalization and Trautwig 2025 CSF ALB "
        "compositional/BCSFB checks with finite-df HC3 OLS interaction tests); zero tier, rank, verdict, or frozen-ledger changes."
    ),
}

V2101_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-12-08",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-002;EALS-006;EALS-014;EALS-018;EALS-031;EALS-039",
        "decision_impact": (
            "Fixes three EALS-001 monograph attributions (superseding archived UNC13A ledger text), links MIROCALS contrasts to the N=220 overlap group, "
            "exports the 53-row 0/16 benchmark, backfills 78 SE/95% CI records (100/214 populated; 83/113 primary frequentist), adds L1CAM NDEV caveats, and logs synaptosome/CSF albumin checks; 58 verdicts hold."
        ),
        "headline": "Independent Review Fixes: UNC13A Monograph, MIROCALS Overlap, Uncertainty Records, and Synaptosome Checks",
        "prior_state_or_assumption": (
            "EALS-001 monograph assigned Brown Motor Cortex OR=3.89 to NYGC spinal cords, called the NMJ glutamatergic, "
            "and placed Keuss p=0.052 on Fig. 4d; both MIROCALS contrast rows lacked the N=220 overlap link; "
            "5/113 primary frequentist contrasts carried SE or 95% CI; the 53-row calibration benchmark CSV was not publicly exported."
        ),
        "new_evidence_or_revision": (
            "(1) Monograph Fixes, Overlap, Calibration & Uncertainty: "
            "Aligned EALS-001 to ALS-TDP motor-cortex HiSeq vs. NovaSeq detection (29/94 vs. 11/107, OR=3.89, 95% CI 1.73-9.22, "
            "3.00x ratio, p=3.38e-4; cervical OR=4.64, lumbar OR=0.38; library-level, platform confounded; PMID:35197628). "
            "Assigned Keuss 2026 p=0.052 to Fig. 4e cortical optical release probability while separating Fig. 4d VGlut1 autaptic "
            "spinal motor-neuron currents (44-110% of control, not cholinergic NMJ), unrescued active synapse number (Extended Data "
            "Fig. 11a), and dendritic synapse density (Extended Data Figs. 7c,d/11b; PMID:43015463; omitting post-hoc 24-35% FOV index "
            "on 0-88 overdispersion; archived UNC13A ledger superseded). Linked MIROCALS contrasts to N=220 overlap, exported 53-row "
            "0/16 benchmark (2/4 Core; 17.1% one-sided 95% upper bound if independent), backfilled 78 primary SE/95% CI records "
            "(100/214 total; 83/113 frequentist; MERIDIAN normalized), and balanced L1CAM NDEV caveats (PMID:34092791,PMID:38868956,PMID:40210837). "
            "(2) Synaptosome, CSF Albumin & Literature Context: "
            "Distinct from pooled Aly 2023 spinal synaptoneurosomes (PMID:37488208,PMID:37698628), Spillman 2026 C9-FTD frontal synaptosomes "
            "(n=20) normalized to 8 presynaptic markers attenuate UNC13A (-0.077 log2FC, p=0.649; raw-pivot -0.205, SYP -0.347) while "
            "NPTX2 (n=5 vs. 10, probable left-censoring) stays depleted (-1.002 log2FC, p=0.0272; homogenate p=0.197). In Trautwig 2025 "
            "CSF (72 controls, 50 sALS, 43 C9orf72), albumin tracks C1q (r=+0.409) and opposes NPTX2 (r=-0.731, p=3.09e-13; BCSFB + "
            "DIA-MS closure); neither sALS (+ALB interaction p=0.941, within-group p=0.251) nor C9orf72 (+ALB interaction p=0.373, "
            "within-group p=0.0246; Zhou PMID:36989373) differs from controls (Hobin p=0.27 PMID:42404435). Logged Rothstein Fig. 7a QC "
            "and Day-60 110 all-high/18 all-low/0 mixed split (POM121 in vitro; PMID:40753166), Ellis STMN2 translation loss "
            "(PMID:42343570), Watanabe REST (PMID:40707625), Ionescu muscle miR-126/TDP-43 NMJ (PMID:41044342), Maselli NMJ "
            "(PMID:8105377), and PFKFB3 (PMID:41807755) vs. EALS-039 PFKP."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 58 candidate tiers, ranks, verdicts, hurdle counts, and frozen historical ledgers unchanged. "
            "Refines EALS-001/002 factorial endpoints toward sustained evoked output per originally enrolled motor unit "
            "alongside contact retention, per-contact Munc13-1/SCG10 protein, and direct muscle controls, and upgrades "
            "public provenance across monographs, contrasts, and citations (986 PMIDs / 858 DOIs)."
        ),
        "primary_sources": (
            "PMID:35197628;PMID:43015463;PMID:34092791;PMID:38868956;PMID:40210837;PMID:37488208;"
            "PMID:37698628;PMID:42404435;PMID:36989373;PMID:40753166;PMID:42343570;PMID:40707625;"
            "PMID:41044342;PMID:8105377;PMID:41807755"
        ),
        "verification_anchor": "RUN-P4-023",
    },
]
