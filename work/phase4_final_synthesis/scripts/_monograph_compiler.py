"""Compile verified Dossier Standard v3 Monograph payloads (8 Deep-Dive Monographs + 57-hypothesis FAIR evidence map) & emit standalone reports/monographs/*.html."""
from __future__ import annotations

import json
from pathlib import Path
import re

from _dossier_js_svg_core import build_dossier_js_svg_core
from _dossier_js_svg_custom import DOSSIER_JS_SVG_CUSTOM
from _dossier_js_view import DOSSIER_JS_VIEW
from _monograph_specs_t1 import MONOGRAPH_SPECS_T1
from _monograph_specs_t2a import MONOGRAPH_SPECS_T2A
from _monograph_specs_t2b import MONOGRAPH_SPECS_T2B
from _dossier_provenance_resolver import resolve_evidence_row
from _public_taxonomy import sanitize_public_tree
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose

RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)
GAPPED_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:[ACGTU][\s\-_:|,;/\\]+){14,}[ACGTU](?![A-Za-z0-9_])", re.IGNORECASE)
EXPLORE_LEAK_RE = re.compile(r"explore\s*->|\bcarbonals\b|0/4\s+explore", re.IGNORECASE)
SITE_EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)


def _safe_json(obj: object) -> str:
    return json.dumps(obj, separators=(",", ":"), allow_nan=False).replace("</", "<\\/")


def _translate_spec_obj(obj: object) -> object:
    if isinstance(obj, str):
        return translate_legacy_tokens_in_prose(obj)
    if isinstance(obj, list):
        return [_translate_spec_obj(x) for x in obj]
    if isinstance(obj, tuple):
        return tuple(_translate_spec_obj(x) for x in obj)
    if isinstance(obj, dict):
        return {
            k: ([legacy_to_accession(str(v)) for v in val] if k == "related" and isinstance(val, list) else _translate_spec_obj(val))
            for k, val in obj.items()
        }
    return obj


def compile_monograph_bundle(
    port_rows: list[dict[str, str]],
    ev_p1_rows: list[dict[str, str]],
    ev_p3b_rows: list[dict[str, str]],
    ds_rows: list[dict[str, str]],
    stat_rows: list[dict[str, str]] | None = None,
) -> tuple[dict[str, dict], dict[str, list[dict[str, str]]]]:
    raw_mono = {**MONOGRAPH_SPECS_T1, **MONOGRAPH_SPECS_T2A, **MONOGRAPH_SPECS_T2B}
    mono_map: dict[str, dict] = {
        legacy_to_accession(k): sanitize_public_tree(_translate_spec_obj(v))  # type: ignore[misc]
        for k, v in raw_mono.items()
    }
    valid_ids = {r.get("accession_id") or legacy_to_accession(r["portfolio_id"]) for r in port_rows}
    exp_pilot = {
        r.get("accession_id") or legacy_to_accession(r["portfolio_id"])
        for r in port_rows
        if r["scientific_actionability_tier"] in {"TIER_1_ACTIONABLE_NOW", "TIER_2_FOCUSED_GATE_FIRST"}
        or (r.get("accession_id") or legacy_to_accession(r["portfolio_id"])) in {"EALS-007", "EALS-034", "EALS-037"}
    }
    assert set(mono_map) == exp_pilot, f"Monograph IDs {set(mono_map)} != Expected 8 Monographs {exp_pilot}"
    for cid, spec in mono_map.items():
        for rel in spec["related"]:
            assert rel in valid_ids, f"{cid}: unknown related ID {rel}"
        spec_blob = json.dumps(spec)
        assert not EXPLORE_LEAK_RE.search(spec_blob), f"{cid}: ExploreALS leak in pilot spec!"
        assert not re.search(r"\bD003\b|\bD045\b|\bDS045\b|Phase\s*3A|RUN-P2-|Tab\s+3\s+#\d+", spec_blob, re.I), f"{cid}: internal code in pilot spec!"
        assert not re.search(r"(?<!gnomAD\s)(?<!AlphaGenome\s)(?<!Targets\s)\bv[1-9]\.[0-9]", spec_blob), f"{cid}: internal release version tag leaked in evergreen monograph spec!"
        assert not re.search(r"(?<!Window\s)(?<!Windows\s)#[1-9]\s*[-–]\s*#[1-9]", spec_blob), f"{cid}: unexplained bare window range (#a-#b) in monograph spec!"

    ds_map = {d["dataset_id"]: d for d in ds_rows}
    stat_map = {s["evidence_id"]: s for s in (stat_rows or [])}
    ev_by_id: dict[str, list[dict[str, str]]] = {
        (r.get("accession_id") or legacy_to_accession(r["portfolio_id"])): []
        for r in port_rows
    }
    for row in [*ev_p1_rows, *ev_p3b_rows]:
        if row["evidence_id"] == "EV-P3A-004":
            continue
        if row["evidence_id"] == "EV-B6-044":
            row = {**row, "epistemic_weight": "LOW"}
        elif row["evidence_id"] == "EV-P2-T1-001":
            est_upd = row["effect_estimate"].replace(
                "conditional RNA-based binomial scenarios: 38.2% (2:2) to 61.8% (4:0) at LSV 1 dPSI=0.2139 (sensitivity 31.1% to 52.5% at LSV 2 dPSI=0.1697)",
                "Joseph 2025-calibrated partial-penetrance heteromer interpolation: 18.7-20.8% pooled (3-recording span 12.8-31.0%) at LSV 1 dPSI=0.2139 and 14.9-16.7% at LSV 2 dPSI=0.1697 (retired uncalibrated complete-poisoning upper bound 38.2-61.8% contradicted measured 43.8%)",
            )
            row = {
                **row,
                "effect_estimate": est_upd,
                "notes": (
                    f"{row['notes']} [Historical uncalibrated complete-poisoning upper bound retired; "
                    "active Joseph 2025-calibrated partial-penetrance heteromer interpolation yields 18.7-20.8% "
                    "pooled (3-recording replicate span 12.8-31.0%, not a CI) at LSV 1 and 14.9-16.7% pooled at LSV 2.]"
                ),
            }
        elif row["evidence_id"] == "EV-P2-T2-002":
            row = {
                **row,
                "notes": (
                    f"{row['notes']} [Historical 6-site L0=2.5 heuristic retired; active single-Kd 8-protomer "
                    "MWC schematic (c=0.01) yields 4.73x peak at L0=8 ALS (true 0.5x baseline IC50=17.0x) "
                    "and 45.0x at L0=120 WT alongside Leahey 2025's empirical 8.6x median IC50/C_act.]"
                ),
            }
        elif row["evidence_id"] == "EV-P2-T3-005":
            row = {
                **row,
                "notes": (
                    f"{row['notes']} [Historical 64/81 vs. 24/81 parameter-grid tally retired; active surfaces "
                    "frame decoupled-osmotic vs. coupled +PI(3)P->LRRK2/CASM pulsed ODE sweeps qualitatively.]"
                ),
            }
        cid = legacy_to_accession(row["carbon_id"])
        if cid not in ev_by_id:
            continue
        resolved = sanitize_public_tree({
            rk: (translate_legacy_tokens_in_prose(rv) if isinstance(rv, str) else rv)
            for rk, rv in resolve_evidence_row(row, ds_map, stat_map).items()
        })  # type: ignore[assignment]
        res_blob = json.dumps(resolved)
        assert not EXPLORE_LEAK_RE.search(res_blob), f"{cid} {row['evidence_id']}: ExploreALS leak in resolved row!"
        assert "/100" not in res_blob, f"{cid} {row['evidence_id']}: /100 score leaked in resolved row: {res_blob}"
        assert not re.search(r"\bD003\b|\bD045\b|\bDS045\b|Phase\s*3A|intake|typo", res_blob, re.I), (
            f"{cid} {row['evidence_id']}: internal code leaked in resolved row: {res_blob}"
        )
        if resolved.get("ds"):
            exp_sha12 = ds_map[resolved["ds"]]["sha256"][:12]
            assert resolved["sha"] == exp_sha12, (
                f"{cid} {row['evidence_id']}: ds={resolved['ds']} sha12 {resolved['sha']} != {exp_sha12}"
            )
        ev_by_id[cid].append(resolved)
        if row["evidence_id"] == "EV-P2-T3-006" and "EALS-033" in ev_by_id:
            ev_by_id["EALS-033"].append(resolved)
        elif row["evidence_id"] == "EV-B5-010" and "EALS-008" in ev_by_id:
            ev_by_id["EALS-008"].append(resolved)
        elif row["evidence_id"] in {"EV-B2-007", "EV-B2-008"} and "EALS-029" in ev_by_id:
            ev_by_id["EALS-029"].append(resolved)
    return mono_map, ev_by_id


def write_standalone_monographs(
    mono_dir: Path,
    sha_stamp: str,
    js_port: list[dict],
    js_cis: list[dict],
    mono_map: dict[str, dict],
    ev_by_id: dict[str, list[dict[str, str]]],
    js_sum: dict[str, dict[str, str]],
    js_lenses: list[dict],
    n_datasets: int = 46,
    ds_tier_counts: tuple[int, int, int] = (36, 17, 2),
    upd_counts: dict[str, int] | None = None,
    extra_pdb_ids: tuple[str, ...] | list[str] | set[str] = (),
) -> list[Path]:
    dossier_js_svg_core = build_dossier_js_svg_core(extra_pdb_ids)
    mono_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    port_by_id = {r["id"]: r for r in js_port}
    pilot_ids = [r["id"] for r in js_port if r["id"] in mono_map]
    keep_stems = set(pilot_ids)
    for stale_fp in mono_dir.glob("*.html"):
        if stale_fp.stem not in keep_stems:
            stale_fp.unlink()

    for idx, cid in enumerate(pilot_ids):
        r = port_by_id[cid]
        prev_cid = pilot_ids[(idx - 1) % len(pilot_ids)]
        next_cid = pilot_ids[(idx + 1) % len(pilot_ids)]
        slim_mono = {cid: mono_map[cid], **{k: 1 for k in pilot_ids if k != cid}}
        slim_ev = {cid: ev_by_id.get(cid, [])}
        slim_sum = {
            cid: js_sum[cid],
            **{
                k: {
                    "sub": str(v.get("sub", "")),
                    "edge_text": str(v.get("edge_text", "")),
                    "verdict": (str(v.get("verdict", ""))[:220].rsplit(" ", 1)[0] if len(str(v.get("verdict", ""))) > 220 else str(v.get("verdict", ""))),
                }
                for k, v in js_sum.items()
                if k != cid
            },
        }
        page = "\n".join([
            "<!DOCTYPE html>",
            f"<!-- {sha_stamp} -->",
            '<html lang="en"><head><meta charset="UTF-8" />',
            f"<title>ExploreALS Monograph: {'#' + str(r['rk']) if r['tier'] in ('TIER_1_ACTIONABLE_NOW', 'TIER_2_FOCUSED_GATE_FIRST') else 'Tier 3 ·'} {r['name']} ({cid})</title>",
            "<style>:where(.hidden){display:none}.text-xs:not(.leading-snug):not(.leading-relaxed){line-height:1.5}table{border-collapse:collapse;width:100%}th,td{padding:6px 8px;vertical-align:top}abbr[title]{text-decoration-color:color-mix(in srgb,var(--muted-foreground) 42%,transparent);transition:text-decoration-color .15s}abbr[title]:hover,abbr[title]:focus{text-decoration-color:var(--primary)}</style>",
            '<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script></head>',
            '<body class="bg-[var(--background)] text-[var(--foreground)] antialiased p-4 m-0 text-xs">',
            '  <a href="#main-content" class="sr-skip">Skip to main content</a>',
            '  <div class="max-w-[1440px] mx-auto pb-4">',
            '    <header class="mb-3 flex flex-wrap items-center justify-between gap-2 bg-[var(--card)] border border-[var(--border)] rounded-lg px-4 py-2.5">',
            '      <div class="font-mono text-xs"><span class="font-semibold">ExploreALS v2.19.4 &middot; Target &amp; Modality Monograph</span> <span class="text-[var(--muted-foreground)]">&middot; Ricardo Agoga</span></div>',
            f'      <div class="flex flex-wrap items-center gap-3"><button type="button" data-print-page="1" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs text-[var(--link)] cursor-pointer no-print" title="Print monograph or save as PDF">Print</button><a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#replication/cand/{cid}" class="text-[var(--link)] underline decoration-dotted hover:decoration-solid font-mono text-xs no-print">Verify Data &amp; Code &rarr;</a><a id="explorer-back-link" href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#dossier/{cid}" class="text-[var(--link)] underline font-mono text-xs">&larr; Open in Full {len(js_port)}-Hypothesis Explorer</a></div>',
            "    </header>",
            '    <main id="main-content" tabindex="-1">',
            '    <div class="auto-hide-bar md:hidden mb-3 sticky top-2 z-20 bg-[var(--card)] border border-[var(--border)] rounded-lg p-2 flex items-center gap-1.5 shadow-sm">',
            f'      <button id="d-mobile-prev" type="button" data-open-dossier="{prev_cid}" aria-label="Prev monograph" title="Previous monograph ([ key)" class="px-2 py-1 rounded border border-[var(--border)] font-mono text-xs shrink-0 cursor-pointer">&larr; Prev</button>',
            '      <select id="d-mobile-select" aria-label="Select Candidate Dossier" class="flex-1 min-w-0 truncate bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs font-medium text-[var(--foreground)]"></select>',
            f'      <button id="d-mobile-next" type="button" data-open-dossier="{next_cid}" aria-label="Next monograph" title="Next monograph (] key)" class="px-2 py-1 rounded border border-[var(--border)] font-mono text-xs shrink-0 cursor-pointer">Next &rarr;</button>',
            '      <button type="button" data-toggle-d-rail="1" aria-expanded="false" aria-controls="d-aside" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs shrink-0 cursor-pointer">List</button>',
            '      <button type="button" data-back-to-top="1" aria-label="Scroll to top" title="Scroll back to top" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs shrink-0 cursor-pointer">&uarr;</button>',
            "    </div>",
            '    <div class="grid grid-cols-1 md:grid-cols-[268px_minmax(0,1fr)] gap-3 items-start">',
            '      <aside id="d-aside" aria-label="Candidate Directory" class="hidden md:flex md:flex-col bg-[var(--card)] border border-[var(--border)] rounded-lg p-2.5 gap-2 md:sticky md:top-3 max-h-[calc(100vh-1.5rem)]">',
            f'        <div class="flex items-center justify-between"><span class="font-semibold text-xs">Candidate Directory</span><span id="d-nav-count" role="status" aria-live="polite" class="font-mono tabular-nums text-xs text-[var(--muted-foreground)]">{len(js_port)} / {len(js_port)}</span></div>',
            f'        <div class="text-xs text-[var(--muted-foreground)] leading-normal"><span class="font-mono font-semibold text-[var(--primary)]">M</span> Full Monograph ({len(pilot_ids)}) &middot; Triage Dossier ({len(js_port) - len(pilot_ids)})</div>',
            '        <label for="d-search" class="sr-only">Search candidate directory</label>',
            '        <input id="d-search" aria-label="Search candidate directory" type="search" autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="search" placeholder="Search ID, gene, drug..." class="w-full bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs text-[var(--foreground)]" />',
            '        <div id="d-slice-bar" class="flex flex-wrap gap-1"></div>',
            '        <select id="d-lens" aria-label="Filter by biological pathway or mechanism" class="w-full bg-[var(--background)] border border-[var(--border)] rounded px-2 py-1 text-xs text-[var(--foreground)]"></select>',
            '        <div id="d-nav" class="space-y-0.5 flex-1 min-h-0 max-h-[68vh] overflow-y-auto pr-0.5"></div>',
            '        <div class="pt-2 border-t border-[var(--card-border)] flex items-center justify-between gap-2 font-mono text-xs"><span class="text-[var(--muted-foreground)]">[ / ] prev/next</span><button type="button" data-back-to-top="1" aria-label="Back to top of page" title="Scroll back to top of page" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] cursor-pointer">&uarr; Top</button></div>',
            "      </aside>",
            '      <div id="d-content" class="cq-pane min-w-0 space-y-3"></div>',
            "    </div>",
            '    <span id="copy-live-status" class="sr-only" role="status" aria-live="polite"></span>',
            "    </main>",
            '    <section aria-label="Attribution, AI Methodology and Research Disclaimer" class="mt-3 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 text-xs text-[var(--muted-foreground)] leading-relaxed">',
            '      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">',
            '        <div class="space-y-1">',
            '          <div class="font-mono font-semibold text-[var(--foreground)]">Author, Correspondence &amp; Open-Science Attribution</div>',
            '          <p>Curated by <strong class="text-[var(--foreground)]">Ricardo Agoga</strong> &middot; Correspondence, inquiries &amp; error reporting: <a href="mailto:ricardo.agoga@proton.me" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono">ricardo.agoga@proton.me</a> &middot; Repository: <a href="https://github.com/helloimra/ExploreALS" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid font-mono">github.com/helloimra/ExploreALS &nearr;</a> &middot; License: <strong class="text-[var(--foreground)]">PolyForm-Noncommercial-1.0.0</strong> (code) &middot; <strong class="text-[var(--foreground)]">CC BY-NC 4.0</strong> (curated registries, monographs &amp; docs; see LICENSE and LICENSE-DATA.md).</p>',
            '          <p>Primary data &amp; tool attributions: Google DeepMind AlphaGenome (v1/v2 API &amp; Atlas AVI; non-commercial research use only; LICENSE-DATA.md Section 3), EMBL-EBI / Google DeepMind AlphaFold Kinome (CC BY-NC 4.0; raw payloads never re-hosted; LICENSE-DATA.md Section 4), Google DeepMind HAI-DEF (CellGemma/TxGemma), AlphaMissense (CC BY-NC 4.0), and AlphaFold 3 (non-commercial research use only, raw payloads never re-hosted; LICENSE-DATA.md Section 5), direct-fetch non-commercial datasets, preprints, and unspecified-license companion files (Zussa 2026 ZFHX3 CC BY-NC 4.0, Shibata 2026 SETD5 CC BY-NC-ND 4.0, non-commercial preprints, and Takeuchi Figshare DOI:10.6084/m9.figshare.29628653.v1, never re-hosted; LICENSE-DATA.md Section 6), NIH GTEx (v8 / v10), Open Targets (v4), gnomAD (v4.1 / v4.1.1), GenCC/ClinGen, ClinVar, Ensembl/GENCODE (v46), ChEMBL (v34), UniProt, RCSB PDB, and ClinicalTrials.gov.</p>',
            "        </div>",
            '        <div class="space-y-1">',
            '          <div class="font-mono font-semibold text-[var(--warning)]">Preclinical Research Notice &amp; AI-Assisted Workflow Disclosure</div>',
            '          <p><strong class="text-[var(--foreground)]">Not Medical Advice:</strong> ExploreALS is an independent preclinical and translational research resource intended solely for scientific hypothesis generation. Nothing herein constitutes medical advice, clinical trial recruitment, or a treatment recommendation; individuals with ALS and caregivers should always consult their neurologist or ALS care team before starting, stopping, or modifying any therapy.</p>',
            f'          <p><strong class="text-[var(--foreground)]">AI-Assisted Methodology:</strong> Curated via human-directed AI synthesis workflows paired with deterministic Python statistical pipelines across {n_datasets} SHA-256-locked human ALS and preclinical resources ({ds_tier_counts[0]} open/redistributable, {ds_tier_counts[1]} direct publisher downloads, {ds_tier_counts[2]} registered-access Synapse; published tables, raw counts, and structures; zero new wet-lab data) and primary-source verification (PubMed, Europe PMC, ClinicalTrials.gov). Quantitative contrasts and accessions are programmatically verified and separated from modeled biophysical and PK-PD estimates, though synthesis prose may contain residual errors; always verify against linked primary sources before experimental use.</p>',
            "        </div>",
            "      </div>",
            "    </section>",
            "  </div>",
            "  <script>",
            f"const DATA_PORT = {_safe_json(js_port)};",
            f"const DATA_CIS = {_safe_json(js_cis)};",
            f"const DATA_MONOGRAPHS = {_safe_json(slim_mono)};",
            f"const DATA_EV = {_safe_json(slim_ev)};",
            f"const DATA_SUM = {_safe_json(slim_sum)};",
            f"const DATA_LENSES = {_safe_json(js_lenses)};",
            f"const DATA_UPDATES_COUNT = {_safe_json({cid: int((upd_counts or {}).get(cid, 0))})};",
            'function esc(s){return String(s??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}',
            'function decBadge(d, id="", epi=""){if(d==="KEEP_CORE")return \'<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs whitespace-nowrap" title="Causal human ALS genetics and/or human TDP-43 pathology + functional rescue">Keep &middot; Core</span>\';if(d==="KEEP_EXPLORATORY_UNPROVEN")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--warning)] border border-[var(--warning)] text-xs whitespace-nowrap" title="Untested preclinical/biofluid triage queue; prospective Go/No-Go test required">Keep &middot; Exploratory</span>\';if(d==="RECLASSIFY_BENCHMARK_OR_BIOMARKER"){if(id==="EALS-013"||id==="EALS-032")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established clinical ALS standard-of-care &amp; in vitro screen calibration benchmark">SOC Benchmark</span>\';if(id==="EALS-003")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established human physiological Kv7.2/7.3 pharmacodynamic reference (commercially withdrawn drug)">Clinical PD Reference</span>\';if(id==="EALS-017")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-dashed border-[var(--primary)] text-xs whitespace-nowrap" title="Pre-validation candidate CSF biomarker panel (rs3831317-genotyped; individual symptomatic associations)">Candidate CSF Panel</span>\';if(epi==="CANDIDATE_BIOMARKER"||id==="EALS-043"||id==="EALS-044"||id==="EALS-045")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-dashed border-[var(--primary)] text-xs whitespace-nowrap" title="Pre-validation untargeted CSF proteomic candidate marker requiring targeted PRM / immunoassay bridging">Candidate CSF Marker</span>\';return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--primary)] border border-[var(--primary)] text-xs whitespace-nowrap" title="Established clinical benchmark or fluid staging biomarker">Benchmark</span>\';}if(epi==="DEPRIORITIZED_TESTED_REGIMEN")return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--error)] border border-dashed border-[var(--error)] text-xs whitespace-nowrap" title="Tested regimen deprioritized based on negative biomarker, combination, or sensitivity outcomes and exposure margins (distinct from target falsification)">Drop &middot; Deprioritized</span>\';return \'<span class="px-1.5 py-0.5 rounded font-mono text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="Deprioritized strictly for the tested population, regimen, exposure, and endpoint based on human RCT futility, CNS exposure/safety limits, or assay confounding">Drop &middot; Excluded</span>\';}',
            dossier_js_svg_core,
            DOSSIER_JS_SVG_CUSTOM,
            DOSSIER_JS_VIEW,
            f"let activeTab = 'dossiers'; let selectedId = '{cid}'; dossierId = '{cid}';",
            "if(location.protocol==='about:'){ const bl = document.getElementById('explorer-back-link'); if(bl){ bl.removeAttribute('href'); bl.className='text-[var(--muted-foreground)] font-mono text-xs'; bl.textContent='Standalone Preview (Open Full ExploreALS Explorer for all 7 views)'; } }",
            "function openDossier(rawId){ if(!rawId) return; const res = resolveCandidateId(rawId); const id = res ? res.id : String(rawId).replace(/\\.[0-9]+$/, ''); const pObj = DATA_PORT.find(x=>x.id===id); if(!pObj) return; if(location.protocol==='about:'){ dossierId=id; selectedId=id; try { const pfx = (pObj.tier==='TIER_1_ACTIONABLE_NOW'||pObj.tier==='TIER_2_FOCUSED_GATE_FIRST') ? ('#' + pObj.rk) : 'Tier 3 ·'; document.title = 'ExploreALS Dossier: ' + pfx + ' ' + pObj.name + ' (' + pObj.id + ')'; } catch(_e) {} renderDossierMain(); return; } const hashId = (res && res.sub) ? res.sub : id; location.href = DATA_MONOGRAPHS[id] ? './' + id + '.html' : '../CARBON_ALS_INTERACTIVE_EXPLORER.html#dossier/' + hashId; }",
            "const copyTimers = (typeof WeakMap !== 'undefined') ? new WeakMap() : null; let lastCopyAnn = ''; function announceCopyStatus(msg){ const el = document.getElementById('copy-live-status'); if(!el) return; let out = msg; if(out === lastCopyAnn) out += '\\u00A0'; lastCopyAnn = out; el.textContent = ''; const setTxt = () => { el.textContent = out; }; if(typeof requestAnimationFrame === 'function') requestAnimationFrame(setTxt); else setTxt(); } function legacyCopyFallback(text){ try{ const prev = document.activeElement; const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly',''); ta.style.cssText = 'position:fixed;inset-block-start:0;opacity:0;pointer-events:none'; document.body.appendChild(ta); ta.select(); let ok = false; try{ ok = Boolean(document.execCommand && document.execCommand('copy')); } finally { ta.remove(); if(prev && typeof prev.focus === 'function'){ try{ prev.focus({preventScroll:true}); }catch(_e){ prev.focus(); } } } return ok; }catch(_e){ return false; } } async function copyTextWithFeedback(btn, text){ if(!btn || !text) return; let ok = false; try{ if(navigator.clipboard && typeof navigator.clipboard.writeText === 'function'){ await navigator.clipboard.writeText(text); ok = true; } else { ok = legacyCopyFallback(text); } }catch(_e){ ok = legacyCopyFallback(text); } const orig = (btn.dataset&&(btn.dataset.orig||(btn.dataset.orig=btn.textContent)))||btn.textContent; if(copyTimers && copyTimers.has(btn)) clearTimeout(copyTimers.get(btn)); btn.textContent = ok ? 'Copied \\u2713' : 'Copy failed'; announceCopyStatus(ok ? 'Copied to clipboard' : 'Copy failed'); const tid = setTimeout(()=>{ btn.textContent = orig; }, 1600); if(copyTimers) copyTimers.set(btn, tid); }",
            "document.addEventListener('click', e => { const raw = e.target; const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null); if(!el || !el.closest) return; const prBtn = el.closest('[data-print-page]'); if(prBtn){ e.preventDefault(); try{ window.print(); }catch(_e){} return; } const bt = el.closest('[data-back-to-top]'); if(bt){ e.preventDefault(); try{ window.scrollTo({top:0,left:0,behavior:'smooth'}); }catch(_e){ window.scrollTo(0,0); } return; } const sc = el.closest('[data-scroll-sec]'); if(sc){ e.preventDefault(); const sid = sc.getAttribute('data-scroll-sec')||''; const tEl = document.getElementById(sid); if(tEl && tEl.getBoundingClientRect){ const tocEl = document.querySelector('.sec-toc'); const pad = (window.innerWidth && window.innerWidth < 768) ? 68 : ((tocEl && tocEl.offsetParent) ? Math.ceil(tocEl.getBoundingClientRect().height + 20) : 20); const ty = Math.max(0, Math.round(tEl.getBoundingClientRect().top + (window.scrollY || window.pageYOffset || 0) - pad)); try{ window.scrollTo({top:ty,left:0,behavior:'smooth'}); }catch(_e){ window.scrollTo(0,ty); } if(tEl.focus){ try{ tEl.focus({preventScroll:true}); }catch(_e){} } } return; } const b = el.closest('[data-open-dossier]'); if(b){ e.preventDefault(); openDossier(b.getAttribute('data-open-dossier')); return; } const ws = el.closest('[data-dossier-slice]'); if(ws){ e.preventDefault(); setDossierSlice(ws.getAttribute('data-dossier-slice')); return; } const rdn = el.closest('[data-reset-d-nav]'); if(rdn){ e.preventDefault(); resetDossierNav(); return; } const tr = el.closest('[data-toggle-d-rail]'); if(tr){ e.preventDefault(); toggleDossierRail(); return; } const rc = el.closest('[data-jump-rep-cand]'); if(rc && location.protocol!=='about:'){ e.preventDefault(); location.href = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#replication/cand/' + rc.getAttribute('data-jump-rep-cand'); return; } const rr = el.closest('[data-open-rep-run]'); if(rr && location.protocol!=='about:'){ e.preventDefault(); location.href = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#replication/' + rr.getAttribute('data-open-rep-run'); return; } const rd = el.closest('[data-open-rep-ds]'); if(rd && location.protocol!=='about:'){ e.preventDefault(); location.href = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#replication/' + rd.getAttribute('data-open-rep-ds'); return; } const cs = el.closest('[data-copy-sha]'); if(cs){ e.preventDefault(); copyTextWithFeedback(cs, cs.getAttribute('data-copy-sha')||''); return; } const ji = el.closest('[data-jump-intervals]'); if(ji && location.protocol!=='about:'){ e.preventDefault(); location.href = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#intervals/' + (ji.getAttribute('data-jump-intervals')||dossierId); return; } const j = el.closest('[data-jump-subnodes],[data-switch-tab]'); if(j && location.protocol!=='about:'){ e.preventDefault(); location.href = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#dossier/' + dossierId; } });",
            "document.addEventListener('keydown', e => { const tag = e.target && e.target.tagName ? e.target.tagName : ''; if(!e.ctrlKey && !e.metaKey && !e.altKey && tag !== 'INPUT' && !e.target.closest('select') && tag !== 'TEXTAREA' && (e.key === '[' || e.key === ']')){ const pIdx = MONOGRAPH_ORDER.indexOf(dossierId); if(pIdx >= 0){ e.preventDefault(); openDossier(MONOGRAPH_ORDER[(pIdx + (e.key === '[' ? -1 : 1) + MONOGRAPH_ORDER.length) % MONOGRAPH_ORDER.length]); } } });",
            "const dsIn = document.getElementById('d-search'); if(dsIn) dsIn.addEventListener('input', renderDossierSidebar);",
            "const dlSel = document.getElementById('d-lens'); if(dlSel) dlSel.addEventListener('change', e => setDossierLens(e.target.value));",
            "const dmSel = document.getElementById('d-mobile-select'); if(dmSel) dmSel.addEventListener('change', e => openDossier(e.target.value));",
            "renderDossierMain();",
            "  </script></body></html>",
        ])
        assert not RAW_OLIGO_SEQ_RE.search(page) and not GAPPED_OLIGO_RE.search(page), f"Biosecurity leak in {cid}.html"
        assert "/100" not in page, f"/100 score leaked in standalone {cid}.html"
        assert not EXPLORE_LEAK_RE.search(page), f"ExploreALS leak in standalone {cid}.html"
        assert not SITE_EMDASH_RE.search(page), f"Em-dash leaked in standalone {cid}.html"
        assert not re.search(r"\bwiki\b|\bv0\b|\bstream\s+[ab]\b|wave\s+2|\bD003\b|\bD045\b|\bDS045\b|Phase\s*3A", page, re.IGNORECASE), f"Jargon leak in standalone {cid}.html"
        fp = mono_dir / f"{cid}.html"
        fp.write_text(page, encoding="utf-8", newline="\n")
        written.append(fp)

    return written
