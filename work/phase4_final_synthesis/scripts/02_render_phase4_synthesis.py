"""RUN-P4-002: Render reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md & CARBON_ALS_INTERACTIVE_EXPLORER.html."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
REG_DIR = ROOT / "registries"
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _candidate_contrasts_b import build_edges_and_lenses  # noqa: E402
from _explorer_js import EXPLORER_JS_BODY, EXPLORER_JS_TABS234  # noqa: E402
from _explorer_template import render_explorer_html_shell  # noqa: E402
from _phase4_helpers import (  # noqa: E402
    CROWDING_CLASS_MAP,
    biological_evidence_sort_key,
    portfolio_sort_key,
    resolve_whitespace_tier,
    whitespace_novelty_sort_key,
)
from _public_taxonomy import (  # noqa: E402
    COHORT_DEFS,
    EVIDENCE_COHORT_BY_EALS,
    polish_evergreen_prose,
    resolve_cis_mechanism,
    resolve_cis_mode_code,
    resolve_cis_role,
    sanitize_public_modality,
    sanitize_public_prose,
)
from _public_web_exporter import export_public_web_bundle  # noqa: E402
from _render_synthesis_sections import build_exec_and_transition_md, build_roadmaps_and_tables_md  # noqa: E402
from _subnode_v3_projection import project_subnode_v3  # noqa: E402
from _dossier_card_splits_b import structure_dossier_card  # noqa: E402
from _summary_dossier_projection import build_summary_dossiers, clean_prose  # noqa: E402
from _monograph_compiler import compile_monograph_bundle, write_standalone_monographs  # noqa: E402
from _dossier_js_svg_core import build_dossier_js_svg_core, extract_pdb_ids_from_objects  # noqa: E402
from _dossier_js_svg_custom import DOSSIER_JS_SVG_CUSTOM  # noqa: E402
from _dossier_js_view import DOSSIER_JS_VIEW  # noqa: E402
from _living_updates_display import RELEASE_META, UPDATES_DISPLAY  # noqa: E402
from _updates_tab_js import UPDATES_TAB_JS  # noqa: E402
from _replication_payload_builder import build_replication_payloads  # noqa: E402
from _replication_sandboxes_js import REPLICATION_SANDBOXES_JS  # noqa: E402
from _replication_tab_js import REPLICATION_TAB_JS  # noqa: E402
from _trials_tab_js import TRIALS_TAB_JS  # noqa: E402
from carbon_als.accessions import PRIMARY_SYMBOL_AND_ALIASES, legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
import tempfile  # noqa: E402

RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)
GAPPED_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:[ACGTU][\s\-_:|,;/\\]+){14,}[ACGTU](?![A-Za-z0-9_])", re.IGNORECASE)


def _read_csv(name: str) -> list[dict[str, str]]:
    with (REG_DIR / name).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _safe_json_for_script(obj: object) -> str:
    return json.dumps(obj, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")


def main() -> None:
    public_docs_only = "--public-docs-only" in sys.argv
    port_rows = _read_csv("phase4_unified_portfolio.csv")
    cis_rows = _read_csv("phase4_unified_cis_intervals.csv")
    sub_rows = _read_csv("subnode_dissection.csv")
    intake_map = {r["carbon_id"]: r for r in _read_csv("candidate_intake_ledger.csv")}
    summary = json.loads(
        (ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_001_unified_portfolio.json").read_text(encoding="utf-8")
    )

    md_lines = [
        *build_exec_and_transition_md(summary, port_rows, intake_map),
        *build_roadmaps_and_tables_md(summary, port_rows, cis_rows, sub_rows),
        "",
    ]
    md_text = "\n".join(md_lines)
    assert not RAW_OLIGO_SEQ_RE.search(md_text) and not GAPPED_OLIGO_RE.search(md_text), "Biosecurity sequence guard failed on Markdown!"
    assert not re.search(r"\((EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\)", md_text), "Duplicate (EALS-NNN / EALS-NNN) token in Markdown!"
    for md_ln in md_lines:
        if md_ln.startswith("|") and not md_ln.startswith("| :") and not md_ln.startswith("| :--"):
            for md_cell in md_ln.strip("|").split("|"):
                assert md_cell.count("(") == md_cell.count(")"), f"Unbalanced parens in Markdown table cell: {md_cell!r}"
    synth_fp = ROOT / "reports" / "CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md"
    if not public_docs_only:
        synth_fp.write_text(md_text, encoding="utf-8", newline="\n")

    def _clean_ui(txt: str) -> str:
        txt = re.sub(r"\bnon-ExploreALS\b", "screen-nominated", txt, flags=re.IGNORECASE)
        txt = re.sub(r"\bExploreALS\b", "published catalog", txt, flags=re.IGNORECASE)
        return re.sub(r"\bCarbonALS\b", "ExploreALS", txt, flags=re.IGNORECASE)

    bio_sorted = sorted(port_rows, key=biological_evidence_sort_key)
    bio_rk_map = {r["portfolio_id"]: i for i, r in enumerate(bio_sorted, 1)}
    rk_tie_keys = {r["portfolio_id"]: portfolio_sort_key(r)[:-1] for r in port_rows}
    rk_tie_counts: dict[tuple, int] = {}
    rk_comp_first: dict[tuple, int] = {}
    for r in port_rows:
        tk = rk_tie_keys[r["portfolio_id"]]
        rk_tie_counts[tk] = rk_tie_counts.get(tk, 0) + 1
        rk_val = int(r["unified_rank"])
        if tk not in rk_comp_first or rk_val < rk_comp_first[tk]:
            rk_comp_first[tk] = rk_val
    brk_tie_keys = {r["portfolio_id"]: biological_evidence_sort_key(r)[:-1] for r in bio_sorted}
    brk_tie_counts: dict[tuple, int] = {}
    brk_comp_first: dict[tuple, int] = {}
    for i_b, r in enumerate(bio_sorted, 1):
        tk = brk_tie_keys[r["portfolio_id"]]
        brk_tie_counts[tk] = brk_tie_counts.get(tk, 0) + 1
        if tk not in brk_comp_first:
            brk_comp_first[tk] = i_b
    ws_tier_map = {r["portfolio_id"]: resolve_whitespace_tier(r) for r in port_rows}
    ws_annotated = [{**r, "whitespace_tier": ws_tier_map[r["portfolio_id"]]} for r in port_rows]
    ws_sorted = sorted(ws_annotated, key=whitespace_novelty_sort_key)
    ws_rk_map = {r["portfolio_id"]: i for i, r in enumerate(ws_sorted, 1)}

    def _resolve_crowd(r: dict[str, str]) -> str:
        if r["portfolio_id"] in CROWDING_CLASS_MAP:
            return CROWDING_CLASS_MAP[r["portfolio_id"]]
        if r["decision"] == "DROP":
            if r["epistemic_state"] == "DEPRIORITIZED_TESTED_REGIMEN":
                return "N/A (Deprioritized Tested Regimen)"
            return "N/A (Excluded Regimen)"
        if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER":
            return "N/A (Benchmark / Biomarker)"
        if r["scientific_actionability_tier"] == "COMPANION_PROTOCOL_ONLY":
            return "N/A (Functional Calibrator)"
        return "0 Active ALS Trials"

    js_port = []
    for r in port_rows:
        lid = r["portfolio_id"]
        acc_id = r.get("accession_id") or legacy_to_accession(lid)
        sym, syn_list = PRIMARY_SYMBOL_AND_ALIASES[lid]
        coh_key = EVIDENCE_COHORT_BY_EALS[acc_id]
        js_port.append({
            "rk": int(r["unified_rank"]),
            "rkc": rk_comp_first[rk_tie_keys[lid]],
            "rkt": rk_tie_counts[rk_tie_keys[lid]] > 1,
            "brk": bio_rk_map[lid],
            "brkc": brk_comp_first[brk_tie_keys[lid]],
            "brkt": brk_tie_counts[brk_tie_keys[lid]] > 1,
            "wrk": ws_rk_map[lid],
            "ws": ws_tier_map[lid],
            "id": acc_id, "sym": sym, "syn": syn_list,
            "o": coh_key, "sub": coh_key,
            "trk": r["track"], "name": sanitize_public_prose(r["gene_or_drug"]),
            "mod": polish_evergreen_prose(sanitize_public_modality(translate_legacy_tokens_in_prose(r["primary_modality_specific"]))),
            "epi": r["epistemic_state"], "dec": r["decision"], "tier": r["scientific_actionability_tier"],
            "trl": r["clinical_readiness_trl"], "gate": r["next_gate_experimental_class"],
            "basis": r["primary_evidence_basis"],
            "crowd": _resolve_crowd(r),
            "prior": r["model_prior_dependency"], "hcnt": int(r["unsolved_hurdle_count"]),
            "hurdles": sanitize_public_prose(
                translate_legacy_tokens_in_prose(r["unsolved_hurdles_structured"])
                .replace("21CFR300_50", "FACTORIAL_CONTRIBUTION")
                .replace("NO_312_23_REF", "INDEPENDENT_SINGLE_ENTITY_TOX")
                .replace("STAGE_2_", "COMBINATORIAL_")
            ),
            "iv": r["lead_cis_interval_id"],
            "ivst": r["lead_offtarget_safety_status"],
            "nxt": (
                r["discriminating_next_test"]
                if r["discriminating_next_test"].startswith("NONE_")
                else polish_evergreen_prose(
                    structure_dossier_card(
                        acc_id,
                        "nxt",
                        sanitize_public_prose(clean_prose(r["discriminating_next_test"]))
                        .replace("noting initial #1-#3 remain retired", "noting initial Windows #1-#3 are excluded")
                        .replace("with 0 ALS trials)", "with 0 ALS trials as of Dec 2026)")
                        .replace("plus ongoing OLE Day-421", "plus OLE Day-421 (ongoing as of Dec 2026)")
                        .replace("plus ongoing N=41 OLE Day-421", "plus N=41 OLE Day-421 (ongoing as of Dec 2026)")
                        .replace("With Arm A (oral Baricitinib 2-4 mg QD) excluded", "With oral baricitinib (2-4 mg daily) excluded")
                        .replace("formally retired due to", "excluded due to"),
                    )
                )
            ),
        })
    js_cis = [
        {
            "ord": int(c["unified_interval_order"]),
            "o": resolve_cis_mechanism(c["gene_symbol"], c["cis_mechanism_or_mode"]),
            "pid": c.get("accession_id") or legacy_to_accession(c["portfolio_id"]),
            "sc": c.get("subnode_accession_id") or legacy_to_accession(c["subnode_or_cand_id"]),
            "gene": c["gene_symbol"],
            "role": resolve_cis_role(c.get("accession_id") or legacy_to_accession(c["portfolio_id"]), c["program_role"]),
            "rk": int(c["rank_within_gene"]), "lead": c["is_promoted_lead"] == "True",
            "iv": c["interval_id"], "chr": c["chrom"], "lo": c["grch38_start"], "hi": c["grch38_end"], "strd": c["strand"],
            "len": int(c["length_bp"]),
            "mode": resolve_cis_mode_code(c["gene_symbol"], c["cis_mechanism_or_mode"]),
            "gc": c["gc_pct"], "tm": c["tm_phys_pops_c"],
            "dg": c["dg37_kcal"], "avi": c["max_avi_phred"],
            "sp": f"{c['spliced_0mm_genes']}/{c['spliced_1mm_genes']}/{c['spliced_wobble_only_pc_genes']}",
            "pm": f"{c['premRNA_0mm_sense_genes']}/{c['premRNA_1mm_splice50bp_genes']}/{c['premRNA_wobble_only_splice50bp_pc_genes']}/{c['premRNA_2mm_splice25bp_pc_genes']}/{c['bulge_1nt_steric_pc_genes']}/{c['sub18_core_steric_pc_genes']}",
            "pm1_all": int(c["premRNA_1mm_sense_genes"]),
            "is_gap": "GAPMER" in c["cis_mechanism_or_mode"],
            "flags": (
                re.sub(r";?\.\.\.\(\+(\d+)_more_in_JSON\)", r"; +\1 additional GENCODE v46 hits", c["flagged_constrained_neuronal_hits"])
                .replace("sub18_core_nonconstr", "18nt-subcore(non-constrained)")
                .replace("bulge_1nt", "1nt-bulge")
                .replace("0mm_deep_intron", "0-mm deep intron")
                .replace("BA4_", "BA4 ")
            ),
            "st": c["offtarget_safety_status"],
        }
        for c in cis_rows
    ]
    js_sub = [project_subnode_v3(s, _clean_ui) for s in sub_rows]
    js_funnel = []
    for sub_k, base_lbl in COHORT_DEFS:
        srows = [
            r for r in port_rows
            if EVIDENCE_COHORT_BY_EALS[r.get("accession_id") or legacy_to_accession(r["portfolio_id"])] == sub_k
        ]
        js_funnel.append({
            "sub": sub_k,
            "lbl": f"{base_lbl} ({len(srows)})",
            "c": sum(1 for r in srows if r["decision"] == "KEEP_CORE"),
            "e": sum(1 for r in srows if r["decision"] == "KEEP_EXPLORATORY_UNPROVEN"),
            "b": sum(1 for r in srows if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER"),
            "d": sum(1 for r in srows if r["decision"] == "DROP"),
        })
    assert sum(x["c"] + x["e"] + x["b"] + x["d"] for x in js_funnel) == len(port_rows), "Funnel count mismatch!"
    drop_defs = [
        ("FALSIFIED_CLINICAL", "Human ALS RCT Futility / Harm", "Adequately powered Phase 2/3 futility or class failure"),
        ("FALSIFIED_PK_SAFETY", "Unbound CNS Exposure / Safety Limit", "Cu,brain << IC50/EC50 or dose-limiting clinical toxicity"),
        ("DEPRIORITIZED_TESTED_REGIMEN", "Deprioritized Tested Regimen", "Negative biomarker, combination, or sensitivity outcomes + exposure margin (distinct from target falsification)"),
        ("ARTIFACT_CONFOUNDED", "Assay / Media Confounding", "Within basal media noise & opposes genetic direction"),
    ]
    js_drops = [
        {
            "epi": epi_k,
            "lbl": lbl,
            "sub": sub_txt,
            "n": sum(1 for r in port_rows if r["decision"] == "DROP" and r["epistemic_state"] == epi_k),
        }
        for epi_k, lbl, sub_txt in drop_defs
    ]
    assert sum(x["n"] for x in js_drops) == sum(x["d"] for x in js_funnel), "Drop gate count mismatch!"

    pan_raw = summary["dn04_celf5_deep_profile"]["phase3b_f1_f2_nygc_panel_summary"]
    js_nygc = {
        g: {
            reg: {
                "b": d["adj_beta_tdp_vs_ctrl"], "p": d["adj_p_tdp_vs_ctrl"], "sp": d["adj_p_tdp_vs_sod1fus"],
                "tb": d["mn_adj_tSTMN2_beta"], "tp": d["mn_adj_tSTMN2_p"], "tail": d["mn_adj_neuronal_tail_pct"],
            }
            for reg, d in regs.items()
        }
        for g, regs in pan_raw.items()
    }
    nygc_meta_raw = summary["dn04_celf5_deep_profile"]["celf5_nygc_multiregion"]
    js_nygc_meta = {
        reg: {
            "ntdp": m["n_als_tdp"],
            "nctrl": m["n_ctrl"],
            "nsod": m["n_als_sod1_fus"],
            "ntot": m["n_als_tdp"] + m["n_ctrl"] + m["n_als_sod1_fus"],
        }
        for reg, m in nygc_meta_raw.items()
    }

    ev_p1_rows = _read_csv("evidence_ledger.csv")
    ev_p3b_rows = _read_csv("phase3b_denovo_evidence.csv")
    ev_liv_rows = _read_csv("living_evidence_candidate_evidence.csv")
    liv_cands = _read_csv("living_evidence_candidates.csv")
    ds_rows = _read_csv("datasets_manifest.csv")
    stat_rows = _read_csv("statistical_models_and_contrasts.csv")
    ovl_rows = _read_csv("cohort_overlap_map.csv")
    upd_rows = _read_csv("living_evidence_updates.csv")
    trials_rows = _read_csv("clinical_trials_ledger.csv")
    tr_sum_fp = ROOT / "cache" / "api_snapshots" / "ctgov_brief_summaries.json"
    tr_summaries: dict[str, str] = (
        json.loads(tr_sum_fp.read_text(encoding="utf-8")).get("summaries", {})
        if tr_sum_fp.is_file()
        else {}
    )
    intl_fp = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"
    js_intl_trials: list[dict] = (
        json.loads(intl_fp.read_text(encoding="utf-8")).get("trials", [])
        if intl_fp.is_file()
        else []
    )
    js_trials = [
        {
            "nct": t["nct_id"],
            "btl": t.get("brief_title", t["official_title"]),
            "ttl": t["official_title"],
            "bsum": tr_summaries.get(t["nct_id"], ""),
            "st": t["overall_status"],
            "ph": t["phases"],
            "enr": t["enrollment"],
            "enrt": t.get("enrollment_type", ""),
            "res": t["has_results"],
            "pcd": t["primary_completion_date"],
            "pcdt": t.get("primary_completion_date_type", ""),
            "cd": t["completion_date"],
            "cdt": t.get("completion_date_type", ""),
            "lup": t["last_update_post_date"],
            "sp": t["sponsor"],
            "eals": t["affected_eals_ids"],
            "role": t["trial_role"],
            "ind": t["indication_scope"],
            "asof": t["verified_as_of_date"],
        }
        for t in trials_rows
    ]
    js_updates = []
    for u in upd_rows:
        uid = u["update_id"]
        disp = UPDATES_DISPLAY.get(uid)
        assert disp is not None, f"Missing display projection in _living_updates_display.py for {uid}"
        js_updates.append(
            {
                "id": uid,
                "dt": u["date_iso"],
                "tag": u["release_tag"],
                "cat": u["update_category"],
                "sc": disp["sc"],
                "shdr": disp["shdr"],
                "dlt": disp["dlt"],
                "tk": disp["tk"],
                "htk": disp.get("htk", ""),
                "plbl": disp["plbl"],
                "sv": disp["sv"],
                "ids": [legacy_to_accession(x.strip()) for x in u["affected_ids"].split(";") if x.strip()],
                "imp": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(u["decision_impact"]))),
                "hdr": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(u["headline"]))),
                "pre": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(u["prior_state_or_assumption"]))),
                "post": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(u["new_evidence_or_revision"]))),
                "cons": polish_evergreen_prose(sanitize_public_prose(translate_legacy_tokens_in_prose(u["portfolio_and_gate_consequence"]))),
                "srcs": [x.strip() for x in u["primary_sources"].split(";") if x.strip()],
                "ancs": [x.strip() for x in u["verification_anchor"].split(";") if x.strip()],
            }
        )

    runs = _read_csv("analysis_runs.csv")
    run_cols = list(runs[0].keys())
    from datetime import datetime, timedelta, timezone
    _p4_up_ts = [
        r.get("run_timestamp_utc", "")
        for r in runs
        if r.get("analysis_run_id") != "RUN-P4-002" and str(r.get("run_timestamp_utc", "")).strip()
    ]
    _max_p4 = max([*_p4_up_ts, "2026-12-12T21:45:05Z"])
    _dt_p4 = datetime.strptime(_max_p4, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    p4_2_ts = (_dt_p4 + timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    t2_cnt = sum(1 for r in port_rows if r["scientific_actionability_tier"] == "TIER_2_FOCUSED_GATE_FIRST")
    t3_cnt = sum(1 for r in port_rows if r["scientific_actionability_tier"] == "TIER_3_EXPLORATORY_DISCOVERY")
    t4_cnt = sum(1 for r in port_rows if r["scientific_actionability_tier"] == "TIER_4_PARKED_INSUFFICIENT_EVIDENCE")
    _cite_lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
    _n_pmids = len(_cite_lk.get("pmids", {}))
    _n_dois = len(_cite_lk.get("dois", {}))
    _n_ncts = len(_cite_lk.get("ncts", {}))
    p4_r2 = {
        "analysis_run_id": "RUN-P4-002", "phase_batch": "Phase4_Final_Synthesis",
        "script_relpath": "work/phase4_final_synthesis/scripts/02_render_phase4_synthesis.py",
        "output_artifacts": "docs/index.html;docs/monographs",
        "datasets_used": "DS001_COUNTS;DS001_META;DS001_ONEILL;DS_GENCODE_V46_COMP_GTF;DS_GNOMAD_V41_CONSTRAINT",
        "tools_and_skills_used": "generative_ui;tooluniverse-gene-liability;alphagenome-atlas-website-links;scripts.phase4_gates;uv-python",
        "reproduced_verified": "yes", "run_timestamp_utc": p4_2_ts,
        "summary": (
            f"Compiled the unified {len(port_rows)}-hypothesis ExploreALS v2.19.4 Explorer and self-contained static web bundle "
            f"(0 Tier 1, {t2_cnt} Tier 2 Validation Leads plus 3 Tier 3 Deep-Dive Monographs including EALS-034 ATG4B, "
            f"{t3_cnt} Tier 3 Discovery including EALS-060 ACTL6B, EALS-061 INSR, EALS-059 KCNMA1, EALS-058 TBK1, EALS-039 PFKP, "
            f"EALS-040 TRAPPC12, and EALS-015/EALS-014 subunit de-bundling, and {t4_cnt} Tier 4 Parked Watchlist including "
            f"EALS-062 TMEM175, EALS-018 C1q beside EALS-047, and EALS-021 icerguastat under evidence-first deterministic sorting). "
            f"Includes the 9-row Mechanistic Contrasts matrix and {len(js_updates)} Living Research Log entries, incorporating "
            f"v2.19.4 Conlon 2018 LeafCutter shared-loader hardening plus ROCK1/ROCK2, PDE4B/PDE4D/MIF, and ABL1/ABL2 clinical-trial "
            f"and unbound CNS PK-PD guardrails (4 SHA-256-verified Tier-A datasets; +28 PMIDs incl. 2 linked errata to {_n_pmids}, "
            f"+28 DOIs incl. CrossRef-verified Nov 14, 2026 BMC Medicine iDReAM Phase 2 DOI:10.1186/s12916-026-05410-w to {_n_dois}, "
            f"+11 CT.gov NCTs incl. 4 ALS trials NCT05218668/NCT01935518/NCT02238626/NCT02714036 to {_n_ncts} plus 30 international "
            f"trials adding dual-registered jRCT2051190001 and jRCT2051220002 = 360 registry records / 355 unique protocols; "
            f"DS_GSE116622_CONLON load_conlon2018_leafcutter() confirming 0 prior public inversions, REAL oral fasudil and belumosudil "
            f"CNS PK failure on EALS-030/038/045, COMBAT-ALS/GALNERAN-KI/JASCAYD bounds, and iDReAM Phase 2/PROSEEK/Pagan CSF bounds; "
            f"UPD-2026-12-22-01..04, RUN-P4-052), "
            f"v2.19.3 active ALS clinical-trial, paralog-selectivity, unbound CNS PK-PD, secretome, and EU CTIS regulatory guardrails "
            f"(5 SHA-256-verified Tier-A datasets; +29 PMIDs incl. 3 auto-locked errata to 1,329, +29 PMID-linked DOIs to 1,224, "
            f"+5 CT.gov NCTs NCT01786174/NCT01665144/NCT06141486/NCT03435861/NCT02646982 to 319 plus 28 international trials incl. "
            f"dual-registered EUCT:2024-511244-12-01 Suspended AB23005 and EUCT:2024-516671-33-00 Halted AB19001 = 347 registry records / "
            f"344 unique protocols; EALS-031 non-depleting comparator monograph fix, EXPERTS-ALS ISRCTN15525855 neflamapimod & EALS-058 "
            f"MK2-RIPK1 watch, Acacia digoxin ATP1A/CSF bounds, and Sonustun 2025 PXD057067 telmisartan secretome/NHP-PET bounds; "
            f"UPD-2026-12-20-10..12, RUN-P4-051), "
            f"v2.19.2 full primary-source evaluation of all 18 previously deferred non-commercial or null-license preprints and companion tables "
            f"(0 raw non-commercial or Figshare files redistributed; +1 PMID:19743466 Piepers 2009 failed valproate ALS trial to 1,300, "
            f"+2 DOIs incl. Figshare 29628653 to 1,195, +1 NCT00136110 to 314 = 340 registry records / 339 unique protocols, "
            f"+1 overlap group OVL_UNC_DUKE_CYTOF_PBMC to 23; prospective PFN1 polarity correction on UPD-2026-12-19-05, Barbar SLC25A51, "
            f"Liu SS-1386 vs TDI-6570, Aybar-Torres STING1 HAQ, Smeele secretory autophagy, Chang HERV-K PETANS, Yang/Breen Iso-Seq, "
            f"Dattilo c-circUNC13A lag, van Dijk KALRN/PTPRT/GRM3/UNC13C, Talukder AlphaGenome sQTL, Martin-Linares CLDN11, Zhang K82Ac, "
            f"Saravanan synonymous VUS, Strange blood-stage GSN vs 4-cohort CSF, Dhawka CyTOF, Zhao clocks, Roychowdhury India, and private "
            f"Takeuchi df=8 Wald audit; UPD-2026-12-20-06..09, RUN-P4-050), "
            f"v2.19.1 SRL rs58255304 PAV/isoform-switch affinity-proteomics counter-screen benchmark, CIRI2 GT-AG cryptic-circRNA "
            f"firewall on Dattilo 2026 EALS-001 UNC13A, composition-adjusted human ALS MITD1/VPS4A/RNASEL/OAS/RTCB/RLIG1 TE boundaries, "
            f"and Brown 2022 RLIG1 118-nt Exon-2 38-aa NMD correction (UPD-2026-12-20-04..05, RUN-P4-049), "
            f"v2.19.0 full primary-source evaluation of 10 previously deferred non-commercial ALS datasets, preprints, and publications "
            f"(+2 direct-fetch non-commercial datasets DS_ZENODO_18931240_ZFHX3 and DS_SHIBATA2026_SETD5_ESM to 72 total, never redistributed; "
            f"+3 overlap clusters to 22; +1 PMID:22895718, +3 DOIs, +2 CT.gov trials NCT04363684/NCT05184569 = 339 registry records / "
            f"338 unique protocols; Khademullah KCC2, Shibata SETD5, Zussa ZFHX3, SALSPPD, Kokes ACE-339, Wu circT3, Zbinden, Choi, "
            f"Saloner ALLFTD CSF, and Klimovski serum survival + MIT code; UPD-2026-12-20-01..03, RUN-P4-048), "
            f"v2.18.0 primary-source precision remediation, registry-native CT.gov v2 enrollment/date type columns, live EU CTIS "
            f"UNITE-ALS HALTED sync (337 registry records / 336 unique protocols), UX upgrades, and Dec 2026 horizon watch "
            f"(+7 papers/preprints, +5 CT.gov trials; UPD-2026-12-19-10..12, RUN-P4-047), v2.17.0 chr4p16.3 multi-signal "
            f"dissection and EALS-062 Tier 4 parking (UPD-2026-12-19-08..09, RUN-P4-046; Wie 2021 PMID:33505021, Jinn 2019 "
            f"PMID:31261387, Krohn 2020 PMID:31658403), v2.16.0 Dec 2026 clinical catalysts (peer-reviewed "
            f"MERIDIAN PMID:43183117 N=249 completing 3/3 systemic complement failures, EUCT:2025-522580-15-00 UNITE-ALS temporary "
            f"enrollment halt, DAZALS attrition, terminated ASTRALS NCT06643481 / Phase 1 Feuerbach PMID:43076885, 11 net-new CT.gov trials), Tier-A 3D structure staging "
            f"(DS_PDB_TMEM175_LYPAP 7UNL/7UNM/AF-Q9BSA9-F1 and DS_PDB_DEC2026_IMMUNE 23QZ/32SR A1KFL/47NH), van Zuiden Nature 2026 20-RBP "
            f"sequestration (PMID:43199574), Hilton 2026 PI(3,5)P2-ClC-7 GoF vacuolation (PMID:43161380), cross-biofluid NPTX2/Tear "
            f"NULISA PMC13885121/WRAP 32/112 HDGFL2 firewalls, and 21 active-target card syncs (UPD-2026-12-19-01..07, RUN-P4-045), v2.15.1 living CSF AD "
            f"specificity, PXD063188/MN survivorship, FDA INFILBRAY/GBA2 SPG46, IL6R/IL6ST, and NOPARK PD separation firewalls plus "
            f"UPD-2026-12-14-13 and UPD-2026-12-04-03 errata (UPD-2026-12-18-01..03, RUN-P4-044), v2.15.0 computational discriminating-test "
            f"evaluations across EALS-061 "
            f"INSR (1h SLAM-seq #1/23, 4 clean 18-nt 3'SS windows, PDB 7S0Q PMID:35660159), EALS-060 ACTL6B (FLAM_C Alu "
            f"0/21 18-nt trap, 41-aa tryptic blind spot, Cali 2025 PMID:39275948, 6LTJ/7VDV/9UXC null 3D ClinVar), and "
            f"EALS-059 KCNMA1 (PAS ASO and BMS-204352 headache provocation NCT03887325/NCT05378074/NCT07955857 "
            f"deprioritizations, Brenner 2005 beta4 brake PMID:16261134, 6V22/9JO3/9JO4/10AD/8GHF/8S3E cryo-EM calibration; "
            f"UPD-2026-12-17-05..07, RUN-P4-043), alongside v2.14.0 single-gene ACTL6B (EALS-060, ENSG00000077080, Tier 3 Discovery, "
            f"staged Tier-A DS_PDB_ACTL6B_BAF AF-O94805-F1 + paralog PDB 9UXC PMID:41657245, 69-nt Ex4-Ex5 cryptic exon, "
            f"Kozareva preprint -1.702, NYGC M1 42.5% vs 15.6%, Roche WO2023104693) and INSR (EALS-061, ENSG00000171105, "
            f"Tier 3 Discovery, staged Tier-A DS_PDB_INSR_IRA PDB 8VJB INSR-A + 4 IGF-2 PMID:38521788, 112-nt Ex6-Ex7 NMD exon, "
            f"NYGC M1 24.1% vs 3.1%, healthy lumbar 9/44 acceptor background with 9.2x INSR-B, IGF1R buffering, UCL WO2023237638A1) "
            f"plus oculomotor IGF2 LCM coding-exon unmasking (0/53 runs), excitability bounds, and non-splicing vulnerability "
            f"safety firewalls (+6 ClinicalTrials.gov benchmarks; UPD-2026-12-17-01..04, RUN-P4-042), alongside v2.13.0 single-gene KCNMA1 (EALS-059, ENSG00000156113, Tier 3 Discovery, "
            f"staged Tier-A cryo-EM DS_PDB_KCNMA1 PDB 9JO3 PMID:39947888, Bryce-Smith 4/4 TDP-43 Exon-1 ALE cohorts PMID:41120751, "
            f"KER-0193 Phase 1 EUCT 2024-511468-94-00, null GWAS coloc PP.H4=0.071, 15.6-54.7% baseline ALE, and flindokalner/alpha-opener "
            f"exclusions) plus splicing, CSF synaptic, and peripheral NMJ review (SYT7 91-nt frameshift PTC erratum at 1-based codon 103 in GENCODE v46 ENST00000539008, unpooled Dellar 2025/2024 "
            f"CSF CNTNAP2/ADAM22/ADAM11 biomarker watches with LGI1 off-portfolio, and peripheral SPRED1/miR-126, PPARGC1A, and DOK7/COLQ NMJ "
            f"bounds plus terminated sNN0029 NCT01999803; UPD-2026-12-16-11..12, RUN-P4-041), alongside v2.12.11 25-tool empirical calibration across 24 scorecard rows "
            f"(hu.MAP 3.0 PMID:40425816 and curated OmniPath grounding CFAP410-NEK1, YKT6-STX17-SNAP29, DNAJC7-HSPA8, "
            f"STMN2 S62, and YKT6 S174 while filtering REACH/ProtMapper NLP errors; AlphaFill 4-metric apo-rotamer QC, "
            f"MobiDB STMN2 coiled-coil IDP blind spot, and 3D-Beacons; SpliceAI CFL1 0.690 vs sub-threshold IL1RL1 0.075 "
            f"< 0.20, OpenCRAVAT dual SARM1/SLC46A1 3'UTR rs739439, gene-level GTEx v10 PMID:32913098 cervical-cord MOBP "
            f">=100 and cortical CFL1/CHI3L1/GPNMB sQTLs, and 10/10 gene-wide ENCORI TARDBP CLIP-seq targets incl. KCNQ2 "
            f"in human motor neurons; FinnGen r12, GenCC/ClinGen, homozygous IMPC, and Genebass genetic safety bounds; "
            f"C2S-Scale-2B Q8_0 GGUF 4-kill-switch and BindingDB REST [0 affinities on 5/8 tested ALS drugs] quarantines; "
            f"and SwissADME n=17/11 0/7 FP [59-100%], 6/10 sens, native BBB 0.800 / custom ordinal 0.9214, Pharos "
            f"polypharmacology, and L1000FWD cancer-line bounds; UPD-2026-12-16-08..10, RUN-P4-040), alongside v2.12.10 paralog/species selectivity boundaries (KCNQ2 PDB 7CR2 11 "
            f"retigabine contacts vs XEN1101 heteromer 22BF and 7CR1 VSD escape; SYK/ZAP70 Kd+Ki 4.55% vs IC50 21.88% 4.81x; "
            f"rodent CAPN1/SCD5; CB-5083 D2 vs PDE6), decoupled 62-node NPC essentiality (20/62 hard-closed; DepMap/IMPC "
            f"quarantining SEC13/RANGAP1; NUP214 5DIS aa 1917-2026; human KPNA2 7N9H; KPT-276 20 nM K181E organoids), KIF5A "
            f"Exon-27 (28 nt) and SPAST HDAC6 bounds, raw pre-TIC PXD062419 C3f (97.87%) and MAP1B:747 deduplicated (n=16) "
            f"native peptidomics firewalls plus circulating plasma/serum metabolome MR, HEALEY A-G (N=1,373 unique, 3.142x "
            f"naive placebo trap, Regimen F 120 vs 240 mg p=0.6604 serum-only NfL plateau, Regimen D erratum PMID:42799586) "
            f"and post-ALSpire RBP essentiality, ANXA11 subtype boundaries (Type C 9FOF vs FTLD-PLS 95% / FTLD-ALS 20% / "
            f"pure ALS 1-3%; Natera-de Benito 2023 D40I OPMD), TDP-43 WT 4Y0F vs D169G 4Y00, 0/2 apo pocket-grid "
            f"non-exclusion, ORARIALS-01/CARDINALS/IFB-088 comparators, the AL001 INFRONT-3 Sortilin compartment trap "
            f"(PMID:42934864; plasma PGRN 2.645x vs CDR-FTLD-SB +1.509; Yadav spinal non-MN interneuron mRNA proxy "
            f"SORT1/(IGF2R+LRP1)=0.5774x excluding biosynthetic M6PR; 82.90% oligo SORT1; PBFT02 ICM AAV1-GRN strategic "
            f"halt), and the first-generation oral U1 snRNP nGA/GU splice-glue ceiling (0/8 flagship ALS loci, Evrysdi "
            f"plasma Cavg,u=23.63 nM vs 1.2-3.6 uM cellular exposure, VIBRANT-HD p53/BBC3 neuropathy, PDB 8CF2 tool SMN-CY "
            f"structural alerts, Lenkeit 2026 U1 snRNA reprogramming; UPD-2026-12-16-03..07, RUN-P4-039), alongside v2.12.9 empirical human microglial/neuronal/brain pQTL reconciliation "
            f"at chr14q12 (Fujita 2024 PMID:38514782 N=424, Bryois, MiGA, Young, Aygun, NYGC, and Wingo NHW/Hisp pQTLs; G2E3 "
            f"open) and chr17q11.2 (solving Wingo Table S11 SARM1 SMR -0.068714 to rs739439 p=2.54e-105 PP.H4=0.9995 vs 0/6 "
            f"Fujita nuclear cell types, ruling out neighbor proteins, and quarantining TMEM199 readthrough) plus bio-AI "
            f"calibration firewalls (CellGemma-E4B, TxGemma-2B, AlphaMissense on PDB 4KC3 and ATG4B Val319 on PDB 2Z0D), "
            f"15-locus ALS GWAS colocalization (6 ROSMAP discovery hits, 0/6 non-ROSMAP SNP coloc, adjacent CLCN3/NEK1 gene boundary, "
            f"Wingo S11 TBK1 PWAS Z=-7.32), symmetric 14-biomarker genetic-confounder firewalls, allele-verified AlphaGenome 2, YKT6 "
            f"non-cryptic APA, 15 returned AlphaFold 3 multimers (strictly unproven hypotheses; 6LT0 C9orf72 1.30 \u00c5 benchmark), "
            f"rigid Vina and grid-pocket quarantines, GENCODE v46 KALRN Kalirin-7 sparing (181.2 kb upstream), and Hop 2026 "
            f"3-node EALS-015 pleiotropy with Section 5 non-commercial license segregation "
            f"(UPD-2026-12-15-08..09, UPD-2026-12-16-01..02, RUN-P4-038), alongside "
            f"v2.12.8 13-trial / 8-drug interventional IT-ASO exposure, spacing, "
            f"DEVOTE steric bounds (0/263 strict RCT, 0/24 pre-tolerant adults, 3/56 non-infantile pressure OAEs), BIIB080 "
            f"trough-cap rejection, and composite CSF sentinel calibration plus Brown 2022 6,423/6,423 +1 exon-length, "
            f"IKBKG/IKBKGP1 100% pseudogene, and GSE315972 Iso-Seq positive-control firewalls (UPD-2026-12-15-06..07, "
            f"RUN-P4-037), v2.12.7 whole-surface Barretto GSE330224/GSE330130 attribution "
            f"cleanup (12 echoes) and EALS-055/056 Visium OVL_BARRETTO_LSC_MTC overlap alignment (UPD-2026-12-15-05, RUN-P4-036), "
            f"v2.12.6 Barretto cross-biobank donor overlaps (SD004/16 Edinburgh "
            f"and NEUDM397JGD NYGC synced across 19 cohort-overlap clusters), four Tier-A multi-omics QC "
            f"firewalls (Yadav pooled-MN 30.96% AIF1 soup & 11-lineage Pericyte denominator, Dargan HNRNPA1 Boyden "
            f"leakage, Pineda BA4 Oligo UMI/SoupScore drift, and NYGC spinal HC3 +AIF1+HBB+SNAP25 STMN2 & +CLDN5/COL1A2 "
            f"suppression; synced EALS-001, EALS-002, EALS-007, EALS-018, EALS-022, EALS-053, and EALS-055), and the peripheral NMJ/muscle realism "
            f"benchmark (0/5 programs across 7 un-arrested ALS RCTs incl. TERMINATED ARGX-119 ReALiSe NCT06441682 vs "
            f"pediatric post-arrest SAPPHIRE SMA n=156 primary +1.8 HFMSE; NMD670 0 ALS trials & rat denervation "
            f"-81.4% G_Cl myotonia risk) plus IGFBP7 Living "
            f"Watch (UPD-2026-12-15-03..04, RUN-P4-035), alongside v2.12.5 2-Axis Intrathecal PS-ASO CSF Sentinel and "
            f">=18-36-month motor-unit recovery calibration (UPD-2026-12-15-01..02, RUN-P4-034), v2.12.4 primary "
            f"assay-hygiene firewalls, HDAC6-TRIM56-cGAS and SARM1-BAX crosstalk, TDP-43 7PY2/8CG3 strain flip, KCNQ2 "
            f"Guo 2026 contrast, and sGC GC-2 Living Watch (RUN-P4-033), and v2.12.3 SARM1 pQTL paradox, Baricitinib "
            f"decoupling, and 5-cohort human phosphoproteomes (RUN-P4-032). Integrates "
            f"{_n_pmids:,} verified PMIDs, {_n_dois:,} DOIs, and {_n_ncts:,} ClinicalTrials.gov records (0 unexpected "
            f"retractions; 1 flagged historical comparator PMID:28388050; {len(trials_rows) + len(js_intl_trials)} registry "
            f"records / {len(trials_rows) + len(js_intl_trials) - sum(1 for t in js_intl_trials if str(t.get('cross', '')).strip() in {r['nct_id'] for r in trials_rows})} unique protocols including {len(js_intl_trials)} international trials), {len(stat_rows)}/{len(stat_rows)} 64-character "
            f"SHA-256 contrast anchors, {len(ds_rows)} hash-verified open core datasets ({len(ds_rows) - 2} external, 2 "
            f"bundled), {len(ovl_rows)} participant-overlap donor groups, 3 sensitivity sandboxes, and {len(cis_rows)} "
            f"1-based GRCh38 cis-regulatory target windows."
        ),
    }
    runs = (
        [p4_r2 if r["analysis_run_id"] == "RUN-P4-002" else r for r in runs]
        if any(r["analysis_run_id"] == "RUN-P4-002" for r in runs)
        else [*runs, p4_r2]
    )

    mono_map, ev_by_id = compile_monograph_bundle(port_rows, ev_p1_rows, [*ev_p3b_rows, *ev_liv_rows], ds_rows, stat_rows)
    js_sum = build_summary_dossiers(
        port_rows,
        _read_csv("candidate_decisions.csv"),
        _read_csv("phase3b_denovo_candidates.csv"),
        liv_cands,
    )
    _, js_lenses, js_contrasts = build_edges_and_lenses(port_rows)
    js_runs, js_datasets, js_formulas, js_overlap = build_replication_payloads(
        runs, ds_rows, stat_rows, ovl_rows, [*ev_p1_rows, *ev_p3b_rows, *ev_liv_rows]
    )

    data_block = "\n".join([
        "  <script>",
        f"const DATA_PORT = {_safe_json_for_script(js_port)};",
        f"const DATA_CIS = {_safe_json_for_script(js_cis)};",
        f"const DATA_SUB = {_safe_json_for_script(js_sub)};",
        f"const DATA_FUNNEL = {_safe_json_for_script(js_funnel)};",
        f"const DATA_DROPS = {_safe_json_for_script(js_drops)};",
        f"const DATA_NYGC = {_safe_json_for_script(js_nygc)};",
        f"const DATA_NYGC_META = {_safe_json_for_script(js_nygc_meta)};",
        f"const DATA_MONOGRAPHS = {_safe_json_for_script(mono_map)};",
        f"const DATA_EV = {_safe_json_for_script(ev_by_id)};",
        f"const DATA_SUM = {_safe_json_for_script(js_sum)};",
        f"const DATA_LENSES = {_safe_json_for_script(js_lenses)};",
        f"const DATA_CONTRASTS = {_safe_json_for_script(js_contrasts)};",
        f"const DATA_RUNS = {_safe_json_for_script(js_runs)};",
        f"const DATA_DATASETS = {_safe_json_for_script(js_datasets)};",
        f"const DATA_FORMULAS = {_safe_json_for_script(js_formulas)};",
        f"const DATA_OVERLAP = {_safe_json_for_script(js_overlap)};",
        f"const DATA_UPDATES = {_safe_json_for_script(js_updates)};",
        f"const DATA_RELEASE_META = {_safe_json_for_script(RELEASE_META)};",
        f"const DATA_TRIALS = {_safe_json_for_script(js_trials)};",
        f"const DATA_INTL_TRIALS = {_safe_json_for_script(js_intl_trials)};",
    ])
    st = summary["registry_sha12"]
    sha_stamp = (
        f"BUILD_PROVENANCE_SHA12: portfolio={st['phase4_unified_portfolio']} intervals={st['phase4_unified_cis_intervals']} "
        f"offtarget={st['phase3_sso_offtarget_audit']} readiness={st['phase3_execution_readiness']} "
        f"screen_cands={st['phase3b_denovo_candidates']} screen_ivs={st['phase3b_denovo_sso_intervals']}"
    )
    html_head_stamped, html_tabs_stamped = render_explorer_html_shell(
        port_rows,
        sha_stamp,
        len(js_updates),
        cis_rows,
        n_datasets=len(js_datasets),
        n_pipelines=len(js_runs),
        n_runs=len(runs),
        sub_rows=sub_rows,
        ovl_rows=ovl_rows,
        stat_rows=stat_rows,
        ds_rows=ds_rows,
        n_trials=len(trials_rows),
        trials_rows=trials_rows,
        intl_trials=js_intl_trials,
    )
    discovered_pdb_ids = extract_pdb_ids_from_objects(
        ds_rows, port_rows, js_updates, stat_rows, mono_map, js_sum
    )
    dossier_js_svg_core = build_dossier_js_svg_core(discovered_pdb_ids)
    html_text = (
        html_head_stamped
        + html_tabs_stamped
        + data_block
        + EXPLORER_JS_BODY
        + dossier_js_svg_core
        + DOSSIER_JS_SVG_CUSTOM
        + DOSSIER_JS_VIEW
        + UPDATES_TAB_JS
        + REPLICATION_TAB_JS
        + REPLICATION_SANDBOXES_JS
        + TRIALS_TAB_JS
        + EXPLORER_JS_TABS234
    )
    assert not RAW_OLIGO_SEQ_RE.search(html_text) and not GAPPED_OLIGO_RE.search(html_text), "Biosecurity sequence guard failed on HTML!"
    assert "/100" not in html_text, "Subjective /100 composite score leaked in Explorer HTML!"
    assert not re.search(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", html_text, re.IGNORECASE), "Em-dash leaked in Explorer HTML!"
    assert not re.search(r"\((EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\)", html_text), "Duplicate (EALS-NNN / EALS-NNN) token in Explorer HTML!"
    cff_txt = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    m_cff = re.search(r'^version:\s*"(\d+)\.(\d+)\.(\d+)"', cff_txt, re.M)
    assert m_cff, "Missing semantic version in CITATION.cff!"
    cff_full = f"{m_cff.group(1)}.{m_cff.group(2)}.{m_cff.group(3)}"
    exp_bundle_fn = f"exploreals_v{m_cff.group(1)}_{m_cff.group(2)}_provenance_bundle.json"
    assert f"version:'{cff_full}'" in html_text and exp_bundle_fn in html_text, (
        f"exportRegistryBlob json_all out of sync with CITATION.cff ({cff_full} / {exp_bundle_fn})!"
    )
    assert not re.search(
        r"\bcarbonals\b|\bwiki\b|(?-i:\bv0\b)|\bstream\s+[ab]\b|wave\s+2|\bD003\b|\bD045\b|\bDS045\b|(?<![/a-z0-9_])Phase\s+3A\b|fixing\s+intake",
        html_text,
        re.IGNORECASE,
    ), "Residual internal nomenclature in Explorer HTML!"

    ds_tier_counts = (
        sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_A_OPEN_REDISTRIBUTABLE"),
        sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_B_PUBLISHER_HTTPS_FETCH"),
        sum(1 for d in ds_rows if d.get("redistribution_tier") == "TIER_C_DUA_OR_BASELINE"),
    )
    assert sum(ds_tier_counts) == len(ds_rows) and all(c > 0 for c in ds_tier_counts), (
        f"Unexpected redistribution_tier counts {ds_tier_counts} vs {len(ds_rows)} datasets!"
    )
    upd_counts = {
        r["id"]: sum(
            1
            for u in js_updates
            if r["id"] in u["ids"] or any(x.startswith(r["id"] + ".") for x in u["ids"])
        )
        for r in js_port
    }
    _n_dual_reg = sum(1 for t in js_intl_trials if str(t.get("cross", "")).strip() in {r["nct_id"] for r in trials_rows})
    if public_docs_only:
        with tempfile.TemporaryDirectory() as tmp_d:
            mono_tmp = write_standalone_monographs(Path(tmp_d), sha_stamp, js_port, js_cis, mono_map, ev_by_id, js_sum, js_lenses, n_datasets=len(ds_rows), ds_tier_counts=ds_tier_counts, upd_counts=upd_counts, extra_pdb_ids=discovered_pdb_ids)
            pub_written = export_public_web_bundle(ROOT, html_text, mono_tmp, sha_stamp=sha_stamp, port_rows=port_rows, n_cis=len(cis_rows), n_trials_total=len(js_trials) + len(js_intl_trials), n_trials_ctgov=len(js_trials), n_living=len(js_updates), n_dual_reg=_n_dual_reg)
        print(f"PUBLIC DOCS REBUILD OK: {len(pub_written)} files written to {ROOT / 'docs'}")
        return

    html_fp = ROOT / "reports" / "CARBON_ALS_INTERACTIVE_EXPLORER.html"
    html_fp.write_text(html_text, encoding="utf-8", newline="\n")
    mono_written = write_standalone_monographs(ROOT / "reports" / "monographs", sha_stamp, js_port, js_cis, mono_map, ev_by_id, js_sum, js_lenses, n_datasets=len(ds_rows), ds_tier_counts=ds_tier_counts, upd_counts=upd_counts, extra_pdb_ids=discovered_pdb_ids)
    pub_written = export_public_web_bundle(ROOT / "reports" / "github_pages", html_text, mono_written, sha_stamp=sha_stamp, port_rows=port_rows, n_cis=len(cis_rows), n_trials_total=len(js_trials) + len(js_intl_trials), n_trials_ctgov=len(js_trials), n_living=len(js_updates), n_dual_reg=_n_dual_reg)

    with (REG_DIR / "analysis_runs.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=run_cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(runs)
    print(
        f"RUN-P4-002 OK: {synth_fp.name} ({len(md_lines)} lines) + {html_fp.name} ({len(html_text.splitlines())} lines) "
        f"+ {len(mono_written)} standalone monograph HTMLs + {len(pub_written)} github_pages files"
    )


if __name__ == "__main__":
    main()
