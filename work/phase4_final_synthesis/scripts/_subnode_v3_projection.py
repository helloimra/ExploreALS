"""Project curated registries/subnode_dissection.csv rows into Dossier Standard v3 (NIH IDG TDL + Objective TSA)."""
from __future__ import annotations

import re

from _public_taxonomy import polish_evergreen_prose, sanitize_public_prose
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

SUBNODE_TDL: dict[str, str] = {
    "C3": "Tclin",
    "CHIT1": "Tchem",
    "GPNMB": "Tbio (Ph2 ADC)",
    "C1QA": "Tbio (Ph2/3 mAb)",
    "C1QB": "Tbio (Ph2/3 mAb)",
    "C1QC": "Tbio (Ph2/3 mAb)",
}

SUBNODE_TSA: dict[str, str] = {
    "NSF": "HIGH_ESSENTIALITY",
    "YKT6": "HIGH_ESSENTIALITY",
    "SCFD1": "HIGH_ESSENTIALITY",
    "STX5": "HIGH_ESSENTIALITY",
    "SEC22B": "HIGH_ESSENTIALITY",
    "C3": "SYSTEMIC_IMMUNE",
    "C1QA": "SYSTEMIC_IMMUNE",
    "C1QB": "SYSTEMIC_IMMUNE",
    "C1QC": "SYSTEMIC_IMMUNE",
    "C4B": "SYSTEMIC_IMMUNE",
    "CHMP7": "SELECTIVITY_GATE",
    "CHMP2B": "SELECTIVITY_GATE",
    "G2E3": "SELECTIVITY_GATE",
    "GOSR1": "SELECTIVITY_GATE",
    "GDI2": "SELECTIVITY_GATE",
    "GPNMB": "SELECTIVITY_GATE",
    "CHIT1": "LOW_CONSTRAINT",
    "CHI3L1": "LOW_CONSTRAINT",
    "CHI3L2": "LOW_CONSTRAINT",
}

VERDICT_LABELS: dict[str, str] = {
    "KEEP_EXPLORATORY_UNPROVEN": "Keep · Exploratory",
    "KEEP_EXPLORATORY_UNPROVEN (DEEP/PAN SCFD1 KNOCKDOWN FALSIFIED_PK_SAFETY)": "Keep · Exploratory (Deep KD Excluded)",
    "KEEP_EXPLORATORY_UNPROVEN (LEAD SUB-NODE)": "Keep · Exploratory (Primary Target)",
    "KEEP_EXPLORATORY_UNPROVEN (C9-ASYM CLAIM REFUTED)": "Keep · Exploratory (Asymptomatic C9 Null)",
    "KEEP_EXPLORATORY_UNPROVEN_PRIMARY_SUBNODE": "Keep · Exploratory (Primary Subunit)",
    "KEEP_EXPLORATORY_UNPROVEN_SECONDARY_SUBUNIT": "Keep · Exploratory (Secondary Subunit)",
    "RECLASSIFY_BENCHMARK_OR_BIOMARKER": "Reclassify · Fluid Biomarker",
    "RECLASSIFY_BENCHMARK_OR_BIOMARKER (WRONG SIGN FOR INHIBITION)": "Reclassify · Biomarker (Neuroprotective Role)",
    "EXCLUDE_SELECTIVITY_PARALOG": "Counter-Screen · Non-Causal Paralog",
    "EXCLUDE_PAN_ESSENTIAL_SNARE": "Counter-Screen · Pan-Essential cis-SNARE",
    "EXCLUDE_INFRAME_NONCRYPTIC": "Counter-Screen · In-Frame Splice Isoform",
    "EXCLUDE_PAN_ESSENTIAL_ATPASE": "Counter-Screen · Pan-Essential AAA+ ATPase",
    "EXCLUDE_NULL_CSF_PROTEIN": "Counter-Screen · Null CSF Protein",
    "DROP (ARTIFACT_CONFOUNDED)": "Excluded · Confounded RCCX / Null CSF",
}

COLONLESS_VERDICT_PROSE: dict[str, str] = {
    "KEEP_EXPLORATORY_UNPROVEN_PRIMARY_SUBNODE": (
        "Retained as primary EALS-014 nuclear-envelope surveillance subunit favoring selective SUN1-CHMP7 nuclear-import blockade over pan-CHMP7 knockdown ASOs, given post-mitotic human i3Neuron CRISPRi knockdown survival impairment (-3.5625 / -4.291, Tian 2021 PMID:34031600)."
    ),
    "KEEP_EXPLORATORY_UNPROVEN_SECONDARY_SUBUNIT": (
        "Evaluated separately with CHMP7 retained as sole primary target: pan-allele CHMP2B knockdown carries high neuronal ANXA11 membrane-repair and autophagy liability, restricting any exploratory comparator to 1-based Exon-6 3'-UTR (sparing c.532-1G)."
    ),
}

PREFIX_REPLACEMENTS = (
    ("HIGH_LIABILITY_FOR_COMPLETE_ABLATION:", "High liability for complete ablation:"),
    ("PARALOG_COMPENSATED_IN_MITOSIS_BUT_NEURONAL_REPAIR_AND_AUTOPHAGY_REQUIRED:", "Paralog-compensated in mitosis, neuronal repair & autophagy required:"),
    ("INTRATHECAL_ASO_PARTIAL_LOWERING_OR_NUCLEAR_IMPORT_BLOCKADE:", "Intrathecal ASO partial lowering or nuclear-import blockade:"),
    ("SUN1_CHMP7_NUCLEAR_IMPORT_BLOCKADE_PRIMARY_PAN_KD_ASO_DEMOTED:", "Selective SUN1-CHMP7 nuclear-import blockade prioritized over pan-CHMP7 knockdown ASO:"),
    ("SUBUNIT_SELECTIVE_EXPLORATORY_PARTIAL_ASO:", "Subunit-selective exploratory partial ASO:"),
)

SCORE_100_RE = re.compile(r";?\s*(?:5D\s+liability|gene-liability)\s*=\s*[0-9.]+/100\s*(?:\([^)]*\))?\.?", re.IGNORECASE)
INLINE_100_RE = re.compile(r"\b100/100\s+")

SUBNODE_V4_SUMMARY: dict[str, dict[str, str]] = {
    "SCFD1": {
        "gnomad_kpi": "LOEUF 0.472 · pLI 0.996 (v4.1.1)",
        "depmap_kpi": "Chronos -1.26 · i3N -10.26 lethal",
        "pocket_kpi": "0 human PDB · 0 selective ligands",
        "ruling_1line": "Opposite MN (+0.048) vs iMGL (-0.22 to -0.31) slopes; deep KD lethal.",
        "ruling_bluf": "Retained as a genetically supported chr14q12 effector candidate, but deep pan-cellular knockdown is excluded by catastrophic post-mitotic human neuron CRISPRi lethality (-10.26, PMID:34031600) and DepMap pan-essentiality (Chronos -1.26). Any therapeutic hypothesis requires bidirectional allele-specific CRISPRi/CRISPRa directionality proof across motor neurons and microglia.",
    },
    "G2E3": {
        "gnomad_kpi": "LOEUF 0.500 · pLI 0.939 (v4.1.1)",
        "depmap_kpi": "Chronos -0.02 (non-lethal i3N)",
        "pocket_kpi": "AF-Q7L622 · active PHD2/3, 0 ligands",
        "ruling_1line": "Non-lethal; glial snATAC shifts, but Alu windows fail 0-mm safety.",
        "ruling_bluf": "Decoupled from deep-knockdown-lethal SCFD1 by neuronal non-essentiality and glial motor-cortex snATAC promoter shifts (Oligo q=0.014). However, bulk cryptic detection is 0.54%, Ribo-seq and DIA protein are null, and Intron-1 Alu windows fail off-target screening.",
    },
    "YKT6": {
        "gnomad_kpi": "LOEUF 0.663 (v4.1.1) · p.Y64C 0.18% ALS",
        "depmap_kpi": "Chronos -1.54 (pan-essential)",
        "pocket_kpi": "Rat 3KYQ / Human 6J74 · 0 ligands",
        "ruling_1line": "Primary rare-coding target (p.Y64C); positive Longin stabilization only.",
        "ruling_bluf": "Primary EALS-023 target anchored by rare ALS variant p.Tyr64Cys (AVI 24.5), TDP-43 3'-UTR lengthening, and PTAR1 Exon-2 skipping. Pan-essentiality (Chronos -1.54) and homozygous LoF disease restrict intervention strictly to Cys195-retaining positive stabilization.",
    },
    "SEC22B": {
        "gnomad_kpi": "LOEUF 0.541 · pLI 0.939 (v4.1.1)",
        "depmap_kpi": "Chronos -1.14 (essential)",
        "pocket_kpi": "PDB 3EGD PPI · no selective pocket",
        "ruling_1line": "Non-causal paralog: null Ribo-seq and cortical DIA; low-GC confounded.",
        "ruling_bluf": "Excluded as a non-causal selectivity paralog: mild knockdown mRNA shift produces zero Ribo-seq (adj. p=0.96) or C9-FTD cortical DIA change (p=0.56-0.76), and bulk RNA is confounded by 36.2% GC and chr1q21 paralogs.",
    },
    "STX5": {
        "gnomad_kpi": "LOEUF 0.538 · pLI 0.913 (v4.1.1)",
        "depmap_kpi": "Chronos -1.13 · lethal STX5-CDG",
        "pocket_kpi": "AF-Q13190 coiled-coil · 0 ligands",
        "ruling_1line": "Pan-essential cis-SNARE; zero ALS genetics or TDP-43 splicing signal.",
        "ruling_bluf": "Excluded as a pan-essential cis-Golgi SNARE counter-screen: carries zero ALS genetics, zero TDP-43 splicing or proteomics signal (C9-FTD DIA p=0.47-0.71), and lethal human STX5-CDG liability.",
    },
    "GOSR1": {
        "gnomad_kpi": "LOEUF 0.851 (v4.1.1) · human PME",
        "depmap_kpi": "Chronos -0.14 (non-essential)",
        "pocket_kpi": "AF-O95249 helical · 0 ligands",
        "ruling_1line": "Annotated in-frame 6-bp splice shift; null RNA, Ribo-seq, and CSF.",
        "ruling_bluf": "Excluded as an annotated in-frame non-cryptic isoform counter-screen: shows completely null Brown RNA-seq (p=0.73), Ribo-seq (adj. p=0.88), Trautwig CSF (p=0.36), and C9-FTD cortical DIA (p=0.11-0.30).",
    },
    "NSF": {
        "gnomad_kpi": "LOEUF 0.435 · pLI 0.999 (v4.1.1)",
        "depmap_kpi": "Chronos -2.44 · dominant DEE96",
        "pocket_kpi": "AF-P46459 AAA+ · no selective agonist",
        "ruling_1line": "Catastrophic pan-essentiality (Chronos -2.44); null CSF and cortical MS.",
        "ruling_bluf": "Excluded on extreme pan-essentiality (99.7% DepMap lines <-1.0) and dominant DEE96 epilepsy liability, paired with null human sALS CSF (DIA p=0.84) and C9-FTD cortical DIA proteomics (adj. p=0.32-0.40).",
    },
    "GDI2": {
        "gnomad_kpi": "LOEUF 0.580 · pLI 0.350 (v4.1.1)",
        "depmap_kpi": "Chronos -0.09 · IMPC subviable",
        "pocket_kpi": "AF-P50395 · promiscuous off-targets",
        "ruling_1line": "Null sALS CSF DIA/TMT and synaptosomes; zero ALS genetics.",
        "ruling_bluf": "Excluded as a null CSF protein counter-screen: Trautwig sALS CSF DIA (p=0.50) and TMT (p=0.21) plus C9-FTD synaptosome DIA (p=0.82) are completely null, with zero ALS genetics or TDP-43 splicing shifts.",
    },
    "CHIT1": {
        "gnomad_kpi": "LOEUF 1.152 (v4.1.1) · rs3831317 AF 0.22",
        "depmap_kpi": "~9% clinic nulls (unchanged ALS)",
        "pocket_kpi": "Tchem (OATD-01 Ph2 · 0 ALS trials)",
        "ruling_1line": "Strong symptomatic CSF marker; human nulls refute inhibition.",
        "ruling_bluf": "Reclassified as a symptomatic CSF staging biomarker (DIA +2.01, q=3.2e-9) requiring mandatory rs3831317 genotyping. Homozygous null carriers lack CSF CHIT1 without altered ALS progression (PMID:33576252), refuting chitinase inhibition.",
    },
    "GPNMB": {
        "gnomad_kpi": "LOEUF 1.509 (v4.1.1) · PD 7p15 L2G",
        "depmap_kpi": "Neuroprotective in SOD1/TDP-43",
        "pocket_kpi": "Oncology ADC only · PIKfyve PD marker",
        "ruling_1line": "Reactive lysosomal marker; neuroprotective role bars inhibition.",
        "ruling_bluf": "Reclassified as a reactive lysosomal and PIKfyve target-engagement biomarker (Visium +2.60, CSF DIA +0.40). Endogenous GPNMB protects SOD1 and TDP-43 motor neurons (PMID:22891158), ruling out therapeutic inhibition.",
    },
    "CHI3L1": {
        "gnomad_kpi": "LOEUF 0.999 (v4.1.1) · pLI 0.0",
        "depmap_kpi": "Chil1-/- mice viable",
        "pocket_kpi": "Inactive pseudochitinase · 0 drugs",
        "ruling_1line": "Symptomatic CSF astrogliosis marker; catalytically inactive.",
        "ruling_bluf": "Reclassified as a symptomatic CSF reactive astrogliosis biomarker (DIA +0.65, q=8.0e-4; flat in asymptomatic carriers). Catalytically inactive pseudochitinase whose bulk cord RNA collapses after glial adjustment (p=0.75).",
    },
    "CHI3L2": {
        "gnomad_kpi": "LOEUF 1.266 (v4.1.1) · pLI 0.0",
        "depmap_kpi": "No standard mouse ortholog",
        "pocket_kpi": "Inactive pseudochitinase · 0 ligands",
        "ruling_1line": "Symptomatic CSF marker; catalytically inactive, lacks mouse ortholog.",
        "ruling_bluf": "Reclassified as a symptomatic CSF biomarker (DIA +0.88, q=2.3e-9; flat in asymptomatic carriers). Catalytically inactive pseudochitinase lacking a standard mouse ortholog whose cord bulk RNA attenuates after glial adjustment (p=0.18).",
    },
    "C1QA": {
        "gnomad_kpi": "LOEUF 1.125 · pLI 0.271 (v4.1.1)",
        "depmap_kpi": "Biallelic SLE/sepsis · C-bouton risk",
        "pocket_kpi": "PDB 1PK6 head vs AF CLR stalk",
        "ruling_1line": "Focal Visium rise; needs half-life-extended IT Fab or microglial ASO.",
        "ruling_bluf": "Retained for focal spinal Visium enrichment (+0.97, FDR=7.4e-6) and C3-independent neuronal RNP uptake (PMID:38942014). Reject chronic IV IgG (SLE/sepsis) and unmodified IT Fab; advance half-life-extended ECM-anchored IT Fab or microglial ASO gated on C-bouton safety.",
    },
    "C1QB": {
        "gnomad_kpi": "LOEUF 1.359 · pLI 0.284 (v4.1.1)",
        "depmap_kpi": "Biallelic early-onset SLE/sepsis",
        "pocket_kpi": "PDB 1PK6 head · AF stalk aa 28-114",
        "ruling_1line": "Narrowly passes CSF DIA FDR (+0.17) + spinal Visium (+1.30).",
        "ruling_bluf": "Narrowly passes CSF DIA FDR (+0.172, q=0.036) alongside focal spinal Visium enrichment (+1.30, FDR=1.2e-5). Shares EALS-018.1's intrathecal HLE Fab versus microglial ASO strategy and C-bouton safety gate.",
    },
    "C1QC": {
        "gnomad_kpi": "LOEUF 1.553 · pLI 0.058 (v4.1.1)",
        "depmap_kpi": "Human C1QC deficiency causes SLE",
        "pocket_kpi": "PDB 1PK6 head · AF stalk aa 29-112",
        "ruling_1line": "Obligatory C1q chain (Visium +1.20); CSF DIA and C9-Asym null.",
        "ruling_bluf": "Retained strictly as an obligatory C1q heterotrimer subunit (spinal Visium +1.20, FDR=7.6e-9): sALS CSF DIA is null (p=0.28) and the prior C9-asymptomatic claim fails BH-FDR (q=0.26). Shares EALS-018.1's intrathecal delivery and C-bouton gates.",
    },
    "C4B": {
        "gnomad_kpi": "RCCX CNV artifact (2-3% Q0 null)",
        "depmap_kpi": "Healthy homozygotes refute LOEUF",
        "pocket_kpi": "0 selective inhibitors · CNV noise",
        "ruling_1line": "Excluded: RCCX multi-copy mapping artifact and null CSF/Visium.",
        "ruling_bluf": "Excluded as a confounded RCCX multi-copy locus: 2-3% of healthy Europeans carry homozygous C4B*Q0 deficiency, Trautwig CSF DIA (q=0.34) and TMT (p=0.27) are null, cord RNA collapses after glial adjustment, and Visium is undetected.",
    },
    "CHMP7": {
        "gnomad_kpi": "LOEUF 0.430 · pLI 1.000 (v4.1.1)",
        "depmap_kpi": "Chronos -0.66 · i3N -3.56 to -4.29",
        "pocket_kpi": "SUN1-CHMP7 import blocker (0 trials)",
        "ruling_1line": "Primary subunit: favor SUN1 nuclear-import block over pan-KD ASO.",
        "ruling_bluf": "Primary EALS-014 subunit: nuclear retention drives pore injury despite flat total abundance. Because post-mitotic human i3Neuron CRISPRi knockdown impairs survival (-3.56 to -4.29; PMID:34031600), selective SUN1-CHMP7 import blockade is prioritized over pan-knockdown ASOs.",
    },
    "CHMP2B": {
        "gnomad_kpi": "LOEUF 1.054 (v4.1.1) · ALS17/FTD3 GoF",
        "depmap_kpi": "Chronos +0.03 · neuron autophagy req.",
        "pocket_kpi": "3'-UTR tool only (sparing c.532-1G)",
        "ruling_1line": "Secondary subunit: high neuronal repair/autophagy KD liability.",
        "ruling_bluf": "Secondary comparator with CHMP7 retained as sole primary target: although partial knockdown lowers nuclear CHMP7 in vitro (PMID:39709457), post-mitotic neurons require wild-type CHMP2B for autophagy and ANXA11 membrane repair (PMID:42349418).",
    },
}


def project_subnode_v3(s: dict[str, str], clean_ui_fn) -> dict[str, str]:
    gene = s["gene_symbol"]
    gnomad = SCORE_100_RE.sub("", clean_ui_fn(s["gnomad_essentiality_check"])).strip()
    if gnomad and not gnomad.endswith("."):
        gnomad += "."
    # Project canonical live gnomAD v4.1.1 MANE Select values onto active UI surface (frozen subnode_dissection.csv stays zero-diff)
    _SUBNODE_GNOMAD_V411_FIXES = (
        ("gnomAD v4.1 MANE ENST00000458591 LOEUF=0.809, pLI=0.232 (7/16.2 LoF; Open Targets / gnomAD v4.1.1 LOEUF=0.472, pLI=0.996)", "gnomAD v4.1.1 MANE ENST00000458591 LOEUF=0.472, pLI=0.996 (37/103.2 LoF)"),
        ("gnomAD v4.1 MANE ENST00000458591 LOEUF=0.809, pLI=0.232 (7/16.2 LoF; Open Targets v2.1.1 LOEUF=0.472, pLI=0.996)", "gnomAD v4.1.1 MANE ENST00000458591 LOEUF=0.472, pLI=0.996 (37/103.2 LoF)"),
        ("gnomAD v4.1 MANE ENST00000206595 LOEUF=0.600, pLI=0.888 (2/10.5 LoF; Open Targets / gnomAD v4.1.1 LOEUF=0.500, pLI=0.939)", "gnomAD v4.1.1 MANE ENST00000206595 LOEUF=0.500, pLI=0.939 (35/92.8 LoF)"),
        ("gnomAD v4.1 MANE ENST00000206595 LOEUF=0.600, pLI=0.888 (2/10.5 LoF; Open Targets v2.1.1 LOEUF=0.500, pLI=0.939)", "gnomAD v4.1.1 MANE ENST00000206595 LOEUF=0.500, pLI=0.939 (35/92.8 LoF)"),
        ("gnomAD v4.1 MANE ENST00000578049 LOEUF=1.829, pLI=0.047 (Open Targets / gnomAD v4.1.1 LOEUF=0.541, pLI=0.939)", "gnomAD v4.1.1 MANE ENST00000578049 LOEUF=0.541, pLI=0.939 (10/31.4 LoF)"),
        ("gnomAD v4.1 MANE ENST00000578049 LOEUF=1.829, pLI=0.047 (Open Targets v2.1.1 LOEUF=0.541, pLI=0.939)", "gnomAD v4.1.1 MANE ENST00000578049 LOEUF=0.541, pLI=0.939 (10/31.4 LoF)"),
        ("gnomAD v4.1 MANE ENST00000294179 LOEUF=0.549, pLI=0.869 (Open Targets / gnomAD v4.1.1 LOEUF=0.538, pLI=0.913)", "gnomAD v4.1.1 MANE ENST00000294179 LOEUF=0.538, pLI=0.913 (15/42.9 LoF)"),
        ("gnomAD v4.1 MANE ENST00000294179 LOEUF=0.549, pLI=0.869 (Open Targets v2.1.1 LOEUF=0.538, pLI=0.913)", "gnomAD v4.1.1 MANE ENST00000294179 LOEUF=0.538, pLI=0.913 (15/42.9 LoF)"),
        ("gnomAD v4.1 MANE ENST00000451249 LOEUF=1.753, pLI=0.244 (Open Targets / gnomAD v4.1.1 LOEUF=0.851, pLI=0.0002)", "gnomAD v4.1.1 MANE ENST00000451249 LOEUF=0.851, pLI=0.0002"),
        ("gnomAD v4.1 MANE ENST00000451249 LOEUF=1.753, pLI=0.244 (Open Targets v2.1.1 LOEUF=0.851, pLI=0.0002)", "gnomAD v4.1.1 MANE ENST00000451249 LOEUF=0.851, pLI=0.0002"),
        ("gnomAD v4.1 MANE ENST00000380191 LOEUF=0.774, pLI=0.481 (Open Targets / gnomAD v4.1.1 LOEUF=0.580, pLI=0.350)", "gnomAD v4.1.1 MANE ENST00000380191 LOEUF=0.580, pLI=0.350 (22/54.2 LoF)"),
        ("gnomAD v4.1 MANE ENST00000380191 LOEUF=0.774, pLI=0.481 (Open Targets v2.1.1 LOEUF=0.580, pLI=0.350)", "gnomAD v4.1.1 MANE ENST00000380191 LOEUF=0.580, pLI=0.350 (22/54.2 LoF)"),
        ("gnomAD v4.1 MANE ENST00000397677.6 LOEUF=0.496, pLI=0.984 (13/41.6 LoF; Open Targets / gnomAD v4.1.1 LOEUF=0.430, pLI=1.000)", "gnomAD v4.1.1 MANE ENST00000397677.6 LOEUF=0.430, pLI=1.000 (15/53.7 LoF)"),
        ("gnomAD v4.1 MANE ENST00000397677.6 LOEUF=0.496, pLI=0.984 (13/41.6 LoF; Open Targets v2.1.1 LOEUF=0.430, pLI=1.000)", "gnomAD v4.1.1 MANE ENST00000397677.6 LOEUF=0.430, pLI=1.000 (15/53.7 LoF)"),
        ("gnomAD v4.1 MANE ENST00000263780.9 LOEUF=1.503 (10/11.2 LoF; Open Targets 1.054)", "gnomAD v4.1.1 MANE ENST00000263780.9 LOEUF=1.054 (22/29.8 LoF)"),
        ("gnomAD v4.1 MANE ENST00000263780.9 LOEUF=1.503", "gnomAD v4.1.1 MANE ENST00000263780.9 LOEUF=1.054 (22/29.8 LoF)"),
        ("gnomAD v4.1 MANE ENST00000435363 LOEUF=0.413, pLI=0.998 (Open Targets LOEUF=0.257)", "gnomAD v4.1.1 MANE ENST00000435363 LOEUF=0.257, pLI=1.000 (6/46.2 LoF)"),
        ("gnomAD v4.1 MANE ENST00000374642 LOEUF=0.997, pLI=0.060 (Open Targets / gnomAD v4.1.1 LOEUF=1.125, pLI=0.271)", "gnomAD v4.1.1 MANE ENST00000374642 LOEUF=1.125, pLI=0.271"),
        ("gnomAD v4.1 MANE ENST00000374642 LOEUF=0.997, pLI=0.060 (Open Targets v2.1.1 LOEUF=1.125, pLI=0.271)", "gnomAD v4.1.1 MANE ENST00000374642 LOEUF=1.125, pLI=0.271"),
        ("gnomAD v4.1 MANE ENST00000509305 LOEUF=1.001, pLI=0.249 (Open Targets / gnomAD v4.1.1 LOEUF=1.359, pLI=0.284)", "gnomAD v4.1.1 MANE ENST00000509305 LOEUF=1.359, pLI=0.284"),
        ("gnomAD v4.1 MANE ENST00000509305 LOEUF=1.001, pLI=0.249 (Open Targets v2.1.1 LOEUF=1.359, pLI=0.284)", "gnomAD v4.1.1 MANE ENST00000509305 LOEUF=1.359, pLI=0.284"),
        ("gnomAD v4.1 MANE ENST00000374640 LOEUF=1.643, pLI=0.018 (Open Targets / gnomAD v4.1.1 LOEUF=1.553, pLI=0.058)", "gnomAD v4.1.1 MANE ENST00000374640 LOEUF=1.553, pLI=0.058"),
        ("gnomAD v4.1 MANE ENST00000374640 LOEUF=1.643, pLI=0.018 (Open Targets v2.1.1 LOEUF=1.553, pLI=0.058)", "gnomAD v4.1.1 MANE ENST00000374640 LOEUF=1.553, pLI=0.058"),
        ("gnomAD v4.1 MANE ENST00000223369.9 LOEUF=0.636, pLI=0.462 (12/30.6 LoF;", "gnomAD v4.1.1 MANE ENST00000223369.3 LOEUF=0.663, pLI=0.324 (12/29.3 LoF;"),
        ("gnomAD v4.1 MANE ENST00000258733 o/e=1.187 (52/43.8 LoF), LOEUF=1.496, pLI=6.06e-21", "gnomAD v4.1.1 MANE ENST00000258733.9 o/e=1.239 (71/57.3 LoF), LOEUF=1.509, pLI=0.000"),
        ("gnomAD v4.1 MANE ENST00000369748 o/e=0.954 (38/39.8 LoF), LOEUF=1.250, pLI=5.57e-13", "gnomAD v4.1.1 MANE ENST00000369748.9 o/e=0.993 (47/47.3 LoF), LOEUF=1.266, pLI=0.000"),
    )
    for old_g, new_g in _SUBNODE_GNOMAD_V411_FIXES:
        gnomad = gnomad.replace(old_g, new_g)
    gnomad = gnomad.replace(" \u2014 ", "; ").replace("\u2014", "; ")
    drug = clean_ui_fn(s["druggability_check"]).strip()
    for raw_p, nice_p in PREFIX_REPLACEMENTS:
        gnomad = gnomad.replace(raw_p, nice_p)
        drug = drug.replace(raw_p, nice_p)

    vclean = re.sub(r";\s*mislabeled alt-3'ss in [^)]+", "", clean_ui_fn(s["subnode_verdict"])).strip()
    if ":" in vclean:
        vhead, vrest = vclean.split(":", 1)
        vcode = vhead.strip()
        vlbl = VERDICT_LABELS[vcode]
        vbody = INLINE_100_RE.sub("", vrest.strip())
    else:
        vcode = vclean
        vlbl = VERDICT_LABELS[vcode]
        vbody = COLONLESS_VERDICT_PROSE[vcode]

    if gene == "C1QB":
        drug = (
            "Shares the EALS-018.1 (C1QA) CNS C1q delivery and exposure strategy: avoid chronic systemic IV IgG/TfR-IgG "
            "(serum C1q sink) and unmodified q4w intrathecal Fab washout; advance half-life-extended extracellular-matrix-anchored "
            "intrathecal anti-globular-C1q Fab/nanobody (head-only, PDB 1PK6, 1.85 \u00c5) or intrathecal microglial C1QA/C1QB "
            "2'-O-MOE ASO or divalent siRNA (head + collagen-like stalk, AF-P02746-F1 mature stalk aa 28-114)."
        )
    elif gene == "C1QC":
        drug = (
            "Shares the EALS-018.1 (C1QA) CNS C1q delivery and exposure strategy: avoid chronic systemic IV IgG/TfR-IgG "
            "(serum C1q sink) and unmodified q4w intrathecal Fab washout; advance half-life-extended extracellular-matrix-anchored "
            "intrathecal anti-globular-C1q Fab/nanobody (head-only, PDB 1PK6, 1.85 \u00c5) or intrathecal microglial C1q subunit "
            "ASO or divalent siRNA (head + collagen-like stalk, AF-P02747-F1 mature stalk aa 29-112)."
        )

    if gene in {"C1QB", "C1QC"}:
        vbody = re.sub(
            r"MERIDIAN \(C3 SC pegcetacoplan ~43\.5 kDa, <0\.1% BBB entry\) did not falsify CNS C1q due to \(a\) peripheral/BBB barrier vs anterior horn and \(b\) C3-independent neuronal C1q RNP/polysome LLPS biology \(Scott-Hewitt et al\., Cell 2024, 10\.1016/j\.cell\.2024\.05\.058 \+ LRP1/CALR\); gated on Lobsiger et al\. \(PNAS 2013, PMID:24170856\) C-bouton safety\.",
            "Shares the EALS-018.1 (C1QA) MERIDIAN blood-brain-barrier exclusion, C3-independent neuronal C1q ribonucleoprotein phase-separation biology (Scott-Hewitt et al. 2024), and Lobsiger 2013 C-bouton safety gates.",
            vbody,
        )
    vbody = (
        vbody.replace("Spillman MOESM1/MOESM3 cortex/synaptosome DIA protein", "Spillman 2026 C9-FTD cortical/synaptosome DIA proteomics")
        .replace("Spillman MOESM1 cortex DIA protein", "Spillman 2026 C9-FTD cortical DIA proteomics")
        .replace("Spillman MOESM1/MOESM3", "Spillman 2026 C9-FTD cortical/synaptosome DIA proteomics")
        .replace("Spillman MOESM1 DIA proteomics", "Spillman 2026 C9-FTD cortical DIA proteomics")
        .replace("Spillman MOESM1", "Spillman 2026 C9-FTD cortical DIA proteomics")
        .replace("DIA proteomics DIA proteomics", "DIA proteomics")
        .replace("cortical DIA proteomics cortex/synaptosome DIA protein", "cortical/synaptosome DIA proteomics")
        .replace("MOESM2 RNA-seq", "matched RNA-seq")
        .replace("1111 purity", "4-SNP risk-haplotype purity")
        .replace("xAnc", "cross-ancestry")
        .replace("x-anc", "cross-ancestry")
    )

    v4 = SUBNODE_V4_SUMMARY[gene]
    out = {
        "id": legacy_to_accession(s["subnode_id"]),
        "par": legacy_to_accession(s["parent_carbon_id"]),
        "gene": gene,
        "role": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(s["molecular_role"]))),
        "tdl": SUBNODE_TDL.get(gene, "Tbio"),
        "tsa": SUBNODE_TSA[gene],
        "gnomad": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(gnomad))),
        "drug": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(drug))),
        "vraw": vcode,
        "vlbl": vlbl,
        "vbody": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(vbody))),
        "gnomad_kpi": v4["gnomad_kpi"],
        "depmap_kpi": v4["depmap_kpi"],
        "pocket_kpi": v4["pocket_kpi"],
        "ruling_1line": polish_evergreen_prose(v4["ruling_1line"]),
        "ruling_bluf": polish_evergreen_prose(v4["ruling_bluf"]),
    }
    assert "/100" not in (out["gnomad"] + out["drug"] + out["vbody"] + out["ruling_bluf"]), f"Residual /100 score in {s['subnode_id']}"
    return out
