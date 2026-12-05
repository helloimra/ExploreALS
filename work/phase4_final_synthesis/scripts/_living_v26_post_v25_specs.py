"""Specifications for ExploreALS v2.6.0 Living-Evidence Synthesis (RUN-P4-012) & Targeted Portfolio Precision Refinements."""
from __future__ import annotations

RUN_P4_012_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-012",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/13_register_living_intake_v26.py;"
        "work/phase4_final_synthesis/scripts/03b_apply_nov2026_retrospective_registries.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "scripts/build_clinical_trials_ledger.py"
    ),
    "output_artifacts": (
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv;"
        "registries/datasets_manifest.csv;registries/cohort_overlap_map.csv;"
        "registries/clinical_trials_ledger.csv;registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_PDB_KCNQ2_22SA_22SB;DS_GENCODE_V46_COMP_GTF;DS_ZENG_APA;"
        "DS001_COUNTS;DS001_META;DS001_ONEILL"
    ),
    "tools_and_skills_used": (
        "pdb-database;clinical-trials-database;literature-search-europepmc;"
        "alphagenome-variant-impact-score;carbon_als.mmcif_parser;carbon_als.finemapping;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-04T18:45:00Z",
    "summary": (
        "Compiled nine focused Living Research Log entries (UPD-2026-12-04-01 through UPD-2026-12-04-09; 56 total "
        "entries), expanded the synchronized ClinicalTrials.gov v2 ledger from 192 to 208 trials alongside 13 "
        "non-US-only global trials, added OVL_NAGOYA_BOLOGNA_BIOFINDER (14 to 15 donor-overlap clusters), and "
        "registered DS_PDB_KCNQ2_22SA_22SB (47 core datasets) while preserving all 57 hypothesis ranks, tiers, "
        "hurdle counts, and triage verdicts. Synthesizes KCNQ2 cryo-EM 22SA activator vs 22SB blocker structures "
        "and constitutive pore-gate sQTL rs6010942, SARM1 fitted dimeric allostery and SLC25A51 resilience, "
        "NYGC 11-region QTLs and 9-region SuSiE colocalization, rd8kt4brt5.2 splicing and E-MTAB-15653 cytosolic "
        "NMD mechanics, compartment-separated CSF/plasma/microglial proteomics and BIIB078 postmortem spinal safety, "
        "FinnGen R12 founder-block decomposition, and GSE352490 Xenium spatial cryptic-exon profiling."
    ),
}

# Targeted v2.6.0 precision annotations for existing portfolio records (0 tier, decision, rank, or hurdle flips across all 57 rows)
V26_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_replacements": [
            (
                "CSF NPTX2 is scoped as an exploratory marker per PMC12682945 / PMID:40781905)",
                "CSF NPTX2 is scoped as an exploratory marker per PMC12682945 / PMID:40781905 and PMID:43119956; SH-SY5Y E-MTAB-15653 confirms cytosolic SMG1-11j NMD rescue [difference-in-differences +1.485] while MAGNET NCT06008249 terminated on homozygous UNC13A lithium survival futility and PXD055796 PMID:40865525 DNA-gapmer RNASET2/DNASE2 shifts stay an unproven monitoring gate for DNA-free 2'-MOE SSOs)",
            ),
        ],
    },
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "barring premature Week 4-16 NfL futility stops)",
                "barring premature Week 4-16 NfL futility stops, reinforced by PMID:43104715 showing 40.2% consecutive ALS serum NfL pair volatility >30%; SH-SY5Y E-MTAB-15653 confirms nuclear premature-polyadenylation decay distinct from cytosolic NMD, while PXD055796 PMID:40865525 BIIB078 RNASET2/DNASE2 monitoring stays unproven for DNA-free 2'-MOE SSOs)",
            ),
        ],
    },
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "with CSF NPTX2 scoped as an exploratory marker per PMID:40781905).",
                "with CSF NPTX2 scoped as an exploratory marker per PMID:40781905; PDB 22SA c60 activator [open S314 9.91 \u00c5] vs PDB 22SB c106 33.1 nM blocker [closed 3.86 \u00c5, L307 cliff, PMID:42631357] confirms retigabine-pocket openers still require Exon-5 Trp236, NYGC rs6010942 splices pore-gate aa 310-319 as a potential pharmacogenetic modifier [GWAS p=0.435], CB03-154 NCT07082192 completed N=255 enrollment per sponsor disclosure [CT.gov N=240 RECRUITING as of Sep 2026], and LATE-NC hippocampal GSE352490 detects sparse 1-probe cryptic KCNQ2 within excitatory neurons [partner-ratio p=0.0117, FDR=0.280]).",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "NR/NMN-to-SARM1 interaction caution (PMID:39352636; NOPARK PMID:42848371).",
                "NR/NMN-to-SARM1 interaction caution (PMID:39352636; NOPARK PMID:42848371), fitted dimeric (n=2) MWC constants (L=73, NMN KA=0.51 uM, NAD+ KI=6.6 uM, PMID:43106601), SLC25A51 mitochondrial NAD+ resilience (PMID:42926506), and NYGC neocortical-only inverse SARM1 eQTL polarity (lateral motor cortex PP.H4=0.971 vs. spinal distinct PP.H3=0.66-0.88).",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "remains excluded from 3-plex on Alu 0-mm/ELOC off-targets.",
                "remains excluded from 3-plex on Alu 0-mm/ELOC off-targets; NYGC 9-region SuSiE separates pan-CNS G2E3 sQTL/eQTL (PP.H4=0.951/0.929) from cortical-plus-cerebellar spinal-null SCFD1 eQTL (PP.H4=0.932).",
            ),
        ],
    },
    "C017": {
        "key_quantitative_anchor_replacements": [
            (
                "and CHI3L1/CHI3L2 are catalytically inactive pseudochitinases.",
                "and CHI3L1/CHI3L2 are catalytically inactive pseudochitinases (reinforced by PMID:41762671 98,522-cell M1 snRNA-seq neuronal CHIT1/CHI3L1 expression and r=0.71-0.75 NfL/pNfH correlation, PXD062419 PMID:40681694 zero native CHIT1 peptides, and PXD057586 PMID:39593143 opposite isogenic VCP GPNMB shifts).",
            ),
        ],
    },
    "C010": {
        "key_quantitative_anchor_replacements": [
            (
                "(ISRCTN15525855; definitive powered clinical efficacy confirmation remains outstanding).",
                "(ISRCTN15525855; live UK ISRCTN XML confirms ropinirole arm closed 6 Oct 2026 alongside metformin and nifedipine on 4 Aug 2026 for Phase 2a blood-NfL futility).",
            ),
        ],
    },
}
