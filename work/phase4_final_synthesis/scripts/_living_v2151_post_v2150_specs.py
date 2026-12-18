"""ExploreALS v2.15.1 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes RUN-P4-044 living CSF pan-ND calibration, postmortem MN survivorship and PXD063188
fractionation firewalls, and adjacent clinical/genetic safety bounds across active portfolio rows
without altering tiers, ranks, verdicts, hurdle counts, or frozen historical registries.
"""
from __future__ import annotations

V2151_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C017": {
        "key_quantitative_anchor_append": (
            " AD CSF Pan-ND & Platform Flip Calibration (RUN-P4-044): Rathore 2026 ADNI symptomatic AD "
            "CSF (N=1,104 TMT; n=433 SomaLogic, PMID:43150395) confirms pan-neurodegenerative TMT elevation across CHIT1 "
            "(q=6.52e-8), CHI3L1 (q=1.45e-11, yet flipping negative on same-cohort SomaLogic -0.023), "
            "and GPNMB (q=0.0129), while Rutledge 2024 (PMID:38467937) confirms weak PD Olink CSF-vs-plasma "
            "correlation (r=0.2164)."
        ),
    },
    "DN-10": {
        "key_quantitative_anchor_append": (
            " AD/PD Specificity Contrast & Dellar QC-Pool Drift (RUN-P4-044): DPP6 is AD-null in Rathore "
            "2026 symptomatic ADNI AD CSF (N=1,104 TMT, p=0.532, PMID:43150395) and PD-null in Rutledge "
            "2024 PD Olink CSF (discovery p=0.536, PPMI p=0.166, PMID:38467937; differentiating from "
            "pan-ND CFL1/CHIT1), while Dellar 2025 non-replication tracks a 1.853 log2 QC-pool drift "
            "span; Yadav spinal MNs enrich DPP6 in Visceral over Alpha MNs (+2.08 log2FC)."
        ),
    },
    "DN-11": {
        "key_quantitative_anchor_append": (
            " AD/PD Specificity Contrast & Dellar QC-Pool Drift (RUN-P4-044): DPP10 is AD-null in Rathore "
            "2026 symptomatic ADNI AD CSF (N=1,104 TMT, p=0.548, PMID:43150395) and PD-null in Rutledge "
            "2024 PD Olink CSF (discovery p=0.257, PPMI p=0.369, PMID:38467937), while Dellar 2025 "
            "non-replication tracks extreme QC-pool drift (3/8 QC pools detected, 2.362 log2 span); "
            "Yadav spinal MNs enrich DPP10 in Visceral over Alpha MNs (+2.10 log2FC)."
        ),
    },
    "DN-12": {
        "key_quantitative_anchor_append": (
            " AD CSF Elevation & QC-Drift Guardrail (RUN-P4-044): Rathore 2026 symptomatic ADNI AD CSF "
            "(N=1,104 TMT; n=433 SomaLogic, PMID:43150395) demonstrates significant CFL1 elevation (TMT "
            "coef=+0.0717, p=3.81e-4, BH q=0.00355; SomaLogic std_coef=+0.0752, p=0.135 NS) alongside a "
            "1.645 log2 Dellar QC-pool drift span, mandating an AD counter-screen alongside "
            "Parkinson's/synucleinopathy mimics."
        ),
        "discriminating_next_test_append": (
            " Include symptomatic Alzheimer's disease CSF controls alongside Parkinson's mimics (Rathore "
            "2026 AD TMT q=0.00355, PMID:43150395)."
        ),
    },
    "L04": {
        "key_quantitative_anchor_append": (
            " PXD063188 Fractionation & Alpha-MN Survivorship Qualification (RUN-P4-044): Recomputing "
            "DS_PXD063188_NUCCYTO exposes inner-mitochondrial N-down/C-up detachment (OR=25.37, p=5.67e-9) "
            "and mitotic expansion (TYMS +4.28 C, MKI67 +3.36 N), qualifying UPD-2026-12-05-05 DNAJC7 "
            "(Cyto +2.514 p=0.0043, Nuc +0.082 NS); Yadav spinal MNs also enrich DNAJC7 in Alpha over "
            "Visceral MNs (-1.46 log2FC)."
        ),
    },
    "C023": {
        "key_quantitative_anchor_append": (
            " PXD063188 Washout & Alpha-MN Survivorship Qualification (RUN-P4-044): In DS_PXD063188_NUCCYTO, "
            "YKT6 drops only in washed-out nuclei (Nuc -1.001 p=0.00236) with flat cytosol (Cyto -0.025 "
            "p=0.852 NS) under mitochondrial detachment (OR=25.37), qualifying UPD-2026-12-05-05; Yadav "
            "MNs enrich YKT6 in Alpha over Visceral MNs (-2.56 log2FC)."
        ),
    },
    "DN-19": {
        "key_quantitative_anchor_append": (
            " Downstream UGCG Clinical Safety & GBA2 SPG46 Polarity Bounds (RUN-P4-044): Downstream of "
            "EALS-052 (and IT SPTLC1 ASO LTX-002 NCT07660614), the Nov 18, 2026 US FDA INFILBRAY "
            "(venglustat, NDA221144, GD3 LEAP2MONO NCT05222906) label warns of depression (28/362 vs "
            "19/340) and suicidality (4/362 vs 0/340) plus embryofetal lethality alongside terminated "
            "MOVES-PD (NCT02906020 N=273), STAGED-PKD (NCT03523728 N=478), and AMETHIST GM2 (NCT04221451 "
            "N=75), plus active, not recruiting Fabry PERIDOT (NCT05206773 N=122, no posted results as of "
            "Dec 2026) and primate UGCG Tyr196 (PDB 26QI/26QH/26QJ, Wu 2026 PMID:42649293). Separately, "
            "52 ClinVar P/LP variants causing recessive SPG46 plus nominal (sub-Bonferroni) Hop 2026 GBA2 "
            "singleton high-impact LoF risk (OR=4.41, P=0.000729; ACAT P=0.00275, PMID:41917433) invert "
            "mouse GBA2-inhibition polarity for AMBALS (ambroxol, NCT05959850, unknown status / no posted "
            "results as of Dec 2026)."
        ),
    },
    "C019": {
        "key_quantitative_anchor_append": (
            " Upstream IL6R/IL6ST Clinical & Genetic Firewall (RUN-P4-044): ALS tocilizumab NCT02469896 "
            "(N=22, underpowered unproven) and gMG LUMINESCE (NCT04963270, PMID:39862880; met modest "
            "Wk24 MG-ADL -1.02 p=0.0120 before sponsor OLE halt), constrained IL6ST/ADAM17 (gnomAD v4.1.1 "
            "LOEUF 0.370/0.527), Trautwig ALS DIA CSF sgp130 (5-group omnibus p=0.000285: C9-vs-asym "
            "-0.233, sALS -0.100 nominal p=0.0362, PMID:40375307; TMT p=0.0775 and Dellar re-median "
            "p=0.158 NS; AD-null in Rathore 2026 TMT p=0.132, PMID:43150395), null rs2228145 (p=0.322, "
            "PMID:34873335), prospective Pan 2026 UKB ST7 null (p=0.233-0.821), and Edinburgh microglial "
            "IL6R/IL6ST loss (-0.660/-0.566) favor TYK2-selective sparing of classical IL-6/gp130/STAT3 "
            "while holding UC-only ~150 kDa olamkicept (NCT03235752) off-portfolio."
        ),
    },
    "S09": {
        "key_quantitative_anchor_append": (
            " CSF IL-6 Reactive & rs2228145 Calibration (RUN-P4-044): Prospective Pan 2026 UKB ST7 "
            "shows IL6/IL6R/IL6ST are null pre-symptomatically (p=0.233-0.821) and ALS tocilizumab "
            "NCT02469896 (N=22) remains underpowered, indicating CSF IL-6 PD interpretation in TPN-101 "
            "trials should adjust for reactive post-onset inflammation and IL6R rs2228145 genotype."
        ),
    },
    "S06": {
        "key_quantitative_anchor_append": (
            " NOPARK PD Levodopa/COMT Separation & SIRT3 Structural Boundary (RUN-P4-044): NOPARK "
            "(PMID:42848371; MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, SAEs 17/205 vs 29/205) enrolled "
            "early PD patients on stable dopaminergic/levodopa therapy where NR-driven NNMT methyl-donor "
            "depletion confounds COMT/levodopa pharmacology, separating PD worsening from ALS SARM1 NMN "
            "hypotheses while NO-ALS (NCT04562831, N=394) has no posted results as of Dec 2026; 0/4 "
            "SIRT3 PDBs supply a native-peptide small-molecule allosteric ternary template (binary PDB "
            "9KTK PMID:40454347; fluorogenic p53-AMC PDB 8V15/8V5U; protein-complex PDB 8BBK)."
        ),
    },
    "L02": {
        "key_quantitative_anchor_append": (
            " NOPARK PD Levodopa Separation & SIRT3 Boundary (RUN-P4-044): NOPARK (PMID:42848371; "
            "MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, lower SAEs 17/205 vs 29/205) reflects PD "
            "levodopa/COMT methyl-donor confounding rather than ALS toxicity (NO-ALS NCT04562831 N=394 "
            "has no posted results as of Dec 2026), and 0/4 SIRT3 PDBs supply a native-peptide "
            "small-molecule allosteric ternary template (binary PDB 9KTK PMID:40454347; fluorogenic "
            "p53-AMC PDB 8V15/8V5U; protein-complex PDB 8BBK)."
        ),
    },
}
