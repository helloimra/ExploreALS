"""Specifications for ExploreALS v2.18.0 (External-Audit Remediation, CT.gov Native Types, Live EU CTIS & Dec 2026 Horizon Watch):
  - Prospective active-portfolio precision overrides across EALS-056 (L04), EALS-057 (L05),
    EALS-060 (L08), EALS-020 (C020), EALS-046 (DN-13), EALS-012 (C012), EALS-001 (C001),
    EALS-002 (C002), and EALS-033 (S09) strictly preserving zero diff on all 10 pre-living
    frozen historical stage CSVs.
  - RUN-P4-047 metadata.
"""
from __future__ import annotations

RUN_P4_047_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-047",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/48a_refresh_citations_lock_v2180.py;"
        "work/phase4_final_synthesis/scripts/48b_v2180_audit_remediation_and_horizon_eval.py;"
        "work/phase4_final_synthesis/scripts/48_register_living_intake_v2180.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_047_v2180_audit_remediation_and_horizon_eval.json;"
        "registries/datasets_manifest.csv;"
        "registries/clinical_trials_ledger.csv;registries/living_evidence_updates.csv;"
        "registries/living_evidence_candidates.csv;registries/living_evidence_candidate_evidence.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_CRYPTIC;DS_PDB_DEC2026_IMMUNE;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;clinical-trials-database;pdb-database;"
        "carbon_als.mmcif_parser;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-19T23:55:00Z",
    "summary": (
        "Executed ExploreALS v2.18.0 external-audit primary-source remediation and Dec 2026 horizon "
        "intake across 4 SHA-256-verified core datasets, live ClinicalTrials.gov v2 (311 NCTs), "
        "live EU CTIS public API (10/10 tracked EUCT records), NCBI PubMed/PMC, and CrossRef: "
        "(1) Refreshed schemas/verified_citations_lock.json to 1,288 live-resolvable PMIDs "
        "(+8 PMIDs: Farhan erratum 31857710, Tang 32303654, Oskarsson 34008857, Su 34145292, "
        "Gao 40682810, Deng 41171096, Liu 41643661, He 42223334; 0 new retractions; backfilled "
        "Tear NULISA PMC13885121 CC BY 4.0 on PMID:43166386; retired unresolvable AAIC PubMed numeric ID 43203776 "
        "while keeping canonical BIOMIND DOI:10.1002/alz71967_000914 / PMC13879796), 1,179 canonical "
        "lowercase DOIs (+3 preprints: Dattilo 10.64898/2026.09.17.752342, Chaudhary & Yao "
        "10.64898/2026.10.27.762172, Crowley 10.64898/2026.12.16.26369319), and 311 ClinicalTrials.gov "
        "records (+5 trials: NCT03488524, NCT07396818, NCT07703462, NCT07834450, NCT07922031 = 337 "
        "registry records / 336 unique protocols after deduplicating dual-registered UNITE-ALS "
        "NCT07023835 / EUCT:2025-522580-15-00), adding registry-native enrollment_type, "
        "primary_completion_date_type, and completion_date_type columns to clinical_trials_ledger.csv "
        "and parsing live EU CTIS UNITE-ALS status as HALTED (temporary enrollment halt, 75 continuing, "
        "sponsor Zydus Therapeutics Inc., cross-linked NCT07023835); "
        "(2) Re-verified primary source tables and applied precision fixes on ATG4B EALS-034 "
        "(Brown MOESM11 dPSI=+0.215 vs KD PSI 0.243), MAJIQ uncertainty notes (non-changing tail "
        "p_d_psi_0_05_per_lsv_junction), Ma 2022 MOESM6 UNC13A (61/860 TDP+, 0/246 non-TDP, 1/45 ALS/AD), "
        "Hop 2026 discovery N=82,913 and Data 3/5 mappings on EALS-056/057/058 plus Farhan stages, "
        "ACTL6B Bell 2019 proposed GoF and Roche national-phase FTO wording, Apilimod 1h Wk12 "
        "CSF/plasma proxy Kp,uu, MAOB Witzel 2 mg attribution and Schuster fast-progressor disclosure, "
        "Perampanel acute TMS NCT03793868 separation, MIROCALS continuous interaction HR=1.0003/pg/mL, "
        "ANQUR hypothetical mass-ceiling wording, PDB 32SR phenolic-pyridazine A1KFL template, "
        "FDA INFILBRAY NDA221144 Section 6.1, WRAP 32/112 (28.6%) HDGFL2, Su 2020/2021 vs Tang 2020 "
        "C9orf72 GAP, ASTRALS NCT06643481 link, and EALS-062 living_evidence_candidates.csv Tier 4 parity "
        "(preserving exact 0 diffs on all 10 pre-living frozen historical CSVs); and "
        "(3) Upgraded Explorer UX (Home card neutrality/ordinals, compact release digest, mobile "
        "navigation/Triage filter toggle, competition-rank tied indicators, Print/Cite Report label) "
        "and logged 3 atomic Living Research Log entries (UPD-2026-12-19-10 to UPD-2026-12-19-12; "
        "172 total; 0 tier or verdict changes)."
    ),
}

# Prospective active-portfolio overrides for v2.18.0 (0 diffs on all 10 pre-living frozen CSVs)
V2180_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "L04": {
        "key_quantitative_anchor_replacements": [
            (
                "Combines Farhan et al. 2019 (PMID:31768050; 3,864 ALS cases vs 7,839 controls) genome-wide significant PTV discovery",
                "Combines Farhan et al. 2019 (PMID:31768050; Publisher Correction PMID:31857710: nominal discovery 3,864 ALS cases vs 7,839 controls OR=18.3, P=0.01, expanding to 5,095 cases vs 28,910 controls OR=96.6, P=2.5e-7)",
            ),
        ],
    },
    "L05": {
        "key_quantitative_anchor_replacements": [
            (
                "with independent Hop et al. 2026 discovery-stage (13,138 cases vs 69,775 controls) ultra-rare high-impact burden (Supplementary Data 4 file MOESM7: 7 variants, OR=7.17 [95% CI 2.18-24.14], P=0.00169; moderate+high P=0.0544; Supplementary Data 3 file MOESM6 gene omnibus P=0.00334; Supplementary Data 6 leucine-rich repeat domain P=0.00476, PMID:41917433)",
                "with Hop et al. 2026 overlap-excluded p.V58L sensitivity (removing 8,372 cases and 4,159 controls overlapping van Rheenen 2021, P_meta=1.34e-14) and nominal discovery-stage (13,138 cases vs 69,775 controls; possible GWAS overlap) ultra-rare high-impact burden (Supplementary Data 4 file MOESM7: 7 variants, OR=7.17 [95% CI 2.18-24.14], P=0.00169; moderate+high P=0.0544; Supplementary Data 3 file MOESM6 gene omnibus P=0.00334; Supplementary Data 5 file MOESM8 leucine-rich repeat domain P=0.00476, PMID:41917433)",
            ),
        ],
    },
    "L08": {
        "key_quantitative_anchor_replacements": [
            (
                "Roche patent WO2023104693 (PCT/EP2022/084365) preempts canonical steric-blocking ASO FTO",
                "pending Roche national-phase patent applications (WO2023104693 / PCT/EP2022/084365) create canonical steric-blocking ASO claim-overlap risk requiring jurisdiction-specific FTO review",
            ),
            (
                "from dominant-negative missense IDDCA",
                "from de novo heterozygous missense IDDCA (proposed gain-of-function; exact mechanism unresolved)",
            ),
        ],
    },
    "C020": {
        "key_quantitative_anchor_replacements": [
            (
                "Kp,uu ~0.72 derived from PMID:38606777 Wk12 CSF 3.89 nM and fu,p < 0.01",
                "1h Wk12 CSF/total-plasma ratio 0.00576 from PMID:38606777; single-timepoint 1h lumbar proxy != steady-state AUC brain ISF Kp,uu; proxy ~0.72 assuming fu,p=0.008 [0.58-1.15 across fu,p=0.005-0.010] and fu,CSF=1.0",
            ),
            (
                "(PMID:38606777, Kp,uu=0.72)",
                "(PMID:38606777, single-timepoint 1h Wk12 lumbar CSF/plasma proxy Kp,uu~0.72 assuming fu,p=0.008; != steady-state AUC ISF Kp,uu)",
            ),
        ],
    },
    "S07": {
        "key_quantitative_anchor_replacements": [
            (
                "mortality proportion ratio), interaction p=0.0011",
                "mortality proportion ratio), continuous interaction HR=1.0003/pg/mL, p=0.0011",
            ),
        ],
    },
    "DN-01": {
        "key_quantitative_anchor_replacements": [
            (
                "Brown CE FDR=1.16e-11",
                "Brown CE dPSI=+0.215 (KD PSI 0.243, ctrl 0.000, source MAJIQ 'FDR' [p_d_psi_0_05]=1.16e-11, P(|dPSI|>=0.10)=0.998)",
            ),
        ],
    },
    "DN-02": {
        "key_quantitative_anchor_replacements": [
            (
                "Brown dPSI=+0.4946 (FDR=3.90e-19, PMID:35197628)",
                "Brown dPSI=+0.4946 (source MAJIQ 'FDR'=3.90e-19, PMID:35197628)",
            ),
        ],
    },
    "DN-04": {
        "key_quantitative_anchor_replacements": [
            (
                "acceptor-LSV], FDR=2.83e-22,",
                "acceptor-LSV], source MAJIQ 'FDR'=2.83e-22,",
            ),
        ],
    },
    "DN-06": {
        "key_quantitative_anchor_replacements": [
            (
                "Brown CE FDR=2.20e-17",
                "Brown CE source MAJIQ 'FDR'=2.20e-17",
            ),
        ],
    },
    "DN-09": {
        "key_quantitative_anchor_replacements": [
            (
                "MOESM11 splicing (dPSI=+0.5196, FDR=3.82e-13, PMID:35197628)",
                "MOESM11 splicing (dPSI=+0.5196, source MAJIQ 'FDR'=3.82e-13, PMID:35197628)",
            ),
        ],
    },
    "L10": {
        "key_quantitative_anchor_replacements": [
            (
                " [Superseded from initial v2.16.0 Tier 3 intake to Tier 4 Parked Watchlist by UPD-2026-12-19-09 / RUN-P4-046; see phase4_unified_portfolio.csv for full chr4p16.3 dissection.]",
                "",
            ),
        ],
    },
    "DN-13": {
        "key_quantitative_anchor_replacements": [
            (
                "18-mo survival HR=0.91, p=0.31; null longitudinal NfL PMID:37975796 & null MAOB SNP interaction PMID:38240416), Statland 2019 rasagiline 2 mg/d (NCT01786603, PMID:30192007, N=80 3:1)",
                "18-mo survival HR=0.91, p=0.31; Schuster 2024 PMID:38240416 post-hoc MAOB SNP null alongside an unadjusted fast-progressor subgroup survival signal), Statland 2019 rasagiline 2 mg/d (NCT01786603, PMID:30192007, N=80 3:1; Witzel 2024 PMID:37975796 null plasma NfL across n=65 [48 active vs 17 placebo])",
            ),
        ],
    },
    "C012": {
        "key_quantitative_anchor_replacements": [
            (
                "at TMS-confirmed motor-cortex target engagement: Phase 2 RCT NCT03019419",
                "distinct from acute single-dose TMS threshold elevation in exploratory study NCT03793868 (Oskarsson 2021 PMID:34008857; N=22 enrolled: 4 mg n=10 p=0.02, 8 mg n=5 p=0.10): Phase 2 RCT NCT03019419",
            ),
        ],
    },
    "DN-19": {
        "key_quantitative_anchor_replacements": [
            (
                "the Nov 18, 2026 US FDA INFILBRAY (venglustat, NDA221144, GD3 LEAP2MONO NCT05222906) label warns of depression (28/362 vs 19/340) and suicidality (4/362 vs 0/340) plus embryofetal lethality",
                "the Nov 18, 2026 US FDA INFILBRAY (venglustat, NDA221144, GD3 Study 1 / LEAP2MONO NCT05222906) label carries a Section 5.1 Suicidal Ideation and Behavior warning, Section 6.1 pooled adult unapproved-population counts (another venglustat formulation 15 mg/d: depression 28/362 [7.7%] vs 19/340 [label-reported 5.7%; raw 5.6%] placebo; suicidal ideation/behavior 4/362 [1%] vs 0/340; GD3 Study 1 depression 2/21 [10%] vs 0/22 imiglucerase), and Section 5.3 rat embryofetal lethality",
            ),
        ],
    },
    "C001": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Population-Risk, Haplotype & Cryptic-circRNA Context (RUN-P4-047): "
            "Gao et al. Brain 2025 (PMID:40682810) quantifies UNC13A genotype modification of C9orf72 "
            "carrier risk; He et al. 2026 (Eur J Neurol, PMID:42223334) maps Chinese ALS UNC13A "
            "haplotype blocks on severity and survival; and Dattilo et al. 2026 preprint "
            "(DOI:10.64898/2026.09.17.752342) catalogs TDP-43-induced cryptic circular RNAs (0 tier impact)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Tubulin-Stability & Donor-Aware Reanalysis Context (RUN-P4-047): "
            "Deng et al. J Cell Biol 2025 (PMID:41171096) shows soluble-tubulin binding regulates STMN2 "
            "stability and localization; Chaudhary & Yao 2026 preprint (DOI:10.64898/2026.10.27.762172; "
            "secondary donor-aware reanalysis of GSE126542 with 0 net-new donors) corroborates nuclear "
            "TDP-43-linked STMN2 loss alongside TARDBP genotype-phenotype preprint Crowley 2026 "
            "(DOI:10.64898/2026.12.16.26369319; 0 tier impact)."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " Dec 2026 C9orf72 DNA:RNA G-Quadruplex Comparator (RUN-P4-047): "
            "Liu et al. Neuron 2026 (PMID:41643661) shows C9orf72 repeat RNA drives transcriptional "
            "dysregulation via genome-wide DNA:RNA hybrid G-quadruplexes, adding a non-RT repeat-RNA "
            "mechanism distinct from LINE-1 ORF2p reverse-transcriptase inhibition (0 tier impact)."
        ),
    },
}
