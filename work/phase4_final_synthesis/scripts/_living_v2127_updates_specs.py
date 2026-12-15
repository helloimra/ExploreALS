"""v2.12.7 Living Research Log entry (UPD-2026-12-15-05) and RUN-P4-036 metadata."""
from __future__ import annotations

RUN_P4_036_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-036",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/37b_v2127_barretto_visium_projection_audit.py;"
        "work/phase4_final_synthesis/scripts/37_register_living_intake_v2127.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_036_v2127_barretto_visium_projection_audit.json;"
        "registries/statistical_models_and_contrasts.csv;"
        "registries/phase4_unified_portfolio.csv;"
        "registries/living_evidence_updates.csv"
    ),
    "datasets_used": "DS_EDIN_PB;DS001_META",
    "tools_and_skills_used": "source-provenance-verification;living-evidence-intake;scripts.phase4_gates",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-15T09:00:00Z",
    "summary": (
        "Executed v2.12.7 whole-surface Barretto GSE330224 spatial Visium and GSE330130 lumbar multiome "
        "provenance cleanup and statistical overlap alignment (UPD-2026-12-15-05; 0 candidate additions, 0 "
        "tier/rank shifts, 0 frozen-CSV diffs across all 58 hypotheses): verified Tier-A DS_EDIN_PB "
        "(SD004/16 CGND-HRA-02749_BA44, BA44) and DS001_META (NEUDM397JGD, 7 libraries) alongside the "
        "19-cluster cohort_overlap_map.csv OVL_BARRETTO_LSC_MTC registry; replaced all 12 residual Barretto "
        "GSE330224 and GSE330130 attribution echoes previously mislabeled as NYGC (2 EALS-055 evidence-row "
        "projections, 1 EALS-055 rationale, 1 EALS-054 portfolio/summary anchor, 1 CYFIP2 Visium contrast "
        "label, and 7 historical Research Log echoes across 5 entries) while leaving genuine NYGC GSE153960 "
        "and Petrescu GSE313918 attributions untouched; added Barretto et al. 2026 (preprint) plus GSE330224 "
        "and DOI:10.64898/2026.07.24.740361 provenance headers onto the EALS-055 and EALS-056 Visium evidence "
        "cards; aligned the EALS-055 CYFIP2 lumbar ventral-horn Visium contrast (n=32) and EALS-056 DNAJC7 "
        "motor-cortex Layer-5 Visium contrast (n=41) in statistical_models_and_contrasts.csv to "
        "OVL_BARRETTO_LSC_MTC; and installed a permanent whole-surface Layer-1 attribution gate across "
        "compiled Explorer HTML, all 8 standalone monographs, and active CSV ledgers."
    ),
}

V2127_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-15-05",
        "date_iso": "2026-12-15",
        "release_tag": "v2.12.7",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-054;EALS-055;EALS-056",
        "decision_impact": (
            "Sweeps all 12 residual Barretto GSE330224/GSE330130 attribution echoes across active "
            "Explorer dossiers, evidence tables, and Research Log records, aligns EALS-055 and "
            "EALS-056 Visium contrasts to OVL_BARRETTO_LSC_MTC, and locks a permanent Layer-1 gate "
            "(0 tier, rank, or frozen-CSV changes)."
        ),
        "headline": "Barretto GSE330224/GSE330130 Whole-Surface Attribution Sweep & Overlap Alignment",
        "prior_state_or_assumption": (
            "Post-deployment review found 12 residual Barretto GSE330224 spatial Visium and "
            "GSE330130 lumbar multiome echoes still labeled as NYGC across EALS-054, EALS-055 "
            "rationale and evidence rows, statistical contrasts, and five earlier Research Log "
            "entries, while EALS-055 and EALS-056 Visium contrasts remained mapped to "
            "OVL_NYGC_POSTMORTEM without Barretto source headers."
        ),
        "new_evidence_or_revision": (
            "(1) Whole-Surface Barretto Attribution Sweep (12 Echoes): Active-projection sanitizers "
            "and canonical CSV updates replace all 12 residual Barretto GSE330224 Visium (lumbar "
            "ventral horn and non-overlapping motor cortex) and GSE330130 lumbar multiome echoes "
            "previously labeled as NYGC (2 EALS-055 primary evidence projections, 1 EALS-055 "
            "rationale, 1 EALS-054 portfolio and summary anchor, 1 CYFIP2 Visium contrast label, "
            "and 7 echoes across 5 historical Research Log entries), keeping all 12 frozen stage "
            "CSVs at zero diff while leaving genuine NYGC GSE153960 bulk RNA-seq (PMID:36482247) "
            "and Petrescu GSE313918 spatial Visium (PMID:42551425) untouched. "
            "(2) Overlap Alignment, Evidence-Card Headers & Layer-1 Gate: In the active statistical "
            "contrasts ledger, the EALS-055 CYFIP2 lumbar ventral-horn Visium contrast (n=32) and "
            "the EALS-056 DNAJC7 motor-cortex Layer-5 Visium contrast (n=41) are re-mapped from "
            "OVL_NYGC_POSTMORTEM to OVL_BARRETTO_LSC_MTC (DOI:10.64898/2026.07.24.740361; 22 shared "
            "Barretto donors cross-linked to verbatim Edinburgh SD004/16 and NYGC NEUDM397JGD "
            "overlaps), their Explorer evidence cards explicitly surface Barretto et al. 2026 "
            "(preprint) with GSE330224 and DOI:10.64898/2026.07.24.740361, and a permanent Layer-1 "
            "gate guards compiled Explorer HTML, all 8 standalone monographs, and active CSVs."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 58 candidate verdicts, tiers, ranks, 1,091 PMIDs, 961 DOIs, 292 verified "
            "clinical trials, and all 12 frozen historical stage CSVs (0 diffs) while guaranteeing "
            "whole-surface Barretto GSE330224/GSE330130 provenance parity."
        ),
        "primary_sources": "DOI:10.64898/2026.07.24.740361;PMID:42551425;PMID:36482247",
        "verification_anchor": "RUN-P4-036",
    },
]
