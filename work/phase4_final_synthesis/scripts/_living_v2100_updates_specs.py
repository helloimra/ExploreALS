"""ExploreALS v2.10.0 Living Research Log, Dataset, International Trial & EALS-004 Precision Patch Specs.

Executes the 8 Owner-approved governance decisions atop intact v2.9.2 registries with zero mutations to
frozen historical ledgers (evidence_ledger.csv, statistical_models_and_contrasts.csv,
candidate_intake_ledger.csv, phase3b_denovo_*.csv) and zero tier, rank, verdict, or hurdle shifts
across all 58 hypotheses:
  - P19-B1a: Surgical readability-clean wording patch on permanently dropped EALS-004
             (IV ceftriaxone; stays DROP / FALSIFIED_CLINICAL; EV-B5-007/008 zero-diff).
  - P19-B2a: UPD-2026-12-12-02 (EALS-004 / standalone SLC1A2 EAAT2 Living Watch, 0/6 criteria).
  - P19-B3a: UPD-2026-12-12-03 (EALS-011;EALS-006;EALS-005 / standalone SLC12A5 KCC2 Living Watch,
             1/6 symmetric / 0/6 same-compound, decoupled from permanently dropped EALS-011 furosemide).
  - P19-B4a: UPD-2026-12-12-04 (NYGC 9-region nominal eQTL/sQTL colocalization across 76 autosomal genes)
             & UPD-2026-12-12-05 (GSE296716 ELK1 EALS-041 Day-7 SLAM-seq, BA46 Iso-Seq, Conlon cerebellum,
             and Zhou 2026 somatic mosaicism).
  - P19-B5a: UPD-2026-12-12-06 (GSE313918 BA44/BA46 spatial transcriptomics, PXD031964 lumbar TMT
             detectability, and GSE308462 CSF/CNS reconciliation)
             & UPD-2026-12-12-07 (GSE190442 spinal MN atlas, GSE330130 bank-stratified multiome regulons,
             and cryptic-TE Iso-Seq control null).
  - P19-B6a: RUN-P4-022, +9 disk-verified open datasets (56 -> 65), 3 cohort-overlap extensions (19 groups),
             +2 CT.gov NCTs (231 -> 233) & +2 international KCC2 watch trials (23 -> 25; 258 total studies).
  - P19-B7a: schemas/verified_citations_lock.json v2.10.0 (969 PMIDs, 841 DOIs, 233 NCTs; 0 retractions).
  - P19-B8a: 0/58 portfolio tier, rank, verdict, or hurdle changes.
"""
from __future__ import annotations

RUN_P4_022_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-022",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/23a_refresh_citations_lock_v2100.py;"
        "work/phase4_final_synthesis/scripts/23_register_living_intake_v2100.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;schemas/dataset_files_lock.json;"
        "registries/datasets_manifest.csv;registries/cohort_overlap_map.csv;"
        "registries/candidate_decisions.csv;registries/phase4_unified_portfolio.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv;"
        "registries/analysis_runs.csv"
    ),
    "datasets_used": (
        "DS_NYGC_9REG_QTL;DS_GSE296716_SLAMSEQ;DS_GSE315972_ISOSEQ;DS_GSE116622_CONLON;"
        "DS_PMID41986690_ZHOU_SOMATIC;DS_GSE313918_PETRESCU;DS_PXD031964_BLACK;"
        "DS_GSE190442_YADAV;DS_PDB_EAAT2_KCC2;DS001_COUNTS;DS_EDIN_PB;DS031_ZHANG"
    ),
    "tools_and_skills_used": (
        "gnomad-database;gtex-database;pdb-database;clinical-trials-database;"
        "carbon_als.loaders;carbon_als.mmcif_parser;carbon_als.medchem;carbon_als.finemapping;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-12T15:40:00Z",
    "summary": (
        "Compiled ExploreALS v2.10.0 across 9 newly registered open-access datasets (56 to 65 locked datasets: "
        "44 Tier A, 19 Tier B, 2 Tier C), 3 extended participant-overlap clusters (19 groups preserved), 2 new "
        "ClinicalTrials.gov records (NCT05374278, NCT06899230; 231 to 233) plus 2 international KCC2 watch "
        "trials (ACTRN12626000480381, EUCT:2025-524019-35-00; 23 to 25; 258 total studies), and 6 atomic Living "
        "Research Log entries (UPD-2026-12-12-02 through UPD-2026-12-12-07; 109 total) covering NYGC 9-region "
        "colocalization, Day-7 SLAM-seq, BA46 Iso-Seq, Conlon cerebellum, Zhou 2026 somatic mosaicism, BA44/BA46 "
        "spatial transcriptomics, lumbar TMT detectability, bank-stratified spinal regulons, cryptic-TE nulls, "
        "standalone SLC1A2 and SLC12A5 Living Watches, and an active wording update on permanently excluded "
        "EALS-004 (IV ceftriaxone). Refreshed verified citations to v2.10.0 (969 PMIDs, 841 DOIs, 233 NCTs; "
        "0 retractions) with historical evidence rows unchanged and zero tier, rank, verdict, or hurdle shifts "
        "across all 58 hypotheses."
    ),
}

# Surgical readability-clean active wording patch for C004 (EALS-004, IV Ceftriaxone; stays DROP / FALSIFIED_CLINICAL)
V2100_EALS004_DECISION_PATCH: dict[str, str] = {
    "evidence_proves_hypothesis": (
        "Stage 1/2 human ALS PK (NCT00349622, PMID:23613806, PMID:24771634, N=66) confirmed 2-4 g/d IV "
        "ceftriaxone sustained ~2-6 uM CSF (>1.0 uM rodent target), and Lee et al. 2008 (PMID:18326497) "
        "reported NF-kappaB-mediated EAAT2 promoter activation and glutamate uptake in cultured human fetal astrocytes."
    ),
    "factual_justification": (
        "Falsified in a definitive 513-patient Phase 3 ALS RCT (NCT00349622, PMID:25297012: ALSFRS-R p=0.2370, "
        "survival HR=0.90 [95% CI 0.71-1.15] p=0.4146, 12.1% vs 0% biliary SAEs despite mandatory ursodiol 300 mg "
        "BID) after sustaining cerebrospinal fluid concentrations above the 1.0 uM rodent target (~2-6 uM "
        "steady-state curves, PMID:24771634; erratum DOI:10.1002/jcph.412), corroborated by weak ceftriaxone "
        "(CHEMBL161) human EAAT2 transcriptional potency (>10 uM in ChEMBL/HTS profiling) and null astrocyte-free "
        "sALS iPSC-MN survival (Bye 2025, not an astrocytic EAAT2 induction assay). Human ALS SLC1A2 mRNA and "
        "protein reduction is anatomically heterogeneous: cervical spinal astrocytes show depletion inside reactive "
        "astrogliosis (GSE287257/Zelic, 8 ALS vs 4 controls, log2 difference -1.75, exact permutation p=0.0020, "
        "variance inflation factor 37.31), lumbar ventral horn Visium drops unadjusted (-0.98) but loses FDR "
        "significance after pan-neuronal abundance adjustment (beta=-1.14, p=0.0062, adjusted q=0.227), quarantined "
        "raw-only Spiteri spinal proteomics is cervical null (-0.34, p=0.522, adjusted p=0.95) versus nominal lumbar "
        "(-1.09, p=0.043, adjusted p=0.23), and Barretto/Takeuchi lumbar astrocytes plus M1, BA44, and BA46 are "
        "null. This exclusion is scoped strictly to IV ceftriaxone and is distinct from direct catalytic EAAT2 enhancers."
    ),
    "causal_vs_reactive_assessment": (
        "NON_CAUSAL_RODENT_PROMOTER_ARTIFACT: Adult human in vivo EAAT2 transcriptional induction by ceftriaxone "
        "(CHEMBL161) remains unvalidated (>10 uM ChEMBL/HTS potency despite in vitro primary human fetal astrocyte "
        "EAAT2 transcription and glutamate uptake in Lee et al. 2008 PMID:18326497). Human ALS SLC1A2 mRNA reduction "
        "is anatomically heterogeneous: present in GSE287257/Zelic cervical astrocytes under reactive astrogliosis "
        "(variance inflation factor 37.31) and unadjusted Visium lumbar ventral horn (losing FDR significance at "
        "adjusted q=0.227 after pan-neuronal abundance adjustment), yet null in Barretto/Takeuchi lumbar astrocytes, "
        "bulk NYGC spinal homogenate, and M1/BA44/BA46."
    ),
    "evidence_disproves_hypothesis": (
        "Phase 3 Stage 3 RCT NCT00349622 (Cudkowicz et al. 2014 Lancet Neurol PMID:25297012, N=514 randomized "
        "[341 vs 173] / N=513 analyzed [340 at 4 g/d IV + ursodiol vs 173 placebo]) was stopped early by DSMB for "
        "futility on co-primary ALSFRS-R slope (+0.09 pts/mo, -1.22 vs -1.31, p=0.2370) and survival (HR=0.90 "
        "[0.71-1.15], p=0.4146) while causing hepatobiliary AEs in 211/340 (62%) vs 19/173 (11%) (p<0.0001) and "
        "biliary SAEs in 41/340 (12.1%) vs 0/173 (0%); ceftriaxone (CHEMBL161) shows >10 uM human EAAT2 "
        "transcriptional potency in ChEMBL/HTS profiling, Bye 2025 astrocyte-free sALS iPSC-MN survival was null "
        "(+0.274d, p=0.2568, q=0.4657), and analyzed human M1 astrocyte (p=0.9086) and bulk NYGC spinal homogenate "
        "SLC1A2 mRNA cohorts (p=0.61-0.72) show no statistically detected transcriptional reduction. In contrast, "
        "regional cervical spinal astrocyte snRNA (GSE287257/Zelic; 8 ALS vs 4 controls) shows SLC1A2 depletion "
        "collinear with reactive astrogliosis (log2 difference -1.75, exact permutation p=0.0020, variance "
        "inflation factor 37.31)."
    ),
    "updated_at": "2026-12-12T15:40:00Z",
}

V2100_NEW_DATASET_SPECS: list[dict[str, str]] = [
    {
        "dataset_id": "DS_NYGC_9REG_QTL",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p19/nygc_qtl_nominal",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "DOI:10.5281/zenodo.19636656;DOI:10.5281/zenodo.20596585;DOI:10.5281/zenodo.20596444",
        "license_or_access": "CC BY 4.0 (Zenodo Open)",
        "relevant_candidates": "C015;DN-02;DN-06;C004;C011",
        "description": (
            "NYGC ALS Consortium 9-region nominal cis-eQTL and cis-sQTL target slices across 76 autosomal "
            "portfolio and watch genes (18 gzipped TSV slices plus 1 JSON manifest extracted from Zenodo "
            "19636656, 20596585, and 20596444)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://doi.org/10.5281/zenodo.19636656 ; https://doi.org/10.5281/zenodo.20596585 ; "
            "https://doi.org/10.5281/zenodo.20596444"
        ),
    },
    {
        "dataset_id": "DS_GSE296716_SLAMSEQ",
        "domain": "transcriptomics",
        "local_relpath": "data/expansion_2026_12_p19/gse296716_slamseq/GSE296716_grandslam_exp1_grandR.geo_sample_names.tsv.gz",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "GSE296716;PMID:41120751",
        "license_or_access": "Public NCBI GEO Open",
        "relevant_candidates": "DN-08;DN-06;C004;C011",
        "description": (
            "Bryce-Smith et al. 2025 (GSE296716, PMID:41120751) Day-7 clonal human i3Neuron TDP-43 knockdown "
            "progressive 4sU SLAM-seq GRAND-SLAM kinetic table (10,692 expressed genes; independent ELK1 stabilization)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE296716",
    },
    {
        "dataset_id": "DS_GSE315972_ISOSEQ",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p19/gse315972_isoseq",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "GSE315972",
        "license_or_access": "Public NCBI GEO Open",
        "relevant_candidates": "C001;C002;C011;L05",
        "description": (
            "NYGC postmortem BA46 prefrontal cortex long-read PacBio Iso-Seq extended transcript annotations "
            "and full-length/unique count matrices across 8 donors (GSE315972; 5 overlap GSE313918)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE315972",
    },
    {
        "dataset_id": "DS_GSE116622_CONLON",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p19/gse116622_conlon",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "GSE116622;PMID:30003873;PMC6103746",
        "license_or_access": "Public NCBI GEO Open",
        "relevant_candidates": "C001;C002;C006;C015",
        "description": (
            "Conlon et al. 2018 (GSE116622, PMID:30003873) NYGC postmortem cerebellum LeafCutter splicing ratios "
            "and series matrix across 77 libraries (unpooled pure Control n=6 vs sporadic/C9 ALS and FTD)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE116622",
    },
    {
        "dataset_id": "DS_PMID41986690_ZHOU_SOMATIC",
        "domain": "genomics_splicing",
        "local_relpath": "data/expansion_2026_12_p19/pmid41986690_somatic/41588_2026_2570_MOESM4_ESM.xlsx",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PMID:41986690;PMC13175891;DOI:10.1038/s41588-026-02570-6",
        "license_or_access": "CC BY 4.0 (Nature Genetics Supplement)",
        "relevant_candidates": "C001;C014;C015;L06",
        "description": (
            "Zhou et al. 2026 Nature Genetics (PMID:41986690, PMC13175891) supplementary workbook covering "
            "13-biobank deep MIP somatic mosaicism across 399 sporadic ALS/FTD cases and 144 controls "
            "(294 germline-free; 6 Table 7 SNVs across 5 unique cases)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://static-content.springer.com/esm/art%3A10.1038%2Fs41588-026-02570-6/MediaObjects/41588_2026_2570_MOESM4_ESM.xlsx"
        ),
    },
    {
        "dataset_id": "DS_GSE313918_PETRESCU",
        "domain": "transcriptomics",
        "local_relpath": "data/expansion_2026_12_p19/gse313918_visium/GSE313918_ALS_FTD_SPATIAL_SPACERANGER_OUTPUT.h5ad",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "GSE313918;PMID:42551425",
        "license_or_access": "Public NCBI GEO Open (Direct HTTPS Fetch)",
        "relevant_candidates": "C007;DN-08;DN-13;C017",
        "description": (
            "Petrescu et al. 2026 (GSE313918, PMID:42551425) human BA44 and BA46 10x Visium spatial "
            "transcriptomics matrix across 45 unique donors (13 shared Edinburgh+NYGC, 13 Edinburgh-only, "
            "6 NYGC-only, 13 net-new; 26 overlapping Edinburgh / 19 overlapping NYGC)"
        ),
        "redistribution_tier": "TIER_B_PUBLISHER_HTTPS_FETCH",
        "canonical_fetch_url_or_instructions": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE313918",
    },
    {
        "dataset_id": "DS_PXD031964_BLACK",
        "domain": "proteomics",
        "local_relpath": "data/expansion_2026_12_p19/pxd031964_spinal_tmt",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PXD031964;PMID:36951542;PMC10076021;DOI:10.7554/eLife.79452",
        "license_or_access": "PRIDE Open / CC BY 4.0 (Direct HTTPS Fetch)",
        "relevant_candidates": "C006;C017;C018;S09",
        "description": (
            "Black & Whiteley 2023 eLife (PXD031964, PMID:36951542) human lumbar spinal cord TMT-10 MaxQuant "
            "proteomics and gEVE ERV/ORF search output (quarantined to detectability-only due to N=2 control "
            "gray-white split and channel 10 HA-PEG10 carrier bleed-through)"
        ),
        "redistribution_tier": "TIER_B_PUBLISHER_HTTPS_FETCH",
        "canonical_fetch_url_or_instructions": (
            "https://www.ebi.ac.uk/pride/archive/projects/PXD031964 ; https://doi.org/10.7554/eLife.79452"
        ),
    },
    {
        "dataset_id": "DS_GSE190442_YADAV",
        "domain": "transcriptomics",
        "local_relpath": "data/expansion_2026_12_p19/gse190442_yadav_spinal",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "GSE190442;PMID:36731429",
        "license_or_access": "Public NCBI GEO Open",
        "relevant_candidates": "C001;C002;C006;C004;C011",
        "description": (
            "Yadav et al. 2023 Neuron (GSE190442, PMID:36731429) non-diseased adult human spinal cord "
            "single-nucleus RNA-seq reference atlas (1,331 motor neurons and glial/vascular lineages)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE190442",
    },
    {
        "dataset_id": "DS_PDB_EAAT2_KCC2",
        "domain": "pharmacology_structures",
        "local_relpath": "data/expansion_2026_12_p19/structures_mmcif",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": (
            "PDB:6M22;PDB:6M23;PDB:7D14;PDB:7D8Z;PDB:7D90;PDB:7S1X;PDB:7VR8;PDB:7XR4;PDB:7XR6;"
            "PDB:8CTC;PDB:8CV2;PDB:8CV3;PDB:9JVV;PDB:9JVW;PDB:9JVX;PDB:9RNJ;"
            "PMID:35680945;PMID:33199848;PMID:33310850;PMID:42284891"
        ),
        "license_or_access": "CC0 1.0 Public Domain",
        "relevant_candidates": "C004;C011",
        "description": (
            "Experimental 16-structure cryo-EM reference panel for human EAAT2/SLC1A2 (7VR8, 7XR4, 7XR6, 9JVV, "
            "9JVW, 9JVX) and paralog EAAT3/SLC1A1 (8CTC, 8CV2, 8CV3), paired with human KCC2/SLC12A5 (6M22, 6M23, "
            "7D14, 7D8Z, 7D90, 9RNJ) and comparator NKCC1/SLC12A2 (7S1X)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://files.rcsb.org/download/{6M22,6M23,7D14,7D8Z,7D90,7S1X,7VR8,7XR4,7XR6,"
            "8CTC,8CV2,8CV3,9JVV,9JVW,9JVX,9RNJ}.cif.gz"
        ),
    },
]

V2100_INTL_WATCH_TRIALS: list[dict[str, object]] = [
    {
        "nct": "ACTRN12626000480381",
        "reg": "ANZCTR",
        "cross": "",
        "url": "https://www.anzctr.org.au/Trial/Registration/TrialReview.aspx?ACTRN=ACTRN12626000480381",
        "btl": "Phase 1 Study of Single and Multiple Ascending Oral Doses of OV4071 (KCC2 Activator) in Healthy Participants",
        "ttl": "Phase 1 Randomised, Double-Blind, Placebo-Controlled Study Assessing the Safety, Tolerability and Pharmacokinetics of Single and Multiple Ascending Oral Doses of OV4071 in Healthy Participants",
        "bsum": (
            "Australian Phase 1 randomised, double-blind, placebo-controlled SAD/MAD study evaluating oral OV4071, "
            "a direct KCC2 (SLC12A5) positive allosteric modulator developed by Ovid Therapeutics, in healthy adult "
            "participants (registered 17 Apr 2026; non-ALS pipeline targeting Parkinson's disease psychosis, Lewy "
            "body dementia, and acute schizophrenia; prior IV tool OV350 Dec 2025 qEEG press release excluded from "
            "peer-reviewed PK/PD credit).\n\nTracked on the standalone SLC12A5 (KCC2) Living Watch (UPD-2026-12-12-03), "
            "decoupled from permanently excluded EALS-011 furosemide."
        ),
        "bsum_src": "Registry & Research Log Summary (ANZCTR)",
        "st": "NOT_YET_RECRUITING",
        "ph": "PHASE1",
        "enr": "N/A",
        "res": "false",
        "pcd": "",
        "cd": "",
        "lup": "2026-04-17",
        "sp": "Ovid Therapeutics",
        "eals": "NONE",
        "role": "EXTERNAL_WATCHLIST",
        "ind": "HEALTHY_VOLUNTEER_PK_PD",
        "cits": ["PMID:36889319"],
        "asof": "2026-12-12",
    },
    {
        "nct": "EUCT:2025-524019-35-00",
        "reg": "EU CTIS",
        "cross": "AXN-027-1101",
        "url": "https://euclinicaltrials.eu/search-for-clinical-trials/?lang=en&EUCT=2025-524019-35-00",
        "btl": "Three-Part PK and PD Study of Oral KCC2 Potentiator AXN-027 in Healthy Volunteers (AXN-027-1101)",
        "ttl": "Three-part PK and PD study of AXN-027",
        "bsum": (
            "EU CTIS Phase 1 three-part healthy-volunteer pharmacokinetic and pharmacodynamic study (protocol "
            "AXN-027-1101, Netherlands; estimated recruitment start 29 Jun 2026) evaluating oral KCC2 positive "
            "allosteric modulator AXN-027 from Axonis Therapeutics Inc. (listed conditions: chronic pain, "
            "refractory epilepsy, and neurological excitation/inhibition imbalance disorders; zero ALS trials or "
            "peer-reviewed human CNS PK/PD results posted as of Dec 2026).\n\nTracked on the standalone SLC12A5 "
            "(KCC2) Living Watch (UPD-2026-12-12-03), decoupled from permanently excluded EALS-011 furosemide."
        ),
        "bsum_src": "Primary Objective & Scope (EU CTIS)",
        "st": "RECRUITING",
        "ph": "PHASE1",
        "enr": "N/A",
        "res": "false",
        "pcd": "",
        "cd": "",
        "lup": "2026-06-29",
        "sp": "Axonis Therapeutics Inc.",
        "eals": "NONE",
        "role": "EXTERNAL_WATCHLIST",
        "ind": "HEALTHY_VOLUNTEER_PK_PD",
        "cits": [],
        "asof": "2026-12-12",
    },
]

V2100_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-12-02",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-004",
        "decision_impact": (
            "Keeps EALS-004 (IV ceftriaxone) permanently excluded on Phase 3 futility, refines active wording "
            "to reflect regional cervical SLC1A2 loss under reactive astrogliosis (historical EV-B5-007/008 "
            "rows unchanged), and holds standalone catalytic EAAT2 (SLC1A2) off-portfolio (0/6 criteria)."
        ),
        "headline": "EALS-004 Wording Precision Update and Standalone SLC1A2 (EAAT2) Target Review",
        "prior_state_or_assumption": (
            "EALS-004 (IV ceftriaxone) was permanently excluded after Phase 3 futility in NCT00349622 "
            "(PMID:25297012) at 2-6 uM CSF exposure (PMID:24771634; print erratum DOI:10.1002/jcph.412), "
            "while earlier summary wording described human ALS SLC1A2 mRNA reduction as uniformly absent "
            "and did not separately evaluate direct catalytic EAAT2 allosteric modulators."
        ),
        "new_evidence_or_revision": (
            "(1) EALS-004 Wording Update & Stratified Human SLC1A2 (PMID:18326497, PMID:40132594, "
            "PMID:40681694): Active EALS-004 wording now credits Lee 2008 fetal astrocyte glutamate uptake "
            "(PMID:18326497), qualifies Bye 2025 as an astrocyte-free motor-neuron monoculture, and notes "
            "regional SLC1A2 loss. Zelic cervical snRNA (GSE287257; 8 ALS vs 4 controls) shows astrocyte "
            "SLC1A2 (-1.75 log2, exact permutation p=0.0020, 14-gene q=0.0057) and GJA1 (-0.77) loss inside "
            "6/6 reactive-astrocyte upregulation (VIF=37.31); Visium lumbar ventral horn drops unadjusted "
            "(-0.98) but loses FDR significance after neuronal adjustment (beta=-1.14, p=0.0062, q=0.227), "
            "quarantined raw-only Spiteri proteomics is cervical null (-0.34, p=0.522, adj p=0.95) vs "
            "nominal lumbar (-1.09, p=0.043, adj p=0.23), PXD062419 CSF is null (q=0.269), and lumbar snRNA "
            "plus M1/BA44/BA46 are null. (2) Standalone EAAT2 Chemistry, Genetics & Watch (PMID:35680945, "
            "PMID:35984707, PMID:38478848, PMID:40174554, PMID:42284891, PMID:42767393, PMID:39913962, "
            "NCT06899230, NCT05374278): SLC1A2 lacks ALS genetics (Hop P=0.563; 9-region NYGC max COLOC "
            "PP.H4[1e-5]=0.082, thoracic 0.0078) with gnomAD v4.1.1 constraint (pLI=0.995, LOEUF=0.474; "
            "DEE41 leak, PMID:40174554). Cryo-EM (PDB 9JVX at 3.97 A, GT949-bound; PDB 7VR8) shows 5/13 "
            "pocket swaps vs EAAT3 and 3/13 vs EAAT1; oral iQ-007/(R)-AS-1 (PMID:35984707; MPO=5.83; "
            "NCT06899230 CT.gov active, not recruiting as of Dec 2026, updated Dec 2025, sponsor reported "
            "mid-2026 Phase 1 completion) differs from GT949 (MPO=3.63, unreplicated PMID:38478848; Reeb "
            "Brain Res PMID:42767393 abstract-only). PET [18F]RP-115 (PMID:39913962, NCT05374278 recruiting "
            "in dementia as of Dec 2026) is untested in ALS; 0/6 criteria pass."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-004 permanently excluded (zero rank or verdict shifts) and holds standalone SLC1A2 "
            "off-portfolio pending independent-lab iQ-007 patch-clamp, Slc1a2-knockout epistasis, DEE41 "
            "anion-leak counter-screens, and ALS [18F]RP-115 Bmax stratification."
        ),
        "primary_sources": (
            "NCT00349622;PMID:25297012;PMID:24771634;DOI:10.1002/jcph.412;PMID:18326497;PMID:40132594;"
            "PMID:40681694;PMID:35680945;PMID:35984707;PMID:38478848;PMID:40174554;PMID:42284891;"
            "PMID:42767393;PMID:39913962;NCT06899230;NCT05374278;PDB:9JVX;PDB:7VR8"
        ),
        "verification_anchor": "RUN-P4-022",
    },
    {
        "update_id": "UPD-2026-12-12-03",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-011;EALS-006;EALS-005",
        "decision_impact": (
            "Keeps EALS-011 (furosemide) permanently excluded on CNS efflux and safety while evaluating "
            "standalone brain-penetrant KCC2 (SLC12A5) activators separately, holding SLC12A5 off-portfolio "
            "on Living Watch (1/6 criteria; 0/6 under strict same-compound replication; 0 tier shifts)."
        ),
        "headline": "Standalone SLC12A5 (KCC2) Excitability Review Decoupled from EALS-011 Furosemide",
        "prior_state_or_assumption": (
            "EALS-011 (furosemide) was excluded because active OAT3/MRP4 efflux blocks CNS entry and "
            "furosemide counterproductively inhibits already-depleted KCC2; standalone direct KCC2 "
            "potentiators and recent ALS KCC2 biomarker/rescue claims (Khademullah 2023 preprint "
            "DOI:10.1101/2023.08.24.554410; Khademullah 2026 PMID:43159451, paywalled abstract-only) "
            "had not been evaluated independently alongside EALS-006 (KCNQ2) and EALS-005 (TMS-SICI)."
        ),
        "new_evidence_or_revision": (
            "(1) Human KCC2 Expression, Post-Hoc Peptidomics & Genetics (PMID:26333769, PMID:30406192, "
            "PMID:40681694): SLC12A5 lacks ALS genetics (Hop P=0.718; 9-region NYGC max COLOC "
            "PP.H4[1e-5]=0.052) with gnomAD v4.1.1 constraint (pLI=1.00, LOEUF=0.215, DEE34 epilepsy) and "
            "high retinal expression (109.4 nTPM). NYGC spinal SLC12A5 splits opposite-sign by subtype "
            "(ALS-Glia drops beta=-1.25 cervical / -0.64 lumbar; ALS-Ox rises +0.71 / +0.97), leaving "
            "unstratified cord null (p=0.706) and BA46 Iso-Seq (GSE315972) KCC2a at 14.3% full-length "
            "coding (KCC2a biology PMID:30406192). In PXD062419 30 kDa native CSF peptidomics (excluding "
            "intact 124 kDa KCC2 and >30 kDa calpain fragments; opposite to Khademullah 2026 immunoassay "
            "claims), total KCC2 trends down (-0.434, q=0.204); a post-hoc C/N-terminal ratio drops "
            "(-0.561, n=24 vs 23, MWU p=0.0081, leave-one-out p=0.0134; excluding Control Sample 43 which "
            "lacks the dominant 96%-share N-terminal peptide and inflates all-N-term diff to -0.824; "
            "SLC1A2 control p=0.643). (2) 3D Selectivity, Modality Limits & Watch (PMID:20190766, "
            "PMID:24097188, PMID:29216042, PMID:29216044, PMID:31911626, PMID:32064760, PMID:33199848, "
            "PMID:35813195, PMID:36889319): Zero activator-bound human KCC2 structures exist (PDB 9RNJ at "
            "3.86 A is T906A/T1007A KCC2b bound to inhibitor VU0463271/JUX plus CTD ATP; 6/18 pocket swaps "
            "vs NKCC1 PDB 7S1X, 0/18 vs KCC1/3/4). CLP257/CLP290 carry PAINS/Michael-acceptor alerts and "
            "disputed GABA-A potentiation (PMID:29216042); prochlorperazine carries an FDA Boxed Warning "
            "and endocytosis confounding; ZT-1a (PMID:31911626) carries uncoupler risk; direct PAMs (OV350 "
            "PMID:36889319, VU0500469 PMID:35813195) face a 47.4% fixed-Bmax cap, spasticity-vs-neuroprotection "
            "(PMID:20190766), non-canonical CTD scaffold (PMID:32064760), and high-K+ reversal limits. "
            "Non-ALS Phase 1 healthy-volunteer trials OV4071 (ACTRN12626000480381, ANZCTR Not Yet "
            "Recruiting as of Dec 2026, updated Apr 2026) and AXN-027 (EUCT:2025-524019-35-00, recruiting "
            "as of Dec 2026) stay watch-only."
        ),
        "portfolio_and_gate_consequence": (
            "Keeps EALS-011 permanently excluded and EALS-006/EALS-005 unchanged, holding standalone "
            "SLC12A5 off-portfolio pending peer-reviewed OV4071/AXN-027 CNS PK/PD and third-lab "
            "non-GABA-A motor-neuron survival proof."
        ),
        "primary_sources": (
            "DOI:10.1101/2023.08.24.554410;PMID:43159451;PMID:26333769;PMID:30406192;PMID:40681694;"
            "PMID:20190766;PMID:24097188;PMID:29216042;PMID:29216044;PMID:31911626;PMID:32064760;"
            "PMID:33199848;PMID:35813195;PMID:36889319;GSE315972;PDB:9RNJ;PDB:6M22;PDB:7S1X;"
            "ACTRN12626000480381;EUCT:2025-524019-35-00"
        ),
        "verification_anchor": "RUN-P4-022",
    },
    {
        "update_id": "UPD-2026-12-12-04",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-015;EALS-035;EALS-039;EALS-004;EALS-011",
        "decision_impact": (
            "Confirms 0/40 residual decoupled portfolio genes colocalize across 9 NYGC CNS regions and holds "
            "2 sub-genome-wide ABF-only plus 5 paired-credible-set (4/5 clearing p12=1e-6>=0.50) watch loci "
            "off-portfolio with zero tier, rank, or verdict shifts across all 58 hypotheses."
        ),
        "headline": "NYGC 9-Region Nominal eQTL/sQTL Colocalization Sweep Across 76 Autosomal Genes",
        "prior_state_or_assumption": (
            "Earlier ALS colocalization work focused on genome-wide-significant loci (van Rheenen 2021 "
            "PMID:34873335; Humphrey 2023 PMID:36482247), leaving 40 residual autosomal portfolio and "
            "decoupled targets plus 34 nominal NYGC 9-region eQTL/sQTL priority pairs unscreened under "
            "calibrated SuSiE-RSS and strict palindromic allele harmonization."
        ),
        "new_evidence_or_revision": (
            "(1) Residual Portfolio Null & Calibration (DOI:10.5281/zenodo.19636656, "
            "DOI:10.5281/zenodo.20596585, DOI:10.5281/zenodo.20596444): Across 76 autosomal genes (40 "
            "residual portfolio or decoupled targets, 34 pre-screened nominal QTL priority genes, and 2 "
            "parity benchmarks SCFD1/G2E3; X-linked ELK1 and MAOB excluded as non-autosomal), "
            "cross-chromosome null false-positive rate was 0.0% at p12=1e-6 (0.5% at 1e-5) with max parity "
            "drift 0.0020. Zero of 40 residual portfolio genes passed colocalization (max p12=1e-5 PP.H4: "
            "KALRN 0.307, SLC1A2 0.082, SLC12A5 0.052). (2) Closed 34-Pair Partition & Safety/LD Caveats: "
            "Across 34 priority pairs (separate from 4 SCFD1/G2E3 parity pairs), 0 passed genome-wide "
            "significance and 0 passed strict SuSiE PP.H4(1e-6)>=0.80 (algebraically requiring "
            "PP.H4(1e-5)>=0.976). Two sub-genome-wide loci cleared single-variant ABF only without a GWAS "
            "SuSiE credible set (KCTD2, DEGS1; biallelic DEGS1 loss causes Hypomyelinating Leukodystrophy "
            "18, contraindicating inhibition), and 5 loci cleared coloc.susie paired credible sets (CS=1/1) "
            "at PP.H4(1e-5)>=0.80 across 4 chromosomal loci, with 4/5 also clearing SuSiE p12=1e-6>=0.50 "
            "(CAMLG 0.791, RPS6KL1 0.552, MRM1 0.510, GGNBP2 0.505; RANBP10 0.420 below 0.50; MRM1 and "
            "GGNBP2 share one crowded 17q12 rs11650008 LD block and CAMLG failed initial exact-junction "
            "cis-sQTL FDR). Twelve other partial H4>=0.80 pairs failed strict colocalization QC criteria, "
            "6 were quarantined, 7 were intermediate, and 2 had GWAS p>=1e-4."
        ),
        "portfolio_and_gate_consequence": (
            "Preserves all 58 portfolio tiers and ranks (SCFD1/G2E3 EALS-015, KALRN EALS-035, PFKP "
            "EALS-039, EALS-004, EALS-011 unchanged) while holding the 2 ABF-only and 5 CS=1/1 watch loci "
            "off-portfolio pending independent multi-ancestry replication and cis-block deconvolution."
        ),
        "primary_sources": (
            "PMID:34873335;PMID:36482247;DOI:10.5281/zenodo.19636656;DOI:10.5281/zenodo.20596585;"
            "DOI:10.5281/zenodo.20596444"
        ),
        "verification_anchor": "RUN-P4-022",
    },
    {
        "update_id": "UPD-2026-12-12-05",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-041;EALS-039;EALS-015",
        "decision_impact": (
            "Records independent Day-7 i3Neuron SLAM-seq stabilization of ELK1 (EALS-041), BA46 Iso-Seq "
            "phasing, FTD-vs-ALS cerebellar splicing split, and reconciled 5/294 somatic mosaicism without "
            "altering any of the 58 portfolio tiers, ranks, or hurdles."
        ),
        "headline": "ELK1 SLAM-seq Stabilization, BA46 Iso-Seq, Conlon Cerebellum, and Somatic Mosaicism",
        "prior_state_or_assumption": (
            "Post-transcriptional mRNA half-life kinetics under TDP-43 loss (GSE296716), full-length "
            "postmortem BA46 Iso-Seq phasing (GSE315972), unpooled cerebellar splicing controls "
            "(GSE116622), and donor-unique somatic mosaicism rates (Zhou 2026) had not been integrated "
            "across the 58-hypothesis portfolio."
        ),
        "new_evidence_or_revision": (
            "(1) Progressive 4sU SLAM-seq & BA46 Iso-Seq (PMID:41120751, GSE296716, GSE315972): Across "
            "10,692 expressed genes in Bryce-Smith 2025 Day-7 clonal i3Neurons under grandR dropout "
            "inversion, ELK1 (EALS-041) shows marked mRNA stabilization under TDP-43 knockdown (delta "
            "log2 half-life +1.322 overall and +1.193 excluding the n=1 4h control; half-life 2.59 h to "
            "6.06 h), whereas PFKP (EALS-039) shifts modestly down (-0.310 / -0.355) and SLC1A2/SLC12A5 "
            "are near null; immature Day-7 kinetics do not prove adult spinal causal direction. In "
            "GSE315972 NYGC BA46 PacBio Iso-Seq (8 donors; 5 overlapping GSE313918), 13/14 passing "
            "targets appear in both ALS and control groups and SLC12A5 reaches 14.3% full-length coding "
            "KCC2a with 0 donors >=20 full-length reads. (2) Unpooled Conlon Cerebellum & Zhou 2026 "
            "Somatic Mosaicism (PMID:30003873, GSE116622, PMID:41986690): Recomputing Conlon 2018 "
            "cerebellar LeafCutter splicing (77 NYGC libraries) against unpooled pure Controls (n=6) "
            "yields 0/50 FDR hits in motor ALS versus 23/50 FDR (17 within-gene Bonferroni) in FTD (n=8), "
            "separating cerebellar FTD splicing from motor ALS. In Zhou 2026 Nature Genetics "
            "(PMID:41986690; 13 biobanks, 399 cases / 144 controls; 14/86 genes on panel), "
            "donor-deduplicated Table 7 shows 6 predicted deleterious somatic variants of uncertain "
            "significance occur in 5 unique germline-free cases (1 Oxford donor carries both ALS2 "
            "p.T787R and TUBA4A p.S232R): 4/216 ALS (1.85%), 1/78 FTD (1.28%), and 5/294 overall (1.70% "
            "unique cases vs 2.1% raw variant-count ratio)."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-041 (ELK1), EALS-039 (PFKP), and EALS-015 at unchanged tiers and ranks, "
            "documenting ELK1 kinetic stabilization as a Day-7 mechanistic observation pending adult "
            "human motor-neuron causal directionality tests."
        ),
        "primary_sources": "PMID:41120751;PMID:30003873;PMID:41986690;GSE296716;GSE315972;GSE116622",
        "verification_anchor": "RUN-P4-022",
    },
    {
        "update_id": "UPD-2026-12-12-06",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-007;EALS-041;EALS-046;EALS-017;EALS-006",
        "decision_impact": (
            "Reviews BA44/BA46 spatial transcriptomics, lumbar cord TMT detectability, and NYGC CSF/CNS "
            "RNA reconciliation with zero tier, rank, or verdict shifts across all 58 hypotheses; flags "
            "BA44 neuronal sensitivity ceilings and IL1RL1 endothelial collider/isoform limits."
        ),
        "headline": "BA44/BA46 Spatial Transcriptomics, Lumbar TMT Detectability, and GSE308462 Reconciliation",
        "prior_state_or_assumption": (
            "Newly public Petrescu 2026 BA44/BA46 10x Visium data (GSE313918), Black & Whiteley 2023 "
            "lumbar cord TMT proteomics (PXD031964), and NYGC CSF/CNS RNA libraries (GSE308462) had not "
            "been deduplicated against staged Edinburgh/NYGC biobanks or evaluated for compartment "
            "sensitivity ceilings."
        ),
        "new_evidence_or_revision": (
            "(1) GSE313918 Spatial BA44/BA46 Overlap & Collider Review (PMID:42551425, GSE313918): "
            "Exact donor cross-tabulation across 45 unique donors reveals 13 shared in both Edinburgh "
            "and NYGC, 13 Edinburgh-only, 6 NYGC-only, and 13 net-new (26 overlapping Edinburgh, 19 "
            "overlapping NYGC). BA44 (35 donors; 84 targets) yields 4 FDR<0.05 hits (CHI3L1, ELK1, "
            "IL1RL1, MAOB; 3 excluding biomarker CHI3L1), while BA46 (29 donors; 83 targets) and all "
            "cognitively impaired vs unimpaired (ALSci-vs-noCI) contrasts yield 0 FDR hits (BA44 sex "
            "Fisher p=0.036; BA46 +10.5 yr age p=0.031). Crucially, BA44 separates 0/4 canonical neuronal "
            "markers (NEFL/SYT1/SNAP25/STMN2 min p=0.185; GFAP p=0.275), making neuronal nulls unproven "
            "sensitivity ceilings; endothelial score shifts with ALS (p=0.043, mediation/collider caveat) "
            "and 3'-end Visium IL1RL1 (r=0.868 with endothelial score; p=0.283 on adjustment) cannot "
            "separate decoy sST2 from protective ST2L. (2) PXD031964 Spinal Detectability & GSE308462 "
            "Reconciliation (PMID:36951542, PXD031964, GSE308462): Black & Whiteley 2023 lumbar TMT-10 is "
            "quarantined to detectability-only (N=2 controls split gray vs white matter; channel 10 "
            "16.45x HA-PEG10 carrier bleed-through), confirming 62/87 targets with >=2 razor peptides, "
            "5 with 1 peptide (C4B, CHIT1, KCNQ2, MYO19, TMEM175), 20 undetected, and 0 >=2 "
            "sequence-disjoint gEVE ERV ORFs (canonical FASTA excludes novel cryptic peptides). "
            "GSE308462 is excluded from differential analysis after reconciliation: 28 CSF libraries hit "
            "a 3,082x depth collapse (0/87 targets), 182/232 CNS libraries duplicate NYGC donors, and "
            "50 net-new CNS libraries scatter across 10 regions with 0-3 controls each."
        ),
        "portfolio_and_gate_consequence": (
            "Maintains EALS-007 (IL1RL1), EALS-041 (ELK1), EALS-046 (MAOB), EALS-017, and EALS-006 "
            "unchanged while enforcing isoform-resolved microvessel sST2/ST2L measurement and "
            "biobank deduplication across Edinburgh and NYGC."
        ),
        "primary_sources": "PMID:42551425;PMID:36951542;GSE313918;PXD031964;GSE308462",
        "verification_anchor": "RUN-P4-022",
    },
    {
        "update_id": "UPD-2026-12-12-07",
        "date_iso": "2026-12-12",
        "release_tag": "v2.10.0",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-058;EALS-001;EALS-002;EALS-057",
        "decision_impact": (
            "Establishes healthy adult spinal motor-neuron baselines (GSE190442), confirms 0 FDR "
            "bank-stratified spinal multiome regulons (Microglia nominal exact within-bank p=0.0152, "
            "including TBK1), and finds 0/4 5-aza-control-clean cryptic-TE Iso-Seq overlaps (0 tier or rank shifts)."
        ),
        "headline": "Spinal MN Atlas, Bank-Stratified Multiome Regulons, and Cryptic-TE Iso-Seq Null",
        "prior_state_or_assumption": (
            "Barretto lumbar spinal multiome chromatin regulons (GSE330130) and cross-cohort TDP-43 "
            "cryptic transposable-element (cryptic-TE) isoforms had not been tested under exact "
            "within-bank permutation control, non-diseased adult spinal motor-neuron reference "
            "baselines (GSE190442), and symmetric 5-aza control filtering."
        ),
        "new_evidence_or_revision": (
            "(1) Yadav Spinal Atlas & Barretto Bank-Stratified Multiome Regulons (PMID:36731429, "
            "GSE190442, GSE330130): Non-diseased adult spinal snRNA-seq (Yadav 2023; 1,331 motor "
            "neurons across 87 targets) anchors healthy lineage specificity. In Barretto GSE330130 "
            "lumbar multiomes (20 donors; brain bank strongly confounded with diagnosis, Fisher "
            "p=0.0045; 6 eligible lineages, 3 quarantined including 18-donor motor-neuron depth failure), "
            "exact within-bank stratified permutations yield 0 FDR<0.05 concordant RNA+ATAC regulons "
            "and 0/6 lineages passing multi-lineage Bonferroni. Only Microglia reaches nominal exact "
            "within-bank enrichment (p=0.0152; 12/43 bank-surviving nominal genes including EALS-058 "
            "TBK1 among 19/110 overall), while canonical glial markers fail separation, Endothelial "
            "carries astrocyte-endfoot GFAP contamination, and Oligodendrocytes show signal at 6/25 "
            "negative-control closed-chromatin ATAC loci. (2) Symmetric 5-Aza Cryptic-TE Iso-Seq Null "
            "(GSE315972, GSE310723): Strand-specific exon masking across i3Neuron TDP-43 knockdown "
            "(406 untreated and 272 5-aza novel TE-overlapping exons in GSE310723) and >=2-donor NYGC "
            "BA46 PacBio Iso-Seq (675 exons in GSE315972) identifies 4 cross-cohort overlapping loci, "
            "but 4/4 already carry baseline reads in the 5-aza control arm (0/4 control-clean "
            "cross-cohort cryptic-TE exons), preventing premature promotion of cryptic-TE targets."
        ),
        "portfolio_and_gate_consequence": (
            "Retains EALS-058 (TBK1), EALS-001 (UNC13A), EALS-002 (STMN2), and EALS-057 (CFAP410) at "
            "unchanged tiers and ranks while flagging GSE330130 bank confounding and requiring "
            "control-clean long-read validation for any future cryptic-TE target."
        ),
        "primary_sources": "PMID:36731429;GSE190442;GSE330130;GSE315972;GSE310723",
        "verification_anchor": "RUN-P4-022",
    },
]
