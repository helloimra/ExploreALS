"""Hardened Phase 4 cross-phase portfolio, cis-interval, cross-surface numeric-drift, dossier-sync, prose/hurdle, manifest, & biosecurity validators."""
from __future__ import annotations

import ast
import csv
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from carbon_als.accessions import accession_to_legacy, legacy_to_accession, translate_legacy_tokens_in_prose
from phase3_gates import ALLOWED_OFFTARGET_STATUS, ALLOWED_TRL, MODEL_PRIOR_RE, RAW_OLIGO_SEQ_RE, _reject_nan_const, _sha12, _sha12_variants
from phase3b_gates import ALLOWED_P3B_BASIS, ALLOWED_P3B_DEC, ALLOWED_P3B_EPI, ALLOWED_P3B_GATE, ALLOWED_P3B_TIER, BENCHMARK_EPI_P3B, FALSIFIED_P3B, GAPPED_OLIGO_RE

EXPLORE_LEAK_RE = re.compile(r"explore\s*->|\bcarbonals\b|0/4\s+explore", re.IGNORECASE)
CAPITAL_DOLLAR_LEAK_RE = re.compile(
    r"(\$\s*\d|\bUSD\b|\bcapital\w*|\bdollar\w*|do[\s_-]*not[\s_-]*fund|\bfund(?:ing|ed)\b|"
    r"\bcheap\w*|\bexpensive\w*|\bbudget\w*|\bevoi\b|cost_horizon|MODERATE_COST)",
    re.IGNORECASE,
)

EXP_ACC_COLS = (
    "accession_id,legacy_id,entity_kind,parent_accession_id,origin_phase,primary_symbol_or_inn,search_aliases"
).split(",")

EXP_PORT_COLS = (
    "unified_rank,accession_id,portfolio_id,origin_phase,origin_subcohort,track,gene_or_drug,candidate_type,primary_modality_specific,"
    "epistemic_state,decision,scientific_actionability_tier,clinical_readiness_trl,next_gate_experimental_class,"
    "primary_evidence_basis,model_prior_dependency,unsolved_hurdle_count,unsolved_hurdles_structured,"
    "lead_cis_interval_id,lead_offtarget_safety_status,key_quantitative_anchor,discriminating_next_test,"
    "source_registry_ref,analysis_run_id"
).split(",")

CIS_BIO_COLS = (
    "gc_pct,tm_phys_pops_c,dg37_kcal,cpg_dinucs,max_self_stem_bp,ese_motifs,"
    "mean_avi_phred,max_avi_phred,boundary_dist_bp,composite_score"
).split(",")

CIS_OT_COLS = (
    "spliced_0mm_genes,spliced_1mm_genes,spliced_2mm_pc_genes,spliced_wobble_only_pc_genes,"
    "premRNA_0mm_sense_genes,premRNA_1mm_sense_genes,premRNA_1mm_splice50bp_genes,premRNA_wobble_only_splice50bp_pc_genes,"
    "premRNA_2mm_splice25bp_pc_genes,bulge_1nt_steric_pc_genes,sub18_core_steric_pc_genes,"
    "flagged_constrained_neuronal_hits,offtarget_safety_status"
).split(",")

EXP_CIS_COLS = [
    "unified_interval_order", "origin_phase", "accession_id", "subnode_accession_id",
    "portfolio_id", "subnode_or_cand_id", "gene_symbol", "program_role", "rank_within_gene",
    "is_promoted_lead", "interval_id", "chrom", "grch38_start", "grch38_end", "strand", "length_bp", "cis_mechanism_or_mode",
    *CIS_BIO_COLS, *CIS_OT_COLS, "source_offtarget_run_id", "analysis_run_id",
]
SITE_WORK_PATH_RE = re.compile(r"work/[A-Za-z0-9_/-]+\.(?:py|json|csv)")
SITE_EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
SITE_BAD_PDB_RE = re.compile(r"\bPDB\s+[A-Z]{4}\b")
STALE_RANK_DENOM_RE = re.compile(r"#\d+/(?:52|53|55|56|57|58|59|60|61)\b")
BARE_MAJIQ_FDR_RE = re.compile(r"deltaPSI=[^;)]{0,80}(?<!MAJIQ ')\bFDR=")
SITE_LEGACY_ID_OR_ALIAS_RE = re.compile(
    r"((?<![A-Za-z0-9])(?:C0(?:0[1-9]|1\d|2[0-4])(?:-?N[1-6])?|S0[1-9]|DN-?(?:0[1-9]|1\d)|L(?:0[1-9]|[1-9]\d))(?![A-Za-z0-9])|"
    r"EALS-\d{3}(?:\.\d)?\.\.|\bLegacy\s+ID\b|\bLegacy:\s|\bAlias:\s|\baliases\b|"
    r"FLAGSHIP-(?:C0|S0|DN)|reproduce_(?:C0|S0|DN))",
    re.IGNORECASE,
)
SITE_INTERNAL_JARGON_RE = re.compile(
    r"(Single-Entity\s+De\s+Novo|De\s+Novo\s+1-Plex|De\s+Novo\s+Cryptic|De\s+Novo\s+Chemical|"
    r"\bde\s+novo\b(?!\s+(?:mutation|mutations|variant|variants|germline|chemical|biologic|sphingolipid|ceramide|guanosine|purine|pyrimidine|nucleotide|synthesis|biosynthesis|lipogenesis|methylation|assembly|design|splice|splice-site|cryptic))|"
    r"\bTrack\s+[AB]\b|src/carbon_als|verify_carbon_als|CARBON_ALS_|CAR-RUN-|"
    r"Primary\s+Registry\s+Audit|Frozen\s+Baseline|Upstream\s+Baseline|baseline\s+annotation|"
    r"Round\s+2\s+hardening|21\s*CFR\s*300\.50|21\s*CFR\s*312\.23|21CFR300|"
    r"(?<!Open\s)(?<!Patent\s)(?<!['\"_/])\bWhitespace\b(?![-:'\"_]|\s+(?:Sort|filter|band|bands|rank|order)|</th>)|white-space\s+discovery|Crowded\s+1-Plex|Screen\s+Survivors|PREVIOUSLY\s+STATED|"
    r"\[MODEL_PRIOR\]|,\s*MODEL_PRIOR\]|\[MEASURED\]|\[PRIOR\]|\[Survivor\]|T3\+Proto|"
    r"Forest\s+&amp;\s+SVG|5Rs\s+Essay|Excluded\s+4th\s+Axis|SHA-64|"
    r"REGISTRY_CONCORDANCE_SHA12|\(33\s*\+\s*19\)|0\s+chemically\s+modified\s+synthesis-ready|"
    r"Brettschneider\s+Stage\s+II|\bkill[- ]gates?\b|\bWave\s+(?:[A-D]|[1-9])\b|wave_[a-d]_|modeled\s+modeled|(?<!\[);\s*,(?!\])|"
    r"Dropped\s+PK\s+or\s+Safety\s+Infeasible\s+Regimen|GOVERNANCE\s+GUARDRAIL|scientific\s+taste)",
    re.IGNORECASE,
)
RAW_PROSE_TOKEN_RE = re.compile(
    r"(?:\b(?:TIER_[1-4]_[A-Z_]+|KEEP_CORE|KEEP_EXPLORATORY_UNPROVEN|UNPROVEN_UNTESTED|PASS_CLEAN_GE2MM|"
    r"MODEL_PRIOR|NOT_IN_TABLE|OG000|ACTIVE_NOT_RECRUITING|NOT_YET_RECRUITING|"
    r"annot_status|TRL\s+[1-6]|6i_TDP43|6d_MN|M2[ab]|Code-6|"
    r"UNPROVEN_PANEL_ABSENT|CTL_vs_NON|[A-Za-z0-9_-]+_dom_sf)\b|"
    r"\bh_\d+=|\[v\d+\.\d+\s+erratum:)"
)
SELF_DUP_ACC_RE = re.compile(r"\b(EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\b")
UNEXPANDED_DS_TOKEN_RE = re.compile(r"\bDS\d{3}\b")
UNIT_REGEX_CORRUPTION_RE = re.compile(r"(?:Å³|°C|\\u00c5\\u00b3|\\u00b0C)[A-Za-z0-9]")
CIT_ID_RE = re.compile(r"PMID:\d{6,9}|NCT\d{8}")
CIT_ID_WITH_DOI_RE = re.compile(r"PMID:\d{6,9}|NCT\d{8}|DOI:10\.\d{4,9}/[^\s,;)\]`\"']+")
_ENGLISH_SHORT_HURDLE_WORDS = frozenset({
    "VS", "OF", "IN", "TO", "OR", "BY", "ON", "AT", "AS", "NO", "AN", "IS", "BE", "UP", "DO", "GO", "IF", "SO", "DE",
    "ALL", "AND", "ANY", "ARE", "ART", "BUT", "CAN", "DAY", "END", "FOR", "GAP", "HAS", "KEY", "LOW", "MAX", "MAY",
    "MIN", "NET", "NEW", "NON", "NOT", "OFF", "OLD", "ONE", "OUT", "OWN", "PAN", "PER", "PRE", "REF", "RUN", "SET",
    "SUB", "THE", "TOX", "TWO", "USE", "VIA", "WAY", "YES", "YET",
})
_HURDLE_KNOWN_UNMAPPED_RE = re.compile(
    r"^(?:OFFTARGETS?|LC3YLATION|CBOUTON|POLYA|GOLGI|SNARE|EDINBURGH|MUNE|CMAP|DRG|ARM|TDP|RNP|RNA|TE)$"
)
_HURDLE_DUP_SCAR_RE = re.compile(r"(?<=-)(\d{2,})\1\b|\b([A-Z]{2,}\d*)\2\b")
_HURDLE_BAD_LIT_RE = re.compile(r"\b(?:undefined|NaN)\b|\[object Object\]")
_HURDLE_PRE_PASS = (
    ("SPONSOR_OWNED_ICH_M3R2_SINGLE_ENTITY_GLP_TOX_AND_NHP_CERVICAL_BA4_BIODISTRIBUTION_INDEPENDENT_SINGLE_ENTITY_TOX", "Single-agent_ICH_M3R2_GLP_IT_toxicology_and_NHP_cervical_BA4_biodistribution"),
    ("PROVISIONAL_POSSIBLE_OPPOSITE_SIGN", "Opposite-direction"),
    ("OPPOSITE_SIGN", "opposite-direction"),
    ("SPONSOR_OWNED_", "Single-agent_"),
    ("FACTORIAL_CONTRIBUTION", "factorial contribution"),
    ("ICH_M3R2", "ICH M3(R2)"),
    ("INDEPENDENT_SINGLE_ENTITY_TOX", "standalone single-agent tox qualification"),
    ("6_TO_9MG", "6–9 mg"), ("2_4MG", "2–4 mg"), ("LE_3MG_STRAND", "<=3 mg/strand"), ("LE_3MG", "<=3 mg"), ("EXON1_6", "Exon 1-6"), ("LE_5_5PCT", "<=5.5%"), ("24_TO_48MG", "24–48 mg"),
    ("PH2_3", "Ph2/3"), ("PH1A_1B", "Ph1a/1b"), ("6VS6", "6 vs 6"), ("5VS4", "5 vs 4"), ("1VS2", "1 vs 2"),
    ("FE_O_FE", "[Fe-O-Fe]"), ("TPN101_TP", "TPN-101-TP"), ("FAIR_ALS_II", "FAIR-ALS II"), ("FAIRPARK_II", "FAIRPARK-II"),
    ("PMID_37317638", "PMID:37317638"), ("KP_UU", "KPUU"), ("GT99_9PCT", ">99.9%"), ("LT0_1PCT", "<0.1%"),
    ("PLUS0048", "+0.048"), ("8_7PCT", "8.7%"), ("LE_3700", "<=3,700"), ("PLI_0_996", "pLI=0.996"),
    ("CHRONOS_MINUS1_54", "Chronos=-1.54"), ("CHRONOS_MINUS1_26", "Chronos=-1.26"),
    ("NON_ORTHOSTERIC", "non-orthosteric"), ("NON_C9", "non-C9"), ("BASELINE_34PCT", "baseline_(34%)"), ("COUNTER_SCREEN", "counter-screen"), ("PRE_PH3", "Pre-Ph3"), ("POST_QRL201", "Post-QRL-201"),
    ("ALS_GLIA", "ALS-Glia"), ("AA324_328", "aa 324-328 SKECF"), ("Q48_TO_Q72H", "q48h-q72h"),
    ("NAMPT_NMNAT2", "NAMPT->NMNAT2"), ("NMN_NAD", "NMN/NAD+"), ("NMD_BLOCKED", "NMD-blocked"),
    ("NEURON_RESTRICTED", "Neuron-restricted"), ("IFNAR_INDEPENDENT", "IFNAR-independent"), ("EALS019_EALS053", "EALS-019 / EALS-053"),
    ("CHR4P16_3", "chr4p16.3"), ("SUB_GWS", "sub-GWS"), ("GAK_IDUA", "GAK/IDUA"), ("POSTMORTEM_UNCONFIRMED", "Postmortem-unconfirmed"), ("KPLUS_VS_HPLUS", "K+-vs-H+"), ("H_LEAK", "H+-leak"),
)
_HURDLE_KEEP_PREFIX_RE = re.compile(
    r"^(?:#|<=|>=|<|>|\(|-0\.|[0-9]|EALS-|pLI=|Chronos=|factorial|ICH|independent|Pre-|Post-|ALS-|non-|counter-|aa |Exon |\[Fe|NAMPT->|NMN/|NMD-|Neuron-|IFNAR-|Ph2/|Ph1a/|TPN-|FAIR|PMID:|chr4p16|sub-GWS|GAK/|Postmortem-|K\+-vs-H\+|H\+-leak)"
)
_HURDLE_KEEP_LEAD_RE = re.compile(
    r"^(?:iPSC|iMGL|iNeuron|sST2|sCD25|pNfH|pSTAT|pLI=|pSer3|p\.[A-Z]|cADPR|cGAS|mRNA|snRNA|tSTMN2|q48h|n>=|ssAAV|scAAV|rs[0-9]+|chr[0-9XY]+)"
)
_NODE_FORMAT_HURDLE_JS = r"""
const fs = require("fs");
const vm = require("vm");
const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const sb = { RegExp, String, Array, Object, Boolean };
vm.createContext(sb);
vm.runInContext(spec.tok_js + "\n" + spec.fn_js + "\nthis.__fmt = formatHurdle;", sb);
const out = spec.items.map(([aid, code]) => [aid, code, String(sb.__fmt(code))]);
process.stdout.write(JSON.stringify(out));
"""

_NODE_FORMAT_MOD_AND_NEXT_JS = r"""
const fs = require("fs");
const vm = require("vm");
const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const sb = {
  RegExp, String, Array, Object, Boolean,
  esc: (s) => String(s ?? ""),
  formatBulletBody: (s) => String(s ?? ""),
};
vm.createContext(sb);
vm.runInContext(
  spec.enum_js + "\n" + spec.mod_js + "\n" + spec.split_js + "\n" + spec.next_js +
  "\nthis.__fmtMod = formatModality;\nthis.__fmtNext = formatNextTest;",
  sb
);
const mods = spec.mods.map(([aid, raw]) => [aid, raw, String(sb.__fmtMod(raw))]);
const nxts = spec.nxts.map(([aid, raw]) => [aid, raw, String(sb.__fmtNext(raw, {}))]);
process.stdout.write(JSON.stringify({ mods, nxts }));
"""

_MODALITY_LEAK_RE = re.compile(
    r"\b(?:Kplus|2OMOE|Pre\s+Polarity\s+Gate|Pre\s+Safety\s+Clearance|\d+bp|undefined|NaN)\b|\[object Object\]|_"
)
_TIER4_EDGE_S1_BLOCKER_RE = re.compile(
    r"\b(?:park\w*|fail\w*|null|futil\w*|exclud\w*|drop\w*|sub-genome-wide|sub-fdr|flip\w*|revers\w*|"
    r"hazard|risk\w*|deficit\w*|unproven|unreported|unposted|vacuolat\w*|limit\w*|zero|missed|lack\w*|"
    r"bar\w*|gate\w*|deprioritiz\w*|unconfirmed|collaps\w*|withdraw\w*|withdrawn|terminat\w*|toxic\w*|"
    r"harm\w*|inconclusive|ceiling|confound\w*|flat|mixed|0/\d+|no\s+posted|no\s+placebo|only\s+0\.\d+%?|"
    r"fatal|lethal|untenable|impermeab\w*|insufficient|cannot|ineffective|worsen\w*|adverse|thrombo\w*|"
    r"dropout|sedat\w*|artifact\w*|caution|below|gap|shortfall|poor|underpower\w*|reactive\s+(?:astro)?gliosis|rather\s+than)\b",
    re.I,
)
_ACTIVE_TIER4_STALE_T3_RE = re.compile(
    r"\b(?:is\s+placed|is\s+held|placed|held|remains|sits)\s+in\s+Tier\s*3\b",
    re.I,
)


def _first_top_sentence(txt: str) -> str:
    """Return Sentence 1 matching Explorer firstGateSummary() top-level period splitting."""
    s = str(txt or "").strip()
    if not s:
        return ""
    depth = 0
    for i in range(len(s) - 2):
        ch = s[i]
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth > 0:
            depth -= 1
        elif ch == "." and depth == 0 and s[i + 1] == " " and re.match(r"[A-Z0-9]", s[i + 2]):
            tail = s[max(0, i - 14) : i]
            if not re.search(r"\b(?:vs|al|Fig|Table|No|Dr|St|p|e\.g|i\.e|ca)$", tail):
                return s[: i + 1].strip()
    return s


_RETIRED_CLAUSE_RE = re.compile(
    r"\b(?:confound\w*|artifact\w*|competition|concern\w*|objection\w*)(?:\s*\([^)]*\))?\s+(?:is|was|are)\s+retired\b",
    re.I,
)


def _edge_s1_has_active_blocker(edge_text: str) -> bool:
    s1 = _first_top_sentence(edge_text)
    if not s1:
        return True
    s1_active = _RETIRED_CLAUSE_RE.sub("", s1)
    return bool(_TIER4_EDGE_S1_BLOCKER_RE.search(s1_active))


def _extract_inline_json(htxt: str, var_name: str):
    m = re.search(rf"^const {re.escape(var_name)} = ([\{{\[].*[\}}\]]);$", htxt, re.M)
    return json.loads(m.group(1)) if m else None


def check_rendered_prose_and_tier4_integrity(htxt: str, lbl: str) -> list[str]:
    """Fail loud on raw internal enums/sentinels in rendered prose, Tier 4 copy drift, control chars, or 0-row filter bug."""
    errs: list[str] = []
    if "\x08" in htxt:
        errs.append(f"{lbl} contains raw ASCII backspace (\\x08) — likely unescaped \\b inside a non-raw Python JS string")
    if "rows.length > 0 && !rows.some(r=>r.id===selectedId)" in htxt:
        errs.append(f"{lbl} regressed 0-row inspector out-of-filter banner guard (selHidden must not require rows.length > 0)")

    dsum = _extract_inline_json(htxt, "DATA_SUM") or {}
    dmono = _extract_inline_json(htxt, "DATA_MONOGRAPHS") or {}
    dcon = _extract_inline_json(htxt, "DATA_CONTRASTS") or []
    dsub = _extract_inline_json(htxt, "DATA_SUB") or []
    dupd = _extract_inline_json(htxt, "DATA_UPDATES") or []
    dport = _extract_inline_json(htxt, "DATA_PORT") or []

    def _scan_raw(surface: str, blob: str) -> None:
        hits = sorted(set(RAW_PROSE_TOKEN_RE.findall(blob)))
        if hits:
            errs.append(f"{lbl} {surface} leaks raw internal token(s): {hits}")
        m_sd = SELF_DUP_ACC_RE.search(blob)
        if m_sd:
            errs.append(f"{lbl} {surface} contains self-duplicated accession '{m_sd.group(0)}'")
        ds_hits = sorted(set(UNEXPANDED_DS_TOKEN_RE.findall(blob)))
        if ds_hits:
            errs.append(f"{lbl} {surface} leaks unexpanded internal dataset shorthand: {ds_hits}")
        unit_hits = sorted(set(UNIT_REGEX_CORRUPTION_RE.findall(blob)))
        if unit_hits:
            errs.append(f"{lbl} {surface} contains corrupted unit-symbol token(s) (e.g., A3SS->Å³SS): {unit_hits}")

    druns = _extract_inline_json(htxt, "DATA_RUNS") or []
    for r_ent in dport:
        u_phits = sorted(set(UNIT_REGEX_CORRUPTION_RE.findall(json.dumps(r_ent, ensure_ascii=False))))
        if u_phits:
            errs.append(f"{lbl} DATA_PORT[{r_ent.get('id')}] contains corrupted unit-symbol token(s): {u_phits}")
    for aid, entry in dsum.items():
        _scan_raw(f"DATA_SUM[{aid}]", json.dumps(entry))
    for aid, entry in dmono.items():
        clone = json.loads(json.dumps(entry))
        ev_m = clone.get("ev_matrix") or {}
        for item in (*ev_m.get("tracks", []), *ev_m.get("callouts", [])):
            item.pop("tag", None)
        _scan_raw(f"DATA_MONOGRAPHS[{aid}]", json.dumps(clone))
    for idx, entry in enumerate(dcon):
        _scan_raw(f"DATA_CONTRASTS[{idx}]", json.dumps(entry))
    for entry in dsub:
        _scan_raw(f"DATA_SUB[{entry.get('id')}]", " ".join(str(entry.get(k, "")) for k in ("vbody", "drug", "gnomad", "vlbl")))
    for u_idx, u_ent in enumerate(dupd):
        _scan_raw(f"DATA_UPDATES[{u_idx}]", json.dumps(u_ent))
    for r_idx, r_ent in enumerate(druns):
        m_rsd = SELF_DUP_ACC_RE.search(json.dumps(r_ent))
        if m_rsd:
            errs.append(f"{lbl} DATA_RUNS[{r_idx}] contains self-duplicated accession '{m_rsd.group(0)}'")

    for r in dport:
        if r.get("tier") == "TIER_4_PARKED_INSUFFICIENT_EVIDENCE":
            aid = r.get("id", "")
            if r.get("dec") != "KEEP_EXPLORATORY_UNPROVEN" or r.get("epi") != "UNPROVEN_UNTESTED":
                errs.append(f"{lbl} Tier 4 candidate {aid} violates Epistemic Asymmetry (dec={r.get('dec')}, epi={r.get('epi')})")
            s_ent = dsum.get(aid) or {}
            verdict = str(s_ent.get("verdict", ""))
            if not re.search(r"Tier\s*4", verdict, re.I):
                errs.append(f"{lbl} Tier 4 candidate {aid} DATA_SUM verdict missing 'Tier 4' orientation")
            if re.search(r"Tier\s*3", verdict, re.I):
                errs.append(f"{lbl} Tier 4 candidate {aid} DATA_SUM verdict contains stale 'Tier 3' text")
            if s_ent.get("edge_kind") != "TIER4_PARKED_WATCHLIST":
                errs.append(f"{lbl} Tier 4 candidate {aid} edge_kind='{s_ent.get('edge_kind')}' != 'TIER4_PARKED_WATCHLIST'")
            s1_edge = _first_top_sentence(str(s_ent.get("edge_text", "")))
            if s1_edge and not _edge_s1_has_active_blocker(s1_edge):
                errs.append(
                    f"TIER4_EDGE_S1_MISSING_BLOCKER[{lbl}@{aid}]: Tier 4 edge_text Sentence 1 has no parking/blocker signal: {s1_edge!r}"
                )
        elif r.get("dec") == "DROP":
            aid = r.get("id", "")
            s_ent = dsum.get(aid) or {}
            s1_edge = _first_top_sentence(str(s_ent.get("edge_text", "")))
            if s1_edge and not _edge_s1_has_active_blocker(s1_edge):
                errs.append(
                    f"DROP_EDGE_S1_MISSING_BLOCKER[{lbl}@{aid}]: Dropped edge_text Sentence 1 has no exclusion/failure signal: {s1_edge!r}"
                )
    return errs


def check_active_portfolio_tier_prose_parity(
    port_rows: list[dict[str, str]],
    lbl: str = "phase4_unified_portfolio.csv",
) -> list[str]:
    """Assert Tier-4 parked rows in active portfolio CSV do not retain stale 'placed in Tier 3' frozen-ledger openers."""
    errs: list[str] = []
    for r in port_rows:
        if r.get("scientific_actionability_tier") != "TIER_4_PARKED_INSUFFICIENT_EVIDENCE":
            continue
        aid = r.get("accession_id") or r.get("portfolio_id", "?")
        anc = str(r.get("key_quantitative_anchor", ""))
        m = _ACTIVE_TIER4_STALE_T3_RE.search(anc)
        if m:
            errs.append(
                f"ACTIVE_TIER4_STALE_TIER3_OPENER[{lbl}@{aid}]: Tier 4 anchor retains stale {m.group(0)!r} "
                f"(add key_quantitative_anchor_replacements in prospective override without editing frozen ledgers)"
            )
    return errs


def check_modality_and_next_test_js_rendering(
    htxt: str,
    lbl: str = "index.html",
) -> list[str]:
    """Execute compiled JS formatModality() and formatNextTest() via Node VM across all DATA_PORT rows."""
    errs: list[str] = []
    node_bin = shutil.which("node")
    if not node_bin:
        return errs
    dport = _extract_inline_json(htxt, "DATA_PORT")
    if not isinstance(dport, list) or not dport:
        return errs
    m_enum = re.search(r"const ENUM_LABELS = \{[\s\S]*?\n\};", htxt)
    m_mod = re.search(r"function formatModality\([\s\S]*?\n\}", htxt)
    m_split = re.search(r"function splitTopClauses\([\s\S]*?\n\}", htxt)
    m_next = re.search(r"function formatNextTest\([\s\S]*?\n\}", htxt)
    if not (m_mod and m_split and m_next):
        return [f"MOD_NEXT_JS_MISSING_FN[{lbl}]: missing formatModality/splitTopClauses/formatNextTest in compiled HTML"]
    mods_in = [(str(r.get("id", "?")), str(r.get("mod", ""))) for r in dport if r.get("mod")]
    nxts_in = [(str(r.get("id", "?")), str(r.get("nxt", ""))) for r in dport if r.get("nxt")]
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf, tempfile.NamedTemporaryFile(
        "w", suffix=".json", encoding="utf-8", delete=False
    ) as sf:
        tf.write(_NODE_FORMAT_MOD_AND_NEXT_JS)
        js_fp = Path(tf.name)
        sf.write(
            json.dumps({
                "enum_js": m_enum.group(0) if m_enum else "const ENUM_LABELS = {};",
                "mod_js": m_mod.group(0),
                "split_js": m_split.group(0),
                "next_js": m_next.group(0),
                "mods": [[a, m] for a, m in mods_in],
                "nxts": [[a, n] for a, n in nxts_in],
            })
        )
        spec_fp = Path(sf.name)
    try:
        proc = subprocess.run(
            [node_bin, str(js_fp), str(spec_fp)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        if proc.returncode != 0:
            return [f"NODE_FORMAT_MOD_NEXT_ERR[{lbl}]: {proc.stderr.strip()[:240]}"]
        res = json.loads(proc.stdout or "{}")
    finally:
        js_fp.unlink(missing_ok=True)
        spec_fp.unlink(missing_ok=True)

    for aid, _raw, rendered in res.get("mods", []):
        m_bad = _MODALITY_LEAK_RE.search(str(rendered))
        if m_bad:
            errs.append(f"MODALITY_FORMAT_LEAK[{lbl}@{aid}]: token {m_bad.group(0)!r} survived formatModality -> {rendered!r}")

    for aid, _raw, rendered in res.get("nxts", []):
        rs = str(rendered)
        if _HURDLE_BAD_LIT_RE.search(rs):
            errs.append(f"NEXT_TEST_JS_CORRUPTION[{lbl}@{aid}]: {rs[:140]!r}")
        for li_html in re.findall(r"<li\b[^>]*>([\s\S]*?)</li>", rs):
            txt = re.sub(r"<[^>]+>", " ", li_html)
            txt = re.sub(r"\s+", " ", txt).strip()
            txt_no_num = re.sub(r"^\(\d+\)\s*", "", txt).strip()
            if len(txt_no_num) < 6 or re.fullmatch(r"(?:OR|AND|or|and)\.?", txt_no_num):
                errs.append(
                    f"NEXT_TEST_ORPHAN_BULLET[{lbl}@{aid}]: degenerate/orphan <li> {txt!r} produced by formatNextTest"
                )
    return errs


def _extract_cits(text: str, *, include_dois: bool = False) -> set[str]:
    pat = CIT_ID_WITH_DOI_RE if include_dois else CIT_ID_RE
    return {m.rstrip(".,;") for m in pat.findall(str(text or ""))}


def _cit_present_in_blob(cit: str, blob: str) -> bool:
    if cit in blob:
        return True
    if cit.upper().startswith("DOI:"):
        bare = cit[4:]
        if bare in blob or bare.lower() in blob.lower():
            return True
    return False


def _ver_tag_tuple(tag: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", str(tag or ""))]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def check_portfolio_override_dossier_parity(
    htxt: str,
    latest_overrides: dict[str, dict],
    prior_overrides: dict[str, dict],
    src_anchors: dict[str, str],
    lbl: str,
    *,
    include_dois: bool = False,
    check_monographs: bool = False,
    monograph_htmls: dict[str, str] | None = None,
) -> list[str]:
    """Fail loud if any new PMID/NCT (and optionally DOI) added via portfolio overrides is missing from DATA_SUM or flagship monographs."""
    errs: list[str] = []
    dsum = _extract_inline_json(htxt, "DATA_SUM") or {}
    dmono = (_extract_inline_json(htxt, "DATA_MONOGRAPHS") or {}) if check_monographs else {}
    for raw_pid, ov in latest_overrides.items():
        if str(raw_pid).startswith("EALS-"):
            acc_id = str(raw_pid)
            legacy_pid = accession_to_legacy(acc_id)
        else:
            legacy_pid = str(raw_pid)
            acc_id = legacy_to_accession(legacy_pid)
        new_cits: set[str] = set()
        if "key_quantitative_anchor_replacements" in ov:
            for old_s, new_s in ov["key_quantitative_anchor_replacements"]:
                new_cits |= _extract_cits(str(new_s), include_dois=include_dois) - _extract_cits(str(old_s), include_dois=include_dois)
        if "key_quantitative_anchor" in ov:
            prior_txt = str(prior_overrides.get(legacy_pid, {}).get("key_quantitative_anchor") or src_anchors.get(legacy_pid, ""))
            new_cits |= _extract_cits(str(ov["key_quantitative_anchor"]), include_dois=include_dois) - _extract_cits(prior_txt, include_dois=include_dois)
        if "key_quantitative_anchor_append" in ov:
            new_cits |= _extract_cits(str(ov["key_quantitative_anchor_append"]), include_dois=include_dois)
        if not new_cits:
            continue
        sum_blob = json.dumps(dsum.get(acc_id, {}))
        missing = sorted(c for c in new_cits if not _cit_present_in_blob(c, sum_blob))
        if missing:
            errs.append(
                f"{lbl} DATA_SUM[{acc_id}] missing citation(s) newly introduced in portfolio override: {missing}"
            )
        if check_monographs and acc_id in dmono:
            mono_blob = json.dumps(dmono.get(acc_id, {}))
            m_miss = sorted(c for c in new_cits if not _cit_present_in_blob(c, mono_blob))
            if m_miss:
                errs.append(
                    f"{lbl} DATA_MONOGRAPHS[{acc_id}] missing citation(s) newly introduced in portfolio override: {m_miss}"
                )
        if check_monographs and monograph_htmls and acc_id in monograph_htmls:
            mh_txt = monograph_htmls[acc_id]
            mh_miss = sorted(c for c in new_cits if not _cit_present_in_blob(c, mh_txt))
            if mh_miss:
                errs.append(
                    f"{lbl} standalone monograph[{acc_id}] missing citation(s) newly introduced in portfolio override: {mh_miss}"
                )
    return errs


def check_override_affected_ids_parity(
    release_tag: str,
    overrides: dict[str, dict],
    upd_rows: list[dict[str, str]],
    lbl: str = "living_evidence_updates.csv",
) -> list[str]:
    """Fail loud if a release override map touches an accession absent from that release's UPD-* affected_ids."""
    rel_clean = str(release_tag).strip()
    rel_upds = [r for r in upd_rows if str(r.get("release_tag", "")).strip() == rel_clean]
    if not rel_upds or not overrides:
        return []
    aff_ids: set[str] = set()
    for r in rel_upds:
        for tok in str(r.get("affected_ids", "")).split(";"):
            t = tok.strip()
            if t:
                aff_ids.add(t)
    errs: list[str] = []
    for raw_k in sorted(overrides):
        acc_id = str(raw_k) if str(raw_k).startswith("EALS-") else legacy_to_accession(str(raw_k))
        if acc_id not in aff_ids:
            errs.append(
                f"OVERRIDE_AFFECTED_ID_MISMATCH[{release_tag}]: override key {raw_k!r} ({acc_id}) "
                f"is absent from {lbl} affected_ids for release_tag={rel_clean!r}"
            )
    return errs


def check_license_data_section_parity(
    pub_root: Path,
    *,
    monograph_htmls: dict[str, str] | None = None,
) -> list[str]:
    """Assert highest LICENSE-DATA.md section number N stays synchronized across README, CITATION.cff, Explorer, and monographs."""
    lic_fp = pub_root / "LICENSE-DATA.md"
    if not lic_fp.is_file():
        return []
    lic_txt = lic_fp.read_text(encoding="utf-8")
    sec_nums = [int(m) for m in re.findall(r"^##\s+(\d+)\.", lic_txt, re.M)]
    if not sec_nums:
        return []
    max_sec = max(sec_nums)
    if max_sec < 3:
        return []
    errs: list[str] = []
    range_re = re.compile(r"Sections\s+3(?:\s*(?:-|–|&ndash;)\s*)(\d+)", re.I)

    def _check_surface(name: str, txt: str, *, require_range: bool) -> None:
        for m in range_re.finditer(txt):
            hi = int(m.group(1))
            if hi < max_sec:
                errs.append(
                    f"LICENSE_SECTION_DRIFT[{name}]: stale '{m.group(0)}' (LICENSE-DATA.md defines up to Section {max_sec})"
                )
        has_max = bool(
            re.search(rf"Sections\s+3(?:\s*(?:-|–|&ndash;)\s*){max_sec}\b", txt, re.I)
            or re.search(rf"LICENSE-DATA\.md\s+Section\s+{max_sec}\b", txt, re.I)
        )
        if require_range and not has_max:
            errs.append(
                f"LICENSE_SECTION_MISSING[{name}]: missing reference to LICENSE-DATA.md Section {max_sec} / Sections 3-{max_sec}"
            )

    for fname in ("README.md", "CITATION.cff"):
        fp = pub_root / fname
        if fp.is_file():
            _check_surface(fname, fp.read_text(encoding="utf-8"), require_range=True)
    idx_fp = pub_root / "docs" / "index.html"
    if idx_fp.is_file():
        _check_surface("docs/index.html", idx_fp.read_text(encoding="utf-8"), require_range=True)
    if monograph_htmls is not None:
        m_items = sorted(monograph_htmls.items())
    else:
        mdir = pub_root / "docs" / "monographs"
        m_items = [(p.stem, p.read_text(encoding="utf-8")) for p in sorted(mdir.glob("*.html"))] if mdir.is_dir() else []
    for aid, mtxt in m_items:
        _check_surface(f"docs/monographs/{aid}.html", mtxt, require_range=True)
    return errs


def check_src_pyproject_dependency_parity(
    carbon_root: Path,
    src_override_dir: Path | None = None,
) -> list[str]:
    """Fail loud if any module under src/carbon_als/ has a top-level import absent from pyproject.toml dependencies."""
    import sys as _sys_dep
    import tomllib

    errs: list[str] = []
    pp = carbon_root / "pyproject.toml"
    if not pp.is_file():
        return errs
    cfg = tomllib.loads(pp.read_text(encoding="utf-8"))
    raw_deps = cfg.get("project", {}).get("dependencies", [])
    dist_to_mod = {
        "biopython": "Bio",
        "scikit-learn": "sklearn",
        "python-dateutil": "dateutil",
        "pyyaml": "yaml",
        "beautifulsoup4": "bs4",
        "pillow": "PIL",
    }
    allowed: set[str] = set(_sys_dep.stdlib_module_names) | {"carbon_als", "scripts", "__future__"}
    for spec in raw_deps:
        dist = re.split(r"[<>=!~;\[\s]", str(spec).strip(), maxsplit=1)[0].strip().lower()
        if dist:
            allowed.add(dist_to_mod.get(dist, dist.replace("-", "_")))

    def _is_type_checking_if(node: ast.If) -> bool:
        t = node.test
        return (isinstance(t, ast.Name) and t.id == "TYPE_CHECKING") or (
            isinstance(t, ast.Attribute) and t.attr == "TYPE_CHECKING"
        )

    def _collect_top_imports(stmts: list[ast.stmt]) -> list[str]:
        mods: list[str] = []
        for st in stmts:
            if isinstance(st, ast.Import):
                mods.extend(alias.name.split(".", 1)[0] for alias in st.names)
            elif isinstance(st, ast.ImportFrom):
                if st.level == 0 and st.module:
                    mods.append(st.module.split(".", 1)[0])
            elif isinstance(st, ast.If) and not _is_type_checking_if(st):
                mods.extend(_collect_top_imports(st.body))
                mods.extend(_collect_top_imports(st.orelse))
            elif isinstance(st, ast.Try):
                mods.extend(_collect_top_imports(st.body))
                for h in st.handlers:
                    mods.extend(_collect_top_imports(h.body))
                mods.extend(_collect_top_imports(st.orelse))
                mods.extend(_collect_top_imports(st.finalbody))
        return mods

    pkg_dir = src_override_dir if src_override_dir is not None else (carbon_root / "src" / "carbon_als")
    if not pkg_dir.is_dir():
        return errs
    for py_fp in sorted(pkg_dir.rglob("*.py")):
        tree = ast.parse(py_fp.read_text(encoding="utf-8"), filename=str(py_fp))
        bad = sorted({m for m in _collect_top_imports(tree.body) if m not in allowed})
        if bad:
            rel = py_fp.relative_to(carbon_root).as_posix() if py_fp.is_relative_to(carbon_root) else py_fp.name
            errs.append(
                f"UNDECLARED_TOP_LEVEL_IMPORT in {rel}: {bad} not in pyproject.toml [project].dependencies (use function-local lazy import)"
            )
    return errs


def check_exported_scripts_and_tests_import_hygiene(
    carbon_root: Path,
    files_override: list[Path] | None = None,
) -> list[str]:
    """Fail loud if exported scripts/ or tests/{unit,gates} import undeclared 3rd-party or local-only modules without a guard."""
    import sys as _sys_dep
    import tomllib

    errs: list[str] = []
    pp = carbon_root / "pyproject.toml"
    if not pp.is_file():
        return errs
    cfg = tomllib.loads(pp.read_text(encoding="utf-8"))
    raw_deps = cfg.get("project", {}).get("dependencies", [])
    dist_to_mod = {
        "biopython": "Bio",
        "scikit-learn": "sklearn",
        "python-dateutil": "dateutil",
        "pyyaml": "yaml",
        "beautifulsoup4": "bs4",
        "pillow": "PIL",
    }
    allowed: set[str] = set(_sys_dep.stdlib_module_names) | {"carbon_als", "scripts", "tests", "__future__"}
    for spec in raw_deps:
        dist = re.split(r"[<>=!~;\[\s]", str(spec).strip(), maxsplit=1)[0].strip().lower()
        if dist:
            allowed.add(dist_to_mod.get(dist, dist.replace("-", "_")))

    exp_script_relpaths: list[str] | None = None
    exp_fp = carbon_root / "scripts" / "export_public_repo.py"
    if exp_fp.is_file():
        try:
            exp_tree = ast.parse(exp_fp.read_text(encoding="utf-8"), filename=str(exp_fp))
            for st in exp_tree.body:
                if isinstance(st, ast.Assign):
                    for tgt in st.targets:
                        if isinstance(tgt, ast.Name) and tgt.id == "PUBLIC_SCRIPTS":
                            val = ast.literal_eval(st.value)
                            if isinstance(val, (list, tuple)):
                                exp_script_relpaths = [str(x) for x in val]
        except Exception:
            exp_script_relpaths = None

    script_files: list[Path] = []
    if exp_script_relpaths is not None:
        for rel_s in exp_script_relpaths:
            sfp = carbon_root / "scripts" / rel_s
            if sfp.is_file():
                script_files.append(sfp)
    elif (carbon_root / "scripts").is_dir():
        script_files.extend(sorted((carbon_root / "scripts").glob("*.py")))
        if (carbon_root / "scripts" / "phase1_batches").is_dir():
            script_files.extend(sorted((carbon_root / "scripts" / "phase1_batches").glob("*.py")))

    test_files: list[Path] = []
    tests_dir = carbon_root / "tests"
    if tests_dir.is_dir():
        for root_tf in ("__init__.py", "_bootstrap.py"):
            if (tests_dir / root_tf).is_file():
                test_files.append(tests_dir / root_tf)
        for sub_name in ("unit", "gates"):
            sub_dir = tests_dir / sub_name
            if sub_dir.is_dir():
                test_files.extend(
                    p for p in sorted(sub_dir.rglob("*.py")) if "__pycache__" not in p.parts
                )

    for loc_fp in script_files + test_files:
        allowed.add(loc_fp.stem)
    for extra_dir in (
        carbon_root / "pipelines" / "flagship",
        carbon_root / "work" / "phase4_final_synthesis" / "scripts",
    ):
        if extra_dir.is_dir():
            for p in extra_dir.glob("*.py"):
                allowed.add(p.stem)

    def _is_guard_if(node: ast.If) -> bool:
        try:
            expr = ast.unparse(node.test)
        except Exception:
            expr = ""
        return any(
            tok in expr
            for tok in ("TYPE_CHECKING", "find_spec", "HAS_", "_has_", ".is_file(", ".exists(", "which(")
        )

    def _is_guard_try(node: ast.Try) -> bool:
        for h in node.handlers:
            if h.type is None:
                return True
            try:
                htxt = ast.unparse(h.type)
            except Exception:
                htxt = ""
            if any(k in htxt for k in ("ImportError", "ModuleNotFoundError", "Exception")):
                return True
        return False

    def _has_skip_decorator(node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> bool:
        for dec in node.decorator_list:
            try:
                dtxt = ast.unparse(dec)
            except Exception:
                dtxt = ""
            if any(k in dtxt for k in ("skipUnless", "skipIf", "skip_unless_tag")):
                return True
        return False

    def _scan_stmts(stmts: list[ast.stmt], guarded: bool, bad_hits: list[tuple[int, str]]) -> None:
        for st in stmts:
            if isinstance(st, ast.Import):
                if not guarded:
                    for al in st.names:
                        top = al.name.split(".", 1)[0]
                        if top not in allowed:
                            bad_hits.append((st.lineno, top))
            elif isinstance(st, ast.ImportFrom):
                if not guarded and st.level == 0 and st.module:
                    top = st.module.split(".", 1)[0]
                    if top not in allowed:
                        bad_hits.append((st.lineno, top))
            elif isinstance(st, ast.If):
                g_if = guarded or _is_guard_if(st)
                _scan_stmts(st.body, g_if, bad_hits)
                _scan_stmts(st.orelse, guarded, bad_hits)
            elif isinstance(st, ast.Try):
                g_try = guarded or _is_guard_try(st)
                _scan_stmts(st.body, g_try, bad_hits)
                for h in st.handlers:
                    _scan_stmts(h.body, guarded, bad_hits)
                _scan_stmts(st.orelse, guarded, bad_hits)
                _scan_stmts(st.finalbody, guarded, bad_hits)
            elif isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                g_dec = guarded or _has_skip_decorator(st)
                _scan_stmts(st.body, g_dec, bad_hits)
            elif isinstance(st, (ast.With, ast.AsyncWith, ast.For, ast.AsyncFor, ast.While)):
                _scan_stmts(st.body, guarded, bad_hits)
                if hasattr(st, "orelse") and st.orelse:
                    _scan_stmts(st.orelse, guarded, bad_hits)

    targets = files_override if files_override is not None else (script_files + test_files)
    for py_fp in targets:
        if not py_fp.is_file():
            continue
        tree = ast.parse(py_fp.read_text(encoding="utf-8"), filename=str(py_fp))
        bad_hits: list[tuple[int, str]] = []
        _scan_stmts(tree.body, False, bad_hits)
        if bad_hits:
            rel = py_fp.relative_to(carbon_root).as_posix() if py_fp.is_relative_to(carbon_root) else py_fp.name
            uniq = sorted({f"L{ln}:{mod}" for ln, mod in bad_hits})
            errs.append(
                f"UNDECLARED_OR_UNGUARDED_EXPORT_IMPORT in {rel}: {uniq} "
                f"(must be in pyproject.toml / PUBLIC_SCRIPTS or guarded by find_spec/try-ImportError/skip_unless_tag)"
            )
    return errs


def _run_compiled_format_hurdle_node(
    tok_js: str, fn_js: str, items: list[tuple[str, str]]
) -> tuple[list[tuple[str, str, str]] | None, str | None]:
    """Execute the compiled JS formatHurdle() inside Node VM so JS regex/pre-pass bugs never evade Python mirrors."""
    node_bin = shutil.which("node")
    if not node_bin or not items:
        return None, None
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf, tempfile.NamedTemporaryFile(
        "w", suffix=".json", encoding="utf-8", delete=False
    ) as sf:
        tf.write(_NODE_FORMAT_HURDLE_JS)
        js_fp = Path(tf.name)
        sf.write(json.dumps({"tok_js": tok_js, "fn_js": fn_js, "items": [[a, c] for a, c in items]}))
        spec_fp = Path(sf.name)
    try:
        proc = subprocess.run(
            [node_bin, str(js_fp), str(spec_fp)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        if proc.returncode != 0:
            return None, f"NODE_FORMAT_HURDLE_ERR: {proc.stderr.strip()[:240]}"
        rows = json.loads(proc.stdout or "[]")
        return [(str(a), str(c), str(o)) for a, c, o in rows], None
    finally:
        js_fp.unlink(missing_ok=True)
        spec_fp.unlink(missing_ok=True)


def check_hurdle_token_coverage(htxt: str, port_rows: list[dict[str, str]], lbl: str) -> list[str]:
    """Verify every structured hurdle token formats cleanly via live JS formatHurdle() (Node VM) + unmapped acronym coverage."""
    errs: list[str] = []
    m_ht = re.search(r"const HURDLE_TOK = \{([\s\S]*?)\};", htxt)
    if not m_ht:
        return [f"{lbl} missing HURDLE_TOK map for hurdle coverage check"]
    htok = {
        (k1 or k2): (v1 or v2)
        for k1, k2, v1, v2 in re.findall(r"""(?:'([^']+)'|\b([A-Z0-9]+))\s*:\s*(?:'([^']*)'|"([^"]*)")""", m_ht.group(1))
    }
    hurdle_items: list[tuple[str, str]] = []
    py_rendered: list[tuple[str, str, str]] = []
    for r in port_rows:
        aid = r.get("accession_id") or r.get("portfolio_id", "")
        raw_str = translate_legacy_tokens_in_prose(r.get("unsolved_hurdles_structured", ""))
        for code in (x.strip() for x in raw_str.split(";") if x.strip() and x.strip() != "NONE"):
            hurdle_items.append((aid, code))
            pre = code
            for src_s, dst_s in _HURDLE_PRE_PASS:
                pre = pre.replace(src_s, dst_s)
            pre = re.sub(r"NON_TDP(?:43)?(?=_|$)", "non-TDP-43", pre)
            words: list[str] = []
            for w in (x for x in pre.split("_") if x):
                if w in htok:
                    words.append(htok[w])
                elif _HURDLE_KEEP_PREFIX_RE.match(w):
                    words.append(w)
                elif re.fullmatch(r"RS[0-9]+", w):
                    words.append(w.lower())
                else:
                    if (
                        _HURDLE_KNOWN_UNMAPPED_RE.match(w)
                        or (len(w) <= 3 and w.isupper() and w.isalpha() and w not in _ENGLISH_SHORT_HURDLE_WORDS)
                        or (len(w) == 4 and w.isupper() and w.isalpha() and not re.search(r"[AEIOUY]", w))
                        or (re.search(r"[0-9]", w) and re.search(r"[A-Z]", w))
                    ):
                        errs.append(f"{lbl} unmapped HURDLE_TOK acronym '{w}' on {aid} in '{code}'")
                    words.append(w.lower())
            out = " ".join(words)
            if out and not _HURDLE_KEEP_LEAD_RE.match(out):
                out = out[0].upper() + out[1:]
            py_rendered.append((aid, code, out))

    m_fn = re.search(r"function formatHurdle\([\s\S]*?\n\}", htxt)
    rendered_pairs = py_rendered
    if m_fn and hurdle_items:
        js_rows, js_err = _run_compiled_format_hurdle_node(m_ht.group(0), m_fn.group(0), hurdle_items)
        if js_err:
            errs.append(f"{lbl} {js_err}")
        elif js_rows is not None:
            rendered_pairs = js_rows

    for aid, code, out in rendered_pairs:
        if "_" in out:
            errs.append(f"{lbl} underscore survived formatHurdle on {aid}: '{out}'")
        if _HURDLE_DUP_SCAR_RE.search(out):
            errs.append(f"{lbl} repeated-token/digit corruption in formatHurdle on {aid}: '{out}' (from '{code}')")
        if _HURDLE_BAD_LIT_RE.search(out):
            errs.append(f"{lbl} JS literal corruption in formatHurdle on {aid}: '{out}'")
        if re.match(r"^(?:IPSC\b|PLI=|PSer3\b|CGAS\b|N>=|Rs[0-9]+)", out):
            errs.append(f"{lbl} leading-case corruption in formatHurdle on {aid}: '{out}'")
    return errs


def check_manifest_and_run_chronology(carbon_root: Path, load_csv_fn) -> list[str]:
    """Verify analysis_runs.csv Phase 4 chronology and 100% datasets_manifest <-> _v1_2_manifest_specs parity."""
    errs: list[str] = []
    runs = {r["analysis_run_id"]: r for r in load_csv_fn("analysis_runs.csv")}
    t_p3a = runs.get("RUN-P3A-003", {}).get("run_timestamp_utc", "")
    t_p3b = runs.get("RUN-P3B-003", {}).get("run_timestamp_utc", "")
    t_p4_1 = runs.get("RUN-P4-001", {}).get("run_timestamp_utc", "")
    t_p4_2 = runs.get("RUN-P4-002", {}).get("run_timestamp_utc", "")
    if t_p4_1 and t_p3a and t_p4_1 < t_p3a:
        errs.append(f"analysis_runs.csv chronology inversion: RUN-P4-001 ({t_p4_1}) < RUN-P3A-003 ({t_p3a})")
    if t_p4_1 and t_p3b and t_p4_1 < t_p3b:
        errs.append(f"analysis_runs.csv chronology inversion: RUN-P4-001 ({t_p4_1}) < RUN-P3B-003 ({t_p3b})")
    if t_p4_2 and t_p4_1 and t_p4_2 < t_p4_1:
        errs.append(f"analysis_runs.csv chronology inversion: RUN-P4-002 ({t_p4_2}) < RUN-P4-001 ({t_p4_1})")
    for p4_sub in ("RUN-P4-007", "RUN-P4-008", "RUN-P4-009", "RUN-P4-010", "RUN-P4-011", "RUN-P4-012", "RUN-P4-013", "RUN-P4-014", "RUN-P4-015", "RUN-P4-016"):
        r_sub = runs.get(p4_sub)
        if not r_sub:
            continue
        t_sub = r_sub.get("run_timestamp_utc", "")
        if t_p4_1 and t_sub and t_p4_1 < t_sub:
            errs.append(f"analysis_runs.csv chronology inversion: RUN-P4-001 ({t_p4_1}) < {p4_sub} ({t_sub})")
        if p4_sub in {"RUN-P4-010", "RUN-P4-011", "RUN-P4-012", "RUN-P4-013", "RUN-P4-014", "RUN-P4-015", "RUN-P4-016"}:
            for fld in ("script_relpath", "output_artifacts"):
                for rel in (x.strip() for x in str(r_sub.get(fld, "")).split(";") if x.strip()):
                    if not (carbon_root / rel).exists():
                        errs.append(f"analysis_runs.csv {p4_sub}.{fld} missing on disk: {rel}")

    specs_fp = carbon_root / "scripts" / "_v1_2_manifest_specs.py"
    if specs_fp.is_file():
        tree = ast.parse(specs_fp.read_text(encoding="utf-8"))
        spec_keys: set[str] = set()
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "DATASET_TIER_SPECS" and isinstance(node.value, ast.Dict):
                for k in node.value.keys:
                    if isinstance(k, ast.Constant) and isinstance(k.value, str):
                        spec_keys.add(k.value)
        ds_ids = {r["dataset_id"] for r in load_csv_fn("datasets_manifest.csv")}
        missing = sorted(ds_ids - spec_keys)
        if missing:
            errs.append(f"datasets_manifest.csv IDs missing from scripts/_v1_2_manifest_specs.py DATASET_TIER_SPECS: {missing}")
    return errs


def check_signed_stat_and_denom_concordance(
    surface_text: str,
    expected_anchors: list[dict[str, object]],
) -> list[str]:
    """Check exact signed numbers, integer counts, and k/N panel denominators across every matching occurrence."""
    def _clean_num(s: str) -> str:
        return s.replace(",", "").replace("\u2212", "-").strip()

    errs: list[str] = []
    for anc in expected_anchors:
        label = str(anc["label"])
        kind = str(anc["kind"])
        if kind not in {"signed_float", "fraction", "exact_int"}:
            errs.append(f"UNKNOWN_KIND[{label}]: unsupported kind={kind!r}")
            continue
        pat = re.compile(str(anc["regex"]), re.I)
        matches = list(pat.finditer(surface_text))
        if kind == "signed_float":
            try:
                target_val = float(anc["expected"])  # type: ignore[arg-type]
                tol = float(anc.get("tol", 0.002))  # type: ignore[arg-type]
            except (TypeError, ValueError) as exc:
                errs.append(f"INVALID_ANCHOR_SPEC[{label}]: {exc}")
                continue
            if not (math.isfinite(target_val) and math.isfinite(tol) and tol >= 0.0):
                errs.append(f"INVALID_ANCHOR_SPEC[{label}]: non-finite expected={target_val} or tol={tol}")
                continue
            if not matches:
                errs.append(f"MISSING_ANCHOR[{label}]: regex {anc['regex']!r} not found")
                continue
            for m_idx, m in enumerate(matches, 1):
                try:
                    obs = float(_clean_num(m.group(1)))
                except (IndexError, ValueError) as exc:
                    errs.append(f"MALFORMED_MATCH[{label}#{m_idx}]: {exc}")
                    continue
                if not math.isfinite(obs):
                    errs.append(f"NONFINITE_OBSERVED[{label}#{m_idx}]: observed={obs}")
                elif (target_val > 0 and obs < 0) or (target_val < 0 and obs > 0):
                    errs.append(f"SIGN_INVERSION[{label}]: observed={obs} vs expected={target_val}")
                elif target_val != 0.0 and obs == 0.0 and abs(target_val) > tol:
                    errs.append(f"SIGN_COLLAPSE_TO_ZERO[{label}]: observed=0.0 vs expected={target_val}")
                elif abs(obs - target_val) > tol:
                    errs.append(f"NUMERIC_DRIFT[{label}]: observed={obs} vs expected={target_val} (tol={tol})")
        elif kind == "fraction":
            exp_num, exp_den = int(anc["expected_num"]), int(anc["expected_den"])  # type: ignore[arg-type]
            if not matches:
                errs.append(f"MISSING_FRACTION[{label}]: regex {anc['regex']!r} not found")
                continue
            for m_idx, m in enumerate(matches, 1):
                try:
                    obs_num, obs_den = int(_clean_num(m.group(1))), int(_clean_num(m.group(2)))
                except (IndexError, ValueError) as exc:
                    errs.append(f"MALFORMED_FRACTION[{label}#{m_idx}]: {exc}")
                    continue
                if obs_num != exp_num or obs_den != exp_den:
                    errs.append(f"DENOM_OR_COUNT_DRIFT[{label}]: observed={obs_num}/{obs_den} vs expected={exp_num}/{exp_den}")
        elif kind == "exact_int":
            exp_v = int(anc["expected"])  # type: ignore[arg-type]
            if not matches:
                errs.append(f"MISSING_INT[{label}]: regex {anc['regex']!r} not found")
                continue
            for m_idx, m in enumerate(matches, 1):
                try:
                    obs_v = int(_clean_num(m.group(1)))
                except (IndexError, ValueError) as exc:
                    errs.append(f"MALFORMED_INT[{label}#{m_idx}]: {exc}")
                    continue
                if obs_v != exp_v:
                    errs.append(f"INT_DRIFT[{label}]: observed={obs_v} vs expected={exp_v}")
    return errs


def check_cross_surface_numeric_drift(
    *,
    port_rows: list[dict[str, str]],
    cis_rows: list[dict[str, str]],
    upd_rows: list[dict[str, str]],
    ds_rows: list[dict[str, str]],
    run_rows: list[dict[str, str]],
    idx_html: str,
    monograph_htmls: dict[str, str],
    lbl: str,
    synth_text: str | None = None,
    exp_ver_short: str | None = None,
) -> list[str]:
    """Verify exact numeric, ID-set, rank, hurdle, tier, count, and denominator parity across registries, Explorer, monographs, and synthesis MD."""
    errs: list[str] = []
    n_hyp = len(port_rows)
    csv_acc_ids = [r["accession_id"] for r in port_rows]
    if len(csv_acc_ids) != len(set(csv_acc_ids)):
        errs.append(f"{lbl} DUPLICATE_CSV_PORTFOLIO_IDS")
    if sorted(int(r["unified_rank"]) for r in port_rows) != list(range(1, n_hyp + 1)):
        errs.append(f"{lbl} NON_CONTIGUOUS_CSV_RANKS")
    port_by_id = {r["accession_id"]: r for r in port_rows}
    dport = _extract_inline_json(idx_html, "DATA_PORT")
    dcis = _extract_inline_json(idx_html, "DATA_CIS")
    dupd = _extract_inline_json(idx_html, "DATA_UPDATES")
    dds = _extract_inline_json(idx_html, "DATA_DATASETS")
    druns = _extract_inline_json(idx_html, "DATA_RUNS")
    dsum = _extract_inline_json(idx_html, "DATA_SUM")
    dmono = _extract_inline_json(idx_html, "DATA_MONOGRAPHS")
    missing_js = False
    for vname, val in (
        ("DATA_PORT", dport), ("DATA_CIS", dcis), ("DATA_UPDATES", dupd),
        ("DATA_DATASETS", dds), ("DATA_RUNS", druns), ("DATA_SUM", dsum), ("DATA_MONOGRAPHS", dmono),
    ):
        if val is None:
            errs.append(f"{lbl} MISSING_INLINE_JS_VAR: {vname}")
            missing_js = True
    if missing_js:
        return errs

    html_port_ids = [str(r.get("id")) for r in dport]
    if len(html_port_ids) != len(set(html_port_ids)):
        errs.append(f"{lbl} DUPLICATE_DATA_PORT_IDS")
    if sorted(int(r["rk"]) for r in dport) != list(range(1, len(dport) + 1)):
        errs.append(f"{lbl} NON_CONTIGUOUS_DATA_PORT_RANKS")

    count_checks = {
        "hypotheses_csv_vs_DATA_PORT": (len(port_rows), len(dport)),
        "cis_windows_csv_vs_DATA_CIS": (len(cis_rows), len(dcis)),
        "updates_csv_vs_DATA_UPDATES": (len(upd_rows), len(dupd)),
        "datasets_csv_vs_DATA_DATASETS": (len(ds_rows), len(dds)),
        "runs_csv_plus_flagships_vs_DATA_RUNS": (len(run_rows) + len(monograph_htmls), len(druns)),
        "summary_cards_vs_hypotheses": (len(port_rows), len(dsum)),
    }
    for k, (exp_c, obs_c) in count_checks.items():
        if exp_c != obs_c:
            errs.append(f"{lbl} COUNT_DRIFT[{k}]: csv={exp_c} vs html={obs_c}")

    # Exact ID-set equality across all 5 tabular collections
    id_set_checks = {
        "DATA_CIS_interval_ids": ({r["interval_id"] for r in cis_rows}, {str(r.get("iv")) for r in dcis}),
        "DATA_UPDATES_ids": ({r["update_id"] for r in upd_rows}, {str(r.get("id")) for r in dupd}),
        "DATA_DATASETS_ids": ({r["dataset_id"] for r in ds_rows}, {str(r.get("id")) for r in dds}),
        "DATA_RUNS_ids": (
            {r["analysis_run_id"].replace("CAR-RUN-", "RUN-INIT-") for r in run_rows} | {f"FLAGSHIP-{aid}" for aid in monograph_htmls},
            {str(r.get("id")) for r in druns},
        ),
        "DATA_SUM_ids": (set(port_by_id), set(dsum.keys())),
    }
    for k, (exp_s, obs_s) in id_set_checks.items():
        if exp_s != obs_s:
            errs.append(f"{lbl} ID_SET_DRIFT[{k}]: missing={sorted(exp_s - obs_s)[:5]} extra={sorted(obs_s - exp_s)[:5]}")

    dport_by_id = {str(r.get("id")): r for r in dport}
    for aid, row in port_by_id.items():
        h = dport_by_id.get(aid)
        if not h:
            errs.append(f"{lbl} MISSING_DATA_PORT_ROW: {aid}")
            continue
        if int(row["unified_rank"]) != int(h["rk"]):
            errs.append(f"{lbl} RANK_DRIFT[{aid}]: csv={row['unified_rank']} vs DATA_PORT={h['rk']}")
        if row["scientific_actionability_tier"] != h["tier"]:
            errs.append(f"{lbl} TIER_DRIFT[{aid}]: csv={row['scientific_actionability_tier']} vs DATA_PORT={h['tier']}")
        if row["decision"] != h["dec"]:
            errs.append(f"{lbl} DECISION_DRIFT[{aid}]: csv={row['decision']} vs DATA_PORT={h['dec']}")
        if row["epistemic_state"] != h["epi"]:
            errs.append(f"{lbl} EPI_DRIFT[{aid}]: csv={row['epistemic_state']} vs DATA_PORT={h['epi']}")
        if row["clinical_readiness_trl"] != h["trl"]:
            errs.append(f"{lbl} TRL_DRIFT[{aid}]: csv={row['clinical_readiness_trl']} vs DATA_PORT={h['trl']}")
        if int(row["unsolved_hurdle_count"]) != int(h["hcnt"]):
            errs.append(f"{lbl} HURDLE_DRIFT[{aid}]: csv={row['unsolved_hurdle_count']} vs DATA_PORT={h['hcnt']}")

    csv_leads = sum(1 for r in cis_rows if str(r.get("is_promoted_lead", "")).strip().lower() in ("true", "1", "yes"))
    html_leads = sum(1 for r in dcis if bool(r.get("lead")))
    if csv_leads != html_leads:
        errs.append(f"{lbl} CIS_LEAD_COUNT_DRIFT: csv={csv_leads} vs DATA_CIS={html_leads}")

    stale_denoms = [d for d in range(40, 80) if d != n_hyp]
    stale_rx = re.compile(rf"#(\d+)/({'|'.join(str(d) for d in stale_denoms)})\b")
    scan_surfaces: list[tuple[str, str]] = [
        ("DATA_PORT", json.dumps(dport)),
        ("DATA_SUM", json.dumps(dsum)),
        ("DATA_MONOGRAPHS", json.dumps(dmono)),
        *[(f"MONOGRAPH_HTML[{k}]", v) for k, v in sorted(monograph_htmls.items())],
    ]
    if synth_text is not None:
        scan_surfaces.insert(0, ("SYNTHESIS_MD", synth_text))
    for sname, sblob in scan_surfaces:
        for m in stale_rx.finditer(sblob):
            errs.append(f"{lbl} STALE_RANK_DENOM[{sname}]: found '{m.group(0)}' (expected denominator /{n_hyp})")

    for aid, mhtml in sorted(monograph_htmls.items()):
        prow = port_by_id.get(aid)
        if not prow:
            errs.append(f"{lbl} UNKNOWN_MONOGRAPH_ID: {aid}")
            continue
        exp_rank = int(prow["unified_rank"])
        title_m = re.search(r"<title>(.*?)</title>", mhtml, re.I | re.S)
        title_txt = title_m.group(1) if title_m else ""
        if prow["scientific_actionability_tier"] == "TIER_3_EXPLORATORY_DISCOVERY":
            if not re.search(rf"Tier 3\s*\u00b7.*\({re.escape(aid)}\)", title_txt, re.S) or re.search(rf"#{exp_rank}\b", title_txt):
                errs.append(f"{lbl} MONOGRAPH_TIER3_TITLE_MISMATCH[{aid}]: expected 'Tier 3 · ... ({aid})' without '#{exp_rank}' in <title>, got={title_txt!r}")
        elif not re.search(rf"#{exp_rank}\b.*\({re.escape(aid)}\)", title_txt, re.S):
            errs.append(f"{lbl} MONOGRAPH_RANK_MISMATCH[{aid}]: expected '#{exp_rank} ... ({aid})' in <title>, got={title_txt!r}")
        if exp_ver_short and f"ExploreALS {exp_ver_short}" not in mhtml:
            errs.append(f"{lbl} MONOGRAPH_VERSION_MISMATCH[{aid}]: missing 'ExploreALS {exp_ver_short}'")

    for aid, prow in sorted(port_by_id.items()):
        if prow.get("origin_phase") == "LIVING_EVIDENCE_INTAKE":
            exp_rk = int(prow["unified_rank"])
            sym_tok = prow["gene_or_drug"].split()[0].split("(")[0].strip()
            if synth_text is not None and not re.search(rf"\|\s*`?#{exp_rk}`?[^|]*\|\s*\*\*\[{re.escape(aid)}\]", synth_text):
                errs.append(f"{lbl} SYNTH_LIVING_RANK_MISSING[{aid}]: expected table row '#{exp_rk}'")
            if sym_tok and sym_tok not in json.dumps(dsum.get(aid) or {}):
                errs.append(f"{lbl} LIVING_DATA_SUM_MISSING_SYMBOL[{aid}]: '{sym_tok}' absent from DATA_SUM[{aid}]")
    return errs


def verify_phase4_gates(
    carbon_root: Path,
    decisions: list[dict[str, str]],
    run_ids: set[str],
    load_csv_fn,
    port_override: list[dict[str, str]] | None = None,
    mode: str = "full",
) -> list[str]:
    errors: list[str] = []
    reg_dir = carbon_root / "registries"
    acc_fp = reg_dir / "candidate_accessions.csv"
    port_fp = reg_dir / "phase4_unified_portfolio.csv"
    cis_fp = reg_dir / "phase4_unified_cis_intervals.csv"
    celf_fp = carbon_root / "work" / "phase4_final_synthesis" / "cache" / "celf5_target_profile.json"
    out_fp = carbon_root / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_001_unified_portfolio.json"

    for fp in (acc_fp, port_fp, cis_fp, celf_fp, out_fp):
        if not fp.is_file():
            errors.append(f"Missing mandatory Phase 4 artifact: {fp.relative_to(carbon_root).as_posix()}")
    if errors:
        return errors

    acc_rows = load_csv_fn("candidate_accessions.csv")
    port_rows = port_override if port_override is not None else load_csv_fn("phase4_unified_portfolio.csv")
    cis_rows = load_csv_fn("phase4_unified_cis_intervals.csv")
    if acc_rows and list(acc_rows[0].keys()) != EXP_ACC_COLS:
        errors.append("Schema header mismatch in candidate_accessions.csv")
    if port_rows and list(port_rows[0].keys()) != EXP_PORT_COLS:
        errors.append("Schema header mismatch in phase4_unified_portfolio.csv")
    if cis_rows and list(cis_rows[0].keys()) != EXP_CIS_COLS:
        errors.append("Schema header mismatch in phase4_unified_cis_intervals.csv")

    dec_map = {r["carbon_id"]: r for r in decisions}
    rd_map = {r["candidate_id"]: r for r in load_csv_fn("phase3_execution_readiness.csv")}
    p3b_map = {r["denovo_id"]: r for r in load_csv_fn("phase3b_denovo_candidates.csv")}
    liv_map = {r["living_id"]: r for r in load_csv_fn("living_evidence_candidates.csv")}
    sub_map = {r["subnode_id"]: r for r in load_csv_fn("subnode_dissection.csv")}
    p2_map = {r["interval_id"]: r for r in load_csv_fn("phase2_multiplex_intervals.csv")}
    ot3a_map = {r["interval_id"]: r for r in load_csv_fn("phase3_sso_offtarget_audit.csv")}
    sso3b_map = {r["interval_id"]: r for r in load_csv_fn("phase3b_denovo_sso_intervals.csv")}

    exp_pids = set(dec_map) | set(p3b_map) | set(liv_map)
    exp_all_legs = exp_pids | set(sub_map)
    exp_acc_n = len(exp_all_legs)
    if len(acc_rows) != exp_acc_n or {r["legacy_id"] for r in acc_rows} != exp_all_legs or len({r["accession_id"] for r in acc_rows}) != exp_acc_n:
        errors.append(f"candidate_accessions.csv must be an exact {exp_acc_n}-row bijection over {len(exp_pids)} candidates + {len(sub_map)} subunits")
    for ar in acc_rows:
        if ar["accession_id"] != legacy_to_accession(ar["legacy_id"]) or accession_to_legacy(ar["accession_id"]) != ar["legacy_id"]:
            errors.append(f"candidate_accessions.csv non-canonical mapping {ar['accession_id']} <-> {ar['legacy_id']}")
    got_pids = [r["portfolio_id"] for r in port_rows]
    if len(got_pids) != len(set(got_pids)) or set(got_pids) != exp_pids:
        errors.append(f"phase4_unified_portfolio.csv portfolio_id set ({len(got_pids)}) != disjoint union of 33 Curated + 19 Phase 3B + {len(liv_map)} Living Intake ({len(exp_pids)})")
    if sorted(int(r["unified_rank"]) for r in port_rows) != list(range(1, len(port_rows) + 1)):
        errors.append(f"phase4_unified_portfolio.csv unified_rank is not contiguous 1..{len(port_rows)}")

    from pathlib import Path as _P4P
    import sys as _sys4
    _p4_sc = str(carbon_root / "work" / "phase4_final_synthesis" / "scripts")
    if _p4_sc not in _sys4.path:
        _sys4.path.insert(0, _p4_sc)
    from _living_v21_post_v20_specs import V21_CIS_AUDIT_OVERRIDES, V21_NEW_CIS_ROWS, V21_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v22_post_v21_specs import V22_NEW_CIS_ROWS, V22_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v23_post_v22_specs import V23_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v24_post_v23_specs import V24_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v25_post_v24_specs import V25_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v26_post_v25_specs import V26_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v27_post_v26_specs import V27_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v271_post_v270_specs import V271_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v272_post_v271_specs import V272_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v280_post_v272_specs import V280_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v2110_post_v2105_specs import V2110_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v2120_post_v2110_specs import V2120_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v2160_post_v2151_specs import V2160_PORTFOLIO_CELL_OVERRIDES  # noqa: E402
    from _living_v2170_post_v2160_specs import V2170_PORTFOLIO_CELL_OVERRIDES  # noqa: E402

    new_v21_map = {r["interval_id"]: r for r in V21_NEW_CIS_ROWS}
    new_v22_map = {r["interval_id"]: r for r in V22_NEW_CIS_ROWS}
    exp_ivs = set(ot3a_map) | set(sso3b_map) | set(new_v21_map) | set(new_v22_map)
    got_ivs = [r["interval_id"] for r in cis_rows]
    if len(got_ivs) != len(set(got_ivs)) or set(got_ivs) != exp_ivs:
        errors.append(f"phase4_unified_cis_intervals.csv interval_id set ({len(got_ivs)}) != union of 12 Phase 3A + 16 Phase 3B + {len(new_v21_map)} v2.1 + {len(new_v22_map)} v2.2 ({len(exp_ivs)})")
    if sorted(int(r["unified_interval_order"]) for r in cis_rows) != list(range(1, len(cis_rows) + 1)):
        errors.append(f"phase4_unified_cis_intervals.csv unified_interval_order is not contiguous 1..{len(cis_rows)}")

    leads_from_cis: dict[str, tuple[str, str]] = {}
    for c in cis_rows:
        iv_id = c["interval_id"]
        if c["origin_phase"] in {"LIVING_V21_CIS_AUDIT", "LIVING_V22_CIS_AUDIT"}:
            src_liv = new_v21_map.get(iv_id) if c["origin_phase"] == "LIVING_V21_CIS_AUDIT" else new_v22_map.get(iv_id)
            if src_liv is None:
                errors.append(f"{iv_id}: missing {c['origin_phase']} source spec")
            else:
                for k_chk in (*CIS_BIO_COLS, *CIS_OT_COLS, "source_offtarget_run_id"):
                    if c[k_chk] != src_liv[k_chk]:
                        errors.append(f"{iv_id}: Phase 4 {k_chk}='{c[k_chk]}' != {c['origin_phase']} spec '{src_liv[k_chk]}'")
        else:
            src_ot = ot3a_map.get(iv_id) or sso3b_map.get(iv_id)
            src_bio = p2_map.get(iv_id) if c["origin_phase"] == "PHASE2_3A_MULTIPLEX_12" else sso3b_map.get(iv_id)
            v21_ov = V21_CIS_AUDIT_OVERRIDES.get(iv_id, {})
            if src_ot is None or src_bio is None:
                errors.append(f"{iv_id}: missing source biophysical/offtarget row")
            else:
                for k_bio in CIS_BIO_COLS:
                    if c[k_bio] != src_bio[k_bio]:
                        errors.append(f"{iv_id}: Phase 4 {k_bio}='{c[k_bio]}' != source '{src_bio[k_bio]}'")
                for k_ot in CIS_OT_COLS:
                    exp_v = v21_ov.get(k_ot, src_ot[k_ot])
                    if c[k_ot] != exp_v:
                        errors.append(f"{iv_id}: Phase 4 {k_ot}='{c[k_ot]}' != expected '{exp_v}'")
        if c["accession_id"] != legacy_to_accession(c["portfolio_id"]) or c["subnode_accession_id"] != legacy_to_accession(c["subnode_or_cand_id"]):
            errors.append(f"{iv_id}: accession_id/subnode_accession_id mismatch in phase4_unified_cis_intervals.csv")
        lo, hi, w = int(c["grch38_start"]), int(c["grch38_end"]), int(c["length_bp"])
        if lo > hi or (hi - lo + 1) != w or c["offtarget_safety_status"] not in ALLOWED_OFFTARGET_STATUS:
            errors.append(f"{iv_id}: invalid GRCh38 span or offtarget_safety_status")
        if c["portfolio_id"] not in exp_pids or c["analysis_run_id"] not in run_ids or c["source_offtarget_run_id"] not in run_ids:
            errors.append(f"{iv_id}: invalid portfolio_id or run_id in phase4_unified_cis_intervals.csv")
        if c["is_promoted_lead"] == "True":
            if c["offtarget_safety_status"].startswith(("WARN", "FAIL")):
                errors.append(f"SAFETY VIOLATION on {iv_id}: Cannot mark {c['offtarget_safety_status']} interval as promoted lead!")
            if c["portfolio_id"] in leads_from_cis:
                errors.append(f"Multiple promoted leads for {c['portfolio_id']} in phase4_unified_cis_intervals.csv")
            leads_from_cis[c["portfolio_id"]] = (iv_id, c["offtarget_safety_status"])

    for r in port_rows:
        pid = r["portfolio_id"]
        if r["accession_id"] != legacy_to_accession(pid):
            errors.append(f"{pid}: accession_id '{r['accession_id']}' != expected '{legacy_to_accession(pid)}'")
        if r["epistemic_state"] not in ALLOWED_P3B_EPI or r["decision"] not in ALLOWED_P3B_DEC:
            errors.append(f"{pid}: invalid epistemic_state/decision in phase4_unified_portfolio.csv")
        if r["decision"] == "DROP":
            if r["epistemic_state"] == "UNPROVEN_UNTESTED":
                errors.append(f"EPISTEMIC VIOLATION on {pid}: Cannot DROP an UNPROVEN_UNTESTED candidate in Phase 4!")
            if r["epistemic_state"] not in FALSIFIED_P3B or r["scientific_actionability_tier"] != "DROPPED_FALSIFIED_EXCLUDED":
                errors.append(f"EPISTEMIC VIOLATION on {pid}: DROP requires falsified/deprioritized epistemic_state and DROPPED_FALSIFIED_EXCLUDED")
        if r["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER" and r["epistemic_state"] not in BENCHMARK_EPI_P3B:
            errors.append(f"EPISTEMIC VIOLATION on {pid}: RECLASSIFY_BENCHMARK_OR_BIOMARKER requires epistemic_state in {sorted(BENCHMARK_EPI_P3B)}")
        if r["decision"] == "KEEP_EXPLORATORY_UNPROVEN" and (not r["discriminating_next_test"].strip() or r["discriminating_next_test"].startswith("NONE")):
            errors.append(f"{pid}: KEEP_EXPLORATORY_UNPROVEN requires actionable discriminating_next_test")
        if r["scientific_actionability_tier"] not in ALLOWED_P3B_TIER or r["clinical_readiness_trl"] not in ALLOWED_TRL or r["next_gate_experimental_class"] not in ALLOWED_P3B_GATE:
            errors.append(f"{pid}: invalid scientific_actionability_tier/TRL/next_gate_experimental_class enum in phase4_unified_portfolio.csv")
        if r["primary_evidence_basis"] not in ALLOWED_P3B_BASIS or not MODEL_PRIOR_RE.match(r["model_prior_dependency"].strip()) or r["analysis_run_id"] not in run_ids:
            errors.append(f"{pid}: invalid primary_evidence_basis/model_prior_dependency/analysis_run_id")
        if len([x for x in r["unsolved_hurdles_structured"].split(";") if x and x != "NONE"]) != int(r["unsolved_hurdle_count"]):
            errors.append(f"{pid}: unsolved_hurdle_count mismatch in phase4_unified_portfolio.csv")

        if port_override is None:
            src_row = rd_map.get(pid) or p3b_map.get(pid) or liv_map.get(pid)
            merged_p_ov = {
                **V21_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V22_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V23_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V24_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V25_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V26_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V27_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V271_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V272_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V280_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V2110_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V2120_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V2160_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
                **V2170_PORTFOLIO_CELL_OVERRIDES.get(pid, {}),
            }
            if pid in dec_map and (
                r["decision"] != merged_p_ov.get("decision", dec_map[pid]["decision"])
                or r["epistemic_state"] != merged_p_ov.get("epistemic_state", dec_map[pid]["epistemic_state"])
            ):
                errors.append(f"{pid}: Phase 4 decision/epistemic_state out of sync with candidate_decisions.csv")
            if pid in p3b_map and (
                r["decision"] != merged_p_ov.get("decision", p3b_map[pid]["decision"])
                or r["epistemic_state"] != merged_p_ov.get("epistemic_state", p3b_map[pid]["epistemic_state"])
            ):
                errors.append(f"{pid}: Phase 4 decision/epistemic_state out of sync with phase3b_denovo_candidates.csv")
            if pid in liv_map and (
                r["decision"] != merged_p_ov.get("decision", liv_map[pid]["decision"])
                or r["epistemic_state"] != merged_p_ov.get("epistemic_state", liv_map[pid]["epistemic_state"])
            ):
                errors.append(f"{pid}: Phase 4 decision/epistemic_state out of sync with living_evidence_candidates.csv")
            if src_row is not None:
                for k_chk in ("scientific_actionability_tier", "clinical_readiness_trl", "next_gate_experimental_class", "primary_evidence_basis", "model_prior_dependency", "unsolved_hurdle_count", "unsolved_hurdles_structured"):
                    exp_v = merged_p_ov.get(k_chk, src_row[k_chk])
                    if r[k_chk] != exp_v:
                        errors.append(f"{pid}: Phase 4 {k_chk}='{r[k_chk]}' != source '{exp_v}'")
            exp_lead = leads_from_cis.get(pid, ("NONE", "NONE"))
            if (r["lead_cis_interval_id"], r["lead_offtarget_safety_status"]) != exp_lead:
                errors.append(f"{pid}: lead_cis_interval ({r['lead_cis_interval_id']},{r['lead_offtarget_safety_status']}) != {exp_lead}")
            if mode == "full" and pid in dec_map:
                md_txt = (carbon_root / "reports" / "candidates" / f"{pid}.md").read_text(encoding="utf-8")
                if f"accession_id = {r['accession_id']}" not in md_txt or f"unified_rank = #{r['unified_rank']}/{len(port_rows)}" not in md_txt or f"scientific_actionability_tier = {r['scientific_actionability_tier']}" not in md_txt:
                    errors.append(f"reports/candidates/{pid}.md out of sync with phase4_unified_portfolio.csv")
                if pid in rd_map and f"primary_modality_specific = {rd_map[pid]['primary_modality_specific']}" not in md_txt:
                    errors.append(f"reports/candidates/{pid}.md missing Phase 3A primary_modality_specific sync")

    p4_work = carbon_root / "work" / "phase4_final_synthesis"
    json_paths = [*sorted((p4_work / "cache").glob("*.json")), *sorted((p4_work / "outputs").glob("*.json"))]
    for jfp in json_paths:
        try:
            obj = json.loads(jfp.read_text(encoding="utf-8"), parse_constant=_reject_nan_const)
            if jfp == out_fp and port_override is None:
                st = obj.get("registry_sha12", {})
                if st.get("phase4_unified_portfolio") not in _sha12_variants(port_fp) or st.get("phase4_unified_cis_intervals") not in _sha12_variants(cis_fp):
                    errors.append("run_p4_001_unified_portfolio.json SHA-12 stale vs Phase 4 registries")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"STRICT JSON VIOLATION in {jfp.relative_to(carbon_root).as_posix()}: {exc}")

    synth_md = carbon_root / "reports" / "CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md"
    explorer_html = carbon_root / "reports" / "CARBON_ALS_INTERACTIVE_EXPLORER.html"
    mono_dir = carbon_root / "reports" / "monographs"
    mono_htmls = sorted(mono_dir.glob("*.html")) if mono_dir.is_dir() else []
    gh_docs = (carbon_root / "reports" / "github_pages" / "docs") if mode == "full" else (carbon_root / "docs")
    gh_mono_dir = gh_docs / "monographs"
    gh_mono_htmls = sorted(gh_mono_dir.glob("*.html")) if gh_mono_dir.is_dir() else []
    gh_htmls = [gh_docs / "index.html", *gh_mono_htmls]
    if port_override is None:
        req_step2 = (synth_md, explorer_html, gh_docs / "index.html", gh_docs / ".nojekyll") if mode == "full" else (gh_docs / "index.html", gh_docs / ".nojekyll")
        for req_fp in req_step2:
            if not req_fp.is_file():
                errors.append(f"Missing Phase 4 Step 2 artifact: {req_fp.relative_to(carbon_root).as_posix()}")
        stamp_sets = [
            _sha12_variants(port_fp),
            _sha12_variants(cis_fp),
            _sha12_variants(reg_dir / "phase3_sso_offtarget_audit.csv"),
            _sha12_variants(reg_dir / "phase3_execution_readiness.csv"),
            _sha12_variants(reg_dir / "phase3b_denovo_candidates.csv"),
            _sha12_variants(reg_dir / "phase3b_denovo_sso_intervals.csv"),
        ]
        stamp_re = re.compile(
            r"(?:BUILD_PROVENANCE_SHA12: portfolio=([0-9a-f]{12}) intervals=([0-9a-f]{12}) "
            r"offtarget=([0-9a-f]{12}) readiness=([0-9a-f]{12}) screen_cands=([0-9a-f]{12}) screen_ivs=([0-9a-f]{12})|"
            r"REGISTRY_CONCORDANCE_SHA12: p4_port=([0-9a-f]{12}) p4_cis=([0-9a-f]{12}) "
            r"p3a_ot=([0-9a-f]{12}) p3a_rd=([0-9a-f]{12}) p3b_cand=([0-9a-f]{12}) p3b_sso=([0-9a-f]{12}))"
        )

        def _has_valid_stamp(blob: str) -> bool:
            m_st = stamp_re.search(blob)
            if not m_st:
                return False
            groups = [g for g in m_st.groups() if g is not None]
            return len(groups) == 6 and all(groups[idx] in vs for idx, vs in enumerate(stamp_sets))

        if mode == "full" and synth_md.is_file():
            stxt = synth_md.read_text(encoding="utf-8")
            if not _has_valid_stamp(stxt):
                errors.append("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md missing or stale REGISTRY_CONCORDANCE_SHA12 stamp")
            if "PMID:40354799" not in stxt or "PMID:40349716" in stxt or re.search(r"\bDS045\b", stxt):
                errors.append("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md has stale MIROCALS PMID or DS045 shorthand")
            if "miss 60%–75% of top-quintile" in stxt or "in `rs12608932 A/A`" in stxt or "in rs12608932 A/A" in stxt:
                errors.append("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md has stale v1.0 MS-NEFH responder or binary rs12608932 A/A prose")
            if re.search(r"EALS-\d{3}(?:\.\d)?\.\.", stxt):
                errors.append("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md has half-translated EALS-NNN.. range token")
            if re.search(r"\((EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\)", stxt):
                errors.append("reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md has duplicate (EALS-NNN / EALS-NNN) token")
            for sln_i, sln in enumerate(stxt.splitlines(), 1):
                if sln.startswith("|") and not sln.startswith("| :"):
                    for scell in sln.strip("|").split("|"):
                        if scell.count("(") != scell.count(")"):
                            errors.append(f"reports/CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md L{sln_i} unbalanced parens in table cell: {scell.strip()!r}")
            port_by_acc = {r["accession_id"]: r for r in port_rows}
            hl_checked = 0
            for m_hl in re.finditer(
                r"^\d+\.\s+\*\*`#(\d+)\s+(EALS-\d{3})`[^(]+\(`([A-Z0-9_]+)`,\s*`([A-Z0-9_]+)`,\s*`(TRL_\d+)`,\s*`(\d+)`\s+hurdles",
                stxt,
                re.M,
            ):
                hl_rk, hl_acc, hl_tier, hl_dec, hl_trl, hl_hc = m_hl.groups()
                row_p = port_by_acc.get(hl_acc)
                if not row_p:
                    errors.append(f"CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md highlight cites unknown accession {hl_acc}")
                    continue
                exp_trl = "_".join(row_p["clinical_readiness_trl"].split("_")[:2])
                if (hl_rk, hl_tier, hl_dec, hl_trl, hl_hc) != (
                    row_p["unified_rank"],
                    row_p["scientific_actionability_tier"],
                    row_p["decision"],
                    exp_trl,
                    row_p["unsolved_hurdle_count"],
                ):
                    errors.append(
                        f"CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md highlight {hl_acc} metadata drift: "
                        f"got (#{hl_rk}, {hl_tier}, {hl_dec}, {hl_trl}, {hl_hc}h) vs registry "
                        f"(#{row_p['unified_rank']}, {row_p['scientific_actionability_tier']}, {row_p['decision']}, {exp_trl}, {row_p['unsolved_hurdle_count']}h)"
                    )
                hl_checked += 1
            if hl_checked < 4:
                errors.append(f"CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md verified only {hl_checked} §2.1 highlight headers (expected >=4)")

        cff_fp = carbon_root / "CITATION.cff"
        _month_abbr = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
        cff_ver, cff_mm, cff_month_year, exp_json_bundle = "", "", "", ""
        if cff_fp.is_file():
            cff_txt = cff_fp.read_text(encoding="utf-8")
            m_cv = re.search(r'^version:\s*"(\d+)\.(\d+)\.(\d+)"', cff_txt, re.M)
            if m_cv:
                cff_ver = f"{m_cv.group(1)}.{m_cv.group(2)}.{m_cv.group(3)}"
                cff_mm = f"{m_cv.group(1)}.{m_cv.group(2)}"
                exp_json_bundle = f"exploreals_v{m_cv.group(1)}_{m_cv.group(2)}_provenance_bundle.json"
            m_cd = re.search(r'^date-released:\s*"(\d{4})-(\d{2})-\d{2}"', cff_txt, re.M)
            if m_cd and 1 <= int(m_cd.group(2)) <= 12:
                cff_month_year = f"{_month_abbr[int(m_cd.group(2)) - 1]} {m_cd.group(1)}"
        if not cff_ver:
            errors.append("Missing or unparseable version in CITATION.cff")
        upd_rows_cur = load_csv_fn("living_evidence_updates.csv")
        stat_rows_cur = load_csv_fn("statistical_models_and_contrasts.csv")
        n_stat_cur = len(stat_rows_cur)
        latest_upd_tag = str(upd_rows_cur[0]["release_tag"]).strip().lstrip("v") if upd_rows_cur else ""
        if cff_ver and latest_upd_tag and cff_ver != latest_upd_tag:
            errors.append(
                f"VERSION_DRIFT_CITATION_CFF_VS_LIVING_LOG: CITATION.cff version={cff_ver!r} "
                f"!= living_evidence_updates.csv top release_tag={latest_upd_tag!r}"
            )
        liv_acc_ids = {r["accession_id"] for r in port_rows if r["origin_phase"] == "LIVING_EVIDENCE_INTAKE"}

        def _audit_explorer_html(html_fp: Path, is_public_export: bool) -> None:
            if not html_fp.is_file():
                return
            lbl = html_fp.relative_to(carbon_root).as_posix()
            htxt = html_fp.read_text(encoding="utf-8")
            if is_public_export:
                if "gstatic.com" in htxt or "window.PUBLIC_WEB_EXPORT=true" not in htxt:
                    errors.append(f"{lbl} fails zero-CDN or PUBLIC_WEB_EXPORT guard")
            elif "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js" not in htxt or "<style>:where(.hidden){display:none}" not in htxt:
                errors.append(f"{lbl} missing allowlisted Tailwind or hidden fallback")
            if "const DATA_PORT =" not in htxt or "const DATA_MONOGRAPHS =" not in htxt:
                errors.append(f"{lbl} missing DATA_PORT/DATA_MONOGRAPHS payload")
            if "wiki" in htxt.lower():
                errors.append(f"{lbl} contains residual 'wiki' nomenclature")
            if not _has_valid_stamp(htxt):
                errors.append(f"{lbl} missing or stale REGISTRY_CONCORDANCE_SHA12 stamp")
            if "onclick=" in htxt.lower():
                errors.append(f"{lbl} contains inline onclick= (must use delegated data-* listeners)")
            if re.search(r'(?:fill|stroke|font-size|text-anchor)="[^"\n<>]*>', htxt):
                errors.append(f"{lbl} contains unclosed SVG attribute quote")
            if re.search(r"\bDS045\b", htxt):
                errors.append(f"{lbl} contains unexpanded DS045 shorthand")
            if "0 synthetic oligo designs" in htxt.lower() or re.search(r"liability\s*=\s*[0-9.]+\s*pct", htxt, re.I):
                errors.append(f"{lbl} contains retired '0 synthetic oligo designs' or 'liability=...pct' phrasing")
            for banned in (
                "CHEMBL1201587", "ENST00000404917", "L_eff 65 -> 8", "v4.0 TSV", "gnomAD v4.0", "FcRn-attenuated",
                "96 bp upstream of rs12973192",
                "Responsive Step Cards", "Native Wrap", "Honest Multi-Cohort", "Explore -> Carbon",
                "CarbonALS", "Candidate Wiki", "(9 v3)", "Queued for Wave 2", "WAVE 2 REGISTRY",
                "Stream A", "Stream B", "5D liability=", "gene-liability=", "/100",
                "Figure 1", "Figure 2", "Figure 3", "Figure 4", "5. Primary Evidence",
                "1. Right Target", "3. Right Modality",
                "Translational Dossier Schema 3.0", "<footer", "more_in_JSON", "Quantitative Anchor:",
                "PMID:40349716", "PMID:37264228", "PMID:35197629", "D003", "D045", "Phase 3A",
                "fixing intake", "prior intake", "IL1RL1 — Cytosolic vs. ER",
                'font-size="9', 'font-size="10', 'font-size="11',
                "sp0;", "pm1_50", "pm2_25", "sub18_core_nonconstr", "Ex4-6_skip_",
                "!important", "hidden lg:block", "hidden lg:flex", "hidden lg:inline-block",
                "PRE-REGISTERED", "Pre-Registered Next Test", ">[[", "]]<",
                "ExploreALS v1.0", "ExploreALS v1.1", "0 synthetic oligo designs",
                "MIROCALS Ella", "incorporates into synaptic membranes", "spares UNC13A",
                "within DEVOTE", "DEVOTE 50 mg precedent", "normoxic FVC>=80%", "Ct>35", "Ct > 35",
                "PRISMA 2020", "GRADE Summary", "GRADE certainty", "0 Open Targets safety flags", "C9 phenoconv",
                "miss 60%–75% of top-quintile", "miss 60%-75% of top-quintile", "in rs12608932 A/A",
                "ASHA624_or_Cys311_Class", "SARM1 T-lock epistasis", "phenoconversion axis",
                "genotype-modular genotype-stratified",
                "OTS Coordinate", "W3C PROV", "from scratch",
                "BA9-01", "BA9-02", "BA9-03", "BA9-05", "BA9-06", "BA9-07", "BA9-08", "BA9-09", "BA9-10",
                "DROP_FROM_BUNDLE", "Sole GC-adjusted BA9", "HISTORICAL_BA9", "CANONICAL_21",
                "59-Candidate", "Verify in Tab 6", "Inspect in Tab 2", "3. Pathway Genes",
                "SELF_CORRECTION", "RELEASE_MILESTONE", "Self-Corrections",
                "PDB 4M7N", "PMID:36753453", "PMID:37124168",
                "Apilimod (CHEMBL1200798)", "PMX 205 (CHEMBL5653589)", "NCT04248465 N=382 PMID:41187881",
                "26 Arg/Lys", "AVI Phred=20.02", "chr7:44206385", "NCT04313166 terminated",
                "WashU & UMilan contributed 63 ALS", "CSF ~115 nM", "PMID:31892365",
                "Lykke et al.", "Renshaw", "7,862", "7861.6", "Cu_CNS=0.318",
                "assert_contrast_pair enforced", "in HERV-K+ ALS", "slowing vs historical controls",
                "Updated Nov 2026 (v1.2.4)", "Updated Nov 2026 (v1.2.6)", "Updated Nov 2026 (v1.2.8)", "Updated Nov 2026 (v1.2.9)", "ExploreALS v1.2",
                "Updated Nov 2026 (v1.3.0)", "ExploreALS v1.3", "202 / 202", "1. Triage Table (52)", "2. Candidate Reports (52)",
                "Updated Nov 2026 (v1.4.0)", "ExploreALS v1.4 ", "204 / 204", "1. Triage Table (53)", "2. Candidate Reports (53)",
                "Updated Nov 2026 (v1.5.0)", "ExploreALS v1.5 ",
                "Updated Nov 2026 (v1.6.0)", "ExploreALS v1.6 ",
                "Updated Nov 2026 (v2.0.0)", "ExploreALS v2.0 ",
                "Updated Nov 2026 (v2.1.0)", "ExploreALS v2.1 ", "SIR2501 CTR20253552", "CTR20253552 China ALS",
                "Updated Nov 2026 (v2.2.0)", "ExploreALS v2.2 ", "208 / 208", "1. Triage Table (55)", "2. Candidate Reports (55)",
                "Updated Nov 2026 (v2.3.0)", "ExploreALS v2.3 ",
                "Updated Dec 2026 (v2.4.0)", "ExploreALS v2.4 ", "210 / 210", "1. Triage Table (56)", "2. Candidate Reports (56)",
                "Updated Dec 2026 (v2.5.0)", "ExploreALS v2.5 ",
                "Updated Dec 2026 (v2.6.0)", "ExploreALS v2.6 ",
                "Updated Dec 2026 (v2.7.0)", "Updated Dec 2026 (v2.7.1)", "Updated Dec 2026 (v2.7.2)", "ExploreALS v2.7 ",
                "Updated Dec 2026 (v2.8.0)", "Updated Dec 2026 (v2.8.1)", "Updated Dec 2026 (v2.8.2)", "ExploreALS v2.8 ", "Updated Dec 2026 (v2.9.0)", "Updated Dec 2026 (v2.9.1)", "Updated Dec 2026 (v2.9.2)", "ExploreALS v2.9 ", "Updated Dec 2026 (v2.11.0)", "ExploreALS v2.11 ", "Updated Dec 2026 (v2.13.0)", "ExploreALS v2.13 ", "Updated Dec 2026 (v2.14.0)", "ExploreALS v2.14 ", "Updated Dec 2026 (v2.15.0)", "Updated Dec 2026 (v2.15.1)", "GUCY1A2 dominance (5.15x", "Motor-Neuron GC-2 Dominance", "Drop \u00b7 Falsified", "212 / 212", "216 / 216", "220 / 220", "1. Triage Table (57)", "2. Candidate Reports (57)", "1. Triage Table (59)", "2. Candidate Reports (59)", "1. Triage Table (61)", "2. Candidate Reports (61)",
                "MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING",
                "Owner-approved", "Option 1", "29 GRCh38", "10 Pass Clean", "65 pm0", "G-1 split",
                "Audited GRCh38", "programmatically audited", "Auditing provenance from",
                "199 / 199", "199 Evidence", "Phase 3 RAS-ALS",
                "Ryberg et al. 2003 J Neurochem", "deaths 49/175", "8.94x",
                "RESTORE-ALS", "sST2 intervention has ever been tested,",
                "Sarm1-/- lowered plasma pNfH", "Sarm1-/- lowered pNfH",
                "Zelic 2025 M1", "excluded as mouse", "Endothelial (-1.245", "concordant BORCS2/6/7 & NAE1/UBA3",
            ):
                if banned in htxt:
                    errors.append(f"Dossier Schema 3.0 regression in {lbl}: found banned string '{banned}'")
            req_anchors: list[str] = [
                f"ExploreALS v{cff_mm}" if cff_mm else "ExploreALS",
                "Ricardo Agoga", "ricardo.agoga@proton.me", "github.com/helloimra/ExploreALS",
                "Not Medical Advice", "AI-Assisted Methodology",
                "Sort: Translational Priority Rank", "Sort: Genetic &amp; Pathology Evidence", "Sort: Clinical &amp; Patent Whitespace", 'id="p-ws"',
                "Human RCT / Genetics", "Human Cohort / PK-PD",
                "In Vitro / 3D or Small-N", "Model / Heuristic Prior", "BioVendor",
                "AF-Q7L622-F1", "NIH GTEx (v8 / v10)", "N/A (SOC / PD Benchmark)", "Rank &amp; Triage Key:", "Study Categories:",
                f"{n_stat_cur} / {n_stat_cur}",
                *(ur["update_id"].strip() for ur in upd_rows_cur if ur.get("update_id", "").strip()),
                "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
                "Human ALS Genetics: Mendelian &amp; GWAS (9)",
                "TDP-43 Cryptic Splicing &amp; Polyadenylation (17)",
                "Antemortem CSF Proteomics &amp; Physiology (6)",
                "Patient iPSC-MN Phenotypic Screen (11)",
                "CHEMBL1201438", "ENST00000311734.6", "102343270-102346100(+)", "LOEUF = 1.143",
                "LOEUF = 0.258", "LOEUF = 0.344", "LOEUF = 0.261", "107 bp upstream of rs12973192",
                "Primary Evidence &amp; Reproducibility Table", "Right Target", "Right Modality & Exposure",
                "const DATA_NYGC_META =", "const DATA_FUNNEL =", "const DATA_DROPS =", "const DATA_SUM =",
                "const DATA_LENSES =", "const DATA_CONTRASTS =", "const DATA_TRIALS =", "const DATA_INTL_TRIALS =",
                "const DATA_RUNS =", "const DATA_DATASETS =", "const DATA_FORMULAS =", "const DATA_OVERLAP =",
                f"1. Triage Table ({len(port_rows)})", f"2. Candidate Reports ({len(port_rows)})",
                f"3. Splice Windows ({len(cis_rows)})", "5. Replication", 'id="tab-btn-trials"', 'id="view-trials"', 'id="rep-dag-box"', 'id="sandbox-drawer"',
                "Subunit &amp; Selectivity", f"{n_stat_cur} / {n_stat_cur} (100%) 64-char SHA-256",
                "Monograph &rarr;", "Dossier &rarr;", "Structured Triage Dossier",
                "Methodology &amp; Decision Guide", "GENCODE v46 Off-Target Alignment Screen", "Therapeutic Modality",
                "https://alphafold.ebi.ac.uk/entry/", "https://www.informatics.jax.org/marker/MGI:",
                "PMID:40354799", "PMID:37267913", "'EALS-016':'ENSG00000118564'", "'EALS-053':'ENSG00000164430'",
                "'EALS-054':'ENSG00000172890'", "'EALS-055':'ENSG00000055163'", "'EALS-056':'ENSG00000168259'", "'EALS-057':'ENSG00000160226'", "'EALS-058':'ENSG00000183735'", "'EALS-059':'ENSG00000156113'", "'EALS-060':'ENSG00000077080'", "'EALS-061':'ENSG00000171105'", "'EALS-062':'ENSG00000127419'", "FLAGSHIP-EALS-030",
                "resolveCandidateId", "matchCandidateQuery",
                "Secreted Decoy sST2 vs. Membrane ST2L", 'role="tabpanel"',
                "md:grid-cols-[268px_minmax(0,1fr)]",
                'id="d-aside"', 'id="d-slice-bar"', 'id="d-lens"', 'id="p-lens-bar"', 'id="home-contrasts-strip"',
                'id="tab-btn-home"', 'id="view-home"', 'id="tab-btn-updates"', 'id="view-updates"',
                "const DATA_UPDATES =", "const DATA_RELEASE_META =", "Living Research Log",
                f"6. Research Log ({len(upd_rows_cur)})", "What&apos;s New", "DETAILED FINDINGS", "PORTFOLIO &amp; NEXT-STEP IMPACT",
                "GO CRITERIA (ADVANCE THRESHOLDS)", "NO-GO CRITERIA (STOPPING THRESHOLDS)",
            ]
            if cff_ver and cff_month_year:
                req_anchors.append(f"Updated {cff_month_year} (v{cff_ver})")
            tr_ct = _extract_inline_json(htxt, "DATA_TRIALS")
            tr_intl = _extract_inline_json(htxt, "DATA_INTL_TRIALS")
            if isinstance(tr_ct, list) and isinstance(tr_intl, list):
                n_tr_tot = len(tr_ct) + len(tr_intl)
                req_anchors.append(f"4. Clinical Trials ({n_tr_tot})")
                if is_public_export:
                    req_anchors.append(f"{n_tr_tot} Verified Clinical Trials")
            for req_str in req_anchors:
                if req_str not in htxt:
                    errors.append(f"Dossier Schema 3.0 missing verified anchor '{req_str}' in {lbl}")
            m_leg = SITE_LEGACY_ID_OR_ALIAS_RE.search(SITE_WORK_PATH_RE.sub("", htxt))
            if m_leg:
                errors.append(f"{lbl} contains residual legacy candidate ID or alias token '{m_leg.group(0)}'")
            clean_for_jargon = SITE_WORK_PATH_RE.sub("", htxt)
            if not is_public_export:
                clean_for_jargon = clean_for_jargon.replace("CARBON_ALS_INTERACTIVE_EXPLORER.html", "")
            m_jarg = SITE_INTERNAL_JARGON_RE.search(clean_for_jargon)
            if m_jarg:
                errors.append(f"{lbl} contains internal build/process nomenclature '{m_jarg.group(0)}'")
            if f"version:'{cff_ver}'" not in htxt or exp_json_bundle not in htxt:
                errors.append(f"{lbl} exportRegistryBlob('json_all') out of sync with CITATION.cff ({cff_ver} / {exp_json_bundle})")
            m_dup = SELF_DUP_ACC_RE.search(htxt)
            if m_dup:
                errors.append(f"{lbl} contains duplicate accession token '{m_dup.group(0)}'")
            m_emd = SITE_EMDASH_RE.search(htxt)
            if m_emd:
                errors.append(f"{lbl} contains disallowed em-dash token '{m_emd.group(0)}'")
            m_bpdb = SITE_BAD_PDB_RE.search(htxt)
            if m_bpdb:
                errors.append(f"{lbl} contains malformed non-numeric all-caps PDB token '{m_bpdb.group(0)}'")
            m_dsum = re.search(r"^const DATA_SUM = (\{.*\});$", htxt, re.M)
            if m_dsum:
                dsum_obj = json.loads(m_dsum.group(1))
                for d_cid, d_entry in dsum_obj.items():
                    d_blob = json.dumps(d_entry)
                    m_st = STALE_RANK_DENOM_RE.search(d_blob)
                    if m_st:
                        errors.append(f"{lbl} DATA_SUM[{d_cid}] contains stale rank denominator '{m_st.group(0)}'")
                    if d_cid in liv_acc_ids:
                        if len(d_entry.get("sub", "")) > 90:
                            errors.append(f"{lbl} DATA_SUM[{d_cid}].sub exceeds 90 chars ({len(d_entry['sub'])})")
                        m_bf = BARE_MAJIQ_FDR_RE.search(d_blob)
                        if m_bf:
                            errors.append(f"{lbl} DATA_SUM[{d_cid}] uses bare unquoted MAJIQ FDR= ('{m_bf.group(0)[:60]}')")
            m_dds = re.search(r"^const DATA_DATASETS = (\[.*\]);$", htxt, re.M)
            if m_dds:
                dds_obj = json.loads(m_dds.group(1))
                for liv_id in sorted(liv_acc_ids):
                    n_linked = sum(1 for d in dds_obj if liv_id in d.get("cands", ""))
                    if n_linked < 2:
                        errors.append(f"{lbl} DATA_DATASETS links living candidate {liv_id} to only {n_linked} dataset(s) (expected >=2)")
            errors.extend(check_rendered_prose_and_tier4_integrity(htxt, lbl))
            prior_p_ovs: dict[str, dict] = {}
            for _ov_src in (V21_PORTFOLIO_CELL_OVERRIDES, V22_PORTFOLIO_CELL_OVERRIDES, V23_PORTFOLIO_CELL_OVERRIDES, V24_PORTFOLIO_CELL_OVERRIDES, V25_PORTFOLIO_CELL_OVERRIDES, V26_PORTFOLIO_CELL_OVERRIDES, V27_PORTFOLIO_CELL_OVERRIDES, V271_PORTFOLIO_CELL_OVERRIDES, V272_PORTFOLIO_CELL_OVERRIDES):
                for _k, _v in _ov_src.items():
                    prior_p_ovs[_k] = {**prior_p_ovs.get(_k, {}), **_v}
            src_anchors: dict[str, str] = {}
            for _src_k, _src_v in dec_map.items():
                src_anchors[_src_k] = " ".join(
                    [_src_v.get("factual_justification", ""), rd_map.get(_src_k, {}).get("phase3a_safety_or_generalization_gate", "")]
                )
            for _src_k, _src_v in p3b_map.items():
                src_anchors[_src_k] = _src_v.get("factual_justification", "")
            for _src_k, _src_v in liv_map.items():
                src_anchors[_src_k] = _src_v.get("factual_justification", "")
            errors.extend(
                check_portfolio_override_dossier_parity(
                    htxt, V280_PORTFOLIO_CELL_OVERRIDES, prior_p_ovs, src_anchors, lbl
                )
            )
            prior_p_ovs_v212 = {**prior_p_ovs}
            for _ov_src2 in (V280_PORTFOLIO_CELL_OVERRIDES, V2110_PORTFOLIO_CELL_OVERRIDES):
                for _k2, _v2 in _ov_src2.items():
                    prior_p_ovs_v212[_k2] = {**prior_p_ovs_v212.get(_k2, {}), **_v2}
            errors.extend(
                check_portfolio_override_dossier_parity(
                    htxt, V2120_PORTFOLIO_CELL_OVERRIDES, prior_p_ovs_v212, src_anchors, lbl
                )
            )
            errors.extend(
                check_portfolio_override_dossier_parity(
                    htxt, V2160_PORTFOLIO_CELL_OVERRIDES, prior_p_ovs_v212, src_anchors, lbl
                )
            )
            prior_p_ovs_v217 = {**prior_p_ovs_v212}
            for _k7, _v7 in V2160_PORTFOLIO_CELL_OVERRIDES.items():
                prior_p_ovs_v217[_k7] = {**prior_p_ovs_v217.get(_k7, {}), **_v7}
            errors.extend(
                check_portfolio_override_dossier_parity(
                    htxt, V2170_PORTFOLIO_CELL_OVERRIDES, prior_p_ovs_v217, src_anchors, lbl
                )
            )
            import importlib as _imp_ov

            _b01_mod = _imp_ov.import_module("01_build_phase4_unified_portfolio")
            _ov_chain = getattr(_b01_mod, "PORTFOLIO_OVERRIDE_CHAIN", ())
            _mono_map_cur = {
                p.stem: p.read_text(encoding="utf-8")
                for p in (gh_mono_htmls if is_public_export else mono_htmls)
                if p.is_file()
            }
            _cum_ov: dict[str, dict] = {}
            for _ov_tag, _ov_map in _ov_chain:
                if _ver_tag_tuple(_ov_tag) >= (2, 19, 2):
                    errors.extend(
                        check_portfolio_override_dossier_parity(
                            htxt,
                            _ov_map,
                            _cum_ov,
                            src_anchors,
                            lbl,
                            include_dois=True,
                            check_monographs=True,
                            monograph_htmls=_mono_map_cur,
                        )
                    )
                    errors.extend(
                        check_override_affected_ids_parity(_ov_tag, _ov_map, upd_rows_cur)
                    )
                for _ck, _cv in _ov_map.items():
                    _lck = accession_to_legacy(_ck) if str(_ck).startswith("EALS-") else str(_ck)
                    _cum_ov[_lck] = {**_cum_ov.get(_lck, {}), **_cv}
            errors.extend(check_hurdle_token_coverage(htxt, port_rows, lbl))
            errors.extend(check_modality_and_next_test_js_rendering(htxt, lbl))
            errors.extend(check_active_portfolio_tier_prose_parity(port_rows, lbl=f"phase4_unified_portfolio.csv@{lbl}"))

        errors.extend(check_manifest_and_run_chronology(carbon_root, load_csv_fn))
        errors.extend(check_src_pyproject_dependency_parity(carbon_root))
        upd_rows_all = load_csv_fn("living_evidence_updates.csv")
        ds_rows_all = load_csv_fn("datasets_manifest.csv")
        run_rows_all = load_csv_fn("analysis_runs.csv")
        for upd_r in upd_rows_all:
            uid = upd_r.get("update_id", "?")
            for col_k, col_v in upd_r.items():
                if "\n" in str(col_v) or "\r" in str(col_v):
                    errors.append(f"living_evidence_updates.csv {uid}.{col_k} contains embedded newline")
                m_usd = SELF_DUP_ACC_RE.search(str(col_v))
                if m_usd:
                    errors.append(f"living_evidence_updates.csv {uid}.{col_k} contains duplicate accession '{m_usd.group(0)}'")
        synth_txt_opt = synth_md.read_text(encoding="utf-8") if (mode == "full" and synth_md.is_file()) else None
        ver_parts = cff_ver.split(".")
        exp_ver_short = f"v{ver_parts[0]}.{ver_parts[1]}" if len(ver_parts) >= 2 else None
        v24_live_anchors = [
            {"label": "UPD06_adore_p", "kind": "signed_float", "regex": r"ALSFRS-R\s+endpoint\s+\(LSM\s+diff\s+\+0\.78,\s+95%\s+CI\s+-1\.44\s+to\s+\+3\.00,\s+p=([0-9.]+)\)", "expected": 0.49, "tol": 0.005},
            {"label": "UPD06_fosig_120", "kind": "signed_float", "regex": r"120\s+mg\s+ratio\s+([0-9.]+)", "expected": 1.092, "tol": 0.001},
            {"label": "UPD06_fosig_240", "kind": "signed_float", "regex": r"240\s+mg\s+ratio\s+([0-9.]+)", "expected": 1.073, "tol": 0.001},
            {"label": "UPD06_triggers_0_26", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+portfolio\s+tier\s+or\s+decision\s+triggers", "expected_num": 0, "expected_den": 26},
            {"label": "UPD05_tmt_r", "kind": "signed_float", "regex": r"r\(CSF\s+albumin,\s+BCSFB\s+PC1\)\s+to\s+([0-9.]+)", "expected": 0.0903, "tol": 0.001},
            {"label": "UPD04_ruvg_null", "kind": "signed_float", "regex": r"to\s+null\s+\(r=([+-]?[0-9.]+)", "expected": 0.0438, "tol": 0.001},
            {"label": "UPD01_bag6_cns", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+CNS\s+tissues\s+replicated", "expected_num": 0, "expected_den": 5},
        ]
        if mode == "full":
            _audit_explorer_html(explorer_html, is_public_export=False)
            if explorer_html.is_file():
                exp_idx_txt = explorer_html.read_text(encoding="utf-8")
                errors.extend(
                    check_cross_surface_numeric_drift(
                        port_rows=port_rows,
                        cis_rows=cis_rows,
                        upd_rows=upd_rows_all,
                        ds_rows=ds_rows_all,
                        run_rows=run_rows_all,
                        idx_html=exp_idx_txt,
                        monograph_htmls={p.stem: p.read_text(encoding="utf-8") for p in mono_htmls},
                        lbl=explorer_html.relative_to(carbon_root).as_posix(),
                        synth_text=synth_txt_opt,
                        exp_ver_short=exp_ver_short,
                    )
                )
        _audit_explorer_html(gh_docs / "index.html", is_public_export=True)
        if (gh_docs / "index.html").is_file():
            gh_idx_txt = (gh_docs / "index.html").read_text(encoding="utf-8")
            errors.extend(
                check_cross_surface_numeric_drift(
                    port_rows=port_rows,
                    cis_rows=cis_rows,
                    upd_rows=upd_rows_all,
                    ds_rows=ds_rows_all,
                    run_rows=run_rows_all,
                    idx_html=gh_idx_txt,
                    monograph_htmls={p.stem: p.read_text(encoding="utf-8") for p in gh_mono_htmls},
                    lbl=(gh_docs / "index.html").relative_to(carbon_root).as_posix(),
                    synth_text=synth_txt_opt,
                    exp_ver_short=exp_ver_short,
                )
            )
            dupd_live = _extract_inline_json(gh_idx_txt, "DATA_UPDATES") or []
            v24_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")).startswith("UPD-2026-12-01-")])
            errors.extend(check_signed_stat_and_denom_concordance(v24_blob, v24_live_anchors))
            v25_live_anchors = [
                {"label": "UPD12_cfap_beta", "kind": "signed_float", "regex": r"rs75087725\s+\(p\.V58L,\s+beta=([+-]?[0-9.]+)", "expected": 0.4179, "tol": 0.0005},
                {"label": "UPD12_cfap_or", "kind": "signed_float", "regex": r"pLoF\s+burden\s+\(OR=([0-9.]+)", "expected": 7.17, "tol": 0.01},
                {"label": "UPD11_trials_192", "kind": "exact_int", "regex": r"(\d+)\s+verified\s+(?:NCTs|trials)", "expected": 192},
                {"label": "UPD10_glia_228_331", "kind": "fraction", "regex": r"(?:donor-level|donor\s+prevalence)\s+\((\d+)/(\d+)\)", "expected_num": 228, "expected_den": 331},
                {"label": "UPD09_nlr_beta", "kind": "signed_float", "regex": r"Neutrophil-to-lymphocyte\s+ratio\s+rises\s+\(beta=([+-]?[0-9.]+)", "expected": 0.503, "tol": 0.002},
                {"label": "UPD09_cfdna_0_24874", "kind": "fraction", "regex": r"yields\s+(\d+)/([0-9,]+)\s+Welch\s+FDR\s+hits", "expected_num": 0, "expected_den": 24874},
                {"label": "UPD07_mirocals_dmax", "kind": "exact_int", "regex": r"150\s+interim\s+and\s+(\d+)\s+final\s+deaths", "expected": 249},
                {"label": "UPD07_sarm1_iut_nt", "kind": "exact_int", "regex": r"exact-t\s+N=(\d+)\s+total\s+enrolled", "expected": 152},
            ]
            v25_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")).startswith("UPD-2026-12-03-")])
            errors.extend(check_signed_stat_and_denom_concordance(v25_blob, v25_live_anchors))
            v26_live_anchors = [
                {"label": "UPD26_09_trials_208", "kind": "exact_int", "regex": r"192\s+to\s+(\d+)\s+(?:trials|ClinicalTrials\.gov)", "expected": 208},
                {"label": "UPD26_08_22sa_s314", "kind": "signed_float", "regex": r"open\s+inner\s+gate\s+S314\s+([0-9.]+)\s+(?:A|\\u00c5|\u00c5)", "expected": 9.91, "tol": 0.01},
                {"label": "UPD26_08_22sb_s314", "kind": "signed_float", "regex": r"closed\s+gate\s+S314\s+([0-9.]+)\s+(?:A|\\u00c5|\u00c5)", "expected": 3.86, "tol": 0.01},
                {"label": "UPD26_08_kcnq2_excn_delta", "kind": "signed_float", "regex": r"partner\s+ratio\s+delta=([+-]?[0-9.]+)", "expected": 0.0612, "tol": 0.0005},
                {"label": "UPD26_07_sarm1_L73", "kind": "exact_int", "regex": r"equilibrium\s+L=(\d+)", "expected": 73},
                {"label": "UPD26_06_g2e3_sqtl", "kind": "signed_float", "regex": r"G2E3\s+sQTL\s+\(([0-9.]+)\)", "expected": 0.951, "tol": 0.002},
                {"label": "UPD26_06_scfd1_eqtl", "kind": "signed_float", "regex": r"SCFD1\s+eQTL\s+\(([0-9.]+)\)", "expected": 0.932, "tol": 0.002},
                {"label": "UPD26_05_rd8_19_24", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+pure\s+ioGN\s+rep4", "expected_num": 19, "expected_den": 24},
                {"label": "UPD26_04_aso_0_9073", "kind": "fraction", "regex": r"(\d+)/([0-9,]+)\s+proteins\s+clear\s+(?:Benjamini-Hochberg\s+|BH-)FDR", "expected_num": 0, "expected_den": 9073},
                {"label": "UPD26_03_finngen_10_11", "kind": "fraction", "regex": r"van\s+Rheenen\s+2021\s+directional\s+sign\s+replicates\s+(\d+)/(\d+)", "expected_num": 10, "expected_den": 11},
                {"label": "UPD26_02_nfl_40_2", "kind": "signed_float", "regex": r"([0-9.]+)%\s+of\s+consecutive\s+ALS\s+(?:serum|blood)\s+NfL", "expected": 40.2, "tol": 0.1},
                {"label": "UPD26_01_ovl_15", "kind": "exact_int", "regex": r"14\s+to\s+(\d+)\s+(?:clusters|donor)", "expected": 15},
            ]
            v26_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")).startswith("UPD-2026-12-04-")])
            errors.extend(check_signed_stat_and_denom_concordance(v26_blob, v26_live_anchors))
            v27_live_anchors = [
                {"label": "UPD27_10_trials_226", "kind": "exact_int", "regex": r"208\s+to\s+(\d+)\s+(?:verified\s+NCTs|enrolled)", "expected": 226},
                {"label": "UPD27_09_screen_0_5", "kind": "fraction", "regex": r"returned\s+(\d+)/(\d+)\s+unconditional", "expected_num": 0, "expected_den": 5},
                {"label": "UPD27_08_drip_9947", "kind": "signed_float", "regex": r"([0-9.]+)%\s+ablation\s+in\s+matched\s+iPSC", "expected": 99.47, "tol": 0.02},
                {"label": "UPD27_07_copath_393", "kind": "signed_float", "regex": r"inflation\s+at\s+([+-]?[0-9.]+)%\s+\(14%\s+amyloid-beta", "expected": 39.3, "tol": 0.1},
                {"label": "UPD27_06_ovl_16", "kind": "exact_int", "regex": r"to\s+(\d+)\s+clusters\s+\(OVL_NEALS_CSF\)", "expected": 16},
                {"label": "UPD27_05_g2e3_0_6", "kind": "fraction", "regex": r"detected\s+in\s+(\d+)/(\d+)\s+untargeted\s+shotgun", "expected_num": 0, "expected_den": 6},
                {"label": "UPD27_04_ndev_12_120", "kind": "fraction", "regex": r"only\s+(\d+)/(\d+)\s+modeled\s+assay\s+scenarios", "expected_num": 12, "expected_den": 120},
                {"label": "UPD27_04_cation_8536", "kind": "signed_float", "regex": r"([0-9.]+):1\s+divalent-cation\s+margin", "expected": 8.536, "tol": 0.005},
                {"label": "UPD27_03_bexi_1632", "kind": "signed_float", "regex": r"median\s+([0-9.]+)\s+h\s+full-curve\s+dwell", "expected": 163.2, "tol": 0.1},
                {"label": "UPD27_02_sarm1_fdr", "kind": "signed_float", "regex": r"initial\s+cis-eQTL\s+FDR\s+threshold\s+\(q=([0-9.]+)", "expected": 0.2099, "tol": 0.0005},
                {"label": "UPD27_02_cd247_h4", "kind": "signed_float", "regex": r"CD247\s+colocalization\s+is\s+null\s+\(PP\.H4=([0-9.]+)", "expected": 0.07755, "tol": 0.0002},
                {"label": "UPD27_01_errata_744", "kind": "exact_int", "regex": r"across\s+all\s+(\d+)\s+unique\s+citations", "expected": 744},
            ]
            v27_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")).startswith("UPD-2026-12-05-")])
            errors.extend(check_signed_stat_and_denom_concordance(v27_blob, v27_live_anchors))
            v272_live_anchors = [
                {"label": "UPD272_13_pmids_836", "kind": "exact_int", "regex": r"830\s+to\s+(\d+)\s+PMIDs", "expected": 836},
                {"label": "UPD272_13_watches_0_10", "kind": "fraction", "regex": r"\((\d+)/(\d+)\s+clear\s+single-gene", "expected_num": 0, "expected_den": 10},
                {"label": "UPD272_12_tgsh_f", "kind": "signed_float", "regex": r"total\s+GSH\s+F=([0-9.]+)", "expected": 9.582, "tol": 0.002},
                {"label": "UPD272_12_hc_gssg_gsh", "kind": "signed_float", "regex": r"GSSG/GSH=([0-9.]+)", "expected": 1.60, "tol": 0.01},
                {"label": "UPD272_11_ovl_17", "kind": "exact_int", "regex": r"16\s+to\s+(\d+)\s+Groups", "expected": 17},
                {"label": "UPD272_11_stmn2_hc3", "kind": "signed_float", "regex": r"covariate\s+adjustment\s+\(([+-]?[0-9.]+),\s+robust\s+HC3", "expected": 0.2482, "tol": 0.0005},
                {"label": "UPD272_10_gpnmb_tmt", "kind": "signed_float", "regex": r"GPNMB\s+rises\s+([0-9.]+)x\s+by\s+TMT-MS3", "expected": 4.62, "tol": 0.01},
                {"label": "UPD272_10_ptprt_w16", "kind": "signed_float", "regex": r"to\s+([+-]?[0-9.]+)%\s+Week\s+16", "expected": -47.04, "tol": 0.02},
                {"label": "UPD272_09_celf5_1_14", "kind": "fraction", "regex": r"sole\s+\((\d+)/(\d+)\)\s+TDP-43\s+splicing\s+target", "expected_num": 1, "expected_den": 14},
            ]
            v272_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")) in {f"UPD-2026-12-07-{i:02d}" for i in range(9, 14)}])
            errors.extend(check_signed_stat_and_denom_concordance(v272_blob, v272_live_anchors))
            v280_live_anchors = [
                {"label": "UPD280_08_pmids_863", "kind": "exact_int", "regex": r"Citation\s+Ledger\s+\((\d+)\s+PMIDs", "expected": 863},
                {"label": "UPD280_08_ovl_18", "kind": "exact_int", "regex": r"17\s+to\s+(\d+)\s+Clusters", "expected": 18},
                {"label": "UPD280_07_phewas_10", "kind": "exact_int", "regex": r"(\d+)\s+clean\s+harmonized\s+eQTL/pQTL\s+sign-chains", "expected": 10},
                {"label": "UPD280_07_il2rb_6", "kind": "exact_int", "regex": r"(\d+)\s+IL2RB\s+\(EALS-031\)\s+on-target\s+risks", "expected": 6},
                {"label": "UPD280_06_novel_eu_5", "kind": "exact_int", "regex": r"and\s+(\d+)\s+genuinely\s+novel\s+EU\s+CTIS\s+programs", "expected": 5},
                {"label": "UPD280_05_offport_0_17", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+clear\s+portfolio\s+addition\s+criteria", "expected_num": 0, "expected_den": 17},
                {"label": "UPD280_05_mvp_92_110", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+\(83\.6%\)\s+exploratory\s+ALS\s+GWAS\s+leads", "expected_num": 92, "expected_den": 110},
                {"label": "UPD280_04_eclip_6_12", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+host\s+genes\s+are\s+unexpressed/untested", "expected_num": 6, "expected_den": 12},
                {"label": "UPD280_03_scfd1_neg1026", "kind": "signed_float", "regex": r"catastrophic\s+SCFD1\s+lethality\s+\(([+-]?[0-9.]+)\)", "expected": -10.2624, "tol": 0.0005},
                {"label": "UPD280_03_tyk2_lfc", "kind": "signed_float", "regex": r"(?:lfc|log2FC)=([+-]?[0-9.]+),\s+q=1\.89e-08", "expected": -0.9255, "tol": 0.0005},
                {"label": "UPD280_02_c1qb_beta", "kind": "signed_float", "regex": r"C1QB\s+\(beta=([+-]?[0-9.]+)", "expected": 1.1735, "tol": 0.0005},
                {"label": "UPD280_01_24vk_open", "kind": "signed_float", "regex": r"24VK\s+CLM142\+PIP2\s+([0-9.]+)\s+(?:A|\\u00c5|\u00c5)", "expected": 8.399, "tol": 0.002},
                {"label": "UPD280_01_cgas_mpo", "kind": "signed_float", "regex": r"Wager\s+(?:CNS\s+MPO\s+)?v1=([0-9.]+)\s+vs\s+active-site", "expected": 2.287, "tol": 0.002},
            ]
            v280_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")) in {f"UPD-2026-12-10-{i:02d}" for i in range(1, 9)}])
            errors.extend(check_signed_stat_and_denom_concordance(v280_blob, v280_live_anchors))
            v281_live_anchors = [
                {"label": "UPD281_09_ncts_228", "kind": "exact_int", "regex": r"226\s+to\s+(\d+)\s+NCTs", "expected": 228},
                {"label": "UPD281_09_pmids_869", "kind": "exact_int", "regex": r"citation\s+lock\s+to\s+(\d+)\s+PMIDs", "expected": 869},
                {"label": "UPD281_09_poly_gp", "kind": "signed_float", "regex": r"CSF\s+poly\(GP\)\s+median\s+([+-]?[0-9.]+)%", "expected": -27.93, "tol": 0.02},
                {"label": "UPD281_09_dropout_439", "kind": "signed_float", "regex": r"had\s+([0-9.]+)%\s+dropout", "expected": 43.9, "tol": 0.1},
                {"label": "UPD281_09_csf_0740", "kind": "signed_float", "regex": r"CSF\s+was\s+95\.6\s+ng/mL\s+\(([0-9.]+)\s+uM", "expected": 0.740, "tol": 0.002},
                {"label": "UPD281_09_gap_6755", "kind": "exact_int", "regex": r"([0-9,]+)-fold\s+below\s+Zu\s+2020", "expected": 6755},
                {"label": "UPD281_09_bye_84_107", "kind": "fraction", "regex": r"metformin\s+#(\d+)/(\d+)", "expected_num": 84, "expected_den": 107},
                {"label": "UPD281_09_mci_or", "kind": "signed_float", "regex": r"Complex\s+I\s+risk\s+\(OR=([0-9.]+)", "expected": 1.83, "tol": 0.01},
            ]
            v281_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")) == "UPD-2026-12-10-09"])
            errors.extend(check_signed_stat_and_denom_concordance(v281_blob, v281_live_anchors))
            v282_live_anchors = [
                {"label": "UPD282_10_stmn2_psms_11", "kind": "exact_int", "regex": r"yields\s+(\d+)\s+direct\s+MS2\s+PSMs", "expected": 11},
                {"label": "UPD282_10_stmn2_log2fc", "kind": "signed_float", "regex": r"log2FC=([+-]?[0-9.]+),\s*p=0\.937", "expected": -0.060, "tol": 0.002},
                {"label": "UPD282_11_ptprt_nmd_866", "kind": "signed_float", "regex": r"from\s+17\.4%[^%]+to\s+([0-9.]+)%", "expected": 86.6, "tol": 0.1},
                {"label": "UPD282_11_g2e3_rna_up", "kind": "signed_float", "regex": r"Brown\s+MOESM12\s+([+-]?[0-9.]+),\s*(?:padj|adjusted\s+p)=0\.0193", "expected": 0.282, "tol": 0.002},
                {"label": "UPD282_12_vha_n_370", "kind": "exact_int", "regex": r"Table\s+S2,\s*n=(\d+)", "expected": 370},
                {"label": "UPD282_12_vha_hr_093", "kind": "signed_float", "regex": r"null\s+survival\s+\(HR=([0-9.]+),\s*95%\s*CI\s*0\.78-1\.10", "expected": 0.93, "tol": 0.01},
                {"label": "UPD282_12_chmp7_pct", "kind": "signed_float", "regex": r"cell\s+count\s+([+-]?[0-9.]+)%", "expected": -47.30, "tol": 0.05},
                {"label": "UPD282_13_pmids_874", "kind": "exact_int", "regex": r"\((\d+)\s+PMIDs,\s*736\s+DOIs", "expected": 874},
                {"label": "UPD282_13_ythdc1_l5", "kind": "signed_float", "regex": r"L5\s+excitatory\s+\(([+-]?[0-9.]+)\s+log2CPM", "expected": -0.108, "tol": 0.002},
            ]
            v282_blob = json.dumps([u for u in dupd_live if str(u.get("id", "")) in {f"UPD-2026-12-10-{i:02d}" for i in range(10, 14)}])
            errors.extend(check_signed_stat_and_denom_concordance(v282_blob, v282_live_anchors))

        exp_pilot_files = {
            f"{r['accession_id']}.html"
            for r in port_rows
            if r["scientific_actionability_tier"] in {"TIER_1_ACTIONABLE_NOW", "TIER_2_FOCUSED_GATE_FIRST"}
            or r["accession_id"] in {"EALS-007", "EALS-034", "EALS-037"}
        }
        if mode == "full":
            if {p.name for p in mono_htmls} != exp_pilot_files:
                errors.append(f"reports/monographs/*.html set ({sorted(p.name for p in mono_htmls)}) != expected 8 EALS pages ({sorted(exp_pilot_files)})")
            if (carbon_root / "reports" / "wiki").exists():
                errors.append("Stale reports/wiki directory still exists (renamed to reports/monographs)")
            for wfp in mono_htmls:
                wtxt = wfp.read_text(encoding="utf-8")
                if not _has_valid_stamp(wtxt) or "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js" not in wtxt:
                    errors.append(f"reports/monographs/{wfp.name} missing SHA-12 concordance stamp or allowlisted Tailwind")
                if "/100" in wtxt or "!important" in wtxt or "<style>:where(.hidden){display:none}" not in wtxt or "wiki" in wtxt.lower():
                    errors.append(f"reports/monographs/{wfp.name} contains /100, !important, or residual 'wiki' leak")
                if EXPLORE_LEAK_RE.search(wtxt) or SITE_LEGACY_ID_OR_ALIAS_RE.search(SITE_WORK_PATH_RE.sub("", wtxt)):
                    errors.append(f"reports/monographs/{wfp.name} contains ExploreALS or residual legacy ID/alias leak")
                if SITE_EMDASH_RE.search(wtxt):
                    errors.append(f"reports/monographs/{wfp.name} contains disallowed em-dash token")
                if SITE_BAD_PDB_RE.search(wtxt):
                    errors.append(f"reports/monographs/{wfp.name} contains malformed non-numeric all-caps PDB token")
        if {p.name for p in gh_mono_htmls} != exp_pilot_files:
            errors.append(f"{gh_mono_dir.relative_to(carbon_root).as_posix()}/*.html set ({sorted(p.name for p in gh_mono_htmls)}) != expected 8 EALS pages")
        for gfp in gh_mono_htmls:
            gtxt = gfp.read_text(encoding="utf-8")
            if not _has_valid_stamp(gtxt) or "gstatic.com" in gtxt or "window.PUBLIC_WEB_EXPORT=true" not in gtxt:
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} missing SHA-12 stamp or fails zero-CDN guard")
            if "/100" in gtxt or "!important" in gtxt or "wiki" in gtxt.lower() or EXPLORE_LEAK_RE.search(gtxt) or SITE_LEGACY_ID_OR_ALIAS_RE.search(SITE_WORK_PATH_RE.sub("", gtxt)):
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains /100, !important, residual 'wiki', Explore->, or legacy ID/alias leak")
            m_gjarg = SITE_INTERNAL_JARGON_RE.search(SITE_WORK_PATH_RE.sub("", gtxt))
            if m_gjarg:
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains internal build/process nomenclature '{m_gjarg.group(0)}'")
            if SITE_EMDASH_RE.search(gtxt):
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains disallowed em-dash token")
            if SITE_BAD_PDB_RE.search(gtxt):
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains malformed non-numeric all-caps PDB token")
            if re.search(r"(?<!\.)\./index\.html#", gtxt):
                errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains broken ./index.html# link (must use ../index.html#)")
            for m_ban in ("29 GRCh38", "Owner-approved", "65 pm0"):
                if m_ban in gtxt:
                    errors.append(f"{gfp.relative_to(carbon_root).as_posix()} contains banned string '{m_ban}'")
        gh_readme = gh_docs.parent / "README.md"
        if gh_readme.is_file() and SITE_EMDASH_RE.search(gh_readme.read_text(encoding="utf-8")):
            errors.append(f"{gh_readme.relative_to(carbon_root).as_posix()} contains disallowed em-dash token")
        if gh_readme.is_file():
            latest_tag = str(upd_rows_all[0]["release_tag"]).strip().lstrip("v") if upd_rows_all else cff_ver
            trials_fp = reg_dir / "clinical_trials_ledger.csv"
            n_trials_cur = len(load_csv_fn("clinical_trials_ledger.csv")) if trials_fp.is_file() else 0
            ovl_fp = reg_dir / "cohort_overlap_map.csv"
            n_ovl_cur = len(load_csv_fn("cohort_overlap_map.csv")) if ovl_fp.is_file() else 0
            errors.extend(
                check_public_doc_release_parity(
                    gh_docs.parent,
                    expected_version=latest_tag,
                    n_port=len(port_rows),
                    n_cis=len(cis_rows),
                    n_ds=len(ds_rows_all),
                    n_ovl=n_ovl_cur,
                    n_upd=len(upd_rows_all),
                    n_trials=n_trials_cur,
                    port_rows=port_rows,
                )
            )
        gh_idx = gh_docs / "index.html"
        if gh_idx.is_file():
            errors.extend(check_explorer_js_update_citation_conservation(gh_idx))
            gh_idx_full = gh_idx.read_text(encoding="utf-8")
            errors.extend(check_glossary_tooltip_collisions(gh_idx_full, gh_idx.relative_to(carbon_root).as_posix()))
            errors.extend(check_cross_surface_governance_sync(port_rows, gh_idx_full, gh_idx.relative_to(carbon_root).as_posix()))
        errors.extend(check_python_syntax_warnings(carbon_root))
        errors.extend(check_exported_scripts_and_tests_import_hygiene(carbon_root))
        if gh_mono_htmls:
            errors.extend(check_standalone_monograph_js_runtime(gh_mono_htmls))
        helpers_fp = p4_work / "scripts" / "_phase4_helpers.py"
        if helpers_fp.is_file():
            errors.extend(check_deterministic_sort_no_id_overrides(helpers_fp))
            if port_override is None:
                import sys as _sys_p4h

                _p4s_str = str(p4_work / "scripts")
                if _p4s_str not in _sys_p4h.path:
                    _sys_p4h.path.insert(0, _p4s_str)
                import _phase4_helpers as _p4h_live

                if hasattr(_p4h_live, "BIO_EVIDENCE_PRIORITY"):
                    errors.append("RETIRED_EDITORIAL_SORT_LIST: _phase4_helpers.BIO_EVIDENCE_PRIORITY must not exist")
                _resorted_ids = [r["accession_id"] for r in sorted(port_rows, key=_p4h_live.portfolio_sort_key)]
                _actual_ids = [r["accession_id"] for r in port_rows]
                if _resorted_ids != _actual_ids:
                    errors.append(
                        "PORTFOLIO_RUNTIME_SORT_DRIFT: phase4_unified_portfolio.csv row order disagrees with pure deterministic portfolio_sort_key"
                    )
                _trials_fp_ws = reg_dir / "clinical_trials_ledger.csv"
                _trials_ws = load_csv_fn("clinical_trials_ledger.csv") if _trials_fp_ws.is_file() else []
                _idx_txt_ws = gh_idx.read_text(encoding="utf-8") if gh_idx.is_file() else ""
                errors.extend(
                    check_whitespace_tier_consistency(
                        port_rows,
                        _trials_ws,
                        _idx_txt_ws,
                        _p4h_live,
                        lbl=gh_idx.relative_to(carbon_root).as_posix() if gh_idx.is_file() else "index.html",
                    )
                )

        # Wave-5 Retrospective Gate: Quarantined-dataset co-occurrence closure across active registries & rendered Explorer
        import sys as _sys_q

        _src_q = str(carbon_root / "src")
        if _src_q not in _sys_q.path:
            _sys_q.path.insert(0, _src_q)
        from carbon_als.release_guards import audit_quarantined_dataset_cooccurrence

        for r_pr in port_rows:
            rid_q = r_pr.get("accession_id", "?")
            for fld_q in ("key_quantitative_anchor", "discriminating_next_test"):
                errors.extend(audit_quarantined_dataset_cooccurrence(r_pr.get(fld_q, ""), f"portfolio.{rid_q}.{fld_q}"))
        for reg_q, cols_q in (
            ("living_evidence_candidates.csv", ("mechanism_summary", "factual_justification", "discriminating_next_test")),
            ("living_evidence_candidate_evidence.csv", ("cohort_and_stratum", "effect_estimate", "notes")),
            ("statistical_models_and_contrasts.csv", ("exact_contrast", "model_formula_or_test", "effect_estimate")),
        ):
            if (reg_dir / reg_q).is_file():
                for row_q in load_csv_fn(reg_q):
                    row_id_q = row_q.get("evidence_id") or row_q.get("living_id") or "?"
                    for fld_q in cols_q:
                        errors.extend(audit_quarantined_dataset_cooccurrence(row_q.get(fld_q, ""), f"{reg_q}.{row_id_q}.{fld_q}"))
        for ur_q in upd_rows_all:
            m_uv = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", str(ur_q.get("release_tag", "")).strip())
            if m_uv and (int(m_uv.group(1)), int(m_uv.group(2)), int(m_uv.group(3))) >= (2, 7, 1):
                uid_q = ur_q.get("update_id", "?")
                for fld_q in ("decision_impact", "new_evidence_or_revision", "portfolio_and_gate_consequence"):
                    errors.extend(audit_quarantined_dataset_cooccurrence(ur_q.get(fld_q, ""), f"updates.{uid_q}.{fld_q}"))
        if gh_idx.is_file():
            gh_idx_txt = gh_idx.read_text(encoding="utf-8")
            for cname_q in ("DATA_SUM", "DATA_MONOGRAPHS"):
                m_cq = re.search(rf"const\s+{cname_q}\s*=\s*", gh_idx_txt)
                if m_cq:
                    try:
                        cobj_q, _ = json.JSONDecoder().raw_decode(gh_idx_txt, m_cq.end())
                        for ck_q, cv_q in (cobj_q.items() if isinstance(cobj_q, dict) else []):
                            errors.extend(audit_quarantined_dataset_cooccurrence(json.dumps(cv_q), f"{cname_q}.{ck_q}"))
                    except Exception:
                        pass
            errors.extend(check_biophysical_js_python_parity(gh_idx_txt, [p for p in gh_htmls if p.is_file() and p.name != "index.html"], lbl=gh_idx.name))
            errors.extend(check_active_gnomad_v411_snapshot_parity(gh_idx_txt, carbon_root / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json", lbl=gh_idx.name))
            active_csvs = [
                reg_dir / fn
                for fn in (
                    "phase4_unified_portfolio.csv",
                    "statistical_models_and_contrasts.csv",
                    "living_evidence_updates.csv",
                    "datasets_manifest.csv",
                    "analysis_runs.csv",
                )
                if (reg_dir / fn).is_file()
            ]
            mono_list = [p for p in gh_htmls if p.is_file() and p.name != "index.html"]
            errors.extend(
                check_active_surface_retired_audit_claims(
                    gh_idx_txt,
                    mono_list,
                    lbl=gh_idx.name,
                    active_csv_paths=active_csvs,
                )
            )
            errors.extend(check_unproven_model_polarity_in_dossiers(gh_idx_txt, lbl=gh_idx.name))
            errors.extend(check_post_sanitizer_grammar_scars(gh_idx_txt, mono_list, lbl=gh_idx.name))
            errors.extend(check_release_bullet_bold_and_dynamic_workbench(gh_idx_txt, carbon_root, lbl=gh_idx.name))
            errors.extend(
                check_named_version_pmid_drift(
                    [(gh_idx.name, _strip_historical_js_blobs(gh_idx_txt)), *[(mp.name, _strip_historical_js_blobs(mp.read_text(encoding="utf-8"))) for mp in mono_list if mp.is_file()]],
                    carbon_root / "schemas" / "verified_citations_lock.json",
                )
            )
        errors.extend(check_citation_lock_doi_hygiene(carbon_root / "schemas" / "verified_citations_lock.json"))
        errors.extend(
            check_citation_lock_pmid_and_year_hygiene(
                carbon_root / "schemas" / "verified_citations_lock.json",
                active_csv_paths=[
                    reg_dir / "living_evidence_updates.csv",
                    port_fp,
                    reg_dir / "datasets_manifest.csv",
                    reg_dir / "statistical_models_and_contrasts.csv",
                ],
                extra_html_paths=[p for p in (gh_idx, explorer_html, *mono_htmls) if p and p.is_file()],
            )
        )
        errors.extend(
            check_author_citation_proximity_concordance(
                carbon_root / "schemas" / "verified_citations_lock.json",
                active_csv_paths=[
                    reg_dir / "living_evidence_updates.csv",
                    port_fp,
                    reg_dir / "living_evidence_candidates.csv",
                    reg_dir / "statistical_models_and_contrasts.csv",
                ],
                html_text=(gh_idx.read_text(encoding="utf-8") if gh_idx.is_file() else None),
                lbl=(gh_idx.relative_to(carbon_root).as_posix() if gh_idx.is_file() else "index.html"),
            )
        )
        errors.extend(check_renderer_dynamic_pdb_and_contrast_hygiene(carbon_root))
        eval_scripts = sorted((carbon_root / "work" / "phase4_final_synthesis" / "scripts").glob("[3-9][0-9]b_*.py"))
        errors.extend(check_evaluator_no_hardcoded_benchmark_pass(eval_scripts))
        errors.extend(check_run_artifact_chronology(carbon_root))
        if synth_md.is_file():
            errors.extend(check_synthesis_tier_partition_arithmetic(synth_md.read_text(encoding="utf-8"), port_rows))

        no_money_paths = [
            reg_dir / "phase3_execution_readiness.csv",
            reg_dir / "phase3b_denovo_candidates.csv",
            reg_dir / "living_evidence_candidates.csv",
            reg_dir / "living_evidence_candidate_evidence.csv",
            port_fp,
            *([synth_md] if synth_md.is_file() else []),
            *([explorer_html] if explorer_html.is_file() else []),
            *mono_htmls,
            *[p for p in gh_htmls if p.is_file()],
        ]
        for mfp in no_money_paths:
            if mfp.is_file():
                m_txt = mfp.read_text(encoding="utf-8").replace("PHASE3A_EXECUTION_SAFETY_AND_EVOI_TRIAGE.md", "")
                if mfp.suffix.lower() == ".html":
                    m_txt = re.sub(r"^const DATA_(?:INTL_)?TRIALS = \[.*\];$", "", m_txt, flags=re.M)
                m_fin = CAPITAL_DOLLAR_LEAK_RE.search(m_txt)
                if m_fin:
                    errors.append(f"CAPITAL/DOLLAR FRAMING LEAK in {mfp.relative_to(carbon_root).as_posix()}: '{m_fin.group(0)}'")

    txt_paths = [
        port_fp, cis_fp,
        reg_dir / "living_evidence_candidates.csv",
        reg_dir / "living_evidence_candidate_evidence.csv",
        *([synth_md] if synth_md.is_file() else []),
        *([explorer_html] if explorer_html.is_file() else []),
        *mono_htmls,
        *[p for p in gh_htmls if p.is_file()],
        *[p for sub in ("cache", "outputs", "scripts") for p in sorted((p4_work / sub).rglob("*")) if p.is_file() and p.suffix.lower() in {".csv", ".md", ".json", ".py", ".html"}],
    ]
    for fp in txt_paths:
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        m = RAW_OLIGO_SEQ_RE.search(txt) or GAPPED_OLIGO_RE.search(txt)
        if m:
            errors.append(f"BIOSECURITY SEQUENCE LEAK in {fp.relative_to(carbon_root).as_posix()}: '{m.group(0)[:20]}'")
    return errors


def check_public_doc_release_parity(
    pub_root: Path,
    *,
    expected_version: str,
    n_port: int,
    n_cis: int,
    n_ds: int,
    n_ovl: int,
    n_upd: int,
    n_trials: int,
    port_rows: list[dict[str, str]] | None = None,
) -> list[str]:
    """Verify CITATION.cff, README.md, and LICENSE-DATA.md match canonical release version, enum partitions, and registry counts."""
    errs: list[str] = []
    ver_clean = expected_version.lstrip("v")
    parts = ver_clean.split(".")
    maj_min = ".".join(parts[:2]) if len(parts) >= 2 else ver_clean
    cit_fp = pub_root / "CITATION.cff"
    if cit_fp.is_file():
        cit_txt = cit_fp.read_text(encoding="utf-8")
        m_v = re.search(r'^version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+)["\']?\s*$', cit_txt, re.M)
        if not m_v or m_v.group(1) != ver_clean:
            errs.append(f"PUBLIC_DOC_PARITY[CITATION.cff]: version={m_v.group(1) if m_v else None!r} != {ver_clean!r}")
    rd_fp = pub_root / "README.md"
    if rd_fp.is_file():
        rd_txt = rd_fp.read_text(encoding="utf-8")
        if f"# ExploreALS v{maj_min}:" not in rd_txt or f"`ExploreALS v{maj_min}`" not in rd_txt:
            errs.append(f"PUBLIC_DOC_PARITY[README.md]: header/overview missing ExploreALS v{maj_min}")
        checks = [
            (rf"\*\*{n_port}\s+ALS\s+therapeutic", f"{n_port} ALS therapeutic hypotheses"),
            (rf"\*\*{n_cis}\s+1-based\s+GRCh38", f"{n_cis} 1-based GRCh38 cis windows"),
            (rf"`{n_ds}`\s+SHA-256-locked\s+core", f"{n_ds} SHA-256-locked core datasets"),
            (rf"`{n_ds - 2}`\s+external\s+accessions", f"{n_ds - 2} external accessions"),
            (rf"`{n_upd}`-entry\s+Living\s+Research\s+Log", f"{n_upd}-entry Living Research Log"),
        ]
        if n_ovl > 0:
            checks.append((rf"\*\*`{n_ovl}`\s+participant-overlap", f"{n_ovl} participant-overlap groups"))
        if n_trials > 0:
            checks.append((rf"\*\*{n_trials}\s+verified\s+ClinicalTrials\.gov", f"{n_trials} verified ClinicalTrials.gov records"))
        for pat, desc in checks:
            if not re.search(pat, rd_txt):
                errs.append(f"PUBLIC_DOC_PARITY[README.md]: missing canonical count '{desc}'")
        if port_rows:
            n_est = sum(1 for r in port_rows if r.get("epistemic_state") == "ESTABLISHED_BENCHMARK")
            n_cand_bm = sum(1 for r in port_rows if r.get("epistemic_state") == "CANDIDATE_BIOMARKER")
            n_dclin = sum(1 for r in port_rows if r.get("epistemic_state") == "FALSIFIED_CLINICAL")
            n_dpk = sum(1 for r in port_rows if r.get("epistemic_state") == "FALSIFIED_PK_SAFETY")
            n_ddep = sum(1 for r in port_rows if r.get("epistemic_state") == "DEPRIORITIZED_TESTED_REGIMEN")
            for sub_pat, sub_desc in (
                (rf"`{n_est}`\s+Established\s+Benchmarks", f"{n_est} Established Benchmarks"),
                (rf"`{n_cand_bm}`\s+Pre-Validation\s+Candidate\s+Biomarkers", f"{n_cand_bm} Pre-Validation Candidate Biomarkers"),
                (rf"`{n_dclin}`\s+Clinical", f"{n_dclin} Clinical"),
                (rf"`{n_dpk}`\s+PK/Safety", f"{n_dpk} PK/Safety"),
                *(([(rf"`{n_ddep}`\s+Deprioritized\s+Tested\s+Regimens", f"{n_ddep} Deprioritized Tested Regimens")] if n_ddep > 0 else [])),
            ):
                if not re.search(sub_pat, rd_txt):
                    errs.append(f"PUBLIC_DOC_PARITY[README.md]: missing governance breakdown '{sub_desc}'")
            m_t3 = re.search(r"^- \*\*Tier 3 Deep-Dive Monographs[^\n]*$", rd_txt, re.M)
            if m_t3 and re.search(r"\[#\d+\s", m_t3.group(0)):
                errs.append(f"PUBLIC_DOC_PARITY[README.md]: Tier 3 monograph link contains ordinal rank prefix ({m_t3.group(0)[:100]})")
    lic_fp = pub_root / "LICENSE-DATA.md"
    if lic_fp.is_file():
        lic_txt = lic_fp.read_text(encoding="utf-8")
        if not re.search(rf"`?{n_ds - 2}`?\s+External\s+Datasets", lic_txt) or f"{n_ds} SHA-256-locked" not in lic_txt:
            errs.append(f"PUBLIC_DOC_PARITY[LICENSE-DATA.md]: missing '{n_ds - 2} External Datasets' / '{n_ds} SHA-256-locked'")
    errs.extend(check_license_data_section_parity(pub_root))
    sch_fp = pub_root / "schemas" / "SCHEMAS.md"
    if sch_fp.is_file():
        sch_txt = sch_fp.read_text(encoding="utf-8")
        m_s13 = re.search(r"^##\s+13\.\s+`registries/phase4_unified_portfolio\.csv`(.*?)(?=^##\s+14\.|\Z)", sch_txt, re.M | re.S)
        if m_s13:
            doc_basis_enums = set(re.findall(r"`((?:MEASURED_[A-Z0-9_]+|PROTOCOL_STAGE_GATING_ONLY))`", m_s13.group(1)))
            if ("primary_evidence_basis" in m_s13.group(1) or doc_basis_enums) and doc_basis_enums != _CANONICAL_EVIDENCE_BASIS_ENUMS:
                extra_e = sorted(doc_basis_enums - _CANONICAL_EVIDENCE_BASIS_ENUMS)
                miss_e = sorted(_CANONICAL_EVIDENCE_BASIS_ENUMS - doc_basis_enums)
                errs.append(
                    f"PUBLIC_DOC_PARITY[SCHEMAS.md#13]: primary_evidence_basis enum list drifted from EVIDENCE_BASIS_ORDER "
                    f"(extra={extra_e}, missing={miss_e})"
                )
    return errs


_CANONICAL_EVIDENCE_BASIS_ENUMS = frozenset({
    "MEASURED_HUMAN_GENETICS_AND_PATHOLOGY",
    "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL",
    "MEASURED_HUMAN_TDP43_PATHOLOGY_AND_RESCUE",
    "MEASURED_HUMAN_RCT_SUBGROUP",
    "MEASURED_C9FTD_FRACTION_PROTEOMICS",
    "MEASURED_HUMAN_SPATIAL_OR_SNRNA",
    "MEASURED_HUMAN_CSF_PROTEOMICS",
    "MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN",
    "MEASURED_HUMAN_PK_AND_SAFETY",
    "MEASURED_HUMAN_PK_AND_IPSC_SCREEN",
    "MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE",
    "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING",
    "PROTOCOL_STAGE_GATING_ONLY",
})

_SORT_ID_LITERAL_RE = re.compile(r"^(?:C0\d{2}|S0\d|DN-\d{2}|L\d{2,}|EALS-\d{3})$")


def check_deterministic_sort_no_id_overrides(helpers_fp: Path) -> list[str]:
    """AST guard banning hardcoded portfolio-ID tie-breakers or editorial priority lists in Phase 4 sort functions."""
    errs: list[str] = []
    tree = ast.parse(helpers_fp.read_text(encoding="utf-8"), filename=str(helpers_fp))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "BIO_EVIDENCE_PRIORITY":
                    errs.append("EDITORIAL_SORT_OVERRIDE[BIO_EVIDENCE_PRIORITY]: hardcoded priority list is retired")
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "BIO_EVIDENCE_PRIORITY":
            errs.append("EDITORIAL_SORT_OVERRIDE[BIO_EVIDENCE_PRIORITY]: hardcoded priority list is retired")
        elif isinstance(node, ast.FunctionDef) and node.name in {
            "portfolio_sort_key",
            "biological_evidence_sort_key",
            "whitespace_novelty_sort_key",
        }:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and _SORT_ID_LITERAL_RE.match(sub.value):
                    errs.append(f"EDITORIAL_SORT_OVERRIDE[{node.name}]: hardcoded candidate ID literal {sub.value!r}")
                elif isinstance(sub, ast.Subscript) and isinstance(sub.value, ast.Name) and sub.value.id in {"p3a_rank_map", "dn_idx_map"}:
                    errs.append(f"EDITORIAL_SORT_OVERRIDE[{node.name}]: legacy rank map lookup {sub.value.id!r}")
                elif (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and isinstance(sub.func.value, ast.Name)
                    and sub.func.value.id in {"p3a_rank_map", "dn_idx_map"}
                ):
                    errs.append(f"EDITORIAL_SORT_OVERRIDE[{node.name}]: legacy rank map method call on {sub.func.value.id!r}")
    return errs


_NODE_UPDATE_CONSERVATION_JS = r"""
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const htmlPath = process.argv[2];
const html = fs.readFileSync(htmlPath, "utf8");
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const body = scripts.length > 1 ? scripts[1].split("\n['iv-status'")[0] : (scripts[0] || "");
const els = new Map();
const makeEl = (id = "") => ({
  id, options: [], style: {}, dataset: {},
  classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
  value: "", checked: false, innerHTML: "", textContent: "", scrollTop: 0, scrollHeight: 0, clientHeight: 400,
  setAttribute() {}, getAttribute() { return ""; }, removeAttribute() {},
  appendChild() {}, remove() {}, addEventListener() {},
  querySelector: () => null, querySelectorAll: () => [],
  focus() {}, scrollIntoView() {}, getBoundingClientRect: () => ({ top: 0, bottom: 100, height: 100 }),
});
const getEl = (id) => { if (!els.has(id)) els.set(id, makeEl(id)); return els.get(id); };
const sb = {
  location: { protocol: "https:", hash: "", search: "", href: "https://example.org/index.html", pathname: "/index.html" },
  window: { PUBLIC_WEB_EXPORT: true, location: { hash: "", search: "", href: "https://example.org/index.html" }, history: { replaceState() {}, pushState() {} }, addEventListener() {}, scrollTo() {}, innerWidth: 1440, matchMedia: () => ({ matches: false, addEventListener() {} }), scrollY: 0, pageYOffset: 0 },
  document: { getElementById: getEl, querySelector: () => makeEl(), querySelectorAll: () => [], addEventListener() {}, documentElement: makeEl("html"), body: makeEl("body"), createElement: () => makeEl("el"), title: "" },
  localStorage: { getItem: () => null, setItem() {} },
  navigator: { clipboard: { writeText: async () => {} } },
  console, URL, URLSearchParams, Intl, Math, Date, JSON, RegExp, Array, Object, String, Number, Boolean, Map, Set, WeakMap,
  setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: () => 0,
};
sb.globalThis = sb;
vm.createContext(sb);
vm.runInContext(body + `\n;this.__E__ = {
  DATA_PORT: typeof DATA_PORT !== "undefined" ? DATA_PORT : [],
  DATA_SUM: typeof DATA_SUM !== "undefined" ? DATA_SUM : {},
  DATA_UPDATES: typeof DATA_UPDATES !== "undefined" ? DATA_UPDATES : [],
  DATA_RELEASE_META: typeof DATA_RELEASE_META !== "undefined" ? DATA_RELEASE_META : [],
  DATA_MONOGRAPHS: typeof DATA_MONOGRAPHS !== "undefined" ? DATA_MONOGRAPHS : {},
  splitLongClauseAtPivots: typeof splitLongClauseAtPivots !== "undefined" ? splitLongClauseAtPivots : null,
  renderOneDossier: typeof renderDossierMain === "function" ? (id) => { dossierId = id; renderDossierMain(); return String((document.getElementById("d-content") || {}).innerHTML || ""); } : null,
  runPortfolioRuntime: typeof renderPortfolio === "function" ? () => {
    const outErrs = [];
    const setV = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
    const getV = (id) => String((document.getElementById(id) || {}).value || "");
    const rowIds = () => [...String((document.getElementById("p-tbody") || {}).innerHTML || "").matchAll(/data-select-cand="(EALS-\\d+)"/g)].map(m => m[1]);
    setV("p-search", ""); setV("p-origin", "ALL"); setV("p-dec", "ALL"); setV("p-tier", "ALL"); setV("p-ws", "ALL"); setV("p-sort", "rank");
    if (typeof activeQuick !== "undefined") activeQuick = "";
    if (typeof activeEpi !== "undefined") activeEpi = "ALL";
    if (typeof activeLens !== "undefined") activeLens = "ALL";
    renderPortfolio();
    const defIds = rowIds();
    const expDef = [...DATA_PORT].sort((a, b) => a.rk - b.rk).map(r => r.id);
    if (JSON.stringify(defIds) !== JSON.stringify(expDef)) outErrs.push("JS_PORTFOLIO_DEFAULT_SORT_DRIFT");
    const defTbody = String((document.getElementById("p-tbody") || {}).innerHTML || "");
    if (DATA_PORT.some(r => r.ws === "OPEN_WHITESPACE") && !defTbody.includes("Open Whitespace")) outErrs.push("JS_PORTFOLIO_COL_MISSING_OPEN_WS_TAG");
    if (DATA_PORT.some(r => r.ws === "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT") && !defTbody.includes("Non-ALS / IP")) outErrs.push("JS_PORTFOLIO_COL_MISSING_NONALS_IP_TAG");
    setV("p-sort", "trl");
    renderPortfolio();
    const trlTbody = String((document.getElementById("p-tbody") || {}).innerHTML || "");
    if (DATA_PORT.some(r => r.trl === "TRL_6_PH2B_SUBGROUP_BIOLOGIC") && !trlTbody.includes("Ph2b Subgrp")) outErrs.push("JS_PORTFOLIO_TRL_SORT_MISSING_STAGE_LABEL");
    setV("p-sort", "whitespace");
    renderPortfolio();
    const wsIds = rowIds();
    const expWs = [...DATA_PORT].sort((a, b) => a.wrk - b.wrk).map(r => r.id);
    if (JSON.stringify(wsIds) !== JSON.stringify(expWs)) outErrs.push("JS_PORTFOLIO_WHITESPACE_SORT_DRIFT");
    const wsTbodyVis = String((document.getElementById("p-tbody") || {}).innerHTML || "").replace(/<[^>]+>/g, " ");
    const rawWsRe = /\\b(?:OPEN_WHITESPACE|PRECLINICAL_IP_OR_NON_ALS_PRECEDENT|NEW_MODALITY_ON_CLINICAL_TARGET|ACTIVE_CLINICAL_OR_REPURPOSED|NON_THERAPEUTIC_OR_EXCLUDED)\\b/;
    if (rawWsRe.test(wsTbodyVis)) outErrs.push("JS_PORTFOLIO_RAW_WHITESPACE_ENUM_LEAK");
    const bands = [...new Set(DATA_PORT.map(r => r.ws))];
    for (const band of bands) {
      setV("p-ws", band); setV("p-sort", "rank");
      renderPortfolio();
      const got = rowIds();
      const exp = DATA_PORT.filter(r => r.ws === band).sort((a, b) => a.rk - b.rk).map(r => r.id);
      if (JSON.stringify(got) !== JSON.stringify(exp)) outErrs.push("JS_PORTFOLIO_WS_FILTER_DRIFT[" + band + "]: got=" + got.length + " exp=" + exp.length);
      if (typeof resolveActiveQuickMatch === "function" && resolveActiveQuickMatch() !== "") outErrs.push("JS_PORTFOLIO_WS_KPI_NOT_CLEARED[" + band + "]");
    }
    if (bands.includes("NEW_MODALITY_ON_CLINICAL_TARGET")) {
      setV("p-ws", "NEW_MODALITY_ON_CLINICAL_TARGET"); setV("p-sort", "bio");
      renderPortfolio();
      const gotBio = rowIds();
      const expBio = DATA_PORT.filter(r => r.ws === "NEW_MODALITY_ON_CLINICAL_TARGET").sort((a, b) => a.brk - b.brk).map(r => r.id);
      if (JSON.stringify(gotBio) !== JSON.stringify(expBio)) outErrs.push("JS_PORTFOLIO_WS_BIO_COMBO_SORT_DRIFT");
    }
    if (typeof selectCand === "function") {
      const openRow = DATA_PORT.find(r => r.ws === "OPEN_WHITESPACE");
      if (openRow) {
        selectCand(openRow.id, false);
        if (!String((document.getElementById("p-detail") || {}).innerHTML || "").includes("Open Whitespace")) outErrs.push("JS_PORTFOLIO_DETAIL_MISSING_WS_BADGE[" + openRow.id + "]");
      }
      const nonRow = DATA_PORT.find(r => r.ws === "NON_THERAPEUTIC_OR_EXCLUDED");
      if (nonRow) {
        selectCand(nonRow.id, false);
        const detHtml = String((document.getElementById("p-detail") || {}).innerHTML || "");
        if (detHtml.includes(">Open Whitespace<") || detHtml.includes(">Clinical Active<")) outErrs.push("JS_PORTFOLIO_EXCLUDED_UNEXPECTED_WS_BADGE[" + nonRow.id + "]");
      }
    }
    if (typeof buildHistorySnapshot === "function" && typeof resetPortfolioFilters === "function" && typeof restoreHistorySnapshot === "function") {
      setV("p-ws", "OPEN_WHITESPACE"); setV("p-sort", "whitespace");
      const snap = buildHistorySnapshot("#portfolio");
      if (snap.pWs !== "OPEN_WHITESPACE" || snap.pSort !== "whitespace") outErrs.push("JS_PORTFOLIO_HISTORY_SNAP_MISSING_WS");
      resetPortfolioFilters(true, "ALL");
      if (getV("p-ws") !== "ALL" || getV("p-sort") !== "rank" || rowIds().length !== DATA_PORT.length) outErrs.push("JS_PORTFOLIO_RESET_FAILED_WS");
      restoreHistorySnapshot(snap);
      if (getV("p-ws") !== "OPEN_WHITESPACE" || getV("p-sort") !== "whitespace") outErrs.push("JS_PORTFOLIO_HISTORY_RESTORE_FAILED_WS");
      resetPortfolioFilters(true, "ALL");
    }
    if (typeof openWhitespaceQueue === "function" && bands.includes("OPEN_WHITESPACE")) {
      openWhitespaceQueue("OPEN_WHITESPACE");
      const openIds = rowIds();
      const expOpen = DATA_PORT.filter(r => r.ws === "OPEN_WHITESPACE").sort((a, b) => a.wrk - b.wrk).map(r => r.id);
      if (getV("p-ws") !== "OPEN_WHITESPACE" || getV("p-sort") !== "whitespace" || JSON.stringify(openIds) !== JSON.stringify(expOpen)) {
        outErrs.push("JS_PORTFOLIO_OPEN_WHITESPACE_JUMP_DRIFT");
      }
      if (typeof selectedId !== "undefined" && expOpen.length && selectedId !== expOpen[0]) {
        outErrs.push("JS_PORTFOLIO_OPEN_WHITESPACE_SELECTED_DRIFT");
      }
      resetPortfolioFilters(true, "ALL");
    }
    return outErrs;
  } : null,
};`, sb);
const E = sb.__E__;
const errs = [];
const accRe = /\b(?:PMID:\d+|PMC\d+|NCT\d{8}|10\.\d{4,9}\/[^\s,;)\]"'<]+|GSE\d+|PXD\d+|E-MTAB-\d+|DRKS\d+|EUCT:[0-9-]+|JPRN-[A-Z0-9]+|UMIN\d+|ACTRN\d+|ISRCTN\d+|GCST\d+|EALS-\d{3}(?:\.\d+)?)\b/g;
if (E.splitLongClauseAtPivots) {
  for (const u of E.DATA_UPDATES) {
    const raw = String(u.post || "");
    for (const part of raw.split(/(?=\(\d+\)\s+)/)) {
      const cleaned = part.trim();
      if (!cleaned) continue;
      const pieces = E.splitLongClauseAtPivots(cleaned);
      const orig = new Set((cleaned.match(accRe) || []).map(s => s.replace(/\.$/, "")));
      const got = new Set((pieces.join(" ").match(accRe) || []).map(s => s.replace(/\.$/, "")));
      for (const a of orig) if (!got.has(a)) errs.push(`JS_SPLIT_DROPPED_ACCESSION[${u.id}]: ${a}`);
      for (const pc of pieces) {
        if ((pc.match(/\(/g)||[]).length !== (pc.match(/\)/g)||[]).length) errs.push(`JS_SPLIT_UNBALANCED_PAREN[${u.id}]: ${pc.slice(0, 80)}`);
      }
    }
  }
}
const badLit = /\b(?:NaN|undefined)\b|\[object Object\]/;
function walk(o, p) {
  if (typeof o === "string") {
    const m = badLit.exec(o);
    if (m) errs.push(`JS_PAYLOAD_LITERAL_CORRUPTION[${p}]: ${m[0]}`);
  } else if (Array.isArray(o)) o.forEach((v, i) => walk(v, `${p}[${i}]`));
  else if (o && typeof o === "object") Object.entries(o).forEach(([k, v]) => walk(v, `${p}.${k}`));
}
walk(E.DATA_PORT, "DATA_PORT");
walk(E.DATA_SUM, "DATA_SUM");
walk(E.DATA_UPDATES, "DATA_UPDATES");
walk(E.DATA_RELEASE_META, "DATA_RELEASE_META");
walk(E.DATA_MONOGRAPHS, "DATA_MONOGRAPHS");

// Non-vacuous 57-dossier render gate: verify every dossier renders cleanly with 0 raw schema enums or broken internal links
if (E.renderOneDossier && E.DATA_PORT.length > 0) {
  const validIds = new Set(E.DATA_PORT.map(r => r.id));
  const monoDir = path.join(path.dirname(htmlPath), "monographs");
  const validMonos = fs.existsSync(monoDir) ? new Set(fs.readdirSync(monoDir)) : null;
  const rawEnumRe = /\b(?:MEASURED_[A-Z0-9_]+|TIER_[1-4]_[A-Z_]+|FALSIFIED_[A-Z_]+|DEPRIORITIZED_TESTED_REGIMEN|UNPROVEN_UNTESTED|KEEP_EXPLORATORY_UNPROVEN|KEEP_CORE|RECLASSIFY_BENCHMARK_OR_BIOMARKER|PROTOCOL_STAGE_GATING_ONLY|ESTABLISHED_BENCHMARK|CANDIDATE_BIOMARKER|TRL_\d_[A-Z0-9_]+|CAUTION_[A-Z0-9_]+|FAIL_[A-Z0-9_]+|PASS_[A-Z0-9_]+|OPEN_WHITESPACE|PRECLINICAL_IP_OR_NON_ALS_PRECEDENT|NEW_MODALITY_ON_CLINICAL_TARGET|ACTIVE_CLINICAL_OR_REPURPOSED|NON_THERAPEUTIC_OR_EXCLUDED)\b/g;
  for (const r of E.DATA_PORT) {
    try {
      const out = E.renderOneDossier(r.id);
      if (out.length < 400 || !out.includes(r.id)) {
        errs.push(`JS_DOSSIER_EMPTY_RENDER[${r.id}]: len=${out.length}`);
        continue;
      }
      const mBad = badLit.exec(out);
      if (mBad) errs.push(`JS_DOSSIER_LITERAL_CORRUPTION[${r.id}]: ${mBad[0]}`);
      const visible = out.replace(/<[^>]+>/g, " ");
      const rawHits = [...new Set(visible.match(rawEnumRe) || [])];
      if (rawHits.length) errs.push(`JS_DOSSIER_RAW_ENUM_LEAK[${r.id}]: ${rawHits.join(", ")}`);
      for (const hm of out.matchAll(/href="([^"]+)"/g)) {
        const h = hm[1];
        if (h.startsWith("#cand/")) {
          const cid = h.replace("#cand/", "").split("/")[0];
          if (!validIds.has(cid)) errs.push(`JS_DOSSIER_BROKEN_CAND_LINK[${r.id}]: ${h}`);
        } else if (validMonos && h.startsWith("monographs/")) {
          const fn = h.replace("monographs/", "").split("#")[0];
          if (!validMonos.has(fn)) errs.push(`JS_DOSSIER_BROKEN_MONO_LINK[${r.id}]: ${h}`);
        }
      }
    } catch (e) {
      errs.push(`JS_DOSSIER_RUNTIME_ERR[${r.id}]: ${e && e.message ? e.message : String(e)}`);
    }
  }
}
if (E.runPortfolioRuntime && E.DATA_PORT.length > 0 && E.DATA_PORT.every(r => r && typeof r.ws === "string" && typeof r.wrk === "number")) {
  try {
    for (const pe of E.runPortfolioRuntime()) errs.push(pe);
  } catch (e) {
    errs.push(`JS_PORTFOLIO_RUNTIME_ERR: ${e && e.message ? e.message : String(e)}`);
  }
}
process.stdout.write(JSON.stringify(errs));
"""


def check_explorer_js_update_citation_conservation(html_path: Path) -> list[str]:
    """Run Node VM harness (when node is available) to verify splitLongClauseAtPivots conserves 100% of accessions."""
    node_bin = shutil.which("node")
    if not node_bin:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(_NODE_UPDATE_CONSERVATION_JS)
        js_fp = Path(tf.name)
    try:
        proc = subprocess.run(
            [node_bin, str(js_fp), str(html_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        if proc.returncode != 0:
            return [f"JS_UPDATE_CONSERVATION_NODE_ERR: {proc.stderr.strip()[:240]}"]
        return list(json.loads(proc.stdout or "[]"))
    finally:
        js_fp.unlink(missing_ok=True)


_NODE_MONOGRAPH_RUNTIME_JS = r"""
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const errs = [];
const badLit = /\b(?:NaN|undefined)\b|\[object Object\]/;

for (const fp of process.argv.slice(2)) {
  const stem = path.basename(fp, ".html");
  const html = fs.readFileSync(fp, "utf8");
  const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  const mainScript = scripts.find(s => s.includes("const DATA_PORT =") && s.includes("renderDossierMain"));
  if (!mainScript) {
    errs.push(`STANDALONE_MONOGRAPH_JS_MISSING_MAIN[${stem}]`);
    continue;
  }
  const els = new Map();
  const makeEl = (id = "") => ({
    id, options: [], style: {}, dataset: {},
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    value: "", checked: false, innerHTML: "", textContent: "", scrollTop: 0, scrollHeight: 0, clientHeight: 400,
    setAttribute() {}, getAttribute() { return ""; }, removeAttribute() {},
    appendChild() {}, remove() {}, addEventListener() {},
    querySelector: () => null, querySelectorAll: () => [],
    focus() {}, scrollIntoView() {}, getBoundingClientRect: () => ({ top: 0, bottom: 100, height: 100 }),
  });
  const getEl = (id) => {
    if (!els.has(id)) els.set(id, makeEl(id));
    return els.get(id);
  };
  const loc = { protocol: "https:", hash: "", search: "", pathname: `/monographs/${stem}.html`, href: `https://example.org/monographs/${stem}.html` };
  const sb = {
    location: loc,
    window: { PUBLIC_WEB_EXPORT: true, location: loc, history: { replaceState() {}, pushState() {} }, addEventListener() {}, scrollTo() {}, innerWidth: 1440, matchMedia: () => ({ matches: false, addEventListener() {} }), scrollY: 0, pageYOffset: 0 },
    document: { getElementById: getEl, querySelector: () => null, querySelectorAll: () => [], addEventListener() {}, documentElement: makeEl("html"), body: makeEl("body"), createElement: () => makeEl("el"), title: "" },
    localStorage: { getItem: () => null, setItem() {} },
    navigator: { clipboard: { writeText: async () => {} } },
    IntersectionObserver: function() { return { observe() {}, disconnect() {}, unobserve() {} }; },
    console, URL, URLSearchParams, Intl, Math, Date, JSON, RegExp, Array, Object, String, Number, Boolean, Map, Set, WeakMap,
    setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: (fn) => { try { fn(); } catch (_) {} return 0; },
  };
  sb.globalThis = sb;
  try {
    vm.createContext(sb);
    vm.runInContext(mainScript, sb);
    const bodyHtml = String((els.get("d-content") || {}).innerHTML || "");
    const navHtml = String((els.get("d-nav") || {}).innerHTML || "");
    if (!bodyHtml || !bodyHtml.includes(stem)) {
      errs.push(`STANDALONE_MONOGRAPH_EMPTY_RENDER[${stem}]: missing ${stem} in #d-content`);
    }
    if (!bodyHtml.includes("<svg")) {
      errs.push(`STANDALONE_MONOGRAPH_MISSING_SVG[${stem}]: #d-content lacks vector SVG`);
    }
    if (!navHtml || !navHtml.includes(stem)) {
      errs.push(`STANDALONE_MONOGRAPH_EMPTY_SIDEBAR[${stem}]: #d-nav missing ${stem}`);
    }
    const mBad = badLit.exec(bodyHtml);
    if (mBad) {
      errs.push(`STANDALONE_MONOGRAPH_LITERAL_CORRUPTION[${stem}]: ${mBad[0]}`);
    }
  } catch (e) {
    errs.push(`STANDALONE_MONOGRAPH_JS_RUNTIME_ERR[${stem}]: ${e && e.name ? e.name : "Error"}: ${e && e.message ? e.message : String(e)}`);
  }
}
process.stdout.write(JSON.stringify(errs));
"""


def check_standalone_monograph_js_runtime(mono_htmls: list[Path]) -> list[str]:
    """Run Node VM runtime smoke test across standalone monograph HTMLs to catch ReferenceError/TypeError regressions."""
    node_bin = shutil.which("node")
    if not node_bin or not mono_htmls:
        return []
    existing = [str(p) for p in mono_htmls if p.is_file()]
    if not existing:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(_NODE_MONOGRAPH_RUNTIME_JS)
        js_fp = Path(tf.name)
    try:
        proc = subprocess.run(
            [node_bin, str(js_fp), *existing],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        if proc.returncode != 0:
            return [f"STANDALONE_MONOGRAPH_VM_NODE_ERR: {proc.stderr.strip()[:240]}"]
        return list(json.loads(proc.stdout or "[]"))
    finally:
        js_fp.unlink(missing_ok=True)


_NODE_GLOSSARY_COLLISION_JS = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const mGl = html.match(/const GLOSSARY_ABBR = \{[\s\S]*?\r?\n\};\r?\nconst GLOSSARY_PLURAL_OK = [\s\S]*?\r?\nconst GLOSSARY_RE = new RegExp\([\s\S]*?\r?\n\);/);
if (!mGl) {
  process.stdout.write(JSON.stringify(["GLOSSARY_COLLISION_MISSING_RE: could not locate GLOSSARY_RE"]));
  process.exit(0);
}
const vm = require("vm");
const sb = { RegExp, Object, Set, Array, String };
vm.createContext(sb);
try {
  vm.runInContext(mGl[0] + "\n;this.__re = GLOSSARY_RE;", sb);
} catch (e) {
  process.stdout.write(JSON.stringify([`GLOSSARY_RE_SYNTAX_ERR: ${e && e.message ? e.message : String(e)}`]));
  process.exit(0);
}
const re = sb.__re;
const suffixAllow = new Set([
  "ASO", "SSO", "LNA", "PMO", "JH2", "NMD", "ISE", "ISS", "TMT", "DIA", "PTV",
  "SDTC", "SICI", "BEXi", "CASM", "scFv", "pNfH", "EEVD", "NEM", "GSH", "GSSG",
  "GSR", "MRP1", "IAM", "FANS", "NfL", "PK", "PD", "TE", "MS", "KO", "KD", "WT",
]);
const errs = [];
const seen = new Set();
const surfaces = ["DATA_SUM", "DATA_UPDATES", "DATA_MONOGRAPHS", "DATA_PORT", "DATA_OVERLAP", "DATA_CONTRASTS"];
for (const name of surfaces) {
  const m = html.match(new RegExp(`^const ${name} = ([\\[{].*[\\]}]);$`, "m"));
  if (!m) continue;
  const txt = m[1];
  re.lastIndex = 0;
  let hit;
  while ((hit = re.exec(txt)) !== null) {
    const tok = hit[0];
    const i = hit.index;
    const ctx = txt.slice(Math.max(0, i - 28), Math.min(txt.length, i + tok.length + 28));
    if (tok === "PPP" && /UKB-PPP/i.test(ctx)) {
      const k = `GLOSSARY_COLLISION_UKB_PPP[${name}]`;
      if (!seen.has(k)) { seen.add(k); errs.push(`${k}: 'PPP' matched inside UKB-PPP`); }
    }
    if (tok === "FANS") {
      const preCtx = txt.slice(Math.max(0, i - 18), i);
      const postCtx = txt.slice(i + tok.length, Math.min(txt.length, i + tok.length + 24));
      if (/flecainide\s*\(?$/i.test(preCtx) || /^\s+(?:PMID:26844270|Park\b)/i.test(postCtx)) {
        const k = `GLOSSARY_COLLISION_FLECAINIDE_FANS[${name}]`;
        if (!seen.has(k)) { seen.add(k); errs.push(`${k}: 'FANS' matched Flecainide clinical trial`); }
      }
    }
    if (tok === "MR" && ((i > 0 && txt[i - 1] === "-") || (i + 2 < txt.length && txt[i + 2] === "-"))) {
      const k = `GLOSSARY_COLLISION_HYPHEN_MR[${name}]`;
      if (!seen.has(k)) { seen.add(k); errs.push(`${k}: 'MR' matched hyphenated compound`); }
    }
    if (tok === "CST" && i + 3 < txt.length && txt[i + 3] === "-" && /\d/.test(txt[i + 4] || "")) {
      const k = `GLOSSARY_COLLISION_HYPHEN_CST[${name}]`;
      if (!seen.has(k)) { seen.add(k); errs.push(`${k}: 'CST' matched hyphenated drug code (e.g., CST-210)`); }
    }
    if (tok.length <= 4 && i >= 3 && txt[i - 1] === "-" && /[A-Z0-9]{2}$/.test(txt.slice(i - 3, i - 1)) && !suffixAllow.has(tok)) {
      let s = i - 2;
      while (s > 0 && /[A-Za-z0-9-]/.test(txt[s - 1])) s--;
      const comp = txt.slice(s, i + tok.length);
      const k = `GLOSSARY_COMPOUND_COLLISION[${name}:${tok}<=${comp}]`;
      if (!seen.has(k)) { seen.add(k); errs.push(`${k}: short glossary key '${tok}' matched inside compound '${comp}'`); }
    }
  }
}
const mTr = html.match(/^const DATA_TRIALS = (\[.*\]);$/m);
if (mTr) {
  const tTxt = mTr[1];
  re.lastIndex = 0;
  let th;
  while ((th = re.exec(tTxt)) !== null) {
    if (th[0] === "CST" && tTxt[th.index + 3] === "-" && /\d/.test(tTxt[th.index + 4] || "")) {
      const k = "GLOSSARY_COLLISION_TRIALS_CST_DRUG";
      if (!seen.has(k)) { seen.add(k); errs.push(`${k}: 'CST' matched inside CST-<digits> drug code in DATA_TRIALS`); }
    }
  }
}
if (re.test("CST-210")) {
  errs.push("GLOSSARY_COLLISION_CST210_SYNTHETIC: GLOSSARY_RE matched synthetic 'CST-210'");
}
process.stdout.write(JSON.stringify(errs));
"""


def check_glossary_tooltip_collisions(html_text: str, lbl: str = "index.html") -> list[str]:
    """Run live GLOSSARY_RE via Node VM across embedded Explorer JS blobs to block homonym & compound tooltip collisions."""
    node_bin = shutil.which("node")
    if not node_bin or not html_text or "const GLOSSARY_ABBR =" not in html_text:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", newline="\n", delete=False) as tf_h:
        tf_h.write(html_text)
        h_fp = Path(tf_h.name)
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", newline="\n", delete=False) as tf_j:
        tf_j.write(_NODE_GLOSSARY_COLLISION_JS)
        j_fp = Path(tf_j.name)
    try:
        proc = subprocess.run(
            [node_bin, str(j_fp), str(h_fp)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
        )
        if proc.returncode != 0:
            return [f"GLOSSARY_COLLISION_NODE_ERR[{lbl}]: {proc.stderr.strip()[:240]}"]
        return [f"{e} ({lbl})" for e in json.loads(proc.stdout or "[]")]
    finally:
        h_fp.unlink(missing_ok=True)
        j_fp.unlink(missing_ok=True)


def check_cross_surface_governance_sync(
    port_rows: list[dict], html_text: str, lbl: str = "index.html"
) -> list[str]:
    """Verify stop-rule watches and named counter-screen hurdles stay synced across portfolio nxt/hurdles and DATA_SUM verdict/edge_text."""
    dsum = _extract_inline_json(html_text, "DATA_SUM")
    if not isinstance(dsum, dict):
        return []
    errs: list[str] = []
    for r in port_rows:
        aid = str(r.get("accession_id", "")).strip()
        if not aid or aid not in dsum:
            continue
        nxt = str(r.get("discriminating_next_test", "")).lower()
        hurdles = str(r.get("unsolved_hurdles_structured", "")).upper()
        verdict = str(dsum[aid].get("verdict", "")).lower()
        edge = str(dsum[aid].get("edge_text", "")).lower()
        if "conditional stop-rule watch" in nxt:
            if "stop-rule" not in verdict:
                errs.append(f"CROSS_SURFACE_SYNC_MISS[{aid}.verdict in {lbl}]: discriminating_next_test sets conditional stop-rule watch but DATA_SUM.verdict omits 'stop-rule'")
            if "stop-rule" not in edge:
                errs.append(f"CROSS_SURFACE_SYNC_MISS[{aid}.edge_text in {lbl}]: discriminating_next_test sets conditional stop-rule watch but DATA_SUM.edge_text omits 'stop-rule'")
        if "COUNTER_SCREEN" in hurdles:
            if "counter-screen" not in verdict:
                errs.append(f"CROSS_SURFACE_SYNC_MISS[{aid}.verdict in {lbl}]: unsolved_hurdles_structured sets COUNTER_SCREEN but DATA_SUM.verdict omits 'counter-screen'")
            if "counter-screen" not in edge:
                errs.append(f"CROSS_SURFACE_SYNC_MISS[{aid}.edge_text in {lbl}]: unsolved_hurdles_structured sets COUNTER_SCREEN but DATA_SUM.edge_text omits 'counter-screen'")
    return errs


def check_python_syntax_warnings(root_dir: Path) -> list[str]:
    """Compile all project Python modules with SyntaxWarning promoted to error (catches invalid JS-template regex escapes)."""
    import warnings as _warnings

    errs: list[str] = []
    scan_dirs = [
        root_dir / "scripts",
        root_dir / "src",
        root_dir / "tests",
        root_dir / "work" / "phase4_final_synthesis" / "scripts",
    ]
    for sdir in scan_dirs:
        if not sdir.is_dir():
            continue
        for py_fp in sorted(sdir.rglob("*.py")):
            if "__pycache__" in py_fp.parts:
                continue
            try:
                src = py_fp.read_text(encoding="utf-8")
            except Exception as exc:
                errs.append(f"PYTHON_UTF8_READ_ERR[{py_fp.relative_to(root_dir).as_posix()}]: {exc}")
                continue
            with _warnings.catch_warnings(record=True) as rec:
                _warnings.simplefilter("always", SyntaxWarning)
                try:
                    compile(src, str(py_fp), "exec")
                except SyntaxError as exc:
                    errs.append(f"PYTHON_SYNTAX_ERR[{py_fp.relative_to(root_dir).as_posix()}]: {exc}")
                    continue
                for w in rec:
                    errs.append(
                        f"PYTHON_SYNTAX_WARNING[{py_fp.relative_to(root_dir).as_posix()}:{w.lineno}]: {w.message}"
                    )
    return errs


_RETIRED_MWC_PATS = (
    (r"5\.154", "retired 6-site MWC alpha constant 5.154"),
    (r"6-site\s+low-reserve", "retired 6-site low-reserve regime label"),
    (r"Low-Reserve\s*\(2\.8x\)", "retired Low-Reserve (2.8x) SVG legend"),
    (r"K_R\s*=\s*0\.22", "retired dual-Kd K_R=0.22 MWC prior"),
    (r"L0\s*=\s*2\.5\s*,\s*n_eff\s*=\s*6", "retired L0=2.5 n_eff=6 MWC caption"),
    (r"~2\.8x\s*\(L0\s*=\s*2\.5\)", "retired ~2.8x (L0=2.5) MWC stat"),
)


def strip_structured_trial_blobs(html_text: str) -> str:
    """H5 helper: strip verbatim ClinicalTrials.gov/international trial registry JSON blobs before editorial prose/sponsor ban checks."""
    out = re.sub(r"const DATA_TRIALS = \[.*?\];", "const DATA_TRIALS = [];", html_text, count=1, flags=re.S)
    return re.sub(r"const DATA_INTL_TRIALS = \[.*?\];", "const DATA_INTL_TRIALS = [];", out, count=1, flags=re.S)


def _strip_historical_js_blobs(html_text: str) -> str:
    """Remove frozen-ledger DATA_EV, DATA_FORMULAS, and DATA_UPDATES lines before scanning active HTML/JS."""
    out = re.sub(r"^const DATA_(?:EV|FORMULAS|UPDATES)\s*=.*$", "", html_text, flags=re.M)
    return out


def check_biophysical_js_python_parity(
    html_text: str,
    mono_htmls: list[Path] | None = None,
    lbl: str = "index.html",
) -> list[str]:
    """Enforce zero retired 6-site/dual-Kd MWC literals across active Explorer/monograph JS & data, plus exact single-Kd formula parity."""
    errs: list[str] = []
    surfaces: list[tuple[str, str]] = [(lbl, _strip_historical_js_blobs(html_text))]
    for mp in (mono_htmls or []):
        if mp.is_file():
            surfaces.append((mp.name, _strip_historical_js_blobs(mp.read_text(encoding="utf-8"))))
    for sname, stxt in surfaces:
        for pat, desc in _RETIRED_MWC_PATS:
            if re.search(pat, stxt, re.I):
                errs.append(f"BIOPHYSICAL_JS_RETIRED_MWC[{sname}]: found {desc} ({pat})")
    # Verify single-Kd 8-protomer formula is wired in both renderMwcSarm1Svg and Tab 5 sandbox
    if "function renderMwcSarm1Svg()" in html_text:
        if "Math.pow(1 + u, 7)" not in html_text or "0.01 * u" not in html_text:
            errs.append(f"BIOPHYSICAL_JS_MWC_FORMULA_MISSING[{lbl}]: active JS lacks unified single-Kd 8-protomer MWC formula (1+u)^7 / ((1+u)^8 + L0*(1+0.01*u)^8)")
    return errs


def check_active_gnomad_v411_snapshot_parity(
    html_text: str,
    snap_fp: Path,
    lbl: str = "index.html",
) -> list[str]:
    """Assert zero un-synced gnomAD v4.1.0 LOEUF holdovers remain in active DATA_PORT, DATA_SUB, DATA_SUM, or DATA_MONOGRAPHS."""
    if not snap_fp.is_file():
        return []
    snap = json.loads(snap_fp.read_text(encoding="utf-8"))
    genes = snap.get("genes", snap)
    valid_loeufs = [float(d["loeuf"]) for d in genes.values() if isinstance(d, dict) and d.get("loeuf") is not None]
    if not valid_loeufs:
        return []
    errs: list[str] = []
    allow_thresholds = {0.6, 0.35, 0.5, 0.2, 1.0}
    allow_ctx_re = re.compile(
        r"gnomAD\s+v2\.1\.1|vs\s+gnomAD\s+v4\.1\.1|Open\s+Targets|ENST00000392086\.8|threshold|cutoff|<0\.60|<0\.35",
        re.I,
    )
    for cname in ("DATA_PORT", "DATA_SUB", "DATA_SUM", "DATA_MONOGRAPHS"):
        obj = _extract_inline_json(html_text, cname)
        if obj is None:
            continue
        blob = json.dumps(obj)
        for m in re.finditer(r"LOEUF\s*(?:is\s+|[=:<>\s]+)\s*([0-9]+\.[0-9]+)", blob):
            val = float(m.group(1))
            if val in allow_thresholds:
                continue
            if any(abs(val - ref) <= 0.005 for ref in valid_loeufs):
                continue
            ctx = blob[max(0, m.start() - 75):min(len(blob), m.end() + 75)]
            if allow_ctx_re.search(ctx):
                continue
            errs.append(f"GNOMAD_V411_ACTIVE_STALE_LOEUF[{lbl}:{cname}]: LOEUF={val} not in {len(valid_loeufs)}-gene v4.1.1 snapshot | {ctx}")
    return errs


def check_synthesis_tier_partition_arithmetic(synth_text: str, port_rows: list[dict[str, str]]) -> list[str]:
    """Assert Tier-2 decision partition label in CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md matches live port_rows."""
    errs: list[str] = []
    t2 = [r for r in port_rows if r.get("scientific_actionability_tier") == "TIER_2_FOCUSED_GATE_FIRST"]
    exp_core = sum(1 for r in t2 if r.get("decision") == "KEEP_CORE")
    exp_exp = sum(1 for r in t2 if r.get("decision") == "KEEP_EXPLORATORY_UNPROVEN")
    m = re.search(r"TIER_2_FOCUSED_GATE_FIRST[^\n]*\(`(\d+)\s+KEEP_CORE`\s*\+\s*`(\d+)\s+KEEP_EXPLORATORY`\)", synth_text)
    if not m:
        errs.append("SYNTHESIS_TIER2_LABEL_MISSING: missing dynamic Tier-2 (N KEEP_CORE + M KEEP_EXPLORATORY) label")
    else:
        obs_c, obs_e = int(m.group(1)), int(m.group(2))
        if (obs_c, obs_e) != (exp_core, exp_exp) or (obs_c + obs_e) != len(t2):
            errs.append(
                f"SYNTHESIS_TIER2_ARITHMETIC_DRIFT: label says ({obs_c} KEEP_CORE + {obs_e} KEEP_EXPLORATORY = {obs_c + obs_e}) "
                f"vs live portfolio ({exp_core} + {exp_exp} = {len(t2)})"
            )
    return errs


def check_citation_lock_doi_hygiene(lock_fp: Path) -> list[str]:
    """Assert zero banned IDs appear in lock['dois']/lock['pmids'] and zero same-prefix/journal/year duplicate-title orphan DOI collisions."""
    if not lock_fp.is_file():
        return []
    lk = json.loads(lock_fp.read_text(encoding="utf-8"))
    dois = lk.get("dois") or {}
    pmids = lk.get("pmids") or {}
    banned = {str(x).lower() for x in (lk.get("banned_mismatched_ids") or [])}
    errs: list[str] = []
    for pid in pmids:
        pl = str(pid).strip().lower()
        if pl in banned or f"pmid:{pl}" in banned:
            errs.append(f"CITATION_LOCK_BANNED_PMID_PRESENT: PMID:{pid} is listed in both pmids and banned_mismatched_ids")
    by_sig: dict[tuple[str, str, str, str], list[str]] = {}
    seen_doi_ci: dict[str, list[str]] = {}
    for doi, rec in dois.items():
        dl = str(doi).lower()
        seen_doi_ci.setdefault(dl, []).append(str(doi))
        if dl in banned:
            errs.append(f"CITATION_LOCK_BANNED_DOI_PRESENT: {doi} is listed in both dois and banned_mismatched_ids")
        if dl.startswith("10.5281/zenodo."):
            continue
        pref = dl.split("/", 1)[0]
        t_norm = re.sub(r"[^a-z0-9]+", " ", str((rec or {}).get("title") or "").lower()).strip()
        j_norm = re.sub(r"[^a-z0-9]+", " ", str((rec or {}).get("journal") or "").lower()).strip()
        yr = str((rec or {}).get("year") or "").strip()
        if len(t_norm) >= 35 and pref and j_norm and yr:
            by_sig.setdefault((pref, j_norm, yr, t_norm), []).append(doi)
    for dl, raw_keys in sorted(seen_doi_ci.items()):
        if len(raw_keys) > 1:
            errs.append(
                f"CITATION_LOCK_CASE_DUPLICATE_DOI: {sorted(raw_keys)} collide after case-folding to {dl!r}"
            )
    for (pref, j_norm, yr, t_norm), dlist in by_sig.items():
        uniq = sorted({d.lower() for d in dlist})
        if len(uniq) > 1:
            errs.append(
                f"CITATION_LOCK_DUPLICATE_TITLE_SAME_JOURNAL_YEAR_DOI: {uniq} share identical title ({t_norm[:60]!r}) in {j_norm} ({yr})"
            )
    from carbon_als.citation_lock import validate_citation_lock_integrity

    errs.extend(validate_citation_lock_integrity(lk))
    return errs


_PREPRINT_JOURNAL_TOKENS = frozenset({"biorxiv", "medrxiv", "res sq", "research square", "ssrn", "preprints"})
_MONTH_WORDS = frozenset({"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"})
_AUTHOR_YEAR_PMID_RE = re.compile(r"\b([A-Z][A-Za-z\-]{2,})\s+(19\d{2}|20\d{2})\b([^.;\n]{0,60}?)PMID:(\d{5,9})\b")


def find_unreferenced_lock_pmids(lock_fp: Path, text_sources: list[Path], *, candidate_pmids: set[str] | None = None) -> list[str]:
    """Return lock PMIDs (scoped to candidate_pmids if supplied) that do not appear in any of text_sources."""
    if not lock_fp.is_file():
        return []
    lk = json.loads(lock_fp.read_text(encoding="utf-8"))
    pmids = set((lk.get("pmids") or {}).keys())
    targets = pmids & candidate_pmids if candidate_pmids is not None else pmids
    if not targets:
        return []
    found: set[str] = set()
    for p in text_sources:
        if not p.is_file():
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"(?:PMID[:\s]*|\"pmid\"\s*:\s*\"?|pubmed\.ncbi\.nlm\.nih\.gov/)(\d{5,9})\b", txt):
            found.add(m.group(1))
    return sorted(targets - found)


def list_preprint_lock_entries(lock_fp: Path) -> list[dict[str, str]]:
    """List preprint records currently stored in verified_citations_lock.json for peer-reviewed upgrade audits."""
    if not lock_fp.is_file():
        return []
    lk = json.loads(lock_fp.read_text(encoding="utf-8"))
    out: list[dict[str, str]] = []
    for pid, rec in sorted((lk.get("pmids") or {}).items()):
        if not isinstance(rec, dict):
            continue
        j_low = str(rec.get("journal") or "").strip().lower()
        pt_low = str(rec.get("pub_types") or "").lower()
        if j_low in _PREPRINT_JOURNAL_TOKENS or "preprint" in pt_low:
            out.append({
                "pmid": str(pid),
                "journal": str(rec.get("journal") or ""),
                "year": str(rec.get("year") or ""),
                "doi": str(rec.get("doi") or ""),
                "title": str(rec.get("title") or ""),
            })
    return out


_HISTORICAL_WORK_ONLY_PREPRINTS = frozenset({"38979278", "41646374"})


def check_citation_lock_pmid_and_year_hygiene(
    lock_fp: Path,
    active_csv_paths: list[Path],
    *,
    extra_html_paths: list[Path] | None = None,
    grandfathered_preprints: frozenset[str] = _HISTORICAL_WORK_ONLY_PREPRINTS,
) -> list[str]:
    """H2 gate: catch unreferenced superseded-preprint orphan PMIDs and same-author/same-release Author-Year vs lock drift."""
    if not lock_fp.is_file():
        return []
    lk = json.loads(lock_fp.read_text(encoding="utf-8"))
    pmids: dict[str, Any] = lk.get("pmids") or {}
    errs: list[str] = []

    # 1. Superseded-preprint orphan check: if a preprint & peer-reviewed PMID share the same title, the preprint must not linger unreferenced
    by_title: dict[str, list[tuple[str, bool, str]]] = {}
    for pid, rec in pmids.items():
        if not isinstance(rec, dict):
            continue
        t_norm = re.sub(r"[^a-z0-9]+", " ", str(rec.get("title") or "").lower()).strip()
        if len(t_norm) < 35:
            continue
        j_low = str(rec.get("journal") or "").strip().lower()
        pt_low = str(rec.get("pub_types") or "").lower()
        is_pre = (j_low in _PREPRINT_JOURNAL_TOKENS) or ("preprint" in pt_low)
        by_title.setdefault(t_norm, []).append((str(pid), is_pre, str(rec.get("journal") or "")))
    superseded_preprints: dict[str, list[str]] = {}
    for t_norm, grp in by_title.items():
        if len(grp) < 2:
            continue
        peers = [pid for pid, is_pre, _ in grp if not is_pre]
        pres = [pid for pid, is_pre, _ in grp if is_pre]
        if peers and pres:
            for pre_pid in pres:
                if pre_pid not in grandfathered_preprints:
                    superseded_preprints[pre_pid] = peers
    if superseded_preprints:
        search_paths = [p for p in [*active_csv_paths, *(extra_html_paths or [])] if p and p.is_file()]
        orphan_pres = find_unreferenced_lock_pmids(lock_fp, search_paths, candidate_pmids=set(superseded_preprints))
        for pre_pid in orphan_pres:
            errs.append(
                f"CITATION_LOCK_SUPERSEDED_PREPRINT_ORPHAN: preprint PMID:{pre_pid} is unreferenced across active registries/HTML "
                f"and superseded by peer-reviewed {superseded_preprints[pre_pid]} (remove orphan preprint from verified_citations_lock.json)"
            )

    # 2. Same-author >1yr year drift & same-release inconsistent Author-Year (e.g. Bye 2025 vs Bye 2026 on same PMID in one release)
    rel_pmid_years: dict[tuple[str, str], set[str]] = {}
    for csv_fp in active_csv_paths:
        if not csv_fp.is_file():
            continue
        is_upd = csv_fp.name == "living_evidence_updates.csv"
        with csv_fp.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                rel_tag = str(row.get("release_tag") or csv_fp.name).strip() if is_upd else csv_fp.name
                row_id = str(row.get("update_id") or row.get("accession_id") or row.get("dataset_id") or row.get("evidence_id") or "?")
                blob = " ".join(str(v or "") for v in row.values())
                for m in _AUTHOR_YEAR_PMID_RE.finditer(blob):
                    au, yr_s, mid, pid = m.group(1), m.group(2), m.group(3), m.group(4)
                    if au in _MONTH_WORDS:
                        continue
                    rec = pmids.get(pid)
                    if not isinstance(rec, dict):
                        continue
                    fa = str(rec.get("first_author") or rec.get("authors") or "")
                    if not fa or au.lower() not in fa.lower():
                        continue
                    pre_ctx = blob[max(0, m.start() - 45) : m.start()]
                    post_ctx = blob[m.end() : m.end() + 20]
                    rec_t_low = str(rec.get("title") or "").strip().lower()
                    if (
                        re.search(r"\berrat(?:a|um)\b|\bcorrection\b|\bon\s+$", mid, re.I)
                        or re.search(r"\berrat(?:a|um)\b|\bcorrection\b", pre_ctx, re.I)
                        or re.match(r"^\s+on\s+PMID:", post_ctx, re.I)
                        or rec_t_low.startswith(("erratum", "correction", "author correction", "publisher correction"))
                    ):
                        continue
                    ly_m = re.search(r"\b(19\d{2}|20\d{2})\b", str(rec.get("year") or rec.get("pubdate") or ""))
                    if ly_m:
                        if abs(int(yr_s) - int(ly_m.group(1))) > 1:
                            errs.append(
                                f"CITATION_AUTHOR_YEAR_DRIFT[{csv_fp.name}:{row_id}]: '{au} {yr_s}' paired with PMID:{pid} "
                                f"whose locked year is {ly_m.group(1)} ({fa})"
                            )
                    if is_upd:
                        rel_pmid_years.setdefault((rel_tag, pid), set()).add(f"{au} {yr_s}")
    for (rel_tag, pid), labels in sorted(rel_pmid_years.items()):
        yrs = {lbl.split()[-1] for lbl in labels}
        if len(yrs) > 1:
            errs.append(
                f"CITATION_SAME_RELEASE_YEAR_INCONSISTENCY[{rel_tag}]: PMID:{pid} cited with conflicting years {sorted(labels)}"
            )
    return errs


_NON_SURNAME_TOKENS = frozenset({
    "nature", "cell", "science", "brain", "neuron", "lancet", "neurology", "neurosci", "annals",
    "frontiers", "elife", "vita", "jama", "pnas", "bmj", "commun", "chem", "biol", "med",
    "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec",
    "preprint", "abstract", "review", "study", "trial", "cohort", "update", "report", "table",
    "suppl", "figure", "data", "paper", "article", "letter", "note", "erratum", "correction",
    "als", "ftd", "wrap", "aaic", "biobank", "oxford", "emory", "munich", "sheffield", "stanford",
    "edinburgh", "roche", "biogen", "ionis", "lilly", "novartis", "sanofi", "pfizer", "zydus",
    "quralis", "trace", "sironax", "disarm", "denali", "vigil", "annexon", "apellis", "amylyx",
    "clene", "transposon", "verge", "wave", "biohaven", "janssen", "takeda", "eisai", "alector",
    "medrxiv", "biorxiv", "arxiv", "square", "research", "zenodo", "mendeley", "synapse", "pride",
    "gnomad", "gtex", "gencode", "encode", "clinvar", "chembl", "pubchem", "uniprot", "depmap",
    "finngen", "genebass", "reactome", "string", "mobidb", "omnipath", "pharos", "swissadme",
    "snaptron", "spliceai", "opencravat", "dementia", "genetics", "genomics", "pathology",
    "immunology", "pharmacology", "neuroscience", "neuropathology", "therapeutics", "diagnostics",
    "biomarkers", "proteomics", "transcriptomics", "metabolomics", "lipidomics", "epigenetics",
    "multiomics", "single", "bulk", "human", "mouse", "rat", "primate", "phase", "stage", "tier",
    "part", "week", "month", "year", "day", "open", "live", "post", "prior", "early", "late",
    "mid", "parkinson", "alzheimer", "huntington", "european", "african", "asian", "hispanic",
})
_HISTORICAL_SENIOR_AUTHOR_ALLOWLIST = frozenset({
    ("38514618", "chi"),
    ("1271053", "bryant"),
    ("39079071", "bedlack"),
    ("36746631", "thatcher"),
    ("41332610", "fratta"),
    ("19448625", "bolanos"),
    ("10.1016/j.imbio.2025.153003", "woodruff"),
})
_AUTHOR_TIGHT_CIT_RE = re.compile(
    r"(?:^|[\s(\[;,\x22'])(?:([A-Z][a-z]{2,}(?:-[A-Z][a-z]+)?)\s*(?:,|&|/|and)\s+)?([A-Z][a-z]{2,}(?:-[A-Z][a-z]+)?)\s+(?:et\s+al\.?\s+)?"
    r"(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+)?(19\d{2}|20\d{2})\s*"
    r"[,;:\(\[\s]{1,4}(?:PMID:(\d{5,9})|DOI:(10\.\d{4,9}/[^\s,;)\]\x22'}]+))"
)
_AUTHOR_CLAUSE_DOI_RE = re.compile(
    r"(?:^|[\s(\[;,\x22'])(?:([A-Z][a-z]{2,}(?:-[A-Z][a-z]+)?)\s*(?:,|&|/|and)\s+)?([A-Z][a-z]{2,}(?:-[A-Z][a-z]+)?)\s+(?:(?:et\s+al\.?\s+)?(?:19\d{2}|20\d{2})|et\s+al\.?)"
    r"((?:(?!\.\s)[^;\n]){0,55}?)DOI:(10\.\d{4,9}/[^\s,;)\]\x22'}]+)"
)
_CLAUSE_BREAKER_RE = re.compile(
    r"\b(?:vs\.?|versus|alongside|beside|following|erratum|correction|paired|unlike|opposes|matching|and|comparing|citing|PMID:|DOI:)\b",
    re.I,
)


def _norm_ascii_surname(text: str) -> str:
    import unicodedata

    raw = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z\- ]+", "", raw).strip()


def _extract_locked_first_author_surname(rec: dict[str, Any]) -> str:
    fa = str((rec or {}).get("first_author") or "").strip()
    if not fa:
        return ""
    if "," in fa:
        return _norm_ascii_surname(fa.split(",", 1)[0])
    toks = [t for t in fa.split() if t]
    if len(toks) >= 2 and re.fullmatch(r"[A-Z]{1,4}\.?", toks[-1]):
        return _norm_ascii_surname(" ".join(toks[:-1]))
    return _norm_ascii_surname(toks[0])


_LOCK_CACHE_C1: dict[tuple[str, int, int], tuple[dict[str, Any], dict[str, Any]]] = {}


def check_author_citation_proximity_concordance(
    lock_fp: Path,
    active_csv_paths: list[Path],
    *,
    html_text: str | None = None,
    lbl: str = "index.html",
) -> list[str]:
    """C1 gate: flag direct Author-Year/Author-et-al -> PMID/DOI bindings whose author disagrees with verified_citations_lock.json."""
    if not lock_fp.is_file():
        return []
    st = lock_fp.stat()
    ck = (str(lock_fp.resolve()), st.st_mtime_ns, st.st_size)
    cached_lk = _LOCK_CACHE_C1.get(ck)
    if cached_lk is None:
        lk = json.loads(lock_fp.read_text(encoding="utf-8"))
        cached_lk = (
            lk.get("pmids") or {},
            {str(k).lower(): v for k, v in (lk.get("dois") or {}).items()},
        )
        _LOCK_CACHE_C1[ck] = cached_lk
    pmids, dois = cached_lk
    errs: list[str] = []
    seen: set[tuple[str, str, str]] = set()

    def _author_matches_record(cand_surnames: list[str], rec: dict[str, Any]) -> bool:
        fa_s = _extract_locked_first_author_surname(rec)
        all_au = _norm_ascii_surname(str(rec.get("authors") or ""))
        if not fa_s:
            return True
        for au_n in cand_surnames:
            if au_n and (au_n in fa_s or fa_s in au_n or (all_au and au_n in all_au)):
                return True
        return False

    def _resolve_cit_rec(pid: str | None, cit_key: str) -> dict[str, Any] | None:
        rec = pmids.get(pid) if pid else dois.get(cit_key)
        if not isinstance(rec, dict):
            return None
        if not rec.get("first_author") and rec.get("pmid"):
            p_rec = pmids.get(re.sub(r"^PMID[:\s]*", "", str(rec.get("pmid") or "").strip(), flags=re.I))
            if isinstance(p_rec, dict) and p_rec.get("first_author"):
                return {**rec, "first_author": p_rec.get("first_author"), "authors": p_rec.get("authors") or rec.get("authors")}
        return rec

    def _check_blob(src_lbl: str, blob: str) -> None:
        has_doi = "DOI:" in blob
        if not has_doi and "PMID:" not in blob:
            return
        for m in _AUTHOR_TIGHT_CIT_RE.finditer(blob):
            au1, au2, pid, doi = m.group(1), m.group(2), m.group(4), m.group(5)
            au1_n = _norm_ascii_surname(au1) if au1 else ""
            au2_n = _norm_ascii_surname(au2)
            cands = [x for x in (au1_n, au2_n) if x and x not in _NON_SURNAME_TOKENS]
            if not cands or au2_n in _NON_SURNAME_TOKENS:
                continue
            cit_key = pid if pid else (doi or "").lower().rstrip(".")
            if doi and cit_key.startswith("10.5281/zenodo."):
                continue
            if any((cit_key, c) in _HISTORICAL_SENIOR_AUTHOR_ALLOWLIST for c in cands):
                continue
            rec = _resolve_cit_rec(pid, cit_key)
            if not isinstance(rec, dict):
                continue
            if not _author_matches_record(cands, rec):
                disp_au = f"{au1}/{au2}" if (au1 and au1_n not in _NON_SURNAME_TOKENS) else au2
                sig = (src_lbl, au2_n, cit_key)
                if sig not in seen:
                    seen.add(sig)
                    cid_str = f"PMID:{pid}" if pid else f"DOI:{cit_key}"
                    errs.append(
                        f"AUTHOR_CITATION_MISMATCH[{src_lbl}]: '{disp_au}' paired directly with {cid_str} "
                        f"whose locked first_author is {rec.get('first_author')!r} ({str(rec.get('title') or '')[:70]!r})"
                    )
        if not has_doi:
            return
        for m in _AUTHOR_CLAUSE_DOI_RE.finditer(blob):
            au1, au2, mid, doi = m.group(1), m.group(2), m.group(3) or "", m.group(4)
            au1_n = _norm_ascii_surname(au1) if au1 else ""
            au2_n = _norm_ascii_surname(au2)
            cands = [x for x in (au1_n, au2_n) if x and x not in _NON_SURNAME_TOKENS]
            cit_key = doi.lower().rstrip(".")
            if not cands or au2_n in _NON_SURNAME_TOKENS or cit_key.startswith("10.5281/zenodo."):
                continue
            if _CLAUSE_BREAKER_RE.search(mid):
                continue
            if any((cit_key, c) in _HISTORICAL_SENIOR_AUTHOR_ALLOWLIST for c in cands):
                continue
            rec = _resolve_cit_rec(None, cit_key)
            if not isinstance(rec, dict):
                continue
            if not _author_matches_record(cands, rec):
                disp_au = f"{au1}/{au2}" if (au1 and au1_n not in _NON_SURNAME_TOKENS) else au2
                sig = (src_lbl, au2_n, cit_key)
                if sig not in seen:
                    seen.add(sig)
                    errs.append(
                        f"AUTHOR_CITATION_MISMATCH[{src_lbl}]: '{disp_au}' paired in-clause with DOI:{cit_key} "
                        f"whose locked first_author is {rec.get('first_author')!r} ({str(rec.get('title') or '')[:70]!r})"
                    )

    for csv_fp in active_csv_paths:
        if not csv_fp.is_file():
            continue
        with csv_fp.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                rid = str(row.get("update_id") or row.get("accession_id") or row.get("living_id") or row.get("evidence_id") or "?")
                _check_blob(f"{csv_fp.name}:{rid}", " ".join(str(v or "") for v in row.values()))
    if html_text:
        for var_name in ("DATA_SUM", "DATA_RELEASE_META", "DATA_MONOGRAPHS"):
            obj = _extract_inline_json(html_text, var_name)
            if obj is not None:
                _check_blob(f"{lbl}:{var_name}", json.dumps(obj, ensure_ascii=False))
    return errs


def check_compiled_bare_pdb_coverage(htxt: str, expected_pdb_ids: list[str] | set[str], lbl: str = "index.html") -> list[str]:
    """H4 helper: assert every expected 4-character PDB ID appears in the compiled ACC_TOKEN_RE bare-PDB alternation."""
    m = re.search(r"PDB\[:\\s\]\+\(\[0-9\]\[A-Za-z0-9\]\{3\}\)\|\(([^)]+)\)", htxt)
    if not m:
        return [f"{lbl}: missing ACC_TOKEN_RE bare-PDB alternation"]
    bare_set = {x.strip().upper() for x in m.group(1).split("|") if x.strip()}
    missing = sorted({str(p).strip().upper() for p in expected_pdb_ids if str(p).strip()} - bare_set)
    if missing:
        return [f"{lbl}: bare PDB auto-linker missing active PDB IDs: {missing[:20]}"]
    return []


def check_renderer_dynamic_pdb_and_contrast_hygiene(carbon_root: Path) -> list[str]:
    """H4 gate: enforce dynamic bare-PDB builder wiring and ban hardcoded 'NNN candidate-linked rows' in Explorer renderer templates."""
    sdir = carbon_root / "work" / "phase4_final_synthesis" / "scripts"
    if not sdir.is_dir():
        return []
    errs: list[str] = []
    for req_fn in ("02_render_phase4_synthesis.py", "_monograph_compiler.py"):
        fp = sdir / req_fn
        if fp.is_file():
            txt = fp.read_text(encoding="utf-8")
            if "build_dossier_js_svg_core(" not in txt:
                errs.append(
                    f"RENDERER_STATIC_PDB_REGEX: {req_fn} must call build_dossier_js_svg_core(...) instead of static DOSSIER_JS_SVG_CORE"
                )
    hardcoded_linked_re = re.compile(r"\b\d{3}\s+candidate-linked\s+rows\b")
    for py_fp in sorted(sdir.glob("*.py")):
        if py_fp.name.startswith("test_"):
            continue
        txt = py_fp.read_text(encoding="utf-8", errors="ignore")
        m = hardcoded_linked_re.search(txt)
        if m:
            errs.append(
                f"RENDERER_HARDCODED_CONTRAST_COUNT: {py_fp.name} hardcodes {m.group(0)!r} "
                f"(derive dynamically from DATA_FORMULAS.filter(x => x.cid).length)"
            )
    return errs


def check_evaluator_no_hardcoded_benchmark_pass(script_paths: list[Path]) -> list[str]:
    """AST gate banning literal True assigned to 'published_benchmark_passed' and literal ISO timestamps on 'fetched_at_utc'."""
    import ast as _ast

    errs: list[str] = []
    iso_re = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
    for fp in script_paths:
        if not fp.is_file():
            continue
        try:
            tree = _ast.parse(fp.read_text(encoding="utf-8"), filename=str(fp))
        except SyntaxError as exc:
            errs.append(f"EVALUATOR_AST_SYNTAX_ERR[{fp.name}]: {exc}")
            continue
        for node in _ast.walk(tree):
            if isinstance(node, _ast.Dict):
                for k_node, v_node in zip(node.keys, node.values):
                    if not isinstance(k_node, _ast.Constant) or not isinstance(k_node.value, str):
                        continue
                    if k_node.value == "published_benchmark_passed":
                        if isinstance(v_node, _ast.Constant) and v_node.value is True:
                            errs.append(
                                f"EVALUATOR_HARDCODED_BENCHMARK_PASS[{fp.name}:L{getattr(v_node, 'lineno', 0)}]: "
                                "'published_benchmark_passed' must be computed dynamically from assertions, not literal True"
                            )
                    elif k_node.value == "fetched_at_utc":
                        if isinstance(v_node, _ast.Constant) and isinstance(v_node.value, str) and iso_re.match(v_node.value):
                            errs.append(
                                f"EVALUATOR_HARDCODED_FETCH_TIMESTAMP[{fp.name}:L{getattr(v_node, 'lineno', 0)}]: "
                                f"'fetched_at_utc' hardcodes static timestamp {v_node.value!r}"
                            )
    return errs


_RETIRED_AUDIT_ACTIVE_PATS = (
    (r"WO2023235719A1", "404 patent identifier WO2023235719A1 (use WO2023235719A2)"),
    (r"41/52\s+attrition", "inverted retention phrase '41/52 attrition'"),
    (r"All\s+995\s+ChEMBL\s+ATG4B", "overstated 'All 995 ChEMBL ATG4B' claim"),
    (r"995\s+inhibitors,\s*0\s+activators", "conflated '995 inhibitors, 0 activators' claim"),
    (r"0/995\s+ChEMBL\s+activators\s*\(all\s+inhibitors\)", "overstated '0/995 ChEMBL activators (all inhibitors)' claim"),
    (r"safety\s+termination\s+of\s+VRG50635", "misstated VRG50635 stopping reason ('lack of risk-benefit data')"),
    (r">85[\-\u2013]90%", "unverified absolute '>85-90%' Freedman PET saturation floor"),
    (r"TDI-6570\s+CID:137943015\s+rescuing\s+TDP-43\s+Q331K\s+mouse\s+splicing\s*&\s*iPSC", "merged mouse TDI-6570 / human SS-1386 cGAS claim"),
    (r"Suppl\.\s*Data\s*6\s+gene\s+P=0\.00334", "mislabeled Hop 2026 Supplementary Data 3 (MOESM6) as Suppl. Data 6"),
    (r">90[\-\u2013]95%\s+plasma\s+cADPR\s+is\s+ecto-CD38|plasma\s+cADPR\s+is\s+>90[\-\u2013]95%\s+(?:ecto-)?CD38", "unqualified '>90-95% plasma cADPR is CD38' claim"),
    (r"10\.1038/s41588-025-02293-0", "banned orphan Arabidopsis DOI 10.1038/s41588-025-02293-0"),
    (r"(?<!from ')(?<!labeled ')\b(?:Open Targets|OT)\s+v2\.1\.1\b", "retired active 'Open Targets / OT v2.1.1' constraint label"),
    (r"\b68-gene\s+gnomAD\b", "stale '68-gene gnomAD' count (use 72 queried / 69 comparable)"),
    (r"\bcrystal\s+inhibitor\s+G150\b", "retired PDB 9MDC co-crystal G150 mislabel (G150 is cross-docked from PDB 6MJW; 9MDC co-crystal is Compound 36 A1BJA)"),
    (r"\bspared\s+O60229-4\b", "retired KALRN UniProt O60229-4 Kalirin-7 mislabel (spared Kalirin-7 is O60229-2; O60229-4 is DUET/TRAD)"),
    (r"\bO60229-4\s+1,663\s*aa\b", "retired KALRN O60229-4 1,663 aa mislabel (Kalirin-7 1,663 aa is O60229-2)"),
    (r"\b180\.2\s*kb\s+upstream\b", "stale KALRN Kalirin-7 180.2 kb distance (exact GENCODE v46 is 181.2 kb / 181,242 bp)"),
    (r"\bSEP\s*62\b", "raw CCD phosphoserine code 'SEP 62' on active surface (use 'pSer62')"),
    (r"\b1-bp\s+(?:CLCN3/NEK1|NEK1/CLCN3)\s+bidirectional\s+promoter\b", "retired '1-bp bidirectional promoter' shorthand (GENCODE v46 adjacent 0-bp gene spans; MANE TSSs 7,995 bp apart)"),
    (r"\bPMID:36752105\b", "retired off-topic PMID:36752105 (real ANXA11 D40I OPMD1 paper is Marquez 2023 PMID:36651622)"),
    (r"\bPMID:40772748\b", "retired off-topic PMID:40772748 (real Muqaku 2025 PXD062419 native CSF peptidomics paper is PMID:40681694)"),
    (r"74\.2%\s*\(46/62\)", "retired bundled '74.2% (46/62)' NPC inhibition closure (use decoupled 20/62 hard-closed vs 26/62 germline-discordant matrix)"),
    (r"\bNUP214\b[^\n]{0,40}\b1917[\-\u2013]1982\b", "retired truncated 5DIS NUP214 span 1917-1982 (full 45-residue span is 1917-2026)"),
    (r"\bULR_SMN_CY\b", "internal compound key 'ULR_SMN_CY' (use NMR tool compound SMN-CY, PDB 8CF2)"),
    (r"\bMarquez\s+2023\b", "misattributed author 'Marquez 2023' on PMID:36651622 (first author is Natera-de Benito D et al. 2023)"),
    (r"\bW40-QC-1\b", "internal wave label 'W40-QC-1' on active public surface (use RUN-P4-035)"),
    (r"\bPMID:43203776\b", "retired unresolvable AAIC BIOMIND PubMed numeric ID (use DOI:10.1002/alz71967_000914 / PMC13879796)"),
    (r"\bUNITE-ALS\s+(?:safety\s+early\s+termination|liver-toxicity\s+termination)\b", "retired UNITE-ALS termination claim (live EU CTIS 2025-522580-15-00 is temporary enrollment halt HALTED)"),
    (r"\b32SR\s*\(NLRP3\s+hERG\)|Roche\s+pyridazino-indole\s+inhibitor\s*\(PDB\s+32SR", "retired PDB 32SR scaffold mislabel (bound ligand A1KFL is phenolic-pyridazine template)"),
    (r"\bExon-10a\s+dPSI\s*=\s*\+0\.243\b", "retired ATG4B dPSI=+0.243 mislabel (Brown MOESM11 deltaPSI=+0.215, KD PSI=0.243)"),
    (r"\bctrl\s+PSI\s+0\.026\b", "retired ATG4B ctrl PSI 0.026 mislabel (Brown MOESM11 control_e_psi=0.000)"),
)

_ACTIVE_NON_LOG_SUPERSEDED_PATS = (
    (r"\bunresolved\s+pending\s+Synapse\s+weights\b", "stale active-surface 'unresolved pending Synapse weights' (resolved in v2.12.9 UPD-2026-12-15-08)"),
)

_UNPROVEN_INSILICO_PROVES_RE = re.compile(
    r"\b(?:AlphaFold\s*3|AF3|AFDB|AutoDock\s+Vina|TxGemma|CellGemma|Borzoi)\b",
    re.IGNORECASE,
)

_POST_SANITIZER_SCAR_PATS = (
    (r"factorial\s+combination-contribution\s+principles\s+\d", "blind '21 CFR 300.50' substitution scar inside metric/prose"),
    (r"\bCombinatorial\s+(?:evaluates|tests|compares|assesses|gates)\b", "missing subject noun after blind 'Stage 2 -> Combinatorial' substitution"),
    (r"\bweighted\s+low\s+on\s+PDB\b", "subject-loss fusion scar after stripping EV-* token"),
    (r"(?<=[.!?]\s)[a-z]+\s+combination-contribution\b", "sentence-initial lowercase substitution scar"),
    (r"\b[Aa]\s+(?:antemortem|unadjusted|oligodendrocyte|exploratory)\b", "indefinite-article vowel-swap scar after sanitizer substitution"),
    (r"\b(?:pH-polarity|polarity|safety|splicing|mechanism|clinical|pathway|trial|genomic|proteomic)\s+inspecting\b", "awkward 'auditing -> inspecting' sanitizer substitution scar"),
)

_BARRETTO_VISIUM_MISATTR_PATS = (
    (r"\bNYGC\s+Visium\s+lumbar\s+ventral\s+horn\b", "Barretto GSE330224 lumbar Visium mislabeled as NYGC"),
    (r"\bNYGC\s+lumbar\s+Visium\s+ventral\s+horn\b", "Barretto GSE330224 lumbar Visium mislabeled as NYGC"),
    (r"\bNYGC\s+GSE330224\b", "Barretto GSE330224 prefixed with NYGC"),
    (r"\bnon-overlapping\s+NYGC\s+Visium\s+motor-cortex\s+donors\b", "Barretto GSE330224 motor-cortex Visium mislabeled as NYGC"),
    (r"\bin\s+NYGC\s+lumbar\s+spinal\s+microglia\b", "Barretto GSE330130 lumbar microglia mislabeled as NYGC"),
    (r"\bBarretto\s+2026\s+NYGC\s+lumbar\b", "Barretto GSE330130 multi-biobank lumbar cohort labeled NYGC"),
)


_RETIRED_AUDIT_ACTIVE_HINTS = (
    "wo2023235719a1", "41/52", "995", "995", "0/995", "vrg50635", ">85", "tdi-6570",
    "0.00334", "cadpr", "10.1038/s41588-025-02293-0", "v2.1.1", "68-gene", "g150",
    "o60229-4", "o60229-4", "180.2", "sep", "1-bp", "36752105", "40772748", "74.2%",
    "nup214", "ulr_smn_cy", "marquez", "w40-qc-1", "43203776", "unite-als", "32sr",
    "0.243", "0.026",
)
_RETIRED_AUDIT_ACTIVE_COMPILED = tuple(
    (re.compile(p, re.I), p, d, _RETIRED_AUDIT_ACTIVE_HINTS[i] if i < len(_RETIRED_AUDIT_ACTIVE_HINTS) else "")
    for i, (p, d) in enumerate(_RETIRED_AUDIT_ACTIVE_PATS)
)
_ACTIVE_NON_LOG_SUPERSEDED_COMPILED = tuple((re.compile(p, re.I), p, d) for p, d in _ACTIVE_NON_LOG_SUPERSEDED_PATS)
_POST_SANITIZER_SCAR_HINTS = (
    "combination-contribution",
    "Combinatorial",
    "PDB",
    "combination-contribution",
    "",
    "inspecting",
)
_POST_SANITIZER_SCAR_COMPILED = tuple(
    (re.compile(p), p, d, _POST_SANITIZER_SCAR_HINTS[i] if i < len(_POST_SANITIZER_SCAR_HINTS) else "")
    for i, (p, d) in enumerate(_POST_SANITIZER_SCAR_PATS)
)
_BARRETTO_VISIUM_COMPILED = tuple((re.compile(p, re.I), p, d) for p, d in _BARRETTO_VISIUM_MISATTR_PATS)


def check_barretto_visium_attribution_parity(
    html_text: str,
    mono_htmls: list[Path] | None = None,
    lbl: str = "index.html",
    active_csv_paths: list[Path] | None = None,
) -> list[str]:
    """Assert zero residual Barretto GSE330224/GSE330130 NYGC misattributions across full compiled HTML, monographs, and active CSVs."""
    errs: list[str] = []
    surfaces: list[tuple[str, str]] = [(lbl, html_text)]
    for mp in (mono_htmls or []):
        if mp.is_file():
            surfaces.append((mp.name, mp.read_text(encoding="utf-8")))
    for cfp in (active_csv_paths or []):
        if cfp.is_file():
            surfaces.append((cfp.name, cfp.read_text(encoding="utf-8-sig")))
    for sname, stxt in surfaces:
        if "nygc" not in stxt.lower():
            continue
        for cre, pat, desc in _BARRETTO_VISIUM_COMPILED:
            if cre.search(stxt):
                errs.append(f"BARRETTO_NYGC_MISATTRIBUTION[{sname}]: found {desc} ({pat})")
    return errs


def check_active_surface_retired_audit_claims(
    html_text: str,
    mono_htmls: list[Path] | None = None,
    lbl: str = "index.html",
    active_csv_paths: list[Path] | None = None,
    extra_json_paths: list[Path] | None = None,
) -> list[str]:
    """Assert zero retired v2.12.1 external-audit strings survive across active Explorer, monograph, CSV, and optional JSON surfaces."""
    errs: list[str] = []
    surfaces: list[tuple[str, str]] = [(lbl, _strip_historical_js_blobs(html_text))]
    for mp in (mono_htmls or []):
        if mp.is_file():
            surfaces.append((mp.name, _strip_historical_js_blobs(mp.read_text(encoding="utf-8"))))
    for cfp in (active_csv_paths or []):
        if cfp.is_file():
            surfaces.append((cfp.name, cfp.read_text(encoding="utf-8-sig")))
    for jfp in (extra_json_paths or []):
        if jfp.is_file():
            j_txt = re.sub(r'"banned_ids"\s*:\s*\[[^\]]*\]', '"banned_ids":[]', jfp.read_text(encoding="utf-8"))
            surfaces.append((jfp.name, j_txt))
    for sname, stxt in surfaces:
        stxt_low = stxt.lower()
        for cre, pat, desc, hint in _RETIRED_AUDIT_ACTIVE_COMPILED:
            if hint and hint not in stxt_low:
                continue
            if cre.search(stxt):
                errs.append(f"RETIRED_AUDIT_CLAIM_ACTIVE[{sname}]: found {desc} ({pat})")
        if sname != "living_evidence_updates.csv" and "synapse" in stxt_low:
            for cre, pat, desc in _ACTIVE_NON_LOG_SUPERSEDED_COMPILED:
                if cre.search(stxt):
                    errs.append(f"SUPERSEDED_ACTIVE_CLAIM[{sname}]: found {desc} ({pat})")
    return errs


def check_unproven_model_polarity_in_dossiers(
    html_text: str,
    lbl: str = "index.html",
) -> list[str]:
    """Assert zero unproven exploratory in-silico models (AF3/AFDB/Vina/TxGemma/CellGemma/Borzoi) appear in green proves_bullets."""
    errs: list[str] = []
    data_sum = _extract_inline_json(html_text, "DATA_SUM")
    if not isinstance(data_sum, dict):
        return errs
    for eid, entry in sorted(data_sum.items()):
        if not isinstance(entry, dict):
            continue
        tv = entry.get("triage_v2")
        if not isinstance(tv, dict):
            continue
        for item in tv.get("proves_bullets") or []:
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                title, body = str(item[0]), str(item[1])
            else:
                title, body = "", str(item)
            combined = f"{title} {body}"
            m = _UNPROVEN_INSILICO_PROVES_RE.search(combined)
            if m:
                errs.append(
                    f"UNPROVEN_MODEL_IN_GREEN_PROVES[{lbl}@{eid}]: green proves_bullets cites exploratory in-silico engine "
                    f"{m.group(0)!r} (move unproven model predictions to amber disproves_bullets or technical drawers)"
                )
    return errs


def check_post_sanitizer_grammar_scars(
    html_text: str,
    mono_htmls: list[Path] | None = None,
    lbl: str = "index.html",
) -> list[str]:
    """Assert zero blind-token-substitution grammar scars appear in compiled public Explorer or monograph HTML."""
    errs: list[str] = []
    surfaces: list[tuple[str, str]] = [(lbl, html_text)]
    for mp in (mono_htmls or []):
        if mp.is_file():
            surfaces.append((mp.name, mp.read_text(encoding="utf-8")))
    for sname, stxt in surfaces:
        for cre, pat, desc, hint in _POST_SANITIZER_SCAR_COMPILED:
            if hint and hint not in stxt:
                continue
            if cre.search(stxt):
                errs.append(f"POST_SANITIZER_SCAR[{sname}]: found {desc} ({pat})")
    return errs


def check_run_artifact_chronology(carbon_root: Path) -> list[str]:
    """Assert RUN-P4-* JSON generated_utc timestamps stay strictly monotonic against analysis_runs.csv and RUN-P4-001/002."""
    import csv

    ar_fp = carbon_root / "registries" / "analysis_runs.csv"
    out_dir = carbon_root / "work" / "phase4_final_synthesis" / "outputs"
    if not ar_fp.is_file() or not out_dir.is_dir():
        return []
    with ar_fp.open(encoding="utf-8-sig", newline="") as fh:
        runs = {r["analysis_run_id"]: r for r in csv.DictReader(fh)}
    r1 = runs.get("RUN-P4-001", {}).get("run_timestamp_utc", "")
    r2 = runs.get("RUN-P4-002", {}).get("run_timestamp_utc", "")
    errs: list[str] = []
    if not r1 or not r2:
        return errs
    if not (r1 < r2):
        errs.append(f"RUN_CHRONOLOGY_BUILD_ORDER: expected RUN-P4-001 ({r1}) < RUN-P4-002 ({r2})")
    p4_other: list[tuple[int, str, str]] = []
    for rid, row in runs.items():
        m = re.fullmatch(r"RUN-P4-(\d+)", rid)
        if m and rid not in {"RUN-P4-001", "RUN-P4-002"}:
            ts = str(row.get("run_timestamp_utc", "")).strip()
            p4_other.append((int(m.group(1)), rid, ts))
            if ts and not (ts < r1):
                errs.append(f"RUN_CHRONOLOGY_UPSTREAM_AFTER_BUILD[{rid}]: {ts} must be < RUN-P4-001 ({r1})")
    latest_rid = max(p4_other, key=lambda x: x[0])[1] if p4_other else ""
    for _, rid, ts in p4_other:
        pref = rid.lower().replace("-", "_")
        for jp in sorted(out_dir.glob(f"{pref}*.json")):
            try:
                obj = json.loads(jp.read_text(encoding="utf-8"))
            except Exception:
                continue
            gen_ts = str(obj.get("generated_utc", "")).strip()
            rel_ts = str(obj.get("release_as_of_utc", "")).strip()
            if gen_ts and not (gen_ts < r1):
                errs.append(f"RUN_ARTIFACT_GENERATED_AFTER_BUILD[{rid}]: {jp.name} generated_utc ({gen_ts}) must be < RUN-P4-001 ({r1})")
            if rel_ts and ts and not (rel_ts <= ts):
                errs.append(f"RUN_ARTIFACT_ASOF_AFTER_REG[{rid}]: {jp.name} release_as_of_utc ({rel_ts}) must be <= analysis_runs ({ts})")
            if rid == latest_rid and gen_ts and ts and not (gen_ts <= ts):
                errs.append(f"RUN_ARTIFACT_LATEST_GEN_AFTER_REG[{rid}]: {jp.name} generated_utc ({gen_ts}) must be <= analysis_runs ({ts})")
    return errs


_NAMED_VERSION_PMID_RE = re.compile(
    r"\b(?P<db>hu\.MAP|starBase|MobiDB|Pharos|AlphaGenome|gnomAD|GTEx|GENCODE|FinnGen|ChEMBL)\s+"
    r"(?:v|r)?(?P<maj>\d+)(?:\.\d+)?\b"
    r"(?P<between>[^.;\n]{0,40}?)\bPMID:(?P<pmid>\d{7,8})\b",
    re.I,
)


def check_named_version_pmid_drift(
    surfaces: list[tuple[str, str]],
    lock_path: Path,
) -> list[str]:
    """Flag prose citing '<Database> <Major>.<Minor> ... PMID:<id>' when the locked PubMed title names a different major version."""
    if not lock_path.is_file():
        return []
    lock = json.loads(lock_path.read_text(encoding="utf-8-sig"))
    pmids_map = lock.get("pmids", {})
    errs: list[str] = []
    seen: set[tuple[str, str, str, str]] = set()
    for sname, stxt in surfaces:
        for m in _NAMED_VERSION_PMID_RE.finditer(stxt):
            db = m.group("db")
            cited_maj = m.group("maj")
            between = m.group("between") or ""
            pmid = m.group("pmid")
            if re.search(r"\b(?:lineage|vs\.?|versus|prev|prior|supersed|legacy)\b", between, re.I):
                continue
            rec = pmids_map.get(pmid)
            if not isinstance(rec, dict):
                continue
            title = str(rec.get("title") or "")
            if not title:
                continue
            # Match same DB stem with explicit major version in PubMed title (allowing 'hu.map3.0' or 'hu.MAP 2.0' or 'starBase v2.0')
            db_pat = re.escape(db).replace(r"\.", r"\.?")
            tm = re.search(rf"\b{db_pat}\s*(?:v|r)?(?P<tmaj>\d+)(?:\.\d+)?\b", title, re.I)
            if tm and tm.group("tmaj") != cited_maj:
                key = (sname, db.lower(), cited_maj, pmid)
                if key not in seen:
                    seen.add(key)
                    errs.append(
                        f"NAMED_VERSION_PMID_DRIFT[{sname}]: cites '{db} {cited_maj}' with PMID:{pmid}, "
                        f"whose locked PubMed title specifies major version '{tm.group('tmaj')}' ({title[:90]!r})"
                    )
    return errs


def check_release_bullet_bold_and_dynamic_workbench(
    html_text: str,
    carbon_root: Path,
    lbl: str = "index.html",
) -> list[str]:
    """Assert latest RELEASE_META bullets satisfy formatRelBullet <=64-char bolding and Replication Workbench avoids hardcoded RUN-P4 tooltips."""
    errs: list[str] = []
    rel_meta = _extract_inline_json(html_text, "DATA_RELEASE_META")
    if isinstance(rel_meta, list) and rel_meta:
        top = rel_meta[0]
        tag = str(top.get("tag", ""))
        for idx, b in enumerate(top.get("bullets") or [], start=1):
            bs = str(b)
            col_i = bs.find(": ")
            if col_i <= 0 or col_i > 64:
                errs.append(
                    f"RELEASE_BULLET_UNBOLDED[{lbl}@{tag}#{idx}]: ': ' index={col_i} exceeds formatRelBullet 64-char bold limit ({bs[:75]!r})"
                )
        top_blob = " ".join([str(top.get("digest") or ""), *(str(b) for b in (top.get("bullets") or []))])
        m_ci = re.search(r"\bfrozen-CSV\b|\bfrozen\s+historical\s+ledgers?\b", top_blob, re.I)
        if m_ci:
            errs.append(
                f"RELEASE_HOME_CI_JARGON[{lbl}@{tag}]: latest Home release card contains internal CI jargon {m_ci.group(0)!r} (use 'historical archive tables unchanged' or omit)"
            )
    wb_js_fp = carbon_root / "work" / "phase4_final_synthesis" / "scripts" / "_replication_sandboxes_js.py"
    if wb_js_fp.is_file():
        wb_txt = wb_js_fp.read_text(encoding="utf-8")
        m_hard = re.search(r"see\s+RUN-P4-002\s+and\s+RUN-P4-\d+", wb_txt)
        if m_hard:
            errs.append(
                f"HARDCODED_WORKBENCH_RUN_TOOLTIP[{wb_js_fp.name}]: found {m_hard.group(0)!r}; derive dynamically from DATA_UPDATES[0].ancs"
            )
    return errs


_OPEN_WS_PATENT_OR_TRIAL_RE = re.compile(
    r"\b(?:WO20\d+|US20\d+|Preclinical\s+ASO|IND-Enabling|Ph[123]\w*|Licensed)\b",
    re.I,
)


def check_whitespace_tier_consistency(
    port_rows: list[dict[str, str]],
    trials_rows: list[dict[str, str]],
    html_text: str,
    helpers_mod,
    lbl: str = "index.html",
) -> list[str]:
    """Verify deterministic 4-band whitespace classification, trial-ledger consistency, Hybrid-1 ordering, and HTML DATA_PORT parity."""
    errs: list[str] = []
    ws_order = getattr(helpers_mod, "WHITESPACE_ORDER", {})
    tier_order = getattr(helpers_mod, "TIER_ORDER", {})
    crowd_map = getattr(helpers_mod, "CROWDING_CLASS_MAP", {})
    ws_by_acc: dict[str, str] = {}
    ws_annotated: list[dict[str, str]] = []
    for r in port_rows:
        acc = r.get("accession_id", "?")
        pid = r.get("portfolio_id", "?")
        tier = r.get("scientific_actionability_tier", "")
        t_ord = tier_order.get(tier, 99)
        try:
            ws = helpers_mod.resolve_whitespace_tier(r)
        except Exception as exc:
            errs.append(f"WHITESPACE_RESOLVE_ERROR[{acc}]: {exc}")
            continue
        if ws not in ws_order:
            errs.append(f"WHITESPACE_UNKNOWN_ENUM[{acc}]: {ws!r}")
            continue
        if t_ord <= 4 and ws == "NON_THERAPEUTIC_OR_EXCLUDED":
            errs.append(f"WHITESPACE_ACTIVE_THERAPEUTIC_UNBANDED[{acc}]: tier={tier} cannot be NON_THERAPEUTIC_OR_EXCLUDED")
        if t_ord >= 5 and ws != "NON_THERAPEUTIC_OR_EXCLUDED":
            errs.append(f"WHITESPACE_NON_THERAPEUTIC_MISBANDED[{acc}]: tier={tier} must be NON_THERAPEUTIC_OR_EXCLUDED, got {ws}")
        if ws == "OPEN_WHITESPACE":
            crowd = str(crowd_map.get(pid, ""))
            crowd_clean = re.sub(r"0\s+Claims\s+in\s+[^)]+", "", crowd, flags=re.I)
            crowd_clean = re.sub(r"HIMALAYA\s+RIPK1i\s+Terminated", "", crowd_clean, flags=re.I)
            m_leak = _OPEN_WS_PATENT_OR_TRIAL_RE.search(crowd_clean)
            if m_leak:
                errs.append(
                    f"WHITESPACE_OPEN_CROWDING_CONTRADICTION[{acc}]: OPEN_WHITESPACE contradicts CROWDING_CLASS_MAP token {m_leak.group(0)!r} ({crowd!r})"
                )
        ws_by_acc[acc] = ws
        ws_annotated.append({**r, "whitespace_tier": ws})

    for tr in trials_rows or []:
        if tr.get("trial_role") != "ACTIVE_PORTFOLIO_READOUT" or tr.get("indication_scope") != "ALS_CLINICAL":
            continue
        eids = [x.strip() for x in str(tr.get("affected_eals_ids", "")).split(";") if x.strip() and x.strip() != "NONE"]
        if len(eids) != 1:
            continue
        eid = eids[0]
        ws = ws_by_acc.get(eid)
        if ws in {"OPEN_WHITESPACE", "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT"}:
            errs.append(
                f"WHITESPACE_ACTIVE_TRIAL_CONTRADICTION[{eid}]: single-target active ALS trial {tr.get('nct_id')} cannot be {ws}"
            )

    ws_sorted = sorted(ws_annotated, key=helpers_mod.whitespace_novelty_sort_key)
    expected_wrk = {r["accession_id"]: i for i, r in enumerate(ws_sorted, 1)}
    block_seq = [
        0 if tier_order[r["scientific_actionability_tier"]] <= 3 else (1 if tier_order[r["scientific_actionability_tier"]] == 4 else tier_order[r["scientific_actionability_tier"]] - 3)
        for r in ws_sorted
    ]
    if block_seq != sorted(block_seq):
        errs.append("WHITESPACE_HYBRID1_BLOCK_ORDER_BROKEN: Active Tier 1-3, Parked Tier 4, Companion, Benchmarks, Dropped must stay strictly partitioned")

    if html_text:
        for req_ui in ('id="p-ws"', "Sort: Clinical &amp; Patent Whitespace", 'data-open-ws="OPEN_WHITESPACE"'):
            if req_ui not in html_text:
                errs.append(f"WHITESPACE_UI_ANCHOR_MISSING[{lbl}]: missing {req_ui!r}")
        data_port = _extract_inline_json(html_text, "DATA_PORT")
        if isinstance(data_port, list):
            seen_wrk: set[int] = set()
            for item in data_port:
                acc = str(item.get("id", "?"))
                if item.get("ws") != ws_by_acc.get(acc):
                    errs.append(f"WHITESPACE_HTML_BAND_DRIFT[{lbl}@{acc}]: html={item.get('ws')!r} vs expected={ws_by_acc.get(acc)!r}")
                wrk = item.get("wrk")
                if wrk != expected_wrk.get(acc):
                    errs.append(f"WHITESPACE_HTML_RANK_DRIFT[{lbl}@{acc}]: html={wrk!r} vs expected={expected_wrk.get(acc)!r}")
                if isinstance(wrk, int):
                    seen_wrk.add(wrk)
            if len(data_port) == len(port_rows) and seen_wrk != set(range(1, len(port_rows) + 1)):
                errs.append(f"WHITESPACE_HTML_RANK_NOT_BIJECTIVE[{lbl}]: wrk set does not cover 1..{len(port_rows)}")
    return errs
