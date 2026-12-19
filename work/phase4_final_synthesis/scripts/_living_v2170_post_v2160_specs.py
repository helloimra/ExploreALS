"""Specifications for ExploreALS v2.17.0 (EALS-062 chr4p16.3 dissection & Tier 4 Watchlist parking):
  - Prospective Tier-4 parking of EALS-062 (L10, TMEM175) in phase4_unified_portfolio.csv
    strictly preserving KEEP_EXPLORATORY_UNPROVEN, UNPROVEN_UNTESTED, and zero diff on all
    12 frozen historical stage ledgers (including living_evidence_candidates.csv).
  - RUN-P4-046 metadata.
"""
from __future__ import annotations

RUN_P4_046_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-046",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/47a_refresh_citations_lock_v2170.py;"
        "work/phase4_final_synthesis/scripts/47b_v2170_eals062_chr4p16_park_eval.py;"
        "work/phase4_final_synthesis/scripts/47_register_living_intake_v2170.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_046_v2170_eals062_chr4p16_park_eval.json;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_PDB_TMEM175_LYPAP;DS_GENCODE_V46_COMP_GTF;"
        "DS_CRYPTIC;DS_GNOMAD_V41_CONSTRAINT"
    ),
    "tools_and_skills_used": (
        "pubmed-database;pdb-database;alphagenome-model;"
        "gnomad-database;carbon_als.mmcif_parser;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-19T14:40:00Z",
    "summary": (
        "Executed ExploreALS v2.17.0 deep chr4p16.3 locus dissection and postmortem splicing, eCLIP, "
        "proteomics, and lysosomal-polarity evaluation for EALS-062 (TMEM175) across 4 SHA-256-verified "
        "core datasets (3 Tier-A open plus 1 Tier-B publisher HTTPS fetch DS_CRYPTIC: DS_PDB_TMEM175_LYPAP "
        "drug- and LAMP-free [K+-bound] PDB 7UNL/7UNM intra-chain M393-to-I46 23.48/22.67 A and Q65-to-I46 "
        "35.78/32.20 A, 8/5 bound K+ ions, Oh 2022 PMID:35608336; DS_GENCODE_V46_COMP_GTF 9-gene chr4p16.3 "
        "coordinates and MANE Ex1-to-Ex5 388-aa EJC-NMD escape; DS_CRYPTIC Brown 2022 TMEM175 novel skip vs "
        "annotated DGKQ splicing; DS_GNOMAD_V41_CONSTRAINT), locking 4 net-new verified PMIDs (Wie 2021 "
        "PMID:33505021 + ErratumIn PMID:33790472, Jinn 2019 PMID:31261387, Krohn 2020 PMID:31658403; 1,281 "
        "total PMIDs, 1,168 canonical lowercase DOIs, 0 v2.17.0 retractions; live-backfilling Oh 2022 PNAS "
        "PMID:36279431 and Zhang 2023 Mol Cell PMID:37390818). Retired Wingo NHW DGKQ primary brain pQTL "
        "(rs3755958, PP.H3=0.8530) and resolved the Wingo TMEM175 5'-UTR Kozak-proximal pQTL (rs2290402, "
        "PP.H3=0.8376), while exposing sub-genome-wide ALS GWAS peaks (1.257e-7, 5.844e-7), opposite-sign "
        "FinnGen R12 Signal 1 (p_het=0.0189/0.0191), SuSiE-RSS 38.2:1 exclusion of p.Q65P behind rs873786, "
        "unresolved GAK CSC eQTL and IDUA LSC sQTL Signal 2 competitors, zero cell-type-adjusted postmortem "
        "splicing or proteomics replication, and an ALS-vs-PD lysosomal alkalinization polarity hazard. Parked "
        "EALS-062 (TMEM175) from Tier 3 Exploratory Discovery to Tier 4 Parked Watchlist (23 Tier 3 / 11 Tier 4; "
        "strictly preserving Unproven status and historical archive tables unchanged) with pre-registered GWAS "
        "and iPSC-MN reopen triggers, logging 2 atomic Living Research Log entries (UPD-2026-12-19-08 to "
        "UPD-2026-12-19-09; 169 total)."
    ),
}

# Prospective active-portfolio override for L10 (zero diff on all 12 frozen historical CSV ledgers)
V2170_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "L10": {
        "scientific_actionability_tier": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
        "primary_modality_specific": "Lysosomal_Kplus_Selective_TMEM175_Stabilization_Pre_Polarity_Gate",
        "unsolved_hurdle_count": "4",
        "unsolved_hurdles_structured": (
            "CHR4P16_3_SUB_GWS_FINNGEN_FLIP_AND_GAK_IDUA_COLOC_GAP;"
            "ALS_LYSOSOMAL_ALKALINIZATION_KPLUS_VS_HPLUS_LYPAP_SAFETY_WINDOW;"
            "NULL_POSTMORTEM_SPINAL_MN_PROTEIN_AND_IPSC_FUNCTIONAL_GAP;"
            "POSTMORTEM_UNCONFIRMED_TDP43_EXON_SKIP_AND_LYSOSOMAL_PH_PD_BIOMARKER"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "TMEM175 (LyPAP) is placed in Tier 3 Exploratory Discovery strictly as a gated, unproven hypothesis",
                "TMEM175 (LyPAP) is parked in Tier 4 Watchlist strictly as a gated, unproven hypothesis",
            ),
        ],
        "key_quantitative_anchor_append": (
            " chr4p16.3 Multi-Signal Dissection, Postmortem Splicing & Tier 4 Parking (RUN-P4-046): "
            "Hurdle 1 reaches partial disambiguation: Wingo NHW DGKQ primary brain pQTL (rs3755958, p=1.061e-53) "
            "is retired on Signal 1 (PP.H3=0.8530, max CS PP.H4=0.1999 at 1e-5 / 0.0244 at 1e-6) and collapses "
            "under p.M393T COJO (p=0.3989; joint p=0.4144), while conditioning van Rheenen 2021 EUR GWAS on "
            "rs873786 peaks at TMEM175 p.M393T (rs34311866, p_cond=2.043e-6; Jinn 2019 PMID:31261387; p.M393T "
            "and p.Q65P synucleinopathy genetics Krohn 2020 PMID:31658403) and Wingo NHW TMEM175 pQTL peaks at "
            "5'-UTR (c.-10C>T, Kozak-proximal) rs2290402 (p=2.429e-9; distinct 3rd axis PP.H3=0.8376, missed "
            "3-ancestry MESuSiE on AA/Hisp power rather than missingness or protein-altering variant artifacts). "
            "However, both EUR GWAS peaks stay sub-genome-wide (1.257e-7, 5.844e-7), FinnGen R12 (n=667 ALS cases; "
            "Kurki 2023 PMID:36653562) is opposite sign on Signal 1 (rs873786 beta_T=+0.1897 p_het=0.0189; "
            "p.Q65P rs34884217 beta_C=+0.2013 p_het=0.0191; concordant only on p.M393T p=0.1474 and GAK "
            "rs11248057 p=0.0983), SuSiE-RSS excludes p.Q65P (PIP=0.0229) from the 95% CS by 38.2:1 behind "
            "rs873786 (PIP=0.8729, +3.92 SD Z-gap; 0 CSs for Signal 2), and Humphrey 2023 (PMID:36482247) CSC "
            "GAK eQTL (rs11248057, S2 PP.H4=0.3221 > H3=0.1210; COJO tie 0.0173 vs 0.0648) plus LSC IDUA sQTL "
            "(1 QTL credible set, S2 PP.H4=0.3155 > H3=0.2877) remain unresolved Signal 2 competitors. WT "
            "AlphaGenome 2 (non-commercial research use only) confirms p.Q65P abolishes distal NAGNAG acceptor "
            "950424 (-99.6% FC / -99.9% CSC SSU; observed SJ=4.6523 on MANE Ex3-Ex4 NAGNAG 1-based junction "
            "chr4:948154-950424(+) / AlphaGenome 0-based intron 948154-950423, a minor 1.94-2.58% GTEx CNS "
            "isoform vs 100% coding p.Q65P). Hurdle 4 downgrades Ex1-to-Ex5 (chr4:932540-951207(+)) to a "
            "cell-model-replicated, postmortem-unconfirmed low-penetrance readout: replicated in Brown 2022, "
            "Mendeley SGSeq (iMN 18.6%, iGN 20.4%, non-NMD), and Rummens GSE284828 non-neuronal aggregate-sorted "
            "cells (3/3 reps 8.89-16.67% vs 0/3, exact permutation p=0.10), escaping canonical EJC-NMD via an "
            "in-frame Exon-6 ATG (388 aa deleting TM1-TM2/I46; E-MTAB-15653 whole-gene TPM difference-in-differences "
            "+0.1364 ceiling-blind), with 0/2 unstressed NGN2 and 0/3 ENCODE TARDBP eCLIP peaks in Introns 1-4 "
            "(0 (TG)>=4 tracts across 17,657 bp Introns 1-3 vs 4 downstream peaks min_q=0.0259). Postmortem "
            "confirmation fails: Faura 2025 S10 C9orf72 (PMID:40478310) LeafCutter cluster FDR=0.0243 across 11 "
            "introns ranks Ex1-Ex5 #7 (+0.518%) and fails Table S20 cell-type adjustment (whereas DGKQ survives "
            "Table S18 FDR=0.0281 and GAK hits Table S5 FDR=9.33e-7); absent in Ma 2022 FACS (PMID:35197626, 3/3 "
            "positive controls), Humphrey spinal cord, and Conlon cerebellum (GTEx BA9 0.009%). Despite Yadav "
            "2023 (PMID:36731429) spinal MN expression (38.49 CPM vs SLC26A1 0.00), Spillman 2026 (PMID:42789089) "
            "Homogenate (+1.359) fails STMN2/NEFL positive controls (Synaptosome null -0.363 p=0.57075), "
            "PXD031964 has 1 peptide, Scialo 2025 (PMID:40157355) detects 0/11 runs (vs 11/11 for neighbors), and "
            "Konig 2026 (PMID:41832177) / Ryan 2025 (PMID:40970386) CRISPR screens are null. Under Hurdle 2, "
            "ALS/FTD models show marked neuronal lysosomal vulnerability (VCP rupture/dysfunction Papadopoulos "
            "2017 PMID:27753622, Clarke 2024 PMID:39593143; neuronal lysosomal failure Tian 2021 PMID:34031600; "
            "axonal lysosome transport Ryan 2025 PMID:40970386; ClC-7 pH regulation Hilton 2026 PMID:43161380), "
            "so blunt H+-leak agonism (Hu 2022 PMID:35750034; LAMP-1/2 brake Zhang 2023 PMID:37390818; drug- and "
            "LAMP-free [K+-bound] 7UNL/7UNM Oh 2022 PMID:35608336; pore blocker 4-AP distinct from non-selective "
            "activator DCPIB Oh 2022 PMID:36279431) risks worsening hydrolase failure versus AKT-gated K+ "
            "stabilization (Wie 2021 PMID:33505021; pharmacological K+-over-H+ pore selectivity across shared "
            "Ile46/Ile271 remains unproven). Parked in Tier 4 Watchlist (keeping Unproven status)."
        ),
        "discriminating_next_test": (
            "(1) Reopen Trigger 1 (Genetics, either trigger sufficient): Next-generation ALS GWAS reaching "
            "genome-wide significance (p < 5e-8) at chr4p16.3 with in-sample LD and per-SNP imputation INFO "
            "resolving rs873786 versus TMEM175 p.Q65P, FinnGen R12 Signal 1 heterogeneity, and p.M393T versus "
            "Humphrey GAK CSC eQTL and IDUA LSC sQTL; or (2) Reopen Trigger 2 (Human iPSC-MN Function): "
            "Functional proof in human ALS/TDP-43 iPSC motor neurons that isogenic p.M393T/p.Q65P editing or "
            "K+-selective TMEM175 stabilization (proving K+-over-H+ selectivity separate from non-selective "
            "activator DCPIB and pore blocker 4-AP, while avoiding Hu 2022 H+-leak lysosomal alkalinization "
            "toxicity) rescues TDP-43 pathology and survival (or direct raw-BAM FACS proof of cell-autonomous "
            "postmortem Ex1-to-Ex5 TMEM175 protein loss or 388-aa ERAD disruption)."
        ),
    },
}
