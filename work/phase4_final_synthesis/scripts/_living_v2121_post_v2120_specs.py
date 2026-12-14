"""v2.12.1 prospective portfolio overrides (zero diff on all 13 frozen historical CSVs).

Remediates verified external-audit findings across active portfolio cells:
- A02 (L01 / EALS-053 CGAS): splits mouse-selective TDI-6570 from human-selective SS-1386 (PMC12970331).
- A03 & A04 (L04 / EALS-056 DNAJC7; L06 / EALS-058 TBK1): separates Farhan 2019 PTV discovery from Hop 2026
  discovery-stage (13,138 vs 69,775) omnibus + moderate+high burden and nominal high-impact bins.
- A06 (DN-01 / EALS-034 ATG4B): replaces '995 inhibitors' with exact 995 activity records across 665 molecules
  (42 inactive, 9 undetermined; 0 validated activators).
- A10 (C002 / EALS-002 STMN2): replaces '41/52 attrition' with explicit MAD/OLE counts and visit completers.
- A15 (DN-13 / EALS-046 MAOB): replaces '>85-90% human brain saturation' with Freedman 2005 relative PET blockade.
- A17 (L05 / EALS-057 CFAP410): fixes 'Suppl. Data 6' to Supplementary Data 3 (file MOESM6) + discovery denominator.
- A21 (C006 / EALS-006 KCNQ2): adds Joseph 2025 Fig. 3h 3-recording replicate sensitivity span (12.8-31.0%) alongside pooled.
- A27 (DN-12 / EALS-045 CFL1): separates total plasma EV-CFL1 AUCs (0.87 / 0.914) from L1CAM+ EV enrichment.
"""
from __future__ import annotations

V2121_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "yields 18.7-20.8% interpolated M-current loss at Brown LSV 1 dPSI=0.2139 (14.9-16.7% at LSV 2 dPSI=0.1697), retiring uncalibrated complete single-subunit poisoning",
                "yields a pooled-scenario range of 18.7-20.8% interpolated M-current loss at Brown LSV 1 dPSI=0.2139 (14.9-16.7% at LSV 2 dPSI=0.1697) and a 3-recording replicate sensitivity span of 12.8-31.0% across the 2 electroporations / 3 recording experiments (not a CI; RNA dPSI used as a subunit-assembly proxy), retiring uncalibrated complete single-subunit poisoning",
            ),
        ],
    },
    "DN-01": {
        "key_quantitative_anchor_replacements": [
            (
                "CHEMBL1741221 (995 inhibitors, 0 activators)",
                "CHEMBL1741221 (995 activity records across 665 unique molecules, including 42 inactive and 9 undetermined rows; 0 validated small-molecule activators)",
            ),
        ],
    },
    "DN-12": {
        "key_quantitative_anchor_replacements": [
            (
                "Chandran et al. 2026 (Ann Neurol, PMID:42677823) reported plasma EV (L1CAM+-enriched) CFL1 is elevated specifically in Parkinson's disease versus healthy controls (AUC=0.87) and progressive supranuclear palsy (AUC=0.914) with specificity tested against ALS; while plasma EV-CFL1 is analytically distinct from total CSF AQUA PRM-MS, this mandates a Parkinson's/synucleinopathy counter-screen.",
                "Chandran et al. 2026 (Ann Neurol, PMID:42677823) reported total plasma EV-CFL1 is elevated in Parkinson's disease versus healthy controls (AUC=0.87) and progressive supranuclear palsy (AUC=0.914, with ALS specificity testing) and separately noted CFL1 enrichment in L1CAM+ EVs; while plasma EV-CFL1 is analytically distinct from total CSF AQUA PRM-MS, this mandates a Parkinson's/synucleinopathy counter-screen.",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "separating total CSF PRM-MS CFL1 from plasma EV (L1CAM+-enriched) CFL1 (Chandran et al. 2026 Ann Neurol, PMID:42677823).",
                "separating total CSF PRM-MS CFL1 from total plasma EV-CFL1 and L1CAM+ EV fractions (Chandran et al. 2026 Ann Neurol, PMID:42677823).",
            ),
        ],
    },
    "DN-13": {
        "key_quantitative_anchor_replacements": [
            (
                "[11C]-L-deprenyl PET-measured >85-90% human brain saturation in N=3 healthy volunteers (PMID:16204711)",
                "near-complete relative [11C]-L-deprenyl PET tracer blockade (signal reduced to nonspecific white-matter background in N=3 healthy volunteers, PMID:16204711)",
            ),
        ],
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "mouse-active micromolar brain-penetrant cGAS tool TDI-6570 CID:137943015 rescuing TDP-43 Q331K mouse splicing & iPSC microglia-MN co-cultures",
                "species-split cGAS tools: mouse-selective TDI-6570 CID:137943015 [150 mg/kg chow] rescuing TDP-43 Q331K mice [Fig. 3a] and human-selective SS-1386 [IC50=0.071 uM] rescuing human iPSC microglia-MN co-cultures [Fig. 2a]",
            ),
        ],
    },
    "L04": {
        "key_quantitative_anchor_replacements": [
            (
                "Exome-wide significant ALS rare-variant loss-of-function genetic anchor across 17,919 ALS exome cases and 200,703 controls in Hop et al. 2026 (PMID:41917433: MOESM6 gene P=8.765e-8 < 2.89e-6; best bin ultra-rare moderate+high-impact 94 variants OR=2.87 [95% CI 2.008-4.068], P=2.221e-8; singletons moderate+high 62 variants OR=3.837 [2.253-6.481], P=1.622e-6; singletons high-impact 13 variants OR=7.612 [2.496-24.891], P=4.584e-4; ultra-rare high-impact 16 variants OR=4.662 [1.852-11.905], P=1.288e-3; top domains TPR-like helical domain superfamily ENST00000457167 P=4.220e-6 and J-domain superfamily P=7.083e-5; original ALS exome discovery Farhan et al. 2019 PMID:31768050",
                "Combines Farhan et al. 2019 (PMID:31768050; 3,864 ALS cases vs 7,839 controls) genome-wide significant PTV discovery with Hop et al. 2026 (PMID:41917433; discovery cohort 13,138 ALS cases vs 69,775 controls within 17,919 vs 200,703 study total) exome-wide rare-variant association (Supplementary Data 3 file MOESM6 ACAT omnibus P=8.765e-8 < 2.89e-6; Supplementary Data 4 file MOESM7 ultra-rare moderate+high-impact 94 variants OR=2.87 [95% CI 2.008-4.068], P=2.221e-8; singletons moderate+high 62 variants OR=3.837 [2.253-6.481], P=1.622e-6) and nominal high-impact support (singletons high-impact 13 variants OR=7.612 [2.496-24.891], P=4.584e-4; ultra-rare high-impact 16 variants OR=4.662 [1.852-11.905], P=1.288e-3; Supplementary Data 6 domain TPR-like helical superfamily ENST00000457167 P=4.220e-6 and J-domain superfamily P=7.083e-5",
            ),
        ],
    },
    "L05": {
        "key_quantitative_anchor_replacements": [
            (
                "independent Hop et al. 2026 ultra-rare high-impact pLoF burden (7 variants, OR=7.17 [95% CI 2.18-24.14], P=0.00169; Suppl. Data 6 gene P=0.00334; leucine-rich repeat domain P=0.00476, PMID:41917433)",
                "independent Hop et al. 2026 discovery-stage (13,138 cases vs 69,775 controls) ultra-rare high-impact burden (Supplementary Data 4 file MOESM7: 7 variants, OR=7.17 [95% CI 2.18-24.14], P=0.00169; moderate+high P=0.0544; Supplementary Data 3 file MOESM6 gene omnibus P=0.00334; Supplementary Data 6 leucine-rich repeat domain P=0.00476, PMID:41917433)",
            ),
        ],
    },
    "L06": {
        "key_quantitative_anchor_replacements": [
            (
                "Hop et al. 2026 PMID:41917433: 17,919 ALS exomes vs 200,703 controls, ACAT P=1e-16 [reported table floor], URV high-impact pLoF 27 variants OR=18.47 [8.98-42.36] P=1e-16, singleton high-impact 19 variants OR=38.84 [11.94-196.97] P=3.45e-12",
                "Hop et al. 2026 PMID:41917433: discovery cohort 13,138 ALS cases vs 69,775 controls [within 17,919 vs 200,703 study total], Supplementary Data 3 file MOESM6 ACAT P=1e-16 [table floor], Supplementary Data 4 file MOESM7 URV high-impact 27 variants OR=18.47 [8.98-42.36] P=1e-16, singleton high-impact 19 variants OR=38.84 [11.94-196.97] P=3.45e-12",
            ),
        ],
    },
}
