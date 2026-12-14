"""Build sanitized JSON payloads (DATA_RUNS [8 Flagship + 57 Runs], DATA_DATASETS [46], DATA_FORMULAS [212], DATA_OVERLAP [14]) for Tab 4."""
from __future__ import annotations

import json
from pathlib import Path
import re

from _public_taxonomy import polish_evergreen_prose, sanitize_public_prose
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

FLAGSHIP_DEFS = [
    ("FLAGSHIP-EALS-001", "Monograph #1 · UNC13A (EALS-001)", "pipelines/flagship/reproduce_EALS_001_unc13a.py", "DS_CRYPTIC;DS029_SPILL;DS_GENCODE_V46_TX", "EALS-001", "Verifies Brown UNC13A cryptic junction dPSI, Spillman synaptosome Munc13-1 loss, rs12973192/rs12608932 genotype-stratified rules, and promoted zero-<=1-mm Caution (25-bp splice-proximal 2-mm=4) Lead Window #2 chr19:17642537-17642554(-)."),
    ("FLAGSHIP-EALS-030", "Monograph #2 · SARM1 (EALS-030)", "pipelines/flagship/reproduce_EALS_030_sarm1.py", "DS_PDB_9TZY;DS_PDB_7DJT;DS_PDB_7ANW", "EALS-030;EALS-002", "Verifies PDB 9TZY 3-chain BEXi filament gluing, gnomAD LOEUF=1.1432, illustrative low-reserve BEXi washout spike (Leahey 2025 8.6x IC50/C_act concentration shift across 122 BEIs) vs theoretical 8-mer ceiling and unproven non-covalent T-Lock concept (0/57 RCSB co-crystals), and default Krus 2022 Bliss additivity."),
    ("FLAGSHIP-EALS-002", "Monograph #3 · STMN2 (EALS-002)", "pipelines/flagship/reproduce_EALS_002_stmn2.py", "DS_CRYPTIC;DS029_SPILL;DS_GENCODE_V46_TX", "EALS-002;EALS-030", "Verifies STMN2 Exon-2a cryptic junction dPSI=+0.482, Spillman C9-FTD homogenate -0.4825 log2FC (-28.4%, p=0.014, FDR=0.113), and promoted zero-<=1-mm Caution (25-bp splice-proximal 2-mm=2) Lead Window #2 chr8:79616829-79616846(+)."),
    ("FLAGSHIP-EALS-006", "Monograph #4 · KCNQ2 (EALS-006)", "pipelines/flagship/reproduce_EALS_006_kcnq2.py", "DS_CRYPTIC;DS_PDB_7CR2;DS_GENCODE_V46_TX", "EALS-006;EALS-003;EALS-005", "Verifies Exon-5 126-bp (42-aa) in-frame skipping, PDB 7CR2 Trp236 2.97 Å retigabine H-bond, post-assembly ER co-trapping across 4:0 vs 2:2 Kv7.2:Kv7.3 channels, exclusion of Windows #1-#3 (Window #3 Fail PPA2 + 3/3 WT ISE; Window #1 Fail 14 protein-coding 18-mer genes; Window #2 Warn PTCH1), and promoted Pass-Clean anchor Window #5 chr20:63442048-63442065(-) & ASO 13 trim Window #4."),
    ("FLAGSHIP-EALS-031", "Monograph #5 · Aldesleukin (EALS-031)", "pipelines/flagship/reproduce_EALS_031_aldesleukin.py", "DS045_TRAUT", "EALS-031", "Verifies MIROCALS BioVendor ELISA <=3,700 pg/mL strata (n=173/220 LP; 173/304 screened), Trautwig tryptic CSF MS NEFL vs NEFH r=0.278 (n=51 Emory TMT nested in n=77 DIA), and proportional-hazards Schoenfeld Phase 3 sizing (247 events at HR=0.70, critical HR=0.779)."),
    ("FLAGSHIP-EALS-034", "Monograph · ATG4B (EALS-034 · Tier 3 Deep-Dive)", "pipelines/flagship/reproduce_EALS_034_atg4b.py", "DS029_SPILL;DS001_COUNTS;DS_PDB_2Z0D;DS_GENCODE_V46_TX", "EALS-034", "Verifies Spillman C9-FTD homogenate ATG4B -0.4905 log2FC (p=0.0227, FDR=0.148, PMID:42789089), NYGC cervical RIN+GC OLS beta=-0.1642, PDB 2Z0D Val319 27 LC3B contacts, and Lead Window #2 chr2:241668970-241668987(+) vs Torres 16-nt 6-LNA ASO 3J (spliced 1-mm 10 to 0, 50-bp splice-proximal 1-mm 18 to 0, constrained pLI flags 5 to 0, modeled 1-mm heuristic Tm ~74 °C)."),
    ("FLAGSHIP-EALS-007", "Monograph · IL1RL1 (EALS-007 · Tier 3 Deep-Dive)", "pipelines/flagship/reproduce_EALS_007_il1rl1.py", "DS_EDIN_PB;DS031_ZHANG;DS_PDB_4KC3;DS_GENCODE_V46_TX", "EALS-007", "Verifies Edinburgh UMI-pooled endothelial +3.107 log2CPM (p=0.00698, n=28: 21 ALS vs. 7 controls, PMID:42551425), Zhang 55-um Visium +3.76 (N=14/18 sections), PDB 4KC3 D1-D3 (aa 21-317) 5 closed disulfides + sequence-deduced 11th Cys327, and Intron-8 PAS Window #1 chr2:102346045-102346062(+) (0 spliced / 0 splice-proximal 1-mm hits; Caution on 25-bp splice-proximal 2-mm=1)."),
    ("FLAGSHIP-EALS-037", "Monograph · CELF5 (EALS-037 · Tier 3 Deep-Dive)", "pipelines/flagship/reproduce_EALS_037_celf5.py", "DS001_COUNTS;DS005_BYE;DS_GENCODE_V46_TX;DS_PDB_3NMR;DS_AF_Q8N6W0", "EALS-037", "Verifies NYGC cervical RIN+GC beta=-0.4020, strongest neuronal-mass-adjusted tSTMN2 coupling (1.90% cervical / 0.14% lumbar tail), gnomAD v4.1 MANE LOEUF=0.248 (Open Targets=0.216), conditional 108-nt cryptic-exon model (AF-Q8N6W0 / CELF1 homolog PDB 3NMR RRM2 beta4 truncation + 18-nt NMD EJC gap), Brown Ribo-seq 38.6% residual & Zeng 2025 NMD-inhibited cryptic-exon PSI 44.6%, and Caution Lead Window #1 chr19:3278299-3278318(+) (0 protein-coding hits; 1 lncRNA ENSG00000257060 18-mer)."),
]

STAGE_LABELS = {
    "Phase1_Setup": "Data Staging & Registry Init",
    "Batch_1_Cryptic_Splicing_And_APA": "Cohort Re-Analysis · Splicing & Polyadenylation",
    "Batch_2_Vesicle_Trafficking_And_Iron_Unbundling": "Cohort Re-Analysis · Trafficking, SNARE & Iron",
    "Batch_3_Neuroimmune_Glial_And_Isoform": "Cohort Re-Analysis · Neuroimmune, Glial & Vascular",
    "Batch_4_Repurposing_Screen_PK_And_Safety": "Cohort Re-Analysis · iPSC Screen, Unbound PK & Safety",
    "Batch_5_Clinical_Futility_PK_And_Excitability": "Cohort Re-Analysis · Clinical Trials & Excitability",
    "Batch_6_BA9_Named_Genes_And_Screen_Audit": "Cohort Re-Analysis · Mendelian Chaperone & Subgroups",
    "Phase2_Track1_Multiplex_Splice": "3D & PK-PD · Multiplex Splice & Kv7.2",
    "Phase2_Track2_SARM1_YKT6_Allostery": "3D & PK-PD · SARM1/YKT6 & MWC Allostery",
    "Phase2_Track3_Subtype_Precision_Translation": "3D & PK-PD · CSF Subtypes & Pulsed PK-PD",
    "Phase2_Track4_CellType_Isoform_Resolution": "3D & PK-PD · Vascular & Subunit Isoforms",
    "Phase3B_DeNovo_Discovery": "Multi-Omic Triage · Transcriptome, CSF & Screen",
    "Phase3A_Execution_Safety": "Hybridization Safety · 254,070-tx GRCh38 Scan",
    "Phase4_Final_Synthesis": "Portfolio Synthesis · Unified Integration",
}


def _display_run_id(rid: str) -> str:
    return "RUN-INIT-000" if rid == "CAR-RUN-000" else rid


def _clean_run_out(out: str, rid: str = "") -> str:
    if rid == "CAR-RUN-000":
        return "registries/*.csv;schemas/dataset_files_lock.json"
    s = out.replace("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md;reports/CARBON_ALS_INTERACTIVE_EXPLORER.html;reports/monographs;reports/github_pages", "docs/index.html;docs/monographs")
    return re.sub(r"reports/CARBON_ALS_[A-Za-z0-9_.]*", "docs/index.html", s)


def clean_rep_text(txt: str) -> str:
    s = txt.replace("CarbonALS", "ExploreALS").replace("carbonals", "ExploreALS")
    s = re.sub(r"\bExploreALS_R\d+\b|\bExploreALS_G1A06\b", "prior literature catalog", s)
    s = re.sub(r"\bExploreALS\b(?=\s+(?:21-candidate|datasets|evidence|bibliographic|adversarial|cross-track|Phase 10A|40 items|items))", "prior literature catalog", s)
    s = re.sub(r"\b(?:baseline|prior)\s+intake\b", "published catalog", s, flags=re.I)
    s = re.sub(r"\bv0\b", "prior catalog", s, flags=re.I)
    s = s.replace("Phase-4 ChEMBL", "FDA-approved (ChEMBL max_phase=4)").replace("Phase-4 ", "FDA-approved (ChEMBL max_phase=4) ")
    s = s.replace("excluding all 33 curated clinical/genetic programs + 18 subunit/comparator genes", "evaluating non-Mendelian/non-trial targets beyond established clinical/genetic loci and 18 complex subunits")
    s = s.replace("Adjudicated 19 atomic de novo candidates", "Adjudicated 19 multi-omic transcriptome, CSF, and iPSC-screen candidates")
    s = s.replace("across all 17 surviving programs", "across active therapeutic programs")
    s = s.replace("TIER_2_FOCUSED_GATE_FIRST", "Tier 2 · Validation Gate")
    s = s.replace("TIER_3_EXPLORATORY_DISCOVERY", "Tier 3 · Exploratory Discovery")
    s = s.replace("TIER_4_PARKED_INSUFFICIENT_EVIDENCE", "Tier 4 · Parked Watchlist")
    s = s.replace("RECLASSIFY_BENCHMARK_OR_BIOMARKER", "Benchmark / Biomarker")
    s = s.replace("ESTABLISHED_BENCHMARK", "Established Benchmark")
    s = s.replace("CANDIDATE_BIOMARKER", "Candidate Biomarker")
    s = s.replace("DEPRIORITIZED_TESTED_REGIMEN", "Deprioritized · Tested Regimen")
    s = s.replace("FALSIFIED_PK_SAFETY", "Excluded · PK/Safety")
    s = s.replace("FALSIFIED_CLINICAL", "Falsified · Clinical")
    s = s.replace("ARTIFACT_CONFOUNDED", "Assay-Confounded")
    s = s.replace("KEEP_CORE", "Keep · Core")
    s = s.replace("GAPMER_RNASE_H 3'Ext", "3'-extension target").replace("GAPMER_RNASE_H", "3'-extension target")
    s = s.replace("sub18_core_nonconstr", "18nt-subcore(non-constrained)")
    s = re.sub(r"\bDS045\b|\bD045\b", "Trautwig 2025 CSF", s)
    s = re.sub(r"\bD003\b", "Pineda 2024 snRNA-seq", s)
    s = re.sub(r"Phase\s*3A(\s*v2)?", "GRCh38 Hybridization Safety", s, flags=re.I)
    s = re.sub(r"Wave\s+2", "multi-cohort verification", s, flags=re.I)
    s = re.sub(r"(?:5D\s*(?:Liability)?|gene-liability|liability)\s*=\s*[0-9.]+/100(?:\s*\([^)]*\))?[;,\s]*", "", s, flags=re.I)
    s = re.sub(r"[;,\s]*\([^)]*[0-9.]+/100[^)]*\)", "", s)
    s = s.replace("pm1_50", "50bp-SS 1mm").replace("pm2_25", "25bp-SS 2mm").replace("sp0;", "spliced 0mm;")
    s = s.replace("assert_unique_donors", "unique-donor check").replace("exclude_pure_ftd=True", "excluding pure FTD")
    s = s.replace("assert_modality", "modality-lock check").replace("assert_contrast_pair", "matched-contrast check")
    s = s.replace("OVERLAPPING_PLATFORM_VALIDATION", "overlapping-platform validation")
    return polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(re.sub(r"\s{2,}", " ", s).strip())))


def _map_cand_list(raw_cands: str) -> str:
    out: list[str] = []
    for tok in raw_cands.split(";"):
        t = tok.strip()
        if not t:
            continue
        try:
            acc = legacy_to_accession(t)
        except ValueError:
            acc = translate_legacy_tokens_in_prose(t)
        if acc not in out:
            out.append(acc)
    return ";".join(out)


def build_replication_payloads(
    run_rows: list[dict[str, str]],
    ds_rows: list[dict[str, str]],
    stat_rows: list[dict[str, str]],
    ovl_rows: list[dict[str, str]],
    ev_all_rows: list[dict[str, str]],
) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    run_cands: dict[str, list[str]] = {}
    ev_cid_map: dict[str, str] = {}
    for e in ev_all_rows:
        lcid = e["carbon_id"].strip()
        cid = legacy_to_accession(lcid)
        rid = e["analysis_run_id"].strip()
        ev_cid_map[e["evidence_id"].strip()] = cid
        if cid not in run_cands.setdefault(rid, []):
            run_cands[rid].append(cid)

    js_runs: list[dict] = [
        {"id": fid, "grp": grp, "script": sc, "out": "Terminal verification table (rtol=1e-4)", "ds": ds, "cands": cands, "sum": clean_rep_text(sm), "flag": True, "liv": False}
        for fid, grp, sc, ds, cands, sm in FLAGSHIP_DEFS
    ]
    ds_extra_cands: dict[str, list[str]] = {}
    for r in run_rows:
        rid = r["analysis_run_id"]
        rc_list = run_cands.get(rid, [])
        is_living_run = bool(rc_list) and all(c.startswith("EALS-") and c[5:].isdigit() and int(c[5:]) >= 53 for c in rc_list)
        if len(rc_list) == 1 or is_living_run:
            for dtok in r["datasets_used"].split(";"):
                dtok = dtok.strip()
                if dtok and not dtok.startswith("DS_BASE"):
                    for c_acc in rc_list:
                        if c_acc not in ds_extra_cands.setdefault(dtok, []):
                            ds_extra_cands[dtok].append(c_acc)
        js_runs.append({
            "id": _display_run_id(rid),
            "grp": STAGE_LABELS.get(r["phase_batch"], r["phase_batch"].replace("_", " ")),
            "script": ("scripts/verify_explore_als.py;scripts/fetch_open_datasets.py" if rid == "CAR-RUN-000" else r["script_relpath"]),
            "out": _clean_run_out(r["output_artifacts"], rid),
            "ds": ";".join(d for d in r["datasets_used"].split(";") if d and not d.startswith("DS_BASE")),
            "cands": ";".join(rc_list),
            "sum": clean_rep_text(r["summary"]),
            "flag": False,
            "liv": bool(re.fullmatch(r"RUN-P4-(?:00[7-9]|0[1-9]\d|[1-9]\d\d)", rid)),
        })

    def _merge_ds_cands(ds_id: str, raw_cands: str) -> str:
        base = [x for x in _map_cand_list(raw_cands).split(";") if x]
        for extra in ds_extra_cands.get(ds_id, []):
            if extra not in base:
                base.append(extra)
        return ";".join(base)

    js_ds = [
        {
            "id": d["dataset_id"], "dom": d["domain"].replace("_", " "), "rel": d["local_relpath"],
            "acc": clean_rep_text(d["accession_or_doi"]), "lic": clean_rep_text(d["license_or_access"]),
            "mb": f"{int(d['size_bytes'])/1e6:.2f} MB" if int(d["size_bytes"]) >= 100_000 else f"{int(d['size_bytes'])/1e3:.1f} KB",
            "sha": d["sha256"], "cands": _merge_ds_cands(d["dataset_id"], d["relevant_candidates"]), "desc": clean_rep_text(d["description"]),
            "tier": d["redistribution_tier"], "url": d["canonical_fetch_url_or_instructions"],
        }
        for d in ds_rows
    ]
    _bf_fp = Path(__file__).resolve().parents[1] / "outputs" / "v2101_verified_se_ci_backfill.json"
    _uir_map = (
        json.loads(_bf_fp.read_text(encoding="utf-8")).get("uncertainty_reason_when_blank", {})
        if _bf_fp.is_file()
        else {}
    )
    js_formulas = [
        {
            "eid": s["evidence_id"],
            "cid": ("" if s["evidence_id"] == "EV-P3A-004" else ev_cid_map.get(s["evidence_id"], "")),
            "run": _display_run_id(s["analysis_run_id"]),
            "cls": s["inference_class"], "unit": s["statistical_unit"], "nu": s["n_statistical_units"],
            "ndon": s["n_unique_donors_or_participants"],
            "con": (
                "Execution-readiness separation of clinical development stage from biological actionability across 17 active curated programs"
                if s["evidence_id"] == "EV-P3A-004"
                else clean_rep_text(s["exact_contrast"])
            ),
            "mod": (
                "Deterministic multi-criteria execution-readiness triage across 17 curated active programs"
                if s["evidence_id"] == "EV-P3A-004"
                else clean_rep_text(s["model_formula_or_test"])
            ),
            "est": ("17/17 execution-readiness programs verified" if s["evidence_id"] == "EV-P3A-004" else clean_rep_text(s["effect_estimate"])),
            "ci": clean_rep_text(s["se_or_ci95"]),
            "uir": ("" if s["se_or_ci95"].strip() else clean_rep_text(_uir_map.get(s["evidence_id"], ""))),
            "up": s["unadjusted_or_primary_nominal_p"],
            "cp": s["covariate_adjusted_nominal_p"], "mp": s["multiplicity_adjusted_p"],
            "mfam": s["multiple_testing_family"], "excl": clean_rep_text(s["missingness_or_exclusion_rule"]),
            "ovl": s["overlap_group_id"], "anc": s["anchor_type"], "arel": s["anchor_relpath"], "sha": s["sha64"],
        }
        for s in stat_rows
    ]
    js_ovl = [
        {
            "id": o["overlap_group_id"], "name": o["cluster_name"], "ds": o["datasets_involved"],
            "rule": clean_rep_text(o["donor_accounting_and_anti_pseudoreplication_rule"]),
            "formula": clean_rep_text(o["canonical_model_formula"]),
        }
        for o in ovl_rows
    ]
    return js_runs, js_ds, js_formulas, js_ovl
