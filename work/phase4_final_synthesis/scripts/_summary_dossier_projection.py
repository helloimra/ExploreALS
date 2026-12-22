"""Compile publication-grade Summary-of-Findings (SoF) prose for all ExploreALS hypotheses from canonical registries."""
from __future__ import annotations

import re

from _candidate_contrasts_b import build_edges_and_lenses
from _candidate_hypotheses import CANDIDATE_HYPOTHESES
from _dossier_card_splits_b import structure_dossier_card
from _public_taxonomy import polish_evergreen_prose, sanitize_public_prose
from _triage_v2_specs_a import TRIAGE_V2_SPECS_A
from _triage_v2_specs_b import TRIAGE_V2_SPECS_B
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

TRIAGE_V2_SPECS: dict[str, dict] = {**TRIAGE_V2_SPECS_A, **TRIAGE_V2_SPECS_B}


def _polish_triage_v2(tv: dict) -> dict:
    return {
        "status": str(tv["status"]),
        "tone": str(tv["tone"]),
        "hyp_short": polish_evergreen_prose(str(tv["hyp_short"])),
        "bluf": polish_evergreen_prose(str(tv["bluf"])),
        "kpis": [[str(k), str(v)] for k, v in tv["kpis"]],
        "proves_bullets": [[str(h), polish_evergreen_prose(str(b))] for h, b in tv["proves_bullets"]],
        "disproves_bullets": [[str(h), polish_evergreen_prose(str(b))] for h, b in tv["disproves_bullets"]],
        "next_short": polish_evergreen_prose(str(tv.get("next_short", ""))),
    }


def _collect_strings(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        res: list[str] = []
        for v in obj.values():
            res.extend(_collect_strings(v))
        return res
    if isinstance(obj, (list, tuple)):
        res = []
        for v in obj:
            res.extend(_collect_strings(v))
        return res
    return []

CAUSAL_MAP: dict[str, str] = {
    "AMBIGUOUS_ISOFORM_DEPENDENT": "Opposing Isoform Functions (Secreted Decoy sST2 vs. Membrane ST2L)",
    "AMBIGUOUS_MICROGLIAL_VS_OFFTARGET_IN_VITRO": "Ambiguous Glial vs. Off-Target In Vitro Signal",
    "AMBIGUOUS_PROAPOPTOTIC_DENDRITIC_VS_TROPHIC_NUCLEAR_GAIN": "Opposing Dendritic (Pro-Apoptotic) vs. Nuclear (Trophic) Roles",
    "AMBIGUOUS_SYNAPTIC_ATP_LOSS_VS_PPP_REDOX_SHUNT": "Dual Synaptic Glycolysis vs. PPP Redox Trade-Off",
    "BIOMARKER_GATED_TREG_MODULATION_UNPROVEN_PHASE3": "Biomarker-Gated Treg Immunomodulation",
    "BIOMARKER_SOMATODENDRITIC_ATTRITION": "Reactive Somatodendritic Attrition Biomarker",
    "BIPHASIC_STAGE_DEPENDENT": "Biphasic Disease-Stage Dependent",
    "CAUSAL_AXONAL_MAINTENANCE_LOSS": "Causal Axonal Maintenance Loss",
    "CAUSAL_EXCITABILITY_MODULATOR_PARTIAL_ENGAGEMENT": "Intrinsic Motor Excitability Modulator",
    "CAUSAL_GENETIC_AND_MECHANISTIC_DRIVER": "Genetically Supported Causal Driver",
    "OPPOSITE_SIGN_MN_EQTL_GWAS_OVERLAP_VS_MICROGLIAL_COLOCALIZATION": "Opposite-Direction MN eQTL–GWAS Overlap vs. Microglial Colocalization (Treatment Direction Open)",
    "CAUSAL_RARE_CODING_SNARE_PRENYL_SWITCH_DEFECT": "Rare-Coding Longin R-SNARE Prenyl-Switch Defect",
    "AMBIGUOUS_SYNAPTIC_OPSONIN_VS_PROTECTIVE_CBOUTON_HOMEOSTASIS": "Synaptic C1q Opsonin vs. Protective C-Bouton Balance",
    "CAUSAL_LOSS_OF_FUNCTION": "Causal TDP-43 Loss-of-Function Effector",
    "CAUSAL_NEURONAL_SYNAPTIC_LOSS_WITH_PSTAT3_DUALITY": "Causal Synaptic Loss (Dual Nuclear pSTAT3 Role)",
    "CAUSAL_RNA_PROCESSING_LOSS": "Causal Neuronal Splicing-Factor Loss",
    "CAUSAL_SYNAPTIC_LOSS_CORTICAL_SELECTIVE": "Cortical-Weighted Postsynaptic Scaffold Loss",
    "CAUSAL_SYNAPTIC_LOSS_OF_FUNCTION": "Causal Synaptic Isoform Loss of Function",
    "CAUSAL_TRAFFICKING_LOSS_OF_FUNCTION": "Causal ER-to-Golgi Trafficking Loss",
    "CAUSAL_WALLERIAN_AXON_EXECUTIONER": "Causal Wallerian Axonolysis Executioner",
    "COUNTERPRODUCTIVE_TARGET_SELECTIVITY": "Counterproductive Isoform / Receptor Selectivity",
    "DELETERIOUS_SYNAPTIC_SUPPRESSION": "Deleterious Synaptic Transmission Suppression",
    "DELETERIOUS_HIGH_DOSE_PERAMPANEL_SIGNAL": "High-Dose 8 mg/d Perampanel Functional Worsening Signal",
    "DOWNSTREAM_CAUSAL_EFFECTOR_OF_AXONOPATHY": "Downstream Causal Effector of Axonopathy",
    "DOWNSTREAM_EXCITABILITY_CLINICALLY_FUTILE": "Tested Oral Lamotrigine Regimens Null in Human ALS Trials",
    "DOWNSTREAM_EXCITOTOXIC_HYPOTHESIS_REFUTED_IN_HUMANS": "Tested Oral Memantine Regimens Null in Human ALS RCTs",
    "DOWNSTREAM_REDOX_CLINICALLY_FUTILE": "Downstream Redox Buffering (Clinically Futile)",
    "DUAL_NEURONAL_TDP43_JAK2_APA_AND_SUBTYPE_GLIAL_INFLAMMATION": "Dual Neuronal JAK2 APA vs. Glial TYK2/JAK1 Selectivity Trade-Off",
    "EARLY_WINDOW_HOMOCYSTEINE_METHYLATION_RESCUE": "Early-Window (<=12m Trial) Methylation SOC Benchmark (Japan MHLW)",
    "ENDOLYSOSOMAL_POLYGP_CLEARANCE_VS_CONTINUOUS_VACUOLATION_TOXICITY": "Endolysosomal Clearance vs. Continuous Vacuolation Toxicity",
    "HYPOTHESIS_REFUTED_IN_HUMANS": "Refuted in Powered Human ALS RCTs",
    "IATROGENIC_ANTAGONISM_OF_ESSENTIAL_SNARE_PRENYLATION": "Predicted Antagonism of Essential SNARE Prenylation",
    "AMBIGUOUS_EXTRACELLULAR_BUFFERING_VS_GSH_RESTORATION": "Extracellular Media Thiol Buffering vs. High-Dose CNS GSH Rescue",
    "UNPROVEN_DEOXYSPL_CLEARANCE_WITH_MONOGENIC_SPT_CONTRAINDICATION": "Unproven 1-Deoxysphingolipid Hypothesis (Monogenic SPTLC1/2 Contraindicated)",
    "UNPROVEN_SERINE_HYPOTHESIS_WITH_SPT_VARIANT_SAFEGUARD": "Unproven 1-Deoxysphingolipid Hypothesis (SPTLC1/2 Variant Safeguard Proposed)",
    "IN_VITRO_REDOX_BUFFERING_ARTIFACT": "Extracellular Media Thiol-Buffering Artifact",
    "IN_VITRO_BASAL_MEDIA_NOISE_AND_SPT_WRONG_SIGN": "In Vitro Basal Media Noise & Opposing SPTLC1/2 Gain-of-Function Genetics",
    "SPLIT_BY_SUBNODE": "Sub-Node Split (C3/C4B Excluded · CNS C1q Exploratory)",
    "METABOLIC_HYPOTHESIS_MEDIA_CONFOUNDED_UNPROVEN": "Media-Confounded Serine Metabolic Hypothesis",
    "MICROMOLAR_CAD_PHOSPHOLIPIDOSIS_ARTIFACT": "Micromolar Cationic-Amphiphilic Phospholipidosis Artifact",
    "UNTESTED_MICROMOLAR_CAD_PHOSPHOLIPIDOSIS_HYPOTHESIS": "Untested Micromolar Cationic-Amphiphilic Phospholipidosis Hypothesis",
    "NON_CAUSAL_PLEIOTROPIC_MISMATCH": "Non-Causal Pleiotropic Target Mismatch",
    "NON_CAUSAL_RODENT_PROMOTER_ARTIFACT": "Unvalidated In Vivo EAAT2 Induction & Heterogeneous Regional SLC1A2 Deficit",
    "OFF_TARGET_HIGH_CONC_SCREEN_HIT": "High-Concentration Off-Target Screen Hit",
    "OFF_TARGET_MONOAMINERGIC_SEDATION_WITH_CLASS_ISR_FAILURE": "Off-Target 5-HT2A / α1-Adrenergic Sedation & Negative eIF2B Activator Outcomes",
    "PERIPHERAL_LYMPHOID_IMPDH_BLOCKER": "Peripheral Lymphoid IMPDH Immunosuppressant",
    "POTENTIAL_CAUSAL_PROTEOSTASIS_LOSS": "Mendelian-Supported Neuronal Chaperone Loss",
    "REACTIVE_ASTROGLIAL_COMPOSITION_SHIFT": "Reactive Astroglial Cell-Fraction Shift",
    "REACTIVE_BIOMARKER_AND_COMPENSATORY_PROTECTIVE": "Compensatory Glial Clearance & Fluid Staging Biomarker",
    "REACTIVE_DAMAGE_RELEASE_PAN_ESSENTIAL": "Pan-Essential Cytoskeletal Release Biomarker",
    "REACTIVE_MICROGLIAL_PROLIFERATION_MARKER": "Reactive Microglial Proliferation Marker",
    "REFUTED_PPP1R15A_BINDING_UM_POLYPHARMACOLOGY_UNREACHABLE_IN_HUMANS": "Refuted PPP1R15A Binding & Unreachable CNS Exposure",
    "DISPUTED_PPP1R15A_TARGET_WITH_SEVERE_PK_AND_SAFETY_LIMITATIONS": "Disputed PPP1R15A Binding & Severe Human PK / Safety Limits",
    "SOD1_COPPER_CHAPERONE_ORIGIN_UNPROVEN_IN_HUMAN_TDP43": "SOD1 Copper-Chaperone Origin (Unproven in Sporadic TDP-43 ALS)",
    "SOD1_MOUSE_PHENOCOPY_FAILED_HUMAN_TDP43": "SOD1-Mouse Phenocopy (Unproven in Human Sporadic ALS)",
    "SOMATIC_DOWNSTREAM_TDP43_MEDIATOR_OF_HYPEREXCITABILITY": "Causal TDP-43 Exon-5 Kv7.2 Hyperexcitability Driver",
    "SUBTYPE_SPECIFIC_CORTICAL_RETROTRANSPOSON_DRIVER": "Cortical ALS-TE Retrotransposon Subgroup Driver",
    "TECHNICAL_DISCORDANT_ARTIFACT": "Discordant Postmortem Technical Artifact",
    "TECHNICAL_GC_ARTIFACT": "GC-Sensitive & Cross-Cohort Non-Replicating (snRNA/Proteomics Null or Opposite)",
    "TDP43_APA_IN_VITRO_VS_LIKELY_COMPENSATORY_GLIAL_IRON_BUFFERING_IN_POSTMORTEM_TISSUE": "In Vitro APA Shift vs. Compensatory Glial Iron Homeostasis",
    "UNRESOLVED_PROXIMAL_SPHEROID_TRAPPING_VS_DOCKING": "Unresolved Axonal Mitochondrial Trapping vs. Protective Docking",
    "UNSTRATIFIED_RETROELEMENT_FUTILITY_AND_CSF_PK_GAP": "Unstratified Triumeq Clinical Futility & Dolutegravir HIV-CSF PK Gap",
    "UPSTREAM_COMPARTMENTAL_CASCADE_FOR_CHMP7_SECONDARY_SUBUNIT_FOR_CHMP2B": "Nuclear-Pore Surveillance Cascade (CHMP7 & CHMP2B Subunits)",
    "UPSTREAM_INTRINSIC_EXCITABILITY_MODULATOR": "Intrinsic Kv7.2/7.3 Excitability PD Reference",
    "UPSTREAM_CYTOSOLIC_DNA_SENSOR_VS_REACTIVE_CORD_MICROGLIOSIS": "Upstream Cytosolic DNA Sensor vs. Reactive Cord Microgliosis",
    "TDP43_INTRON15_RETENTION_DE_NOVO_NAD_DEPLETION_VS_SALVAGE_REDUNDANCY": "TDP-43 Intron-15 NAD+ Depletion vs. Salvage Redundancy",
    "TDP43_CONSTRAINED_SYNAPTIC_WRC_DEPLETION_VS_CYFIP1_PARALOG_BUFFERING": "TDP-43 Synaptic WAVE-Complex Depletion vs. CYFIP1 Buffering",
    "MENDELIAN_LOF_CHAPERONE_RELAY_DEFICIT_SPORADIC_AUGMENTATION_UNPROVEN": "Mendelian LoF Chaperone-Relay Deficit (Sporadic Rescue Unproven)",
    "MENDELIAN_GWAS_AND_URV_PLOF_CILIARY_DDR_DEFICIT_STOICHIOMETRY_OPEN": "Replicated GWAS/pLoF Ciliary and DNA-Damage-Repair Deficit (p.V58L Stoichiometry Open)",
    "MENDELIAN_LOF_AND_DUAL_BRAIN_PQTL_DEPLETION_VS_GLIAL_INFLAMMATORY_INDUCIBILITY": "Mendelian LoF & Dual Brain pQTL Depletion vs. Glial Inflammatory Inducibility",
    "UNCROWDED_BK_EXCITABILITY_AND_TDP43_ALE_VS_PHYSIOLOGICAL_BASELINE_AND_GOF_CEILING": "BK Excitability & TDP-43 Exon-1 ALE vs. Physiological Baseline & GoF Ceiling",
    "TDP43_INFRAME_CRYPTIC_EXON_PROTEIN_COLLAPSE_VS_ACTL6A_SWAP_AND_FTO_PREEMPTION": "TDP-43 69-nt Cryptic Protein Collapse vs. ACTL6A Swap & ASO FTO Preemption",
    "TDP43_NMD_INSRA_TROPHIC_LOSS_VS_LUMBAR_CONTROL_BACKGROUND_AND_IGF1R_BUFFER": "TDP-43 112-nt INSR-A NMD Loss vs. Lumbar Control Background & IGF1R Buffer",
    "CHR4P16_3_BRAIN_PWAS_AND_TDP43_SKIP_VS_DGKQ_COLOC_AND_LYPAP_WINDOW": "Sub-GWS Brain PWAS & Cellular Skip vs. FinnGen/GAK-IDUA & Alkalinization Risk",
}

INLINE_SWAPS = (
    ("(PASS_CLEAN_GE2MM)", "(Pass: >=2 mismatches)"),
    ("(CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED)", "(Caution: non-constrained 1-mm/wobble or <=25-bp 2-mm)"),
    ("PASS_CLEAN_GE2MM", "Pass (>=2 mismatches)"),
    ("CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED", "Caution: non-constrained 1-mm/wobble or <=25-bp 2-mm"),
    ("WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL", "Warn: constrained CNS gene hit"),
    ("FAIL_EXACT_0MM_OFFTARGET", "Fail: exact 0-mm off-target"),
    ("TIER_3_EXPLORATORY_DISCOVERY", "Tier 3 Exploratory Discovery"),
    ("TIER_4_PARKED_INSUFFICIENT_EVIDENCE", "Tier 4 Parked Watchlist"),
    ("KEEP_EXPLORATORY_UNPROVEN_SECONDARY_SUBUNIT", "Keep · Exploratory (secondary subunit)"),
    ("KEEP_EXPLORATORY_UNPROVEN", "Keep · Exploratory"),
    ("KEEP_CORE", "Keep · Core"),
    ("DEPRIORITIZED_TESTED_REGIMEN", "Deprioritized (Tested Regimen)"),
    ("FALSIFIED_PK_SAFETY", "Excluded (PK/Safety)"),
    ("FALSIFIED_CLINICAL", "Excluded (Clinical)"),
    ("CANDIDATE_BIOMARKER", "Candidate Biomarker (Pre-Validation)"),
    ("ESTABLISHED_BENCHMARK", "Established Benchmark"),
    ("ARTIFACT_CONFOUNDED", "Confounded Artifact"),
    ("UNPROVEN_UNTESTED", "Unproven / Untested"),
    ("LOW_TO_MODERATE_COMPENSATORY_GLIAL_RISK", "low-to-moderate compensatory glial risk"),
    ("MANE_Select", "MANE Select"),
    ("O'Neill 2025 (DS001_ONEILL)", "O'Neill 2025 (DOI:10.1016/j.celrep.2025.115402)"),
    ("DS001_ONEILL", "O'Neill 2025"),
    ("DS005_BYE iPSC-MN", "Bye 2025 iPSC-MN"),
    ("DS005_BYE", "Bye 2025 iPSC-MN screen"),
    ("6i_TDP43_ALS_vs._HC", "TDP-43+ ALS vs. Control"),
    ("neuronal-mass-residualized mn_neur_z", "neuronal-mass-residualized"),
    ("mn_neur_z", "neuronal-mass-residualized"),
    ("competitive ST7 ELK1_unique", "Bryce-Smith 2025 ELK1-unique"),
    ("RUN-P2-T1-003 ", ""),
    (" (fixing prior 62-bp internal repeat offset)", ""),
    ("Phase 3A v2", "GENCODE v46 off-target screen"),
    ("Phase 3A promoted clean lead", "GENCODE v46 promoted clean lead"),
    ("Phase 3A #1", "GENCODE v46 #1"),
    ("Phase 3A", "GENCODE v46"),
    ("sp0=0, pm0=0", "0 exact mRNA/pre-mRNA hits"),
    ("pm1_sense=", "1mm sense pre-mRNA="),
    ("sp1=", "spliced 1mm="),
    ("pm1_50=", "50bp-SS 1mm="),
    ("pm2_25=", "25bp-SS 2mm="),
    ("sub18=", "18-nt sub-core="),
    ("ese=0", "0 disrupted ESE motifs"),
    ("max_AVI=", "max AVI="),
    ("adj_p=", "adj p="),
    ("adj_beta=", "adj β="),
    ("q_BH=", "FDR="),
    ("bh_fdr=", "FDR="),
    ("diff_log2=", "Δlog2="),
    ("z_diff=", "Δz="),
    ("Cu_brain", "Cu,brain"),
    ("ELK1_unique", "ELK1-unique"),
    ("ELK4_unique", "ELK4-unique"),
    ("EN_L2_L3", "L2/3 Exc"),
    ("EN_L5_L6", "L5/6 Exc"),
    ("SIR2501 CTR20253552/NCT07765446", "SIR2501 ACTRN12626000441314/NCT07765446 (distinct from Sironax's NAMPT activator SIR4156, CTR20253552)"),
    ("SIR2501 (CTR20253552/NCT07765446", "SIR2501 (ACTRN12626000441314/NCT07765446; distinct from Sironax's NAMPT activator SIR4156, CTR20253552"),
    ("SIR2501 (CTR20253552 China ALS Ph1b/2a,", "SIR2501 (ACTRN12626000441314 open-label ALS Ph1b/2a; distinct from Sironax's NAMPT activator SIR4156, CTR20253552,"),
    ("SIR2501 [CTR20253552 ALS Ph1b/2a,", "SIR2501 [ACTRN12626000441314 open-label ALS Ph1b/2a,"),
    ("quarantined with zero tiering vote", "excluded from evidence grading"),
    ("quarantined as raw-only/unauditable with zero vote in tiering", "quarantined as raw-only/unauditable and excluded from evidence grading"),
    ("zero vote in evidence basis or tiering", "excluded from evidence grading"),
)


def clean_prose(txt: str) -> str:
    s = re.sub(r"^\[(?:MEASURED|MODEL_PRIOR)\]\s*", "", (txt or "").strip())
    s = re.sub(r"\b(?:ExploreALS|baseline intake)\s+cited\s+corrupt\s+IDs", "Chemical registry verification refuted misattributed IDs", s, flags=re.IGNORECASE)
    s = re.sub(r";\s*true IDs?\s+([A-Za-z0-9/]+),\s*fixing (?:intake|baseline) [^)]*typo", r"; \1", s, flags=re.IGNORECASE)
    s = re.sub(r",?\s*fixing (?:prior |baseline )?intake [^);]*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(?:prior|baseline)\s+intake\b", "prior literature catalog", s, flags=re.IGNORECASE)
    s = re.sub(r"\bintake\b", "catalog", s, flags=re.IGNORECASE)
    s = re.sub(r"\bnon-ExploreALS\b", "screen-nominated", s, flags=re.IGNORECASE)
    s = re.sub(r"\bExploreALS\s+composite\s+Tier\s+1A\s*\([^)]*\)\s*", "composite ", s, flags=re.IGNORECASE)
    s = re.sub(r"\bExploreALS\b", "prior literature catalog", s, flags=re.IGNORECASE)
    s = re.sub(r"\bCarbonALS\b", "ExploreALS", s, flags=re.IGNORECASE)
    s = re.sub(r"\bDS045\b|\bD045\b", "Trautwig 2025 CSF (PMC12082929)", s)
    s = re.sub(r"\bD003\b", "Pineda 2024 (PMID:38521060)", s)
    s = re.sub(r"\(\s*[0-9.]+(?:-[0-9.]+)?/100\s*\)", "", s)
    s = re.sub(r",?\s*(?:5D=)?[0-9.]+(?:-[0-9.]+)?/100\s*(?:liability)?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+in\s+EV-[A-Z0-9.\-/]+", "", s)
    s = re.sub(r"\(\s*EV-[A-Z0-9.\-/]+(?:\.\.EV-[A-Z0-9.\-/]+)?\s*\)", "", s)
    s = re.sub(r";?\s*EV-[A-Z0-9.\-/]+(?:\.\.EV-[A-Z0-9.\-/]+)?", "", s)
    for k, v in INLINE_SWAPS:
        s = s.replace(k, v)
    s = re.sub(r"\(\s*;\s*", "(", s)
    s = re.sub(r"\(\s+", "(", s)
    for old_seg, new_seg in (
        ("human clinical efficacy proof yet, and STMN2 exon-2a steric", "human clinical efficacy proof as of Dec 2026. STMN2 exon-2a steric"),
        ("human clinical efficacy proof yet.", "human clinical efficacy proof as of Dec 2026."),
        ("ceiling on small-molecule Kv7 openers, serving both as", "ceiling on small-molecule Kv7 openers. It serves both as"),
        ("relative to ALS-Ox, but extension to sporadic ALS-TE", "relative to ALS-Ox. However, extension to sporadic ALS-TE"),
        ("prenylation pathology, while extreme pan-essentiality", "prenylation pathology. Extreme pan-essentiality"),
        ("forbid DROP under Epistemic Asymmetry, but C019 is recalibrated", "forbid exclusion without testing. However, C019 is recalibrated"),
        ("SICI p=0.009), not a viable chronic drug candidate", "SICI p=0.009). It is not a viable chronic drug candidate"),
        ("C9/SOD1 carriers), but fail Track B drug-target criteria:", "C9/SOD1 carriers). However, they fail therapeutic target criteria:"),
        ("GC-confounding collapse, corroborated by null blinded", "GC-confounding collapse. This is corroborated by null blinded"),
        ("human NKCC1 IC50), compounded by non-selective inhibition", "human NKCC1 IC50). This deficit is compounded by non-selective inhibition"),
        ("prior to Stage 4, Fig. 4), double-dose Phase 2b TAME at 40 mg/d", "prior to Stage 4, Fig. 4).\n\nDouble-dose Phase 2b TAME at 40 mg/d"),
        ("not prespecified in Fig. 4), double-dose 40 mg/d Phase 2b TAME", "not prespecified in Fig. 4).\n\nDouble-dose 40 mg/d Phase 2b TAME"),
        ("no CSF or tau results), and MEDALS (", "no CSF or tau results).\n\nMEDALS ("),
        ("no CSF or tau results reported), and MEDALS (", "no CSF or tau results reported).\n\nMEDALS ("),
        ("synaptosome p=0.095]), Brown dPSI=+0.4946", "synaptosome p=0.095]).\n\nSplicing, genetic constraint, and target-window profile: Brown dPSI=+0.4946"),
        ("companion CSF pressure study PMID:9249114) and FDA NDA021038 (", "companion CSF pressure study PMID:9249114).\n\nTogether with FDA NDA021038 ("),
        ("1-nt bulge), NYGC bulk G2E3 cryptic detection", "1-nt bulge).\n\nPostmortem detection and essentiality limits: NYGC bulk G2E3 cryptic detection"),
        ("cortical DIA protein (p=0.931/0.797), and CHEMBL3752910", "cortical DIA protein (p=0.931/0.797); CHEMBL3752910"),
        ("FDR=0.9284 null), while adjacent G2E3", "FDR=0.9284 null).\n\nAdjacent G2E3"),
        ("lumbar cord 1/10 ALS & 1/10 CTL), Kozareva et al. 2025", "lumbar cord 1/10 ALS & 1/10 CTL).\n\nProteomic and off-target profile: Kozareva et al. 2025"),
        ("shedding, PMID:40375307), cortical/spinal bulk RNA", "shedding, PMID:40375307).\n\nCortical/spinal bulk RNA"),
        ("mutant FUS/TDP-43 activity) plus FDR-significant survival harm", "mutant FUS/TDP-43 activity).\n\nIn addition, Bye 2025 showed FDR-significant survival harm"),
        ("discontinued ALS development), observational postmortem neuropathology", "discontinued ALS development).\n\nObservational postmortem neuropathology"),
        ("fewer spinal Iba1+ microglia, [MODEL_PRIOR:", "fewer spinal Iba1+ microglia.\n\nUnbound human CNS exposure [MODEL_PRIOR:"),
        ("Sakata et al. 2021 PMID:33035318), TDP-43 3'UTR lengthening", "Sakata et al. 2021 PMID:33035318).\n\nConvergent TDP-43 & human cortical pathology: TDP-43 3'UTR lengthening"),
        ("PMID:41120751), Brown MOESM11 splicing", "PMID:41120751).\n\nIndependent splicing & proteomic cohorts: Brown et al. 2022 i3Neuron splicing"),
    ):
        s = s.replace(old_seg, new_seg)
    s = re.sub(r"\bUnder Epistemic Asymmetry,\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"[ \t]+([.,;:\)])", r"\1", s)
    s = sanitize_public_prose(translate_legacy_tokens_in_prose(re.sub(r"[ \t]{2,}", " ", s).strip()))
    return (s[0].upper() + s[1:]) if s and s[0].islower() else s


def _humanize_causal(raw: str) -> tuple[str, str]:
    txt = re.sub(r"([A-Z0-9])_\s+([A-Z0-9])", r"\1_\2", (raw or "").strip())
    m = re.match(r"^([A-Z0-9_]+)\s*(?::\s*(.+)|\((.+)\))?$", txt)
    if m:
        code = m.group(1)
        detail = clean_prose(m.group(2) or m.group(3) or "")
        lbl = CAUSAL_MAP.get(code, code.replace("_", " ").title())
        return lbl, detail
    return clean_prose(txt), ""


DN_VERDICT_HEADLINES: dict[str, str] = {
    "DN-01": "Transcriptome-wide TDP-43 cryptic-splicing target scoped to Tier 3 Exploratory Discovery (Standalone Deep-Dive Monograph, Row #{rk}/{n_port}, 4 open hurdles): WT PDB 2CY7 (PMID:16183633) and H280A PDB 2Z0D (PMID:19322194) confirm Val319 truncation exposes 1,281-1,316 square angstroms of hydrophobic catalytic core (70-73% apolar) and severs 27 LC3B contacts amid high spinal cord expression (31.9 TPM vs. KALRN 1.04 TPM), Barretto lumbar ventral-horn Visium loss (-0.306, p=0.0017, neuron-adjusted p=0.0072), C9-FTD homogenate protein loss, and in vivo Atg4b-KO acceleration.\n\n- Tier 3 Discovery Gates: Held in Tier 3 alongside EALS-037 (CELF5) pending empirical human motor-neuron rescue because human ALS genetics is absent, 6/8 postmortem neuronal cohorts are null, antemortem CSF detection is rare to absent (Trautwig DIA 4.6%, TMT 0%, NEALS 0%), human iPSC-MN ASO protein and autophagic-flux rescue remain unexecuted (Xie 2025 PMID:41187061; Xie 2026 PMID:41450159), and native TARDBP eCLIP overlap on Window #2 chr2:241668970-241668987(+) requires a wild-type bystander splicing counter-screen alongside early cervical alpha-MN BaseScope ISH.",
    "DN-02": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}): published cortical iNeuron 2'-MOE/PS ASO rescue & FTD-MND Layer-2 BaseScope (Guo et al. 2026, PMID:42234776; Stanford docket S25-325 / Trace Neuroscience co-authors, ASO sequences withheld), 70% C9-FTD cortical Intron-53 splicing, and Pass (>=2 mismatches) SSO Window #1 support cortical biology.\n\n- Key Caveats: Zero ALS GWAS loci map to rs2173852, adult cervical spinal cord expression is low (GTEx v10 C1 1.04 TPM vs. BA9 15.45 TPM, preserving a 14.9x cortical-to-spinal gradient), and downstream alt-3'SS shunting risk remains open.",
    "DN-03": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}): Ribo-seq and C9-FTD cortical homogenate PTPRT loss accompany null synaptosome DIA and FDR-non-significant CSF ectodomain trends (PMID:40375307). Newton et al. 2026's published 737-base Intron-26 5'-extended exon at chr20:42098553-42099289(-) and A3SS chr20:42099289-42102124(-) (DOI:10.1186/s44477-025-00013-w; predicted codon-10 TAA NMD candidate) support Pass (>=2 mismatches) Window #1 chr20:42099262-42099281(-).\n\n- Validation Requirements: Cellular origin, adult spinal motor-neuron penetrance, and net functional balance (pSTAT3-Tyr705 dephosphorylation vs. Neuroligin synaptic adhesion).",
    "DN-04": "Tier 3 Exploratory Discovery neuron-specific splicing-factor candidate (Row #{rk}/{n_port} · Standalone Deep-Dive Monograph):\n\n- Human Splicing & Protein Loss: Differential splicing appears at LeafCutter cluster clu_25763_+ in Australian ID-MND sporadic ALS patient iPSC motor neurons (Bye 2025 Supplementary Table 6, adjusted p=0.0090; exact coordinates unreported pending RT-PCR; Newton 2026 cord/BA4 qPCR; nominal BA4 p=0.0133, FDR=0.136). This accompanies i3Neuron CELF5 protein depletion (-1.72 log2FC, adjusted p=0.0087, PMID:38277467; Kozareva PMID:41256508, preprint; null in Spillman 2026 C9-FTD cortical homogenate DIA proteomics) and Zeng 2025 NMD-inhibition rescue (24.8% to 44.6%, FDR=0.0235).\n- Next Validation Step: Synthetic 2'-O-MOE Window #1 (Caution: zero protein-coding <=1-mm/wobble/25bp-SS hits, 1 non-constrained lncRNA ENSG00000257060 18-mer match 697 bp distant; inside UCL/KCL U7 patent WO2023237638A1 SEQ ID NOs: 451 & 463, 0 wet-lab CELF5 rescue data as of Dec 2026) requires endogenous Exon 1-7+ Oxford Nanopore phasing of the conditional 108-nt frame plus early pre-inclusion cervical alpha-MN BaseScope ISH.",
    "DN-05": "Tier 3 Exploratory Discovery target (Row #{rk}/{n_port}): surviving cervical MN-niche 55-um Visium RNA (-1.23 log2FC, Seurat MAST spot FDR=0.019, N=18), Barretto lumbar ventral-horn Visium depletion (-1.52, neuron-adjusted -0.93), Kozareva Table S15 reanalysis of Guise 2024 staged single-LCM ALS spinal MN PRUNE2 protein loss (PMID:38183652: non-depleted -2.37 and moderate TDP-43 pathology -3.65 log2FC, cell-level adjusted p=1.8e-6 across 3 ALS donors / 75 cells vs 2 CTL donors / 25 cells), and C9-FTD synaptosomal loss (-0.49, p=0.0068, FDR=0.212; gnomAD v4.1.1 LOEUF=0.741) anchor MANE Intron 12 (RefSeq Intron 11; exon-anchored junction chr9:76638288-76644739(-)), which interrupts amino acid 2910 inside the BCH domain with opposite-strand GCNT1 overlap (PCA3 sits 47,241 bp upstream in Intron 6, PMID:26080435; 0 Intron-12/11 R-loops). Because distal donor 76641789(-) (12.925 bits) triggers 100% 3-allele WT 9-bp microexon loss (-16% to -35%) and 3.4-to-5.2x shunting (+237% to +418%) into frameshifting donor 76641904(-), whereas provisional downstream flanks (chr9:76641752-76641777(-), led by chr9:76641760-76641777(-), spinal cord -3.58%, 0 shunting) avoid shunting, unconditional first-gate adult spinal RT-PCR plus ROCK-independent axon-outgrowth and pAKT/BCL2 survival testing must precede SSO promotion.",
    "DN-06": "Tier 3 Exploratory Discovery target (Row #{rk}/{n_port}, 5 open hurdles): chr10:3099557-3099819(+) maps to endogenous GENCODE NMD poison exon ENSE00004576209 with >10% baseline inclusion in control human motor cortex and spinal cord (PMID:41332610, preprint). Low heterozygous LoF constraint (gnomAD v4.1.1 LOEUF=1.264), opposite-direction NYGC mRNA (+0.42, p=1.45e-6), neuronal pentose phosphate pathway (PPP) NADPH/GSH redox risk (PMID:19448625), and native TARDBP repressor eCLIP overlap on lead Window #1 chr10:3099792-3099811(+) in K562/HepG2 (requiring a mandatory wild-type bystander counter-screen) constrain priority; lead Window #1 is Pass (>=2 mismatches), whereas backup Window #2 fails on a full-length pre-mRNA 0-mm hit.",
    "DN-07": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}): gene-level Ribo-seq loss, long-read BambuTx8770 confirmation that the 721-bp cryptic exon (+42.0%) acts as an internal 13-exon cassette, and unlocalized sALS iPSC-MN LeafCutter cluster clu_29117_+ splicing (Bye 2025 Supplementary Table 6, adjusted p=0.015; coordinates unreported) support exploratory study. High basal control inclusion (82.9% TDP+ vs. 34.0% non-TDP-43, PMID:41120751; isoform-resolved full-length protein loss unverified), healthy orbitofrontal astrocyte exon overlap (10.5281/zenodo.20301473, requiring an explicit astrocyte bystander counter-screen hurdle), recessive constraint (gnomAD v4.1.1 LOEUF=1.091, OMIM 617669), and null cortical DIA limit priority; Pass (>=2 mismatches) dual-site 3'SS Window #3 at chr2:3457781-3457800(+) (GC=40.0%, Tm=55.07C; flanking CLIP 11-bp distance caveat) serves as the lead over Window #1.",
    "DN-08": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}): TDP-43-selective Xp11.23 ELK1 3'-extension elevates FACS cortical neuronal nuclei (+76%), Ribo-seq (+1.12), and Western blot protein (PMID:41120751) despite null BA4 excitatory snRNA and HeLa ChIP-Atlas regulon divergence. With RNase H1 gapmer Window #1 excluded on constrained off-target hits (CTNNB1/GTF3C1/XPO4), Pass-Clean 19-nt steric distal-PAS/DSE Window #3 at chrX:47631600-47631618(-) (Tm=65.29C, CLIP-free; 0/9 direct ATTAAA/AATAAA overlap requiring 3'-RACE) advances alongside 3'-Ext siRNA with Exon 1-6 counter-screens.",
    "DN-09": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}): pathology-selective 5'-UTR Intron-2 ALE usage (17/926, or 1.84%, TDP+ vs. 0/750 non-TDP NYGC libraries; Fisher p=6.25e-5, PMID:41120751), i3Neuron Ribo-seq loss (-1.02, adjusted p=0.0064), and C9-FTLD bulk reduction (-0.59, FDR=0.036) support exploratory study. Inconclusive C9-FTD O14490-6 homogenate and synaptosomal DIA trends require spinal MN penetrance and downstream DLGAP1beta promoter-escape profiling.",
    "DN-10": "Classified as a Candidate CSF Somatodendritic Attrition Marker (Pre-Validation · Row #{rk}/{n_port}): ranked #2 for heavy-isotope AQUA PRM-MS bridging (8 Tier-1 peptides) under a conditional stop-rule watch. Nominated by Trautwig et al. 2025 (PMID:40375307 Fig. 7a/Discussion), DPP6 is the top downregulated Emory DIA CSF protein (-0.50, balanced-batch -0.485, p=8.17e-11, FDR=8.18e-9 across 2,309 eligible proteins [8.17e-9 across the 2,305-protein reference subset]) on a non-catalytic Kv4.2 scaffold (PDB 1XFD 3.00 \u00c5 Asp712), yet Emory DIA fails canonical NEFL (p=0.618) and drops identically in balanced-batch non-TDP-43 SOD1 (adj. beta=-0.4615, p=0.00699) and asymptomatic C9orf72 carriers (adj. beta=-0.5457, p=0.014; sALS -0.4582). In US NEALS PXD035026, a clean single-injection fixed-effects longitudinal slope (n=52, -0.125, BH-FDR=0.0451) attenuates in full n=54 permutation (p=0.094) and NPTX2-adjusted (p=0.051) testing, while Emory TMT (p=0.575), prior plate-adjusted Dellar PXD051859 pooled controls plus asymptomatic C9orf72 carriers (p=0.130; ALS higher than FTD +0.2702, p=0.017), and Dergai SomaScan CSF (discovery adj. p=0.88, replication 0.47; PMID:41020397, PMC12894501) are null.",
    "DN-11": "Classified as a Candidate CSF Somatodendritic Attrition Marker (Pre-Validation · Row #{rk}/{n_port}): ranked #3 for heavy-isotope AQUA PRM-MS bridging behind CFL1 and DPP6 under a conditional stop-rule watch matching DPP6. Nominal depletion appears in Emory DIA balanced-batch (-0.23, p=0.0112; unbatched -0.32, FDR=0.044), MGH asymptomatic carriers (-0.2008, p=0.00786), and BA4 excitatory neurons on a non-catalytic Kv4 subunit (canonical Q8N608 Gly651; isoform Q8N608-3 Gly655), contrasting with 0 of 3 UK AMBRoSIA/Oxford CSF cohorts, absence in NEALS PXD035026, null Emory TMT (p=0.649), underpowered Dellar Tobit (MDE80=1.079), and null Dergai SomaScan CSF (discovery adj. p=0.94, replication 0.99).",
    "DN-12": "Classified as a Candidate CSF Cytoskeletal Injury Marker (Pre-Validation · Row #{rk}/{n_port}, 3 validation checks): ranked #1 for heavy-isotope AQUA PRM-MS bridging (2 unique Tier-1 peptides). Pan-Cofilin-1 reaches adjusted p<0.05 across Emory TMT (+0.2663, p=0.0319; 9/14 unique peptides mean +0.2853), batch-adjusted Emory DIA (+0.2166, p=0.00722), and Dellar ALS vs. FTD (+0.2272, p=0.00663; vs. pooled controls plus asymptomatic C9orf72 carriers +0.1157, p=0.0861) while pairing with postmortem sALS spinal MN Ser3 hyperphosphorylation (PMID:41804798) on a pan-essential gene; contrasts with null Dergai SomaScan CSF (discovery adj. p=0.77, replication 0.19; plasma muscle CFL2 +0.42, adj. p=6.42e-7), flat PXD035026 (p=0.322), and inverted 1-peptide Bellvitge (-3.3455).",
    "DN-13": "Deprioritized following randomized human ALS clinical trials (Row #{rk}/{n_port} · Drop): postmortem MAOB elevation is consistent with reactive astrogliosis, and selective MAOB inhibition (at doses showing near-complete relative [11C]-L-deprenyl PET tracer blockade to nonspecific white-matter background in N=3 healthy volunteers, PMID:16204711) failed three double-blind placebo-controlled ALS RCTs plus one open-label trial.",
    "DN-14": "Parked in Tier 4 Watchlist (Insufficient Evidence · Keep · Exploratory · Row #{rk}/{n_port}, 4 hurdles): cyclic hexapeptide PMX 205 (ALS-205, PubChem CID:6918845; Woodruff/UQ hSOD1-G93A rescue PMID:28128456; completed subcutaneous Phase 1a/1b ACTRN12622000927729 incl. N=8 ALS single-dose Ph1b, conference-abstract-only DOI:10.1016/j.imbio.2025.153003; intrahelical Site-2 analog PMX-53 in PDB 6C1R PMID:29867214) has zero completed ALS efficacy trials as of Dec 2026 amid 3 failed systemic complement RCTs (NCT04436497, NCT04248465, NCT04579666; HEALEY zilucoplan DRR=1.08 PMID:39960672) and proximal C3-over-C5 efficacy (PMID:42492371).\n\n- Key Caveat: NYGC cord C5AR1 rises (CSC +1.089, LSC +0.694 vs. flat MTC p=0.799) amid surging local C3/C1QB, Drager 2022 LPS leaves C5AR1 flat (adjusted p=0.407; absent from CRISPRi library), and monocultures lacking exogenous C5/C5a make ligand-independent 2.5 uM off-target activity a primary alternative hypothesis pending C5AR1-knockout target validation.",
    "DN-15": "Deprioritized in tested oral human ALS trials (Row #{rk}/{n_port} · Drop · Deprioritized Tested Regimen): sub-FDR 2.5 uM survival (+0.90d, FDR=0.070) failed human ALS CSF glutamate/aspartate/BCAA and 4-scale clinical testing at 300 mg/d (Ryberg 2003 PMID:12807386, N=30 crossover completers) alongside 100 mg/d Eisen 1993 (PMID:7906190, N=67).\n\n- Comparator Na+ Channel Trials: Neither mexiletine (PMID:26911633, N=60; reduced muscle cramps without slowing ALSFRS-R/SVC) nor flecainide (FANS PMID:26844270, N=54; less secondary neurophysiological-index decline p=0.02 without slowing primary ALSFRS-R slope p=0.50) slowed ALSFRS-R decline.",
    "DN-16": "Deprioritized as fixed-dose Triumeq in Phase 3 human ALS testing (Row #{rk}/{n_port} · Drop · Deprioritized Tested Regimen): LIGHTHOUSE II Triumeq interim survival futility (NCT05193994, N=419; fixed-dose 3-drug regimen does not isolate dolutegravir alone).\n\n- Single-Agent PK & Mechanism: Dolutegravir alone faces a 58–263x measured total HIV CSF PK gap (9.5–42.9 nM, PMID:24944232) and autonomous human LINE-1 encodes zero integrase (preserving EALS-033 Censavudine in ALS-TE).",
    "DN-17": "Parked in Tier 4 Watchlist (Insufficient Evidence · Keep · Exploratory · Row #{rk}/{n_port}): sub-FDR 2.5 uM survival (+0.95d, FDR=0.094) may reflect extracellular thiol buffering and NCT07414212 (recruiting as of Dec 2026) co-doses low-dose 600 mg/d oral NAC with 1,800 mg/d EH301, yet Louwerse 1995 (50 mg/kg/d SC, N=110: HR=0.74 [0.41–1.33]; limb 0.50 vs bulbar 1.66) was underpowered and 70 mg/kg oral BID NAC reaches 9.26 uM human CSF (PMID:25765302), supporting high-dose CNS GSH target-engagement testing with immediate bedside-NEM thiol trapping.",
    "DN-18": "Deprioritized following randomized human ALS clinical testing (Row #{rk}/{n_port} · Drop · Deprioritized Tested Regimen): sub-FDR in vitro survival (+0.74d, FDR=0.183) failed in Phase II QALS at 2,700 mg/day (NCT00243932, N=185 / Stage 2 n=150: primary p=0.14 driven by 1 CoQ10 vs 5 placebo Month-9 deaths coded as ALSFRS-R=0; prespecified death=16 sensitivity p=0.025 < 0.10 futile; Table 2 GI absorption plateau).",
    "DN-19": "Parked in Tier 4 Watchlist (Insufficient Evidence · Keep · Exploratory · Row #{rk}/{n_port}): adding 2.5 uM L-serine shifts ~400 uM basal BrainPhys/DMEM-F12 media serine concentration by only +0.625% (survival +0.71d, p=0.0419, FDR=0.1707), and zero placebo-controlled sporadic ALS RCTs have completed as of Dec 2026 (randomized blinded 4-dose Ph1 NCT01835782 used historical controls; open-label Ph2a NCT03580616 posted 12/37, or 32.4%, all-cause SAEs without a concurrent placebo arm).\n\n- Genetic Safeguard: Variant-specific SPTLC1/SPTLC2 GoF ceramide overproduction supports a proposed prospective genetic and sphingolipid screening safeguard (PMID:34059824; PMID:43025655).",
    "L01": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}, 4 hurdles): single-gene human CGAS is prioritized over direct STING1 (4 common HAQ/H232 coding alleles up to 41.5% EAS; high vascular/lung GTEx expression) and excluded TBK1 inhibition (ALSFTD4 haploinsufficiency; neuronal monomeric TDP-43 clearance, PMID:42834122; distinct from EALS-058 neuronal TBK1 restoration). It combines spinal ALS-Glia upregulation (+0.48 log2CPM, adjusted p=1.7e-6, n=168), LoF tolerance (gnomAD v4.1.1 LOEUF=1.231), and active-site crystallography across PDB 6MJW (2.41 \u00c5, PMID:31113940) plus high-resolution PDB 9MDC (1.25 \u00c5, Mn2+, PMID:39691514) and 9C8T (1.47 \u00c5, Mg2+, PMID:40121343; C-alpha RMSD=0.423 \u00c5, showing ATP-to-GTP ligand relocation contacting human-specific Thr321).\n\n- Validation Requirements: Disentangle catalytic 2'3'-cGAMP synthesis from reactive cord microgliosis across PCR-confirmed C9orf72-negative sALS (adjusted p=0.091 vs. SOD1 gliosis; peripheral serum cfDNA CpG-island methylation shows 0/24,874 Welch FDR hits and nested AUC=0.600 vs. non-nested 0.997, PMID:42222887), and resolve 4/15 human-mouse active-site divergences (G150 shows a 192-fold biochemical-to-THP-1 potency drop; pan-species GTP-subpocket Cpd 36 in PDB 9MDC has MPO=4.122, TPSA=91.34 square angstroms, HBD=2, and inferred hOAS1 PDB 4IG8 Thr321-to-Leu150 selectivity, but requires ether-alcohol/PAINS remediation and brain Kp,uu proof alongside a pH 7.4 anionic BBB gate). Clinical VENT-03 (WHO INN iptocigistat, CID:171819037, Ertl TPSA=142.63 square angstroms, MPO=3.854; lupus Phase 2a NCT07260877) is peripherally restricted with 0 CSF endpoints as of Dec 2026.",
    "L02": "Parked in Tier 4 Watchlist (Insufficient Evidence · Keep · Exploratory · Row #{rk}/{n_port}, 4 hurdles): quarantined raw-only Spiteri 2025 PXD062542 (PMID:41028049; 0 processed human TMT tables, printed Subject 6 PMI=655 h leverage 0.99209, excluded from evidence grading) leaves 0 independent human CNS protein replications. Its exploratory hypothesis rests on covariate-adjusted NYGC motor cortex bulk RNA loss (-0.255, adjusted p=3.81e-4, n=212) and Brown 2022 TDP-43 Intron-15 retention (+0.426 deltaPSI, posterior P(|dPSI|>=0.10)=1.000, source MAJIQ 'FDR'=6.85e-20, opposite to total RNA +0.481 and null Ribo-seq) directly upstream of Exon 16 (six catalytic <=4.0 \u00c5 NaAD+/AMP contacts in normal full-length 2.84 \u00c5 PDB 6OFB, PMID:31911602; disruption inferred because the alternative product is unmeasured). Supporting context includes GSE315972 BA46 Iso-Seq, Dargan TDP-43 knockdown compartment RNA shift (matched-control Soma +0.497, p=0.000980 vs. non-significant Neurite -0.236, p=0.0792; joint interaction -0.785, p=2.23e-4; paired 4 vs. 5 chambers -0.805, Welch p=0.00137, attenuating to -0.362 [paired p=0.0741] against TDP-43-responsive nuclear MALAT1/NEAT1 comparators; PMID:40737092), Tian 2021 neuronal survival sensitivity (-2.92), autosomal recessive VCRL3 congenital NAD+ deficiency (OMIM 618845), and open SSO IP (0 claims in WO2023237638A1 / WO2023222858A1).\n\n- Validation Requirements: NYGC bulk spinal ALS-Glia NADSYN1 collapses after 4-lineage cell-type composition adjustment (cervical p=0.325, lumbar p=0.629) while upstream cord NMRK1 rises (+0.473, separating dual-substrate nicotinic acid riboside [NaR] from competing NR-to-SARM1 risk). Direct human sporadic ALS postmortem confirmation separating mature versus intron-15-retained RNA and absolute Exon 15-16 protein across soma and distal processes plus low-nicotinamide metabolic flux benchmarking against NAMPT-to-NMNAT2 salvage redundancy upstream of EALS-030 (SARM1) are required before advancing out of the parked watchlist.",
    "L03": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}, 4 hurdles): CYFIP2 combines extreme human genetic constraint (gnomAD v4.1.1 MANE pLI=1.000, LOEUF=0.249, missense Z=8.30; autosomal dominant DEE65 OMIM 618008, PMID:29534297; paralog CYFIP1 WAVE regulatory complex PDB 3P8C, 2.29 \u00c5, PMID:21107423) with severe Brown Ribo-seq translation collapse (-1.374, adjusted p=1.68e-14). Independent protein loss appears in Kozareva 2025 (preprint) S1 iNeurons (-0.468, adjusted p=0.0204, with postmortem cryptic-exon confirmation) and Miedema FTLD-TDP-C (-0.360, q=3.02e-8), whereas raw-only Spiteri 2025 PXD062542 is excluded from evidence grading and Munich BA6 premotor bulk proteomics is null (beta=+0.0295, p=0.619 under an insensitive anatomical bulk ceiling). Concordant RNA depletion spans Dargan uniform whole-cell knockdown (matched-control Soma -0.787, p=7.09e-7; Neurite -0.685, p=0.000499; compartment interaction +0.076, p=0.356; PMID:40737092), Barretto lumbar Visium ventral horn (GSE330224; DESeq2 non-mitochondrial -0.719, p=0.00143, q=0.0083; neuronal-mass-adjusted -0.345, p=0.0180), and bulk cord OLS (-0.128, adjusted p=0.00224).\n\n- Validation Requirements: Map exact NMD-sensitive cryptic coordinates across full 2,692-bp Intron 19 by SMG1-inhibitor / cycloheximide long-read Oxford Nanopore sequencing and test whether reciprocal endogenous CYFIP1 upregulation (+0.929 Kozareva S1; +0.264 Miedema) buffers WAVE regulatory complex synaptic rescue within physiological DEE65 dosage bounds.",
    "L04": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}, 4 hurdles): rare loss-of-function variants in DNAJC7 (<1% carrier prevalence; biallelic LoF Yamashita 2025, PMID:40802071) establish exome-wide ALS susceptibility (Hop et al. 2026, PMID:41917433; Farhan 2019, PMID:31768050) and disrupt Hsp70 ATPase relay via E425K while preserving TPR holdase binding (Elmaleh 2026, PMID:41531269; J-domain/Hsc70 structural lobe shift 2.374-3.965 \u00c5 across PDB 5NRO/6ZYJ; CASA co-chaperones barred from inhibition). Its 494-aa open reading frame (1,485-bp coding sequence, AF-Q99615-F1 Glu425 pLDDT=92.12) requires a 4.0-4.4 kb CpG-free ssAAV cassette (~3.09 kb with regulatory elements, excluding scAAV on packaging and TLR9/snapback immunology), with a nominal Layer-5 motor cortex downward trend in Barretto Visium (-0.163, permutation p=0.020) and zero active ALS trials as of Dec 2026.\n\n- Validation Requirements: Unchanged sporadic single-MN proteomics (Guise BH q=0.797; raw-only Spiteri 2025 PXD062542 excluded from evidence grading), elevated non-carrier expression (Nakayama et al. 2026, PMID:42362484), and single-donor GSE289053 iPSC-MN differentiation drift require testing PTV/E425K carrier versus sporadic TDP-43 rescue, Hsp70/Hsp90 stoichiometry toxicity limits (PMID:12853476; PMID:18620420), adult AAV DRG safety, and antemortem CSF/EV target-engagement biomarkers (noting exploratory between-arm EV-associated DNAJC7 shifts in the Dec 2026 Brain Phase 2 icerguastat study NCT05508074, PMID:43152665, require prospective validation).",
    "L05": "Tier 3 Exploratory Discovery (Row #{rk}/{n_port}, 3 hurdles):\n\n- Human Genetics & CNS Expression: CFAP410 (C21ORF2) combines replicated European ALS GWAS risk at rs75087725 (p.V58L, beta=+0.4179, P=2.65e-11, N_eff=69,810; PMID:34873335) with concordant ultra-rare high-impact pLoF burden (Hop et al. 2026, OR=7.17, P=0.00169; PMID:41917433) and heterozygous LoF tolerance (gnomAD v4.1.1 LOEUF=1.449). Postmortem NYGC bulk RNA declines across three CNS regions (cervical cord n=238, -0.428; lumbar cord n=223, -0.459; motor cortex n=206, -0.348 log2(DESeq2 norm + 1)).\n- Structure, Motor-Neuron Biology & AAV Fit: Structural coverage spans the 1.50 \u00c5 crystal structure of the UniProt aa 213-245 C-terminal construct (PDB 8AXR, 60 modeled residues across chains A/B [UniProt 215-245 / PDB author 214-244]; PMID:39255848) and AlphaFold AF-O43822-F1 (Val58 pLDDT=94.00, global 77.62). Human iPSC motor-neuron models link CFAP410 to primary cilia, DNA-damage repair (DDR), and NEK1 function (PMID:39227882; PMID:39703094; complemented by mouse ESC-neuron V20M/R73P Nek1-binding and DDR vulnerability without cilia-frequency loss, PMID:40933646), and its 768-bp coding sequence fits CpG-free single-stranded AAV (ssAAV) restoration (0 ALS clinical trials as of Dec 2026).\n- Validation Requirements: Preclinical advancement requires resolving three hurdles: (1) dosage ceilings posed by biallelic autosomal-recessive retinal/skeletal ciliopathy (Sangermano 2024, PMID:39516462); (2) p.V58L SCF-FBXO3 protein hyper-stabilization versus loss-of-function stoichiometry via graded ssAAV titration (Watanabe 2020, PMID:32891887); and (3) single-motor-neuron protein confirmation beyond bulk NYGC tissue attrition, given null acute TDP-43 CRISPRi readouts (Ryan 2025, p=0.18-0.82; PMID:40970386).",
    "L06": "Tier 3 Exploratory Discovery · Pre-Safety-Clearance Restoration Hypothesis (Row #{rk}/{n_port}, 4 hurdles):\n\n- Dual Mendelian LoF & Sporadic Brain pQTL Proof: Across 8 evaluated canonical Mendelian ALS genes, TBK1 is the sole gene clearing both Tier-1 loss-of-function exome genetics (Hop et al. 2026: 17,919 ALS vs 200,703 controls, ACAT P=1e-16 [table floor], URV high-impact pLoF OR=18.47, singleton PTV OR=38.84; 104 ClinVar P/LP; Cirulli 2015 PMID:25700176; Freischmidt 2015 PMID:25803835) and dual Wingo et al. 2025 human DLPFC brain pQTL causality (PMID:40921788 Table S11 PWAS Z=-7.317, SMR beta=-0.2247 p=0.000930, HEIDI p=0.745, passes SMR causal filter; Table S14 PMR-Egger -0.1414, FDR=2.81e-8; van Rheenen 2021 rs61931525 P=1.12e-8).\n- Structural Interface & Restoration Polarity: PDB 5EOA (2.50 \u00c5 OPTN E50K-TBK1 CCD2, PMID:27620379) and RIPK1-pT189 restraint anchor restoration biology, while human LoF constraint (gnomAD v4.1.1 MANE pLI=0.978, LOEUF=0.487), MGI complete-penetrance lethality (embryonic E14.5 fetal liver degeneration in Tbk1-/-; postnatal lethality in MGI allele models), and biallelic TNF autoinflammation (Taft 2021 PMID:34363755) contraindicate direct TBK1 inhibition (BAY-985 CID:145925685 Wager v1=2.27; PDB 6RSU compound 35 analog KJB PMID:31859507).\n- HIMALAYA RIPK1i Futility & Mandatory Pre-Safety-Clearance Gates: Unstratified Phase 2 HIMALAYA (NCT05237284, PMID:42716044, N=305) proved oral RIPK1 inhibition (SAR443820) futile (Week 24 ALSFRS-R p=0.5289, CAFS p=0.6999, hepatotoxicity 5/202 serious and 30/202 other vs 0/102 and 2/102 placebo). Four hurdles bar premature advancement: (1) high IRF3/IFN-I and NF-kB overexpression toxicity risk amid glial TBK1 inducibility (NYGC bulk +0.204 to +0.433 log2FC; GSE287257 cervical astrocytes 8 ALS vs 4 Ctrl sex-adjusted HC3 beta=+0.3509, p=0.00156); (2) Sakai 2026 (PMID:42834122) neuronal IFNAR downregulation colliding with EALS-019 and EALS-053 (PDB 6NT9 3.30 \u00c5 human TBK1 D135N + chicken STING, PMID:30842653); (3) unproven direct sporadic ALS motor-neuron TBK1 protein depletion (absent in Guise single-MN nanoPOTS, Trautwig CSF DIA/TMT, PXD062419 native CSF peptidomics; weak non-sALS FTD proteomics in Spillman C9-FTD synaptosomes padj=0.212 and Miedema FTLD-TDP-C not differentially abundant); and (4) physiological stoichiometry titration of the 2,187-bp coding sequence via ssAAV or non-scAAV delivery (0 direct TBK1 ALS trials as of Dec 2026).",
    "L07": "Tier 3 Exploratory Discovery · Pre-Electrophysiology Polarity & Modality Gate (Row #{rk}/{n_port}, 4 hurdles):\n\n- TDP-43 Exon-1 ALE, Cryo-EM Selectivity & Phase 1 Precedent: KCNMA1 (ENSG00000156113, UniProt Q12791-1; 0 ALS trials) shows TDP-43 Exon-1 ALE usage across 4/4 human neuronal cohorts (Bryce-Smith 2025 PMID:41120751, Table S3) and human ALS muscle downregulation (GSE215424 q=0.025). Superposing cryo-EM 6V22/6V35 (PMID:31815672), 9JO3/9JO4 (Park 2025 PMID:39947888; Q12791-1 +65 offset; fluorinated aniline A1L4E), 8GHF cholesterol (PMID:37098056), rabbit 8S3E (PMID:38553946), and 10AD NS1619 (PMID:41591909) places 9JO3/9JO4 in the peripheral cholesterol crevice (0.24-0.45 \u00c5 from 8GHF cholesterol; 5.86-6.15 \u00c5 from KCNMB4 Phe35; CNS MPO 3.496/2.526; smooth-muscle active) and projects 10AD 4.45 \u00c5 from KCNMB4 Glu12 by rigid superposition (0 alpha+beta4+ligand or KCNMB1 PDBs). Oral KER-0193 cleared Phase 1 (EUCT 2024-511468-94-00, n=56 healthy volunteers; selectivity undisclosed).\n- Deprioritized Modalities, Mouse Brenner Polarity & Null Tissue Benchmarks: Pan-neuronal Exon-1 PAS ASOs are deprioritized on constitutive baselines (15.6-54.7% Bryce-Smith; 43.9% Zeng PMID:41120750; 41.4% BA9 and 63.4% SC C1 high-RIN GTEx; Yadav 79.96% non-neuronal KCNMA1 and 90.15% oligodendrocyte KCNMB4 [white-matter bystander caveat]) and bidirectional channelopathy risk (gnomAD v4.1.1 KCNMA1 LOEUF 0.282, KCNMB4 0.374, KCNMB1 1.447; live NCBI ClinVar 44 single-gene P/LP [67 incl. CNVs], 0 KCNMB4; GenCC 8 PNKD3, 2 Liang-Wang, 4 CADEDS assertions). Pan-alpha BK/KCNQ5 opener BMS-204352 (Gribkoff PMID:11283675; Dupuis PMID:11890900; failed stroke Phase 3 Jensen 2002 review PMID:12481191) is deprioritized after provoking dual BK+KCNQ5 vasodilation and headache in human trials (NCT03887325 migraine arm 21/22 vs 0/22 placebo; NCT05378074 published N=21 completed 11/21 vs 4/21 placebo; NCT07955857 recruiting as of Dec 2026, estimated N=30). Mouse Brenner 2005 (PMID:16261134) showed Kcnmb4-/- causes BK GoF seizures, while GWAS coloc (PP.H4=0.071), Hop exomes, quarantined raw-only Spiteri proteomics, Kozareva preprint C9-FTLD, and 5/6 adjusted Faura contrasts are null and Ruf M1 KCNMB4 (-28.2%) opposes quarantined Barretto 2026 preprint GSE330130 lumbar MNs (3.1-6.0x up; 95.1% 1 control donor, min5 p=0.262).",
    "L08": "Tier 3 Exploratory Discovery · Biology-Before-Chemistry & FLAM_C Alu Gate (Row #{rk}/{n_port}, 4 hurdles):\n\n- 69-nt/89-nt Cryptic Exon, Neuronal Loss & Human Replication: ACTL6B (BAF53b, ENSG00000077080, UniProt O94805; Yadav 80.73% neuronal vs ACTL6A 95.54% non-neuronal) gains a 69-nt/89-nt Intron-4 cryptic exon chr7:100650575-100650643(-) (+23 aa after buried Pro123; AF-O94805-F1 pLDDT 96.38; paralog ACTL6A 9UXC/6LTJ/7VDV place conserved Pro-Trp 6.92 \u00c5 from ATP and 6.12 \u00c5 from SMARCD1). Brown 2022 i3N RNA drops -31.4% (adj. p=6.18e-27, >2x UNC13A -16.0%, ACTL6A +14.9%), matched by Kozareva preprint (-1.702 log2FC) and SH-SY5Y Scialo PXD058981 (-0.917 shTDP43, -1.006 fibril-seeded) protein loss, NYGC M1 (42.5% vs 15.6%, adj. OR=4.059), Koide 2026 (3.85x), and Faura 2025 FTLD-TDP (9/12 contrasts, adj. p=0.0033).\n- FLAM_C Alu Trap, Tryptic Blind Spot & Mechanism Gate: RepeatMasker maps the entire Intron-4 cryptic exon inside an antisense FLAM_C Alu monomer (chr7:100650555-100650683(+)): 0/21 clean 18-nt windows (up to 12,339 0-mm hits), while 24-25 nt escapes (chr7:100650550-100650574(-)) still embed 18-nt Alu sub-cores (3,869-5,461 2-mm; 61-67% GC) and collide with Roche (WO2023104693, WO2023222858A1) and UCL (WO2023237638A1) filings. Standalone haploinsufficiency is weakened by null Hop exomes (P=0.0896), human i3Neuron CRISPRi Tian 2021, and Cali 2025 (79 biallelic, 74 itemized from unaffected het parents, plus 26 autosomal-dominant), yet Cali SH-SY5Y DsiRNA nucleolar pre-rRNA failure and Ruf/Hop compound nBAF co-depletion (SMARCC2 P=0.0112, LOEUF 0.153) keep LoF viable. The +23-aa insert creates a 41-aa (0 Lys/Arg) tryptic blind spot (SH-SY5Y Scialo Welch 95% CIs upper bound 41.9-64.4%), AF-O94805-F1 ClinVar 3D mapping around Pro123-Trp124 is null (2 strict dominant median 10.02 \u00c5 vs 14 recessive median 12.45 \u00c5, p=0.417; paralog 6LTJ/7VDV/9UXC p=0.60-1.00), and essential ACTL6A (LOEUF 0.178) requires strict sparing.",
    "L09": "Tier 3 Exploratory Discovery · Pre-Signaling & Buffering Gate (Row #{rk}/{n_port}, 4 hurdles):\n\n- Direct NMD Kinetics, 112-nt Exon & PDB 8VJB / 7S0Q Geometry: INSR (ENSG00000171105, UniProt P06213-2) expresses 100% neuronal INSR-A (-Exon 11; 3.60 \u00c5 cryo-EM PDB 8VJB + four IGF-2 chains, PMID:38521788) and undergoes 112-nt NMD splicing (chr19:7169720-7169831(-), TGA codon 500; 0 GTEx reads on 105-nt donor). NMDi-free 4sU SLAM-seq (PMID:41120751, GSE296716) ranks INSR #1/23 at 1h (n=2 vs 2; 0h-adjusted ddNTR=+0.0492, readcount -1.368) and #2/23 at 4h (Ctrl n=1), corroborating SH-SY5Y Zeng 2025 preprint SMG1-11j rescue (+1.969 vs non-EJC STMN2 +0.706, PMID:40672339). Cryo-EM PDB 7S0Q (Xu 2022 PMID:35660159) rules out covalent Cys551-Cys544 (2.035 \u00c5) hybrid heterodimerization (favoring ERAD clearance despite 58 non-covalent L2-IGF1R contacts). Cortical splicing replicates across Brown, Klim, Dargan, NYGC M1 (24.1% vs 3.1%, adj. OR=11.337), and Liu FANS (7/7), and four exploratory in silico 18-nt 3'SS windows (chr19:7169815-7169832(-), chr19:7169818-7169835(-), chr19:7169821-7169838(-), chr19:7169824-7169841(-)) achieve 0 0-mm/1-mm off-targets (0 IGF1R/INSRR <=2-mm; WT AlphaGenome Exon-7 safe) vs 1,001-10,803 2-mm CE-body/5'SS repeat hits.\n- Four Unresolved Hurdles: (1) Yadav parenchymal spinal snRNA shows Endothelial+Pericytes supply 1.98% of UMIs (despite 394.7 CPM per endothelial nucleus) vs 69.48% Oligodendrocytes and 0.44% MNs (bulk dissections may retain vascular/meningeal tissue; GTEx C1 INSR-B rho=+0.1766 p=0.0264; NYGC lumbar controls 9/44 = 20.5%); (2) SH-SY5Y Scialo PXD058981 ELGQGSFGMVYEGNAR is null (shTDP43 0/2 vs control 1/3; fibril-seeded 0/3 vs control 3/3) and Spillman synaptosomes match IGF1R (-0.389 adj. p=0.234 vs -0.320); (3) IGF1R (LOEUF 0.391) rises in 4/5 TDP-43-KD neuronal cohorts and postmortem FTLD-TDP-C cortex (Miedema +0.445) amid invertebrate/rodent reduced-IIS protection and failed SC rhIGF-1 ALS trials (NCT00035815, PMID:19029516); and (4) internal chr19:7169813 AG redirection plus UCL WO2023237638A1 / US20250361506A1 U7 prior art.",
    "L10": "Parked in Tier 4 Watchlist (Insufficient Evidence · Keep · Exploratory · Row #{rk}/{n_port}, 4 hurdles):\n\n- Retired Wingo DGKQ Brain pQTL, Conditional p.M393T & Target Expression: Across Wingo 2025 NHW brain pQTLs (PMID:40921788) and van Rheenen 2021 EUR ALS GWAS (PMID:34873335; 859 to 855 to 852 core SNPs), primary DGKQ brain pQTL rs3755958 (p=1.061e-53) is retired on Signal 1 (PP.H3=0.8530, max CS PP.H4=0.1999 at 1e-5 / 0.0244 at 1e-6) and collapses under p.M393T COJO (p=0.3989; joint p=0.4144). Conditioning EUR GWAS on rs873786 peaks at TMEM175 p.M393T (rs34311866, p_cond=2.043e-6; Jinn 2019 PMID:31261387; p.M393T/p.Q65P synucleinopathy genetics Krohn 2020 PMID:31658403; FinnGen R12 concordant p=0.1474), while Wingo NHW TMEM175 pQTL (0 missingness, protein-altering variant artifacts cleared) peaks at 5'-UTR (c.-10C>T, Kozak-proximal) rs2290402 (p=2.429e-9), a distinct 3rd axis (PP.H3=0.8376) missed by MESuSiE on AA/Hisp power. Drug- and LAMP-free (K+-bound) cryo-EM homodimers PDB 7UNL/7UNM (Oh 2022 eLife PMID:35608336; 8/5 K+ ions; M393 to I46 23.48/22.67 \u00c5; Q65 to I46 35.78/32.20 \u00c5; AF-Q9BSA9-F1 Met393 pLDDT 95.19; gnomAD v4.1.1 LOEUF=1.302) and Yadav 2023 spinal MN expression (38.49 CPM vs SLC26A1 0.00; PMID:36731429) anchor target expression.\n- Genetics & Fine-Mapping Blocker (Hurdle 1): Both EUR GWAS peaks stay sub-genome-wide (1.257e-7, 5.844e-7), FinnGen R12 (n=667 ALS cases; Kurki 2023 PMID:36653562) flips sign on Signal 1 (rs873786 beta_T=+0.1897 p_het=0.0189; p.Q65P rs34884217 beta_C=+0.2013 p_het=0.0191), SuSiE-RSS excludes p.Q65P (PIP=0.0229) from the 95% credible set by 38.2:1 behind rs873786 (PIP=0.8729, +3.92 SD Z-gap; 0 credible sets for Signal 2), and Humphrey 2023 (PMID:36482247) CSC GAK eQTL (rs11248057, S2 PP.H4=0.3221 > H3=0.1210; COJO tie 0.0173 vs 0.0648) plus LSC IDUA sQTL (1 QTL credible set, S2 PP.H4=0.3155 > H3=0.2877) remain unresolved Signal 2 competitors.\n- ALS-vs-PD Lysosomal Alkalinization Hazard (Hurdle 2): ALS/FTD models show marked neuronal lysosomal vulnerability (VCP rupture/dysfunction Papadopoulos 2017 PMID:27753622, Clarke 2024 PMID:39593143; neuronal lysosomal failure Tian 2021 PMID:34031600; axonal lysosome transport Ryan 2025 PMID:40970386; ClC-7 pH regulation Hilton 2026 PMID:43161380), so blunt H+-leak agonism (Hu 2022 PMID:35750034; LAMP-1/2 brake Zhang 2023 PMID:37390818; pore blocker 4-AP distinct from non-selective activator DCPIB Oh 2022 PNAS PMID:36279431) risks exacerbating hydrolase failure versus AKT-gated K+ stabilization (Wie 2021 PMID:33505021; pharmacological K+-over-H+ pore selectivity across shared Ile46/Ile271 remains unproven).\n- Null Proteomics & CRISPR Screens (Hurdle 3): Zero confirmed selective protein or functional loss appears across Spillman 2026 (PMID:42789089; Homogenate +1.359 fails STMN2/NEFL controls; Synaptosome null -0.363 p=0.57075), PXD031964 (1 peptide), Scialo 2025 (PMID:40157355, 0/11 runs vs 11/11 for neighbors), Guise single-MN proteomics, and Konig 2026 (PMID:41832177) / Ryan 2025 (PMID:40970386) CRISPR screens.\n- Postmortem-Unconfirmed Ex1-to-Ex5 Splicing (Hurdle 4): Ex1-to-Ex5 skipping chr4:932540-951207(+) replicates in 3 cellular models (Brown 2022 PMID:35197628, Mendeley SGSeq iMN 18.6%/iGN 20.4% non-NMD, Rummens GSE284828 exact permutation p=0.10) and escapes canonical EJC-NMD via an in-frame Exon-6 ATG (388 aa deleting TM1-TM2/I46; E-MTAB-15653 ceiling-blind; 0/2 unstressed NGN2 Introns 1-4 eCLIP peaks), yet fails postmortem confirmation (Faura 2025 S10 C9orf72 PMID:40478310 cluster FDR=0.0243 ranks Ex1-Ex5 #7 and fails Table S20 cell-type adjustment vs surviving DGKQ Table S18 and GAK Table S5; absent in Ma 2022 FACS PMID:35197626, Humphrey spinal cord, and Conlon cerebellum; GTEx BA9 0.009%). WT AlphaGenome 2 (non-commercial research use only) confirms p.Q65P abolishes distal NAGNAG acceptor 950424 (-99.6% FC / -99.9% CSC SSU; minor 1.94-2.58% GTEx MANE isoform vs 100% coding p.Q65P).",
}

DN_TOP_SPLIT_RE = re.compile(
    r",\s*(?:YET|BUT|though|whereas)\s+|;\s*(?=DepMap|polar anionic|however,|GENCODE v46 \(0)|,\s*AND\s+(?=selective)|\.\s+(?=Three mandatory biological hurdles|Four unresolved hurdles|Four major hurdles|Four mandatory hurdles)"
)


def _split_top_level_dn(just: str) -> tuple[str, str]:
    depth = 0
    for idx, ch in enumerate(just):
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth > 0:
            depth -= 1
        elif depth == 0:
            m = DN_TOP_SPLIT_RE.match(just, idx)
            if m:
                left = just[:idx].rstrip(".") + "."
                right = re.sub(r"^however,\s+", "", just[m.end():].strip(), flags=re.IGNORECASE)
                return left, (right[0].upper() + right[1:] if right else right)
    return (
        just.rstrip(".") + ".",
        "Non-significant difference vs. small-n spinal ALS-SOD1/FUS requires cryptic-junction RT-ddPCR and isoform-resolved SSO rescue validation.",
    )


def _apply_v280_dossier_updates(acc_id: str, proves: str, disproves: str) -> tuple[str, str]:
    """Synchronize polarity-sorted structural, multiome, CRISPR, eCLIP, trial, FAERS, and PheWAS updates."""
    p_add: dict[str, str] = {
        "EALS-002": (
            "Open Targets v4 PheWAS (PMID:39657122) resolves a harmonized beneficial schizophrenia sign-chain "
            "(H4=0.965), and donor-level NYGC spinal HC3 OLS (cervical n=193, lumbar n=177) confirms +AIF1+HBB+SNAP25 "
            "adjustment unmasks bulk spinal STMN2 loss (cervical -0.4182 p=3.51e-5 vs base p=0.271; lumbar -0.6424 "
            "p=1.40e-8 vs base p=0.943)."
        ),
        "EALS-006": (
            "Tian 2021 human i3Neuron CRISPRa (PMID:34031600) protects against ferroptosis (+3.5683), and 3:1 KCNQ2/KCNQ3 "
            "cryo-EM (PDB 24VI/24VJ/24VK, Wang 2026 Vita 10.15302/vita.2026.05.0032) maps four CLM142 pockets (three "
            "contacting KCNQ2 Exon-5 Trp236, Wager CNS MPO v1=4.395)."
        ),
        "EALS-014": (
            "Cross-lineage CRISPR screens show CHMP7 knockout rescues dividing K562 GR20 cells (+2.86, Kramer 2018 "
            "PMID:29507424), and Smeyers 2025 (PMID:41171761) identifies CHMP2B among 6 basal neuronal FDR/AP-MS hits."
        ),
        "EALS-015": (
            "Barretto GSE330130 motor-cortex snATAC confirms open-lineage glial G2E3 promoter chromatin shifts surviving "
            "brain-bank ATAC/RNA SNR and PMI adjustment (Oligodendrocyte beta=-0.2850, q=0.0140; OPC -0.5061, q=0.0526; "
            "Astrocyte -0.4269, q=0.0667)."
        ),
        "EALS-018": (
            "Unstratified donor-level Barretto GSE330130 lumbar spinal cord snRNA (n=20 unique LSC donors; "
            "22 shared across GSE330130 LSC+MTC multiomes and GSE330224 Visium) shows nominal Microglia "
            "C1QB (+1.1735, p=0.00321, q=0.0718) and C1QC (+1.0957, p=0.00451, q=0.0721) elevation (q>0.05), "
            "quarantined from independent replication credit due to near-complete bank and ~3x median PMI "
            "confounding plus verbatim SD004/16 (Edinburgh) and NEUDM397JGD (NYGC) donor overlaps."
        ),
        "EALS-019": (
            "Human iPSC-microglia CRISPRi knockdown of TYK2 suppresses IFIT1 (McQuade 2026 PMID:42694111, log2FC=-0.9255, "
            "q=1.89e-08; ReNcell dsRNA rescue +1.95; astrocyte-clean)."
        ),
        "EALS-020": (
            "Smeyers 2025 (PMID:41171761) identifies PIKFYVE among 6 basal cortical iNeuron FDR/AP-MS hits."
        ),
        "EALS-022": (
            "Barretto GSE330130 motor-cortex snATAC identifies DNAJB2 as an open-lineage OPC survivor (-0.2696, "
            "p=0.00162, q=0.0826) across brain-bank ATAC/RNA SNR and PMI adjustment (noting GSE330130 shares "
            "verbatim ALS donors SD004/16 with Edinburgh and NEUDM397JGD with NYGC)."
        ),
        "EALS-023": (
            "Takeuchi 2026 spinal nuclei (PMID:41218062) confirm leave-one-donor-out robust Microglia SEC22B depletion."
        ),
        "EALS-034": (
            "Tian 2021 post-mitotic human i3Neuron CRISPRi ATG4B knockdown (PMID:34031600) elevates lipid peroxidation "
            "(+2.4435, p=0.00703), reinforcing neuronal ATG4B loss vulnerability."
        ),
        "EALS-035": (
            "Expression-gated ENCODE eCLIP confirms lead Window #1 is CLIP-free in testable lines (mean 100-vertebrate "
            "phyloP=-0.61), and Open Targets v4 PheWAS (PMID:39657122) resolves a harmonized beneficial hypothyroidism "
            "sign-chain (H4=0.999)."
        ),
        "EALS-039": (
            "Tian 2021 human i3Neuron CRISPRa PFKP activation (PMID:34031600) protects against ferroptosis (+2.6331, "
            "p=0.00934)."
        ),
        "EALS-040": (
            "Expression-gated ENCODE eCLIP confirms direct U2AF2 target-spliceosome occupancy on lead Window #3 "
            "chr2:3457781-3457800(+) (mean 100-vertebrate phyloP=-0.54)."
        ),
        "EALS-042": (
            "Smeyers 2025 (PMID:41171761) identifies DLGAP1 among 6 basal cortical iNeuron FDR/AP-MS hits."
        ),
        "EALS-055": (
            "Open Targets v4 PheWAS (PMID:39657122) resolves a harmonized beneficial chronic bronchitis sign-chain "
            "(H4=0.983) behind a peripheral T-cell versus intrathecal CNS firewall."
        ),
    }
    d_add: dict[str, str] = {
        "EALS-001": (
            "Expression-gated ENCODE eCLIP marks UNC13A unexpressed/untested in K562/HepG2 (lead Window #2 retains "
            "positive 100-vertebrate phyloP=+0.27 despite a primate-specific cryptic exon), and Gomberg 2025 preprint "
            "(PMID:41573891) tested dual TwinFin STMN2+UNC13A lentivirally in SH-SY5Y cells without in vivo dual AAV9 "
            "rescue as of Dec 2026."
        ),
        "EALS-002": (
            "Expression-gated ENCODE eCLIP marks STMN2 unexpressed in K562/HepG2 (lead Window #2 retains positive "
            "vertebrate phyloP=+0.63), and Gomberg 2025 preprint (PMID:41573891) tested scAAV9 STMN2-only in N=2 "
            "neonatal mice versus lentiviral dual TwinFin in SH-SY5Y cells."
        ),
        "EALS-003": (
            "Calibrated OpenFDA FAERS/SPL review confirms null active SPL after commercial withdrawal alongside the "
            "historical retinal pigmentation boxed warning (4 FAERS cases, ROR=177.936, PMID:11828828)."
        ),
        "EALS-006": (
            "3:1 KCNQ2/KCNQ3 cryo-EM (PDB 24VI/24VJ/24VK, Wang 2026 Vita 10.15302/vita.2026.05.0032) confirms CLM142 "
            "relies on canonical Kv7 PIP2 co-binding to open the Ser314/Ser353 inner gate (4.755 \u00c5 apo to 4.838 \u00c5 CLM142 "
            "alone [closed] versus 8.399 \u00c5 CLM142+PIP2 [open]; static wild-type cryo-EM does not separate "
            "dominant-negative assembly from ER retention), expression-gated ENCODE eCLIP marks KCNQ2 unexpressed in "
            "K562/HepG2, and Boggess 2026 (PMID:42669708) CRISPRi knockdown splits evoked (+0.3111, p=0.0081) versus "
            "spontaneous (-0.1951) firing."
        ),
        "EALS-014": (
            "Post-mitotic human i3Neuron CRISPRi CHMP7 knockdown impairs survival (-3.5625 plusAO / -4.291 noAO, "
            "Tian 2021 PMID:34031600), prioritizing selective SUN1-CHMP7 nuclear-import blockade over pan-CHMP7 knockdown "
            "ASOs (with CHMP2B gain-of-function evaluated separately)."
        ),
        "EALS-015": (
            "Post-mitotic human i3Neuron CRISPRi SCFD1 knockdown proves catastrophic lethality (-10.2624, Tian 2021 "
            "PMID:34031600), excluding deep/pan SCFD1 knockdown on PK/safety grounds and decoupling non-lethal G2E3 "
            "(leaving rescue versus any sub-lethal cell-type-specific modulation open)."
        ),
        "EALS-016": (
            "Post-mitotic human i3Neuron CRISPRi FBXL5 knockdown surges labile Fe2+ (+16.9104, Tian 2021 PMID:34031600), "
            "and Phase 2 CARDINALS ferroptosis trial utreloxastat (NCT05349721 posted CT.gov results, N=336: CAFS "
            "p=0.516, SAEs 16.36% vs 9.65%, CSF PK unposted as of Dec 2026; separate Phase 1 FIH PK/safety "
            "PMID:36516010) failed clinical efficacy."
        ),
        "EALS-019": (
            "Cross-lineage human CRISPRi shows JAK1 knockdown misses microglial genome-wide FDR (log2FC=-0.41, q=0.549) "
            "yet increases pro-inflammatory VCAM1+ iAstrocytes (+0.4523, p=0.0041, Leng 2022 PMID:36303069), mandating "
            "a JAK1-knockdown reactive-astrocyte counter-screen hurdle comparing TYK2-selective versus dual TYK2/JAK1 "
            "leads, while calibrated OpenFDA FAERS confirms baricitinib pulmonary embolism (ROR=7.192), DVT "
            "(ROR=7.281), and monotherapy boxed warning (PMID:11828828)."
        ),
        "EALS-020": (
            "Post-mitotic human i3Neuron CRISPRi PIKFYVE knockdown impairs survival (-3.2712 plusAO / -2.7644 noAO, "
            "Tian 2021 PMID:34031600)."
        ),
        "EALS-022": (
            "Expression-gated ENCODE eCLIP shows DNAJB2 expressed without testable TARDBP/U2AF2 gene irreproducible "
            "discovery rate (IDR) peaks in K562/HepG2 (lead Window #1 mean 100-vertebrate phyloP=+1.45)."
        ),
        "EALS-023": (
            "Kramer 2018 dividing K562 GR20 CRISPR-KO sensitization (-4.13, PMID:29507424) reinforces restoration-only "
            "polarity."
        ),
        "EALS-027": (
            "Calibrated CNS MPO review (PMID:22778837, PMID:26991242) flags active anionic carboxylic-acid metabolite "
            "mycophenolic acid (Wager CNS MPO v1=5.4 vs Riluzole EALS-013 5.11) for an unpenalized anionic efflux blindspot."
        ),
        "EALS-031": (
            "Calibrated OpenFDA FAERS capillary leak (ROR=360.251, PMID:11828828) reflects ~200x higher peak intravenous "
            "oncology exposure versus low-dose subcutaneous MIROCALS (PMID:40354799). Open Targets v4 PheWAS "
            "(PMID:39657122) resolves 6 clean harmonized IL2RB on-target allergic/thyroid/dermatitis risk chains where "
            "higher genetically predicted IL2RB expression increases risk (+eQTL/+risk, aligned with IL-2R agonism: "
            "dermatitis H4=0.987, hypothyroidism 0.968, chronic rhinosinusitis with/without nasal polyps 0.890/0.873, "
            "nasal polyp 0.877, respiratory disorder 0.902; asthma sQTL-unresolved; low-dose SC Treg IL2RA/B/G vs "
            "IL-15R pleiotropy noted). Comparator RAP-ALS sirolimus (NCT03359538, N=63, PMID:37591957) was underpowered "
            "(Treg RR=2.36, p=0.2365; De Nardi 2026 PMID:42760861 C9orf72 n=6 baseline-confounded; MW 914 P-gp ceiling)."
        ),
        "EALS-034": (
            "Expression-gated ENCODE eCLIP confirms promoted lead Window #2 chr2:241668970-241668987(+) overlaps a native "
            "TARDBP repressor footprint in K562/HepG2 (adult spinal motor-neuron threshold unproven; mean 100-vertebrate "
            "phyloP=-0.03), requiring a formal wild-type bystander splicing and cis-5'SS shunting counter-screen (4 open "
            "hurdles; conditional Tier 2 to Tier 3 retention trigger if wild-type bystander cryptic inclusion occurs)."
        ),
        "EALS-040": (
            "Tian 2021 post-mitotic human i3Neuron CRISPRi TRAPPC12 knockdown impairs survival (-3.6371 plusAO / "
            "-3.2059 noAO, PMID:34031600), underscoring canonical splicing preservation."
        ),
        "EALS-042": (
            "Open Targets v4 PheWAS (PMID:39657122) resolves an on-target skeletal abnormality risk chain (H4=0.989)."
        ),
        "EALS-049": (
            "Monotherapy OpenFDA SPL filtering clears dolutegravir of a standalone boxed warning (0 monotherapy vs 2 "
            "fixed-dose combination labels; stays Deprioritized Tested Regimen on LIGHTHOUSE II and CSF exposure gap)."
        ),
        "EALS-050": (
            "Calibrated OpenFDA FAERS confirms acute hepatic failure (ROR=15.67, PMID:11828828) as an expected "
            "acetaminophen-overdose antidote reverse-causation calibration control."
        ),
        "EALS-053": (
            "X-ray PDB 9J2W (XL-3156, Zhao 2025 PMID:40461475; catalytic domain lacking aa 1-160 intrinsically disordered "
            "region) binds a dual orthosteric/allosteric LLPS pocket (Asp227/Lys219/Arg376/Ser435, 78.6-82.4% mouse "
            "conservation) with poor CNS medchem (MW=517.55, TPSA=146.35 square angstroms, Wager CNS MPO v1=2.287 vs "
            "active-site comparators G150 4.125, RU.521 4.555, and VENT-03 3.854)."
        ),
    }
    if acc_id in p_add:
        proves = f"{proves} {p_add[acc_id]}"
    if acc_id in d_add:
        disproves = f"{disproves} {d_add[acc_id]}"
    return proves, disproves


def _apply_v2170_dossier_updates(acc_id: str, proves: str, disproves: str) -> tuple[str, str]:
    """Synchronize EALS-062 chr4p16.3 multi-signal dissection, postmortem splicing/proteomics, and Tier 4 parking."""
    if acc_id != "EALS-062":
        return proves, disproves
    proves_clean = (
        "- Brain PWAS/SMR Causality, Retired DGKQ Brain pQTL & Conditional p.M393T: "
        "Wingo et al. 2025 brain proteomics PWAS/SMR/PMR-Egger (PMID:40921788) calls stringent ALS causality uniquely for TMEM175 across chr4p16.3 (Table S11 PWAS Z=-4.2759, FDR=0.00590, SMR beta=-0.1309, SMR p=0.00261, HEIDI p=0.459; Table S14 PMR-Egger beta=-0.1231, P=1.47e-7, pleiotropy P=0.183). "
        "Multi-signal colocalization retires Wingo NHW DGKQ primary brain pQTL rs3755958 (p=1.061e-53) on Signal 1 (PP.H3=0.8530, max CS PP.H4=0.1999 at 1e-5 / 0.0244 at 1e-6) and collapses it under p.M393T COJO (p=0.3989; joint p=0.4144). "
        "Conditioning van Rheenen 2021 EUR ALS GWAS (PMID:34873335) on rs873786 peaks at TMEM175 p.M393T (rs34311866, p_cond=2.043e-6; FinnGen concordant p=0.1474), while Wingo NHW TMEM175 pQTL (0 missingness, protein-altering variant artifacts cleared) peaks at 5'-UTR (c.-10C>T, Kozak-proximal) rs2290402 (p=2.429e-9), a distinct 3rd axis (PP.H3=0.8376) missed by MESuSiE on AA/Hisp power.\n"
        "- Lysosomal Channel Biology, 3D Cryo-EM & Spinal Motor-Neuron Expression: "
        "Lysosomal K+ and proton-activated H+ channel biology is anchored in Cang et al. 2015 (PMID:26317472), Jinn et al. 2017 (PMID:28193887), Jinn et al. 2019 (PMID:31261387), Krohn et al. 2020 (PMID:31658403; p.M393T/p.Q65P synucleinopathy genetics), Wie et al. 2021 (PMID:33505021; AKT-gated K+ channel), and Hu et al. 2022 (PMID:35750034; LyPAP H+ leak). "
        "High-resolution drug- and LAMP-free (K+-bound) human cryo-EM homodimers PDB 7UNL (2.45 \u00c5, 8 K+ ions, Ile46 CA-CA 10.80 \u00c5, Ile271 10.65 \u00c5, M393 to I46 23.48 \u00c5) and PDB 7UNM (2.61 \u00c5, 5 K+ ions, Ile46 10.30 \u00c5, Ile271 9.76 \u00c5, M393 to I46 22.67 \u00c5; Oh et al. eLife 2022 PMID:35608336) plus AF-Q9BSA9-F1 (504 aa, Met393 pLDDT 95.19; gnomAD v4.1.1 pLI=1.065e-12, LOEUF=1.302, DepMap median +0.0115) and Yadav 2023 spinal MN expression (38.49 CPM vs SLC26A1 0.00; PMID:36731429) anchor structural and target-expression feasibility.\n"
        "- Cell-Model TDP-43 Ex1-to-Ex5 Skipping & WT AlphaGenome 2 NAGNAG Effect: "
        "Brown et al. 2022 human i3Neuron TDP-43 knockdown (PMID:35197628) resolves 1 physical novel exon-skipping junction chr4:932540-951207(+) across 2 reciprocal MAJIQ LSV views (dPSI=+0.1435/+0.1743; nominal RNA -0.1522 padj=0.0701; null acute Ribo-seq +0.3802 p=0.3259), splicing MANE Exon 1 to Exon 5 and excising Exons 2-4 (321 nt total / 290 nt CDS, canonical Exon-2 ATG/TM1). "
        "Cellular Ex1-to-Ex5 skipping replicates in Mendeley SGSeq (iMN 18.6%, iGN 20.4%, non-NMD) and Rummens GSE284828 non-neuronal aggregate-sorted cells (3/3 replicates 8.89-16.67% vs 0/3, exact permutation p=0.10), while WT AlphaGenome 2 (non-commercial research use only) confirms p.Q65P abolishes distal NAGNAG acceptor 950424 (-99.6% FC / -99.9% CSC SSU; observed SJ=4.6523 on 1-based junction chr4:948154-950424(+) / AlphaGenome 0-based intron 948154-950423, a minor 1.94-2.58% GTEx MANE isoform vs 100% coding p.Q65P)."
    )
    disproves_clean = (
        "- Sub-GWS GWAS, FinnGen R12 Signal 1 Flip, SuSiE Exclusion & Unresolved Neighbor QTLs: "
        "Both van Rheenen 2021 EUR ALS GWAS peaks stay sub-genome-wide (rs873786 p=1.257e-7, p.M393T rs34311866 p=5.844e-7), FinnGen R12 (n=667 ALS cases; Kurki 2023 PMID:36653562) flips sign on Signal 1 (rs873786 beta_T=+0.1897 p_het=0.0189; p.Q65P rs34884217 beta_C=+0.2013 p_het=0.0191), and core SuSiE-RSS excludes p.Q65P (PIP=0.0229) from the 95% credible set by 38.2:1 behind rs873786 (PIP=0.8729, +3.92 SD Z-gap; 0 credible sets for Signal 2). "
        "Although Wingo NHW DGKQ primary brain pQTL rs3755958 is retired, GENCODE v46 places TMEM175 only 13 intervening bp from GAK and 230 bp from DGKQ, Humphrey 2023 (PMID:36482247) CSC GAK eQTL (rs11248057, S2 PP.H4=0.3221 > H3=0.1210; COJO tie 0.0173 vs 0.0648) and LSC IDUA sQTL (1 QTL credible set, S2 PP.H4=0.3155 > H3=0.2877) remain unresolved Signal 2 competitors, and a cross-ND study (DOI:10.1186/s12920-026-02535-y) mapped cerebellar DGKQ eQTL coloc (PP=0.944) alongside nominal Hop 2026 DGKQ burden (P=0.0188 vs TMEM175 P=0.8222, PMID:41917433).\n"
        "- Postmortem-Unconfirmed Splicing, Null Proteomics & Null CRISPR Screens: "
        "Ex1-to-Ex5 escapes canonical EJC-NMD via an in-frame Exon-6 ATG (388 aa deleting TM1-TM2/I46; E-MTAB-15653 whole-gene TPM difference-in-differences +0.1364 ceiling-blind) with 0/2 unstressed NGN2 and 0/3 ENCODE Introns 1-4 TARDBP eCLIP peaks. "
        "Postmortem confirmation fails: Faura 2025 S10 C9orf72 (PMID:40478310) cluster LeafCutter FDR=0.0243 across 11 introns ranks Ex1-Ex5 #7 (+0.518%) and fails Table S20 cell-type adjustment (whereas DGKQ survives Table S18 FDR=0.0281 and GAK hits Table S5 FDR=9.33e-7); absent in Ma 2022 FACS (PMID:35197626, 3/3 positive controls), Humphrey spinal cord, and Conlon cerebellum (GTEx BA9 0.009%). "
        "Human spinal RNA and proteomics show zero confirmed selective TMEM175 loss: NYGC lumbar cord (beta=-0.1494, q=0.2254), Barretto Visium Ventral Horn (p=0.0717), Guise single-MN proteomics (not detected), Spillman 2026 (PMID:42789089; Homogenate +1.359 fails STMN2/NEFL positive controls; Synaptosome null -0.363 p=0.57075), PXD031964 (1 peptide), Scialo 2025 (PMID:40157355, 0/11 runs vs 11/11 for neighbors), and Konig 2026 (PMID:41832177) / Ryan 2025 (PMID:40970386) CRISPR screens are null.\n"
        "- ALS-vs-PD Lysosomal Alkalinization Hazard & Unproven K+-Over-H+ Selectivity: "
        "TMEM175 is ubiquitously expressed (>=30 TPM in 6/10 critical GTEx v10 organs, max 47.38 TPM) and ALS/FTD models show marked neuronal lysosomal vulnerability (VCP rupture/dysfunction Papadopoulos 2017 PMID:27753622, Clarke 2024 PMID:39593143; neuronal lysosomal failure Tian 2021 PMID:34031600; axonal lysosome transport Ryan 2025 PMID:40970386; ClC-7 pH regulation Hilton 2026 PMID:43161380). "
        "Because TMEM175 H+-leak overactivation alkalinizes lysosomes and impairs hydrolase function (Hu 2022 PMID:35750034; directly braked by LAMP-1/2 in Zhang 2023 PMID:37390818), blunt H+-leak agonism risks worsening lysosomal dysfunction versus AKT-gated K+ stabilization (Wie 2021 PMID:33505021), while pharmacological K+-over-H+ pore selectivity across shared Ile46/Ile271 remains unproven (separating non-selective activator DCPIB from pore blocker 4-AP in Oh 2022 PNAS PMID:36279431)."
    )
    return proves_clean, disproves_clean


def _apply_v2160_dossier_updates(acc_id: str, proves: str, disproves: str) -> tuple[str, str]:
    """Synchronize Dec 2026 clinical catalysts, RBP co-sequestration, 3D structures, and biomarker firewalls."""
    p_add: dict[str, str] = {
        "EALS-037": (
            "van Zuiden et al. Nature 2026 (PMID:43199574; bioRxiv alphabetical 20-RBP list "
            "DOI:10.1101/2025.04.20.648873, preprint; final Nature tables paywalled) identifies paralog "
            "CELF1 among 20 RBPs co-sequestered inside cytoplasmic TDP-43 condensates, strengthening "
            "paralog-compensation context."
        ),
        "EALS-053": (
            "Zhao et al. 2026 (PMID:43199567) shows ALS-linked TIA1 p.P362L derepresses cGAS 3'-UTR translation, "
            "illustrating post-transcriptional RNA-to-protein decoupling on human CGAS."
        ),
    }
    d_add: dict[str, str] = {
        "EALS-001": (
            "MAGNET lithium futility confirms UNC13A genotype risk is not rescued by lithium repurposing; "
            "DEVOTE extension NCT04729907 (N=115) calibrates intrathecal steric-ASO safety; van Zuiden Nature 2026 "
            "(PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873, preprint) maps co-sequestered "
            "SRSF1/2/4/5/6 splicing enhancers alongside Doyle TDP-43-independent neuronal senescence spatial "
            "proteomics (DOI:10.64898/2026.08.28.747944, preprint)."
        ),
        "EALS-002": (
            "QRL-201/CONQUR remains without a posted Phase 3 NCT as of Dec 2026; DEVOTE extension NCT04729907 "
            "(N=115) and salanersen NCT07444476 add intrathecal steric-ASO safety comparators alongside "
            "van Zuiden Nature 2026 CPSF7/SRSF co-sequestration (PMID:43199574; bioRxiv "
            "DOI:10.1101/2025.04.20.648873, preprint)."
        ),
        "EALS-005": (
            "Staged CSF NPTX2 reduction (Trautwig DIA -0.3332, p=4.60e-4) remains unproven for prognosis "
            "(Essen n=41/11 MDE80=0.97 SD, within-ALS slope MDE80 |r|=0.4179; Pan 2026 UKB ST7 pre-diagnostic "
            "plasma null p=0.1890, FDR=1.00, PMID:42698373; AAIC 2026 conference abstracts: CSF ALLFTD "
            "PMID:43183387 and blood-based BIOMIND DOI:10.1002/alz71967_000914 [PMC13879796]), while KIF5A hyperexcitability preprint "
            "(DOI:10.1101/2025.10.31.685813) adds a non-TDP-43 excitability comparator."
        ),
        "EALS-006": (
            "van Zuiden Nature 2026 (PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873, "
            "preprint) maps co-sequestered SRSF1/2/4/5/6 enhancers while Window #5 ISS factors HNRNPA1 and "
            "HNRNPA2B1 are absent from the 20-RBP preprint list; Research Square rs-11909606 "
            "(DOI:10.21203/rs.3.rs-11909606/v1, preprint, n=15) adds zero net-new donors; and DEVOTE extension "
            "NCT04729907 plus KIF5A hyperexcitability preprint (DOI:10.1101/2025.10.31.685813) add safety and "
            "specificity comparators."
        ),
        "EALS-010": (
            "A KA-2301 PMDA clinical trial notification filing without new blinded randomized ALS efficacy data "
            "does not alter clinical exclusion."
        ),
        "EALS-014": (
            "A Frontiers PFN1-SUN1 interaction report (DOI:10.3389/fcell.2026.2017258) is scoped strictly to "
            "HEK293 and mouse models with zero human postmortem ALS CNS replication, leaving ESCRT-III/CHMP7 "
            "bounds unchanged."
        ),
        "EALS-017": (
            "Research Square rs-11874900 (DOI:10.21203/rs.3.rs-11874900/v1, preprint) is quarantined on "
            "opposite-sign CHI3L1 canonical positive-control failure; Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) "
            "is gated behind an ocular-surface and bulbar reverse-causation firewall; and large-cohort NfL "
            "observational study NCT06201650 (N=6,000) expands longitudinal neurofilament reference context."
        ),
        "EALS-018": (
            "Peer-reviewed MERIDIAN Phase 2 C3 futility (Maragakis Dec 2026, PMID:43183117; NCT04579666, N=249: "
            "169 pegcetacoplan vs 80 placebo) completes a 3/3 systemic complement ALS trial failure sweep alongside "
            "ravulizumab and zilucoplan, parking EALS-018 in Tier 4 Watchlist symmetrically beside EALS-047 "
            "(PMX 205) while keeping CNS-restricted C1q biology unproven."
        ),
        "EALS-019": (
            "1.90 \u00c5 human JAK1 JH1 plus Zemprocitinib (PDB 47NH; vs 6N7A RMSD 0.806 \u00c5, Wager CNS MPO "
            "5.411, TPSA 92.67 square angstroms, 0 ALS trials) serves as a bounded structural comparator under "
            "whole-blood TYK2/JAK1 selectivity bounds."
        ),
        "EALS-020": (
            "Hilton et al. 2026 (PMID:43161380) demonstrates that PI(3,5)P2 tonically inhibits lysosomal ClC-7 "
            "(CLCN7), explaining how chronic PIKfyve inhibition phenocopies human dominant CLCN7 GoF p.Tyr715Cys "
            "HOD lysosomal hyperacidification and giant vacuolation (Nicoli 2019 PMID:31155284)."
        ),
        "EALS-022": (
            "van Zuiden Nature 2026 (PMID:43199574; bioRxiv 20-RBP list DOI:10.1101/2025.04.20.648873, "
            "preprint) identifies co-sequestered mature-MN paralog PTBP2 (while PTBP1 is absent from the "
            "20-RBP preprint list), informing DNAJB2 cytosolic-isoform splicing watch."
        ),
        "EALS-024": (
            "Peer-reviewed MERIDIAN Phase 2 confirmation (Maragakis Dec 2026, PMID:43183117; N=249 total: "
            "169 pegcetacoplan vs 80 placebo, 2:1; CAFS null) permanently reinforces systemic C3 clinical futility."
        ),
        "EALS-030": (
            "Updated CNM-Au8 clinical registry dates (NCT04414345, NCT05299658) serve strictly as bioenergetic "
            "comparators while ANZCTR SIR2501/NB-9402 entries remain gate-blocked unverified (consistent with "
            "Leahey 2025 122/122 sub-inhibitory BEXi activation, PMID:42380237)."
        ),
        "EALS-031": (
            "Secondary RAP-ALS immune analyses (following Mandrioli PMID:37591957) and Kasper 2026 Alzheimer Abeta "
            "co-pathology stratification (PMID:42112660) leave the pre-Phase-3 CLSI EP09c CSF pNfH bridging "
            "hurdle unchanged."
        ),
        "EALS-033": (
            "A microglial C9orf72-SMCR8 RAB5 GAP preprint restraining RAB27A sEV release "
            "(DOI:10.64898/2026.12.08.771807; primary ARF GAP with ~10x weaker RAB8A in Su 2020/2021 PMID:32848248/PMID:34145292 vs RAB8A/11A GAP in Tang 2020 PMID:32303654) "
            "flags sporadic sEV confounding; WRAP AAIC 2026 conference abstract (PMID:43184217; 32/112 [28.6%] "
            "at-risk participants ever CSF HDGFL2 positive across 68/256 samples) adds a LATE/AD TDP-43 co-pathology specificity firewall alongside "
            "Cas12a (PMID:43190383) and dCas9-Dnmt3a (DOI:10.64898/2026.12.11.773356, preprint) C9-editing watches."
        ),
        "EALS-043": (
            "Research Square rs-11909606 (DOI:10.21203/rs.3.rs-11909606/v1, preprint, n=15) is a zero-new-donor "
            "secondary reanalysis, and Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) is gated behind an ocular-surface "
            "reverse-causation firewall."
        ),
        "EALS-044": (
            "Research Square rs-11909606 (DOI:10.21203/rs.3.rs-11909606/v1, preprint, n=15) is a zero-new-donor "
            "secondary reanalysis, unique DIA-NN protein group Q8N608 is verified in Dellar 2024 CSF, and "
            "Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) stays behind an ocular-surface reverse-causation firewall."
        ),
        "EALS-045": (
            "Tear NULISA (PMID:43166386, PMC13885121 CC BY 4.0) stays gated behind an ocular-surface and bulbar "
            "reverse-causation firewall relative to CSF CFL1."
        ),
        "EALS-047": (
            "Peer-reviewed MERIDIAN Phase 2 C3 futility (Maragakis Dec 2026, PMID:43183117; N=249: 169 active vs "
            "80 placebo) reinforces both CNS exposure requirements and protective-clearance bounds on parked "
            "Tier 4 EALS-047 (aligned symmetrically with EALS-018)."
        ),
        "EALS-053": (
            "Cryo-EM PDB 23QZ C92 (Banerjee 2026 PMID:42336656) is a proton-channel-blocking STING agonist "
            "(opposite in polarity to cGAS inhibition), while PFN1-regulated cGAS-STING ER-phagy "
            "(DOI:10.64898/2026.12.10.773009, preprint; polarity unproven since SN-011 viability was untested "
            "in mouse CAD/MDA-MB-231 cells, 0 human neurons) marks an unresolved mechanistic boundary."
        ),
        "EALS-055": (
            "Kanagawa et al. 2026 (PMID:43166555) WRC partner NCKAP1 (DepMap -0.4662; 0 Brown cryptic junctions) "
            "routes strictly as an obligate subunit companion alongside van Zuiden Nature 2026 (PMID:43199574)."
        ),
        "EALS-057": (
            "Corti et al. Brain 2026 (PMID:43150867) is classified strictly as a narrative review article "
            "(zero independent primary-data impact on tier or hurdles)."
        ),
        "EALS-058": (
            "Cryo-EM PDB 23QZ C92 proton-channel-blocking STING agonist (Banerjee 2026 PMID:42336656), "
            "PFN1-regulated cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009, preprint; polarity unproven "
            "without SN-011 viability testing in human neurons), and UBQLN2 "
            "mtDNA mitophagy (DOI:10.64898/2026.12.11.773339, preprint) tighten the neuron-versus-microglia TBK1 "
            "autophagy-inflammation polarity boundary."
        ),
    }
    if acc_id in p_add:
        proves = f"{proves} {p_add[acc_id]}"
    if acc_id in d_add:
        disproves = f"{disproves} {d_add[acc_id]}"
    return proves, disproves


def _apply_v2192_dossier_updates(acc_id: str, proves: str, disproves: str) -> tuple[str, str]:
    """Synchronize non-commercial primary full-text and empirical cohort guardrails across active cards."""
    p_add: dict[str, str] = {
        "EALS-022": (
            "In immortalized lines (0 human motor neurons), Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, "
            "preprint) show endogenous Hsp70 is absent from HERV-K RNA nuclear pTDP-43 spheres (PETANS) while "
            "50 uM Hsp70 inhibitor VER155008 increases PETANS +56% (p<0.05), consistent with chaperone opposition."
        ),
        "EALS-036": (
            "van Dijk 2026 (DOI:10.64898/2026.08.07.743523, preprint; 140 donors across 4 cortical snRNA "
            "cohorts) validates PTPRT downregulation across all 6 cortical and cellular TDP-43 models alongside "
            "STMN2-CE+ nuclei (exploratory >=3 nuclei/donor floor) even as case-control DEG Jaccard drops to 0.00-0.02."
        ),
    }
    d_add: dict[str, str] = {
        "EALS-001": (
            "Dattilo 2026 (DOI:10.64898/2026.09.17.752342, preprint; Trace Neuroscience COI) reports 0.99 AUC "
            "for a 4-marker postmortem FTD frontal-cortex TaqMan panel (0 ALS spinal cords, 0 antemortem CSF) "
            "and slow cryptic circular UNC13A (c-circUNC13A) washout (80% retained 24 h after TDP-43 rescue "
            "vs. 40% for linear cryptic exon, though UNC13A ASOs reduce c-circUNC13A by up to 80%), defining "
            "a kinetic PD bound for NCT07674667."
        ),
        "EALS-002": (
            "Barbar 2026 (PMID:42926506, preprint) shows SLC25A51 mitochondrial NAD+ rescue fails after "
            "complete axotomy while rescuing hypomorphic Nmnat2 neuropathy, defining a residual-NMNAT2 "
            "threshold; Zhang 2024 (DOI:10.1101/2024.09.04.611121, preprint) ties TDP-43 K82 acetylation to "
            "STMN2 truncation at 20 nM bortezomib (BTZ) cytotoxicity with 0 lysine acetyltransferase or "
            "deacetylase (KAT/KDAC) enzyme identified."
        ),
        "EALS-007": (
            "Talukder & Kaplan 2026 (DOI:10.64898/2026.10.01.756029, preprint) report ~60% cerebellar tissue "
            "leakage and Spearman r=0.041 across 1,254 NYGC cervical sQTL lead SNPs in zero-shot PyTorch "
            "AlphaGenome (qualified by un-fine-mapped LD proxies), reinforcing direct primary human endothelial "
            "RNA verification."
        ),
        "EALS-017": (
            "Strange 2026 (DOI:10.64898/2026.11.18.26368465, preprint) separates NfL rate from muscle-derived "
            "circulating gelsolin (GSN) blood stage (Sheffield 68-protein stage score LRT P=0.089 over "
            "clinical+NfL; Oxford/Tel Aviv duplicate Klimovski 2026; non-significant in UKB pre-symptomatic "
            "plasma p=0.610, Trautwig CSF p=0.619, NEALS longitudinal CSF [n=14, 52 visits] permutation "
            "p=0.348, and opposite-sign elevated in unpooled Dellar Oxford CSF +0.115 p=0.0175); Zhao 2026 "
            "(DOI:10.64898/2026.11.19.26368520, preprint; NYGC 0 new donors) shows RNAAgeCalc CHIT1 (-4.33) "
            "artifactually lowers bulk spinal ALS clock age."
        ),
        "EALS-019": (
            "Full-text review of Lindamood 2026 (DOI:10.64898/2026.12.10.773009, preprint; mouse CAD KO and "
            "human MDA-MB-231 iKO, 0 human neurons) shows SN-011 STING blockade was never tested on viability "
            "or aggregation alongside blunted UPR/ATF4 (NES=-1.92), leaving PFN1 STING ER-phagy polarity unproven."
        ),
        "EALS-020": (
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) shows NH4Cl lysosomal alkalinization "
            "increases extracellular dipeptide-repeat (DPR) polyGA, p62, and LC3 release in NSC-34 cells, "
            "sharpening secretory DPR checks; Saravanan 2026 (DOI:10.64898/2026.11.30.26368931, preprint) "
            "ranks FIG4 c.1434G>A in silico among synonymous variants of uncertain significance (VUS)."
        ),
        "EALS-023": (
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint; Drosophila G4C2-36R) corroborates "
            "protective Ykt6 polarity (knockdown enhances eye necrosis) while separating opposing secretory "
            "R-SNARE comparator Sec22 and Rab8 knockdowns that suppress dipeptide-repeat (DPR) egress."
        ),
        "EALS-030": (
            "Barbar 2026 (PMID:42926506, preprint) shows SLC25A51 overexpression preserves axonal NAD+ "
            "despite sustained SARM1 catalytic activity (cADPR unchanged, p=0.87) in chronic hypomorphic "
            "Nmnat2 neuropathy mice (non-ALS; pending patent COI), fails complete axotomy, and requires "
            "GAPDH glycolytic flux."
        ),
        "EALS-031": (
            "In Dhawka 2025/2026 v2 peripheral blood CyTOF (DOI:10.1101/2025.08.26.672381, preprint; identical "
            "to Zenodo 21287609 with 8 numeric ID collisions and 0 new donors), 0/29 PBMC populations pass "
            "donor-level MWU BH-FDR < 0.05 (Treg BH-FDR q=0.554; fast-vs-non-fast minimum q=0.764; "
            "200-permutation null AUC=0.493 [95th percentile 0.730]), while blood-stage gelsolin in Strange "
            "2026 (DOI:10.64898/2026.11.18.26368465, preprint) diverges from CSF (NEALS longitudinal CSF "
            "[n=14, 52 visits] permutation p=0.348; unpooled Dellar Oxford CSF +0.115, p=0.0175)."
        ),
        "EALS-033": (
            "Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, preprint; immortalized lines, 0 human motor "
            "neurons) report non-RT HERV-K RNA toxicity in which cis primer-binding-site (PBS) deletion "
            "increased nuclear pTDP-43 spheres (PETANS) while RNA-degrading Dicer-substrate siRNAs (DsiRNAs) "
            "suppressed them without testing any pharmacological NRTI, framing a direct human iPSC-MN "
            "NRTI-versus-DsiRNA test; Roychowdhury 2026 (DOI:10.64898/2026.11.20.26368383, preprint) notes "
            "1/73 (1.37%) C9orf72 prevalence in North Indian ALS (0 controls)."
        ),
        "EALS-034": (
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) shows early Atg1/5/7/8a RNAi suppresses "
            "Drosophila G4C2-36R dipeptide-repeat (DPR) secretion toxicity, yet Atg7 knockdown impairs "
            "healthy G4C2-3R control climbing and late-stage Atg1 sign reversal tightens therapeutic window "
            "bounds on ATG4B modulation."
        ),
        "EALS-035": (
            "van Dijk 2026 (DOI:10.64898/2026.08.07.743523, preprint; 140 donors across 4 cortical snRNA "
            "cohorts) detects the KALRN cryptic junction (chr3:124701255-124702038) in controls with null "
            "cortical ALS enrichment (P=0.31 Pineda, 0.49 Bonsall, 0.39 Li), adding a cortical specificity "
            "check alongside spinal motor-neuron evaluations."
        ),
        "EALS-039": (
            "Barbar 2026 (PMID:42926506, preprint; non-ALS hypomorphic Nmnat2 neuropathy mice) shows axonal "
            "resilience from mitochondrial NAD+ import (SLC25A51) depends on intact GAPDH glycolytic flux, "
            "reinforcing metabolic coupling between glycolysis and axonal NAD+ buffering."
        ),
        "EALS-049": (
            "Chang & Dubnau 2026 (DOI:10.64898/2026.11.16.767080, preprint; immortalized lines, 0 human motor "
            "neurons) show non-coding HERV-K LTR R-domain RNA nucleates nuclear pTDP-43 spheres (PETANS) that "
            "increase after cis primer-binding-site (PBS) deletion and drop with RNA-degrading DsiRNAs "
            "(no integrase or RT inhibitor tested), underscoring that integrase blockade does not clear "
            "existing HERV-K RNA transcripts."
        ),
        "EALS-053": (
            "Liu 2026 (PMID:41809005, preprint) separates undisclosed-structure human SS-1386 (10 uM, 1 "
            "donor/mutation) from mouse TDI-6570 (150 mg/kg, null in SOD1-G93A, Q331K obesity rotarod "
            "confounder; i.i.d. shared-reference null r=-0.496, dual p<0.05 r=-0.940 vs independent r=0.016; "
            "STING-independent CTSD untested in STING1-/-); Aybar-Torres & Jin 2026 "
            "(DOI:10.64898/2026.09.04.749500, preprint) document 51.61% Native American HAQ/HAQ (AFR 0/801 "
            "neutral Hardy-Weinberg equilibrium P=0.949; 40.1% AQ), mandating pan-ancestry HAQ/AQ genotyping "
            "and DNA-virus surveillance."
        ),
        "EALS-054": (
            "Barbar 2026 (PMID:42926506, preprint; non-ALS hypomorphic Nmnat2 neuropathy mice) shows "
            "mitochondrial NAD+ importer SLC25A51 fails complete axotomy and requires residual NMNAT2 "
            "and GAPDH flux (0/3 admission criteria), contrasting mechanistically with NMN-bypassing "
            "Preiss-Handler NADSYN1 synthesis."
        ),
        "EALS-057": (
            "Saravanan 2026 (DOI:10.64898/2026.11.30.26368931, preprint; 344 MANE Select synonymous variants "
            "of uncertain significance [VUS]) finds 0/65 NYGC allele-specific expression (ASE) tests surviving "
            "FDR (NEK1 c.642G>A n=1, q=0.20; HEK293T minigene -34.8 pp), yet shows <=25-nt internal exon "
            "boundary depletion in gnomAD v4 even at SpliceAI<0.2 (P=0.023), refining NEK1 variant triage."
        ),
        "EALS-058": (
            "Liu 2026 (PMID:41809005, preprint) shows SS-1386 lowers herring-testes DNA (HT-DNA)-stimulated "
            "microglial pTBK1 Ser172, requiring direct basal neuronal TBK1 substrate (pOPTN-S177/p62-S403) "
            "verification rather than inferring neuronal haploinsufficiency toxicity from stimulated microglia."
        ),
        "EALS-062": (
            "Smeele 2026 (DOI:10.64898/2026.11.09.765393, preprint) documents 20-40% presymptomatic Mitf "
            "and v-ATPase loss before motor decline in Drosophila G4C2-36R; presymptomatic valproate rescue "
            "contrasts with human ALS clinical futility in Piepers 2009 (PMID:19743466, NCT00136110; "
            "165 CT.gov enrolled / n=163 analyzed)."
        ),
    }
    if acc_id in p_add:
        proves = f"{proves} {p_add[acc_id]}"
    if acc_id in d_add:
        disproves = f"{disproves} {d_add[acc_id]}"
    return proves, disproves


def _apply_v2193_dossier_updates(acc_id: str, proves: str, disproves: str) -> tuple[str, str]:
    """Synchronize active clinical-trial, paralog-selectivity, and unbound CNS PK-PD guardrails."""
    d_add: dict[str, str] = {
        "EALS-031": (
            "Completed 4-week ALS Phase 2a fingolimod trial NCT01786174 (Berry 2017 PMID:28662296; "
            "N=30 randomized, 28 analyzed; 0/18 vs 0/10 SAEs; Weeks 0-4 ALSFRS-R MDE80=2.52 pts/4wk unproven) "
            "shows a whole-blood PAXgene FOXP3/CD3E FC ratio=0.875 (0.196/0.224) lymphoid-sequestration "
            "artifact orthogonal to active Treg expansion, alongside EXPAND SPMS NCT01665144 (PMID:29576505, "
            "erratum PMID:30496099; non-relapsing HR=0.87, T25W p=0.44), PDB 7EVY/7EW1 (PMID:34526663), and "
            "NYGC spinal S1PR5 collapse on mature-myelin MOG (Lumbar p=0.546, Cervical p=0.619). "
            "Fc-silenced non-depleting anti-CD40LG tegoprubart (NCT04322149, PMID:39480764; 0 CSF/BBB "
            "sampling) and opposite-polarity non-depleting 4-class/5-drug anti-CD25 basiliximab "
            "(NCT01884571, PMID:29308669) are distinct from B-cell-depleting rituximab (DRKS00030948, "
            "PMID:42902402) and are tracked beside frexalimab Phase 3 nrSPMS NCT06141486 (RMS "
            "PMID:38354138) and anti-CD40 Fab agonist cliffs (PDB 6PE8/6PE9, PMID:31382872)."
        ),
        "EALS-058": (
            "UK-MNDRI and CervoMed announced selection of oral p38-alpha inhibitor neflamapimod "
            "(VX-745) for EXPERTS-ALS (ISRCTN15525855; live ISRCTN XML lag noted as of Dec 2026; "
            "VIP AD NCT03435861 PMID:41287056 CSF GFAP/sTREM2/pleocytosis; PDB 9Z3L zunsemetinib "
            "PMID:43095974); because p38-alpha/MK2 blockade lowers TNF-alpha synthesis while removing "
            "the inhibitory MK2 brake on RIPK1 (Menon 2017 PMID:28920954) parallel to TBK1, TBK1/OPTN "
            "carrier genotyping remains an unproven clinical monitoring watch."
        ),
        "EALS-004": (
            "In NYGC postmortem spinal cord adjusted for AQP4 (testing per-astrocyte shifts beyond "
            "unadjusted bulk homogenate), pre-readout Acacia digoxin (NCT07047209; Gallardo 2014 "
            "PMID:25344630; Iyer 2023 PMID:38015828; Ruegsegger 2016 PMID:26619836; PDB 9WAJ "
            "PMID:42377349; PDB 9ROG PMID:42669691) target ATP1A2 is null (Lumbar p=0.535, Cervical "
            "p=0.544) while astrocytic EAAT2 (SLC1A2) shows per-astrocyte spinal loss (Lumbar "
            "p=0.011, Cervical beta=-0.516, p=8.6e-4)."
        ),
    }
    if acc_id in d_add:
        disproves = f"{disproves} {d_add[acc_id]}"
    return proves, disproves


def build_summary_dossiers(
    port_rows: list[dict[str, str]],
    cdec_rows: list[dict[str, str]],
    p3b_rows: list[dict[str, str]],
    liv_rows: list[dict[str, str]] | None = None,
) -> dict[str, dict[str, str]]:
    cdec_map = {r["carbon_id"]: r for r in cdec_rows}
    p3b_map = {
        **{r["denovo_id"]: r for r in p3b_rows},
        **{r["living_id"]: r for r in (liv_rows or [])},
    }
    port_ids = {r["portfolio_id"] for r in port_rows}
    assert set(CANDIDATE_HYPOTHESES) == port_ids, (
        f"CANDIDATE_HYPOTHESES mismatch: missing={port_ids - set(CANDIDATE_HYPOTHESES)}, extra={set(CANDIDATE_HYPOTHESES) - port_ids}"
    )
    edges_map, _, _ = build_edges_and_lenses(port_rows)
    out: dict[str, dict[str, str]] = {}

    for r in port_rows:
        pid = r["portfolio_id"]
        hyp = clean_prose(CANDIDATE_HYPOTHESES[pid])
        if pid in cdec_map:
            cd = cdec_map[pid]
            causal_lbl, causal_det = _humanize_causal(cd["causal_vs_reactive_assessment"])
            verdict = clean_prose(cd["factual_justification"])
            proves = clean_prose(cd["evidence_proves_hypothesis"])
            disproves = clean_prose(cd["evidence_disproves_hypothesis"])
            sub = causal_det if causal_det else causal_lbl
            if pid == "C019":
                verdict = (
                    "EALS-019 evaluates two distinct TYK2/JAK1 approaches (4 open hurdles in Tier 4 Parked Watchlist). Oral baricitinib (2-4 mg daily, CHEMBL2105759) is "
                    "excluded on human CNS PK and safety limits: ALS CSF reaches 3.804 nM versus ~35-50 nM cellular IC50, "
                    "peripheral TPO-JAK2 occupancy reaches 90.0% (modeled estimate), and FDA labeling carries a thrombosis boxed warning. "
                    "Open-label NADALS recorded 1 PE SAE, 1 Hypersensitivity SAE, 1 DVT AE (binomial p=0.087 for k=1 if "
                    "concurrent DVT+PE in 1 patient, or p=0.0035 for k=2 if 2 distinct patients), 4/9 (44%) non-completion, "
                    "flat CSF NfL/CCL2, null Dellar CSF CXCL10 (plate-adjusted p=0.643), and null Ruf neuronal ISGs. "
                    "Untested brain-penetrant, JAK2-sparing TYK2-selective versus dual TYK2/JAK1 inhibitors (such as BHV-8000, Parkinson-only in "
                    "NCT06976268 with 0 ALS trials as of Dec 2026) remain parked on the Tier 4 Watchlist gated on a mandatory "
                    "JAK1-knockdown VCAM1+ reactive-astrocyte induction counter-screen (Leng 2022, PMID:36303069) and Sakai 2026 "
                    "(PMID:42834122) neuronal TBK1-IFN-beta-PSMB8 monomeric TDP-43 turnover."
                )
            elif pid == "C022":
                proves = (
                    f"{proves} Lead Pass-Clean Intron-9 ISS/IPA-competition Window #1 "
                    "chr2:219285574-219285591(+) (max AVI=24.58, CLIP-free, WT AlphaGenome v1 neutral -0.07% mean / -2.79% worst, "
                    "modeled estimate; Ruf 2026 TDP-43-low LINC00507+ excitatory neurons -0.234 p=0.0244)."
                )
            elif pid == "C023":
                disproves = (
                    f"{disproves} Genetic safety/polarity constraint: homozygous YKT6 p.Y64C causes human "
                    "neurodevelopmental disorder with optic atrophy (while homozygous p.Y185C causes severe "
                    "developmental delay and progressive infantile liver disease; both partial LoF disrupting "
                    "autophagic flux, PMID:38522068) atop DepMap Chronos=-1.546 (25Q3, PNS=-1.490; -1.5425 across "
                    "1,258 lines), strictly contraindicating inhibition and scoping EALS-023 to autophagy-fusion "
                    "restoration / WT rescue. Raw-only Spiteri 2025 PXD062542 (0 processed human TMT tables, "
                    "Subject 6 leverage 0.99209) is excluded from evidence grading (leaving Miedema "
                    "+0.261, q=4.08e-4 as the sole bulk cortical protein rise)."
                )
            elif pid == "C015":
                disproves = (
                    f"{disproves} DESeq2 non-MT Visium shows motor cortex Layer 5 SCFD1 is null (+0.015, p=0.729), "
                    "Feneberg refutes solubility sequestration (soluble -0.321 and insoluble -0.332 cortex both depleted), "
                    "raw-only Spiteri 2025 PXD062542 (0 processed human TMT tables; Subject 6 PMI=655h leverage 0.99209) is quarantined, "
                    "and matched-bank Munich BA6 SCFD1 is a non-significant trend (n=79, beta=+0.1095, p=0.0862). "
                    "Wingo 2025 brain cis-pQTLs (PMID:40921788) add SCFD1 PWAS/SMR (Z=+7.7532, FDR=3.34e-11, SMR beta=+0.13145, "
                    "HEIDI p=0.6269; rs7154847 vs. rs229243 EUR r2=0.8929; ALS-vs-SCZ core PP.H1=0.69893, PP.H4=0.17929), "
                    "sustaining a three-way chr14q12 impasse alongside G2E3 (Bryois Exc PP.H4=0.91086, Hop 2026 p=0.0127) and "
                    "ARHGAP5 (Hop p=0.00105). Between rs229243 and rs10142331, cross-ancestry LD drops from "
                    "European r2=0.895 to African r2=0.2361, yet shared lead rs10142331 retains opposite cortical signs for SCFD1 and G2E3. "
                    "G2E3 spinal eQTL fails the initial cis-eQTL FDR threshold in both cervical (q=0.5112) and lumbar (q=0.1997) cord, and "
                    "G2E3 protein is detected in 0/6 untargeted shotgun proteomics cohorts (mass-spectrometry detectability ceiling), "
                    "and unquantified healthy cortical sorted-nuclei (FANS) Iso-Seq (10.5281/zenodo.20301473, 8 tracks: 5 OFC + 3 DLPFC) "
                    "detects SCFD1 in 8 of 8 populations, G2E3 in 4 of 4 glial versus 1 of 4 neuronal populations, and ARHGAP5 in 3 of 8, "
                    "leaving chr14q12 in Tier 3 with non-Alu 67-bp G2E3 SSO chr14:30564019-30564085 deferred pending targeted PRM-MS or "
                    "IP-immunoblot plus paired CRISPRi/CRISPRa dissection. "
                    "Zero full-length GENCODE v46 G2E3 coding transcripts bypass the Intron-1 cryptic exon, yet inclusion paradoxically drops from 38.3% to 3.2% under TDP-43+XRN1+UPF1 triple knockdown versus 30.6% under UPF1/SMG6 double knockdown (Sinha 2025 PMID:40667039; Zeng 2025 PMID:40672339). "
                    "Both NMD-inhibition preprints also trigger a 1.94x-2.02x TARDBP knockdown-depth parity alert alongside nominal Hop 2026 G2E3 exome burden (P=0.0127, URV OR=1.695; PMID:41917433)."
                )
        else:
            pb = p3b_map[pid]
            causal_lbl, _ = _humanize_causal(pb["causal_vs_reactive_assessment"])
            sub = causal_lbl if pid.startswith("L") else clean_prose(pb["mechanism_summary"])
            just = clean_prose(pb["factual_justification"])
            if pid == "L09":
                just = just.replace(
                    "12h NTR saturated at 0.970 to 0.955, decay rate unresolvable at 12h",
                    "12h NTR saturated at 0.970 to 0.955; early 1h/4h kinetics resolved in RUN-P4-043",
                )
            if pid == "DN-12":
                proves, _ = _split_top_level_dn(just)
                disproves = (
                    "- Essentiality & Phospho-Inactivation: Cellularly pan-essential across dividing human lines (DepMap p10 Chronos = -1.3534; gnomAD v4.1.1 MANE ENST00000308162 LOEUF = 0.387, pLI = 0.993, mis_z = 4.02), while postmortem sporadic ALS spinal motor neurons show LIMK1-associated Ser3-cofilin hyperphosphorylation/inactivation and experimental models link CFL1 loss/inactivation to TDP-43 aggregation (Jagaraj et al. 2026 Brain PMID:41804798; opposite in phosphorylation state to dephosphorylated cofilin rods).\n"
                    "- Clinical ROCK1/2 Comparator, PD Plasma EV Overlap & Assay Requirements: Upstream ROCK1/2 blockade (Fasudil, which de-represses CFL1) showed no clinical separation in Phase 2a ROCK-ALS (NCT03792490, N = 120, PMID:39424560) or Bye 2025 (p = 0.209). Across the UK AMBRoSIA/Oxford CSF network, unpooling PXD051859 mutation-negative healthy controls (n=39) shifts CFL1 from 0 of 2 to 1 of 2 UK cohorts (+0.1724, p=0.00860, BH-FDR=0.0358; null in Sheffield Pham 2025 PMID:40624572 p=0.733), whereas Oxford Dellar 2024 (PMID:38087504, paralog-ambiguous CFL1;CFL2, cytosolic lysis rho=+0.6854) and Phase 3 VALOR tofersen CSF (PMID:41850233, +41.83%, BH-FDR=0.0949) track leukocyte/cytosolic lysis. Separately, Chandran et al. 2026 (Ann Neurol, PMID:42677823) reported total plasma EV-CFL1 is elevated in Parkinson's disease versus healthy controls (AUC=0.87) and progressive supranuclear palsy (AUC=0.914, with ALS specificity testing) while separately reporting CFL1 enrichment in L1CAM+ EVs; although plasma EV-CFL1 is analytically distinct from total CSF AQUA PRM-MS, a Parkinson's/synucleinopathy specificity counter-screen is required alongside atraumatic-LP hemolysis/platelet QC (PMID:31566909), phosphatase-stabilized pSer3-CFL1:total CFL1 assays, and incremental prognostic value beyond NfL and pNfH."
                )
            elif pid == "DN-15":
                proves = "Bye 2025 iPSC-MN screen Rank #13/107 at 2.5 uM (+0.8992d across 16 sALS lines, nominal p=0.0143, sub-FDR=0.0695) and presynaptic Na+ channel hyperexcitability rationale."
                disproves = (
                    "- Direct Human ALS Lamotrigine Trials: Although Eisen et al. 1993 (PMID:7906190, 100 mg/d, N=67, D=12 deaths) was individually underpowered for survival, high-dose Ryberg et al. 2003 (PMID:12807386, 300 mg/d paired double-blind crossover across N=30 completers with serial LPs measuring CSF lamotrigine, glutamate, aspartate, and BCAAs; exact randomized N and numerical CSF concentration table require paywalled full text) found no significant human CSF amino-acid reduction or clinical benefit across 4 scales.\n"
                    "- Comparator Na+ Channel Trials & Safety: Neither mexiletine (Weiss et al. 2016 PMID:26911633, N=60 12-wk trial: reduced muscle cramp frequency p=0.047/0.002 and intensity p=0.005 without slowing ALSFRS-R or SVC decline) nor flecainide (FANS Park et al. 2015 PMID:26844270 / PMC4703720, N=54 32-wk trial: primary ALSFRS-R slope p=0.50 despite less secondary neurophysiological-index decline [p=0.02]) slowed ALSFRS-R decline, and FDA SJS/TEN plus cardiac NaV1.5 warnings weigh against these tested oral regimens (without establishing class-wide futility across all Na+ channel modulators)."
                )
            elif pid == "DN-16":
                proves = "Open-label Phase 2a LIGHTHOUSE safety/tolerability in unstratified sporadic ALS (NCT02868580, Gold et al. 2019 PMID:31284774, N=40 treated / 35 completers), Bye 2025 nominal 2.5 uM readout (+0.7458d, p=0.0431), and O'Neill 2025 retrotransposon-active cortical ALS-TE subtype biology."
                disproves = (
                    "- Phase 3 LIGHTHOUSE II Futility: NCT05193994 (N=419, 2:1 fixed-dose three-drug Triumeq [dolutegravir 50 mg + abacavir 600 mg + lamivudine 300 mg] vs placebo in unstratified ALS) stopped early at planned interim analysis for survival futility (announced 2025-04-05; registry completion 2025-06-30; applies to fixed-dose Triumeq and does not isolate dolutegravir alone).\n"
                    "- Single-Agent CSF Exposure & Mechanism: Week-16 measured total human HIV CSF dolutegravir (9.5-42.9 nM, median 31.0 nM; Letendre et al. 2014 PMID:24944232) sits 58-263x below nominal 2.5 uM (modeled free fraction lower still), and autonomous human LINE-1 encodes zero integrase (preserving nanomolar LINE-1 ORF2p RT inhibition in EALS-033 Censavudine)."
                )
            elif pid == "DN-17":
                proves = "Bye 2025 iPSC-MN screen Rank #12/107 at 2.5 uM (+0.9458d across 15 sALS lines, nominal p=0.02013, Wilcoxon p=0.00671), underpowered subcutaneous NAC survival signals in Louwerse et al. 1995 (PMID:7763202, 50 mg/kg/d SC, N=110: overall HR=0.74 [95% CI 0.41-1.33], p=0.31; limb-onset HR=0.50 [0.24-1.04], p=0.06), and high-dose oral NAC human CSF penetration (70 mg/kg BID reaching 9.26 +/- 1.62 uM CSF NAC, p<0.001, Katz et al. 2015 PMID:25765302)."
                disproves = (
                    "- Media Buffering Caveat: Misses 107-drug screen FDR (FDR=0.09364), where 2.5 uM reactive thiol can buffer extracellular media cystine/ROS independently of neuronal glutathione synthesis.\n"
                    "- Low-Dose Oral Bioavailability Gap: Phase 2 NCT07414212 (N=90, recruiting as of Dec 2026) co-administers 600 mg/d effervescent NAC with 1,800 mg/d EH301 (1,500 mg NR + 300 mg PTER) + riluzole (5.83x lower mass than 3,500 mg/d SC at 70 kg; ALSUntangled #82 PMID:41777232), and oral NAC undergoes ~90-94% first-pass gut/hepatic deacetylation vs neutral BBB-permeable N-acetylcysteine amide (NACA/AD4). Redox-assay QC flags thiol auto-oxidation and sample-collection artifacts (PMID:23928499; PMID:37034095; PMID:36840949): raw reconstruction of Sheffield CSF (Pham 2025 PMID:40624572) shows 0 Visit 1 / 0 longitudinal and 3 more-reduced Visit 2 cysteine sites, baseline delayed-thiol oxidation (healthy-control GSSG/GSH=1.60), and collapse of all three glutathione-duration regressions on one 79-month survivor (Cook's D=3.381 to 6.673, leave-one-donor-out p=0.689, 0.905, and 0.408). Oxidation-invariant total GSH elevation (1.33-1.50x) argues against simple bulk CSF cysteine depletion, while elevated GSSG (1.54-2.0x; reduced GSH p=0.941) remains confounded by ex vivo auto-oxidation, requiring immediate bedside-NEM trapping."
                )
            elif pid == "DN-18":
                proves = "Bye 2025 iPSC-MN screen Rank #19/107 at 2.5 uM (+0.7430d across 16 sALS lines, nominal p=0.04951) and mitochondrial Complex I-III electron-transport rationale."
                disproves = (
                    "- Screen & Absorption Limits: Missed 107-drug screen FDR (FDR=0.1827; cLogP ~19.4 colloid dispersion in lipoprotein-free media), and oral GI absorption saturated between 1,800 and 2,700 mg/d in Phase II QALS (Table 2; PMID:16344537).\n"
                    "- Randomized Phase II QALS Futility: In NCT00243932 (Kaufmann et al. 2009 PMID:19743457, PMC2854625 Table 3, N=185 total / Stage 2 n=150 at 2,700 mg/d vs placebo), primary p=0.14 (8.80 [SD 7.34] vs 9.44 [SD 8.82]) reflected 1 Month-9 CoQ10 death vs 5 placebo deaths imputed as total ALSFRS-R=0, prespecified death=16 sensitivity crossed formal futility (8.52 vs 8.37, p=0.025 < 0.10; 13/17 death scores futile; linear slope p=0.097), and secondary endpoints were null."
                )
            elif pid == "DN-19":
                proves = "Bye 2025 iPSC-MN screen Rank #20/107 at 2.5 uM (+0.7117d survival shift across 16 sALS lines, unadjusted paired p=0.04190) and randomized double-blind 4-dose Phase 1 tolerability up to 15 g BID (30 g/d) oral dosing vs historical controls (NCT01835782 N=20, Levine et al. 2017 PMID:27589995; motivated historically by Cox/Dunlop BMAA-displacement rationale)."
                disproves = (
                    "- Basal Media Dilution & Uncontrolled Trial History: Fixed 2.5 uM library addition increases L-serine molar concentration by only +0.625% atop ~400 uM basal BrainPhys/DMEM-F12 L-serine and misses 107-drug FDR (FDR=0.17067). Zero placebo-controlled sporadic ALS efficacy RCTs have completed as of Dec 2026 (randomized blinded 4-dose Ph1 NCT01835782 used historical controls; open-label NCT03580616 N=43 terminated for IRB noncompliance; historical BMAA rationale remains unconfirmed in sporadic ALS).\n"
                    "- Monogenic SPTLC1/SPTLC2 Safeguard: Specific rare SPTLC1/SPTLC2 GoF ALS variants overproduce canonical C18-C22 sphingolipids under ORMDL feedback loss, supporting a proposed prospective genetic/sphingolipid screening safeguard (PMID:34059824; PMID:43025655; intrathecal SPTLC1 ASO LTX-002 NCT07660614)."
                )
            else:
                proves, disproves = _split_top_level_dn(just)
            verdict = DN_VERDICT_HEADLINES[pid].format(rk=r["unified_rank"], n_port=len(port_rows))

        acc_id = r.get("accession_id") or legacy_to_accession(pid)
        verdict = structure_dossier_card(acc_id, "verdict", verdict)
        proves = structure_dossier_card(acc_id, "proves", proves)
        disproves = structure_dossier_card(acc_id, "disproves", disproves)
        verdict = sanitize_public_prose(re.sub(r"\bReclassified as\b", "Classified as", verdict)).replace("subunit subunit", "subunit")
        disproves = re.sub(r"\bStepped down across 4 hurdles:", "Constrained by 4 open hurdles:", disproves, flags=re.I)
        disproves = re.sub(r"\bRecalibrated to Tier 3 Exploratory Discovery across 3 motor-ALS hurdles:", "Constrained across 3 motor-ALS hurdles:", disproves, flags=re.I)
        if acc_id == "EALS-017":
            sub = "Candidate Microglial Chitinase & Lysosomal CSF Staging Panel (Not an Inhibition Target)"
            verdict = verdict.replace(
                "- Why Inhibiting This Axis Fails Target Criteria: homozygous",
                "- Why Inhibiting This Axis Fails Target Criteria: Homozygous",
            )
            disproves = (
                f"{disproves}\n- Neuronal Chitinase Overlap, Native Peptidomics & VALOR GPNMB Induction: "
                "Single-nucleus M1 RNA-seq across 98,522 nuclei confirms neuronal alongside glial CHIT1 and CHI3L1 "
                "expression correlating with NfL/pNfH (r=0.71-0.75; PMID:41762671). Ulm/DZNE CSF native peptidomics "
                "detects zero endogenous CHIT1 peptides across 59 donors (PXD062419, PMID:40681694), and isogenic "
                "VCP iPSC microglia show opposite-sign GPNMB shifts (PXD057586, PMID:39593143). In Phase 3 VALOR "
                "SOD1-ALS tofersen CSF proteomics (Guise 2026 PMID:41850233, NCT02623699), CSF GPNMB rises independently "
                "of CSF white blood cell count (4.62x by TMT-MS3; 3.03x [95% CI 2.30-3.99] by Part C ELISA vs. an "
                "intrathecal vehicle placebo [no control ASO]). Baseline GPNMB correlated with plasma NfL (Spearman r=0.65), yet "
                "tofersen shifted GPNMB and NfL in opposite directions with no within-arm correlation in change, "
                "supporting reactive microglial and lysosomal biology rather than a therapeutic inhibition target "
                "(with SOD1-lowering vs. phosphorothioate ASO lysosomal processing unresolved under vehicle placebo)."
            )
        elif acc_id == "EALS-010":
            disproves = disproves.replace(
                "closed the 16 mg/d ropinirole arm on Oct 6, 2026 for blood-NfL biomarker futility.",
                "closed the 16 mg/d ropinirole arm on 6 Oct 2026 (alongside metformin and nifedipine on 4 Aug 2026 per live UK ISRCTN XML) for Phase 2a blood-NfL futility.",
            )
        elif acc_id == "EALS-015":
            sub = "Opposite-Direction Motor-Neuron vs. Microglial SCFD1 Regulation at chr14q12"
        elif acc_id == "EALS-043":
            sub = "Inactive Kv4.2 Auxiliary Subunit · Candidate CSF Attrition Marker"
            disproves = (
                f"{disproves}\n- UK AMBRoSIA/Oxford Network vs. US NEALS Replication: Across the UK AMBRoSIA/Oxford "
                "CSF network, DPP6 replicates in 1 of 3 UK cohorts (Sheffield Pham 2025 PMID:40624572 Visit 1 "
                "-0.3495, p=0.0421, with follow-up dropouts showing lower baseline DPP6 than completers at -0.5419; "
                "null in Oxford Dellar 2024 PMID:38087504 p=0.806 and PXD051859 mutation-negative controls n=39 "
                "p=0.689). In US NEALS PXD035026 (PMID:37646115), the clean single-injection fixed-effects "
                "longitudinal slope (n=52, -0.125, BH-FDR=0.0451) attenuates in full n=54 permutation (p=0.094) "
                "and NPTX2-adjusted (p=0.051) testing."
            )
        elif acc_id == "EALS-044":
            sub = "Inactive Kv4 Auxiliary Subunit · Candidate CSF Attrition Marker"
            disproves = (
                f"{disproves}\n- UK AMBRoSIA/Oxford Nulls & Conditional Stop-Rule Watch: Across the UK AMBRoSIA/Oxford "
                "CSF network, DPP10 is 0 of 3 across UK cohorts (Sheffield Pham 2025 PMID:40624572 Visit 1 p=0.122; "
                "Oxford Dellar 2024 PMID:38087504 p=0.213; PXD051859 mutation-negative controls p=0.903) and absent "
                "in NEALS PXD035026, placing DPP10 under a conditional stop-rule watch matching DPP6 ahead of targeted "
                "heavy-isotope (AQUA) PRM-MS bridging."
            )
        elif acc_id == "EALS-045":
            sub = "Actin-Severing Cofilin-1 · Candidate CSF Cytoskeletal Injury Marker"
        if acc_id == "EALS-030":
            verdict = verdict.replace("[ALS Ph1 Not Yet Recruiting;", "[ALS Ph1 Not Yet Recruiting as of Dec 2026;")
            verdict = verdict.replace("Core molecular target backed by", "Tier 2 validation target backed by")
            verdict = verdict.replace("; gnomAD v4.1 MANE LOEUF=1.413", "")
            verdict = verdict.replace("Open Targets LOEUF=1.143", "gnomAD v4.1.1 MANE LOEUF=1.143")
            proves = proves.replace(
                "Open Targets / gnomAD v4.1.1 constraint (obs/exp=60/65.1, LOEUF=1.143) or gnomAD v4.1 MANE (obs/exp=60/52.6, LOEUF=1.413; distinct from biallelic KO phenotyping)",
                "gnomAD v4.1.1 MANE constraint (obs/exp=60/65.1, LOEUF=1.143; distinct from biallelic KO phenotyping)",
            )
            verdict = (
                f"{verdict}\n- Target Biology vs. Modality Readiness: SARM1 axonal Wallerian degeneration biology is supported, "
                "whereas the named non-covalent ARM-TIR T-lock modality remains preclinical and chemically unproven "
                "(0/57 RCSB PDB human SARM1 entries are non-covalent ARM-inhibitor co-crystals; Keep Exploratory at preclinical modality discovery)."
            )
            disproves = (
                f"{disproves}\n- Null Common/Exome Genetics, 3D Seam Clustering & Resolution-Confounded Cavities: "
                "Prior Bryois single-cell brain eQTL and Humphrey spinal sQTL colocalization is null (max PP.H4=0.106), Hop et al. 2026 rare-variant burden is null "
                "(P=0.8592, PMID:41917433), 3D seam-clustering of ALS GoF variants is null after multiplicity "
                "(MWU p=0.0534, BH q=0.0783; missense p=0.1285, q=0.1713), and 10-structure primary ARM-TIR cavity "
                "volumes (62.4-201.2 Å³) are resolution- and refinement-confounded, requiring NAD+-stripped apo MD. "
                "Trial design requires co-primary intersection-union sizing (N=152 total enrolled, 64 completers/arm; "
                "decoupled NfL-only drops trigger ~96-100% modeled false-go rates, two-look O'Brien-Fleming harm boundary "
                "z=2.96, CSF NPTX2 classified strictly as exploratory per PMID:40781905) and flags NR/NMN-to-SARM1 "
                "interaction caution under low NMNAT2 (PMID:39352636; separating early-PD NOPARK MDS-UPDRS +2.72 P=0.02, NMSS +4.22 P=0.009, lower SAEs 17/205 vs 29/205, PMID:42848371, where stable dopaminergic/levodopa therapy introduces NNMT/COMT methyl-donor confounding distinct from NO-ALS NCT04562831 without posted results as of Dec 2026). "
                "Fitted dimeric (n=2) MWC constants (L=73 +/- 71, NMN KA=0.51 uM, NAD+ KI=6.6 uM; PMID:43106601) extrapolated without "
                "octamer refit across 48 modeled parameter regimes yield 0 h paradoxical dwell for T-lock and state-neutral c=1.0 "
                "(algebraic property of pure 2-state MWC, human washout unmeasured; ~3% n=2 catastrophic 1:1 floor compresses to 0% at n=8) "
                "versus ~160 h BEXi median full-curve dwell across 28 viable regimes (distinct from illustrative ~40-80 h 10x sub-IC50 band at t1/2=12-24 h). "
                "Across 9 NYGC regions, "
                "an apparent lateral motor cortex SARM1 cis-eQTL colocalization (PP.H4=0.9712) fails the initial cis-eQTL FDR threshold "
                "(q=0.2099, 0 SuSiE QTL credible sets); across 5 regionally FDR-passing chr17q11.2 locus genes, 3/5 (SARM1, POLDIP2, TMEM199) are spinal "
                "PP.H3-distinct, 2/5 (VTN, NLK) are spinal low/null, and 0/5 colocalize in spinal cord. "
                "A 10-SARM1 and 3-hCD38 structure analysis (within a 22-structure SARM1/hCD38/cGAS/hOAS1 audit) confirms BEXi parent bases (Wager MPO 4.29-5.66) convert to "
                "768.6-891.7 Da ADPR/ADPRP adducts (PDB 7NAK/8D0C/8D0G/9UGJ/9TZW/9TZY) while Lundback 2026 (PMID:42156967) "
                "proves sub-saturating BEXi activation accelerates neurite loss (driving pivots to allosteric SIR2501/NB-9402 "
                "and intramolecular-glue ASHA-624; PDB 7DJT covalent Cys311 S-N bond 2.123-2.125 \u00c5; hCD38 1YH3/2I65/3DZK Glu226). "
                "Wingo 2025 brain cis-pQTLs (PMID:40921788) further show inverse ALS SARM1 (PWAS Z=-5.5318, FDR=2.36e-5, "
                "HEIDI p=0.274; resolved at the cortical protein level via full Synapse NHW/Hisp pQTLs: rs739439 absent in "
                "African ancestry drives NHW SARM1 protein b=-1.1235, p=2.54e-105, H4=0.9995 and Hisp H4=0.9993 vs 0/6 "
                "Fujita ROSMAP N=424 PMID:38514782 nuclear cell types and ROSMAP bulk polyA b=-0.274, strongly supporting "
                "post-transcriptional 3'UTR decoupling without falsifying axonal NADase inhibition) "
                "alongside Bipolar Disorder (PWAS Z=+3.3867, FDR=0.0196, inhibition aligned with BD-protective sign "
                "under Wingo protein polarity; ALS-vs-BD PP.H4=0.464). Single-donor Oxford Nanopore (ONT) TDP-43 "
                "knockdown (Tanaka 2025 PMID:40670663) shows whole-gene SARM1 depletion (-1.0054 log2FC, adj. "
                "p=4.85e-49) with zero concordant cryptic exons."
            )
        elif acc_id == "EALS-031":
            disproves = disproves.replace("Active, not recruiting,", "Active, not recruiting as of Dec 2026,")
            disproves = (
                f"{disproves}\n- Shrinkage Power, Modeled Co-Pathology Sensitivity & Assay Controls: Exact two-look "
                "O'Brien-Fleming group-sequential sizing requires 150 interim and 249 final deaths (80.01% power "
                "at HR=0.70, vs. 247 in a single-look design; 38/40 bridging agreement gives an 83.08% lower 95% confidence bound), "
                "but winner's-curse shrinkage cuts power to 61.75% (HR=0.75) and 41.73% (HR=0.80). Bulk CNS CD247 colocalization "
                "is null (PP.H4=0.07755, leaving peripheral Tregs untested), while commercial Elecsys ECLIA vs. Simoa 6.566x "
                "blood-NfL scaling (PMID:42698124) and Olink Target 96 EPIC prediagnostic plasma NfL (PMID:42825398) reinforce the "
                "blood-NfL vs. CSF-pNfH firewall. Modeled mixture sensitivity (assuming independent prevalence and non-response; "
                "PMID:42990486 preprint; MIROCALS did not exclude co-pathology) bounds Phase 3 event inflation at +39.3% "
                "(14% amyloid-beta non-responsive), +65.2% (combined 18.6% non-responsive), or +30.0% (partial response HR=0.85), "
                "with opposite-polarity non-depleting 4-class/5-drug anti-CD25 comparator basiliximab (NCT01884571, PMID:29308669), "
                "Fc-silenced non-depleting anti-CD40LG tegoprubart (NCT04322149, PMID:39480764; blood-only PD with 0 CSF/BBB sampling), "
                "and B-cell-depleting rituximab (DRKS00030948/EUCT:2022-502743-35-00, PMID:42902402) providing "
                "clinical context. The baseline CSF pNfH >3,700 pg/mL stratum (HR=1.37) remains an open mechanistic risk: all five "
                "candidate mechanisms (H1 sCD25 sink, H2 sST2, H3 Treg/NK/Teff skew, H4 CNS myeloid load, H5 axonal-velocity ceiling) "
                "remain unproven pending stratum-stratified on-treatment Treg/CCL2/sCD25/NK tables (Emory TMT n=51 continuous "
                "NEFL-CHIT1 rho=0.4933 p=0.00286 FDR=0.0134 and Vu 2023 PXD035026 n=14 CHIT1 rho=0.8066 / NPTX2 rho=-0.7231 contrast "
                "with weak tryptic NEFH-NEFL rho=0.2759 p=0.150, null top-quartile binary CHIT1 p=0.140 / CHI3L1 p=0.127, null Pan ST9 "
                "CSF survival GPNMB FDR=0.201, and Itou 2024 PBMC n=40 elevated ALS Treg% p=0.0191 and CD25+FOXP3- Teff p=0.00611). "
                "PMID:40354799 and PMID:42836993 share one N=220 cohort, and exploratory intrathecal CMV antibody-index readouts "
                "(Reiber AI_CMV) require polyspecific measles-rubella-zoster (MRZ) negative controls to exclude nonspecific intrathecal B-cell activation."
            )
        elif acc_id == "EALS-002":
            disproves = disproves.replace(
                "; noting Day-253 10 mg -50% ALSFRS-R slowing relied on NEALS post-hoc exclusion of the top baseline-NfL tertile",
                "",
            )
            disproves = (
                f"{disproves}\n- Intrathecal ASO Crowding, Biomarker Kinetics & Safety Gate: Dual intrathecal STMN2 ASO clinical "
                "crowding spans QRL-201 (NCT05633459) and Biogen/Ionis BIIB147 HORIZON (NCT07855211, N=69 recruiting as of Dec 2026, "
                "12-20 wk MAD + OLE; STMN2 target confirmed via Biogen SEC disclosures) alongside pan-TDP-43 VectorY ICM AAV5 "
                "intrabody VTx-002 (NCT07287397), while promoted STMN2 Window #2 carries the sole CpG=1 dinucleotide (requiring "
                "5-methylcytosine modification) among Tier-2 leads (seeded SH-SY5Y TDP-43 DIA PXD058981 PMID:40157355 confirms "
                "-0.976 log2FC STMN2 loss; DEVOTE nusinersen NfL erratum PMID:42026265 on PMID:41634391). Neurofilament gating "
                "anchored to FUSION (NCT04768972) and ANQUR (NCT05633459) kinetics bars premature Week 4-16 NfL futility stops and "
                "requires multi-draw baselines because 40.2% of consecutive ALS serum NfL pairs fluctuate by more than 30% (PMID:43104715). "
                "SH-SY5Y E-MTAB-15653 confirms nuclear premature-polyadenylation decay distinct from cytosolic NMD, while BIIB078 "
                "postmortem spinal proteomics (PXD055796, PMID:40865525; 0/9,073 Benjamini-Hochberg FDR<0.05) leaves RNASET2 and "
                "DNASE2 shifts as an exploratory, unproven safety monitoring gate for DNA-free uniform 2'-MOE SSOs. "
                "In Oxford DIA CSF (PXD044274, Dellar 2024 PMID:38087504), STMN2 (Q93045, detected in 39/40 ALS vs. 14/15 controls) "
                "shifts upward after covariate adjustment (+0.2482, robust HC3 p=0.0376; homoscedastic p=0.127; "
                "BH-FDR=0.188; unadjusted +0.0908, p=0.456) alongside cytosolic lysis (rho=+0.3522, p=0.00538), flagging an "
                "opposite-direction soluble tryptic SCG10 lysis caveat."
            )
        elif acc_id == "EALS-005":
            disproves = (
                f"{disproves}\n- Exploratory Scope of CSF NPTX2 & Motor-Unit Pairing: Non-TDP-43 SOD1 tofersen "
                "blood-up versus CSF-down divergence (PMC12682945, PMID:40781905) and SomaScan platform gaps restrict "
                "CSF NPTX2 strictly to an exploratory marker alongside threshold-tracking SICI and MScanFit MUNE/CMAP protocols (PMID:33166726)."
            )
        elif acc_id == "EALS-020":
            disproves = (
                f"{disproves}\n- Endolysosomal Pathway, CLCN7 Polarity & Literature Errata Context: NYGC cord confirms GPNMB surge "
                "(CSC +2.726), 3-region FIG4 induction (+0.179 to +0.334; ALS11 PMID:19118816), VAC14/CLCN7 loss, "
                "and a shared CLCN7 p.Y715C GoF disinhibition/vacuolation trade-off. Non-verdict-changing errata are logged on "
                "Hung 2023 Cell (PMID:41581503 on PMID:36754049: TUJ1 blot reuse in Figs. 3B/3J/3F/S3F and Data S1 flip, "
                "conclusions unchanged) and HEALEY Pridopidine comparator (PMID:42799586 on PMID:41406304: Figs. 2-4 SE "
                "mislabeled as 95% CI). Separately, Phase 3 VALOR SOD1-ALS tofersen CSF GPNMB induction (4.62x TMT-MS3, "
                "3.03x Part C ELISA; Guise 2026 PMID:41850233, NCT02623699) contrasts with flat CSF sGPNMB (0.92x, "
                "p=0.352) versus elevated plasma sGPNMB (2.31x) under oral AIT-101 in C9orf72-ALS (NCT05163886)."
            )
        elif acc_id == "EALS-021":
            verdict = (
                "- Tier 4 Parked Watchlist · Phase 2 TRIALS Summary: Parked in Tier 4 Watchlist "
                "(Keep Exploratory · 3 open hurdles) rather than excluded on CNS PK/safety: "
                "in exploratory bulbar-onset Phase 2 TRIALS (NCT05508074, N=51, 88.2% sporadic; Attarian et al. Brain Dec 8, "
                "2026 PMID:43152665), 25 mg BID oral icerguastat showed identical overall SAE incidence versus placebo "
                "(23.5%: 8/34 vs. 4/17), non-significant all-cause mortality (5/34 [14.7%] vs. 2/17 [11.8%], Fisher p=1.00), "
                "and baseline severity imbalance favoring placebo (lower ALSFRS-R, faster progression, higher NfL in active arm), "
                "with exploratory between-arm PD shifts in plasma TGF-beta1, urinary p75ECD/creatinine, and EV-DNAJC7 alongside "
                "null ITT ALSFRS-R (p=0.923), flat GDF15, and null NfL (p=0.609).\n"
                "- Three Open Advancement Hurdles (CSF PK, Cardiac Monitoring & Mechanism): "
                "(1) human CSF PK/Kp,uu remains unmeasured (total plasma geometric mean Cmax 61.0 nM in ALS and 35.2 nM in "
                "healthy volunteers NCT03610334, CL/F 580-1,388 L/h; modeled Cu,brain ~5-20 nM); (2) 2/34 unexplained sudden "
                "cardiac arrests (vs. 0/17, p=0.547; one confounded by amphotericin B, tramadol, and escitalopram) plus "
                "elevated falls (8/34 vs. 0/17, p=0.0405) prompted added cardiac monitoring; and (3) reconstituted assays "
                "refute direct PPP1R15A-PP1c inhibition (PMID:28447936; alternative GluN2B/PHB2 activity requires 1-5 uM, PMID:43036320)."
            )
            disproves = (
                f"{disproves}\n- Exact Phase 2 Safety Counts & Brain 2026 Readout (PMID:43152665): In NCT05508074 "
                "(N=51 bulbar ALS, 41 evaluable at 6 mo), exact Fisher testing shows elevated falls (8/34 vs. 0/17, "
                "p=0.0405), non-significant cardiac/cardiorespiratory arrests (2/34 vs. 0/17, p=0.5467), identical overall "
                "SAE rates (23.5%: 8/34 vs. 4/17), and 5/34 (14.7%) vs. 2/17 (11.8%) deaths including 2 unexplained sudden "
                "deaths triggering added cardiac monitoring (unresolved safety signal alongside null ITT ALSFRS-R, baseline "
                "imbalance, and unmeasured human CSF Kp,uu, parking EALS-021 in Tier 4 Watchlist pending paired CSF PK, "
                "prospective ECG/Holter cardiac adjudication, and reproducible target-engagement proof)."
            )
        elif acc_id == "EALS-018":
            verdict = verdict.replace(
                "so EALS-018 is retained in Tier 3 for half-life-extended intrathecal C1q blockade gated on spinal C-bouton preservation.",
                "and peer-reviewed MERIDIAN Phase 2 C3 futility (Maragakis Dec 2026, PMID:43183117; N=249: 169 pegcetacoplan vs 80 placebo) completes a 3/3 systemic complement ALS trial failure sweep alongside ravulizumab and zilucoplan, parking EALS-018 in Tier 4 Watchlist symmetrically beside EALS-047 (PMX 205) for half-life-extended intrathecal C1q blockade while preserving unproven status pending CNS target-engagement and cholinergic C-bouton preservation proof.",
            )
            if "PMID:43183117" not in verdict:
                verdict = re.sub(r"\bTier 3\b", "Tier 4 Parked Watchlist", verdict)
                verdict = (
                    f"{verdict} Peer-reviewed MERIDIAN Phase 2 C3 futility (Maragakis Dec 2026, PMID:43183117; "
                    "N=249: 169 pegcetacoplan vs 80 placebo) completes a 3/3 systemic complement ALS trial failure "
                    "sweep alongside ravulizumab and zilucoplan, parking EALS-018 in Tier 4 Watchlist symmetrically "
                    "beside EALS-047 (PMX 205) while preserving unproven status pending CNS target-engagement and "
                    "cholinergic C-bouton preservation proof."
                )
            disproves = (
                f"{disproves}\n- Lumbar Ventral-Horn Spatial Attenuation: Donor-level Barretto lumbar ventral-horn Visium "
                "confirms C1QA (+0.6705, p=0.0213, q=0.0425) and nominal C1QB (+0.6247, p=0.0297) elevation that "
                "attenuates under neuronal-proportion adjustment (C1QA +0.4187, p=0.136; C1QB +0.3102, p=0.250; C1QC +0.1664, p=0.539)."
            )
        elif acc_id == "EALS-034":
            disproves = (
                f"{disproves}\n- Basal TBK1-KO, Compartment Proteomics & Delivery Bounds: Smeyers et al. 2025 basal cortical TBK1-KO "
                "iNeurons show unchanged global ATG4B (+0.064, p=0.328; Ser316 undetected) despite canonical TBK1-substrate drops. "
                "Joint >=20-read gating in the Costa 2026 iPSC-neuron splicing dataset (Mendeley rd8kt4brt5.2) confirms pure iPSC "
                "motor-neuron-selective cryptic ATG4B splicing (inverting in astrocyte co-culture), nucleo-cytoplasmic fractionation "
                "(PXD063188) and spinal proteomics place ATG4B in protein depletion without confirmed aggregate capture, and Tier-2 "
                "IT-ASO stoichiometry confirms an 8.536:1 divalent-cation margin at 9 mg/5 mL with CpG=0 on lead Window #2."
            )
        elif acc_id == "EALS-008":
            verdict = verdict.replace("prespecified NCT02118727 blood tau unposted", "prespecified NCT02118727 blood tau unposted as of Dec 2026")
        elif acc_id == "EALS-007":
            proves = proves.replace("non-C9 sALS +3.5877", "non-C9 sALS +3.1067 (n=28: 21 vs. 7 Ctrl, min>=10 nuclei)")
            disproves = (
                f"{disproves}\n- Independent Null Postmortem Endothelial Cohorts, Unimodal CSF Continuum & Fluid cis-pQTL Polarity: Omar et al. "
                "2025 BA10 cortical vascular nuclei show null Capillary (+1.071, p=0.194, q=0.765; PMID:40087396), "
                "Barretto et al. 2026 lumbar spinal cord multiome shows null Endothelial IL1RL1 (-0.999, p=0.494, "
                "GSE330130, preprint; shares verbatim ALS donors SD004/16 with Edinburgh and NEUDM397JGD with NYGC "
                "under bank and ~3x median PMI confounding plus within-ALS Oligo APOE soup r=+0.838/+0.862), "
                "Pineda 2024 BA4 Oligo shows UMI/nucleus drop (p=0.0219) anti-correlated with SoupScore (rho=-0.8369), "
                "Liao 2026 vascular profiling reports 0 IL1RL1 mentions in main text (untested/not highlighted, "
                "not a confirmed null DE; PMID:42864685), complete-covariate NYGC spinal endothelial/agonal OLS is null (cervical cord "
                "p=0.851, lumbar cord p=0.092; amid endothelial CLDN5 loss -0.889/-0.745 collapsing spinal BSG under "
                "+CLDN5_only p=0.3836/0.9709 and amplifying IGFBP7 against fibrotic COL1A2 lumbar r=+0.6031), and ALS CSF proteomics forms a unimodal blood-CSF barrier continuum (Hartigan dip "
                "p=0.292-0.859). Separately, CD98hc shuttle reference PMID:39979268 carries a micrograph scale-bar erratum "
                "(PMID:41986322). Multi-platform cis-pQTL Wald MR shows concordant nominal protective fluid polarity "
                "across four tables (Western CSF -0.023 p=0.026, Sun Plasma -0.040 p=0.017, sub-FDR), flagging an "
                "isoform sST2-vs-ST2L sign-inversion hazard requiring CNS isoform colocalization."
            )
        elif acc_id == "EALS-009":
            verdict = verdict.replace(
                "Negative Phase 2/3 outcomes and ~8-9% blood NfL increases observed with the named selective eIF2B activators ABBV-CLS-7262 (Dose 1 p=0.0253; Dose 2 p=0.1364, NCT05740813) and DNL343 (p=0.03, NCT05842941) at their tested regimens",
                "Two brain-penetrant eIF2B activators missed primary progression endpoints in Phase 2/3 HEALEY trials at their tested regimens: fosigotifator (ABBV-CLS-7262, NCT05740813, PMID:43071379, PMC13794046, N=310: 120 mg DRR=1.06, 240 mg DRR=0.96 despite CSF FGF21 lowering) and DNL343 (NCT05842941, PMID:42771346: peer-reviewed DRR=1.04; CT.gov DRR=1.05). In fosigotifator, shared-placebo serum NfL rose in both arms with overlapping 95% CIs (120 mg ratio 1.092 [1.011-1.179], p=0.0253; regimen-only +11.29%, p=0.01; smaller n=78 240 mg ratio 1.073 [0.978-1.175], p=0.1364), refuting an inverted dose-response, while removing 126/139 (90.6%) shared-placebo overlap (analytic rho=0.5349/0.4471) collapses DNL343's shared-placebo NfL shift (p=0.03) to null regimen-only (+0.058, p=0.15)",
            )
            disproves = disproves.replace(
                "Regimen G (DNL343 NCT05842941, N=249 randomized [N=325 shared-placebo efficacy cohort]: DRR=1.05 [0.84, 1.31], Pr<1=0.37, log-NfL +0.081 p=0.03)",
                "Regimen G (DNL343 NCT05842941, PMID:42771346, N=249 randomized [N=325 shared-placebo efficacy cohort]: peer-reviewed DRR=1.04 [0.83, 1.32] / CT.gov DRR=1.05 [0.84, 1.31], Pr<1=0.37; shared-placebo log-NfL +0.081 p=0.03 collapses to null independent regimen-only NfL +0.058, p=0.15 once 90.6% shared-placebo overlap with Regimen F [PMID:43071379] is removed)",
            ).replace(
                "Dose 1 DRR=1.06, Serum NfL GMR=1.092 p=0.0253; Dose 2 DRR=0.96 [0.753, 1.220], Serum NfL p=0.1364",
                "120 mg DRR=1.06, Serum NfL GMR=1.092 [1.011-1.179] p=0.0253 [regimen-only +11.29% p=0.01]; 240 mg DRR=0.96 [0.753, 1.220], Serum NfL GMR=1.073 [0.978-1.175] p=0.1364 [n=78; overlapping CIs refute an inverted dose-response; PMID:43071379]",
            )
        elif acc_id == "EALS-033":
            disproves = (
                f"{disproves}\n- Continuous Cortical TE Distribution & Non-RT / HML-2 Trial Context: Re-analysis of "
                "GSE272624 NYGC motor cortex (n=123 ALS donors) confirms tightly correlated L1HS and HERVK_int "
                "(r=0.8315, p=1.10e-32; motor ALS-TE vs ALS-Ox L1HS +0.709, HML-2 +0.392) with continuous unimodal "
                "distributions rather than a discrete bimodal cluster (Hartigan dip raw p=0.990 and "
                "technical-residualized p=0.619 for L1HS; raw p=0.710 and residualized p=0.930 for HERVK_int). "
                "Phase 3 LIGHTHOUSE II (NCT05193994, N=419, terminated for unstratified Triumeq survival futility) "
                "and single-arm NIH 4-drug cART (NCT02437110, Garcia-Montojo et al. 2026, PMID:43104703: 30 treated, "
                "33.3% on-drug attrition, -30.7% peripheral HML-2 drop p=0.0001 with null serum NfL, GFAP, and "
                "ALSFRS-R alongside exploratory uncontrolled 24-week reductions in serum NDE HML-2 RNA [p=0.02] and "
                "NDE TDP-43 [p=0.03]) refute HIV-repurposed HML-2 cART without testing biomarker-enriched, potent CNS "
                "LINE-1 ORF2p blockade. Independently, Zenodo 22701437 C9orf72 R-loop DRIP-seq confirms S9.6 RNase H "
                "specificity (99.47% signal ablation in matched iPSC samples [ipsAls2] and 94.84% in matched neural "
                "stem-cell samples [nsAls3]) yet yields null disease contrasts (iPSC p=0.286, neural stem cells p=0.933, "
                "0 vs. 0 R-loop peaks at the C9orf72 locus). Separately, Lee et al. 2026 (Brain, PMID:41830063) showed "
                "ICV AAV9-amiRNA HERV-K HML-2 env knockdown attenuates motor deficits in an HML-2 Env transgenic mouse "
                "model, a circular transgene-knockdown paradigm that does not establish endogenous sporadic ALS HERV-K causality."
            )
        elif acc_id == "EALS-019":
            disproves = (
                f"{disproves}\n- Selective JAK1/TYK2 Class Trade-Offs & Null Meningeal/CSF Controls: Matched-basis modeling "
                "places oral baricitinib 4 mg daily at 90.0% peripheral TPO-JAK2 occupancy (binomial p=0.087 for k=1 or "
                "p=0.0035 for k=2 NADALS thrombotic events) alongside null Dellar 2025 CSF CXCL10 (plate-adjusted p=0.643), "
                "null Ruf 2026 TDP-43-low neuronal ISGs, and GSE234297 whole-blood SIGLEC1 collapse after 5-lineage leukocyte "
                "deconvolution (p=0.526). Although TYK2 ranks #3 in Konig et al. 2026 Cas9 CRISPRko (PMID:41832177, PXD043641; "
                "Alzheimer's disease with TDP-43 pathology, extrapolated to ALS), NYGC bulk TYK2 is downregulated across "
                "motor cortex (-0.391), cervical spinal cord (-0.277), and lumbar spinal cord (-0.270). Bye 2026 #2/107 "
                "(Baricitinib 2,500 nM = 657x NADALS CSF 3.804 nM) is decoupled from Arm B as unattributable high-dose "
                "polypharmacology (22 non-JAK diluted-lysate Kinobeads hits in Klaeger 2017 PMID:29191878, non-kinase "
                "SEPTIN9 lysate co-elution unseparated, GAK refuted at 4,862 nM, PDB 4W9X Sorrell 2016 PMID:26853940 vs "
                "PDB 6VN8 Davis 2021 PMID:33570945 hinge parity, 14/16 assay ceiling plus Table 9 IL6ST +0.2914, EIF2AK1 "
                "downgraded at Konig #18,262), while loading-dose pilavapadin (LX9211) triggers CNS AE withdrawals in "
                "NCT04455633 (16.0% at 100/10 mg, 26.4% at 200/20 mg vs 3.7% placebo; dizziness 15.1%/27.4% vs 1.9%) and "
                "NCT04662281 (34.2% vs 9.8% at 200/20 mg) whereas non-loading Phase 2b NCT06203002 has 0 posted CT.gov "
                "results as of Dec 2026 and AAK1 substrate AP2M1 causes DEE (PMID:31104773). TYK2-JH2 inhibitor "
                "A-005 (NCT07442149, N=135 healthy volunteers, completed with no posted ClinicalTrials.gov results as of Dec 2026 "
                "and 0 peer-reviewed CSF PK) leaves the class parked alongside Drager et al. 2022 nominal TYK2-KD microglial "
                "activation/phagocytosis shifts (p=0.039/0.027; PMID:35953545) and homozygous TYK2 P1104A mycobacterial risk; "
                "both JAK1-selective and TYK2-JH2 inhibitors "
                "disrupt tofacitinib-sensitive neuronal IFNAR-PSMB8 monomeric TDP-43 clearance (PMID:42834122) while "
                "protective IFN-gamma/STAT1-3 vincristine axon survival (Murata 2023 PMID:37187216) adds a JAK1/STAT1-3 "
                "inhibition liability, Hobson 2026 "
                "meningeal CD45+ differential expression yields 0/10 FDR hits with depleted GZMB (p=0.016), and JAK1 also "
                "hits IL-2R/Treg and IL-10R (PMID:41034581)."
            )
        elif acc_id == "EALS-022":
            disproves = disproves.replace(
                "lacks mapped ISS/intronic-polyadenylation (IPA) cis-elements",
                "lacks experimentally validated intronic splicing silencer (ISS) or intronic polyadenylation (IPA) cis-elements; in silico Window #1 maps two candidate hnRNP A1/A2 and PTBP1 ISS motifs pending wet-lab verification. Three additional bounds apply: CpG-free single-stranded AAV is favored over self-complementary AAV to avoid TLR9/snapback immunogenicity; Bolger i3Neuron Iso-Seq DNAJB2a/2b reads are too sparse for isoform ratio calls (6-14/arm, CPM-discordant); and Wingo 2025 (PMID:40921788) maps shared chr2q35 associations across CYP27A1, DNAJB2, ATG9A, and TUBA4A. Separately, Pineda 2024 BA4 oligodendrocytes (PMID:38521060) show a UMI/nucleus drop (p=0.0219) anti-correlated with SoupScore (rho=-0.8369), requiring UMI and soup adjustment on BA4 oligo depletion",
            )
        if acc_id == "EALS-006":
            verdict = verdict.replace("NCT=0 active KCNQ2 ASO trials", "0 active KCNQ2 ASO clinical trials as of Dec 2026")
            proves = proves.replace(
                "[conditional RNA-based binomial tetramer loss scenarios span 38.2%-61.8% at LSV 1 and 31.1%-52.5% at LSV 2, distinct from measured 43.8% current loss / 56.2% residual WT current in 1:1 CHO-KCNQ3 electrophysiology, PMID:41174170]",
                "(Joseph 2025-calibrated partial-penetrance heteromer interpolation anchored to measured 43.8% pooled current loss / 56.2% residual WT current in 1:1 CHO-KCNQ3 electrophysiology [PMID:41174170] yields a pooled-scenario range of 18.7-20.8% [3-recording replicate span 12.8-31.0%, not a CI] at LSV 1 and 14.9-16.7% at LSV 2)",
            ).replace(
                "gnomAD v4.1 MANE pLI=1.000, LOEUF=0.295; Open Targets / gnomAD v4.1.1 MANE [ENST00000359125.7 / NM_172107.4] LOEUF=0.25802, mis_z=5.6124",
                "gnomAD v4.1.1 MANE [ENST00000359125.7 / NM_172107.4] pLI=1.000, LOEUF=0.258, mis_z=5.612 (14/84.8 LoF)",
            )
            disproves = disproves.replace("0 active KCNQ2 ASO clinical trials yet", "0 active KCNQ2 ASO clinical trials as of Dec 2026")
            disproves = disproves.replace(
                "Modeled one-sided WT-context signed AlphaGenome predict_variant shows #3 63442302:C>G increases Exon 4-6 skipping +35.2% (+0.1930) vs #2 Intron-4 UG (-0.0522), flagging a putative Intron-5 ISE hazard requiring empirical microwalk resolution.",
                "Initial exploratory KCNQ2 Splice Windows #1-#3 are excluded on PPA2/18-mer Fail, PTCH1 Warn, and 3/3 WT Intron-5 ISE shifts. Evaluation of all 17 Joseph 2025 smASOs (PMID:41174170) shows functional ASO 2 fails 65 pre-mRNA 0-mm genes and ASO 9 triggers a -4.31% WT ISE drop resolved by shifted 16-mer chr20:63442383-63442398(-). Pass-Clean anchor Window #5 at chr20:63442048-63442065(-) (WT-neutral -0.35%, hnRNP A1/A2 ISS, CLIP-free; pending cellular potency proof) advances as lead alongside Window #4 at chr20:63442120-63442137(-) (18-nt ASO 13 trim, Caution, WT-neutral -0.18%). Companion CSF NPTX2 is classified strictly as an exploratory marker (PMID:40781905). Cryo-EM structures PDB 22SA (c60 activator, open gate S314 9.91 \u00c5) and PDB 22SB (c106 33.1 nM blocker, closed gate 3.86 \u00c5; PMID:42631357) confirm these retigabine-pocket modulators also require Exon-5 Trp236, while NYGC constitutive sQTL rs6010942 (GWAS p=0.435) alters pore-gate residues aa 310-319 as a potential pharmacogenetic modifier. Clinical Kv7 opener CB03-154 (NCT07082192) completed N=255 enrollment in Oct 2026 per sponsor disclosure (ClinicalTrials.gov lists RECRUITING N=240 as of Sep 2026), primary literature review confirms all 4 clinical Kv7 openers (XEN1101 PMID:39853501 / PMID:42396991, BHV-7000, CB03-154, QRL-101) lack peer-reviewed W236L mutagenesis, intrathecal ASO stoichiometry confirms an 8.536:1 divalent-cation margin at 9 mg/5 mL and 12 of 120 modeled NDEV assay scenarios clearing >=95% LoD, and LATE-NC hippocampal GSE352490 detects only a sparse 1-probe cryptic KCNQ2 signal in excitatory neurons (partner-ratio p=0.0117, Benjamini-Hochberg FDR=0.280). Concatemer biophysics (Yau 2018 PMID:30166314 WFFF 1-of-4 Trp shift -48.5 mV = 82.2% of WWWW -59.0 mV; Wang 2018 PMID:30166313 4/4 VSD for ICA-069673; Kim 2015 PMID:26333338 ~-40 mV KCNQ2/3 shift) paired with Boltzmann modeling shows resting Po(-60 mV) rescue (3.73x-9.23x) faces threshold/depolarized (-45/-20 mV) fixed-Gmax ceilings (1.54x/0.62x at 0.56 surface density) and 1.79x-2.67x WT resting conductance (attenuated on KCNQ5/3-rich motor-cortex parvalbumin interneurons and Bladder KCNQ4 14.694 TPM), shared-project fixed-effects NYGC OLS resolves cerebellar KCNQ2 drop as a site/GC artifact (-0.0269, p=0.797; cervical remains negative in the full prep-adjusted cohort n=200 beta=-0.864 p=7.44e-5 but underpowered in the smaller shared-project subset n=119 beta=-0.343 p=0.157), and Ruf 2026 (PMID:41803120, n=8) shows paired TDP-43-Low M1 excitatory co-depletion of KCNQ2 (-0.2419, p=0.00746) and KCNQ3 (-0.3669, p=0.00149; ANK3 p=0.416).",
            )
        elif acc_id == "EALS-030":
            disproves = disproves.replace(
                "clinical SARM1 space now spans three Ph1/2 programs: Disarm-lineage orthosteric base-exchange prodrug Lilly LY3873862 (NCT07883590 [Ph1 Not Yet Recruiting], PMID:33406435), oral reversible orthosteric inhibitor Nura/TRICALS NB-4746 (NCT07369076, undisclosed structure), and Sironax oral allosteric inhibitor SIR2501",
                "clinical SARM1 space spans four clinical-stage programs as of Dec 2026: Disarm-lineage orthosteric base-exchange prodrug Lilly LY3873862 (NCT07883590, Phase 1 ALS + 5-drug CYP450 DDI cocktail, Not Yet Recruiting as of Dec 2026; PMID:33406435), Nura/TRICALS reversible orthosteric NB-4746 (NCT07369076) plus Phase 1 healthy-volunteer covalent allosteric NB-9402 (ACTRN12626000650392), and Sironax oral allosteric SIR2501",
            )
            disproves = (
                f"{disproves} Beside ROCK-ALS MUNIX-10 neurophysiology calibration "
                "(NCT03792490, Wolff 2026 PMID:42235092), open-label oral fasudil Phase 2a REAL "
                "(NCT05218668, Pena 2026 PMID:42372734; n=62 actual published vs ClinicalTrials.gov N=40 estimated as of Dec 2026) "
                "reported an inverted serum NfL dose-response (-15.4% at 180 mg/day vs -0.4% at 300 mg/day), "
                "reinforcing randomized multi-endpoint trial design."
            )
        elif acc_id == "EALS-036":
            disproves = (
                f"{disproves} In Phase 3 VALOR non-TDP-43 SOD1-ALS CSF proteomics (Guise 2026 PMID:41850233, "
                "NCT02623699), tofersen-treated CSF PTPRT drops across all 4 visits (-41.22% at Day 29 to -47.04% at "
                "Week 16; published family-wise error rate FWER=1.0, proteome-wide BH-FDR=0.0363, targeted FDR=0.0139, "
                "blood-CSF barrier correlation rho=-0.2531; ectodomain-shedding and barrier-drift ambiguity in non-TDP-43 SOD1-ALS)."
            )
        elif acc_id == "EALS-037":
            proves = proves.replace(
                "intrathecal 20-nt 2'-MOE SSO #1 chr19:3278299-3278318(+) (Pass (>=2 mismatches), max AVI=13.02;",
                "intrathecal 20-nt 2'-MOE SSO Window #1 chr19:3278299-3278318(+) (Caution: 0 protein-coding <=1-mm/wobble/25bp-SS/18-mer hits, 1 non-constrained lncRNA ENSG00000257060 18-mer match 697 bp distant, max AVI=13.02;",
            )
            proves = (
                f"{proves} In cell-type-adjusted Mayo FTLD-TDP frontal cortex LeafCutter analysis (Faura 2025 "
                "PMID:40478310), CELF5 is the sole TDP-43 splicing target (1 of 14) surviving at its exact locus as a "
                "cryptic splicing event (Type A |dPSI|=0.0751, adj. p=0.0351, clearing Faura's FDR<0.05 cryptic "
                "criterion below general |dPSI|>0.10 vs. pooled 0.0305); healthy sorted-nuclei (FANS) Iso-Seq "
                "(10.5281/zenodo.20301473) detects expression in 1 of 4 neuronal and 0 of 4 glial populations."
            )
            disproves = (
                f"{disproves} Rapid-autopsy sALS medulla GSE315777 (PMID:42141072) shows only a nominal bulbar contrast "
                "(0 genome-wide FDR hits across 46 portfolio genes), while compartment-fractionated SH-SY5Y cells "
                "(ArrayExpress E-MTAB-15653) confirm cytosolic NMD clearance."
            )
        elif acc_id == "EALS-038":
            disproves = (
                f"{disproves} FTLD-TDP long-read and LeafCutter splicing analyses (Belchikov 2025 PMID:40913764; "
                "Faura 2025 PMID:40478310) separate the Intron-12 target (LeafCutter cluster clu_8229_-, "
                "|dPSI|=0.2177, adj. p=1.56e-7; annotated 9-bp microexon vs. Fig. S11 cryptic exon) from astrocyte "
                "Exons 17-18 skipping (79% to 30%, FDR=0.09; non-neuronal NeuN- semi-quantitative RT-PCR p<0.001), "
                "which is qualitatively detected in 2 of 8 healthy sorted-nuclei (FANS) cortical tracks "
                "(10.5281/zenodo.20301473) and absent in orbitofrontal cortex astrocytes. "
                "On the companion ROCK axis (ROCK-ALS NCT03792490, PMID:39424560), open-label oral fasudil "
                "REAL (NCT05218668, Pena 2026 PMID:42372734; n=62 actual inverted serum NfL) and IV pilot "
                "NCT01935518 sit beside SAFE-ROCK 995.3x hydroxyfasudil prodrug PK (PMID:38416402; Hanada "
                "2005 SAH CSF 49.5 nM PMID:17903999; AOX1 species gap PMID:28166443), belumosudil unbound CNS "
                "PK failure (NDA214783 fu,p=0.000203, plasma Cmax,u=1.072 nM vs <=5.28 nM at label 99.9% HSA; P-gp efflux and clinical P-gp/BCRP DDI inhibition; PMID:40614122, PMID:40145677), and Bye "
                "2025 Fasudil nullity (#39/107, +0.368d, p=0.209)."
            )
        elif acc_id == "EALS-039":
            proves = (
                f"{proves}\n- Long-Read ONT Concordance (Single-Donor): Single-donor Oxford Nanopore (ONT) TDP-43 "
                "knockdown (Tanaka 2025 PMID:40670663) detects PFKP as the sole active internal cassette-exon target "
                "passing LeafCutter/SUPPA2 concordant splicing (2 rows) and 5 ONT transcripts (short-read gene "
                "-1.5241 log2FC, adj. p=1.30e-72; terminating cryptic-exon lead STMN2 [EALS-002] is reconstructed "
                "across 6/6 long-read tools in Table 1 / Fig. 4B)."
            )
            disproves = disproves.replace("Constrained by 4 open hurdles:", "Constrained by 5 open hurdles:").replace(
                ", and (4) neuronal glycolysis over-activation risks draining PPP NADPH/GSH antioxidant defense "
                "(pathway caution from PFKFB3 manipulation in Herrero-Mendez & Bolanos 2009 PMID:19448625).",
                ", (4) neuronal glycolysis over-activation risks draining PPP NADPH/GSH antioxidant defense "
                "(pathway caution from PFKFB3 manipulation in Herrero-Mendez & Bolanos 2009 PMID:19448625; sustained by "
                "Sheffield CSF redox data, Pham 2025 PMID:40624572), and (5) expression-gated ENCODE eCLIP confirms "
                "promoted lead Window #1 chr10:3099792-3099811(+) overlaps a native TARDBP repressor footprint in "
                "K562/HepG2 (adult spinal motor-neuron threshold unproven; mean 100-vertebrate phyloP=-0.27), requiring "
                "a formal wild-type bystander counter-screen. Tanaka 2025 long-read confirmation rests on a single donor.",
            )
        elif acc_id == "EALS-040":
            proves = proves.replace(
                "- Polypyrimidine-Shifted Window #1: 20-nt polypyrimidine-shifted #1 chr2:3457774-3457793(+) achieves Caution: non-constrained 1-mm/wobble or <=25-bp 2-mm (0 constrained hits, modeled 2'-MOE PO/PS Tm=49.97C depressed by weak poly-rU:dA 3'SS hybridization, 18-nt sub-core=6, solving #2 chr2:3457779-3457796(+) SRPK2/TENM2 Warn: constrained CNS gene hit).",
                "- Long-Read Cassette Phasing & Clean Lead Window #3: Long-read BambuTx8770 confirmed the 721-bp cryptic exon (+42.0%) functions as an internal 13-exon cassette. Pass-Clean (>=2 mismatches) dual-site 3'SS Window #3 at chr2:3457781-3457800(+) (GC=40.0%, Tm=55.07°C; flanking CLIP 11-bp distance caveat) provides cleaner off-target and stability margins than Caution Window #1 at chr2:3457774-3457793(+) (Tm=49.97°C, 18-nt core=6) and Warn Window #2.",
            )
            disproves = (
                f"{disproves} Bolger 2026 long-read transcript BambuTx8770 (0.0 to 18.527 CPM, "
                "10.64898/2026.01.09.698641) matches a qualitatively detected healthy orbitofrontal cortex astrocyte "
                "cassette exon at chr2:3457795-3458515(+) in unquantified sorted-nuclei (FANS) Iso-Seq "
                "(10.5281/zenodo.20301473), requiring a primary human astrocyte bystander splicing and Golgi/TRAPPIII "
                "counter-screen before advancing."
            )
        elif acc_id == "EALS-041":
            proves = proves.replace(
                "- Intronic Pre-mRNA Off-Target Screen: Intronic RNase-H pre-mRNA scanning caught ERBB4/KCND3/DAB1 on #2 chrX:47631788-47631805(-) (Warn: constrained CNS gene hit) and verified #1 chrX:47631681-47631698(-) achieves Caution: non-constrained 1-mm/wobble or <=25-bp 2-mm (pm0=0, spliced 1mm=0, 1mm sense pre-mRNA=2 non-constrained, flags=NONE).",
                "- Steric Distal-PAS Lead Window #3 vs. Excluded RNase H1 Gapmers: RNase H1 all-distance off-target rules exclude gapmer Windows #1 (CTNNB1/GTF3C1/XPO4 Warn) and #2 (ERBB4/KCND3/DAB1 Warn). Instead, 19-nt steric distal-PAS/DSE Window #3 at chrX:47631600-47631618(-) (Pass-Clean >=2 mismatches, Tm=65.29°C, max AVI=14.55, CLIP-free, RNA_SEQ-neutral; 0/9 clean/caution steric windows directly overlap ATTAAA/AATAAA hexamers, requiring 3'-RACE and Exon 1-6 counter-screens) advances alongside cytoplasmic 3'-Ext siRNA.",
            )
            disproves = disproves.replace("mandating canonical Exon 1-6", "requiring canonical Exon 1-6")
            disproves = (
                f"{disproves} gnomAD v4.1.1 chrX constraint lacks expected LoF counts while retaining missense "
                "constraint (missense Z=2.784, missense o/e=0.666; prior gnomAD v2.1.1 LOEUF=0.341)."
            )
        elif acc_id == "EALS-001":
            verdict = verdict.replace(
                "UNC13A has not yet completed Phase 2/3 human clinical efficacy proof",
                "UNC13A has not completed Phase 2/3 human clinical efficacy proof as of Dec 2026",
            )
            disproves = disproves.replace(
                "across 4 registry protocols:",
                "across 4 registry protocols as of Dec 2026:",
            ).replace(
                "none yet with completed Phase 2/3 efficacy proof",
                "none with completed Phase 2/3 efficacy proof as of Dec 2026",
            )
            disproves = (
                f"{disproves}\n- Common 5'-Donor Off-Target Failure, Spinal Sufficiency & Exploratory NPTX2: All 5 "
                "windows across the common 5'-donor chr19:17642405-17642423(-) and +/-1-2 nt shifts fail on NOX3 0-mismatch "
                "and exonic DNAL1 off-targets; mouse spinal-MN TDP-43 KO data (10.64898/2026.09.11.751082, preprint) "
                "indicate Unc13a-only rescue is insufficient alone, reinforcing multi-target testing; and CSF NPTX2 "
                "is classified strictly as an exploratory marker (PMC12682945, PMID:40781905; PMID:43119956). "
                "SH-SY5Y E-MTAB-15653 confirms cytosolic SMG1-11j NMD rescue (difference-in-differences +1.485), MAGNET "
                "(NCT06008249, N=88) terminated at interim analysis for homozygous UNC13A lithium survival futility, and "
                "BIIB078 postmortem spinal proteomics (PXD055796, PMID:40865525; 0/9,073 Benjamini-Hochberg FDR<0.05) "
                "keeps RNASET2 and DNASE2 shifts as an exploratory, unproven safety monitoring gate for DNA-free uniform 2'-MOE steric SSOs. "
                "Intrathecal ASO stoichiometry gives an 8.536:1 divalent-cation margin at 9 mg/5 mL (0.15-0.58 mg-equivalent "
                "per strand at primary motor cortex BA4; lead Window #2 carries CpG=0; DEVOTE nusinersen NfL erratum "
                "PMID:42026265 on PMID:41634391), while Poisson NDEV dPCR modeling clears >=95% LoD in only 12 of 120 "
                "modeled assay scenarios (baseline neurite UNC13A enrichment confirmed in PXD054548, PMID:40737092)."
            )
        elif acc_id == "EALS-026":
            disproves = disproves.replace(
                "Randomized Phase 2/3 ALS trial NCT04082832 (72 mg/d oral, N=80 estimated, CT.gov status UNKNOWN) and completed open-label extension NCT04313166 (COMPLETED, N=55 actual) neither trial has posted ClinicalTrials.gov results as of Dec 2026",
                "Neither randomized Phase 2/3 ALS trial NCT04082832 (72 mg/d oral, N=80 estimated, CT.gov status UNKNOWN) nor completed open-label extension NCT04313166 (COMPLETED, N=55 actual) has posted ClinicalTrials.gov results as of Dec 2026",
            )
        elif acc_id == "EALS-003":
            disproves = disproves.replace(
                "XEN1101 & BHV-7000 have 0 ALS trials,",
                "XEN1101 & BHV-7000 have 0 ALS trials as of Dec 2026,",
            )
        elif acc_id == "EALS-016":
            verdict = verdict.replace(
                "FAIR-ALS II NCT03293069 outcomes remain unreported, no posted ClinicalTrials.gov results",
                "FAIR-ALS II NCT03293069 outcomes remain unreported as of Dec 2026 (no posted ClinicalTrials.gov results)",
            )
            verdict = re.sub(r"\bTier 3\b", "Tier 4 Parked Watchlist", verdict)
            if "Tier 4" not in verdict:
                verdict = f"Tier 4 Parked Watchlist (Insufficient Evidence): {verdict}"
            verdict = (
                f"{verdict} Zero human ALS genetics, zero independent human CNS protein detections after PXD062542 "
                "quarantine, single-cohort microglial elevation vs. flat neuronal FBXL5 (p=0.175), failed chelation "
                "trials, and non-resolving QSM iron/myelin imaging (Lin 2026, PMID:43108579) hold causal polarity untested."
            )
            disproves = disproves.replace(
                "FAIR-ALS II (NCT03293069, N=372, 30 mg/kg/d) remains unreported (no posted ClinicalTrials.gov results, no posted ClinicalTrials.gov results)",
                "FAIR-ALS II (NCT03293069, N=372, 30 mg/kg/d) remains unreported as of Dec 2026 (no posted ClinicalTrials.gov results)",
            ).replace(
                "FAIR-ALS II (NCT03293069, N=372, 30 mg/kg/d) remains unreported (no posted ClinicalTrials.gov results",
                "FAIR-ALS II (NCT03293069, N=372, 30 mg/kg/d) remains unreported as of Dec 2026 (no posted ClinicalTrials.gov results",
            )
            disproves = disproves.replace(
                "no posted ClinicalTrials.gov results, no posted ClinicalTrials.gov results",
                "no posted ClinicalTrials.gov results",
            )
        elif acc_id == "EALS-031":
            disproves = disproves.replace(
                "gated on calibrated CSF pNfH <=3,700 pg/mL have completed.",
                "gated on calibrated CSF pNfH <=3,700 pg/mL have completed as of Dec 2026.",
            )
        elif acc_id == "EALS-032":
            disproves = disproves.replace(
                "remains unapproved by FDA/EMA (0 active US/EU Phase 3 trials",
                "remains unapproved by FDA/EMA as of Dec 2026 (0 active US/EU Phase 3 trials",
            )
        elif acc_id == "EALS-033":
            disproves = disproves.replace(
                "NCT04993755 remains unpublished in peer-reviewed form",
                "NCT04993755 remains unpublished in peer-reviewed form as of Dec 2026",
            )
        elif acc_id == "EALS-047":
            proves = proves.replace(
                "zero completed randomized ALS efficacy trials",
                "zero completed randomized ALS efficacy trials as of Dec 2026",
            )
        elif acc_id == "EALS-014":
            disproves = (
                f"{disproves}\n- GSE254209 CHMP7 eCLIP Control IP Quarantine (Al-Azzam 2024, PMID:39486415): "
                "Public GEO Control IPs contain 83.76% and 87.0% 45S rDNA and exhibit an epithelial/female lineage-sex mismatch against male XY Control Input. "
                "This quarantines all 11/11 public ALS-minus-Control intron comparisons while matched within-group fALS/sALS pairs preserve RNU6 enrichment (+0.7537 and +0.5541), keeping CHMP7 RNA-binding safety unproven pending donor-matched controls."
            )
        elif acc_id == "EALS-043":
            disproves = (
                f"{disproves}\n- Native CSF Peptidomics & Plasma Biomarker Confounders: "
                "Muqaku et al. 2025 native CSF peptidomics (PXD062419, PMID:40681694) is null for DPP6 (Simes p=0.803). "
                "For any plasma bridging, Shvetcov et al. 2026 (PMID:43159808, Answer ALS) identify a 44-protein immune-enriched plasma signature classifying APOE e4 genotype (AUC 0.98 in ALS, 0.86 in non-ALS MND) absent in iPSC motor-neuron multi-omics. "
                "Chia et al. 2025 Olink plasma panels (PMID:40830661) also enrich 19/33 skeletal-muscle proteins with 0 neuromuscular mimics in discovery/replication OND controls and UK Biobank random-forest precision 0.0126 at 0.055% prevalence."
            )
        elif acc_id == "EALS-044":
            disproves = (
                f"{disproves}\n- Native CSF Peptidomics & Plasma Biomarker Confounders: "
                "Muqaku et al. 2025 native CSF peptidomics (PXD062419, PMID:40681694) is null for DPP10 (p=0.210). "
                "Any plasma bridging requires APOE e4 genotype sensitivity checks after Shvetcov et al. 2026 (PMID:43159808; 44-protein APOE e4 plasma signature, AUC 0.98 in ALS) alongside Chia et al. 2025 Olink neuromuscular-mimic and low-prevalence precision guards (PMID:40830661; 0.0126 precision at 0.055% prevalence)."
            )
        elif acc_id == "EALS-045":
            disproves = (
                f"{disproves}\n- Native CSF Peptidomics & Plasma Biomarker Confounders: "
                "Muqaku et al. 2025 native CSF peptidomics (PXD062419, PMID:40681694) is null for CFL1 (p=0.695). "
                "Any plasma bridging also requires APOE e4 genotype checks (Shvetcov 2026 PMID:43159808; 44-protein APOE e4 plasma signature, AUC 0.98 in ALS) plus Chia 2025 Olink neuromuscular-mimic and low-prevalence precision guards (PMID:40830661). "
                "Beside ROCK-ALS (NCT03792490) and oral fasudil REAL (NCT05218668, Pena 2026 PMID:42372734), "
                "Trautwig 2025 DIA CSF ROCK2 is null (Pr(>F)=0.937), PDB 2ESM (PMID:16249185)/6ED6/7JNT/7JOV "
                "confirm conserved ATP pockets, and fasudil/hydroxyfasudil retain PKN1/PRKACA polypharmacology "
                "(Davies 2000 PMID:10998351)."
            )
        elif acc_id == "EALS-050":
            disproves = (
                f"{disproves}\n- Human ALS Prodrug Hydrolase Atlas (FAAH, FAAH2 & rs324420): "
                "Across 5 human CNS snRNA datasets from 4 studies, GTEx v10 spinal FAAH (66.86 TPM, 1.92x liver) is predominantly oligodendrocytic (Barretto preprint Oligo 43.80 vs Ctrl MN 2.09 CPM; NIH Oligo 35.13 vs MN 3.63 CPM). "
                "Adjusting NYGC ALS cord for oligodendrocyte markers (MOG/PLP1/MBP) collapses raw FAAH depletion (-0.506) to null cervical (+0.045, q=0.812) and lumbar (+0.180, q=0.100), while Barretto MN elevation tracks myelin ambient soup (MOG 7.6x). "
                "Human FAAH2 is 5.4x liver-skewed and absent in rodents (Wei 2006 PMID:17015445), ER-luminal ABHD12 (Joshi 2018 PMID:30237167) and extracellular ACHE (L-cysteine NMDA excitotoxicity, Olney 1990 PMID:2185543) constrain cytosolic release, and common FAAH rs324420 (p.Pro129Thr, global AF 21.52%, AFR 36.40%; Chiang 2004 PMID:15254019; Boileau 2015 PMID:26036940) modulates brain activity. "
                "Next-generation CNS cysteine prodrugs therefore require human S9/hepatocyte clearance, FAAH2-silence, P129T bridging, serine-hydrolase ABPP (van Esbroeck 2017 PMID:28596366), and glia-to-MN GSH transfer assays."
            )
        elif acc_id == "EALS-053":
            disproves = (
                f"{disproves}\n- Assay-Stratified Human cGAS SAR & ICH M12 Riluzole CYP1A2 Bounds: "
                "Stratifying ChEMBL binding assays aligns primary Lama 2019 (PMID:31113940) G140 (14.0 nM biochemical vs 1,700 nM cellular; via Zhao 2022 review PMID:35635952 regioisomer CHEMBL5174318) with G150 (10.2 nM primary biochemical vs 1,960 nM cellular; 1.37x G140-to-G150 biochemical ratio, 192x cellular shift). "
                "Ventus Compound 36 (PDB 9MDC, Cyr 2024 PMID:39691514) measures 32.0 nM Kinase-Glo versus 60.0 nM THP-1 LC-MS (1.88x cellular ratio), while Eli Lilly WO2024137752A1 (Sabnis 2024 editorial Patent Highlight PMID:39291029) reaches 2.0-8.0 nM biochemical with 0 THP-1 IC50s (CHEMBL5620249 cyanogenic -OCH2CN and 2-fluoroethoxy alerts vs clean CHEMBL5620136). "
                "Modeled 100 mg BID dosing (fu,p=0.10, CL/F=12 L/h) requires <=1-2 nM biochemical potency and ICH M12 riluzole CYP1A2 R1 Ki,u >20.0 uM (AUCR<1.25 >4.65-7.23 uM across fm 0.65-0.90). "
                "Separately, Yadav 2023 GSE190442 (PMID:36731429) pooled spinal Motoneurons carry 30.96% microglial AIF1 ambient soup (CD74 58.83, HLA-DRA 35.59 vs CHAT 6.17 CPM), reinforcing glial rather than intrinsic MN innate-immune attribution."
            )
        elif acc_id == "EALS-057":
            disproves = (
                f"{disproves}\n- Human Motor-Neuron Phosphosite Observability & NEK1 Mutants: "
                "Basal WT human i3 LMNs (Vargas 2026 PMID:41980068, 6,057 sites) directly detect CFAP410 S177, while Agarwal 2026 (PMID:42947405) shows NEK1 autophosphorylation mutants (NEK1 S14A/T156A/S418A) retain the kinase-dependent CFAP410 shift with exact site unmapped. "
                "In Smeyers 2025 basal TBK1-KO cortical iNeurons (PMID:41171761), flat canonical RB1CC1 pS222 (-0.08) with intact IKBKE leaves predicted TBK1-CFAP410 S201 phosphorylation unproven."
            )
        elif acc_id == "EALS-058":
            disproves = (
                f"{disproves}\n- Basal TBK1-KO Phosphoproteome Sensitivity, MN Observability & Bank-Stratified Lumbar Multiomes: "
                "Zero open human postmortem ALS CNS, TARDBP-KD neuronal, or inducible-mitophagy phosphoproteomes exist as of Dec 2026. "
                "In Smeyers 2025 basal cortical TBK1-KO iNeurons (PMID:41171761), canonical RB1CC1 pS222 reads flat (-0.08) under intact IKBKE, leaving null basal substrate readouts unproven, while Watts 2023 ALS iPSC-MNs (PMID:38314348) detect RB1CC1 S222 and Vargas 2026 WT i3 LMNs (PMID:41980068) detect PRKD2 S710. "
                "AMPK-mediated inhibitory RIPK1 pS416 (human pS416 / murine pS415, Zhang 2023 PMID:37384704; distinct from unmeasured TBK1 target T189, Xu 2018 PMID:30146158) dips only nominally (Welch q=0.418 across 647 watch sites). "
                "Separately, adult spinal atlas Yadav 2023 (PMID:36731429, GSE190442) anchors healthy lineage specificity, whereas Barretto preprint GSE330130 lumbar multiomes suffer brain-bank confounding (Fisher p=0.0045, 0 FDR regulons; nominal within-bank microglial enrichment p=0.0152 includes TBK1)."
            )
        elif acc_id == "EALS-055":
            proves = proves.replace(
                "NYGC Visium lumbar ventral horn (GSE330224",
                "Barretto Visium lumbar ventral horn (GSE330224",
            ).replace(
                "and NYGC lumbar spinal microglia (GSE330130 n=11 vs 9: -0.7796, Welch p=0.00510, OLS adj p=0.0290; ambient neuronal RNA caveat)",
                "and unstratified Barretto lumbar spinal microglia (GSE330130 n=11 vs 9: -0.7796, Welch p=0.00510, OLS adj p=0.0290; ambient neuronal RNA caveat; quarantined for near-complete bank and ~3x median PMI confounding plus SD004/16 Edinburgh and NEUDM397JGD NYGC overlaps)",
            )
            disproves = (
                f"{disproves} Miedema et al. 2025 semantic dementia proteomics (PMID:40713859) carries a wording erratum "
                "(PMID:41137098) with 0 data changes. Separately, Dargan 2025 PXD054548 (PMID:40737092) quarantines "
                "6/6 HNRNPA1-Neurite-KD proteomics runs for Boyden soma leakage (WT_NS rho=-0.566, LMNB1=+0.504; "
                "FUS-Soma-KD_5 4,437 vs 5,472-5,654 proteins), independent of CYFIP2's GSE299341 TDP-43-KD RNA loss."
            )
        proves, disproves = _apply_v280_dossier_updates(acc_id, proves, disproves)
        proves, disproves = _apply_v2160_dossier_updates(acc_id, proves, disproves)
        proves, disproves = _apply_v2170_dossier_updates(acc_id, proves, disproves)
        proves, disproves = _apply_v2192_dossier_updates(acc_id, proves, disproves)
        proves, disproves = _apply_v2193_dossier_updates(acc_id, proves, disproves)
        item = {
            "hyp": polish_evergreen_prose(hyp),
            "sub": polish_evergreen_prose(sub),
            "causal": causal_lbl,
            "verdict": polish_evergreen_prose(verdict),
            "proves": polish_evergreen_prose(proves),
            "disproves": polish_evergreen_prose(disproves),
            **{k: (polish_evergreen_prose(v) if k == "edge_text" else v) for k, v in edges_map[acc_id].items()},
        }
        if acc_id in TRIAGE_V2_SPECS:
            item["triage_v2"] = _polish_triage_v2(TRIAGE_V2_SPECS[acc_id])
        assert len(hyp) >= 60 and hyp not in {verdict, proves, disproves}, f"{pid}: invalid or duplicated hypothesis summary"
        assert not pid.startswith("L") or len(sub) <= 90, f"{pid}: living-intake dossier h2 subtitle too long ({len(sub)} > 90 chars): {sub}"
        blob = " ".join(_collect_strings(item))
        assert "/100" not in blob, f"{pid}: /100 score leaked in summary projection: {blob}"
        assert blob.count("(") == blob.count(")"), f"{pid}: unbalanced parentheses in summary projection: {blob}"
        assert item["verdict"] != item["proves"] and item["verdict"] != item["disproves"], f"{pid}: duplicated verdict in summary projection"
        assert not re.search(
            r"\bcarbonals\b|\bv0\b|\bD003\b|\bD045\b|\bDS045\b|Phase\s*3A|intake|typo|PASS_CLEAN_GE2MM|CAUTION_1MM|WARN_1MM|TIER_3_EXPLORATORY|TIER_4_PARKED|more_in_JSON|Tab\s+3\s+#\d+",
            blob,
            re.I,
        ), f"{pid}: uncleaned token in summary projection: {blob}"
        assert not re.search(r"(?<!gnomAD\s)(?<!AlphaGenome\s)(?<!Targets\s)\bv[1-9]\.[0-9]", blob), (
            f"{pid}: internal release version tag leaked in evergreen summary projection: {blob}"
        )
        assert not re.search(
            r"\b(?:Stepped\s+down|Recalibrated\s+to|Arm\s+A/B\s+unbundling|supersedes\s+earlier|replacing\s+retired|remain\s+retired|Elevated\s+within|Added\s+in\s+Tier|Adjudicated\s+in\s+Tier|Reclassified\s+as)\b|\[(?:PREPRINT|MODEL_PRIOR|MEASURED)\]",
            blob,
            re.I,
        ), f"{pid}: changelog verb or raw tag leaked in evergreen summary projection: {blob}"
        assert not re.search(r"(?<!Window\s)(?<!Windows\s)#[1-9]\s*[-–]\s*#[1-9]", blob), (
            f"{pid}: unexplained bare window range (#a-#b) in summary projection: {blob}"
        )
        assert not re.search(
            r"\$\s*\d|\b(?:capital|dollar|dollars|cheap|cheaper|cheapest|budget|budgets|expensive|inexpensive|fund|funds|funding|funded|cost|costs|costing|evoi)\b",
            blob,
            re.I,
        ), f"{pid}: financial/capital leak in summary projection: {blob}"
        out[acc_id] = item
    return out
