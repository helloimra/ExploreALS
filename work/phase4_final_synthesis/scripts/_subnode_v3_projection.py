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
    "KEEP_EXPLORATORY_UNPROVEN (C9-ASYM CLAIM REFUTED)": "Keep · Exploratory (C9orf72-Asymmetry Refuted)",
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


def project_subnode_v3(s: dict[str, str], clean_ui_fn) -> dict[str, str]:
    gene = s["gene_symbol"]
    gnomad = SCORE_100_RE.sub("", clean_ui_fn(s["gnomad_essentiality_check"])).strip()
    if gnomad and not gnomad.endswith("."):
        gnomad += "."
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
    }
    assert "/100" not in (out["gnomad"] + out["drug"] + out["vbody"]), f"Residual /100 score in {s['subnode_id']}"
    return out
