"""Specifications for ExploreALS v2.19.2 (Full Primary-Source Evaluation of Non-Commercial & Unspecified-License Preprints):
  - Prospective active-portfolio guardrail syncs across 21 active targets:
      EALS-001 (C001), EALS-002 (C002), EALS-007 (C007), EALS-017 (C017), EALS-019 (C019),
      EALS-020 (C020), EALS-022 (C022), EALS-023 (C023), EALS-030 (S06), EALS-031 (S07),
      EALS-033 (S09), EALS-034 (DN-01), EALS-035 (DN-02), EALS-036 (DN-03), EALS-039 (DN-06),
      EALS-049 (DN-16), EALS-053 (L01), EALS-054 (L02), EALS-057 (L05), EALS-058 (L06),
      and EALS-062 (L10), strictly preserving zero diffs on all 10 pre-living frozen stage CSVs.
  - RUN-P4-050 metadata covering 7 SHA-256-verified datasets (3 Tier A + 4 Tier B; offline
    clean-clone reproducible; zero raw third-party non-commercial or Figshare files redistributed).
  - Net-new clinical trial NCT00136110 (Piepers 2009 failed VPA ALS Phase 3 RCT) and net-new
    cohort overlap cluster OVL_UNC_DUKE_CYTOF_PBMC (23 clusters total) plus extensions to
    OVL_OXFORD_AMBROSIA_UK_CSF, OVL_ANSWERALS_IPSC, OVL_NYGC_POSTMORTEM, and OVL_MIT_PINEDA_CORTEX.
"""
from __future__ import annotations

RUN_P4_050_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-050",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/51a_refresh_citations_lock_v2192.py;"
        "work/phase4_final_synthesis/scripts/51b_v2192_bucket1b_noncommercial_eval.py;"
        "work/phase4_final_synthesis/scripts/51_register_living_intake_v2192.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_050_v2192_bucket1b_noncommercial_eval.json;"
        "registries/clinical_trials_ledger.csv;"
        "registries/cohort_overlap_map.csv;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_GNOMAD_V41_CONSTRAINT;DS_PXD035026_NEALS_CSF;DS_GSE296716_SLAMSEQ;"
        "DS_PXD058981_SCIALO;DS_PXD063188_NUCCYTO;DS_GSE190442_YADAV;DS005_BYE"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;gnomad-database;"
        "carbon_als.loaders;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-20T12:55:00Z",
    "summary": (
        "Completed ExploreALS v2.19.2 full primary-source evaluation across 18 non-commercial or "
        "unspecified-license preprints and companion tables backed by 7 SHA-256-verified datasets "
        "(3 Tier A plus 4 Tier B; offline clean-clone reproducible; 0 raw non-commercial or Figshare "
        "files redistributed) and refreshed schemas/verified_citations_lock.json to 1,300 PMIDs "
        "(+1 net-new: Piepers 2009 Ann Neurol valproic acid ALS RCT PMID:19743466; 0 retractions; "
        "0 unlocked errata), 1,195 DOIs (+2: 10.1002/ana.21620 and Figshare 29628653 companion "
        "10.6084/m9.figshare.29628653.v1, plus clean bioRxiv/medRxiv metadata backfills on 9 "
        "preprints), and 314 NCTs (+1: NCT00136110): (1) evaluated Barbar SLC25A51 (0/3 admission "
        "criteria, residual-NMNAT2 ceiling), Liu SS-1386 vs TDI-6570 (i.i.d. shared-reference null "
        "r=-0.496, dual p<0.05 r=-0.940 vs independent r=0.016), Lindamood PFN1 (prospective "
        "polarity correction on UPD-2026-12-19-05 to unproven), and Aybar-Torres & Jin STING1 HAQ "
        "(51.61% Native American HAQ/HAQ; AFR neutral Hardy-Weinberg equilibrium P=0.949; 1 "
        "off-indication pneumococcal vaccine study + 3 oncology trials excluded); (2) separated "
        "Smeele secretory autophagy (Ykt6 vs Sec22 under EALS-023; Atg7 healthy control toxicity; "
        "NH4Cl polyGA secretion; failed human VPA trial NCT00136110 / PMID:19743466, 165 CT.gov "
        "enrolled / n=163 analyzed) and Chang HERV-K RNA PETANS (VER155008 +56% on EALS-022; "
        "cis primer-binding-site deletion NRTI-vs-DsiRNA test hypothesis); (3) reconciled "
        "Yang/Breen donor N, Dattilo 4-marker FTD panel and 24h c-circUNC13A lag (RPTOR/EHMT1 "
        "SLAM-seq -0.62/-0.51 and modest small-N SH-SY5Y KD MaxLFQ dips -0.24/-0.44 [n=2 vs 3, "
        "p_min=0.10] vs null seeded-fibril protein p=0.54/0.66 and null/opposite-sign NucCyto), "
        "van Dijk 0.00-0.02 DEG Jaccard, KALRN control-positivity (EALS-035), pan-model EALS-036 "
        "(PTPRT) plus watch genes GRM3/UNC13C (2/3 criteria), Talukder AlphaGenome sQTL Spearman "
        "r=0.041, Martin-Linares CLDN11 (1/3 criteria; Yadav 0.09 CPM vs Takeuchi 2,172 discrepancy), "
        "Zhang TDP-43 K82 acetylation (2 vs 20 nM bortezomib, Fig. 5B 6/6 ALS vs 0/4 control Fisher "
        "p=0.00476, Fig. 5C n=1 vs 1, 0 KAT/KDAC enzyme), Saravanan 344 synonymous VUS, and local, "
        "unredistributed Figshare 29628653 df=8 unshrunk-z calibration (GRM5 p=8.4e-11 vs df=8 "
        "t p=1.9e-4); and (4) reconciled Strange blood-stage GSN/CRTAC1 against pre-symptomatic "
        "UKB plasma, Trautwig CSF, NEALS longitudinal CSF (n=14, 52 visits: NPTX2 -0.2673 "
        "permutation p=0.0010, VGF -0.1081 permutation p=0.0030, GSN +0.0173 permutation p=0.348, "
        "CRTAC1 -0.0371 permutation p=0.051), and unpooled Dellar Oxford CSF (GSN +0.1149), audited "
        "Dhawka MIT CyTOF (OVL_UNC_DUKE_CYTOF_PBMC, 8 ID collisions, 0/29 MWU+BH FDR<0.05), Zhao "
        "CHIT1 (-4.33) clock inversion, and Roychowdhury North India n=73, logging UPD-2026-12-20-06 "
        "through UPD-2026-12-20-09 (181 total; 23 overlap groups; 0 admissions, 0 tier/verdict "
        "changes, historical archive tables unchanged)."
    ),
}

V2192_NEW_TRIAL_ROW: dict[str, str] = {
    "nct_id": "NCT00136110",
    "brief_title": "Trial of Sodium Valproate in Amyotrophic Lateral Sclerosis",
    "official_title": "A Randomized, Double-Blind, Placebo-Controlled Sequential Clinical Trial of Sodium Valproate in ALS",
    "overall_status": "COMPLETED",
    "phases": "PHASE3",
    "enrollment": "165",
    "enrollment_type": "ACTUAL",
    "has_results": "false",
    "primary_completion_date": "",
    "primary_completion_date_type": "",
    "completion_date": "2007-02",
    "completion_date_type": "ACTUAL",
    "last_update_post_date": "2007-05-01",
    "sponsor": "UMC Utrecht",
    "affected_eals_ids": "EALS-020;EALS-023;EALS-034;EALS-062",
    "trial_role": "SAFETY_OR_FUTILITY_BENCHMARK",
    "indication_scope": "ALS_CLINICAL",
    "verified_as_of_date": "2026-12-20",
}

V2192_NEW_OVERLAP_ROW: dict[str, str] = {
    "overlap_group_id": "OVL_UNC_DUKE_CYTOF_PBMC",
    "cluster_name": "UNC / Duke Peripheral Blood CyTOF Cohort (Dhawka 2025/2026 v2 & Zenodo 21287609)",
    "datasets_involved": "EXT:Zenodo21287609_CyTOF;EXT:Dhawka2025_v2_MIT_CyTOF",
    "overlap_mechanism": "IDENTICAL_49_DONOR_PBMC_CYTOF_MATRIX_ACROSS_PREPRINT_VERSIONS",
    "donor_accounting_and_anti_pseudoreplication_rule": (
        "Dhawka & Stanley 2025/2026 v2 discovery CyTOF PBMC table (DOI:10.1101/2025.08.26.672381, "
        "preprint, 38 ALS + 11 HC = 49 samples, 9.1M cells across 29 PBMC populations, MIT GitHub companion) "
        "is 100% identical to the Zenodo 21287609 table (exact 8 numeric ALS/HC ID collisions "
        "4, 8, 9, 843, 854, 857, 858, 860 disambiguated by HC suffix, yielding 0 independent CyTOF donors). "
        "Exact compositional simplex closure (row sums = 1.0000) and n=11 HC < 29 PBMC types require "
        "regularization and permutation-null gating (200-permutation null mean AUC=0.493, 95th percentile 0.730; "
        "donor-level MWU+BH re-audit finds 0/29 cell types at FDR<0.05, Treg BH-FDR q=0.554, "
        "fast-vs-non-fast minimum BH-FDR q=0.764)."
    ),
    "canonical_model_formula": "Donor-level MWU+BH & LOO Ridge with 200-perm label null across 29 simplex-closed PBMC types (38 ALS vs 11 HC)",
}

# Verified legacy_id -> EALS accession map for fail-closed assertion in 51_register
V2192_EXPECTED_ACCESSION_MAP: dict[str, str] = {
    "C001": "EALS-001",
    "C002": "EALS-002",
    "C007": "EALS-007",
    "C017": "EALS-017",
    "C019": "EALS-019",
    "C020": "EALS-020",
    "C022": "EALS-022",
    "C023": "EALS-023",
    "S06": "EALS-030",
    "S07": "EALS-031",
    "S09": "EALS-033",
    "DN-01": "EALS-034",
    "DN-02": "EALS-035",
    "DN-03": "EALS-036",
    "DN-06": "EALS-039",
    "DN-16": "EALS-049",
    "L01": "EALS-053",
    "L02": "EALS-054",
    "L05": "EALS-057",
    "L06": "EALS-058",
    "L10": "EALS-062",
}

# Prospective active-portfolio guardrail syncs for v2.19.2 (0 diffs on all 10 pre-living frozen CSVs)
V2192_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Cryptic CircRNA Washout-Lag Bound (RUN-P4-050): "
            "Dattilo 2026 (DOI:10.64898/2026.09.17.752342, preprint; Trace Neuroscience COI) reports 0.99 AUC "
            "for a 4-marker postmortem FTD frontal-cortex TaqMan panel (0 ALS spinal cords, 0 antemortem CSF) "
            "and slow cryptic circular UNC13A (c-circUNC13A) washout (80% retained 24 h after TDP-43 rescue "
            "vs. 40% for linear cryptic exon, though UNC13A ASOs reduce c-circUNC13A by up to 80%), defining "
            "a kinetic target-engagement bound for NCT07674667 (0 tier impact)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Residual-NMNAT2 & K82Ac Context (RUN-P4-050): "
            "Barbar 2026 (PMID:42926506, preprint) shows SLC25A51 mitochondrial NAD+ rescue fails after "
            "complete axotomy while rescuing hypomorphic Nmnat2 neuropathy, defining a residual-NMNAT2 "
            "threshold for STMN2 loss; Zhang 2024 (DOI:10.1101/2024.09.04.611121, preprint) links TDP-43 "
            "K82 acetylation to STMN2 truncation at 20 nM bortezomib (BTZ) cytotoxicity with 0 lysine "
            "acetyltransferase/deacetylase (KAT/KDAC) enzyme identified (0 tier impact)."
        ),
    },
    "C007": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Zero-Shot AlphaGenome Tissue-Leakage Bound (RUN-P4-050): "
            "Talukder & Kaplan 2026 (DOI:10.64898/2026.10.01.756029, preprint) report ~60% cerebellar "
            "tissue leakage and Spearman r=0.041 across 1,254 NYGC cervical sQTL lead SNPs in zero-shot "
            "PyTorch AlphaGenome (qualified by un-fine-mapped LD proxies), reinforcing that endothelial "
            "IL1RL1 splicing selectivity requires direct primary human endothelial RNA verification "
            "(0 tier impact)."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Blood-Stage Gelsolin & Bulk Aging-Clock Boundaries (RUN-P4-050): "
            "Strange 2026 (DOI:10.64898/2026.11.18.26368465, preprint) separates NfL rate from "
            "muscle-derived circulating gelsolin (GSN) blood stage (Sheffield 68-protein stage score "
            "LRT P=0.089 over clinical+NfL; Oxford/Tel Aviv duplicate Klimovski 2026; non-significant in UKB "
            "pre-symptomatic plasma p=0.610, Trautwig CSF p=0.619, NEALS longitudinal CSF [n=14, 52 visits] "
            "permutation p=0.348, and opposite-sign elevated in unpooled Dellar Oxford CSF +0.115 p=0.0175). "
            "Zhao 2026 (DOI:10.64898/2026.11.19.26368520, preprint; NYGC 0 new donors) shows RNAAgeCalc "
            "CHIT1 (-4.33) artifactually lowers bulk spinal ALS transcriptional age (0 tier impact)."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " Dec 2026 PFN1 ER-Phagy Polarity Correction (RUN-P4-050): "
            "Full-text review of Lindamood 2026 (DOI:10.64898/2026.12.10.773009, preprint; mouse CAD KO "
            "and human MDA-MB-231 iKO, 0 human neurons) prospectively corrects UPD-2026-12-19-05: SN-011 "
            "STING blockade was never tested on viability or aggregation alongside blunted UPR/ATF4 "
            "(NES=-1.92), leaving PFN1 STING ER-phagy polarity strictly unproven (0 tier impact)."
        ),
    },
    "C020": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Lysosomal Secretory-DPR Safety Check (RUN-P4-050): "
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) shows NH4Cl lysosomal alkalinization "
            "increases extracellular dipeptide-repeat (DPR) polyGA, p62, and LC3 release in NSC-34 cells, "
            "sharpening secretory DPR checks for PIKfyve modulation; Saravanan 2026 "
            "(DOI:10.64898/2026.11.30.26368931, preprint) ranks FIG4 c.1434G>A in silico among synonymous "
            "variants of uncertain significance (VUS; 0 tier impact)."
        ),
    },
    "C022": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Hsp70 Opposition to HERV-K RNA Condensates (RUN-P4-050): "
            "Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, preprint; immortalized lines, 0 human "
            "motor neurons) show endogenous Hsp70 is absent from HERV-K RNA nuclear pTDP-43 spheres (PETANS) "
            "yet 50 uM Hsp70 inhibitor VER155008 increases PETANS +56% (p<0.05), consistent with Hsp70 "
            "chaperone opposition (0 tier impact)."
        ),
    },
    "C023": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Opposing YKT6 vs SEC22B Secretory-Autophagy Genetics (RUN-P4-050): "
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint; Drosophila G4C2-36R) corroborates "
            "protective Ykt6 polarity (knockdown enhances eye necrosis) while showing secretory R-SNARE "
            "comparator Sec22 and Rab8 knockdowns suppress dipeptide-repeat (DPR) toxicity by blocking "
            "secretory egress (0 tier impact)."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 SLC25A51 Mitochondrial NAD+ Modifier Watch (RUN-P4-050): "
            "Barbar 2026 (PMID:42926506, preprint) shows SLC25A51 overexpression preserves axonal NAD+ "
            "despite sustained SARM1 catalytic activity (cADPR unchanged, p=0.87) in chronic hypomorphic "
            "Nmnat2 neuropathy mice (non-ALS; pending patent COI), fails complete axotomy, and requires "
            "GAPDH glycolytic flux; SLC25A51 and NUDT9 remain off-portfolio watches (0/3 admission "
            "criteria; 0 tier impact)."
        ),
    },
    "S07": {
        "key_quantitative_anchor_append": (
            " Dec 2026 PBMC CyTOF & Blood-Stage Gelsolin Context (RUN-P4-050): "
            "Empirical review of Dhawka 2025/2026 v2 MIT CyTOF (DOI:10.1101/2025.08.26.672381, preprint; "
            "duplicates Zenodo 21287609 with 8 numeric ID collisions in OVL_UNC_DUKE_CYTOF_PBMC, 0 new "
            "donors) finds 0/29 PBMC populations at donor-level MWU BH-FDR<0.05 (Treg BH-FDR q=0.554, "
            "fast-vs-non-fast minimum BH-FDR q=0.764, 200-permutation null AUC=0.493 [95th percentile 0.730]), "
            "while Strange 2026 (DOI:10.64898/2026.11.18.26368465, preprint) blood-stage gelsolin diverges "
            "from CSF (NEALS longitudinal CSF [n=14, 52 visits] permutation p=0.348; unpooled Dellar "
            "Oxford CSF +0.115 p=0.0175; 0 tier impact)."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " Dec 2026 HERV-K RNA Condensates & Non-EUR C9orf72 Context (RUN-P4-050): "
            "Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, preprint; immortalized lines, 0 human "
            "motor neurons) report cis primer-binding-site (PBS) deletion increased nuclear pTDP-43 spheres "
            "(PETANS) whereas RNA-degrading Dicer-substrate siRNAs (DsiRNAs) suppressed them (no "
            "pharmacological NRTI tested, framing a direct human iPSC-MN NRTI-vs-DsiRNA test); "
            "Roychowdhury 2026 (DOI:10.64898/2026.11.20.26368383, preprint) notes 1/73 (1.37%) C9orf72 "
            "prevalence in North Indian ALS (0 controls; 0 tier impact)."
        ),
    },
    "DN-01": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Early-Autophagosome Bottleneck & Basal Toxicity Bound (RUN-P4-050): "
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) shows early Atg1/5/7/8a RNAi "
            "suppresses Drosophila G4C2-36R dipeptide-repeat (DPR) secretion toxicity, yet Atg7 knockdown "
            "impairs healthy G4C2-3R control climbing and prior Drosophila Atg1 literature showed "
            "late-stage sign reversal, tightening therapeutic window bounds on ATG4B modulation "
            "(0 tier impact)."
        ),
    },
    "DN-02": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Cortical snRNA KALRN Control-Positivity Guardrail (RUN-P4-050): "
            "van Dijk 2026 (DOI:10.64898/2026.08.07.743523, preprint; 140 donors across 4 cortical snRNA "
            "cohorts) detects the KALRN cryptic junction (chr3:124701255-124702038) in controls with null "
            "cortical ALS enrichment (P=0.31 Pineda, 0.49 Bonsall, 0.39 Li), adding a cortical specificity "
            "check alongside spinal motor-neuron evaluations (0 tier impact)."
        ),
    },
    "DN-03": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Pan-Model TDP-43 Validation (RUN-P4-050): "
            "van Dijk 2026 (DOI:10.64898/2026.08.07.743523, preprint) validates PTPRT downregulation across "
            "all 6 cortical and cellular TDP-43 models alongside STMN2-CE+ nuclei (exploratory >=3 "
            "nuclei/donor floor) even while conventional case-control pseudobulk DEG Jaccard collapses to "
            "0.00-0.02 (0 tier impact)."
        ),
    },
    "DN-06": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Glycolytic NAD+ Coupling Context (RUN-P4-050): "
            "Barbar 2026 (PMID:42926506, preprint; hypomorphic Nmnat2 neuropathy mice, non-ALS) shows "
            "axonal resilience from mitochondrial NAD+ import (SLC25A51) depends on intact GAPDH "
            "glycolytic flux, reinforcing metabolic coupling between glycolysis (PFKP) and axonal NAD+ "
            "buffering (0 tier impact)."
        ),
    },
    "DN-16": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Non-RT HERV-K RNA Condensate Boundary (RUN-P4-050): "
            "Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, preprint; immortalized lines, 0 human "
            "motor neurons) show HERV-K LTR R-domain RNA nucleates nuclear pTDP-43 spheres (PETANS) that "
            "increase after cis primer-binding-site (PBS) deletion and drop with RNA-degrading DsiRNAs "
            "(no integrase or RT inhibitor tested), underscoring that integrase blockade does not clear "
            "existing HERV-K transcripts (0 tier impact)."
        ),
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "PFN1-regulated protective cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009)",
                "PFN1-regulated cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009, preprint; polarity revised to unproven in RUN-P4-050)",
            ),
        ],
        "key_quantitative_anchor_append": (
            " Dec 2026 cGAS Chemistry Split, PFN1 Polarity & Pan-Ancestry HAQ Guardrails (RUN-P4-050): "
            "Liu 2026 (PMID:41809005, preprint) separates undisclosed-structure human SS-1386 (10 uM, "
            "1 donor/mutation) from mouse TDI-6570 (150 mg/kg, null in SOD1-G93A, Q331K obesity rotarod "
            "confounder; i.i.d. shared-reference null r=-0.496, dual p<0.05 r=-0.940 vs independent r=0.016; "
            "STING-independent CTSD untested in STING1-/-). Lindamood 2026 (DOI:10.64898/2026.12.10.773009, "
            "preprint) prospectively corrects UPD-2026-12-19-05 PFN1 ER-phagy polarity to unproven. "
            "Aybar-Torres & Jin 2026 (DOI:10.64898/2026.09.04.749500, preprint) document 51.61% Native "
            "American HAQ/HAQ (AFR 0/801 neutral Hardy-Weinberg equilibrium P=0.949; 40.1% AQ), mandating "
            "pan-ancestry HAQ/AQ trial genotyping and DNA-virus safety monitoring (0 tier impact)."
        ),
    },
    "L02": {
        "key_quantitative_anchor_append": (
            " Dec 2026 NMN-Bypass NAD+ Comparator Context (RUN-P4-050): "
            "Barbar 2026 (PMID:42926506, preprint; non-ALS hypomorphic Nmnat2 neuropathy mice) shows "
            "mitochondrial NAD+ importer SLC25A51 fails complete axotomy and requires residual NMNAT2 "
            "and GAPDH flux (0/3 admission criteria), contrasting mechanistically with NMN-bypassing "
            "Preiss-Handler NADSYN1 synthesis (0 tier impact)."
        ),
    },
    "L05": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Synonymous VUS & SpliceAI Boundary Blind-Spot Note (RUN-P4-050): "
            "Saravanan 2026 (DOI:10.64898/2026.11.30.26368931, preprint; 344 MANE Select synonymous "
            "variants of uncertain significance [VUS]) finds 0/65 NYGC allele-specific expression (ASE) "
            "tests surviving FDR (NEK1 c.642G>A n=1, q=0.20; HEK293T minigene -34.8 pp), yet shows "
            "<=25-nt internal exon boundary depletion in gnomAD v4 even at SpliceAI<0.2 (P=0.023), "
            "refining NEK1 variant triage (0 tier impact)."
        ),
    },
    "L06": {
        "key_quantitative_anchor_replacements": [
            (
                "PFN1-regulated protective cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009)",
                "PFN1-regulated cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009, preprint; polarity revised to unproven in RUN-P4-050)",
            ),
        ],
        "key_quantitative_anchor_append": (
            " Dec 2026 Stimulated Microglial pTBK1 vs Basal Neuronal Boundary & PFN1 Correction (RUN-P4-050): "
            "Liu 2026 (PMID:41809005, preprint) shows SS-1386 lowers herring-testes DNA (HT-DNA)-stimulated "
            "microglial pTBK1 Ser172, requiring direct basal neuronal TBK1 substrate (pOPTN-S177/p62-S403) "
            "verification rather than assuming neuronal haploinsufficiency toxicity; Lindamood 2026 "
            "(DOI:10.64898/2026.12.10.773009, preprint) prospectively corrects UPD-2026-12-19-05 PFN1 "
            "ER-phagy polarity to unproven (0 tier impact)."
        ),
    },
    "L10": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Presymptomatic Lysosomal v-ATPase & Failed Valproate Context (RUN-P4-050): "
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) documents 20-40% presymptomatic Mitf "
            "and v-ATPase loss before motor decline in Drosophila G4C2-36R; presymptomatic valproate "
            "rescue contrasts with human clinical futility in Piepers 2009 (PMID:19743466, NCT00136110; "
            "165 CT.gov enrolled / n=163 analyzed; 0 tier impact)."
        ),
    },
}
