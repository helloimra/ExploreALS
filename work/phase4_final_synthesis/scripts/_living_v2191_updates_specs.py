"""Specifications for ExploreALS v2.19.1 Living Research Log:
  - 2 atomic v2.19.1 entries (UPD-2026-12-20-04 and UPD-2026-12-20-05) adding primary-verified
    affinity-proteomics PAV/isoform-switch benchmarks (SRL rs58255304) and canonical GT-AG
    CIRI2 cryptic-circRNA / ALS retrotransposon-axis firewalls (MITD1, RNASEL, RTCB, RLIG1)
    while keeping pre-experimental excision-religation conjectures explicitly unproven
    (0 standalone promotions; 62 hypotheses unchanged; 0 diffs on all 10 frozen CSVs).
"""
from __future__ import annotations

V2191_LIVING_UPDATES: list[dict[str, str]] = [
    {
        "update_id": "UPD-2026-12-20-04",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-017;EALS-043;EALS-044;EALS-045",
        "decision_impact": (
            "Adds SRL rs58255304 as a primary-verified isoform-switch affinity-proteomics "
            "protein-altering variant (PAV) counter-screen benchmark alongside CSF/plasma "
            "biomarker panels (EALS-017, EALS-043, EALS-044, EALS-045) while confirming complete "
            "ALS genetic and skeletal-muscle proteome nullity (off-portfolio; 0 tier changes)."
        ),
        "headline": "SRL rs58255304 Isoform-Switch Benchmark & Affinity-Proteomics PAV Counter-Screen",
        "prior_state_or_assumption": (
            "Biofluid affinity-proteomics counter-screens tracked cross-platform TMT-versus-SomaLogic "
            "discordance (including CHI3L1) without a canonical reference-genome frameshift NMD-rescue "
            "PAV benchmark separating epitope switches from true protein abundance."
        ),
        "new_evidence_or_revision": (
            "(1) Primary SRL rs58255304 Replication & Cross-Platform Flip: Offline GENCODE v46 "
            "verification replicates the sarcalumenin (SRL, ENSG00000185739) switch in Yoon 2026 "
            "(DOI:10.64898/2026.12.17.774882 [preprint]): ENST00000572111.1 on GRCh38 ref carries "
            "a 486-aa TGA stop 80 nt upstream of Exon 3-4 EEJ (triggers NMD), rs58255304 1-bp "
            "deletion (16-4206754-TC-T) restores 932-aa full-length SRL (live GTEx v10 "
            "Muscle_Skeletal lead sQTL NES=+1.399, p=2.43e-305), and upstream chr16:4206953 "
            "canonical GT bypass yields 857 aa (opposing sQTL NES=-1.116, p=8.40e-169) beside "
            "473-aa MANE_Select ENST00000399609.7. Live gnomAD v4.1 (N=228,276; AF=0.4864) shows "
            "exact within-ancestry HWE (NFE F_IS=-0.00039, p=0.912), GWAS Catalog v2 confirms "
            "Suhre 2025 MS plasma I3L4D6 pQTL (PMID:41310232, p=6e-38), and Open Targets confirms "
            "Young 2022 QRS (PMID:36050321; erratum PMID:43132787 author typo only, p=2.00e-12), "
            "Tadros 2025 HCM protection (PMID:39966646, p=7.98e-10), plus an opposite-sign "
            "trans-ITGB6 Olink (+0.0415) versus Koprulu 2026 (PMID:42097137, -0.0636) flip. "
            "(2) Complete Human ALS Nullity: SRL is striated-muscle restricted (GTEx v10 "
            "Muscle_Skeletal 241.10 TPM vs brain <0.79 TPM) and null across van Rheenen 2021 EUR "
            "ALS GWAS (rs9924822 p=0.1028), Hop 2026 exome (P=0.0803), FinnGen R12 (0 hits "
            "p<1e-4), PXD060425 human ALS skeletal muscle proteomics (5 vs 5; diff=+0.157, "
            "p=0.395 vs RYR1 p=0.045), and all staged CSF, Olink, and CNS proteomes."
        ),
        "portfolio_and_gate_consequence": (
            "Adds the primary-verified SRL rs58255304 PAV/isoform-switch counter-screen note to "
            "EALS-017 biofluid staging context, locks PMIDs 41310232, 36050321, 43132787, "
            "39966646, and 42097137 plus Yoon 2026 preprint DOI, and holds SRL off-portfolio (0 tier changes)."
        ),
        "primary_sources": (
            "PMID:41310232;PMID:36050321;PMID:43132787;PMID:39966646;PMID:42097137;"
            "DOI:10.64898/2026.12.17.774882"
        ),
        "verification_anchor": "RUN-P4-049",
    },
    {
        "update_id": "UPD-2026-12-20-05",
        "date_iso": "2026-12-20",
        "release_tag": "v2.19.1",
        "update_category": "MODEL_REVISION",
        "affected_ids": "EALS-001;EALS-019;EALS-033",
        "decision_impact": (
            "Installs a CIRI2 GT-AG algorithmic firewall around Dattilo 2026 UNC13A cryptic "
            "circRNAs (EALS-001) and maps human ALS MITD1, VPS4A, RNASEL, OAS1-3, RTCB, and "
            "RLIG1 multi-omic boundaries beside EALS-019 and EALS-033 while keeping speculative "
            "non-canonical RNA excision-religation conjectures pre-experimental (0 tier changes)."
        ),
        "headline": "CIRI2 GT-AG Cryptic-CircRNA Firewall & Human ALS MITD1, RNASEL & RLIG1 Boundaries",
        "prior_state_or_assumption": (
            "Dattilo 2026 UNC13A cryptic circRNAs and ALS retrotransposon/IFN-I axes (EALS-001, "
            "EALS-019, EALS-033) had not been benchmarked against CIRI2 canonical splice-signal "
            "enforcements or composition-adjusted ALS MITD1, RNASEL, RTCB, and RLIG1 trajectories."
        ),
        "new_evidence_or_revision": (
            "(1) CIRI2 GT-AG Firewall on Cryptic CircRNAs: Primary CIRI2 specification "
            "(PMID:28334140) enforces canonical GT-AG back-splicing signals by default, "
            "structurally shielding Dattilo 2026 NYGC c-circRNAs (DOI:10.64898/2026.09.17.752342 "
            "[preprint], EALS-001 UNC13A) from speculative non-canonical UU|UA (RNase L/RTCB) or "
            "[G/U]|[A/C] (MITD1/ESCRT-III) circles proposed in Yoon 2026 "
            "(DOI:10.64898/2026.12.17.774882 [preprint]; both remain pre-experimental and "
            "unproven; only splice-agnostic callers or coincidental GT-AG junctions stay exposed). "
            "(2) Human ALS MITD1, RNASEL & RLIG1 Multi-Omic Bounds: In NYGC bulk RNA-seq "
            "(AIF1+GFAP+SNAP25 adjusted, VIF<=2.06), MITD1 (Zoladek 2025 PMID:40112111) rises in "
            "motor cortex (p=8.9e-4; Visium Layer 5 p=0.0017) and tracks same-BAM L1HS "
            "(GSE272626 cord n=144, comp p=7.6e-7), not ISG15 (rho=-0.365), with null UKB Olink "
            "ST7 (MITD1/IST1 FDR=1.00) and composition-collapsed CHMP7/spinal OAS1. Same-BAM "
            "L1HS/HERVK-int positively tracks OAS3 (comp p=1.9e-9), OAS1/2, MITD1, and IST1 "
            "while both ligases RTCB (cortex L1HS rho=-0.697, comp p=3.8e-8; Spillman C9-FTD "
            "protein +0.355, padj=0.0491) and RLIG1 (Schlor 2025 PMID:39845873; cortex L1HS "
            "rho=-0.508) plunge. RNASEL (Karasik PMID:38823018, PMID:41748288) rises in bulk cord "
            "(comp p=2.0e-5) but drops in paired TDP-43-low M1 neurons (Ruf -0.681, p=7.65e-4, "
            "8/8) with null Spillman C9-FTD protein (p=0.43-0.59; quarantined Spiteri PXD062542 "
            "excluded from primary confirmation). Brown 2022 RLIG1 Exon-2 skipping "
            "(dPSI=+0.262, FDR=4.89e-7, non-cryptic) is corrected from off-by-one 117 nt to a "
            "118-nt frameshift truncating 325-aa RLIG1 to 38 aa (NMD PTC), matching flat "
            "Spillman protein (p=0.80); sparse GSE308462 CSF RNA stays an assay ceiling."
        ),
        "portfolio_and_gate_consequence": (
            "Adds the CIRI2 GT-AG circRNA firewall note to EALS-001 and composition-adjusted "
            "MITD1/OAS/RNASEL/RTCB/RLIG1 TE boundaries to EALS-019 and EALS-033, locks PMIDs "
            "28334140, 40112111, 38823018, 41748288, and 39845873, and keeps all 62 tiers unchanged."
        ),
        "primary_sources": (
            "PMID:28334140;PMID:40112111;PMID:38823018;PMID:41748288;PMID:39845873;"
            "DOI:10.64898/2026.09.17.752342;DOI:10.64898/2026.12.17.774882"
        ),
        "verification_anchor": "RUN-P4-049",
    },
]
