"""v2.12.6 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.6 cross-biobank donor overlaps and Tier-A multi-omics QC firewalls
(RUN-P4-035, UPD-2026-12-15-03) across synced portfolio targets:
- C002 (EALS-002 STMN2): Tier-A NYGC donor-level spinal HC3 OLS +AIF1+HBB+SNAP25 STMN2 restoration
  (cervical -0.4182 p=3.51e-5 vs base p=0.271; lumbar -0.6424 p=1.40e-8 vs base p=0.943), Yadav
  30.96% MN soup, and Barretto SD004/16 & NEUDM397JGD cross-biobank overlaps.
- C007 (EALS-007 IL1RL1): Barretto LSC bank/PMI/overlap (SD004/16 Edinburgh; NEUDM397JGD NYGC;
  within-ALS APOE soup), Pineda BA4 Oligo UMI/SoupScore drift, and NYGC spinal +CLDN5/COL1A2
  neurovascular-fibrotic suppression firewall.
- C018 (EALS-018 C1q): Barretto GSE330130 LSC bank + ~3x median PMI confounding and verbatim
  cross-biobank donor overlaps (SD004/16 Edinburgh; NEUDM397JGD NYGC) qualifying lumbar microglia.
- C022 (EALS-022 DNAJB2): Pineda 2024 BA4 Oligo UMI/nucleus drop (p=0.0219) anti-correlated with
  SoupScore (rho=-0.8369) requiring log2(UMI/nuc) + Soup adjustment on BA4 oligo hits, plus
  Barretto GSE330130 cross-biobank overlaps (SD004/16 Edinburgh; NEUDM397JGD NYGC).
- L01 (EALS-053 CGAS): Yadav 2023 GSE190442 pooled-MN 30.96% microglial AIF1 soup firewall
  (CD74 58.83, HLA-DRA 35.59 vs CHAT 6.17 CPM) distinguishing glial vs intrinsic MN attribution.
- L03 (EALS-055 CYFIP2): Barretto GSE330224/GSE330130 attribution fix & LSC quarantine plus
  Dargan 2025 PXD054548 6/6 HNRNPA1-Neurite-KD Boyden soma-leakage quarantine.
"""
from __future__ import annotations

V2126_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C002": {
        "key_quantitative_anchor_append": (
            " Tier-A NYGC Spinal HC3 Restoration & Overlap QC (RUN-P4-035): In donor-level NYGC "
            "spinal HC3 OLS (cervical n=193, lumbar n=177), +AIF1+HBB+SNAP25 adjustment unmasks "
            "bulk spinal STMN2 loss (cervical beta=-0.4182 p=3.51e-5 vs base p=0.271; lumbar "
            "beta=-0.6424 p=1.40e-8 vs base p=0.943), while Yadav 2023 pooled MNs carry 30.96% "
            "microglial AIF1 soup and Barretto GSE330130 LSC shares verbatim donors SD004/16 "
            "(Edinburgh) and NEUDM397JGD (NYGC)."
        ),
    },
    "C007": {
        "key_quantitative_anchor_append": (
            " Cross-Biobank Overlap & Multi-Omics QC Firewalls (RUN-P4-035): Barretto GSE330130 LSC "
            "snRNA (DOI:10.64898/2026.07.24.740361; 11 ALS vs 9 Ctrl) shares verbatim ALS donors "
            "SD004/16 with Edinburgh DS_EDIN_PB (CGND-HRA-02749_BA44, PMI=93.0 h; PMID:42551425) and "
            "NEUDM397JGD with NYGC DS001_META (7 libraries, PMI=6.0 h), carries near-complete bank and "
            "~3x median PMI confounding (NEU* ALS 6-22 h + 1 SD004/16 vs 7 NY7* 21-56 h + 2 NEU* Controls) "
            "plus within-ALS Oligo APOE glial soup (r=+0.838/+0.862); Pineda 2024 BA4 Oligo "
            "(PMID:38521060) shows UMI/nuc drop (p=0.0219) anti-correlated with SoupScore "
            "(rho=-0.8369); and donor-level NYGC spinal HC3 OLS (cervical n=193, lumbar n=177) shows "
            "severe endothelial CLDN5 loss (-0.889/-0.745) collapsing spinal BSG under +CLDN5_only "
            "(p=0.3836/0.9709 vs +PLP1_only p=0.00157/0.0178) while amplifying IGFBP7 via suppression "
            "against fibrotic COL1A2 (lumbar r=+0.6031)."
        ),
    },
    "C018": {
        "key_quantitative_anchor_replacements": [
            (
                "donor-level Barretto GSE330130 lumbar spinal cord snRNA [22 donors shared with GSE330224 Visium] confirms intrinsic Microglia C1QB [+1.1735, p=0.00321, q=0.0718] and C1QC [+1.0957, p=0.00451, q=0.0721] elevation surviving PMI adjustment",
                "unstratified donor-level Barretto GSE330130 lumbar spinal cord snRNA [n=20 unique LSC donors; 22 shared across GSE330130 LSC+MTC multiomes and GSE330224 Visium] shows nominal Microglia C1QB [+1.1735, p=0.00321, q=0.0718] and C1QC [+1.0957, p=0.00451, q=0.0721] elevation (q>0.05)",
            ),
        ],
        "key_quantitative_anchor_append": (
            "; cross-biobank donor-overlap and QC analysis (RUN-P4-035) verifies Barretto GSE330130 LSC "
            "snRNA shares verbatim ALS donors SD004/16 (Edinburgh DS_EDIN_PB, PMI=93.0 h) and "
            "NEUDM397JGD (NYGC DS001_META, PMI=6.0 h) and carries near-complete bank plus ~3x median PMI "
            "confounding (10 NEU* [6-22 h] + 1 SD004/16 ALS vs 7 NY7* [21-56 h] + 2 NEU* Controls; "
            "within-ALS Oligo APOE soup r=+0.838/+0.862), quarantining unstratified Barretto LSC from "
            "independent multi-cohort replication credit."
        ),
    },
    "C022": {
        "key_quantitative_anchor_append": (
            " Pineda BA4 Oligo Soup & Cross-Biobank Overlap QC (RUN-P4-035): Pineda 2024 BA4 "
            "oligodendrocytes (PMID:38521060) show a UMI/nucleus drop (p=0.0219) anti-correlated "
            "with SoupScore (rho=-0.8369), requiring log2(UMI/nuc) + Soup sensitivity on BA4 "
            "oligo depletion; Barretto GSE330130 also shares verbatim ALS donors SD004/16 "
            "(Edinburgh) and NEUDM397JGD (NYGC)."
        ),
    },
    "L01": {
        "key_quantitative_anchor_append": (
            " Tier-A Yadav 2023 GSE190442 QC Firewall (RUN-P4-035; PMID:36731429, 55,289 nuclei, 12 "
            "lineages): pooled Motoneurons (n=1,331) carry 30.96% microglial AIF1 ambient soup (10.53 "
            "vs 34.01 CPM; CD74 58.83 and HLA-DRA 35.59 vs CHAT 6.17 CPM), reinforcing glial rather "
            "than intrinsic MN attribution for innate-immune markers and mandating full 11-lineage "
            "non-MN denominators (including Pericytes, n=145) in spinal tissue-share audits."
        ),
    },
    "L03": {
        "key_quantitative_anchor_replacements": [
            (
                "NYGC Visium lumbar ventral horn (GSE330224",
                "Barretto Visium lumbar ventral horn (GSE330224",
            ),
            (
                "and NYGC lumbar spinal microglia (GSE330130 n=11 vs 9: -0.7796, Welch p=0.00510, OLS adj p=0.0290; ambient neuronal RNA caveat)",
                "and unstratified Barretto lumbar spinal microglia (GSE330130 n=11 vs 9: -0.7796, Welch p=0.00510, OLS adj p=0.0290; ambient neuronal RNA caveat; quarantined under RUN-P4-035 for near-complete bank and ~3x median PMI confounding [10 NEU* + 1 Edinburgh SD004/16 vs 7 NY7* + 2 NEU* Controls], verbatim SD004/16 Edinburgh and NEUDM397JGD NYGC overlaps, and GSE330224 donor sharing)",
            ),
        ],
        "key_quantitative_anchor_append": (
            " Dargan 2025 Proteomics Boyden-Leakage Firewall (RUN-P4-035; PXD054548, PMID:40737092): "
            "6/6 HNRNPA1-Neurite-KD proteomics runs fail Boyden soma-leakage QC (WT_NS rho=-0.566, "
            "LMNB1=+0.504) and FUS-Soma-KD_5 detects 4,437 vs 5,472-5,654 proteins, quarantining those "
            "proteomics arms independently of CYFIP2's TDP-43-KD whole-cell RNA depletion (GSE299341)."
        ),
    },
}
