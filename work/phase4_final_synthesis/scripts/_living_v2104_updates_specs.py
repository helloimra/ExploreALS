"""Specifications for ExploreALS v2.10.4 Living Research Log update (UPD-2026-12-13-02) and RUN-P4-026.

Compiles two independently verified primary-data analyses (zero portfolio additions, zero frozen-ledger diffs):
  1. Background-controlled non-splicing TDP-43 proteome collapse (Brown 2022 MOESM11/13 + Bryce-Smith 2025 +
     Kozareva 2025 iNeuron KD & Table S15) plus Guise 2024 single-motor-neuron whole-proteome baseline shift
     (71.4%-76.8% global decline; canonical splicing controls also non-significant) and 4-stratum E3 ubiquitin
     ligase detection ceiling (15/18 = 83.3% missing; CRBN, HUWE1, STUB1 detected; TRIM21 absent in 0/4 strata
     vs. bulk mixed-cell C9orf72 FTLD +0.160, p=0.662).
  2. Human cGAS (EALS-053) assay-stratified ChEMBL biochemical vs. THP-1 cellular SAR (exposing binding-annotated
     assay pooling on Lama 2019 G140 14.0 vs. 1,700 nM curated via Zhao 2022 onto regioisomer CHEMBL5174318 vs.
     G150 10.2 primary / 10.1 echo median vs. 1,960 nM; Ventus Compound 36 32.0 vs. 60.0 nM; Eli Lilly
     WO2024137752A1 2.0-8.0 nM biochemical benchmarks & cyanogenic/fluoroethoxy alerts), patent landscape,
     ClinicalTrials.gov v2 check (0 active ALS direct cGAS/STING inhibitor trials), and matched-dose ICH M12
     Riluzole CYP1A2 modeled bounds.
"""
from __future__ import annotations

RUN_P4_026_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-026",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/27a_refresh_citations_lock_v2104.py;"
        "work/phase4_final_synthesis/scripts/27b_v2104_nonsplicing_guise_and_cgas_sar_eval.py;"
        "work/phase4_final_synthesis/scripts/27_register_living_intake_v2104.py"
    ),
    "output_artifacts": (
        "work/phase4_final_synthesis/outputs/run_p4_026_v2104_nonsplicing_guise_and_cgas_sar_eval.json;"
        "registries/living_evidence_updates.csv;"
        "registries/analysis_runs.csv;"
        "schemas/verified_citations_lock.json"
    ),
    "datasets_used": "DS_CRYPTIC;DS_BRYCE_APA",
    "tools_and_skills_used": "pubmed-database;chembl-database;clinical-trials-database;source-provenance-verification;living-evidence-intake;carbon_als.medchem;uv-python",
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-13T03:30:00Z",
    "summary": (
        "Independently evaluated Brown 2022 operationally non-splicing, non-alternative-last-exon Ribo-seq depleted "
        "genes (n=66; 0/66 in portfolio vs. 8/34 splicing genes) against each proteomics cohort's own null background "
        "(Kozareva 2025 preprint iNeuron knockdown n=38, -0.352 vs. -0.005 log2FC, two-sided p=9.25e-11, 89.5% down, "
        "1,000-draw permutation null FPR=0.049; C9orf72 FTLD n=37, -0.292 vs. -0.064 log2FC, one-sided p=0.0293, "
        "two-sided p=0.0587; Umoh FTD null two-sided p=0.180) and quantified Guise 2024 single-motor-neuron baseline "
        "shifts (71.4%-76.8% of 2,434-2,629 proteins down; null background 76.9%-81.9% down, -0.920 to -1.110 log2FC; "
        "even canonical splicing controls n=11-12 fail two-sided p<0.05 at p=0.054-0.291, leaving non-splicing "
        "enrichment null at p=0.155-0.979) plus a 4-stratum union E3 ubiquitin ligase detection ceiling (15/18 = 83.3% "
        "undetected; CRBN, HUWE1, and STUB1 detected; TRIM21 absent in 0/4 strata vs. bulk mixed-cell C9orf72 FTLD "
        "+0.160, p=0.662 null). On EALS-053 (CGAS), assay-stratifying ChEMBL binding-annotated records separated "
        "biochemical from THP-1 cellular IC50s (primary Lama 2019 G140 14.0 vs. 1,700 nM curated via Zhao 2022 review "
        "onto regioisomer CHEMBL5174318 vs. G150 10.2 primary / 10.1 echo median vs. 1,960 nM, 1.37x enzyme ratio, "
        "refuting naive 857 nM pooling cliffs; Ventus Compound 36 CHEMBL6142403 32.0 nM 3h biochemical Kinase-Glo Max luminescence vs. 60.0 nM 2h cellular THP-1 cGAMP LC-MS (1.88x observed ratio across assay system and readout); Eli Lilly WO2024137752A1 Sabnis 2024 Patent Highlight 2.0-8.0 nM biochemical with "
        "cyanogenic -OCH2CN and 2-fluoroethoxy fluoroacetate alerts noted), confirmed 0 active ALS direct cGAS or STING "
        "inhibitor trials on ClinicalTrials.gov, and computed modeled 1-compartment occupancy (87.3% trough, 91.4% "
        "time-averaged) plus ICH M12 Riluzole CYP1A2 bounds at a 100 mg BID candidate dose (assumed f_u,p=0.10, "
        "CL/F=12 L/h, p95: R1 Ki,u >20.0 uM, AUCR<1.25 >4.65-7.23 uM across fm 0.65-0.90, R2 TDI <1.25, R3 AhR >0.80). "
        "Locked 8 net-new PMIDs (1,013 PMIDs, 883 DOIs, 233 NCTs; 0 retractions) with zero shifts across 58 hypotheses."
    ),
}

V2104_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-13-02",
        "date_iso": "2026-12-13",
        "release_tag": "v2.10.4",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-053;EALS-001;EALS-002;EALS-054;EALS-055",
        "decision_impact": (
            "Adds non-splicing TDP-43 proteome collapse and Guise 2024 baseline and 4-stratum E3 ubiquitin ligase "
            "ceilings plus assay-stratified ChEMBL human cGAS SAR, patent landscape, ClinicalTrials.gov audit, and "
            "ICH M12 Riluzole CYP1A2 bounds for EALS-053 (8 new PMIDs; 1,013 total). All 58 verdicts hold."
        ),
        "headline": "Non-Splicing TDP-43 Proteome, Guise Baselines & Assay-Stratified Human cGAS SAR",
        "prior_state_or_assumption": (
            "Prior portfolio records tracked Guise 2024 single-motor-neuron proteomics and human cGAS structures "
            "(EALS-053: PDB 6MJW, 9MDC, 9C8T, 9J2W) without testing Guise whole-proteome negative baselines, "
            "4-stratum E3 ubiquitin ligase coverage, Brown non-splicing proteome collapse, or assay-stratified ChEMBL "
            "biochemical-versus-cellular SAR and ICH M12 Riluzole CYP1A2 bounds."
        ),
        "new_evidence_or_revision": (
            "(1) Non-Splicing TDP-43 Collapse & Guise Baselines (EALS-001/002/054/055): Brown 2022 "
            "(PMID:35197628) non-splicing Ribo-seq depleted genes (n=66; 0/66 in portfolio vs. 8/34 "
            "splicing) collapse in iNeuron knockdown (Kozareva 2025 preprint PMID:41256508: n=38, "
            "-0.352 vs. -0.005 log2FC, p=9.25e-11, 89.5% down), trend in C9orf72 FTLD (n=37, -0.292 "
            "vs. -0.064 log2FC, one-sided p=0.0293, two-sided p=0.0587), null in Umoh FTD (p=0.180). "
            "In Guise 2024 (PMID:38183652), 71.4%-76.8% of 2,434-2,629 proteins drop (null -0.920 to "
            "-1.110 log2FC; splicing controls n=11-12 p=0.054-0.291; non-splicing null p=0.155-0.979); "
            "4-stratum union misses 15/18 (83.3%) E3 ligases (CRBN, HUWE1, STUB1 present; TRIM21 absent "
            "vs. bulk C9orf72 FTLD +0.160, p=0.662). Context: Gruijs da Silva 2022 (PMID:35112738), "
            "Peethambaran Mallika 2026 preprint (PMID:42779622), Bolger 2026 preprint (PMID:41542389), "
            "Wilkins 2024 (PMID:39361759), Arseni 2022 (PMID:34880495), Berry 2013 (PMID:23323713). "
            "(2) Human cGAS SAR & ICH M12 Bounds (EALS-053): Stratifying ChEMBL binding assays aligns "
            "primary Lama 2019 (PMID:31113940) G140 (14.0 vs. 1,700 nM, via Zhao 2022 review "
            "PMID:35635952 on regioisomer CHEMBL5174318) with G150 (10.2 primary, 10.1 echo, 1,960 nM; "
            "1.37x ratio, refuting 857 nM cliffs); Ventus Compound 36 (CHEMBL6142403, PDB 9MDC, Cyr "
            "2024 PMID:39691514: 32.0 nM Kinase-Glo vs. 60.0 nM THP-1 LC-MS, 1.88x ratio); Eli Lilly WO2024137752A1 (Sabnis 2024 "
            "Patent Highlight PMID:39291029) 2.0-8.0 nM biochemical (CHEMBL5620249 cyanogenic -OCH2CN; "
            "CHEMBL5620136 clean; 0 THP-1 IC50s; 2-fluoroethoxy fluoroacetate alert). ClinicalTrials.gov: "
            "0 active ALS cGAS/STING inhibitor trials (VENT-03 NCT07260877 CLE/SLE; Yu 2020 "
            "PMID:33031745; Skeldon 2025 PMID:40121343; Liu 2026 preprint PMID:41809005; Sakai 2026 "
            "PMID:42834122). Modeled bounds (100 mg BID candidate, f_u,p=0.10, CL/F=12 L/h, p95): "
            "<=1-2 nM biochemical and ICH M12 Riluzole CYP1A2 R1 Ki,u >20.0 uM, AUCR<1.25 >4.65-7.23 "
            "uM (fm 0.65-0.90), R2 TDI, R3 AhR."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps all 58 candidate tiers, ranks, verdicts, hurdle counts, and historical ledgers unchanged. "
            "Adds Guise baseline calibration and EALS-053 assay-stratified SAR plus ICH M12 Riluzole CYP1A2 "
            "bounds alongside 1,013 locked PMIDs and 883 DOIs (0 retractions)."
        ),
        "primary_sources": (
            "PMID:35197628;PMID:41256508;PMID:38183652;PMID:35112738;PMID:42779622;PMID:41542389;"
            "PMID:39361759;PMID:34880495;PMID:23323713;PMID:35635952;PMID:31113940;PMID:39691514;"
            "PMID:39291029;PMID:33031745;PMID:40121343;PMID:41809005;PMID:42834122;NCT07260877"
        ),
        "verification_anchor": "RUN-P4-026",
    },
]
