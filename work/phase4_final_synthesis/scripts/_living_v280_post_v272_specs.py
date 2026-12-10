"""Specifications for ExploreALS v2.8.0 Synthesis (RUN-P4-016), Sub-Node De-Bundling, & Targeted Portfolio Refinements."""
from __future__ import annotations

RUN_P4_016_ROW: dict[str, str] = {
    "analysis_run_id": "RUN-P4-016",
    "phase_batch": "Phase4_Final_Synthesis",
    "script_relpath": (
        "work/phase4_final_synthesis/scripts/17_register_living_intake_v280.py;"
        "work/phase4_final_synthesis/scripts/01_build_phase4_unified_portfolio.py;"
        "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py"
    ),
    "output_artifacts": (
        "registries/cohort_overlap_map.csv;registries/subnode_dissection.csv;"
        "registries/living_evidence_updates.csv;registries/analysis_runs.csv;"
        "registries/phase4_unified_portfolio.csv"
    ),
    "datasets_used": (
        "DS001_COUNTS;DS001_META;DS001_ONEILL;DS029_SPILL;DS031_ZHANG;DS045_TRAUT;"
        "DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT;DS_CRYPTIC"
    ),
    "tools_and_skills_used": (
        "pdb-database;pubmed-database;literature-search-europepmc;clinical-trials-database;"
        "openfda-database;opentargets-database;gnomad-database;ucsc-conservation-and-tfbs;"
        "carbon_als.mmcif_parser;carbon_als.medchem;carbon_als.release_guards;uv-python"
    ),
    "reproduced_verified": "yes",
    "run_timestamp_utc": "2026-12-10T07:10:00Z",
    "summary": (
        "Compiled eight focused Living Research Log entries (UPD-2026-12-10-01 through UPD-2026-12-10-08; "
        "87 total entries), registered the 18th participant-overlap group (Barretto spinal/motor-cortex "
        "multiome and Visium group, 22 shared donors) plus dual Zenodo 18370646 links onto the Edinburgh "
        "snRNA-seq and Ulm/DZNE biomarker overlap groups, and expanded the verified citation ledger to 863 "
        "PMIDs, 723 DOIs, and 226 NCTs (0 unexpected retractions; 27 net-new non-retracted PMIDs, preserving "
        "flagged legacy comparator PMID:28388050) while keeping all 80 local-only staged files and 11 "
        "non-CC-BY assets strictly outside public exports (55 core public datasets unchanged). Preserves all "
        "57 hypotheses with 0 tier/decision/Tier-2-rank changes, 0 new Drops, and 0 additions across 17 "
        "symmetrically scored off-portfolio targets, while executing five structural refinements: excluding "
        "deep/pan SCFD1 knockdown in subunit dissection (C015-N1) to decouple non-lethal G2E3 (C015-N2), "
        "prioritizing SUN1-CHMP7 nuclear-import blockade over pan-CHMP7 knockdown ASOs (C014-N1), re-scoping "
        "the brain-penetrant EALS-019 track to TYK2-selective vs dual TYK2/JAK1 with a JAK1-KD "
        "reactive-astrocyte counter-screen hurdle (3 to 4 hurdles in Tier 4 Parked), adding wild-type "
        "native-TARDBP bystander counter-screen hurdles on ATG4B (EALS-034, 3 to 4 hurdles, Tier 2 #6/57 "
        "retention trigger) and PFKP (EALS-039, 4 to 5 hurdles in Tier 3), and queuing 6 priority canonical "
        "ALS genetic genes (SQSTM1, TBK1, TUBA4A, VCP, ANXA11, OPTN) for structured next-cycle review."
    ),
}

# Idempotent subnode_dissection.csv updates (P15-B3a on C015-N1/C015-N2, P15-B3c on C014-N1)
V280_SUBNODE_UPDATES: dict[str, dict[str, str]] = {
    "C015-N1": {
        "append_gnomad_check": (
            "; post-mitotic human i3Neuron CRISPRi knockdown is catastrophically lethal "
            "(Tian 2021 PMID:34031600 plusAO phenotype=-10.2624), excluding deep/pan SCFD1 knockdown"
        ),
        "subnode_verdict_prefix_replace": (
            "KEEP_EXPLORATORY_UNPROVEN:",
            "KEEP_EXPLORATORY_UNPROVEN (DEEP/PAN SCFD1 KNOCKDOWN FALSIFIED_PK_SAFETY):",
        ),
        "append_verdict": (
            " Human post-mitotic i3Neuron CRISPRi lethality (-10.2624, Tian 2021 PMID:34031600) excludes "
            "deep/pan SCFD1 knockdown on PK/safety grounds and decouples non-lethal G2E3 (C015-N2; noting "
            "ARHGAP5 is tracked as a chr14q12 locus rival without a separate subunit card as of Dec 2026), "
            "leaving therapeutic rescue versus any sub-lethal cell-type-specific modulation open pending "
            "bidirectional MN + iMGL dissection."
        ),
    },
    "C015-N2": {
        "append_verdict": (
            " Decoupled from deep-knockdown-lethal SCFD1 (C015-N1) by non-essentiality in post-mitotic "
            "i3Neurons and open-lineage glial motor-cortex snATAC promoter chromatin shifts in Barretto "
            "GSE330130 surviving brain-bank ATAC/RNA SNR and PMI adjustment (Oligodendrocyte beta=-0.2850, "
            "q=0.0140; OPC -0.5061, q=0.0526; Astrocyte -0.4269, q=0.0667)."
        ),
    },
    "C014-N1": {
        "druggability_check_prefix_replace": (
            "INTRATHECAL_ASO_PARTIAL_LOWERING_OR_NUCLEAR_IMPORT_BLOCKADE:",
            "SUN1_CHMP7_NUCLEAR_IMPORT_BLOCKADE_PRIMARY_PAN_KD_ASO_DEMOTED:",
        ),
        "append_druggability": (
            " Selective SUN1-CHMP7 nuclear-import blockade is prioritized over pan-CHMP7 knockdown ASOs "
            "because while CHMP7 CRISPR-KO rescues dividing K562 GR20 cells (+2.86, Kramer 2018 "
            "PMID:29507424), post-mitotic human i3Neuron CRISPRi KD impairs survival (-3.5625 plusAO / "
            "-4.291 noAO, Tian 2021 PMID:34031600; with C014-N2 CHMP2B gain-of-function evaluated separately)."
        ),
    },
}


def apply_v280_subnode_updates(sn_rows: list[dict[str, str]]) -> None:
    """Idempotently apply approved v2.8.0 sub-node refinements (C015-N1/C015-N2, C014-N1)."""
    for sn in sn_rows:
        sid = sn["subnode_id"]
        spec = V280_SUBNODE_UPDATES.get(sid)
        if not spec:
            continue
        if "append_gnomad_check" in spec and "Tian 2021 PMID:34031600" not in sn["gnomad_essentiality_check"]:
            sn["gnomad_essentiality_check"] = sn["gnomad_essentiality_check"].rstrip() + spec["append_gnomad_check"]
        if "subnode_verdict_prefix_replace" in spec:
            old_p, new_p = spec["subnode_verdict_prefix_replace"]
            if new_p not in sn["subnode_verdict"] and old_p in sn["subnode_verdict"]:
                sn["subnode_verdict"] = sn["subnode_verdict"].replace(old_p, new_p, 1)
        if "append_verdict" in spec and spec["append_verdict"].strip()[:40] not in sn["subnode_verdict"]:
            sn["subnode_verdict"] = sn["subnode_verdict"].rstrip() + spec["append_verdict"]
        if "druggability_check_prefix_replace" in spec:
            old_p, new_p = spec["druggability_check_prefix_replace"]
            if new_p not in sn["druggability_check"] and old_p in sn["druggability_check"]:
                sn["druggability_check"] = sn["druggability_check"].replace(old_p, new_p, 1)
        if "append_druggability" in spec and "Kramer 2018 PMID:29507424" not in sn["druggability_check"]:
            sn["druggability_check"] = sn["druggability_check"].rstrip() + spec["append_druggability"]

# Targeted v2.8.0 portfolio precision & approved structural sub-option overrides
# (0 tier, decision, evidence-basis, or Tier-2 rank flips across all 57 hypotheses;
#  approved formal counter-screen hurdles adjust unsolved_hurdle_count on DN-01 [3->4, stays #6/57],
#  DN-06 [4->5, deterministic shift within Tier 3 band], and C019 [3->4, deterministic shift within Tier 4 band])
V280_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "C001": {
        "key_quantitative_anchor_replacements": [
            (
                "and DEVOTE nusinersen NfL erratum PMID:42026265 on PMID:41634391)",
                "and DEVOTE nusinersen NfL erratum PMID:42026265 on PMID:41634391; expression-gated ENCODE eCLIP marks UNC13A unexpressed/untested in K562/HepG2 while lead Window #2 retains positive 100-vertebrate phyloP [+0.27] despite primate-specific cryptic exon, and Gomberg 2025 preprint [PMID:41573891] tested dual TwinFin STMN2+UNC13A lentivirally in SH-SY5Y cells without in vivo dual AAV9 rescue reported as of Dec 2026)",
            ),
        ],
    },
    "C002": {
        "key_quantitative_anchor_replacements": [
            (
                "flagging an opposite-direction soluble tryptic SCG10 lysis caveat)",
                "flagging an opposite-direction soluble tryptic SCG10 lysis caveat; Open Targets v4 PheWAS [PMID:39657122] resolves a harmonized beneficial schizophrenia sign-chain [H4=0.965], ENCODE eCLIP marks STMN2 unexpressed in K562/HepG2 with positive vertebrate phyloP [+0.63], and Gomberg 2025 preprint [PMID:41573891] tested scAAV9 STMN2-only in N=2 neonatal mice vs lentiviral dual TwinFin in SH-SY5Y)",
            ),
        ],
    },
    "C003": {
        "key_quantitative_anchor_replacements": [
            (
                "while anchoring Kv7.2/7.3 physiological gating for QRL-101 and EALS-006 KCNQ2 splice rescue.",
                "while anchoring Kv7.2/7.3 physiological gating for QRL-101 and EALS-006 KCNQ2 splice rescue; calibrated OpenFDA FAERS/SPL review confirms null active SPL after withdrawal alongside historical retinal pigmentation boxed warning [4 FAERS cases, ROR=177.936, PMID:11828828].",
            ),
        ],
    },
    "C006": {
        "key_quantitative_anchor_replacements": [
            (
                "and KCNQ3 [-0.3669 p=0.00149; ANK3 p=0.416]).",
                "and KCNQ3 [-0.3669 p=0.00149; ANK3 p=0.416]; 3:1 KCNQ2/KCNQ3 cryo-EM [PDB 24VI/24VJ/24VK, Wang 2026 Vita 10.15302/vita.2026.05.0032] confirms CLM142 [Wager CNS MPO v1=4.395] occupies 4 pockets [3 KCNQ2 Exon-5 Trp236 + 1 KCNQ3] and remains strictly dependent on canonical Kv7 PIP2 co-binding to open Ser314/Ser353 [4.755 \u00c5 apo to 4.838 \u00c5 CLM142 alone closed to 8.399 \u00c5 CLM142+PIP2 open; static WT cryo-EM does not separate dominant-negative assembly vs ER retention], expression-gated ENCODE eCLIP marks KCNQ2 unexpressed/untested in K562/HepG2, Tian 2021 CRISPRa protects ferroptosis [+3.5683, PMID:34031600], and Boggess 2026 CRISPRi KD splits evoked [+0.3111 p=0.0081] vs spontaneous [-0.1951] firing [PMID:42669708]).",
            ),
        ],
    },
    "S07": {
        "key_quantitative_anchor_replacements": [
            (
                "and Itou 2024 PBMC n=40 elevated ALS Treg% p=0.0191 and CD25+FOXP3- Teff p=0.00611]",
                "and Itou 2024 PBMC n=40 elevated ALS Treg% p=0.0191 and CD25+FOXP3- Teff p=0.00611; calibrated OpenFDA FAERS capillary leak ROR=360.251 sits behind a ~200x peak IV oncology firewall vs low-dose SC MIROCALS [PMID:11828828, PMID:40354799]; Open Targets v4 PheWAS [PMID:39657122] resolves 6 clean harmonized IL2RB +eQTL/+risk agonist-aligned allergic/thyroid/dermatitis chains [higher predicted IL2RB increases risk: dermatitis H4=0.987, hypothyroidism 0.968, rhinosinusitis/nasal polyps 0.873-0.890, respiratory 0.902; asthma sQTL-unresolved; low-dose SC Treg IL2RA/B/G vs IL-15R pleiotropy noted]; RAP-ALS sirolimus Treg benchmark NCT03359538 N=63 was underpowered [Treg RR=2.36 p=0.2365, PMID:37591957; De Nardi 2026 PMID:42760861 C9orf72 n=6 baseline-confounded; MW 914 P-gp ceiling]]",
            ),
        ],
    },
    "DN-01": {
        "unsolved_hurdle_count": "4",
        "unsolved_hurdles_structured": (
            "EMPIRICAL_IPSC_MN_SSO_PROTEIN_AND_LC3YLATION_RESCUE;"
            "SPINAL_MN_CE_PENETRANCE_QUANTIFICATION;"
            "SPONSOR_OWNED_GLP_IT_TOX_AND_CSF_PD_BIOMARKER;"
            "WT_NATIVE_TARDBP_FOOTPRINT_BYSTANDER_COUNTER_SCREEN"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "confirms 8.536:1 divalent-cation margin at 9 mg/5 mL with CpG=0 on lead Window #2.",
                "confirms 8.536:1 divalent-cation margin at 9 mg/5 mL with CpG=0 on lead Window #2; expression-gated ENCODE eCLIP proves promoted lead Window #2 chr2:241668970-241668987(+) overlaps a native TARDBP repressor footprint [K562/HepG2; adult spinal MN threshold unproven, mean phyloP=-0.03], escalating a formal wild-type bystander counter-screen hurdle [3 to 4 hurdles; conditional Tier 2 to Tier 3 retention trigger if WT bystander cryptic inclusion occurs], while Tian 2021 i3Neuron CRISPRi KD elevates lipid peroxidation [+2.4435, p=0.00703, PMID:34031600].",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "and CSF PD biomarker + empirical IT safety scoping before 1-plex GLP IT tox.",
                "a mandatory TDP-43-intact wild-type bystander splicing counter-screen on lead Window #2 chr2:241668970-241668987(+) [conditional Tier 2 to Tier 3 retention trigger if WT bystander cryptic inclusion occurs], and CSF PD biomarker + empirical IT safety scoping before 1-plex GLP IT tox.",
            ),
        ],
    },
    "C015": {
        "key_quantitative_anchor_replacements": [
            (
                "and ARHGAP5 in 3/8.",
                "and ARHGAP5 in 3/8; Tian 2021 post-mitotic human i3Neuron CRISPRi knockdown [PMID:34031600] proves catastrophic SCFD1 lethality [-10.2624], excluding deep/pan SCFD1 knockdown on PK/safety grounds [sub-node C015-N1; leaving rescue vs any sub-lethal cell-type modulation open] and decoupling non-lethal G2E3 [C015-N2], which survives brain-bank ATAC/RNA SNR and PMI adjustment across 3 glial lineages in Barretto GSE330130 motor-cortex snATAC [Oligodendrocyte -0.2850 q=0.0140, OPC -0.5061 q=0.0526, Astrocyte -0.4269 q=0.0667].",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "with SCFD1 Chronos=-1.26 barring pan-CNS knockdown).",
                "with DepMap Chronos=-1.26 and post-mitotic human i3Neuron CRISPRi lethality [-10.2624, PMID:34031600] excluding deep/pan SCFD1 knockdown on PK/safety grounds [decoupling non-lethal G2E3 while leaving rescue vs any sub-lethal cell-type modulation open]).",
            ),
        ],
    },
    "C014": {
        "key_quantitative_anchor_replacements": [
            (
                "restricts partial KD to 1-based Exon-11 3'-UTR chr8:23260600-23261999(+)",
                "restricts partial KD to 1-based Exon-11 3'-UTR chr8:23260600-23261999(+); cross-lineage CRISPR screens show CHMP7 KO rescues dividing K562 GR20 [+2.86, Kramer 2018 PMID:29507424] yet post-mitotic human i3Neuron CRISPRi KD impairs survival [-3.5625/-4.291, Tian 2021 PMID:34031600], prioritizing selective SUN1-CHMP7 nuclear-import blockade over pan-CHMP7 knockdown ASOs [sub-node C014-N1; keeping C014-N2 CHMP2B GoF evaluated separately; Smeyers 2025 PMID:41171761 confirms basal neuronal CHMP2B hit]",
            ),
        ],
    },
    "C018": {
        "key_quantitative_anchor_replacements": [
            (
                "C1QC +0.1664 p=0.539]",
                "C1QC +0.1664 p=0.539]; donor-level Barretto GSE330130 lumbar spinal cord snRNA [22 donors shared with GSE330224 Visium] confirms intrinsic Microglia C1QB [+1.1735, p=0.00321, q=0.0718] and C1QC [+1.0957, p=0.00451, q=0.0721] elevation surviving PMI adjustment",
            ),
        ],
    },
    "C022": {
        "key_quantitative_anchor_replacements": [
            (
                "across CYP27A1, DNAJB2, ATG9A, and TUBA4A.",
                "across CYP27A1, DNAJB2, ATG9A, and TUBA4A; Barretto GSE330130 motor-cortex snATAC identifies DNAJB2 as an open-lineage OPC survivor [-0.2696, p=0.00162, q=0.0826] across brain-bank SNR and PMI adjustment, while ENCODE eCLIP shows DNAJB2 expressed without testable TARDBP/U2AF2 gene IDR peaks in K562/HepG2 [mean phyloP=+1.45].",
            ),
        ],
    },
    "DN-02": {
        "key_quantitative_anchor_replacements": [
            (
                "shunting risk (predicted acc=0.1396 vs 0.0684).",
                "shunting risk (predicted acc=0.1396 vs 0.0684); ENCODE eCLIP confirms lead Window #1 is CLIP-free in testable lines [mean phyloP=-0.61], and Open Targets v4 PheWAS [PMID:39657122] resolves a harmonized beneficial hypothyroidism sign-chain [H4=0.999].",
            ),
        ],
    },
    "DN-07": {
        "key_quantitative_anchor_replacements": [
            (
                "adding an explicit astrocyte bystander counter-screen hurdle in Tier 3.",
                "adding an explicit astrocyte bystander counter-screen hurdle in Tier 3; expression-gated ENCODE eCLIP confirms U2AF2 target-spliceosome occupancy on lead Window #3 chr2:3457781-3457800(+) [mean phyloP=-0.54], paired with Tian 2021 post-mitotic i3Neuron CRISPRi KD lethality [-3.6371 plusAO / -3.2059 noAO, PMID:34031600].",
            ),
        ],
    },
    "DN-09": {
        "key_quantitative_anchor_replacements": [
            (
                "where glial cellular composition is one possible explanation, PMID:36482247).",
                "where glial cellular composition is one possible explanation, PMID:36482247); Open Targets v4 PheWAS [PMID:39657122] resolves an on-target skeletal abnormality risk chain [H4=0.989], and Smeyers 2025 [PMID:41171761] identifies DLGAP1 among 6 basal neuronal FDR/AP-MS hits.",
            ),
        ],
    },
    "C023": {
        "key_quantitative_anchor_replacements": [
            (
                "cis-Golgi SNARE partners (NSF/STX5) pan-essential",
                "cis-Golgi SNARE partners (NSF/STX5) pan-essential; Kramer 2018 K562 GR20 CRISPR-KO sensitization [-4.13, PMID:29507424] reinforces restoration-only polarity, while Takeuchi 2026 [PMID:41218062] shows leave-one-donor-out robust Microglia SEC22B depletion",
            ),
        ],
    },
    "DN-06": {
        "unsolved_hurdle_count": "5",
        "unsolved_hurdles_structured": (
            "HIGH_CONTROL_CNS_FALSE_POSITIVE_POISON_EXON;"
            "NEURONAL_PPP_NADPH_GSH_REDOX_SAFETY_CHECK;"
            "SPINAL_MN_CE_PENETRANCE_QUANTIFICATION;"
            "PFKM_PFKL_ISOZYME_REDUNDANCY_CHECK;"
            "WT_NATIVE_TARDBP_FOOTPRINT_BYSTANDER_COUNTER_SCREEN"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "stepped down across 4 hurdles:",
                "constrained across 5 hurdles:",
            ),
            (
                "sustain the pentose phosphate pathway (PPP)/NADPH antioxidant safety check.",
                "sustain the pentose phosphate pathway (PPP)/NADPH antioxidant safety check; and (5) expression-gated ENCODE eCLIP confirms promoted lead Window #1 chr10:3099792-3099811(+) overlaps a native TARDBP repressor footprint [K562/HepG2; adult spinal MN threshold unproven, mean phyloP=-0.27], requiring a formal wild-type bystander counter-screen hurdle [5 hurdles in Tier 3], while Tian 2021 CRISPRa protects ferroptosis [+2.6331, p=0.00934, PMID:34031600].",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "and Stage-(ii) spinal alpha-MN BaseScope ISH.",
                "a mandatory TDP-43-intact wild-type bystander splicing counter-screen on lead Window #1 chr10:3099792-3099811(+), and Stage-(ii) spinal alpha-MN BaseScope ISH.",
            ),
        ],
    },
    "L03": {
        "key_quantitative_anchor_replacements": [
            (
                "carries 0 data changes.",
                "carries 0 data changes; Open Targets v4 PheWAS [PMID:39657122] resolves a harmonized beneficial chronic bronchitis sign-chain [H4=0.983] behind a peripheral T-cell vs intrathecal CNS firewall.",
            ),
        ],
    },
    "L01": {
        "key_quantitative_anchor_replacements": [
            (
                "requiring neuronal PSMB8 counter-screening].",
                "requiring neuronal PSMB8 counter-screening]; X-ray PDB 9J2W [XL-3156, Zhao 2025 PMID:40461475; catalytic domain lacking aa 1-160 intrinsically disordered region] binds a dual orthosteric/allosteric LLPS pocket [Asp227/Lys219/Arg376/Ser435, 78.6-82.4% mouse conservation] with poor CNS medchem [MW=517.55, TPSA=146.35, Wager CNS MPO v1=2.287 vs active-site comparators G150 4.125, RU.521 4.555, and VENT-03 3.854].",
            ),
        ],
    },
    "C019": {
        "gene_or_drug": "CNS-Penetrant TYK2-Selective vs. Dual TYK2/JAK1 Axis (Baricitinib Arm A Excluded)",
        "primary_modality_specific": "Brain-Penetrant JAK2-Sparing TYK2-Selective or Dual TYK2/JAK1 (Arm B Exploratory, Tier 4 Parked; Oral Baricitinib 2-4 mg QD Arm A excluded on CNS PK/VTE)",
        "unsolved_hurdle_count": "4",
        "unsolved_hurdles_structured": (
            "HUMAN_IPSC_MN_MICROGLIA_TDP43_CLEARANCE_AND_JAK1_VS_TYK2_SELECTIVITY_GATE;"
            "HUMAN_UNBOUND_CSF_KPUU_AND_ENDOTHELIAL_VS_PARENCHYMAL_PD_PROOF;"
            "CALIBRATED_LIVING_CSF_GLIAL_STRATIFICATION_BEYOND_NULL_CXCL10_AND_VTE_FREE_SAFETY;"
            "JAK1_KD_VCAM1_REACTIVE_ASTROCYTE_INDUCTION_COUNTER_SCREEN"
        ),
        "key_quantitative_anchor_replacements": [
            (
                "(2) Arm B (Brain-penetrant JAK2-sparing JAK1-only vs dual TYK2/JAK1;",
                "(2) Arm B (Brain-penetrant JAK2-sparing TYK2-selective vs dual TYK2/JAK1;",
            ),
            (
                "leaves selective brain-penetrant JAK1/TYK2 inhibitors parked",
                "leaves brain-penetrant TYK2-selective vs dual TYK2/JAK1 inhibitors parked",
            ),
            (
                "mediates neuronal monomeric TDP-43 clearance.",
                "mediates neuronal monomeric TDP-43 clearance; cross-lineage human CRISPRi screens separate TYK2 [McQuade 2026 PMID:42694111 microglial IFIT1 suppression log2FC=-0.9255 q=1.89e-08; ReNcell dsRNA rescue +1.95; astrocyte-clean] from JAK1 [microglial genome-wide NS log2FC=-0.41 q=0.549 yet Leng 2022 PMID:36303069 increases pro-inflammatory VCAM1+ iAstrocytes +0.4523 p=0.0041], focusing the brain-penetrant track on TYK2-selective vs dual TYK2/JAK1 with a formal JAK1-KD reactive-astrocyte counter-screen hurdle [4 hurdles in Tier 4 Parked; calibrated OpenFDA FAERS confirms Baricitinib PE ROR=7.192 / DVT ROR=7.281 and monotherapy boxed warning, PMID:11828828].",
            ),
        ],
        "discriminating_next_test_replacements": [
            (
                "test Kp,uu-verified brain-penetrant JAK2-sparing selective JAK1 vs dual TYK2/JAK1 inhibitors",
                "test Kp,uu-verified brain-penetrant JAK2-sparing TYK2-selective vs dual TYK2/JAK1 inhibitors",
            ),
            (
                "before any VTE-screened Phase 2.",
                "plus a mandatory JAK1-knockdown VCAM1+ reactive-astrocyte induction counter-screen comparing TYK2-selective vs dual TYK2/JAK1 leads before any VTE-screened Phase 2.",
            ),
        ],
    },
    "DN-17": {
        "key_quantitative_anchor_replacements": [
            (
                "pending immediate bedside-NEM trapping.",
                "pending immediate bedside-NEM trapping; calibrated OpenFDA FAERS confirms acute hepatic failure ROR=15.67 as an acetaminophen-overdose antidote reverse-causation calibration control [PMID:11828828].",
            ),
        ],
    },
    "C016": {
        "key_quantitative_anchor_replacements": [
            (
                "does not resolve FBXL5/IRP2 causal polarity]",
                "does not resolve FBXL5/IRP2 causal polarity; Tian 2021 post-mitotic i3Neuron CRISPRi KD of FBXL5 surges labile Fe2+ [+16.9104, PMID:34031600], while Phase 2 CARDINALS utreloxastat ferroptosis trial NCT05349721 [posted CT.gov results, N=336: CAFS p=0.516, SAEs 16.36% vs 9.65%, CSF PK unposted as of Dec 2026; separate Phase 1 FIH PK/safety PMID:36516010] fails clinical efficacy]",
            ),
        ],
    },
    "C020": {
        "key_quantitative_anchor_replacements": [
            (
                "under oral AIT-101 in C9orf72-ALS [NCT05163886]",
                "under oral AIT-101 in C9orf72-ALS [NCT05163886]; Tian 2021 post-mitotic human i3Neuron CRISPRi KD of PIKFYVE impairs survival [-3.2712 plusAO / -2.7644 noAO, PMID:34031600] and Smeyers 2025 [PMID:41171761] identifies PIKFYVE among 6 basal neuronal FDR/AP-MS hits",
            ),
        ],
    },
    "S03": {
        "key_quantitative_anchor_replacements": [
            (
                "preserving low-dose IL-2 Treg expansion).",
                "preserving low-dose IL-2 Treg expansion); calibrated CNS MPO review [PMID:22778837, PMID:26991242] flags active anionic carboxylic-acid metabolite mycophenolic acid [Wager CNS MPO v1=5.4 vs Riluzole EALS-013 5.11] for an unpenalized anionic efflux blindspot.",
            ),
        ],
    },
    "DN-16": {
        "key_quantitative_anchor_replacements": [
            (
                "in ~13.4% cortical ALS-TE under EALS-033 Censavudine).",
                "in ~13.4% cortical ALS-TE under EALS-033 Censavudine); monotherapy OpenFDA SPL filtering clears Dolutegravir of a standalone boxed warning [0 monotherapy vs 2 fixed-dose combination labels; stays Deprioritized Tested Regimen on LIGHTHOUSE II and CSF exposure gap].",
            ),
        ],
    },
}
