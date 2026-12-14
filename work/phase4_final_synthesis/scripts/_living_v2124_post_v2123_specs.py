"""v2.12.4 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.4 primary assay-hygiene firewalls, species-divergent crosstalk/paralog guardrails,
live clinical trial updates, and KCNQ2 perturbation-polarity bounds across active portfolio cells:
- C001 (EALS-001 UNC13A): adds Ruf 2026 FANS_1..FANS_12 paired-sort stratum (PMID:41803120) nuclear elevation
  on UNC13A (+0.2014 p=0.0106) and SYT7 (+0.2146 p=0.0127) vs canonical STMN2/KCNQ2 loss.
- DN-01 (EALS-034 ATG4B): adds Guise 2024 (PMID:38183652) mmc7 2,237/2,238 Col A misalignment, 80.97%
  negative Spearman drift, 37.50% CTL-to-NON detection drop, +15.8 yr Table 1 age gap, and Ryan 2025
  (PMID:40970386) Table S1 11/14 Halo-vs-endogenous-IF polarity inversion.
- C006 (EALS-006 KCNQ2): adds Guo 2026 (PMID:42234776) total KCNQ2 shRNA knockdown hypoexcitability in NGN2
  cortical iNeurons contrasting with Joseph 2025 (PMID:41174170) dominant-negative KCNQ2-DeltaE5 hyperexcitability
  in cortical and spinal iPSC neurons, plus Wang 2018 (PMID:30166313) 4/4 VSD cooperativity vs Yau 2018 (PMID:30166314).
- S06 (EALS-030 SARM1): adds live NO-ALS completion (NCT04562831, COMPLETED Oct 19, 2026, N=394 actual, 0
  posted results as of Dec 2026) and SARM1-MCL1-BAX metabolic death link (Pan 2025 PMID:41364765 eHAP + axon;
  Lin 2020 PMID:32710818; Tian 2021 PMID:34031600) bounded by SOD1-G93A Bax-/- soma sparing and delayed onset
  without preventing eventual NMJ denervation (Gould 2006 PMID:16928866) and covalent BAX C126 probe CBI-3
  (Shi 2026 PMID:42665659 human ALS iPSC-MN protection, zero human CNS PK).
- L01 (EALS-053 CGAS): adds species-divergent mouse TRIM56 K110 HDAC6-cGAS signaling (Zeng 2025 PMID:39747662;
  human T110 non-acetylatable, human glial polarity unproven despite Yadav 2023 PMID:36731429 spinal HDAC6 Ast
  4.49x & Mic 2.02x, CGAS Mic 17.02x and Tian 2021 PMID:34031600 null HDAC6 survival with lower CellRox ROS
  -6.491), PPIA-vs-PPIF paralog firewall (Warne 2016 PMID:26679998 JW47), Yu 2020 (PMID:33031745) Bax/Bak-
  independent TDP-43 cytokines, Phase 1b IMSB301 (NCT07364513, last updated Jan 23, 2026, 0 CSF endpoints),
  and WO2026175940A1 (KU Leuven/IOCB).
"""
from __future__ import annotations

V2124_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Ruf 2026 FANS_1..FANS_12 paired-sort M1 excitatory nuclei (PMID:41803120, n=8 donors >=50 "
            "nuclei/arm, +0.5 CPM, RUN-P4-033) show nuclear elevation of UNC13A (+0.2014, p=0.0106, 7/8 up) "
            "and SYT7 (+0.2146, p=0.0127, 7/8 up) opposite to canonical STMN2 (-0.5970, p=4.07e-4) and KCNQ2 "
            "(-0.2392, p=0.00535; concordant with all-batch -0.2419, p=0.00746), consistent with pre-NMD "
            "nuclear pre-mRNA retention (or transcriptional compensation) rather than cytoplasmic protein "
            "preservation."
        ),
    },
    "DN-01": {
        "key_quantitative_anchor_append": (
            " Primary assay-hygiene verification (RUN-P4-033) bars unadjusted Guise 2024 (PMID:38183652) "
            "mmc7 rank-mining (2,237/2,238 = 99.96% Col A UniProt-to-gene misalignment; 80.97% negative "
            "Spearman r, median -0.3297; 37.50% CTL-to-NON median detection drop; Table 1 +15.8 yr age gap "
            "71.3 vs 55.5 yr, p=0.00192; null unimputed WithinALS slopes on PSMC4/STUB1/USP14/HSP90AA1 "
            "p=0.092-0.961) and flags Ryan 2025 (PMID:40970386) Table S1 where 11/14 (78.6%) Halo-TDP-43 Up "
            "boosters invert to Down on endogenous untagged immunofluorescence."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Perturbation-polarity boundary (RUN-P4-033): Guo 2026 (PMID:42234776) reports total KCNQ2 "
            "shRNA knockdown in NGN2 cortical iNeurons reduces MEA firing (hypoexcitability), contrasting "
            "with Joseph 2025 (PMID:41174170) dominant-negative KCNQ2-DeltaE5 hyperexcitability in both "
            "cortical and spinal iPSC neurons, alongside Wang 2018 (PMID:30166313) 4/4 KCNQ2 VSD-opener "
            "cooperativity (vs Yau 2018 PMID:30166314 1/4 retigabine on KCNQ3)."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " Live ClinicalTrials.gov refresh (RUN-P4-033) updates NO-ALS (NCT04562831) to COMPLETED "
            "(N=394 actual, Oct 19, 2026; 0 posted results as of Dec 2026), while downstream SARM1-MCL1-BAX "
            "coupling (Pan 2025 PMID:41364765 eHAP discovery + axon models; Tian 2021 PMID:34031600 BAX +AO "
            "+2.237 p=0.0104 vs BAK1 null p=0.455; Lin 2020 PMID:32710818 N-Bak silencing) is bounded by "
            "SOD1-G93A mouse Bax-/- soma sparing and delayed onset/lifespan without preventing eventual NMJ "
            "denervation (Gould 2006 PMID:16928866) and human ALS iPSC-MN protection without human CNS PK on "
            "covalent BAX C126 probe CBI-3 (Shi 2026 PMID:42665659)."
        ),
    },
    "L01": {
        "key_quantitative_anchor_append": (
            " Pathway-crosstalk & live comparator update (RUN-P4-033): Zeng 2025 (PMID:39747662) shows HDAC6 "
            "deacetylates mouse TRIM56 (K110) to restrain cGAS-STING, whereas human TRIM56 carries non-acetylatable "
            "T110 leaving human glial HDAC6-cGAS polarity species-divergent and unproven despite Yadav 2023 "
            "(PMID:36731429) spinal glial enrichment (HDAC6 Ast 4.49x & Mic 2.02x, CGAS Mic 17.02x vs MN) and "
            "Tian 2021 (PMID:34031600) null HDAC6 i3Neuron survival (p=0.792/0.135) with lower CellRox ROS "
            "(-6.491, opposite to PSAP +3.264). Yu 2020 (PMID:33031745) confirms Bax/Bak loss leaves TDP-43 "
            "cytokine induction intact, PPIA (Yadav MN 1.3434) versus PPIF (0.1352; Tian +AO -3.027; Warne 2016 "
            "PMID:26679998 JW47) defines a cyclophilin paralog firewall, and Phase 1b IMSB301 (NCT07364513, "
            "listed RECRUITING as of Dec 2026, last updated Jan 23, 2026, estimated N=6 interferonopathies, 0 CSF "
            "endpoints) plus KU Leuven/IOCB WO2026175940A1 join comparator tracking."
        ),
    },
}
