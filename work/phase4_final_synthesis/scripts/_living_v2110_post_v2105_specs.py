"""v2.11.0 prospective portfolio overrides (zero diff on frozen historical CSVs)."""
from __future__ import annotations

V2110_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "DN-01": {
        "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY",
        "key_quantitative_anchor_replacements": [
            (
                "YET held in Tier 2 under Retention-Gate Watch because 6/8 postmortem neuronal cohorts are null",
                "YET scoped to Tier 3 Exploratory Discovery (retaining its full monograph) because 0 human ALS genetics exist and 6/8 postmortem neuronal cohorts are null",
            ),
            (
                "and Tier-2 IT-ASO stoichiometry confirms 8.536:1 divalent-cation margin at 9 mg/5 mL",
                "and intrathecal ASO stoichiometry confirms 8.536:1 divalent-cation margin at 9 mg/5 mL",
            ),
            (
                "[3 to 4 hurdles; conditional Tier 2 to Tier 3 retention trigger if WT bystander cryptic inclusion occurs]",
                "[4 open hurdles; Tier 2 promotion requires human iPSC-MN autophagic-flux rescue and zero wild-type bystander cryptic inclusion]",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "Retention-Gate Watch: Dose-response 2'-MOE SSO walk",
                "Tier 3 Discovery Gate: Dose-response 2'-MOE SSO walk",
            ),
            (
                "[conditional Tier 2 to Tier 3 retention trigger if WT bystander cryptic inclusion occurs]",
                "[Tier 2 promotion gate requiring zero wild-type bystander cryptic inclusion]",
            ),
        ],
    },
    "S06": {
        "key_quantitative_anchor_replacements": [
            (
                "illustrative 39.9-79.7 h 10x-band washout dwell [~37-75 h at median 8.6x]",
                "illustrative ~40-80 h 10x-band washout dwell [~37-75 h at median 8.6x; unmeasured MWC prior]",
            ),
            (
                "3.13% n=2 catastrophic 1:1 floor compresses to 0.0% at n=8] vs. 163.2 h BEXi median full-curve dwell across 28 viable regimes [distinct from illustrative 39.9-79.7 h 10x sub-IC50 band at t1/2=12-24 h]",
                "~3% n=2 catastrophic 1:1 floor compresses to 0.0% at n=8] vs. ~160 h BEXi median full-curve dwell across 28 viable regimes [distinct from illustrative ~40-80 h 10x sub-IC50 band at t1/2=12-24 h; stylized MWC prior; non-covalent ARM-TIR T-lock chemistry remains preclinical and unproven with 0/57 RCSB PDB human SARM1 non-covalent ARM-inhibitor co-crystals]",
            ),
            (
                "96.4-99.97% false-positive go rates, O'Brien-Fleming harm boundary z=2.9626",
                "~96-100% false-positive go rates, O'Brien-Fleming harm boundary z=2.96",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "Prioritize CNS-penetrant reversible non-covalent inter-protomer ARM-TIR T-lock glues",
                "Target biology is Supported while non-covalent ARM-TIR T-lock chemistry remains preclinical and unproven (0/57 RCSB PDB non-covalent ARM-inhibitor co-crystals): prioritize CNS-penetrant reversible non-covalent inter-protomer ARM-TIR T-lock glues",
            ),
            (
                "against the illustrative 39.9-79.7 h 10x-band",
                "against the illustrative ~40-80 h 10x-band",
            ),
        ],
    },
    "C020": {
        "primary_evidence_basis": "MEASURED_HUMAN_RCT_SUBGROUP",
    },
    "S09": {
        "primary_evidence_basis": "MEASURED_HUMAN_RCT_SUBGROUP",
    },
    "C021": {
        "key_quantitative_anchor_replacements": [
            (
                "all-cause deaths 5/34 vs 2/17 p=1.00; retained on PK/safety exclusion with explicit unresolved oral bioavailability and human CNS Kp,uu nuance]",
                "all-cause deaths 5/34 vs 2/17 p=1.00; corroborated by Dec 8, 2026 Brain TRIALS publication PMID:43152665 confirming null ITT ALSFRS-R, baseline imbalance, and 2 unexplained sudden deaths prompting added cardiac monitoring; retained on PK/safety exclusion with explicit unresolved oral bioavailability and human CNS Kp,uu nuance]",
            ),
        ],
    },
    "L04": {
        "discriminating_next_test_replacements": [
            (
                "living-CSF / neuron-derived EV DNAJC7 protein or client-folding pharmacodynamic biomarkers ahead of carrier-first versus sporadic clinical stratification.",
                "living-CSF / neuron-derived EV DNAJC7 protein (noting exploratory between-arm EV-associated DNAJC7 shifts in the Dec 2026 Brain Phase 2 icerguastat study PMID:43152665 / NCT05508074 as unvalidated PD context) or client-folding pharmacodynamic biomarkers ahead of carrier-first versus sporadic clinical stratification.",
            ),
        ],
    },
    "C014": {
        "key_quantitative_anchor_replacements": [
            (
                "gnomAD v4.1 MANE CHMP7 LOEUF=0.496 (pLI=0.984)",
                "gnomAD v4.1.1 MANE CHMP7 LOEUF=0.430 (pLI=1.000)",
            ),
        ],
    },
}
