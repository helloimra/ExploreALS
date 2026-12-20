"""Specifications for ExploreALS v2.19.1 (Affinity-Proteomics PAV Isoform-Switch Benchmark,
CIRI2 GT-AG Cryptic-CircRNA Firewall & Human ALS MITD1/RNASEL/RTCB/RLIG1 Multi-Omic Bounds):
  - Prospective active-portfolio guardrail syncs across EALS-001 (C001), EALS-017 (C017),
    EALS-019 (C019), and EALS-033 (S09), strictly preserving zero diff on all 10 pre-living
    frozen historical stage CSVs.
  - RUN-P4-049 metadata covering 5 SHA-256-verified datasets (3 Tier A + 2 Tier B; offline
    clean-clone reproducible).
"""
from __future__ import annotations

RUN_P4_049_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-049",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/50a_refresh_citations_lock_v2191.py;"
        "work/phase4_final_synthesis/scripts/50b_v2191_conjectures_firewall_eval.py;"
        "work/phase4_final_synthesis/scripts/50_register_living_intake_v2191.py"
    ),
    "output_artifacts": (
        "schemas/verified_citations_lock.json;"
        "work/phase4_final_synthesis/outputs/run_p4_049_v2191_conjectures_firewall_eval.json;"
        "registries/living_evidence_updates.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS_GENCODE_V46_COMP_GTF;DS_GENCODE_V46_TX;DS_GNOMAD_V41_CONSTRAINT;"
        "DS_CRYPTIC;DS029_SPILL"
    ),
    "tools_and_skills_used": (
        "gnomad-database;gtex-database;pubmed-database;"
        "carbon_als.loaders;carbon_als.public_apis;living-evidence-intake"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-20T11:05:00Z",
    "summary": (
        "Executed ExploreALS v2.19.1 primary-source replication and human ALS multi-omic firewall "
        "evaluation backed by 5 SHA-256-verified datasets (3 Tier A plus 2 Tier B; offline "
        "clean-clone reproducible) and refreshed schemas/verified_citations_lock.json to 1,299 "
        "PMIDs (+10 net-new: Gao 2018 CIRI2 PMID:28334140, Young 2022 PMID:36050321 plus author "
        "correction PMID:43132787, Karasik 2024/2026 PMID:38823018/41748288, Schlor 2025 "
        "PMID:39845873, Tadros 2025 PMID:39966646, Zoladek 2025 PMID:40112111, Suhre 2025 "
        "PMID:41310232, Koprulu 2026 PMID:42097137; 0 retractions; 0 unlocked errata) and 1,193 "
        "canonical lowercase DOIs (+11 incl. Yoon 2026 preprint DOI:10.64898/2026.12.17.774882): "
        "(1) Independently replicated SRL (sarcalumenin) rs58255304 (16-4206754-TC-T) NMD rescue "
        "(ENST00000572111.1 486-aa TGA PTC 80 nt upstream of Exon 3-4 EEJ vs 932-aa rescue vs "
        "857-aa chr16:4206953 GT bypass vs 473-aa MANE_Select), GTEx v10 Muscle_Skeletal lead "
        "sQTL (NES=+1.399, p=2.43e-305), exact within-ancestry gnomAD v4.1 HWE (N=228,276; NFE "
        "p=0.912), Suhre 2025 MS I3L4D6 pQTL (p=6e-38), Tadros 2025 HCM protection (p=7.98e-10), "
        "and trans-ITGB6 Olink vs Koprulu 2026 sign flip, while proving complete human ALS "
        "genetic and PXD060425 skeletal-muscle proteome nullity; and (2) installed a CIRI2 GT-AG "
        "algorithmic firewall shielding Dattilo 2026 UNC13A c-circRNAs from speculative "
        "non-canonical UU|UA (RNase L/RTCB) or [G/U]|[A/C] (MITD1/ESCRT-III) circles, mapped "
        "composition-adjusted NYGC/Visium/Ruf/Spillman (excluding quarantined Spiteri PXD062542) and same-BAM GSE272626/GSE272624 "
        "L1HS/HERVK-int boundaries (MITD1 tracks L1HS not ISG15; OAS1-3 rise while RTCB and RLIG1 "
        "plunge in TE-high donors; RNASEL drops in paired TDP-43-low M1 neurons with null Spillman protein; "
        "Spillman RTCB homogenate protein +0.355 padj=0.0491), and corrected Brown 2022 RLIG1 "
        "Exon-2 skipping from off-by-one 117 nt to a 118-nt frameshift 38-aa NMD PTC, logging "
        "UPD-2026-12-20-04 and UPD-2026-12-20-05 (177 total; 0 tier or verdict changes; 0 frozen "
        "historical CSV diffs)."
    ),
}

# Prospective active-portfolio guardrail syncs for v2.19.1 (0 diffs on all 10 pre-living frozen CSVs)
V2191_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Dec 2026 CIRI2 GT-AG CircRNA Firewall (RUN-P4-049): "
            "Dattilo 2026 UNC13A c-circRNA calling (DOI:10.64898/2026.09.17.752342 [preprint]) "
            "used CIRI2 (PMID:28334140), whose default canonical GT-AG back-splicing filter "
            "shields reported c-circRNAs from speculative non-canonical UU|UA or [G/U]|[A/C] "
            "excision-ligation artifacts (pre-experimental in Yoon 2026 "
            "DOI:10.64898/2026.12.17.774882 [preprint]; splice-agnostic callers still require "
            "GT-AG and ASO-rescue validation; 0 tier impact)."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Affinity-Proteomics PAV Isoform-Switch Benchmark (RUN-P4-049): "
            "Primary GENCODE v46, GTEx v10 (Muscle_Skeletal lead sQTL p=2.43e-305), gnomAD v4.1 "
            "(N=228,276 exact within-ancestry HWE), and GWAS Catalog v2 Suhre 2025 MS pQTL "
            "(PMID:41310232, I3L4D6 p=6e-38) verification of SRL rs58255304 (plus trans-ITGB6 "
            "Olink vs Koprulu 2026 PMID:42097137 sign flip) adds a canonical PAV isoform-switch "
            "counter-screen benchmark for biofluid proteomics panels (SRL itself is ALS-null "
            "across GWAS, exome, and PXD060425 muscle; 0 tier impact)."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " Dec 2026 MITD1 & RNase L/OAS Composition Boundaries (RUN-P4-049): "
            "In NYGC AIF1+GFAP+SNAP25 composition-adjusted models (VIF<=2.06), MITD1 (Zoladek "
            "2025 PMID:40112111) rises in motor cortex (p=8.9e-4; Visium Layer 5 p=0.0017) "
            "tracking L1HS (GSE272626 cord comp p=7.6e-7) rather than ISG15 (rho=-0.365) with "
            "null UKB Olink ST7 (FDR=1.00), while spinal OAS1 bulk elevation collapses after "
            "composition control (p=0.26-0.71; 0 tier impact)."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " Dec 2026 Retrotransposon Sensor vs RNA-Ligase Polarization (RUN-P4-049): "
            "In same-BAM NYGC TE cohorts (GSE272626 cord n=144; GSE272624 cortex n=142; "
            "composition-adjusted), L1HS/HERVK-int burden rises with OAS3 (cord comp p=1.9e-9), "
            "OAS1/2, MITD1 (comp p=7.6e-7), and IST1 (comp p=7.2e-7) while both RNA ligases RTCB "
            "(cortex L1HS rho=-0.697, comp p=3.8e-8; Spillman C9-FTD protein +0.355, padj=0.0491) "
            "and RLIG1 (Schlor 2025 PMID:39845873; Brown 2022 Exon-2 118-nt frameshift 38-aa NMD "
            "PTC; cortex L1HS rho=-0.508) plunge alongside opposite-sign neuronal RNASEL loss "
            "(Ruf -0.681 p=7.65e-4; Spillman protein null p=0.43-0.59; quarantined Spiteri "
            "PXD062542 excluded; 0 tier impact)."
        ),
    },
}
