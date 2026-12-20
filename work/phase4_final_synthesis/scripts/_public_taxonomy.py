"""True biological/evidence-origin cohorts, cis-regulatory mechanisms, and public prose/modality sanitizers for ExploreALS."""
from __future__ import annotations

import re

COHORT_DEFS: list[tuple[str, str]] = [
    ("GENETICS_MENDELIAN_GWAS", "Human ALS Genetics: Mendelian & GWAS"),
    ("TDP43_SPLICING_APA", "TDP-43 Cryptic Splicing & Polyadenylation"),
    ("CNS_TISSUE_OMICS", "Human CNS Spatial, snRNA & Subcellular Omics"),
    ("CSF_AND_PHYSIOLOGY", "Antemortem CSF Proteomics & Physiology"),
    ("CLINICAL_TRIALS_SUBGROUPS", "Human ALS Clinical Trials & Subgroups"),
    ("IPSC_PHENOTYPIC_SCREEN", "Patient iPSC-MN Phenotypic Screen (Bye 2025)"),
]

MONOGRAPH_SHORT_LABELS: dict[str, str] = {
    "EALS-001": "UNC13A",
    "EALS-002": "STMN2",
    "EALS-006": "KCNQ2",
    "EALS-030": "SARM1",
    "EALS-031": "Aldesleukin",
    "EALS-034": "ATG4B",
    "EALS-037": "CELF5",
    "EALS-007": "IL1RL1 / sST2",
}

EVIDENCE_COHORT_BY_EALS: dict[str, str] = {
    "EALS-030": "GENETICS_MENDELIAN_GWAS", "EALS-001": "GENETICS_MENDELIAN_GWAS",
    "EALS-022": "GENETICS_MENDELIAN_GWAS", "EALS-015": "GENETICS_MENDELIAN_GWAS",
    "EALS-023": "GENETICS_MENDELIAN_GWAS",
    "EALS-006": "TDP43_SPLICING_APA", "EALS-002": "TDP43_SPLICING_APA",
    "EALS-034": "TDP43_SPLICING_APA", "EALS-037": "TDP43_SPLICING_APA",
    "EALS-038": "TDP43_SPLICING_APA", "EALS-035": "TDP43_SPLICING_APA",
    "EALS-036": "TDP43_SPLICING_APA", "EALS-039": "TDP43_SPLICING_APA",
    "EALS-040": "TDP43_SPLICING_APA", "EALS-041": "TDP43_SPLICING_APA",
    "EALS-042": "TDP43_SPLICING_APA",
    "EALS-007": "CNS_TISSUE_OMICS", "EALS-014": "CNS_TISSUE_OMICS",
    "EALS-018": "CNS_TISSUE_OMICS", "EALS-016": "CNS_TISSUE_OMICS",
    "EALS-046": "CNS_TISSUE_OMICS",
    "EALS-017": "CSF_AND_PHYSIOLOGY", "EALS-043": "CSF_AND_PHYSIOLOGY",
    "EALS-044": "CSF_AND_PHYSIOLOGY", "EALS-045": "CSF_AND_PHYSIOLOGY",
    "EALS-005": "CSF_AND_PHYSIOLOGY",
    "EALS-031": "CLINICAL_TRIALS_SUBGROUPS", "EALS-013": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-032": "CLINICAL_TRIALS_SUBGROUPS", "EALS-003": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-033": "CLINICAL_TRIALS_SUBGROUPS", "EALS-026": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-019": "CLINICAL_TRIALS_SUBGROUPS", "EALS-020": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-004": "CLINICAL_TRIALS_SUBGROUPS", "EALS-012": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-024": "CLINICAL_TRIALS_SUBGROUPS", "EALS-021": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-049": "CLINICAL_TRIALS_SUBGROUPS",
    "EALS-047": "IPSC_PHENOTYPIC_SCREEN", "EALS-008": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-009": "IPSC_PHENOTYPIC_SCREEN", "EALS-010": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-011": "CSF_AND_PHYSIOLOGY", "EALS-025": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-027": "IPSC_PHENOTYPIC_SCREEN", "EALS-028": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-029": "TDP43_SPLICING_APA", "EALS-048": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-050": "IPSC_PHENOTYPIC_SCREEN", "EALS-051": "IPSC_PHENOTYPIC_SCREEN",
    "EALS-052": "IPSC_PHENOTYPIC_SCREEN", "EALS-053": "CNS_TISSUE_OMICS",
    "EALS-054": "TDP43_SPLICING_APA", "EALS-055": "TDP43_SPLICING_APA",
    "EALS-056": "GENETICS_MENDELIAN_GWAS", "EALS-057": "GENETICS_MENDELIAN_GWAS",
    "EALS-058": "GENETICS_MENDELIAN_GWAS",
    "EALS-059": "TDP43_SPLICING_APA",
    "EALS-060": "TDP43_SPLICING_APA",
    "EALS-061": "TDP43_SPLICING_APA",
    "EALS-062": "GENETICS_MENDELIAN_GWAS",
}


def resolve_cis_mechanism(gene: str, raw_mode: str) -> str:
    if gene in {"STMN2", "TRAPPC12", "DLGAP1", "PTPRT"} or "ALE" in raw_mode or "A3SS" in raw_mode:
        return "CRYPTIC_ALE_PAS_BLOCK"
    if gene == "KCNQ2" or raw_mode.startswith("INCLUDE_"):
        return "CONSTITUTIVE_EXON_INCLUSION"
    if gene == "ELK1" or "3EXT" in raw_mode:
        return "DISTAL_3UTR_EXTENSION"
    return "CRYPTIC_EXON_SKIP"


def resolve_cis_role(acc_id: str, raw_role: str) -> str:
    if raw_role == "CORE_3PLEX":
        return "MULTIPLEX_CORE"
    if raw_role == "DEFERRED_4TH_CANDIDATE":
        return "EXCLUDED_ALU_REPEAT"
    if acc_id in {"EALS-034", "EALS-037"}:
        return "SINGLE_LOCUS_LEAD"
    return "EXPLORATORY_LOCUS"


def resolve_cis_mode_code(gene: str, raw_mode: str) -> str:
    if gene == "STMN2":
        return "CRYPTIC_EXON2A_3SS_PAS_BLOCK"
    return raw_mode


def sanitize_public_modality(raw_mod: str) -> str:
    s = str(raw_mod or "").strip()
    if "_" in s and " " not in s.split("(")[0]:
        s = (
            s.replace("Dropped_Failed_Human_ALS_Clinical_Regimen_", "Failed ALS clinical regimen: ")
            .replace("Dropped_Deprioritized_Tested_Regimen_", "Deprioritized tested regimen: ")
            .replace("Dropped_PK_or_Safety_Infeasible_Regimen_", "Failed CNS PK/safety regimen: ")
            .replace("Dropped_Failed_Human_CNS_PK_Safety_Regimen_", "Failed CNS PK/safety regimen: ")
            .replace("Dropped_Confounded_Postmortem_Transcriptomic_Target_", "Assay-confounded screen regimen: ")
            .replace("Dropped_Unbound_CNS_PK_Deficit_", "Failed CNS PK exposure: ")
            .replace("2OMOE", "2'-O-MOE").replace("POPS", "PO/PS").replace("TLock", "T-Lock")
            .replace("ARM_TIR", "ARM-TIR").replace("ASHA624", "ASHA-624").replace("72mg", "72 mg")
            .replace("Half_Life_Extended", "Half-Life-Extended").replace("ECM_Anchored", "ECM-Anchored")
            .replace("Anti_C1q", "Anti-C1q").replace("Allele_Specific", "Allele-Specific")
            .replace("Neuron_Selective", "Neuron-Selective").replace("Non_Covalent", "Non-Covalent")
            .replace("Non_Orthosteric", "Non-Orthosteric").replace("Non_Chelating", "Non-Chelating")
            .replace("KV7_2_7_3", "Kv7.2/7.3").replace("Kv7_2_7_3", "Kv7.2/7.3").replace("NaV1_6", "NaV1.6")
            .replace("CTail_aa324_328", "C-Tail (aa 324-328 SKECF)").replace("CTail_aa320_328", "C-Tail (aa 324-328 SKECF)").replace("Early_Onset_LE12m", "Early-Onset (<=12m)")
            .replace("LE12m", "<=12m").replace("3Plex", "3-Plex").replace("Exon5", "Exon-5")
            .replace("Exon2a", "Exon-2a").replace("Intron20", "Intron-20").replace("Intron8", "Intron-8")
            .replace("Intron9", "Intron-9").replace("Intron15", "Intron-15").replace("TDP43", "TDP-43")
            .replace("PreissHandler", "Preiss-Handler").replace("ERAD_Sparing", "ERAD-Sparing")
            .replace("aa324_328", "aa 324-328").replace("aa320_328", "aa 324-328").replace("Q48_to_Q72h", "q48h-q72h")
            .replace("LINE1_RT", "LINE-1 RT").replace("TPN101", "TPN-101").replace("JAK2_Sparing", "JAK2-Sparing")
            .replace("Inter_Protomer", "Inter-Protomer").replace("Neurovascular_Shuttled", "Neurovascular-Shuttled")
            .replace("3UTR", "3'-UTR").replace("Zone1", "Zone 1").replace("ISS_IPA", "ISS/IPA")
            .replace("CRISPRi_CRISPRa", "CRISPRi/CRISPRa").replace("SUN1_CHMP7", "SUN1-CHMP7")
            .replace("Brain_Penetrant", "Brain-Penetrant").replace("Low_Dose", "Low-Dose").replace("IL2", "IL-2")
            .replace("TYK2_JAK1", "TYK2/JAK1").replace("Tier4", "Tier 4").replace("Window5", "Window #5")
            .replace("ASO13", "ASO 13").replace("PK_Safety", "PK/Safety")
            .replace("Beta4_Selective", "Beta4-Selective").replace("Exon1", "Exon-1")
            .replace("Pre_Selectivity_Gate", "(Pre-Selectivity Gate)")
            .replace("Pre_Coloc_Gate", "(Pre-Coloc Gate)")
            .replace("pH_Windowed", "pH-Windowed")
            .replace("_", " ")
        )
    return sanitize_public_prose(s)


_AUDIT_FILE_TOK_RE = re.compile(r"[A-Za-z0-9_/-]*audit[A-Za-z0-9_.-]*\.(?:py|csv|json|bed|gz)", re.I)


def deaudit_prose(txt: str) -> str:
    s = str(txt or "")
    if "audit" not in s.lower():
        return s
    protected: list[str] = []

    def _stash(m: re.Match[str]) -> str:
        protected.append(m.group(0))
        return f"__AUDPATH_{len(protected) - 1}__"

    s = _AUDIT_FILE_TOK_RE.sub(_stash, s)
    s = re.sub(r"\boff-target\s+safety\s+audit\b", "off-target safety screen", s, flags=re.I)
    s = re.sub(r"\boff-target\s+hybridization\s+audit\b", "off-target hybridization screen", s, flags=re.I)
    s = re.sub(r"\boff-target\s+audit\b", "off-target hybridization screen", s, flags=re.I)
    s = re.sub(r"\bhybridization\s+audit\b", "hybridization screen", s, flags=re.I)
    s = re.sub(r"\bAudit\s+of\s+(published\s+catalog|baseline\s+intake|baseline\s+annotation)\b", r"Verification of \1", s)
    s = re.sub(r"\baudit\s+of\s+(published\s+catalog|baseline\s+intake|baseline\s+annotation)\b", r"verification of \1", s)
    s = re.sub(r"\bindependent\s+statistical\s+audit\b", "independent statistical review", s, flags=re.I)
    s = re.sub(r"\bChemical\s+registry\s+audit\b", "Chemical registry verification", s)
    s = re.sub(r"\bchemical\s+registry\s+audit\b", "chemical registry verification", s)
    s = re.sub(r"\bLive\s+API\s+audit\b", "Live API verification", s)
    s = re.sub(r"\blive\s+API\s+audit\b", "live API verification", s)
    s = re.sub(r"\bcysteine\s+auditing\b", "cysteine mapping", s, flags=re.I)
    s = re.sub(r"\bprogrammatically\s+audited\b", "programmatically verified", s, flags=re.I)
    s = re.sub(
        r"\b(clinical\s+trial|clinical\s+safety|sponsor\s+clinical|registry|CT\.gov|prior-art|literature|EuropePMC|medchem|safety|trajectory)\s+audits\b",
        r"\1 reviews",
        s,
        flags=re.I,
    )
    s = re.sub(
        r"\b(clinical\s+trial|clinical\s+safety|sponsor\s+clinical|registry|CT\.gov|prior-art|literature|EuropePMC|medchem|safety|trajectory)\s+audit\b",
        r"\1 review",
        s,
        flags=re.I,
    )
    s = re.sub(r"\b(primer|contrast-inversion)\s+audit\b", r"\1 check", s, flags=re.I)
    s = re.sub(
        r"\b(contact|splice-site|exon|null\s+allele|promiscuity|pseudobulk|OLS|protein|Bridge)\s+audit\b",
        r"\1 analysis",
        s,
        flags=re.I,
    )
    s = re.sub(r"(^|[.;:]\s+)Audit\s+(?=[A-Z0-9])", r"\1Evaluate ", s)
    s = re.sub(r"\band\s+audit\s+(?=[A-Za-z0-9])", "and evaluate ", s)
    s = re.sub(r";\s+audit\s+(?=[A-Za-z0-9])", "; evaluate ", s)
    s = re.sub(r"\bAudited\b", "Evaluated", s)
    s = re.sub(r"\baudited\b", "evaluated", s)
    s = re.sub(r"\bAuditing\b", "Inspecting", s)
    s = re.sub(r"\bauditing\b", "inspecting", s)
    s = re.sub(r"\bAudits\b", "Reviews", s)
    s = re.sub(r"\baudits\b", "reviews", s)
    s = re.sub(r"\bAudit\b", "Analysis", s)
    s = re.sub(r"\baudit\b", "analysis", s)
    for idx, orig in enumerate(protected):
        s = s.replace(f"__AUDPATH_{idx}__", orig)
    return s


def sanitize_public_prose(txt: str) -> str:
    s = str(txt or "")
    if not s:
        return s
    s = s.replace("[MEASURED] vs [MODEL_PRIOR] tags", "empirical vs. modeled-estimate tags")
    s = s.replace(", MODEL_PRIOR]", ", modeled estimate]")
    s = re.sub(r"\[MODEL_PRIOR,\s*([^\]]+)\]", r"(modeled estimate; \1)", s)
    s = re.sub(r",\s*\[MODEL_PRIOR:\s*([^\]]+)\]\s+(?=sits\b)", r", modeled unbound CNS exposure (\1) ", s)
    s = re.sub(r"\[MODEL_PRIOR:\s*([^\]]+)\]", r"(modeled estimate: \1)", s)
    s = re.sub(r"\b(the|a|an)\s+\[MODEL_PRIOR\]\s+", r"\1 modeled ", s, flags=re.I)
    s = re.sub(r"^\[MODEL_PRIOR\]\s+modeled\b", "Modeled", s, flags=re.I)
    s = re.sub(
        r"^\[MODEL_PRIOR\]\s+([A-Za-z0-9\-]+)",
        lambda m: "Modeled: " + (
            m.group(1)
            if m.group(1).startswith(("Schoenfeld", "SantaLucia", "Binomial", "MWC", "PDB", "CLSI", "ICH", "ALS", "CSF", "NHP"))
            else m.group(1)[0].lower() + m.group(1)[1:]
        ),
        s,
    )
    s = re.sub(r"^\[(?:MEASURED|MODEL_PRIOR|PRIOR)\]\s*", "", s)
    s = s.replace(" [MEASURED]", "").replace("[MEASURED] ", "").replace("[MEASURED]", "empirically measured")
    s = re.sub(r"([,;:\(]\s*)\[MODEL_PRIOR\]\s+", r"\1modeled ", s)
    s = re.sub(r"\blow\s+\[MODEL_PRIOR\]\s+", "low modeled ", s, flags=re.I)
    s = s.replace("[MODEL_PRIOR] ", "modeled ").replace(" [MODEL_PRIOR]", " (modeled estimate)")
    s = s.replace("[MODEL_PRIOR]", "modeled estimate")
    s = s.replace("[PRIOR] ", "Modeled: ")
    s = re.sub(r"\s+\[preprint\]", " (preprint)", s, flags=re.I)
    s = re.sub(r"\[preprint\]", "preprint", s, flags=re.I)
    s = re.sub(
        r"([;,])?\s*(?:zero|no)\s+21\s*CFR\s*312\.23\(b\)\s*(?:external\s+)?right[- ]of[- ]reference(?:\s+to\s+[A-Za-z0-9/\-]+)?",
        lambda m: (m.group(1) or ",") + " standalone single-agent toxicology qualification",
        s,
        flags=re.I,
    )
    s = re.sub(r"\(\s*[;,]?\s*standalone single-agent toxicology qualification\s*\)", "(standalone single-agent toxicology qualification)", s)
    s = re.sub(r"ICH\s+M3\(R2\)\s*/\s*21\s*CFR\s*312\.23\(b\)", "ICH M3(R2)", s, flags=re.I)
    s = re.sub(r"\b21\s*CFR\s*312\.23(?:\(b\))?\b\s*", "", s, flags=re.I)
    s = re.sub(r"\bStage\s+2\s+21\s*CFR\s*300\.50\s+genotype-stratified\b", "factorial, genotype-stratified", s, flags=re.I)
    s = re.sub(r"\b21\s*CFR\s*300\.50\s+genotype-stratified\b", "factorial, genotype-stratified", s, flags=re.I)
    s = re.sub(r"FDA co-development guidance\s*/\s*21\s*CFR\s*300\.50\s+factorial contribution principles", "factorial combination-contribution principles", s, flags=re.I)
    s = re.sub(r"\b21\s*CFR\s*300\.50\b(?!\s+(?:factorial|principles|design|contribution))", "factorial combination-contribution principles", s, flags=re.I)
    s = re.sub(r"\b21\s*CFR\s*300\.50\b\s*", "factorial ", s, flags=re.I)
    s = re.sub(r"\bsponsor-owned\s+ICH\s+M3\(R2\)", "dedicated single-agent ICH M3(R2)", s, flags=re.I)
    s = re.sub(r"\bin\s+Track\s+A/B\s+trials\b", "in clinical and target-directed ALS trials", s, flags=re.I)
    s = re.sub(r"\bCore\s+Track\s+B\s+target\b", "Core molecular target", s, flags=re.I)
    s = re.sub(r"\bas\s+Track\s+A\s+positive\s+clinical\b", "as established positive clinical", s, flags=re.I)
    s = re.sub(r"\bTrack\s+A\b", "clinical regimen", s)
    s = re.sub(r"\bTrack\s+B\b", "molecular target", s)
    s = re.sub(r"\bStage-0\b", "Pre-trial", s)
    s = re.sub(r"\bStage-\(ii\)\s+partially\s+nuclear-TDP-43-depleted\s*/\s*pre-inclusion", lambda m: ("Early" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} else "early") + " pre-inclusion (partially nuclear-TDP-43-depleted)", s, flags=re.I)
    s = re.sub(r"\bStage-\(ii\)\s+partially\s+TDP-43-depleted", lambda m: ("Early" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} else "early") + " pre-inclusion (partially nuclear-TDP-43-depleted)", s, flags=re.I)
    s = re.sub(r"\bStage-\(ii\)\s+pre-inclusion", lambda m: ("Early" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} else "early") + " pre-inclusion", s, flags=re.I)
    s = re.sub(r"\bStage-\(ii\)", lambda m: ("Early" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} else "early") + " pre-inclusion (partially TDP-43-depleted)", s, flags=re.I)
    s = s.replace(") Stage 1 Intron-4/Exon-5/Intron-5", ") Intron-4/Exon-5/Intron-5")
    s = s.replace("Evaluated in Stage 2 under", "Evaluated combinatorially under")
    s = s.replace("and Stage 2 rs12973192", "and combinatorial rs12973192")
    s = re.sub(r"\bStage\s+1-gated\b", "Single-agent-qualified", s)
    s = re.sub(
        r"\bStage\s+1\b(?=\s+(?:single-entity|dense|ICH|NHP|\(>=50))",
        lambda m: "Preclinical" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} or s[m.start() - 1] == "\n" else "preclinical",
        s,
    )
    s = re.sub(
        r"\bStage\s+2\b(?=\s+(?:factorial|genotype-stratified|testing|evaluates|multiplex|co-dosing|splice))",
        lambda m: "Combinatorial" if m.start() == 0 or s[max(0, m.start() - 2) : m.start()].strip() in {".", ":", ";"} or s[m.start() - 1] == "\n" else "combinatorial",
        s,
    )
    s = re.sub(r"\bcombinatorial\s+factorial\s+combination-contribution\s+principles\s+genotype-stratified\b", "factorial, genotype-stratified", s, flags=re.I)
    s = s.replace("Combinatorial factorial combination testing", "Factorial combination testing")
    s = re.sub(r"\bcombinatorial\s+factorial\b", "factorial combination", s, flags=re.I)
    s = s.replace("factorial combination combination-contribution principles combination testing", "factorial combination-contribution testing")
    s = re.sub(r"\((EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\)", r"(\1)", s)
    s = re.sub(r"\bBio\s+#([1-9])\b", r"Evidence #\1", s)
    s = re.sub(r"\bunder\s+Epistemic\s+Asymmetry\b:?", "", s, flags=re.I)
    s = re.sub(r"\b(?:the\s+)?Epistemic\s+Asymmetry(?:\s+Rule)?\b", "the Untested != Falsified triage rule", s, flags=re.I)
    s = s.replace("valid the Untested != Falsified triage rule retention", "retention under the Untested != Falsified triage rule")
    s = s.replace("in-memory the Untested != Falsified triage rule", "in-memory Untested != Falsified triage-rule")
    s = re.sub(r"\bBatch\s+[1-6]\b", "cohort re-analysis", s)
    s = re.sub(r"\bkill[- ]gates\b", "No-Go criteria", s, flags=re.I)
    s = re.sub(r"\bkill[- ]gate\b", "No-Go criterion", s, flags=re.I)
    s = s.replace("(ese_motifs=0)", "(0 disrupted ESE motifs)")
    s = re.sub(r"(?:\bmodeled\s+)?Tm_phys~64C", "modeled Tm ~64C", s)
    s = re.sub(r"(modeled\s+(?:2'-MOE\s+)?Tm\s*~[0-9.]+C)\s*(?:\(modeled\s+estimate\)|modeled\b)", r"\1", s)
    s = s.replace("Exon_up-chr9:76641980-76641790-Exon_dn", "flanking canonical MANE Exon 12 (chr9:76644739-76644909(-)) and Exon 13 (chr9:76638186-76638288(-)) (RefSeq Exons 11-12)")
    s = s.replace("load_brown2022_splicing(verify_hash=True)", "Checksum-verified Brown 2022 MAJIQ junction table")
    s = re.sub(r"\bClean\s*>=2mm\b", "Clean (>=2 mismatches)", s)
    s = re.sub(r"\bclean\s*>=2mm\b", "clean (>=2 mismatches)", s)
    s = re.sub(r"\bpm2_25\b", "25bp-SS 2mm", s)
    s = re.sub(r"\bpm1_50\b", "50bp-SS 1mm", s)
    s = re.sub(r"\b(?:Audit of\s+)?baseline annotation\b", "Published catalog check:", s, flags=re.I)
    s = re.sub(r"\b(?:Frozen|Upstream)\s+Baseline\b", "prior literature catalog", s, flags=re.I)
    s = s.replace("integrating Round 2 hardening", "with multi-cohort verification")
    s = s.replace("6-cohort ST7 null", "6-cohort Bryce-Smith Suppl. Table 7 null")
    s = s.replace("6-Tier Cis-Safety dossier sync", "cross-registry dossier verification")
    s = s.replace("verify_carbon_als", "verify_explore_als")
    s = re.sub(r"\bDS045_TRAUT\b", "Trautwig 2025 CSF", s)
    s = re.sub(r"\bTrautwig\s+2025\s+CSF\s+CSF\b", "Trautwig 2025 CSF", s)
    s = re.sub(r"\bDS003_PB\b", "Pineda 2024 snRNA-seq", s)
    s = s.replace("neuronal-mass-residualized residualization", "neuronal-proportion residualization")
    s = s.replace("neuronal-mass-residualized mn_neur_z", "neuronal-proportion-residualized")
    s = re.sub(r"\bmn_neur_z\b", "neuronal-proportion z-score", s)
    s = s.replace("neuronal-mass-residualized neuronal-proportion z-score", "neuronal-proportion-residualized")
    s = re.sub(
        r"\bde\s+novo\b(?!\s+(?:mutation|mutations|variant|variants|germline|chemical|biologic|sphingolipid|ceramide|guanosine|purine|pyrimidine|nucleotide|synthesis|biosynthesis|lipogenesis|methylation|assembly|design|splice|splice-site|cryptic))",
        "untargeted",
        s,
        flags=re.I,
    )
    s = s.replace("Not a novel white-space discovery asset;", "Not a novel therapeutic target discovery candidate;")
    s = s.replace("GOVERNANCE GUARDRAIL:", "Protocol Scope:")
    s = s.replace("GOVERNANCE_WATCH", "Retention-Gate Watch")
    s = s.replace("taste is downgraded to", "translational priority is tempered by")
    s = s.replace("Two major risks lower scientific taste", "Two major risks temper biological priority")
    s = s.replace("Tier 2 · Focused Gate First", "Tier 2 · Validation Gate")
    s = re.sub(r"\bUnbiased\s+Cryptic-Splice\s+Lead\b", "Transcriptome-Wide Cryptic-Splice Lead", s)
    s = re.sub(r"\bunbiased\s+(?=(?:TDP-43\s+)?cryptic-splicing\s+discovery)", "transcriptome-wide ", s, flags=re.I)
    s = re.sub(r",\s*0 chemically modified synthesis-ready ASO sequences", "", s)
    s = re.sub(r"\(0 chemically modified synthesis-ready ASO sequences\)", "(1-based GRCh38 target coordinates)", s)
    s = s.replace("selective=False:", "non-selective:").replace("selective=False)", "non-selective)")
    s = s.replace(" (annot_status=annotated) as non-selective (non-selective:", " (annotated) as non-selective (")
    s = s.replace("hasResults=false", "no posted ClinicalTrials.gov results").replace("hasResults=False", "no posted ClinicalTrials.gov results")
    s = s.replace("ACTIVE_NOT_RECRUITING", "Active, not recruiting").replace("NOT_YET_RECRUITING", "Not yet recruiting")
    s = s.replace("Wk24 OG000 ", "Wk24 open-label extension ")
    s = s.replace("is NOT_IN_TABLE (null) in Zhang 6i_TDP43", "was not detected in Zhang 2026 TDP-43+ spinal Visium")
    s = s.replace("in Zhang 6i_TDP43", "in Zhang 2026 TDP-43+ spinal Visium").replace("Zhang 6i_TDP43", "Zhang 2026 TDP-43+ spinal Visium")
    s = s.replace("Zhang 6d_MN", "Zhang 2026 cervical MN-niche Visium").replace("6d_MN", "cervical MN-niche Visium").replace("6i_TDP43", "TDP-43+ spinal Visium")
    s = s.replace(". modeled One-sided", ". Modeled one-sided")
    s = s.replace("human clinical efficacy proof, possesses", "human clinical efficacy proof, but possesses")
    s = s.replace("Because unmodified q4w IT Fab washes out (t1/2 ~12 h), retaining EALS-018", "Unmodified q4w IT Fab washes out (t1/2 ~12 h), so EALS-018 is retained")
    s = s.replace("purityMeanR2=", "mean LD R2=")
    s = s.replace("boundary_dist_bp=0", "0 bp from splice boundary")
    s = re.sub(r"\bBA4_Exc\b", "BA4 excitatory neurons", s)
    s = re.sub(r"\bBA9_Exc\b", "BA9 excitatory neurons", s)
    s = re.sub(r"\bBA4_Astro\b", "BA4 astrocytes", s)
    s = re.sub(r"\bL5_Exc\b", "L5 excitatory neurons", s)
    s = re.sub(r"\bliving-CSF\b", "antemortem CSF", s)
    s = re.sub(r"\bLiving-CSF\b", "Antemortem CSF", s)
    s = re.sub(r"\ba\s+antemortem\b", "an antemortem", s)
    s = re.sub(r"\bA\s+antemortem\b", "An antemortem", s)
    s = re.sub(r"\bdeconfound\b", "control for confounding from", s, flags=re.I)
    s = s.replace("epistatically suppressing", "co-transcriptionally suppressing")
    s = s.replace("NMNAT2-epistatic", "NMNAT2-coupled")
    s = s.replace("ARM-TIR T-lock glues (ASHA-624 class;", "ARM-TIR octamer stabilizers (PDB 7ANW/7DJT structural class; benchmarking preclinical ASHA-624 and")
    s = s.replace("orthogonally to STMN2", "independently of STMN2")
    s = s.replace("leaving orthogonal STMN2 and KCNQ2 pathways", "leaving independent STMN2 and KCNQ2 pathways")
    s = s.replace("as an orthogonal presynaptic multiplex splice-rescue anchor", "as a non-overlapping presynaptic multiplex splice-rescue component")
    s = s.replace("is orthogonal (DIA", "is uncorrelated (DIA")
    s = s.replace("in our reanalysis of Zhang 2026", "in re-analyzed Zhang 2026")
    s = s.replace("motivating our project's prospective trial-design choices", "motivating prospective trial-design choices")
    s = s.replace("hypothesized 180 nM serum C1q sink modeled while", "hypothesized 180 nM serum C1q sink (modeled estimate), while")
    s = s.replace("JAK1-vs-neuronal-JAK2 catch-22", "JAK1-vs-neuronal-JAK2 trade-off")
    s = s.replace("creates a mechanistic catch-22", "creates a mechanistic trade-off")
    s = s.replace("rather than a novel discovery asset", "rather than a novel therapeutic discovery candidate")
    s = s.replace("opposite-sign", "opposite-direction")
    s = s.replace("wrong sign for inhibition", "opposing direction for inhibition")
    s = s.replace("cell-type-resolved sign test", "cell-type-resolved directionality test")
    s = s.replace("opposite phospho-sign", "opposite phosphorylation state")
    s = s.replace("Cell-type & polarity split", "Cell-type & directionality split")
    s = s.replace("opposite SCFD1 polarity", "opposite SCFD1 directionality")
    s = s.replace("nuclear SRF-trophic sign", "nuclear SRF-trophic directionality")
    s = s.replace("epistasis deconvolution", "pathway deconvolution")
    s = s.replace("wrong-sign OMIM", "opposite-direction OMIM")
    s = s.replace("sensor polarity", "sensor directionality")
    s = s.replace("multiplex polyanion/DRG margin", "total intrathecal ASO dose")
    s = s.replace("(TRL_5;", "(Phase 2a PK/PD-proven;")
    s = re.sub(
        r"\[(?:v2\.2|registry)\s+erratum:\s*(?:prior\s+)?CTR20253552\s+is\s+(?:Sironax\s+)?SIR4156\s+NAMPT\s+activator(?:,\s*not\s+SIR2501)?\]",
        "(distinct from Sironax's NAMPT activator SIR4156, CTR20253552)",
        s,
        flags=re.I,
    )
    s = s.replace("v2.2 erratum: CTR20253552 is Sironax SIR4156 NAMPT activator, not SIR2501", "distinct from Sironax's NAMPT activator SIR4156, CTR20253552")
    s = s.replace("registry erratum: CTR20253552 is Sironax SIR4156 NAMPT activator, not SIR2501", "distinct from Sironax's NAMPT activator SIR4156, CTR20253552")
    s = re.sub(r"\)\s*\(preprint\)", ", preprint)", s)
    s = s.replace("modeled ~9% whole-cell pSTAT occupancy at 4 mg modeled", "modeled ~9% whole-cell pSTAT occupancy at 4 mg")
    s = s.replace("modeled ~9% whole-cell pSTAT occupancy at 4 mg (modeled estimate)", "modeled ~9% whole-cell pSTAT occupancy at 4 mg")
    for old_em, new_em in (
        ("Systemic C3 Complement \u2014 MERIDIAN", "Systemic C3 Complement, MERIDIAN"),
        ("PMID:36927019 \u2014 model-specific preclinical benchmarks", "PMID:36927019; model-specific preclinical benchmarks"),
        ("across 4 registry protocols \u2014 Lilly", "across 4 registry protocols: Lilly"),
        ("2'-O-MOE ASOs] \u2014 none yet with completed", "2'-O-MOE ASOs]; none yet with completed"),
        ("stratification hypothesis \u2014 pairing paradigm-locked", "stratification hypothesis, pairing paradigm-locked"),
        ("prospective biomarker validation) \u2014 for single-node", "prospective biomarker validation), for single-node"),
        (
            "for single-node EALS-006 (KCNQ2) \u2014 never as a multi-channel drug bundle, and without upfront exclusion of marker-negative patients until prospectively validated \u2014 in an early-onset ALS",
            "for single-node EALS-006 (KCNQ2), never as a multi-channel drug bundle and without upfront exclusion of marker-negative patients until prospectively validated, in an early-onset ALS",
        ),
        ("conservation only \u2014 testing whether masking", "conservation only; testing whether masking"),
        ("15/22 Splicing \u2014 gated against steric", "15/22 Splicing; gated against steric"),
        ("ST2L is protective \u2014 pan-ST2 blockade", "ST2L is protective; pan-ST2 blockade"),
        ("in hCMEC/D3 cells \u2014 23-160x above", "in hCMEC/D3 cells, 23-160x above"),
        ("PMID:39307154 \u2014 alongside female-restricted", "PMID:39307154, alongside female-restricted"),
        ("placebo-controlled ALS trials \u2014 Phase 3 MND-SMART", "placebo-controlled ALS trials: Phase 3 MND-SMART"),
        ("placebo-controlled human ALS trials \u2014 Phase 3 MND-SMART", "placebo-controlled human ALS trials: Phase 3 MND-SMART"),
        ("DOI:10.3109/17482968.2011.615513) \u2014 at pharmacologically plausible", "DOI:10.3109/17482968.2011.615513), at pharmacologically plausible"),
        ("[DOI:10.3109/17482968.2011.615513]) \u2014 while human ALS M1", "[DOI:10.3109/17482968.2011.615513]), while human ALS M1"),
        ("to <1-5 nM \u2014 >1,000-5,800x below", "to <1-5 nM, >1,000-5,800x below"),
        ("34-190x too low) \u2014 while furosemide", "34-190x too low), while furosemide"),
        ("functional iron starvation \u2014 directly corroborated", "functional iron starvation, directly corroborated"),
        ("PMID:27935101 \u2014 opposing direction for inhibition", "PMID:27935101; opposing direction for inhibition"),
        ("each intended context of use \u2014 longitudinal phenoconversion", "each intended context of use: longitudinal phenoconversion"),
        ("PMID:29142138) \u2014 rather than pursuing", "PMID:29142138), rather than pursuing"),
        ("sepsis liability \u2014 in HD Phase 2", "sepsis liability: in HD Phase 2"),
        (
            "NCT06510816 \u2014 meaning only intrathecal half-life/ECM tethering is unbuilt rather than the anti-gC1q Fab warhead \u2014 and oral small-molecule",
            "NCT06510816, meaning only intrathecal half-life/ECM tethering is unbuilt rather than the anti-gC1q Fab warhead, and oral small-molecule",
        ),
        ("p=4.01e-4) \u2014 warning that high-Kp,uu", "p=4.01e-4), warning that high-Kp,uu"),
        (
            "PMID:25803835) \u2014 barring co-dosing with low-dose IL-2 (EALS-031) and mandating VTE thromboprophylaxis \u2014 before any high-chitinase",
            "PMID:25803835), barring co-dosing with low-dose IL-2 (EALS-031) and mandating VTE thromboprophylaxis before any high-chitinase",
        ),
        ("Cys195-F/Cys194-GG \u2014 AND synucleinopathy", "Cys195-F/Cys194-GG, and synucleinopathy"),
        ("wild-type YKT6 ALS \u2014 alongside null C9-FTD", "wild-type YKT6 ALS, alongside null C9-FTD"),
        ("(untested \u2014 not in 107-drug library \u2014 in Bye 2025 screen)", "(untested, not in 107-drug library, in Bye 2025 screen)"),
        ("PMID:35863521 \u2014 motivating prospective", "PMID:35863521, motivating prospective"),
        ("PMID:39791335 \u2014 motivating prospective", "PMID:39791335, motivating prospective"),
        ("spans three Ph1/2 programs \u2014 Disarm-lineage", "spans three Ph1/2 programs: Disarm-lineage"),
        ("plus preclinical ASHA-624 \u2014 2026 Commun Chem", "plus preclinical ASHA-624; 2026 Commun Chem"),
        ("log[CSF pNfH] covariates \u2014 whereas hypothetical", "log[CSF pNfH] covariates, whereas hypothetical"),
        ("Exon 27-28 EEJ \u2014 an NMD-susceptibility", "Exon 27-28 EEJ, an NMD-susceptibility"),
        ("pending RT-PCR) \u2014 distinct from Zeng", "pending RT-PCR), distinct from Zeng"),
        ("PMID:27723745 \u2014 opposite phosphorylation state", "PMID:27723745; opposite phosphorylation state"),
        ("placebo-controlled ALS RCTs \u2014 RAS-ALS", "placebo-controlled ALS RCTs: RAS-ALS"),
        ("(PMID:9443715, N=133) \u2014 plus 1 open-label", "(PMID:9443715, N=133), plus 1 open-label"),
        ("PMID:27589995 \u2014 motivated historically", "PMID:27589995, motivated historically"),
        ("suppression \u2014 was randomized", "suppression, was randomized"),
        ("(Open Targets LOEUF=0.257) \u2014 short-read mapping", "(Open Targets LOEUF=0.257); short-read mapping"),
        ("MND-SMART, 40 mg/d TAME & MEDALS \u2014 plus 2", "MND-SMART, 40 mg/d TAME & MEDALS, plus 2"),
        ("3 negative placebo-controlled human ALS RCTs \u2014 MND-SMART", "3 negative placebo-controlled human ALS RCTs: MND-SMART"),
        ("tests CHIT1 knockout \u2014 check if", "tests CHIT1 knockout: check if"),
        # Prospective v2.12.1 active-projection sanitizers for echoes from frozen historical CSVs (0 diffs on frozen CSVs)
        ("WO2023235719A1", "WO2023235719A2"),
        ("41/52 attrition", "52 MAD and 41 OLE participants"),
        (
            "uncontrolled 41/52 (21.2% attrition) OLE survivorship without a Day-421 placebo arm",
            "uncontrolled OLE survivorship across 52 MAD and 41 OLE participants without a Day-421 placebo arm (overall dropout cannot be derived from MAD/OLE totals alone)",
        ),
        ("[-31% vs pbo p=0.07]", "and -31% vs placebo p=0.069"),
        (
            "healthy-volunteer circulating plasma cADPR (ASCO #12148) is >90-95% ecto-CD38/BST1-generated (PMID:32087251; PMID:16750163)",
            "human plasma cADPR source shares remain unmeasured in ASCO #12148 (stylized 5-10% SARM1 prior assigns 90-95% to non-SARM1 sources such as CD38/BST1 based on mouse tissue KOs, PMID:32087251; PMID:16750163)",
        ),
        (
            "conditional RNA-based binomial scenarios: 38.2% (2:2) to 61.8% (4:0) at LSV 1 dPSI=0.2139 (sensitivity 31.1% to 52.5% at LSV 2 dPSI=0.1697)",
            "Joseph 2025-calibrated partial-penetrance heteromer interpolation: 18.7-20.8% pooled (3-recording span 12.8-31.0%) at LSV 1 dPSI=0.2139 and 14.9-16.7% at LSV 2 dPSI=0.1697 (retired uncalibrated complete-poisoning upper bound 38.2-61.8% contradicted measured 43.8%)",
        ),
        (
            "CHEMBL1741221 (995 inhibitors, 0 activators)",
            "CHEMBL1741221 (995 activity records across 665 unique molecules, incl. 42 inactive and 9 undetermined; 0 validated activators)",
        ),
        (
            "[11C]-L-deprenyl PET-measured >85-90% human brain saturation in N=3 healthy volunteers",
            "near-complete relative [11C]-L-deprenyl PET tracer blockade to nonspecific white-matter background in N=3 healthy volunteers",
        ),
        (
            "PET-measured >85-90% human brain saturation",
            "near-complete relative [11C]-L-deprenyl PET tracer blockade",
        ),
        ("Open Targets v2.1.1 LOEUF=0.430, pLI=0.9996", "gnomAD v4.1.1 / Open Targets GraphQL LOEUF=0.430, pLI=0.9996"),
        ("Open Targets v2.1.1 LOEUF=1.054", "gnomAD v4.1.1 / Open Targets GraphQL LOEUF=1.054"),
        (
            "mouse-active micromolar brain-penetrant cGAS tool TDI-6570 CID:137943015 rescuing TDP-43 Q331K mouse splicing & iPSC microglia-MN co-cultures in Liu et al. 2026 PMID:41809005 (preprint), PMC12970331)",
            "species-split cGAS tools mouse-selective TDI-6570 CID:137943015 rescuing TDP-43 Q331K mice and human-selective SS-1386 rescuing human iPSC microglia-MN co-cultures in Liu et al. 2026 preprint PMID:41809005, PMC12970331)",
        ),
        (
            "TDI-6570 CID:137943015 rescuing TDP-43 Q331K mouse splicing & iPSC microglia-MN co-cultures",
            "mouse-selective TDI-6570 CID:137943015 rescuing TDP-43 Q331K mice and human-selective SS-1386 rescuing human iPSC microglia-MN co-cultures",
        ),
        ("Suppl. Data 6 gene P=0.00334", "Supplementary Data 3 (file MOESM6) gene omnibus P=0.00334"),
        ("Suppl. Data 6 P=0.00334", "Supplementary Data 3 (file MOESM6) P=0.00334"),
        # Prospective v2.12.7 active-projection sanitizers for Barretto GSE330224/GSE330130 attribution echoes (0 diffs on frozen CSVs)
        (
            "NYGC Visium lumbar ventral horn (-0.088, p=0.437)",
            "Barretto Visium lumbar ventral horn (GSE330224, -0.088, p=0.437)",
        ),
        ("NYGC Visium lumbar ventral horn", "Barretto Visium lumbar ventral horn"),
        ("NYGC lumbar Visium ventral horn", "Barretto lumbar Visium ventral horn"),
        ("NYGC GSE330224 lumbar spinal cord Visium", "Barretto GSE330224 lumbar spinal cord Visium"),
        (
            "in non-overlapping NYGC Visium motor-cortex donors",
            "in non-overlapping Barretto GSE330224 Visium motor-cortex donors",
        ),
        (
            "in NYGC lumbar spinal microglia (n=18 complete covariates / n=20 total)",
            "in Barretto lumbar spinal microglia (n=18 complete covariates / n=20 total)",
        ),
        ("Barretto 2026 NYGC lumbar motor neurons", "Barretto 2026 lumbar motor neurons"),
        ("Barretto 2026 NYGC lumbar pure microglia", "Barretto 2026 lumbar pure microglia"),
        # Prospective v2.12.9 active-projection sanitizers for KALRN UniProt O60229-2 (Kalirin-7) vs O60229-4 (DUET/TRAD) (0 diffs on frozen CSVs)
        (
            "Kalirin-7 ENST00000240874.7 / O60229-4 1,663 aa ends 180.2 kb upstream",
            "Kalirin-7 ENST00000240874.7 / O60229-2 1,663 aa ends 181.2 kb upstream",
        ),
        (
            "spared O60229-4 [row 5358, 144 kDa Kalirin-7:",
            "C-terminal DUET/TRAD isoform O60229-4 [row 5358, 144 kDa:",
        ),
        # Prospective v2.18.0 active-projection sanitizers for frozen-CSV echoes (0 diffs on all 10 pre-living frozen CSVs)
        (
            "100% TDP-43-pathology cryptic exon specificity (Ma 2022 61/860 vs 0/246",
            "high TDP-43-pathology cryptic exon enrichment (Ma 2022 61/860 TDP-43+ libraries vs 0/246 non-TDP comparator libraries and 1/45 ALS/AD mixed libraries across 1,151 multi-region libraries from 413 donors; NYGC ALS pathology unconfirmed",
        ),
        (
            "Sironax oral allosteric inhibitor SIR2501 (CTR20253552 China ALS Ph1b/2a, NCT07765446 US paclitaxel CIPN Ph2 n=18",
            "Sironax oral allosteric inhibitor SIR2501 (open-label ALS/CIPN ACTRN12626000441314 [distinct from NAMPT activator SIR4156 CTR20253552], NCT07765446 US paclitaxel CIPN Ph2 n=18",
        ),
        (
            "SIR2501 CTR20253552/NCT07765446/WO2026086928A1",
            "SIR2501 ACTRN12626000441314/NCT07765446/WO2026086928A1 (distinct from SIR4156 CTR20253552)",
        ),
        (
            "SIR2501 [CTR20253552 ALS Ph1b/2a, NCT07765446 CIPN Ph2, SfN 2026 PSTR091]",
            "SIR2501 [ACTRN12626000441314 open-label ALS/CIPN, NCT07765446 CIPN Ph2, SfN 2026 PSTR091; distinct from SIR4156 CTR20253552]",
        ),
        (
            "SIR2501 (CTR20253552/NCT07765446/WO2026086928A1)",
            "SIR2501 (ACTRN12626000441314/NCT07765446/WO2026086928A1; distinct from SIR4156 CTR20253552)",
        ),
        (
            "Atomic explanation for 122/122 BEXi scaffolds activating WT SARM1 8.6x below IC50 (PMID:42380237) and causing 2x plasma NfL rebound at 48-72h trough (PMID:42156967)",
            "Atomic explanation for 122/122 BEXi scaffolds showing sub-inhibitory cellular activation (median 8.6x [IQR 5.1-9.7] IC50/C_act separation in Leahey 2025, PMID:42380237) and separate sub-saturating NB-2 dosing elevating 48h mouse sciatic-ligation plasma NfL ~2x over untreated peak (Lundback 2026, PMID:42156967)",
        ),
        (
            "Proves 4 mg oral Baricitinib acts in humans via partial JAK1/2-STAT1/3 inhibition (CXCL10 -38.1%) rather than AAK1",
            "Modeled 3.80 nM ALS CSF (~8.7% whole-cell pSTAT1/3 occupancy) and uncontrolled single-group NADALS pre/post CSF CXCL10 reduction (-38.1%) are consistent with partial JAK1/2-STAT1/3 modulation rather than 2.5 uM AAK1 polypharmacology (uncontrolled CXCL10 alone does not prove direct CNS JAK occupancy)",
        ),
        (
            "PSI 0->0.243 (FDR=1.16e-11)",
            "dPSI=+0.215 (ctrl PSI 0.000 to TDP-43 KD PSI 0.243, source MAJIQ 'FDR'=1.16e-11)",
        ),
        (
            "survival p=0.31; Witzel 2024 PMID:37975796 null longitudinal NfL; Schuster 2024 PMID:38240416 null MAOB SNP interaction), Statland et al. 2019 PMID:30192007 (NCT01786603, rasagiline 2 mg/d N=80 [60 vs 20] + 177 historical controls, ALSFRS-R -1.00 vs -1.26 pts/mo NS)",
            "survival p=0.31; Schuster 2024 PMID:38240416 post-hoc MAOB SNP null alongside an unadjusted fast-progressor subgroup survival signal), Statland et al. 2019 PMID:30192007 (NCT01786603, rasagiline 2 mg/d N=80 [60 vs 20] + 177 historical controls, ALSFRS-R -1.00 vs -1.26 pts/mo NS; Witzel 2024 PMID:37975796 null plasma NfL across n=65 [48 active vs 17 placebo])",
        ),
        (
            "[11C]-L-deprenyl PET-measured >85-90% human brain MAOB saturation in N=3 healthy volunteers",
            "near-complete relative [11C]-L-deprenyl PET tracer blockade to nonspecific white-matter background in N=3 healthy volunteers",
        ),
        (
            "(Kp,uu~0.72)",
            "(1h Wk12 CSF/total-plasma ratio 0.00576; single-timepoint 1h lumbar proxy != steady-state AUC brain ISF Kp,uu; proxy ~0.72 assuming fu,p=0.008 [0.58-1.15 across fu,p=0.005-0.010] and fu,CSF=1.0)",
        ),
        (
            ", Kp,uu~0.72)",
            ", 1h Wk12 CSF/total-plasma ratio 0.00576; single-timepoint 1h lumbar proxy != steady-state AUC brain ISF Kp,uu; proxy ~0.72 assuming fu,p=0.008 [0.58-1.15] and fu,CSF=1.0)",
        ),
        (
            "Supplementary Data 6 leucine-rich repeat domain P=0.00476",
            "Supplementary Data 5 (file MOESM8) leucine-rich repeat domain P=0.00476",
        ),
        (
            "Supplementary Data 6 domain TPR-like helical superfamily",
            "Supplementary Data 5 (file MOESM8) domain TPR-like helical superfamily",
        ),
    ):
        s = s.replace(old_em, new_em)
    assert "\u2014" not in s and "&mdash;" not in s, f"Unhandled em-dash in sanitize_public_prose: {s!r}"
    s = deaudit_prose(s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s).strip()
    return (s[0].upper() + s[1:]) if s and s[0].islower() and txt and txt[0].isupper() else s


def polish_evergreen_prose(txt: str, *, dated_as_of: str = "Dec 2026") -> str:
    """Post-split evergreen prose polish shared across HTML dossiers, monographs, subunits, and active CSVs."""
    s = str(txt or "")
    if not s:
        return s
    swaps = (
        ("[Extrapolation: plasma-membrane laser injury]", "(extrapolated from plasma-membrane laser injury)"),
        ("[Extrapolation: plasma membrane]", "(extrapolated from plasma membrane)"),
        ("([Ligand-Analog Inferred from PMX-53 in PDB 6C1R, PMID:29867214]", "(binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214"),
        ("[Ligand-Analog Inferred from PMX-53 in PDB 6C1R, PMID:29867214]", "(binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214)"),
        ("[Ortholog/Detergent-Analog Inferred]", "(ortholog detergent-analog inference)"),
        ("[Homology-Inferred]", "(homology-inferred)"),
        ("[BNIP2-XL BCH paralog observed PMID:18445682; PRUNE2/spinal MN inferred]", "(BNIP2-XL BCH paralog observed PMID:18445682; PRUNE2/spinal MN inferred)"),
        (" [Review]", " (review)"),
        ("[NOT_POSTED, 0 CSF endpoints planned]", f"(unposted as of {dated_as_of}; 0 CSF endpoints planned)"),
        ("prespecified NOT_POSTED", f"prespecified (unposted as of {dated_as_of})"),
        ("NCT04494256 TERMINATED", "NCT04494256 (terminated)"),
        ("UNRESOLVED_CELL_TYPE_OPPOSING_EQTL_POLARITY", "unresolved cell-type-opposing eQTL polarity"),
        ("stepped to TRL_3", "placed at Preclinical SSO stage"),
        ("steps EALS-033 to TRL_5", "places EALS-033 at Human ALS PK/PD stage"),
        ("superseding #1", "prioritized over Window #1"),
        ("legacy Window #1", "backup Window #1"),
        ("initial gapmer #1 retired on CTNNB1/GTF3C1/XPO4 Warn", "gapmer Window #1 excluded on constrained CTNNB1/GTF3C1/XPO4 off-targets"),
        ("Execute a Stage 1 head-to-head", "Execute a preclinical head-to-head"),
        ("[spliced 1mm=1, 50bp-SS 1mm=1]", "(1 spliced and 1 splice-proximal 1-mismatch hit)"),
        ("[50bp-SS 1mm=1, wob_50=1]", "(1 splice-proximal 1-mismatch hit and 1 G:U wobble hit)"),
        ("wob_50=1", "1 splice-proximal G:U wobble hit"),
        ("Spinraza", "nusinersen"),
        ("formally retired/dropped due to", "excluded due to"),
        ("formally retired due to", "excluded due to"),
        ("Arm A Retired on CNS PK/VTE", "Arm A excluded on CNS PK/VTE"),
        ("Pivoted from unidirectional neuronal IRP2 degradation (opposite-direction OMIM 618451 risk) to a Tier 3 bidirectional FBXL5-IRP2 iron-sensor probe watchlist.",
         "Parked in Tier 4 Watchlist as a bidirectional FBXL5-IRP2 iron-sensor probe watchlist rather than unidirectional neuronal IRP2 degradation, given OMIM 618451 iron-starvation risk, zero human ALS genetics, and zero independent CNS protein replications."),
        ("both have no posted public clinical results (no posted ClinicalTrials.gov results; sponsor discontinued ALS development)",
         f"neither trial has posted ClinicalTrials.gov results as of {dated_as_of} (sponsor discontinued ALS development)"),
        ("outside the 28 frozen Tab 3 windows", "outside the 28-window Splice Window catalog"),
        ("Outside Tab 3", "Outside the Splice Window catalog"),
        ("frozen Tab 3 intervals", "Splice Window catalog intervals"),
        ("[ST5 q=0.00464]", "(Supplementary Table 5, q=0.00464)"),
        ("[ST8/9]", "(Supplementary Tables 8-9)"),
        ("[ST10]", "(Supplementary Table 10)"),
        ("[ST11/14]", "(Supplementary Tables 11, 14)"),
        (" [mmc2.xlsx]", ""),
        (" [mmc4.xlsx]", ""),
        (" [mmc5.xlsx]", ""),
        ("mmc1.pdf", "Supplementary Appendix"),
        ("symp_als ", "symptomatic ALS "),
        ("diff_inv=", "log2 difference="),
        ("leverage h_66=", "leverage "),
        ("h_66=", "leverage "),
        ("p_welch=", "Welch p="),
        ("p_mwu=", "Mann-Whitney U p="),
        ("mis_z=", "missense Z="),
        ("p_sf=", "exact sign-flip p="),
        ("ambient_oligo_z", "oligodendrocyte ambient-RNA z-score"),
        ("Artery_Aorta=37.39 TPM", "aorta 37.39 TPM"),
        ("RNA_SEQ-neutral", "RNA-seq-neutral"),
        ("WT-safe ", "wild-type-neutral "),
        ("pm0_50=1", "1 exact splice-proximal pre-mRNA match"),
        ("50bp-SS 1mm=18", "18 splice-proximal 1-mismatch matches"),
        ("spliced 1mm=10", "10 spliced 1-mismatch matches"),
        ("mod3=0", "in-frame"),
        ("(mod_3=0, cryptic=False)", "(in-frame, non-cryptic)"),
        ("DepMap isEssential=True", "DepMap essential"),
        ("DepMap isEssential=TRUE", "DepMap essential"),
        ("DepMap isEssential=False", "DepMap non-essential"),
        ("isEssential=True", "essential"),
        ("isEssential=TRUE", "essential"),
        ("isEssential=False", "non-essential"),
        ("DepMap CATASTROPHIC PAN-ESSENTIAL essential", "Strongly pan-essential in DepMap CRISPR screens"),
        ("DepMap PAN-ESSENTIAL essential", "Pan-essential in DepMap CRISPR screens"),
        ("auth_seq_id 127-849", "residues 127-849"),
        ("cardiac Purkinje IVF liability", "cardiac Purkinje idiopathic ventricular fibrillation liability"),
        ("mis_z ", "missense Z "),
        ("ANOVA Pr(>F)=", "omnibus ANOVA p="),
        ("Pr(>F)=", "omnibus ANOVA p="),
        ("ANOVA omnibus ANOVA p=", "omnibus ANOVA p="),
        ("((binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214))", "(binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214)"),
        ("; (binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214))", "; binding mode inferred from analog PMX-53 in PDB 6C1R, PMID:29867214)"),
        ("collapses in NYGC cervical M3 (p=0.1735)", "collapses in NYGC cervical spinal cord after glial-proportion adjustment (p=0.1735)"),
        ("only unadj Pineda BA9", "only unadjusted Pineda BA9"),
        ("Four-bucket ", "Four-state "),
        ("4-bucket ", "4-state "),
        ("4-Bucket ", "4-State "),
        ("sub-nodes", "subunits"),
        ("sub-node", "subunit"),
        ("Sub-Node Dissection", "Subunit Dissection"),
        ("subunit subunit", "subunit"),
        ("was TERMINATED", "was terminated"),
        ("significantly WORSENED", "significantly worsened"),
        ("ALREADY depleted", "already depleted"),
        ("Living CSF", "Antemortem CSF"),
        ("living-CSF", "antemortem CSF"),
        ("PD-only ", "Parkinson-only "),
        ("PD 7p15", "Parkinson 7p15"),
        ("3D clustering NULL ", "3D clustering null "),
        ("Arm 2A donor KO max downstream donor prob=0.00044", "in silico donor knockout max downstream splice-donor probability=0.00044"),
        ("OpenTargets SM High-Quality Ligand/Pocket=True", "Open Targets flags a high-quality small-molecule ligand and pocket"),
        ("CovOLS ", "covariate-adjusted OLS "),
        ("BatchOLS ", "batch-adjusted OLS "),
        ("Homog p=", "homogenate p="),
        ("Synapt p=", "synaptosome p="),
        ("NYGC M3 beta=", "NYGC glial-adjusted cord beta="),
        ("cord M3 p=", "glial-adjusted cord p="),
        ("Zero clinical trials (NCT=0).", "Zero clinical trials (NCT=0 as of Dec 2026)."),
        ("NCT06205121; 0 ALS trials", "NCT06205121; 0 ALS trials as of Dec 2026"),
        ("int p=0.0011", "interaction p=0.0011"),
        ("pNfH x trt dChi2=14.24", "pNfH-by-treatment delta-chi-squared=14.24"),
        ("TRICALS x trt dChi2=4.76", "TRICALS-by-treatment delta-chi-squared=4.76"),
        ("q_BH=", "BH-FDR="),
        ("bh_fdr=", "BH-FDR="),
        ("adj_p=", "adjusted p="),
        ("padj=", "adjusted p="),
        ("1485bp CDS", "1,485-bp coding sequence"),
        ("Preiss-Handler NAD Flux", "Preiss-Handler NAD+ Flux"),
        ("ALS Ph1 NYR", "ALS Phase 1 Not yet recruiting as of Dec 2026"),
        ("(NYR, Nov 2026)", "(Not yet recruiting, Dec 2026)"),
        ("Ph1 HV ", "Phase 1 healthy-volunteer "),
        ("HV plasma cADPR", "healthy-volunteer plasma cADPR"),
        ("Per the Untested != Falsified triage rule, flat postmortem bulk/snRNA-seq mRNA and cell-free CSF non-detection cannot measure nuclear-pore retention and do not falsify EALS-014.",
         "Flat postmortem bulk/snRNA-seq mRNA and undetectable cell-free CSF protein cannot assay nuclear-pore retention and therefore leave EALS-014 unresolved rather than falsified."),
        ("the >30% protein deficit threshold cited in Keuss et al.",
         "the >30% Munc13-1 protein recovery threshold cited in Keuss et al."),
        ("18/21-nt 2'-O-MOE ASOs [~35.8% splicing / ~62.2% protein, Fig. 4c-e p=0.052]",
         "18- and 21-nt 2'-O-MOE ASOs (>90% splicing / 30-50% protein in Fig. 3; Fig. 4d VGlut1 autaptic spinal motor-neuron evoked currents 44-110% of control; Fig. 4e cortical optical release probability p=0.052; active synapse number and dendritic synapse density unrescued)"),
        ("Dargan 2025 neurite -0.3841 (Welch p=0.00417, PMID:40737092)",
         "Dargan 2025 TDP-43 knockdown compartment RNA shift (matched 5 vs. 5 Neurite and 4 vs. 5 Soma DESeq2 normalization excluding failed 541-read TDP43.20: Soma +0.497, p=0.000980 vs. Neurite -0.236, p=0.0792; joint 19-library compartment interaction -0.785, p=2.23e-4; paired 4 vs. 5 chambers -0.805, Welch p=0.00137, attenuating to -0.362 [paired p=0.0741] against TDP-43-responsive nuclear MALAT1/NEAT1 comparators; PMID:40737092)"),
        ("Dargan 2025 neurite (-0.7840, Welch p=0.000111, PMID:40737092)",
         "Dargan 2025 TDP-43 knockdown uniform whole-cell RNA depletion (matched 5 vs. 5 Neurite and 4 vs. 5 Soma DESeq2 normalization excluding failed 541-read TDP43.20: Soma -0.787, p=7.09e-7; Neurite -0.685, p=0.000499; compartment interaction +0.076, p=0.356; PMID:40737092)"),
        ("+ Dargan neurite (Spiteri PXD062542",
         "+ Dargan soma/neurite (Spiteri PXD062542"),
        ("weak ceftriaxone (CHEMBL161) human EAAT2 transcriptional potency (>10 uM in ChEMBL/HTS profiling)",
         "no acute catalytic human EAAT2 activation by ceftriaxone (CHEMBL161; EC50 > 10 uM in 5-min MDCK glutamate-reuptake assay CHEMBL5130945, PMID:36262387; distinct from 24-72 h NF-kB promoter induction in primary human astrocytes, PMID:18326497)"),
        ("Ceftriaxone (CHEMBL161) shows >10 uM human EAAT2 transcriptional potency in ChEMBL/HTS profiling",
         "Ceftriaxone (CHEMBL161) shows no acute catalytic human EAAT2 activation (EC50 > 10 uM in 5-min MDCK reuptake assay CHEMBL5130945, PMID:36262387; distinct from 24-72 h NF-kB astrocyte promoter induction, PMID:18326497)"),
        ("Human EAAT2 transcriptional potency exceeds 10 uM",
         "Acute catalytic human EAAT2 activation is absent (EC50 > 10 uM in 5-min MDCK reuptake assay CHEMBL5130945, PMID:36262387; distinct from 24-72 h NF-kB astrocyte transcription, PMID:18326497)"),
        ("Adult human in vivo EAAT2 transcriptional induction by ceftriaxone (CHEMBL161) remains unvalidated (>10 uM ChEMBL/HTS potency despite",
         "Adult human in vivo EAAT2 transcriptional induction by ceftriaxone (CHEMBL161) remains unvalidated (EC50 > 10 uM in 5-min acute MDCK catalytic reuptake assay CHEMBL5130945, PMID:36262387; distinct from 24-72 h NF-kB"),
        ("Held in Tier 2 under Retention-Gate Watch because 6/8 postmortem neuronal cohorts are null",
         "Scoped to Tier 3 Exploratory Discovery (retaining its full monograph) because 0 human ALS genetics exist and 6/8 postmortem neuronal cohorts are null"),
        ("Tier-2 IT-ASO stoichiometry confirms an 8.536:1 divalent-cation margin",
         "Intrathecal ASO stoichiometry confirms an 8.536:1 divalent-cation margin"),
        ("(4 open hurdles; conditional Tier 2 to Tier 3 retention trigger if wild-type bystander cryptic inclusion occurs)",
         "(4 open hurdles; Tier 2 promotion requires human iPSC-MN autophagic-flux rescue and zero wild-type bystander cryptic inclusion)"),
        ("unreviewed PR with post-hoc baseline-NfL tertile exclusion on Day 253 ALSFRS-R and 10 mg->3 mg OLE dose-switch/lag/attrition confounders on Day 421 NfL",
         "unreviewed corporate slides where top-baseline-NfL tertile exclusion applied to March 2026 Day-169 [n=12 vs 4], Day-253 10 mg DRF slowing [mITT N=36] rested on 6/10 placebo observed, and 10 mg-to-3 mg OLE Day-421 NfL reflected n=5-6"),
        ("Day 253 10 mg -50% ALSFRS-R slowing relied on NEALS 5 Nov 2026 post-hoc exclusion of the top baseline-NfL fast-progressor tertile",
         "March 2026 Day-169 ALSFRS-R analysis [n=12 vs 4] excluded the top baseline-NfL fast-progressor tertile while Day-253 10 mg DRF slowing [mITT N=36] rested on 6/10 placebo observed"),
        ("gnomAD v4.1 MANE CHMP7 LOEUF=0.496 (pLI=0.984)",
         "gnomAD v4.1.1 MANE CHMP7 LOEUF=0.430 (pLI=1.000)"),
        ("gnomAD v4.1 LOEUF=1.286, pLI=3.04e-26",
         "gnomAD v4.1.1 LOEUF=1.264, pLI=0.000"),
        ("no observed gnomAD v4.1 pLoF depletion (LOEUF=1.286, pLI=3.04e-26, 72/68.14 obs/exp)",
         "no observed gnomAD v4.1.1 pLoF depletion (LOEUF=1.264, pLI=0.000, 101/94.29 obs/exp)"),
        ("ENST00000410059 LOEUF=0.378, pLI=1.000",
         "gnomAD v4.1.1 ENST00000410059 LOEUF=0.365, pLI=1.000"),
        ("gnomAD v4.1 MANE ENST00000620254: pLI=1.000, LOEUF=0.274, 29/144.5 obs/exp LoF, missense Z=6.94",
         "gnomAD v4.1.1 MANE ENST00000620254: pLI=1.000, LOEUF=0.249, 29/158.7 obs/exp LoF, missense Z=8.30"),
        ("gnomAD v4.1 MANE LOEUF=0.636",
         "gnomAD v4.1.1 MANE LOEUF=0.663"),
        ("gnomAD v4.1 LOEUF=0.231, pLI=1.00",
         "gnomAD v4.1.1 LOEUF=0.241, pLI=1.00"),
        ("gnomAD v4.1 LOEUF=1.192, pLI=6.41e-17",
         "gnomAD v4.1.1 LOEUF=1.091, pLI=0.000"),
        ("No gnomAD v4.1 pLoF depletion is observed (LOEUF=1.192",
         "No gnomAD v4.1.1 pLoF depletion is observed (LOEUF=1.091"),
        ("gnomAD v4.1 LOEUF=0.224, pLI=1.00",
         "gnomAD v4.1.1 LOEUF=0.201, pLI=1.00"),
        ("gnomAD v4.1 LOEUF=1.529, 26/23.6 obs/exp LoF",
         "gnomAD v4.1.1 LOEUF=1.231, 31/34.0 obs/exp LoF"),
        ("gnomAD v4.1 MANE LOEUF=1.010, pLI=4.63e-23",
         "gnomAD v4.1.1 MANE LOEUF=0.970, pLI=0.000"),
        ("PET-saturated (>85-90% brain MAOB)",
         "relative [11C]-L-deprenyl PET-blocking (N=3 healthy volunteers, white-matter background; PMID:16204711)"),
        ("; 0 retractions)", "; 0 unexpected retractions; 1 flagged historical comparator PMID:28388050)"),
        ("(0 retractions;", "(0 unexpected retractions [1 flagged historical comparator PMID:28388050];"),
        ("(0 retractions)", "(0 unexpected retractions; 1 flagged historical comparator PMID:28388050)"),
        (", 0 retractions)", ", 0 unexpected retractions [1 flagged historical comparator PMID:28388050])"),
    )
    for old, new in swaps:
        s = s.replace(old, new)
    s = re.sub(r"(?<!previously labeled ')(?<!from ')\b(?:Open Targets|OT)\s+v2\.1\.1\b", "gnomAD v4.1.1 / Open Targets v4", s)
    s = re.sub(r"\bBEIs\b", "BEXi", s)
    s = re.sub(r"(?<![A-Za-z0-9_.-])(\d+\.\d+)A\b", r"\1 Å", s)
    s = re.sub(r"(?<!-)(<=|>=|<|>|~|within\s+)([1-9]\d?)A\b", r"\1\2 Å", s)
    s = re.sub(r"\bA\^3\b", "Å³", s)
    s = re.sub(r"(?<=\d)\s+A3\b", " Å³", s)
    s = re.sub(r"((?:Tm\s*[=~]\s*|~)\d+(?:\.\d+)?)C\b", r"\1°C", s)
    s = re.sub(r"\b(p\s*=\s*[0-9.eE+-]+)\s+NS\b", r"\1", s)
    s = re.sub(r"\)\s*\(preprint\)", ", preprint)", s)
    s = s.replace("L2/3 excitatory neurons [L2/3 Exc_LINC00507 neurons]", "L2/3 excitatory neurons (LINC00507+ subtype)")
    s = s.replace("L2/3 Exc_LINC00507 cortical excitatory nuclei", "L2/3 excitatory cortical nuclei (LINC00507+ subtype)")
    s = s.replace("L2/3 Exc_LINC00507 neurons", "L2/3 excitatory neurons (LINC00507+ subtype)")
    s = re.sub(r"\bExc_LINC00507\b", "L2/3 excitatory neurons (LINC00507+ subtype)", s)
    s = re.sub(r"\ba\s+antemortem\b", "an antemortem", s)
    s = re.sub(r"\bA\s+antemortem\b", "An antemortem", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def sanitize_active_csv_prose(txt: str, *, mode: str = "portfolio", dated_as_of: str = "Dec 2026") -> str:
    """Evergreen cleaner for active canonical CSV prose (zero embedded newlines, 100% citation conservation)."""
    s = polish_evergreen_prose(sanitize_public_prose(txt), dated_as_of=dated_as_of)
    if mode == "portfolio":
        for old, new in (
            ("v2.2 analysis across all 17 Joseph 2025 smASOs (PMID:41174170) & 40-window Intron-4/5 microwalk retains retirement of initial #1-#3 while promoting",
             "Screening across all 17 Joseph 2025 smASOs (PMID:41174170) and a 40-window Intron-4/5 microwalk excludes Windows #1-#3 while prioritizing"),
            ("v2.2 full-Intron-10 MaxEntScan", "Full-Intron-10 MaxEntScan"),
            ("v2.2 Intron-9 scan promotes", "Intron-9 scan prioritizes"),
            ("v2.1 long-read sequencing", "Long-read sequencing"),
            ("v2.1 promoted Window #3", "Promoted Window #3"),
            ("superseding legacy Caution Window #1", "prioritized over backup Caution Window #1"),
            ("v2.2 DESeq2 non-MT normalization", "DESeq2 non-mitochondrial normalization"),
            ("v2.2 adds backup Pass-Clean 19-mer #4", "Backup Pass-Clean 19-mer Window #4"),
            ("v2.2 steric distal-PAS microwalk replaces retired Warn gapmers", "Steric distal-PAS microwalk prioritizes clean steric windows over excluded gapmers"),
            ("YET recalibrated to TIER_3_EXPLORATORY_DISCOVERY across 3 motor-ALS hurdles",
             "YET constrained in Tier 3 Exploratory Discovery across 3 motor-ALS hurdles"),
            ("Phase 4 NYGC 3-region & safety synthesis (RUN-P4-001/RUN-P3B-004): ", "NYGC 3-region and safety synthesis: "),
            ("(noting initial #1-#3 remain retired)", "(with Windows #1-#3 excluded)"),
            ("noting initial #1-#3 remain retired", "with Windows #1-#3 excluded"),
            ("plus ongoing OLE Day-421", "plus OLE Day-421 (ongoing as of Dec 2026)"),
            ("plus ongoing N=41 OLE Day-421", "plus N=41 OLE Day-421 (ongoing as of Dec 2026)"),
            ("as of Nov 2026", "as of Dec 2026"),
            ("recruiting NCT07414212 (N=90)", "NCT07414212 (N=90, recruiting as of Dec 2026)"),
            ("completed OLE NCT04313166 (N=55 actual) have no posted results (no posted ClinicalTrials.gov results)", "completed OLE NCT04313166 (N=55 actual) have no posted ClinicalTrials.gov results as of Dec 2026"),
            ("completed OLE NCT04313166 (N=55 actual) have no posted results", "completed OLE NCT04313166 (N=55 actual) have no posted ClinicalTrials.gov results as of Dec 2026"),
            ("have no posted ClinicalTrials.gov results as of Dec 2026 (no posted ClinicalTrials.gov results)", "have no posted ClinicalTrials.gov results as of Dec 2026"),
            ("remains unreported as of Dec 2026 (no posted ClinicalTrials.gov results, no posted ClinicalTrials.gov results)", "remains unreported as of Dec 2026 (no posted ClinicalTrials.gov results)"),
            ("PMID:43045849, EV-P4-007", "PMID:43045849"),
            ("UNC13A #2 chr19:", "UNC13A Window #2 chr19:"),
            ("STMN2 #2 chr8:", "STMN2 Window #2 chr8:"),
            ("anchor #5 chr20:", "anchor Window #5 chr20:"),
            ("and #4 18-nt ASO 13 trim", "and Window #4 18-nt ASO 13 trim"),
            ("SALS ", "sALS "),
            ("EALS-019 unbundles two distinct JAK/TYK2 arms:", "EALS-019 evaluates two distinct JAK/TYK2 approaches:"),
            ("neur-adj ", "neuron-adjusted "),
            ("PD&MS bank", "Parkinson's/MS brain bank"),
            ("chi2 p=", "chi-squared p="),
            ("exact perm p=", "exact permutation p="),
            ("under the harmonized <=25bp 2-mm == 0 rule", "under the zero-hit 2-mismatch splice-proximity rule"),
        ):
            s = s.replace(old, new)
        s = re.sub(r"\(sp0=0,sp1=1,wob0=0,pm1_ss=1[^)]*\)", "(1 spliced and 1 splice-proximal 1-mismatch hit)", s)
    elif mode == "updates":
        for old, new in (
            ("Prior v2.1 CTR20253552 Erratum Corrected (SIR4156 vs SIR2501)", "CTR20253552 Registry Erratum Corrected (SIR4156 vs SIR2501)"),
            ("v2.1 CTR20253552 Erratum (SIR4156 vs SIR2501)", "CTR20253552 Registry Erratum (SIR4156 vs SIR2501)"),
            ("Prior v2.1 release notes cited", "Prior release notes cited"),
            ("needed live verification before v2.2.0 release.", "needed live verification ahead of release."),
            ("(1) v2.1 Erratum Fix (CTR20253552 = SIR4156, NOT SIR2501):", "(1) Registry Erratum Fix (CTR20253552 = SIR4156, NOT SIR2501):"),
            ("corrected across all active v2.2 surfaces", "corrected across all active surfaces"),
            ("v2.2.0 EALS-019 Unbundling", "EALS-019 Arm A/B Split"),
            ("(1) v2.2.0 EALS-019 Arm A/B Unbundling:", "(1) EALS-019 Arm A/B Split:"),
            ("After v2.1 retired all 3 initial KCNQ2 windows", "After excluding Windows #1-#3 in KCNQ2"),
            ("CONQUR & MIROCALS Ph3 not yet on CT.gov; BHV-8000 0 ALS trials",
             "CONQUR & MIROCALS Phase 3 not yet registered on ClinicalTrials.gov as of Nov 30, 2026; BHV-8000 has 0 ALS trials as of Nov 30, 2026"),
            ("BHV-8000 PD-only NCT06976268, 0 ALS trials",
             "BHV-8000 Parkinson-only NCT06976268, 0 ALS trials as of Nov 30, 2026"),
            ("CT.gov results unposted;", "ClinicalTrials.gov results unposted as of Nov 29, 2026;"),
            ("sits alongside recruiting Biogen BIIB147", "sits alongside Biogen BIIB147 (recruiting as of Nov 29, 2026)"),
            ("TRCN-1023 is recruiting", "TRCN-1023 is recruiting as of Nov 29, 2026"),
            ("planned Not yet recruiting Phase 2/3 TGFBR1/ALK5", "planned Phase 2/3 TGFBR1/ALK5 (not yet recruiting as of Nov 27, 2026)"),
            ("ongoing N=41 3 mg OLE", "N=41 3 mg OLE (ongoing as of Nov 18, 2026)"),
            ("LSC n=24v8, MTC post-QC n=33v8", "LSC n=24 ALS vs. 8 controls, MTC post-QC n=33 vs. 8"),
            ("(8v4 donors)", "(8 ALS vs. 4 control donors)"),
            ("n=5v5", "n=5 ALS vs. 5 controls"),
            ("q_panel=", "within-panel FDR="),
            ("q_4d=", "4-domain FDR="),
            ("neur-adj ", "neuron-adjusted "),
            ("plate-adj ", "plate-adjusted "),
            ("unadj ", "unadjusted "),
            ("blood-adj ", "blood-adjusted "),
            ("det=36.4%", "detected in 36.4%"),
            ("MPOv1/v2=", "CNS MPO v1/v2="),
            ("MPOv2=", "CNS MPO v2="),
            ("2 Brenk alerts", "2 Brenk structural alerts"),
            ("3 Brenk alerts", "3 Brenk structural alerts"),
            ("disc OR=", "discovery OR="),
            ("rep OR=", "replication OR="),
        ):
            s = s.replace(old, new)
        s = re.sub(r"\b([23])\s+Brenk\b(?!\s+(?:structural\s+)?alerts?)", r"\1 Brenk structural alerts", s)
        s = re.sub(r"\s*\(RUN-P4-0(?:0[5-9]|1\d)\)", "", s)
        s = re.sub(r"summary metrics locked in RUN-P4-006:", "summary metrics:", s)
        s = re.sub(r"\s+in\s+EV-[A-Z0-9.\-/]+", "", s)
        s = re.sub(r"\s+into\s+EV-[A-Z0-9.\-/]+", "", s)
        s = re.sub(r"\(EV-[A-Z0-9.\-/]+(?:,\s*EV-[A-Z0-9.\-/]+)*,\s*", "(", s)
        s = re.sub(r"\(EV-[A-Z0-9.\-/]+(?:,\s*|\s*:\s*)", "(", s)
        s = re.sub(r";?\s*EV-[A-Z0-9.\-/]+(?:\.\.EV-[A-Z0-9.\-/]+)?", "", s)
    s = re.sub(r"\s*\n\s*", " ", s)
    s = re.sub(r"\ba\s+antemortem\b", "an antemortem", s)
    s = re.sub(r"\bA\s+antemortem\b", "An antemortem", s)
    s = re.sub(r"\(\s+", "(", s)
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def sanitize_public_tree(obj: object) -> object:
    if isinstance(obj, str):
        return polish_evergreen_prose(sanitize_public_prose(obj))
    if isinstance(obj, list):
        return [sanitize_public_tree(x) for x in obj]
    if isinstance(obj, tuple):
        return tuple(sanitize_public_tree(x) for x in obj)
    if isinstance(obj, dict):
        return {
            k: (val if k in {"tag", "kind", "tone", "st", "ivst", "dec", "epi", "tier", "trl", "gate", "basis", "o", "sub", "id", "pid", "sc", "cid", "eid", "run", "ds", "sha", "sha64", "prov", "anchor", "anc", "cls", "ovl", "cat", "dt", "iv", "chr", "strd", "rel", "arel", "url", "callout_kind", "related", "cert", "role", "accs", "gene"} else sanitize_public_tree(val))
            for k, val in obj.items()
        }
    return obj
