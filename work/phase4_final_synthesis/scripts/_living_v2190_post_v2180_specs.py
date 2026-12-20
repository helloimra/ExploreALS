"""Specifications for ExploreALS v2.19.0 (Full Primary-Source Evaluation of Non-Commercial
Datasets, Preprints & Biofluid/Mechanism Audits):
  - Prospective active-portfolio guardrail syncs across EALS-001 (C001), EALS-002 (C002),
    EALS-005 (C005), EALS-006 (C006), EALS-031 (S07), EALS-042 (DN-09), and EALS-060 (L08),
    strictly preserving zero diff on all 10 pre-living frozen historical stage CSVs.
  - RUN-P4-048 metadata covering 8 SHA-256-verified datasets (including direct-fetch
    non-commercial DS_ZENODO_18931240_ZFHX3 [CC BY-NC 4.0] and DS_SHIBATA2026_SETD5_ESM
    [CC BY-NC-ND 4.0]).
"""
from __future__ import annotations

RUN_P4_048_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-048",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/49a_refresh_citations_lock_v2190.py;"
        "work/phase4_final_synthesis/scripts/49b_v2190_noncommercial_evidence_eval.py;"
        "work/phase4_final_synthesis/scripts/49_register_living_intake_v2190.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "schemas/dataset_files_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_048_v2190_noncommercial_evidence_eval.json;"
        "registries/datasets_manifest.csv;"
        "registries/cohort_overlap_map.csv;"
        "registries/clinical_trials_ledger.csv;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_ZENODO_18931240_ZFHX3;DS_SHIBATA2026_SETD5_ESM;DS_CRYPTIC;"
        "DS_GSE296716_SLAMSEQ;DS_PXD058981_SCIALO;DS045_TRAUT;"
        "DS_GSE190442_YADAV;DS_PDB_EAAT2_KCC2"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;pdb-database;chembl-database;"
        "carbon_als.mmcif_parser;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-20T10:35:00Z",
    "summary": (
        "Executed ExploreALS v2.19.0 primary-source evaluation across 10 previously deferred "
        "non-commercial datasets, preprints, and publications backed by 8 SHA-256-verified "
        "datasets (registering direct-fetch non-commercial DS_ZENODO_18931240_ZFHX3 [CC BY-NC 4.0] "
        "and DS_SHIBATA2026_SETD5_ESM [CC BY-NC-ND 4.0] to 72 total datasets; never redistributed "
        "in public archives), 3 net-new overlap clusters plus 1 cross-matrix update (22 total "
        "clusters: OVL_PROJECT_MINE_WGS_EXOME, OVL_UKB_OLINK_PLASMA, OVL_UCSF_ALLFTD_CSF, and "
        "OVL_OXFORD_AMBROSIA_UK_CSF), and refreshed schemas/verified_citations_lock.json "
        "(1,289 PMIDs [+1: Puskarjov 2012 PMID:22895718], 1,182 canonical lowercase DOIs [+3: "
        "Puskarjov DOI, Zenodo DOI:10.5281/zenodo.18931240, Mendeley DOI:10.17632/stcztggnnp.3; "
        "Shibata DOI:10.1038/s42003-026-11466-4 refreshed with Crossref CC BY-NC-ND 4.0 and "
        "PubMed non-indexing], and 313 ClinicalTrials.gov records [+2: ALLFTD NCT04363684, "
        "Veri-T NCT05184569] = 339 registry records / 338 unique clinical protocols): "
        "(1) Reviewed Khademullah 2023 bioRxiv full text (DOI:10.1101/2023.08.24.554410, mouse "
        "ELISA LS-F65788 on human samples uncorroborated by native PXD062419 peptidomics, "
        "calpain-cleavable Millipore 07-432, prochlorperazine 5-10 uM = 1,386-2,772x DRD2 "
        "Ki=3.608 nM, CLP290 GABA_A caveat PMID:29216042, IV OV350 vs oral OV4071 and AXN-027, "
        "ATP-bound human KCC2b PDB 9RNJ with paralog KCC3 GoF caution, Cl-loaded MN K+ equilibrium "
        "16.8-28.0 mM) separately from paywalled Sci Transl Med 2026 (PMID:43159451); recomputed "
        "all 42 numeric sheets of Shibata 2026 SETD5 MOESM3 (17/17 author p-values matched; null "
        "Brown Ribo-seq, SLAM-seq, and Scialo SH-SY5Y proteomics); verified 0/5,785 ALS >=42 SCA4 "
        "ZFHX3 GGC carriers across 7,552 Zenodo samples with 100% country/phenotype motif "
        "confounding quarantined; and logged empty Mendeley SALSPPD as 1987-1989 context; "
        "(2) Reviewed full texts of Kokes 2026 ACE-339 (undisclosed SMILES/Kp,uu/fibril/NTD checks), "
        "Wu 2026 circT3 (11.6 nt/protein tandem RRM1-RRM2 footprint, no UNC13A/TLR/RIG-I/sink checks), "
        "Zbinden 2026 (dispersed-UG NTD oligomerization), and Choi 2026 (yeast/U2OS polyampholyte "
        "motif [PAM] charge amyloid decoupling); and "
        "(3) Audited Saloner 2026 ALLFTD CSF (N=566; MMP10 Pick's AUC=0.98; HOMER1/DLG4 passive "
        "cytolysis rival vs Spillman synaptosome padj=0.28-0.33; 0/5 pass Trautwig ANOVA QC with "
        "raw sparse null DLG4 n=82/187 p=0.870; NPTX2 "
        "severity kME=0.83/0.70) and Klimovski 2026 serum survival + MIT GitHub pipeline "
        "(GSN/IGFBP2/MEGF10 Oxford dC=+0.038 over clinical plus NfL; omitted BMI; Trautwig "
        "center-adjusted OLS collapses IGFBP2 to p=0.227 alongside null GSN/MEGF10), logging "
        "UPD-2026-12-20-01 to UPD-2026-12-20-03 (175 total; 0 standalone promotions; 62 hypotheses "
        "with 0 tier or verdict changes and 0 frozen historical CSV diffs)."
    ),
}

# Prospective active-portfolio guardrail syncs for v2.19.0 (0 diffs on all 10 pre-living frozen CSVs)
V2190_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Upstream TDP-43 Benchmark Context (RUN-P4-048): "
            "Kokes 2026 preprint (DOI:10.64898/2026.11.14.766688) reports 10-100 uM ACE-339 "
            "arsenite UNC13A rescue with undisclosed chemical structure, unbound Kp,uu, and NTD "
            "checks, whereas Wu 2026 circT3 preprint (DOI:10.64898/2026.06.01.729436) omits "
            "UNC13A testing (both remain exploratory unproven comparators; 0 tier impact)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Upstream TDP-43 Benchmark Context (RUN-P4-048): "
            "Kokes 2026 ACE-339 (DOI:10.64898/2026.11.14.766688; undisclosed structure/Kp,uu) "
            "and Wu 2026 circT3-M3 (DOI:10.64898/2026.06.01.729436; 11.6 nt/protein tandem "
            "RRM1-RRM2 footprint, untested RIG-I/TLR/intrathecal delivery) rescue cellular STMN2 in "
            "preprints alongside Zbinden (DOI:10.64898/2026.10.01.755875) and Choi "
            "(DOI:10.64898/2026.10.15.759291) mechanistic models (0 tier impact)."
        ),
    },
    "C005": {
        "key_quantitative_anchor_append": (
            " Dec 2026 ALLFTD CSF & KCC2 TMS-SICI Context (RUN-P4-048): "
            "Saloner 2026 ALLFTD/UCSF CSF preprint (N=566; DOI:10.64898/2026.09.29.755483; "
            "NCT04363684; OVL_UCSF_ALLFTD_CSF) confirms secreted NPTX2 as the top clinical-severity "
            "correlate (SomaScan kME=0.83 / Olink 0.70, AD-independent), while standalone KCC2 "
            "(SLC12A5; PMID:43159451 paywalled; 2023 bioRxiv DOI:10.1101/2023.08.24.554410) stays "
            "watch-only as an orthogonal postsynaptic TMS-SICI hypothesis distinct from presynaptic "
            "PV+/NPTX2 loss (0 tier impact)."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Dispersed-UG Oligomerization & Excitability Context (RUN-P4-048): "
            "Zbinden 2026 preprint (DOI:10.64898/2026.10.01.755875) maps NTD-oligomerization "
            "requirements across dispersed UG repeats relevant to KCNQ2 splicing (qualified by "
            "GFP/NTD-mutant steric caveats), Wu 2026 circT3 preprint (DOI:10.64898/2026.06.01.729436) "
            "benchmarks cellular KCNQ2 rescue, and standalone KCC2 (PMID:43159451) stays an "
            "orthogonal cortical TMS-SICI watch distinct from axonal SDTC (0 tier impact)."
        ),
    },
    "S07": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Circulating Survival Proteomics Context (RUN-P4-048): "
            "Klimovski 2026 preprint (DOI:10.64898/2026.07.20.26354798; Oxford serum Olink n=380, "
            "Tel Aviv serum DIA n=350, UKB EDTA plasma n=259 MND) reports GSN, IGFBP2, and MEGF10 "
            "improving survival prediction (+0.038 C-index over clinical plus serum NfL), bounded "
            "by omitted BMI, UKB pre-diagnostic IGFBP2 null (UKB-PPP Olink plasma cluster), and "
            "center-adjusted Trautwig antemortem ALS CSF case-control nulls (PMID:40375307; "
            "IGFBP2 p=0.227; cross-sectional CSF nulls do not test within-ALS serum survival "
            "prognosis; 0 tier impact)."
        ),
    },
    "DN-09": {
        "key_quantitative_anchor_append": (
            " Dec 2026 ALLFTD Postsynaptic CSF & LC-MS Ceiling (RUN-P4-048): "
            "Saloner 2026 ALLFTD CSF preprint (DOI:10.64898/2026.09.29.755483) elevates postsynaptic "
            "HOMER1 (AUC=0.89) and DLG4/SHANK3 in FTLD-TDP CSF alongside mitochondrial ATP5PF/NEFL "
            "(passive intracellular cytolysis rival), whereas Spillman C9-FTD brain synaptosomes "
            "show only nominal sub-FDR DLGAP1 depletion (log2FC=-0.736, padj=0.280, panel q=0.085) "
            "and 0/5 pass Trautwig DIA ANOVA QC (raw DIA detects only sparse null DLG4 n=82/187, "
            "p=0.870; 0/4 HOMER1/SHANK3/DLGAP1/MMP10; 0 tier impact)."
        ),
    },
    "L08": {
        "key_quantitative_anchor_append": (
            " Dec 2026 SETD5 rRNA Companion Watch (RUN-P4-048): "
            "Shibata 2026 Commun Biol source data (DS_SHIBATA2026_SETD5_ESM, "
            "DOI:10.1038/s42003-026-11466-4, CC BY-NC-ND 4.0) adds an off-portfolio SETD5 97-nt "
            "cryptic-exon rRNA-transcription watch (WT overexpression pre-rRNA FC=1.454, Welch "
            "p=0.0244, permutation p=0.10; Brown Ribo-seq, SLAM-seq PMID:41120751, and Scialo "
            "SH-SY5Y proteomics all null; 0 tier impact)."
        ),
    },
}
