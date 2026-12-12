"""Specifications for ExploreALS v2.10.2 Living Research Log update (UPD-2026-12-12-09) and RUN-P4-024.

Compiles the Owner-approved independent external off-portfolio review intake:
  - Matched-control Dargan GSE299341 TDP-43 KD Soma-vs-Neurite reanalysis (5 vs 5 Neurite, 4 vs 5 Soma
    excluding 541-read TDP43.20; DESeq2 median-of-ratios excluding MT-*, RPL*, RPS*, MALAT1, NEAT1) plus
    paired Boyden-chamber (4 vs 5, df=7) sensitivity, refreshing RUN-P4-006 and active EALS-054/055 records.
  - Aligned joint 19-library HC3-robust interactions (NADSYN1 - CYFIP2, ELK1, TRAPPC12, TDP-43-responsive
    nuclear MALAT1/NEAT1 comparator check) and live-verified Moffatt 2026 (PMID:41398473, GSE288185) scope.
  - Negative off-portfolio candidate evaluations held off-portfolio (0 additions): HP1BP3, CSF CTSS-CST3/CTSZ,
    and CSF LDHA-LDHB (Trautwig DIA + hemolysis/ALB, NEALS PXD035026 ICC + hemolysis/visit-slope, Spillman, NYGC, Hop, gnomAD).
"""
from __future__ import annotations

RUN_P4_024_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-024",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/25a_refresh_citations_lock_v2102.py;"
        "work/phase4_final_synthesis/scripts/25b_v2102_dargan_compartment_and_offportfolio_eval.py;"
        "work/phase4_final_synthesis/scripts/07_living_intake_v15_nadsyn1_cyfip2_eval.py;"
        "work/phase4_final_synthesis/scripts/25_register_living_intake_v2102.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_024_v2102_dargan_compartment_and_offportfolio_eval.json;"
        "work/phase4_final_synthesis/outputs/run_p4_006_living_nadsyn1_cyfip2_eval.json;"
        "registries/living_evidence_candidates.csv;"
        "registries/statistical_models_and_contrasts.csv;"
        "registries/living_evidence_updates.csv;"
        "schemas/verified_citations_lock.json"
    ),
    "datasets_used": (
        "DS045_TRAUT;DS_PXD035026_NEALS_CSF;"
        "DS029_SPILL;DS001_COUNTS;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": "pubmed-database;source-provenance-verification;living-evidence-intake;carbon_als.loaders;uv-python",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-12T21:45:00Z",
    "summary": (
        "Matched-control Dargan GSE299341 TDP-43 knockdown Soma-vs-Neurite reanalysis (5 vs. 5 Neurite, 4 vs. 5 Soma "
        "excluding 541-read TDP43.20; DESeq2 median-of-ratios excluding mitochondrial, ribosomal, MALAT1, and NEAT1 genes) "
        "plus paired Boyden-chamber (4 vs. 5, df=7) sensitivity refreshing RUN-P4-006 and active EALS-054/055 records. "
        "NADSYN1 (EALS-054) rises in Soma (+0.497, p=0.000980) with non-significant Neurite change (-0.236, p=0.0792; "
        "aligned joint 19-library HC3-robust interaction -0.785, p=2.23e-4; paired 4 vs. 5 -0.805, Welch p=0.00137; "
        "attenuating to -0.362 [paired p=0.0741] against TDP-43-responsive nuclear MALAT1/NEAT1), whereas CYFIP2 (EALS-055) "
        "drops uniformly (Soma -0.787, p=7.09e-7; Neurite -0.685, p=0.000499; joint interaction +0.076, p=0.356; NADSYN1 "
        "minus CYFIP2 -0.861 [-1.329, -0.393], p=0.00136, paired -0.876 Welch p=0.00330), alongside neurite-over-soma "
        "interactions on ELK1 (+0.839, p=1.05e-6) and TRAPPC12 (-0.400, p=0.0104). Synced EV-LIV-004/005/006 SHA-256 "
        "anchors, locked 3 net-new PMIDs plus 3 legacy PMID-record DOI backfills (989 PMIDs, 861 DOIs, 233 NCTs; 0 retractions; "
        "Moffatt 2026 PMID:41398473 GSE288185 spans 74 mouse CAD/N2A + 12 human iPS MN GSM8760928-GSM8760939 mis-tagged "
        "Mus musculus), and evaluated 3 off-portfolio leads held off-portfolio (HP1BP3, CSF CTSS-CST3/CTSZ, CSF LDHA-LDHB "
        "NEALS intraclass correlation ICC=0.0081 across 14 patients/54 visits, unlinked to hemolysis or visit slope) with zero "
        "tier, rank, verdict, or historical-ledger shifts."
    ),
}

V2102_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-12-09",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.2",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-054;EALS-055;EALS-040;EALS-041;EALS-017;EALS-039",
        "decision_impact": (
            "Updates active EALS-054 (NADSYN1) and EALS-055 (CYFIP2) records to matched-control Dargan GSE299341 "
            "estimates (superseding archived v1.5 neurite figures) and refreshes three contrast checksums. "
            "Logs three non-admitted off-portfolio evaluations (HP1BP3, CTSS-CST3/CTSZ, LDHA-LDHB); all 58 verdicts hold."
        ),
        "headline": "Matched-Control Dargan Compartment Reanalysis (NADSYN1/CYFIP2) and Off-Portfolio Negative Evaluations",
        "prior_state_or_assumption": (
            "Earlier v1.5 summaries for EALS-054 (NADSYN1) and EALS-055 (CYFIP2) pooled hnRNPA1 controls (n=5 vs. 11) "
            "in Dargan GSE299341 and retained the failed 541-read Soma library TDP43.20. Those uncleaned contrasts "
            "reported NADSYN1 neurite depletion (-0.384, p=0.00417), apparent Soma depletion (-0.625), and distorted CYFIP2 Soma loss (-2.394)."
        ),
        "new_evidence_or_revision": (
            "(1) Matched-Control Dargan GSE299341 Compartment Reanalysis (EALS-054, EALS-055, EALS-040, EALS-041): "
            "Matched TDP-43 knockdown libraries (5 vs. 5 Neurite, 4 vs. 5 Soma excluding 541-read TDP43.20; DESeq2 "
            "median-of-ratios excluding mitochondrial, ribosomal, MALAT1, and NEAT1 genes; PMID:40737092) supersede "
            "earlier pooled-control figures on active EALS-054/055 surfaces (archived v1.5 log and historical ledgers "
            "unchanged). NADSYN1 (EALS-054) rises in Soma (+0.497, p=0.000980; matching Brown 2022 bulk +0.481, "
            "PMID:35197628) with non-significant Neurite change (-0.236, p=0.0792; joint 19-library HC3-robust "
            "interaction -0.785, p=2.23e-4; paired 4 vs. 5 chambers -0.805, Welch p=0.00137; attenuating to -0.362, "
            "paired p=0.0741 against TDP-43-responsive nuclear MALAT1/NEAT1 comparators). CYFIP2 (EALS-055) depletes "
            "uniformly (Soma -0.787, p=7.09e-7; Neurite -0.685, p=0.000499; interaction +0.076, p=0.356; NADSYN1 minus "
            "CYFIP2 -0.861, 95% CI -1.329 to -0.393, p=0.00136, paired -0.876, p=0.00330). Neurite-over-soma "
            "interactions confirm ELK1 (+0.839, p=1.05e-6) and TRAPPC12 (-0.400, p=0.0104); Moffatt 2026 "
            "(PMID:41398473, GSE288185: 74 mouse CAD/N2A plus 12 human iPS MN GSM8760928-GSM8760939 mis-tagged Mus "
            "musculus) stays a cited comparator. "
            "(2) Off-Portfolio Candidate Negative Evaluations (0 Additions): "
            "HP1BP3 (Shiga 2012 cell-line splicing, PMID:22900096; constrained LOEUF=0.320) is held on null Hop 2026 "
            "(P=0.225, PMID:41917433), splice-blind NYGC bulk (p=0.054-0.929), and Spillman synaptosomes (p=0.584; "
            "homogenate +0.403, p=0.0314). Total-peptide CSF CTSS-CST3/CTSZ is null in Trautwig DIA (+0.092, p=0.208; "
            "+0.071, p=0.343 vs. CHI3L1 +0.647, p=3.25e-5, PMID:40375307; Hop P=0.049-0.499). CSF LDHA-LDHB rises in "
            "Trautwig (+0.228, p=0.000283, surviving HBA1/HBB/ALB adjustment; Nakamura 2024 PMID:39624674; distinct from "
            "Tendulkar 2026 PMID:41996350 genetic LDHB loss-of-function; Hop P=0.351-0.991) but shows poor within-patient "
            "longitudinal repeatability in NEALS PXD035026 (intraclass correlation ICC=0.0081 across 14 patients, 54 "
            "visits vs. LDHB 0.7006, CHI3L1 0.9027, PMID:37646115; unlinked to hemolysis or visit slope)."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps all 58 candidate tiers, ranks, verdicts, hurdle counts, and historical ledgers unchanged. "
            "Sharpens EALS-054 (NADSYN1) validation to separate mature versus intron-15-retained RNA and absolute protein "
            "across soma and distal processes, refreshes three contrast checksums, and locks 989 verified PMIDs and 861 DOIs."
        ),
        "primary_sources": (
            "PMID:40737092;PMID:35197628;PMID:41398473;PMID:22900096;PMID:41917433;"
            "PMID:40375307;PMID:37646115;PMID:39624674;PMID:41996350"
        ),
        "verification_anchor": "RUN-P4-024",
    },
]
