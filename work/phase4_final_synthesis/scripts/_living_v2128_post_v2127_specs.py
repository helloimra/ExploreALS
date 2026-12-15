"""v2.12.8 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.8 13-trial / 8-drug interventional IT-ASO calibration and TDP-43 cryptic-exon
QC firewalls across active portfolio cells:
- C001 (EALS-001 UNC13A): 13-trial IT-ASO exposure/spacing/DEVOTE/composite sentinel + Brown 2022/Iso-Seq QC.
- C002 (EALS-002 STMN2): 13-trial IT-ASO exposure/spacing/DEVOTE/composite sentinel + orthosteric-vs-splice nuance.
- C006 (EALS-006 KCNQ2): 13-trial IT-ASO calibration + KCNQ2 7CR2 (2.96 A) / dispersed Intron-4 UG patch & Brown 2022 QC.
- C017 (EALS-017 GPNMB/CHIT1): randomized VALOR Guise 2026 IGHM/GPNMB sentinel vs Steffke 2025 EAP NPTX2 boundary & BIIB078 CCL26.
"""
from __future__ import annotations

V2128_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Cross-Disease 13-Trial IT-ASO & Splicing QC Calibration (RUN-P4-037): Across 13 interventional "
            "trials and 8 drugs, GENERATION HD1 (NCT03761849; PMID:38055260) bolus- and LP-controlled 120 mg "
            "Q8W vs Q16W raises CSF protein OAEs 13/263 vs 1/264 (p=0.000838; confounded with 2x annual load "
            "and wtHTT lowering); universal lumbar CSF trough caps fail on first principles (BIIB080 "
            "NCT03186989 PMID:37095250 115 mg Q12W = 498.3 mg/yr, n=14 UB=23.16%, 2/10 CSF protein OAEs); "
            "DEVOTE 50/28 mg steric 2'-MOE (NCT04089566 PMID:41634391; erratum PMID:42026265 NfL-only) yields "
            "0/263 strict-RCT neuro-SAEs (UB=1.39%), 0/24 pre-tolerant adults (UB=14.25%), and 3/56 (5.36%) "
            "non-infantile CSF/ICP pressure OAEs; and BIIB078 (PMID:40865525) plus VALOR Guise 2026 "
            "(PMID:41850233) mandate composite CSF NfL, CCL26, IGHM/GPNMB, and MRI surveillance. Splicing "
            "triage enforces Brown 2022 6,423/6,423 +1 exon-length correction, IKBKG/IKBKGP1 100% 30-mer "
            "quarantine, and canonical positive controls on bulk Iso-Seq (GSE315972 detects 0 novel Bambu "
            "transcripts on STMN2/UNC13A/KCNQ2)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Cross-Disease 13-Trial IT-ASO & Modality Calibration (RUN-P4-037): GENERATION HD1 (NCT03761849; "
            "PMID:38055260) 120 mg Q8W vs Q16W (CSF protein 13/263 vs 1/264, p=0.000838; confounded with 2x "
            "annual load and wtHTT lowering), DEVOTE 50/28 mg steric 2'-MOE (NCT04089566 PMID:41634391; "
            "0/263 strict-RCT UB=1.39%, 0/24 pre-tolerant adults UB=14.25%, 3/56 non-infantile CSF/ICP "
            "pressure OAEs; erratum PMID:42026265 NfL-only), BIIB080 trough-cap rejection (NCT03186989 "
            "498.3 mg/yr, n=14 UB=23.16%), and BIIB078 (PMID:40865525) plus VALOR Guise 2026 (PMID:41850233) "
            "establish composite CSF NfL, CCL26, IGHM/GPNMB, and MRI gates for STMN2 steric SSOs without "
            "precluding oral splice modulators or post-translational JNK stabilization (PMID:30643292)."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " 13-Trial IT-ASO & 3D Splicing QC Calibration (RUN-P4-037): Integrates GENERATION HD1 "
            "(NCT03761849; 120 mg Q8W vs Q16W CSF protein 13/263 vs 1/264, p=0.000838; confounded with 2x "
            "annual load and wtHTT lowering), DEVOTE 50/28 mg steric floor (NCT04089566 PMID:41634391; "
            "0/263 strict-RCT UB=1.39%, 0/24 pre-tolerant adults UB=14.25%, 3/56 non-infantile CSF/ICP "
            "pressure OAEs), BIIB080 lumbar trough-cap rejection (NCT03186989), and composite CSF NfL, CCL26 "
            "(PMID:40865525), IGHM/GPNMB (PMID:41850233), and MRI surveillance. Confirms KCNQ2 Exon-5 skip "
            "(126 nt; PDB 7CR2 retigabine 2.97 A / interchain 2.96 A) utilizes a dispersed GRCh38 Intron-4 "
            "UG patch (0 uninterrupted (UG)3+ runs; 17-19 TG per 50 nt), while Brown 2022 6,423/6,423 +1 "
            "coordinate, FBN3 split-codon, and IKBKG/IKBKGP1 100% pseudogene firewalls bound genome-wide screens."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Interventional CSF Proteomics Sentinel Refinement (RUN-P4-037): Randomized placebo-controlled "
            "VALOR Day-113 CSF proteomics (Guise 2026 PMID:41850233) remains the authoritative anchor for "
            "GPNMB (4.62x MS) and Axis B IGHM (11.66x) tracking, whereas uncontrolled single-arm Steffke 2025 "
            "(PMID:40781905) EAP NPTX2 polarity against extrapolated ALSFRS-R (where CSF NfL p=0.06 NS) is "
            "held unproven, and BIIB078 (PMID:40865525) adds CSF CCL26 alongside NfL and MRI to detect "
            "neurotoxicity missed by routine WBC/protein labs."
        ),
    },
}
