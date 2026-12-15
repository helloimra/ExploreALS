"""v2.12.5 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.5 2-Axis Intrathecal PS-ASO CSF Sentinel and multi-year human motor-unit
recovery calibration across active portfolio cells (post-Stage-C primary PMC full-text verified):
- C001 (EALS-001 UNC13A): 2-Axis IT PS-ASO CSF Sentinel + >=18-36-month neurophysiology calibration.
- C002 (EALS-002 STMN2): 2-Axis IT PS-ASO CSF Sentinel + 3-yr VALOR+OLE HHD (1M-trial 1-yr EMPOWER
  simulation) and >=18-36-month motor-unit calibration.
- C006 (EALS-006 KCNQ2): 2-Axis IT PS-ASO CSF Sentinel + >=18-36-month neurophysiology calibration.
- C017 (EALS-017 GPNMB/CHIT1): undepleted DS045_TRAUT TMT/DIA same-direction non-Ig concordance with
  VALOR Day-113 CSF (incl. GPNMB 4.62x MS / 3.03x ELISA) and adult SMA 12 mg nusinersen Axis A module.
- S06 (EALS-030 SARM1): multi-year post-arrest motor-unit recovery envelopes (Miller 2026, Vermeer 2026,
  Bjelica 2025, Kariyawasam 2020, Ros 2025, Ebersbach 2023, Wolff 2026) calibrating >=18-36-month horizons.
"""
from __future__ import annotations

V2125_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_append": (
            " Two-Axis IT PS-ASO CSF Sentinel & Trial Horizon (RUN-P4-034): Axis A non-blood module "
            "remodeling replicates across N=34 non-overlapping adult SMA 12 mg steric 2'-MOE nusinersen "
            "patients (Heidelberg Cebulla 2025 PMID:40085221 n=24 [n=11 at 42 mo], 46/49 to 49/49 "
            "r=+0.8403-+0.8763; Milan Faravelli 2023 PMID:37543540 n=10; Kessler 2020 PMID:31903607 "
            "Heidelberg overlap separated; Essen Lu 2024 PMID:38750052 Cohort 2 n=10 unaltered at 6 mo; "
            "pediatric efficacy ENDEAR NCT02193074 / CHERISH NCT02292537) and is not a steric-SSO "
            "kill-switch, whereas Axis B selective VALOR IGHM (11.66x, studentized t_pred=+4.136, "
            "leverage 0.7215, p=1.45e-4; PMID:41850233) and JCHAIN (3.28x) track 3-year VALOR+OLE CSF "
            "WBC>10 (79.8%, 83/104), baseline-normal high protein shift (88.2%, 60/68; 26.9% TEAE), and "
            "serious neuro AEs (8.7%; Miller 2026 PMID:41661214, NCT03070119), mandating Phase 1b CSF "
            "IGHM/JCHAIN/WBC/protein surveillance and >=18-36-month horizons paired with MUNIX/NfL "
            "(Ebersbach 2023 PMID:36894607; Wolff 2026 PMID:42235092)."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Two-Axis IT PS-ASO CSF Sentinel & Motor-Unit Horizon (RUN-P4-034): Shared Axis A non-blood "
            "module remodeling across N=34 adult SMA 12 mg steric 2'-MOE nusinersen patients (PMID:40085221 "
            "n=24 [n=11 at 42 mo], PMID:37543540 n=10; Lu 2024 PMID:38750052 n=10 unaltered at 6 mo; "
            "pediatric efficacy ENDEAR NCT02193074 / CHERISH NCT02292537) is not a steric-SSO kill-switch, "
            "while Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, p=1.45e-4; "
            "PMID:41850233) and JCHAIN (3.28x) track 3-year VALOR+OLE safety (Miller 2026 PMID:41661214, "
            "NCT03070119: 79.8% CSF WBC>10 [83/104], 88.2% baseline-normal high protein shift [60/68], "
            "8.7% serious neuro AEs; 27.3% early-start HHD >=0 at 148 wk vs 0% simulated probability across "
            "1M 1-yr EMPOWER trials p<0.001, randomized ALSFRS-R p=0.14), calibrating pivotal horizons to "
            ">=18-36 months with MScanFit MUNE/MUNIX-10 (Vermeer 2026 PMID:42534524; Wolff 2026 PMID:42235092)."
        ),
    },
    "C006": {
        "key_quantitative_anchor_append": (
            " Two-Axis IT PS-ASO CSF Sentinel & Trial Calibration (RUN-P4-034): Axis A shared myeloid/"
            "endolysosomal module remodeling in N=34 adult SMA 12 mg steric 2'-MOE nusinersen patients "
            "(PMID:40085221 n=24 [n=11 at 42 mo], PMID:37543540 n=10; Lu 2024 PMID:38750052 n=10 unaltered "
            "at 6 mo; pediatric efficacy ENDEAR NCT02193074 / CHERISH NCT02292537) is not a steric-SSO "
            "kill-switch, whereas Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, "
            "p=1.45e-4; PMID:41850233) and JCHAIN (3.28x) track 3-year VALOR+OLE neuroinflammation "
            "(Miller 2026 PMID:41661214, NCT03070119: 83/104 WBC>10, 60/68 high protein shift, 9/104 "
            "serious neuro AEs), requiring Phase 1b CSF IGHM/JCHAIN/WBC/protein monitoring and >=18-36-month "
            "functional horizons with MUNIX-10."
        ),
    },
    "C017": {
        "key_quantitative_anchor_append": (
            " Cross-Disease IT PS-ASO CSF Bifurcation (RUN-P4-034): Removing high-leverage treatment-induced "
            "IGHM/JCHAIN from VALOR Day-113 CSF proteomics (PMID:41850233; GPNMB 4.62x MS, padj=1.41e-4) "
            "restores strong same-direction non-Ig concordance with untreated ALS remodeling across both "
            "undepleted Trautwig TMT (DS045_TRAUT PMID:40375307 Sporadic r=+0.7369 p=1.58e-9, C9 r=+0.6997 "
            "p=2.22e-8, n=49) and site-imbalanced undepleted DIA (ALS r=+0.8216 p=8.36e-13, n=48), "
            "replicating the broader Axis A macrophage/endolysosomal module (including VALOR GPNMB; GPNMB "
            "itself unreported in Cebulla text) across N=34 adult SMA 12 mg nusinersen patients "
            "(PMID:40085221, PMID:37543540; Lu 2024 PMID:38750052 n=10 unaltered at 6 mo) as a shared "
            "non-lethal class response distinct from Axis B IGHM/JCHAIN neuroinflammation."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " Multi-Year Post-Arrest Motor-Unit Calibration (RUN-P4-034): 3-year VALOR+OLE early-start "
            "HHD stability/gain (27.3% at 148 wk vs 0% simulated probability across 1M 1-yr EMPOWER trials, "
            "p<0.001; randomized ALSFRS-R p=0.14; Miller 2026 PMID:41661214, NCT03070119), 36-month adult "
            "SMA risdiplam low-floor ATEND median shift (24 to 25, p=0.0023; uncontrolled post-hoc +1-pt "
            "33/55; 10/11 persistent RULM=0 completers vs 16/72 baseline RULM=0; Vermeer 2026 PMID:42534524), "
            "no net 4.5-year adult SMA distal CMAP gain (peroneal p=0.056, median p=0.059 [7.8 to 8.4 mV at "
            "18 mo then decline], ulnar p=0.366; Bjelica 2025 PMID:41174958), pediatric MUNE/CMAP gain with "
            "flat sprouting LSMUP/A50 (Kariyawasam 2020 PMID:33106369), cross-sectional pre-DMT SMA (>=12 yr) "
            "RNS decrement 38% (39/102) overall / 51% (27/53) non-sitters (Ros 2025 PMID:41369146; "
            "reversibility untested), cross-sectional D50-model ALS MUNIX M50 13.8-mo lead in 83.8% "
            "(186/222, reported 84%; Ebersbach 2023 PMID:36894607), and ROCK-ALS fasudil/placebo-pooled "
            "MUNIX-10 (fasudil attenuated decline; informative dropout p=0.002; age/sex/fasudil-adjusted "
            "log(NfL/MUNIX-10) AUC=0.80 [0.70-0.91] vs NfL 0.74 [0.62-0.86], 5-fold CV 0.73 [0.45-0.98]; "
            "Wolff 2026 PMID:42235092) calibrate pivotal SARM1 horizons to >=18-36 months."
        ),
    },
}
