"""Gate tests for phase4_gates, provenance_gates, release_guards, audit_public_sanitization, and governance invariants."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests._bootstrap import (
    HAS_NODE,
    ROOT,
    cached_explorer_html,
    ensure_paths,
    has_ds,
    load_csv,
    skip_unless_tag,
)

ensure_paths()


class TestPhase4AndExportHygieneGates(unittest.TestCase):
    def test_rendered_prose_tier4_hurdle_and_chronology_gates(self) -> None:
        import phase4_gates as p4g

        good_html = (
            'const DATA_PORT = [{"id":"EALS-026","tier":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED"}];\n'
            'const DATA_SUM = {"EALS-026":{"verdict":"Parked on Tier 4 Watchlist.","edge_kind":"TIER4_PARKED_WATCHLIST"}};\n'
            'const DATA_MONOGRAPHS = {"EALS-001":{"ev_matrix":{"tracks":[{"tag":"MODEL_PRIOR","lbl":"clean"}]}}};\n'
            'const DATA_CONTRASTS = [{"finding":"Clean modeled estimate"}];\n'
            'const DATA_SUB = [{"id":"EALS-018.4","vbody":"not detected","drug":"clean","gnomad":"clean","vlbl":"Excluded"}];\n'
            'const DATA_UPDATES = [{"id":"UPD-TEST","post":"Tier 4 Parked Watchlist"}];\n'
            "const HURDLE_TOK = {TE:'TE', EC80:'EC80', DRG:'DRG', IPSC:'iPSC', PLI1:'pLI=1.0'};\n"
            "const selHidden = !rows.some(r=>r.id===selectedId);\n"
        )
        self.assertEqual(p4g.check_rendered_prose_and_tier4_integrity(good_html, "syn_ok"), [])
        self.assertEqual(p4g.check_hurdle_token_coverage(good_html, [{"accession_id": "EALS-001", "unsolved_hurdles_structured": "IPSC_EC80_DRG_TE_CHECK;PLI1_CHECK"}], "syn_ok"), [])

        bad_html = (
            'const DATA_PORT = [{"id":"EALS-026","tier":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED"}];\n'
            'const DATA_SUM = {"EALS-026":{"verdict":"Retained on Tier 3 watchlist (OG000, TRL 3).","edge_kind":"HIGH_HURDLE_WATCHLIST"}};\n'
            'const DATA_MONOGRAPHS = {"EALS-001":{"note":"[MODEL_PRIOR, murine]"}};\n'
            'const DATA_UPDATES = [{"id":"UPD-BAD","post":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE KEEP_EXPLORATORY_UNPROVEN UNPROVEN_PANEL_ABSENT CTL_vs_NON TPR-like_helical_dom_sf h_66=0.99 [v2.2 erratum: x] NYGC DS051 cryptic \\u00c5\\u00b3SS"}];\n'
            'const DATA_RUNS = [{"summary":"DNAJC7 (EALS-056 / EALS-056, ENSG00000168259)"}];\n'
            "const HURDLE_TOK = {IPSC:'iPSC'};\n"
            "const selHidden = rows.length > 0 && !rows.some(r=>r.id===selectedId);\n"
            "bad_backspace=\x08\n"
        )
        errs = p4g.check_rendered_prose_and_tier4_integrity(bad_html, "syn_bad")
        for expected in (
            "ASCII backspace",
            "0-row inspector",
            "OG000",
            "MODEL_PRIOR",
            "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
            "stale 'Tier 3'",
            "HIGH_HURDLE_WATCHLIST",
            "UNPROVEN_PANEL_ABSENT",
            "CTL_vs_NON",
            "EALS-056 / EALS-056",
            "DS051",
            "corrupted unit-symbol",
        ):
            self.assertTrue(any(expected in e for e in errs), f"Missing {expected!r} in {errs}")

        h_errs = p4g.check_hurdle_token_coverage(bad_html, [{"accession_id": "EALS-006", "unsolved_hurdles_structured": "EC80_DRG_MUNE_LC3YLATION_TE_TEST"}], "syn_bad")
        for tok in ("EC80", "DRG", "MUNE", "LC3YLATION", "TE"):
            self.assertTrue(any(f"'{tok}'" in e for e in h_errs), f"Missing hurdle token {tok} in {h_errs}")

        def _bad_loader(name: str):
            if name == "analysis_runs.csv":
                return [
                    {"analysis_run_id": "RUN-P3A-003", "run_timestamp_utc": "2026-11-28T09:00:00Z"},
                    {"analysis_run_id": "RUN-P4-001", "run_timestamp_utc": "2026-11-27T18:00:00Z"},
                ]
            return [{"dataset_id": "DS_UNREGISTERED_FAKE_999"}]

        c_errs = p4g.check_manifest_and_run_chronology(ROOT, _bad_loader)
        self.assertTrue(any("chronology inversion" in e for e in c_errs) and any("DS_UNREGISTERED_FAKE_999" in e for e in c_errs))

    def test_src_and_exported_scripts_tests_import_hygiene_gates(self) -> None:
        import phase4_gates as p4g

        self.assertEqual(p4g.check_src_pyproject_dependency_parity(ROOT), [])
        self.assertEqual(p4g.check_exported_scripts_and_tests_import_hygiene(ROOT), [])

        with tempfile.TemporaryDirectory() as td:
            tr = Path(td)
            bad_pkg = tr / "bad_pkg"
            bad_pkg.mkdir()
            (bad_pkg / "bad_mod.py").write_text("import rdkit\nfrom scanpy import AnnData\n", encoding="utf-8")
            e_bad = p4g.check_src_pyproject_dependency_parity(ROOT, src_override_dir=bad_pkg)
            self.assertTrue(e_bad and "UNDECLARED_TOP_LEVEL_IMPORT" in e_bad[0] and "rdkit" in e_bad[0])

            ok_pkg = tr / "ok_pkg"
            ok_pkg.mkdir()
            (ok_pkg / "ok_mod.py").write_text(
                "from __future__ import annotations\nfrom typing import TYPE_CHECKING\nimport numpy as np\n"
                "if TYPE_CHECKING:\n    import rdkit\ndef lazy_fn():\n    from rdkit import Chem\n    return Chem\n",
                encoding="utf-8",
            )
            self.assertEqual(p4g.check_src_pyproject_dependency_parity(ROOT, src_override_dir=ok_pkg), [])

            # Exported test/script import hygiene MUST block unguarded h5py & unguarded workspace-only lint_markdown_doc
            bad_test = tr / "test_bad_imports.py"
            bad_test.write_text(
                "def run():\n    import h5py\n    import lint_markdown_doc\n    return h5py, lint_markdown_doc\n",
                encoding="utf-8",
            )
            imp_errs = p4g.check_exported_scripts_and_tests_import_hygiene(ROOT, files_override=[bad_test])
            self.assertTrue(any("h5py" in e for e in imp_errs), imp_errs)
            self.assertTrue(any("lint_markdown_doc" in e for e in imp_errs), imp_errs)

            # Properly guarded imports (find_spec / @skip_unless_tag / try-except) MUST pass!
            ok_test = tr / "test_ok_imports.py"
            ok_test.write_text(
                "import importlib.util\n"
                "def f():\n"
                "    if importlib.util.find_spec('h5py') is not None:\n"
                "        import h5py\n"
                "        return h5py\n"
                "@skip_unless_tag(HAS_RDKIT, 'rdkit', 'opt')\n"
                "def g():\n"
                "    import rdkit\n"
                "    return rdkit\n",
                encoding="utf-8",
            )
            self.assertEqual(p4g.check_exported_scripts_and_tests_import_hygiene(ROOT, files_override=[ok_test]), [])

    def test_cross_surface_numeric_drift_override_parity_and_signed_stat_synthetic(self) -> None:
        import phase4_gates as p4g
        from _public_taxonomy import polish_evergreen_prose

        # Pure synthetic Explorer + Monograph fixture (zero live 2.1 MB HTML I/O!)
        port = [
            {"accession_id": "EALS-001", "unified_rank": "1", "unsolved_hurdle_count": "2", "scientific_actionability_tier": "TIER_2_FOCUSED_GATE_FIRST", "decision": "KEEP_CORE", "epistemic_state": "VALIDATED_PRECLINICAL_HUMAN_PATHOLOGY", "clinical_readiness_trl": "TRL_3_PRECLINICAL_SSO_COORDINATE"},
            {"accession_id": "EALS-056", "unified_rank": "2", "unsolved_hurdle_count": "3", "scientific_actionability_tier": "TIER_3_EXPLORATORY_DISCOVERY", "decision": "KEEP_EXPLORATORY_UNPROVEN", "epistemic_state": "UNPROVEN_UNTESTED", "clinical_readiness_trl": "TRL_2_PRECLINICAL_MODALITY_DISCOVERY"},
        ]
        cis = [{"interval_id": "chr1:1-18(+)", "is_promoted_lead": "true"}]
        upd = [{"update_id": "UPD-1"}]
        ds = [{"dataset_id": "DS001"}]
        runs = [{"analysis_run_id": "RUN-1"}]
        idx_html = (
            'const DATA_PORT = [{"id":"EALS-001","rk":1,"hcnt":2,"tier":"TIER_2_FOCUSED_GATE_FIRST","dec":"KEEP_CORE","epi":"VALIDATED_PRECLINICAL_HUMAN_PATHOLOGY","trl":"TRL_3_PRECLINICAL_SSO_COORDINATE"},'
            '{"id":"EALS-056","rk":2,"hcnt":3,"tier":"TIER_3_EXPLORATORY_DISCOVERY","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED","trl":"TRL_2_PRECLINICAL_MODALITY_DISCOVERY"}];\n'
            'const DATA_CIS = [{"iv":"chr1:1-18(+)","lead":true}];\n'
            'const DATA_UPDATES = [{"id":"UPD-1"}];\n'
            'const DATA_DATASETS = [{"id":"DS001"}];\n'
            'const DATA_RUNS = [{"id":"RUN-1"},{"id":"FLAGSHIP-EALS-001"}];\n'
            'const DATA_SUM = {"EALS-001":{"verdict":"ok"},"EALS-056":{"verdict":"ok"}};\n'
            'const DATA_MONOGRAPHS = {"EALS-001":{"id":"EALS-001"}};\n'
        )
        monos = {"EALS-001": "<title>ExploreALS \u00b7 #1 STMN2 (EALS-001)</title>"}

        self.assertEqual(p4g.check_cross_surface_numeric_drift(port_rows=port, cis_rows=cis, upd_rows=upd, ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="syn_ok", synth_text="Ranked #1/2."), [])

        port_rk = [port[0], dict(port[1], unified_rank="23")]
        e_rk = p4g.check_cross_surface_numeric_drift(port_rows=port_rk, cis_rows=cis, upd_rows=upd, ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="rk", synth_text=None)
        self.assertTrue(any("NON_CONTIGUOUS_CSV_RANKS" in e for e in e_rk) and any("RANK_DRIFT[EALS-056]" in e for e in e_rk))

        port_h = [port[0], dict(port[1], unsolved_hurdle_count="99")]
        self.assertTrue(any("HURDLE_DRIFT[EALS-056]" in e for e in p4g.check_cross_surface_numeric_drift(port_rows=port_h, cis_rows=cis, upd_rows=upd, ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="h", synth_text=None)))
        self.assertTrue(any("STALE_RANK_DENOM[SYNTHESIS_MD]" in e for e in p4g.check_cross_surface_numeric_drift(port_rows=port, cis_rows=cis, upd_rows=upd, ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="st", synth_text="Stale #24/55.")))
        self.assertTrue(any("COUNT_DRIFT[updates_csv_vs_DATA_UPDATES]" in e for e in p4g.check_cross_surface_numeric_drift(port_rows=port, cis_rows=cis, upd_rows=[], ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="u", synth_text=None)))
        self.assertTrue(any("ID_SET_DRIFT[DATA_UPDATES_ids]" in e for e in p4g.check_cross_surface_numeric_drift(port_rows=port, cis_rows=cis, upd_rows=[{"update_id": "UPD-99"}], ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls=monos, lbl="id", synth_text=None)))
        self.assertTrue(any("MONOGRAPH_RANK_MISMATCH[EALS-001]" in e for e in p4g.check_cross_surface_numeric_drift(port_rows=port, cis_rows=cis, upd_rows=upd, ds_rows=ds, run_rows=runs, idx_html=idx_html, monograph_htmls={"EALS-001": "<title>Rank #99</title>"}, lbl="m", synth_text=None)))

        # Override <-> DATA_SUM parity
        ov = {"C009": {"key_quantitative_anchor_replacements": [("DNL343 (p=0.03)", "DNL343 (PMID:42771346, null ERO)")]}, "S09": {"key_quantitative_anchor": "Old PMID:39307154 new PMID:43104703"}}
        prior = {"S09": {"key_quantitative_anchor": "Old PMID:39307154"}}
        bad_ds = 'const DATA_SUM = {"EALS-009": {"verdict": "Stale"}, "EALS-033": {"disproves": "Stale"}};\n'
        ok_ds = 'const DATA_SUM = {"EALS-009": {"verdict": "PMID:42771346"}, "EALS-033": {"disproves": "PMID:43104703"}};\n'
        self.assertEqual(len(p4g.check_portfolio_override_dossier_parity(bad_ds, ov, prior, {}, "bad")), 2)
        self.assertEqual(p4g.check_portfolio_override_dossier_parity(ok_ds, ov, prior, {}, "ok"), [])

        # Signed-stat & denominator concordance
        e_sgn = p4g.check_signed_stat_and_denom_concordance(
            "SCFD1 log2FC=-0.425; 0/55 genes passed; first beta=+0.425 and second beta=-0.425.",
            [
                {"label": "SCFD1_sign", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": 0.425},
                {"label": "Visium_denom", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+genes\s+passed", "expected_num": 0, "expected_den": 70},
                {"label": "dup_beta", "kind": "signed_float", "regex": r"beta=([+-]?\d+\.\d+)", "expected": 0.425},
                {"label": "Bad_kind", "kind": "float_typo", "regex": r"(\d+)", "expected": 1},
                {"label": "NaN_spec", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": float("nan")},
            ],
        )
        for tok in ("SIGN_INVERSION[SCFD1_sign]", "DENOM_OR_COUNT_DRIFT[Visium_denom]", "SIGN_INVERSION[dup_beta]", "UNKNOWN_KIND[Bad_kind]", "INVALID_ANCHOR_SPEC[NaN_spec]"):
            self.assertTrue(any(tok in e for e in e_sgn), f"Missing {tok} in {e_sgn}")
        self.assertEqual(
            p4g.check_signed_stat_and_denom_concordance(
                "log2FC=+0.020; 0/70 genes passed; N=1,362 donors.",
                [
                    {"label": "ok1", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": 0.020},
                    {"label": "ok2", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+genes\s+passed", "expected_num": 0, "expected_den": 70},
                    {"label": "ok3", "kind": "exact_int", "regex": r"N=([0-9,]+)\s+donors", "expected": 1362},
                ],
            ),
            [],
        )

        pep_out = polish_evergreen_prose("Intron-26 cryptic A3SS extension; TDP-43 A315T; cavity 201.2 A3 and 170.9 A^3.")
        self.assertTrue("A3SS" in pep_out and "A315T" in pep_out and "201.2 \u00c5\u00b3" in pep_out and "170.9 \u00c5\u00b3" in pep_out)

    def test_doc_parity_ast_sort_governance_sync_syntax_warning_and_build_help(self) -> None:
        import _public_taxonomy as pt
        import phase4_gates as p4g

        self.assertEqual(pt.sanitize_public_modality("Dropped_Deprioritized_Tested_Regimen_Ropinirole"), "Deprioritized tested regimen: Ropinirole")
        self.assertEqual(pt.MONOGRAPH_SHORT_LABELS["EALS-007"], "IL1RL1 / sST2")
        self.assertEqual(p4g.check_deterministic_sort_no_id_overrides(ROOT / "work" / "phase4_final_synthesis" / "scripts" / "_phase4_helpers.py"), [])

        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            bad_h = p / "bad_helpers.py"
            bad_h.write_text('BIO_EVIDENCE_PRIORITY = ["C001"]\ndef portfolio_sort_key(row, p3a_rank_map=None):\n    return (0 if row["portfolio_id"] == "L05" else 1, p3a_rank_map.get(row["portfolio_id"], 9))\n', encoding="utf-8")
            errs_h = p4g.check_deterministic_sort_no_id_overrides(bad_h)
            self.assertTrue(any("BIO_EVIDENCE_PRIORITY" in e for e in errs_h) and any("L05" in e for e in errs_h) and any("legacy rank map" in e for e in errs_h))

            (p / "CITATION.cff").write_text('version: "2.7.0"\n', encoding="utf-8")
            (p / "README.md").write_text("# ExploreALS v2.7: Title\n`ExploreALS v2.7`\n**57 ALS therapeutic**\n**35 1-based GRCh38**\n**226 verified ClinicalTrials.gov**\n`55` SHA-256-locked core (`53` external accessions)\n`66`-entry Living Research Log **`16` participant-overlap**\n", encoding="utf-8")
            (p / "LICENSE-DATA.md").write_text("## 2. (`53` External Datasets)\n55 SHA-256-locked\n", encoding="utf-8")
            self.assertEqual(p4g.check_public_doc_release_parity(p, expected_version="2.7.0", n_port=57, n_cis=35, n_ds=55, n_ovl=16, n_upd=66, n_trials=226), [])

            (p / "CITATION.cff").write_text('version: "2.6.0"\n', encoding="utf-8")
            (p / "README.md").write_text("# ExploreALS v2.6: Stale\n", encoding="utf-8")
            (p / "LICENSE-DATA.md").write_text("## 2. (`45` External Datasets)\n47 SHA-256-locked\n", encoding="utf-8")
            bad_doc = p4g.check_public_doc_release_parity(p, expected_version="2.7.0", n_port=57, n_cis=35, n_ds=55, n_ovl=16, n_upd=66, n_trials=226)
            self.assertTrue(any("CITATION.cff" in e for e in bad_doc) and any("README.md" in e for e in bad_doc) and any("LICENSE-DATA.md" in e for e in bad_doc))

            (p / "scripts").mkdir()
            (p / "scripts" / "bad_esc.py").write_text('x = "\\("\n', encoding="utf-8")
            self.assertTrue(any("PYTHON_SYNTAX_WARNING" in e for e in p4g.check_python_syntax_warnings(p)))
            (p / "scripts" / "bad_esc.py").write_text('x = "\\\\("\n', encoding="utf-8")
            self.assertEqual(p4g.check_python_syntax_warnings(p), [])

        port96 = [
            {"accession_id": "EALS-040", "unsolved_hurdles_structured": "ASTROCYTE_BYSTANDER_COUNTER_SCREEN", "discriminating_next_test": "Test Window #3."},
            {"accession_id": "EALS-044", "unsolved_hurdles_structured": "PRM_GATE", "discriminating_next_test": "Co-quantify under a conditional stop-rule watch matching DPP6."},
        ]
        bad_sync = 'const DATA_SUM = {"EALS-040":{"verdict":"Tier 3 target.","edge_text":"Astrocyte counter-screen required."},"EALS-044":{"verdict":"Candidate marker.","edge_text":"Ranked third."}};\n'
        ok_sync = 'const DATA_SUM = {"EALS-040":{"verdict":"Tier 3 with astrocyte counter-screen.","edge_text":"Astrocyte counter-screening required."},"EALS-044":{"verdict":"Under a conditional stop-rule watch.","edge_text":"Conditional stop-rule watch matching DPP6."}};\n'
        self.assertEqual(len(p4g.check_cross_surface_governance_sync(port96, bad_sync, "bad")), 3)
        self.assertEqual(p4g.check_cross_surface_governance_sync(port96, ok_sync, "ok"), [])

        help_res = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_explorer.py"), "--help"], capture_output=True, text=True, timeout=15, check=False)
        self.assertEqual(help_res.returncode, 0, help_res.stderr)
        self.assertIn("--public-docs-only", help_res.stdout)

    @skip_unless_tag(HAS_NODE, "node", "Node.js not available on PATH for JS VM gate tests")
    def test_node_js_citation_monograph_runtime_and_glossary_collision_gates(self) -> None:
        import phase4_gates as p4g

        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            ok_html = p / "ok.html"
            ok_html.write_text(
                '<script>/*noop*/</script><script>const DATA_PORT=[{"id":"EALS-001"}]; const DATA_SUM={}; const DATA_RELEASE_META=[]; const DATA_MONOGRAPHS={};'
                'const DATA_UPDATES=[{"id":"UPD-1","post":"(1) Verified PMID:34873335 and NCT07855211."}];'
                "function splitLongClauseAtPivots(s){ return [s]; }</script>",
                encoding="utf-8",
            )
            self.assertEqual(p4g.check_explorer_js_update_citation_conservation(ok_html), [])
            bad_html = p / "bad.html"
            bad_html.write_text(
                '<script>/*noop*/</script><script>const DATA_PORT=[{"id":"EALS-001","txt":"bad undefined value"}]; const DATA_SUM={}; const DATA_RELEASE_META=[]; const DATA_MONOGRAPHS={};'
                'const DATA_UPDATES=[{"id":"UPD-1","post":"(1) Verified PMID:34873335 (unbalanced"}];'
                "function splitLongClauseAtPivots(s){ return [s.replace('PMID:34873335', '')]; }</script>",
                encoding="utf-8",
            )
            bad_js = p4g.check_explorer_js_update_citation_conservation(bad_html)
            for tag in ("JS_SPLIT_DROPPED_ACCESSION", "JS_SPLIT_UNBALANCED_PAREN", "JS_PAYLOAD_LITERAL_CORRUPTION"):
                self.assertTrue(any(tag in e for e in bad_js), f"Missing {tag} in {bad_js}")

            bad_m = p / "EALS-999.html"
            bad_m.write_text("<script>const DATA_PORT = []; function renderDossierMain(){ return missingHelperFn(); } renderDossierMain();</script>", encoding="utf-8")
            m_errs = p4g.check_standalone_monograph_js_runtime([bad_m])
            self.assertTrue(any("STANDALONE_MONOGRAPH_JS_RUNTIME_ERR[EALS-999]" in e and "ReferenceError" in e for e in m_errs), m_errs)

        bad_gl = """<script>
const GLOSSARY_ABBR = {
  'PPP': 'Pentose phosphate pathway',
  'FANS': 'Fluorescence-activated nuclei sorting',
  'XYZ': 'Dummy short key',
};
const GLOSSARY_PLURAL_OK = new Set([]);
const GLOSSARY_RE = new RegExp(
  '(?<![A-Za-z0-9_])(?:' +
  Object.keys(GLOSSARY_ABBR).sort((a,b)=>b.length-a.length).join('|') +
  ')(?![A-Za-z0-9_])',
  'g'
);
const DATA_SUM = {"EALS-001":{"verdict":"Sun 2023 UKB-PPP plasma Olink; Flecainide FANS PMID:26844270; AA-XYZ compound."}};
</script>"""
        gl_errs = p4g.check_glossary_tooltip_collisions(bad_gl, "bad.html")
        for tag in ("GLOSSARY_COLLISION_UKB_PPP", "GLOSSARY_COLLISION_FLECAINIDE_FANS", "GLOSSARY_COMPOUND_COLLISION"):
            self.assertTrue(any(tag in e for e in gl_errs), f"Missing {tag} in {gl_errs}")

        good_gl = """<script>
const GLOSSARY_ABBR = {
  'UKB-PPP': 'UK Biobank Pharma Proteomics Project',
  'PPP': 'Pentose phosphate pathway',
  'FANS': 'Fluorescence-activated nuclei sorting',
};
const GLOSSARY_PLURAL_OK = new Set([]);
const GLOSSARY_RE = new RegExp(
  '(?<![A-Za-z0-9_])(?:' +
  Object.keys(GLOSSARY_ABBR).sort((a,b)=>b.length-a.length).map(k =>
    k === 'FANS' ? '(?<!Flecainide\\\\s)(?<!flecainide\\\\s)(?<!Flecainide\\\\s\\\\()(?<!flecainide\\\\s\\\\()FANS(?!\\\\s+(?:PMID:26844270|Park\\\\b))' : k
  ).join('|') +
  ')(?![A-Za-z0-9_])',
  'g'
);
const DATA_SUM = {"EALS-001":{"verdict":"Sun 2023 UKB-PPP plasma Olink; Flecainide FANS PMID:26844270; sorted-nuclei FANS Iso-Seq; PPP NADPH."}};
</script>"""
        self.assertEqual(p4g.check_glossary_tooltip_collisions(good_gl, "ok.html"), [])

    def test_monograph_5r_structure_readability_and_accession_floors(self) -> None:
        import json
        import re

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        self.assertTrue(html_path.is_file(), f"Explorer HTML missing at {html_path}")
        html = html_path.read_text(encoding="utf-8")

        m = re.search(r"^const DATA_MONOGRAPHS = (.*);$", html, re.M)
        self.assertIsNotNone(m, "const DATA_MONOGRAPHS missing from Explorer HTML")
        dm = json.loads(m.group(1))
        expected_ids = {"EALS-001", "EALS-002", "EALS-006", "EALS-007", "EALS-030", "EALS-031", "EALS-034", "EALS-037"}
        self.assertEqual(set(dm.keys()), expected_ids)

        # True 5R renderer, A11y, and print-CSS invariants in JS/CSS
        for tok in (
            "data-toggle-5r-all",
            '<details class="r5-audit',
            "Right Safety:</span> Target Safety Assessment",
            "r5-prose",
            "r5-kpi-val",
            'tabindex="0" role="region" aria-label=',
            'aria-labelledby="sec-safety-h"',
            "details.r5-audit:not([open])::details-content, details.r5-audit::details-content",
        ):
            self.assertIn(tok, html, f"Missing 5R UI token {tok!r} in Explorer HTML")

        acc_re = re.compile(
            r"(?<![A-Za-z0-9])("
            r"PMID:\d{5,9}|PMC\d{6,9}|10\.\d{4,9}/[^\s,;)\]\u00b7&<>\"']+"
            r"|NCT\d{8}|ACTRN\d{14}|ISRCTN\d{8}|CTR\d{8}|EUCT(?:R)?(?:[:\-\s]+)?\d{4}-\d{6}-\d{2}(?:-\d{2})?|EudraCT[:\s]+\d{4}-\d{6}-\d{2}|jRCTs?\d{9,10}|ChiCTR\d{10}|UMIN\d{9}|DRKS\d{8}"
            r"|(?:WO20\d{8}|US\d{7,11}|CA\d{7})(?:[A-Z]\d?)?"
            r"|PDB[:\s]+[0-9][A-Za-z0-9]{3}"
            r"|CHEMBL\d+|CID:\d+|ENS[GT]\d{11}(?:\.\d+)?|HGNC:\d+|MGI:\d+|OMIM[:\s]+\d{6}|AF-[A-Z0-9]{6,10}(?:-F\d+)?"
            r"|GCST\d{6,9}|GSE\d{4,8}|GSM\d{6,8}|PXD\d{5,8}|PRJNA\d{5,9}|syn\d{6,10}|rs\d{3,12}|EALS-\d{3}(?:\.\d+)?"
            r")(?![A-Za-z0-9])"
        )
        raw_enum_re = re.compile(r"\b(?:PASS|CAUTION|FAIL)_[A-Z0-9_]+\b")
        expected_slots = [
            ("target", "01", "Right Target"),
            ("tissue", "02", "Right Tissue & Exposure"),
            ("modality", "04", "Right Modality & Exposure"),
            ("patient", "05", "Right Patient"),
        ]
        # Locked pre-overhaul accession count floors (all fields / sections) guaranteeing zero lost citations
        acc_floors = {
            "EALS-001": (58, 50),
            "EALS-002": (54, 46),
            "EALS-006": (56, 38),
            "EALS-007": (55, 48),
            "EALS-030": (74, 64),
            "EALS-031": (58, 51),
            "EALS-034": (43, 32),
            "EALS-037": (42, 33),
        }

        def walk_s(o):
            if isinstance(o, str):
                yield o
            elif isinstance(o, list):
                for x in o:
                    yield from walk_s(x)
            elif isinstance(o, dict):
                for v in o.values():
                    yield from walk_s(v)

        def sents(txt: str) -> list[str]:
            out = []
            for para in re.split(r"\n+", (txt or "").strip()):
                clean = re.sub(r"\s+", " ", para.strip())
                if not clean:
                    continue
                prot = re.sub(r"\b(et al|Fig|Figs|Supp|Ref|vs|Dr|No|Eq|incl|approx|cf)\.", r"\1<DOT>", clean)
                out.extend(p.replace("<DOT>", ".").strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])", prot) if p.strip())
            return out

        def max_paren_depth(txt: str) -> int:
            d = md = 0
            for ch in txt:
                if ch in "([":
                    d += 1
                    md = max(md, d)
                elif ch in ")]" and d > 0:
                    d -= 1
            return md

        def count_accs(obj) -> int:
            blob = "\n".join(walk_s(obj))
            return len({re.sub(r"\s+", " ", x.strip().rstrip(".,;:")) for x in acc_re.findall(blob)})

        for cid, spec in sorted(dm.items()):
            secs = spec.get("sections") or []
            self.assertEqual(len(secs), 4, f"{cid}: expected 4 structured 5R cards")
            for idx, (sec, (ekey, enum_s, epillar)) in enumerate(zip(secs, expected_slots)):
                self.assertIsInstance(sec, dict, f"{cid}.sections[{idx}] must be structured 5R dict")
                self.assertEqual((sec.get("key"), sec.get("num"), sec.get("pillar")), (ekey, enum_s, epillar))
                self.assertIn(sec.get("tone"), {"strong", "partial", "gate", "risk"})
                self.assertTrue(sec.get("status") and not raw_enum_re.search(sec["status"]), f"{cid}: raw enum in status")
                self.assertTrue(sec.get("bluf") and sec.get("metrics") and sec.get("bullets"))
                vis_texts = [sec["bluf"]] + [b[1] for b in sec["bullets"]]
                vis_words = sum(len(t.split()) for t in vis_texts)
                self.assertLessEqual(vis_words, 220, f"{cid}.{ekey}: visible words {vis_words} > 220")
                for t in vis_texts:
                    for s in sents(t):
                        self.assertLessEqual(len(s.split()), 36, f"{cid}.{ekey}: visible sentence > 36w: {s}")
                for b in sec["bullets"]:
                    self.assertLessEqual(len(b[1].split()), 65, f"{cid}.{ekey}: bullet > 65w: {b[0]}")
                for an in sec.get("audit_notes") or []:
                    for s in sents(an[1]):
                        self.assertLessEqual(len(s.split()), 50, f"{cid}.{ekey}: audit sentence > 50w: {s}")
                for s_sec in walk_s(sec):
                    self.assertNotIn("->", s_sec, f"{cid}.{ekey}: telegraphic arrow in 5R section")
            for txt in walk_s(spec):
                self.assertLessEqual(max_paren_depth(txt), 1, f"{cid}: nested parens in {txt[:120]!r}")
                for s in sents(txt):
                    self.assertLessEqual(len(s.split()), 55, f"{cid}: sentence > 55w: {s}")
            n_all, n_sec = count_accs(spec), count_accs(secs)
            f_all, f_sec = acc_floors[cid]
            self.assertGreaterEqual(n_all, f_all, f"{cid}: total accessions dropped ({n_all} < {f_all})")
            self.assertGreaterEqual(n_sec, f_sec, f"{cid}: section accessions dropped ({n_sec} < {f_sec})")

    def test_sitewide_readability_triage_subunits_and_ui_invariants(self) -> None:
        import json
        import re

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        self.assertTrue(html_path.is_file(), f"Explorer HTML missing at {html_path}")
        html = html_path.read_text(encoding="utf-8")

        # Wave 0-4 shared design-system, CSS container query, print expansion, and cross-tab UI tokens
        for tok in (
            ".prose-body",
            ".kpi-val",
            "details:is(.audit-drawer, .r5-audit)",
            "details.audit-drawer:not([open])::details-content, details.audit-drawer::details-content { content-visibility: visible; block-size: auto; overflow: visible; }",
            ".cq-pane",
            ".cq-2",
            ".cq-2-wide",
            ".cq-3",
            ".cq-4",
            ".cq-date-3",
            'id="home-contrasts-strip"',
            '<select id="tr-filter" aria-hidden="true" tabindex="-1" class="hidden">',
            '<select id="rep-filter" aria-hidden="true" tabindex="-1" class="hidden">',
            "Side-by-Side Subunit Comparison Matrix",
            "subcard-",
            'font-size="13.5"',
        ):
            self.assertIn(tok, html, f"Missing site-wide UX token {tok!r} in Explorer HTML")
        self.assertNotIn('id="contrasts-drawer"', html, "Tab 1 #contrasts-drawer must remain removed (consolidated onto Home)")

        ds = json.loads(re.search(r"^const DATA_SUM = (.*);$", html, re.M).group(1))
        dm = json.loads(re.search(r"^const DATA_MONOGRAPHS = (.*);$", html, re.M).group(1))
        sub = json.loads(re.search(r"^const DATA_SUB = (.*);$", html, re.M).group(1))
        upd = json.loads(re.search(r"^const DATA_UPDATES = (.*);$", html, re.M).group(1))

        def walk_s(o):
            if isinstance(o, str):
                yield o
            elif isinstance(o, list):
                for x in o:
                    yield from walk_s(x)
            elif isinstance(o, dict):
                for v in o.values():
                    yield from walk_s(v)

        def sents(txt: str) -> list[str]:
            out = []
            for para in re.split(r"\n+", (txt or "").strip()):
                clean = re.sub(r"\s+", " ", para.strip())
                if not clean:
                    continue
                prot = re.sub(r"\b(et al|Fig|Figs|Supp|Ref|vs|Dr|No|Eq|incl|approx|cf)\.", r"\1<DOT>", clean)
                out.extend(p.replace("<DOT>", ".").strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])", prot) if p.strip())
            return out

        def max_paren_depth(txt: str) -> int:
            d = md = 0
            for ch in txt:
                if ch in "([":
                    d += 1
                    md = max(md, d)
                elif ch in ")]" and d > 0:
                    d -= 1
            return md

        # Wave 1: Monograph top-half & 03 Right Safety structured schema across all 8 monographs
        for cid, spec in sorted(dm.items()):
            vb = spec.get("verdict_box") or {}
            self.assertTrue(vb.get("exec_bluf"), f"{cid}: missing verdict_box.exec_bluf")
            self.assertLessEqual(max_paren_depth(vb["exec_bluf"]), 1, f"{cid}: nested parens in exec_bluf")
            for s in sents(vb["exec_bluf"]):
                self.assertLessEqual(len(s.split()), 36, f"{cid}: exec_bluf sentence > 36w: {s}")
            self.assertGreaterEqual(len(vb.get("pass_short") or []), 2, f"{cid}: missing pass_short")
            self.assertGreaterEqual(len(vb.get("kill_short") or []), 2, f"{cid}: missing kill_short")
            self.assertTrue((spec.get("causal") or {}).get("trap_short"), f"{cid}: missing causal.trap_short")
            sm = spec.get("safety_meta") or {}
            self.assertTrue(sm.get("bluf") and sm.get("status") and sm.get("tone"), f"{cid}: incomplete safety_meta")
            if cid in {"EALS-006", "EALS-007", "EALS-030", "EALS-034", "EALS-037"}:
                self.assertTrue(sm.get("struct_table"), f"{cid}: missing structured 3D struct_table")

        # Wave 2: Structured Triage Dossier v2 across all non-monograph dossiers (derived dynamically)
        dp = {r["id"]: r for r in json.loads(re.search(r"^const DATA_PORT = (.*);$", html, re.M).group(1))}
        self.assertEqual(len(ds), len(dp), f"DATA_SUM ({len(ds)}) != DATA_PORT ({len(dp)})")
        triage_ids = sorted(cid for cid in ds if cid not in dm)
        expected_triage = len(dp) - len(dm)
        self.assertGreaterEqual(expected_triage, 50, f"Expected >=50 non-monograph dossiers, got {expected_triage}")
        self.assertEqual(len(triage_ids), expected_triage, f"Expected {expected_triage} non-monograph dossiers, got {len(triage_ids)}")
        for cid in triage_ids:
            rec = ds[cid]
            tv2 = rec.get("triage_v2")
            self.assertIsInstance(tv2, dict, f"{cid}: missing triage_v2 dict")
            self.assertIn(tv2.get("tone"), {"strong", "partial", "gate", "risk"}, f"{cid}: invalid triage_v2 tone")
            self.assertEqual(len(tv2.get("kpis") or []), 4, f"{cid}: expected 4 triage_v2 KPIs")
            self.assertTrue(tv2.get("bluf") and tv2.get("hyp_short"), f"{cid}: missing core triage_v2 text")
            if dp[cid].get("dec") != "DROP":
                self.assertTrue(tv2.get("next_short"), f"{cid}: non-DROP dossier missing next_short")
            self.assertTrue(tv2.get("proves_bullets") and tv2.get("disproves_bullets"), f"{cid}: missing pro/con bullets")
            # Verbatim audit strings must be preserved for zero-loss provenance
            for raw_k in ("hyp", "verdict", "proves", "disproves"):
                self.assertTrue(rec.get(raw_k), f"{cid}: verbatim audit field {raw_k!r} missing")
            vis_texts = (
                [tv2["bluf"], tv2["hyp_short"], tv2["next_short"]]
                + [b[1] for b in tv2["proves_bullets"]]
                + [b[1] for b in tv2["disproves_bullets"]]
            )
            for t in vis_texts:
                self.assertNotIn("->", t, f"{cid}: telegraphic arrow in visible triage_v2")
                self.assertLessEqual(max_paren_depth(t), 1, f"{cid}: nested parens in visible triage_v2: {t[:100]!r}")
                for s in sents(t):
                    self.assertLessEqual(len(s.split()), 36, f"{cid}: visible triage_v2 sentence > 36w: {s}")

        # Wave 3: Structured Subunit Dissection across all 18 subunits
        self.assertEqual(len(sub), 18, f"Expected 18 subunits, got {len(sub)}")
        for row in sub:
            sid = row.get("id", "?")
            for k in ("gnomad_kpi", "depmap_kpi", "pocket_kpi", "ruling_1line", "ruling_bluf", "gnomad", "drug", "vbody"):
                self.assertTrue(row.get(k), f"{sid}: missing subunit field {k!r}")
            self.assertLessEqual(max_paren_depth(row["ruling_bluf"]), 1, f"{sid}: nested parens in ruling_bluf")
            for s in sents(row["ruling_bluf"]):
                self.assertLessEqual(len(s.split()), 36, f"{sid}: ruling_bluf sentence > 36w: {s}")

        # Site-wide unique accession conservation floors (zero-drop guard across all 4 payloads)
        acc_re = re.compile(
            r"(?<![A-Za-z0-9])("
            r"PMID:\d{5,9}|PMC\d{6,9}|10\.\d{4,9}/[^\s,;)\]\u00b7&<>\"']+"
            r"|NCT\d{8}|ACTRN\d{14}|ISRCTN\d{8}|CTR\d{8}|EUCT(?:R)?(?:[:\-\s]+)?\d{4}-\d{6}-\d{2}(?:-\d{2})?|EudraCT[:\s]+\d{4}-\d{6}-\d{2}|jRCTs?\d{9,10}|ChiCTR\d{10}|UMIN\d{9}|DRKS\d{8}"
            r"|(?:WO20\d{8}|US\d{7,11}|CA\d{7})(?:[A-Z]\d?)?"
            r"|PDB[:\s]+[0-9][A-Za-z0-9]{3}"
            r"|CHEMBL\d+|CID:\d+|ENS[GT]\d{11}(?:\.\d+)?|HGNC:\d+|MGI:\d+|OMIM[:\s]+\d{6}|AF-[A-Z0-9]{6,10}(?:-F\d+)?"
            r"|GCST\d{6,9}|GSE\d{4,8}|GSM\d{6,8}|PXD\d{5,8}|PRJNA\d{5,9}|syn\d{6,10}|rs\d{3,12}|EALS-\d{3}(?:\.\d+)?"
            r")(?![A-Za-z0-9])"
        )
        for lbl, obj, floor in (
            ("DATA_SUM", ds, 693),
            ("DATA_MONOGRAPHS", dm, 336),
            ("DATA_SUB", sub, 112),
            ("DATA_UPDATES", upd, 867),
        ):
            n_acc = len({re.sub(r"\s+", " ", x.strip().rstrip(".,;:")) for x in acc_re.findall("\n".join(walk_s(obj)))})
            self.assertGreaterEqual(n_acc, floor, f"{lbl}: unique accessions dropped ({n_acc} < {floor})")

class TestProvenanceReleaseGovernanceAndSanitization(unittest.TestCase):
    def test_provenance_gates_comprehensive_negative_coverage(self) -> None:
        from provenance_gates import verify_provenance_gates

        clean_in = [{"carbon_id": "C001", "genes_or_drug_ids": "CHEMBL12345;NCT04414345"}]
        clean_ev = [{"evidence_id": "EV-1", "p_value": "0.002", "fdr_or_adjusted_p": "0.01", "sample_size_n": "42", "source_id_or_locator": "PMID:34873335", "source_dataset_or_id": "DS001", "notes": "clean"}]
        clean_rn = [{"analysis_run_id": "RUN-1", "reproduced_verified": "yes"}]
        self.assertEqual(verify_provenance_gates(clean_in, clean_ev, clean_rn), [])

        bad_in = [{"carbon_id": "C001", "genes_or_drug_ids": "CHEMBL_BAD;NCT1234"}]
        bad_rn = [{"analysis_run_id": "RUN-1", "reproduced_verified": "maybe"}]
        bad_ev = [
            {"evidence_id": "EV-MIX", "p_value": "0.08", "fdr_or_adjusted_p": "0.02", "sample_size_n": "10", "source_id_or_locator": "PMID:34873335", "source_dataset_or_id": "", "notes": ""},
            {"evidence_id": "EV-PH", "p_value": "0.99", "fdr_or_adjusted_p": "1.5", "sample_size_n": "n/a", "source_id_or_locator": "PMID:ABC123", "source_dataset_or_id": "", "notes": ""},
            {"evidence_id": "EV-N", "p_value": "notnum", "fdr_or_adjusted_p": "", "sample_size_n": "0", "source_id_or_locator": "CHEMBL99BAD", "source_dataset_or_id": "", "notes": ""},
        ]
        errs = verify_provenance_gates(bad_in, bad_ev, bad_rn)
        for token in (
            "INTAKE ID VIOLATION",
            "RUN BOOLEAN VIOLATION",
            "CONTRAST MIXING VIOLATION",
            "banned placeholder '0.99'",
            "out of [0, 1]",
            "banned placeholder 'n/a'",
            "EXTERNAL ID VIOLATION",
            "non-numeric p_value",
            "must be >= 1",
        ):
            self.assertTrue(any(token in e for e in errs), f"Missing {token!r} in {errs}")

    def test_option_c_trials_ledger_and_dataset_lock_schema(self) -> None:
        from verify_carbon_als import (
            validate_dataset_files_lock_schema,
            verify_clinical_trials_ledger,
            verify_option_c_atomic_update,
        )

        old_row = {"update_id": "UPD-1", "release_tag": "v2.4.0", "headline": " ".join(["w"] * 25), "decision_impact": " ".join(["w"] * 60), "new_evidence_or_revision": "(1) A (2) B (3) C ShieldALS", "prior_state_or_assumption": "x", "portfolio_and_gate_consequence": "y"}
        self.assertEqual(verify_option_c_atomic_update(old_row), [])
        good_row = {"update_id": "UPD-2", "release_tag": "v2.5.0", "headline": "Concise Ten Word Headline Covering Single Scientific Decision cleanly", "decision_impact": "Short decision impact summarizing clinical consequences.", "new_evidence_or_revision": "(1) First atomic point. (2) Second atomic point.", "prior_state_or_assumption": "Prior.", "portfolio_and_gate_consequence": "Consequence."}
        self.assertEqual(verify_option_c_atomic_update(good_row), [])
        bad_row = {"update_id": "UPD-3", "release_tag": "v2.5.0", "headline": " ".join(["w"] * 18), "decision_impact": " ".join(["w"] * 55), "new_evidence_or_revision": "(1) A (2) B (3) C ShieldALS " + " ".join(["w"] * 270), "prior_state_or_assumption": "ForgeALS", "portfolio_and_gate_consequence": "G1-Q1"}
        e_optc = verify_option_c_atomic_update(bad_row)
        for tok in ("headline must be 1..14 words", "decision_impact must be 1..50 words", "exceeds 260-word atomic cap", "at most 2 sub-points", "internal sibling/plan token"):
            self.assertTrue(any(tok in e for e in e_optc), f"Missing {tok} in {e_optc}")

        lock = {"ncts": {"NCT00000001": {"title": "T1", "brief_title": "T1", "official_title": "Official T1", "overall_status": "RECRUITING", "has_results": False, "enrollment": 40, "enrollment_type": "ESTIMATED", "primary_completion_date_type": "ESTIMATED", "completion_date_type": "ESTIMATED"}}}
        ok_tr = [{"nct_id": "NCT00000001", "brief_title": "T1", "official_title": "Official T1", "overall_status": "RECRUITING", "phases": "PHASE2", "enrollment": "40", "enrollment_type": "ESTIMATED", "has_results": "false", "primary_completion_date": "2026-12", "primary_completion_date_type": "ESTIMATED", "completion_date": "2027-01", "completion_date_type": "ESTIMATED", "last_update_post_date": "2026-11", "sponsor": "S1", "affected_eals_ids": "EALS-001", "trial_role": "ACTIVE_PORTFOLIO_READOUT", "indication_scope": "ALS_CLINICAL", "verified_as_of_date": "2026-12-03"}]
        self.assertEqual(verify_clinical_trials_ledger(ok_tr, lock, {"EALS-001"}), [])
        e_tr = verify_clinical_trials_ledger([dict(ok_tr[0], affected_eals_ids="EALS-999")], lock, {"EALS-001"})
        self.assertTrue(any("invalid affected_eals_ids" in e for e in e_tr))

        sha_ok = "a" * 64
        self.assertEqual(validate_dataset_files_lock_schema({"DS_S": {"is_dir": False, "files": [{"rel": ".", "size_bytes": 12, "sha256": sha_ok}]}, "DS_D": {"is_dir": True, "files": [{"rel": "sub/a.csv", "size_bytes": 4, "sha256": sha_ok}]}}, {"DS_S", "DS_D"}), [])
        bad_dfl = validate_dataset_files_lock_schema({"DS_S": {"is_dir": False, "files": [{"rel": "x.xlsx", "size_bytes": 12, "sha256": sha_ok}]}, "DS_D": {"is_dir": True, "files": [{"rel": "../esc.csv", "size_bytes": -1, "sha256": "bad"}]}}, {"DS_S", "DS_D"})
        for tok in ("DATASET_FILES_LOCK_SINGLE_FILE_REL", "DATASET_FILES_LOCK_DIR_REL", "DATASET_FILES_LOCK_SHA", "DATASET_FILES_LOCK_SIZE"):
            self.assertTrue(any(tok in e for e in bad_dfl), f"Missing {tok} in {bad_dfl}")

    def test_release_guards_provenance_resolver_enum_parity_and_sanitization(self) -> None:
        from _dossier_provenance_resolver import classify_basis_and_tier
        from _phase4_helpers import EVIDENCE_BASIS_ORDER
        from audit_public_sanitization import audit_directory
        from carbon_als.release_guards import (
            audit_quarantined_dataset_cooccurrence,
            audit_target_matrix_blast_radius,
            audit_watch_card_abstract_caveats,
            check_area_subset_conflation,
            check_fold_vs_pct_arithmetic,
            check_multitissue_threshold_scope,
            check_paginated_api_completeness,
            check_prose_compression_and_ext_hygiene,
            parse_negation_safe_boolean,
        )
        from phase3_gates import ALLOWED_EVIDENCE_BASIS
        from phase3b_gates import ALLOWED_P3B_BASIS

        # Dynamic cross-module enum parity & ordering (zero brittle hardcoded count)
        self.assertNotIn("MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING", ALLOWED_EVIDENCE_BASIS)
        self.assertEqual(set(EVIDENCE_BASIS_ORDER.keys()), set(ALLOWED_P3B_BASIS))
        self.assertTrue(set(ALLOWED_EVIDENCE_BASIS).issubset(set(ALLOWED_P3B_BASIS)))
        self.assertLess(EVIDENCE_BASIS_ORDER["MEASURED_HUMAN_GENETICS_AND_PATHOLOGY"], EVIDENCE_BASIS_ORDER["MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL"])
        self.assertLess(EVIDENCE_BASIS_ORDER["MEASURED_HUMAN_SPATIAL_OR_SNRNA"], EVIDENCE_BASIS_ORDER["PROTOCOL_STAGE_GATING_ONLY"])

        # Release guards
        self.assertFalse(parse_negation_safe_boolean("0 ALS/FTD GWAS; 0 Mendelian OMIM", [r"\bGWAS\b", r"\bMendelian\b", r"\bOMIM\b"])["matched"])
        self.assertTrue(parse_negation_safe_boolean("0 ALS GWAS; Autosomal recessive Mendelian DSMA5 (OMIM #614881)", [r"\bGWAS\b", r"\bMendelian\b", r"\bOMIM\b"])["matched"])

        mt_rows = [{"interval_id": "w1", "mn_med": -2.87, "sp_med": -3.58}, {"interval_id": "w2", "mn_med": -3.11, "sp_med": -5.13}]
        self.assertFalse(check_multitissue_threshold_scope(mt_rows, metric_cols=("mn_med", "sp_med"), threshold=5.0, claimed_scope="all_tissues")["passed"])
        self.assertTrue(check_multitissue_threshold_scope(mt_rows, metric_cols=("mn_med", "sp_med"), threshold=5.0, claimed_scope="single_tissue", single_tissue_col="mn_med")["requires_secondary_tissue_disclosure"])

        abs_map = {"P1": "CSF concentrations fell below detection limit so imputation findings are exploratory.", "P2": "In TDP-43 mouse models, muscle flux rises."}
        wc_bad = audit_watch_card_abstract_caveats([{"record_id": "P1", "verified_finding": "Higher K-index (|chi| effect)."}, {"record_id": "P2", "verified_finding": "Muscle flux rises."}], abs_map)
        self.assertFalse(wc_bad["passed"])
        self.assertIn("P1", wc_bad["unescaped_pipe_ids"])
        self.assertTrue(audit_watch_card_abstract_caveats([{"record_id": "P1", "verified_finding": "Below detection limit imputation is exploratory."}, {"record_id": "P2", "verified_finding": "In TDP-43 mouse model, muscle flux rises."}], abs_map)["passed"])

        self.assertTrue(check_paginated_api_completeness(570, 1851, page_sizes=[30, 30, 30, 12], assumed_fixed_step=100)["fixed_step_mismatch_detected"])
        self.assertTrue(check_paginated_api_completeness(1856, 1856, page_sizes=[30] * 61 + [26])["exact_complete"])

        self.assertTrue(audit_quarantined_dataset_cooccurrence("Spiteri 2025 motor cortex TMTpro -0.304 (p=0.048)", "bad"))
        self.assertFalse(audit_quarantined_dataset_cooccurrence("Spiteri 2025 PXD062542 quarantined raw-only with 0 processed human TMT tables", "ok"))
        self.assertTrue(check_fold_vs_pct_arithmetic("4-to-5x shunting (+237% to +418%) into donor", "bad"))
        self.assertFalse(check_fold_vs_pct_arithmetic("3.4-to-5.2x shunting (+237% to +418%) into donor", "ok"))
        self.assertTrue(check_prose_compression_and_ext_hygiene("PRIDE PXD062542 deposits 50 human.raw files", "bad"))
        self.assertFalse(check_prose_compression_and_ext_hygiene("PRIDE PXD062542 deposits 50 human raw-MS files", "ok"))
        self.assertTrue(check_area_subset_conflation("WT 2CY7 + H280A 2Z0D (+1,281\u20131,316 \u00c5\u00b2 apolar core exposure)", "Val319 truncation exposes 1,280.88 \u00c5\u00b2 (2CY7, 70.4% apolar) to 1,316.37 \u00c5\u00b2 (2Z0D, 72.6% apolar)", "bad"))
        self.assertFalse(check_area_subset_conflation("WT 2CY7 + H280A 2Z0D (+1,281\u20131,316 \u00c5\u00b2 core exposure, 70\u201373% apolar)", "Val319 truncation exposes 1,280.88 \u00c5\u00b2 (2CY7, 70.4% apolar) to 1,316.37 \u00c5\u00b2 (2Z0D, 72.6% apolar)", "ok"))

        self.assertEqual(classify_basis_and_tier({"evidence_id": "EV-LIV-007", "source_type": "RARE_VARIANT_GENETICS_AND_STRUCTURAL", "source_id_or_locator": "PMID:41917433", "cohort_and_stratum": "Project MinE", "epistemic_weight": "HIGH"})[:2], ("Human Genetics / QTL", "Human RCT / Genetics"))
        self.assertEqual(classify_basis_and_tier({"evidence_id": "EV-LIV-010", "source_type": "CNS_PATHOLOGY_AND_SPLICING_CHECK", "source_id_or_locator": "DS001_COUNTS;GSE310723_iPSC", "cohort_and_stratum": "NYGC", "epistemic_weight": "MODERATE"})[0], "Human RNA / Splicing Recompute")

        # Blast-radius + audit_public_sanitization (CRLF + forbidden local-only test export)
        with tempfile.TemporaryDirectory() as td:
            r = Path(td)
            (r / "scripts").mkdir(parents=True)
            (r / "scripts" / "a.py").write_text("ENUM = 'RETIRED_X'\n", encoding="utf-8")
            (r / "scripts" / "b.py").write_text("ENUM = 'RETIRED_X'\n", encoding="utf-8")
            br_bad = audit_target_matrix_blast_radius(r, ["scripts/a.py", "scripts/a.py", "scripts/miss.py"], {"RET": r"RETIRED_X"}, scan_dirs=("scripts",), include_files=())
            self.assertFalse(br_bad["passed"])
            self.assertIn("scripts/b.py", br_bad["outside_matrix_leaks"]["RET"])
            self.assertTrue(audit_target_matrix_blast_radius(r, ["scripts/a.py", "scripts/b.py"], {"RET": r"RETIRED_X"}, scan_dirs=("scripts",), include_files=())["passed"])

            pub = r / "pub_export"
            (pub / "registries").mkdir(parents=True)
            (pub / "work" / "phase3a_execution_safety" / "outputs").mkdir(parents=True)
            (pub / "registries" / "clean.csv").write_bytes(b"a,b\n1,2\n")
            self.assertEqual(audit_directory(pub), [])

            (pub / "work" / "phase3a_execution_safety" / "outputs" / "run_p3a_003_execution_readiness_summary.json").write_bytes(b'{"ok": true}\r\n')
            (pub / "tests" / "workspace").mkdir(parents=True)
            (pub / "tests" / "workspace" / "leak.py").write_bytes(b"x = 1\n")
            san_errs = audit_directory(pub)
            self.assertTrue(any("CRLF_EOL_DRIFT" in e for e in san_errs), san_errs)
            self.assertTrue(any("FORBIDDEN_LOCAL_TEST_EXPORT" in e for e in san_errs), san_errs)

    def test_bundled_ds_elig_bed_lf_checkout_and_tamper_rejection(self) -> None:
        if not has_ds("DS_ELIG_BED"):
            self.skipTest("[TAG:staged_data] Bundled DS_ELIG_BED not present")
        from carbon_als.loaders import resolve_dataset_path
        from scripts.phase1_batches.batch_runner_utils import _dir_matches_per_file_lock

        ds_rows = {r["dataset_id"]: r["sha256"] for r in load_csv("datasets_manifest.csv")}
        exp_sha = ds_rows["DS_ELIG_BED"].strip().lower()
        elig_src = resolve_dataset_path("DS_ELIG_BED", verify_hash=True)
        with tempfile.TemporaryDirectory() as td:
            lf_copy = Path(td) / "elig_lf"
            shutil.copytree(elig_src, lf_copy)
            for fp in lf_copy.rglob("*"):
                if fp.is_file():
                    fp.write_bytes(fp.read_bytes().replace(b"\r\n", b"\n"))
            self.assertTrue(_dir_matches_per_file_lock("DS_ELIG_BED", lf_copy, exp_sha))
            tampered = lf_copy / "package.json"
            tampered.write_bytes(tampered.read_bytes() + b" ")
            self.assertFalse(_dir_matches_per_file_lock("DS_ELIG_BED", lf_copy, exp_sha))

    def test_verify_carbon_als_sha256_memo_and_root_cached_fail_fast(self) -> None:
        import io
        from contextlib import redirect_stderr
        from unittest import mock

        import scripts.verify_carbon_als as vca

        with tempfile.TemporaryDirectory() as td:
            tr = Path(td)
            fp = tr / "sample.txt"
            fp.write_bytes(b"hello world\n")
            vca.clear_sha256_memo()
            h1 = vca.sha256_path(fp, "raw")
            found1, a1 = vca.sha256_anchor(fp, h1)
            self.assertTrue(found1)
            self.assertEqual(a1, h1)

            # Mutating file in-place hits memo until clear_sha256_memo() is called
            fp.write_bytes(b"mutated payload\n")
            self.assertEqual(vca.sha256_path(fp, "raw"), h1)
            vca.clear_sha256_memo()
            h2 = vca.sha256_path(fp, "raw")
            self.assertNotEqual(h2, h1)
            vca.clear_sha256_memo()

            # --mode cached invoked in a workspace root (reports/candidates present, top-level docs absent) fails fast
            (tr / "reports" / "candidates").mkdir(parents=True)
            err_buf = io.StringIO()
            with mock.patch.object(vca, "CARBON_ROOT", tr), mock.patch("sys.argv", ["verify_carbon_als.py", "--mode", "cached"]), redirect_stderr(err_buf):
                with self.assertRaises(SystemExit) as ctx:
                    vca.main()
            self.assertEqual(ctx.exception.code, 2)
            self.assertIn("reports/github_pages/scripts/verify_explore_als.py --mode cached", err_buf.getvalue())

    def test_analysis_run_datasets_fk_gate(self) -> None:
        import csv
        import sys

        if str(ROOT / "scripts") not in sys.path:
            sys.path.insert(0, str(ROOT / "scripts"))
        from verify_carbon_als import verify_analysis_run_datasets_fk

        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            dm_ids = {r["dataset_id"] for r in csv.DictReader(fh)}
        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar_rows = list(csv.DictReader(fh))
        self.assertEqual(verify_analysis_run_datasets_fk(ar_rows, dm_ids), [])

        bad_errs = verify_analysis_run_datasets_fk(
            [
                {"analysis_run_id": "RUN-TEST-OK", "datasets_used": "DS_CRYPTIC;DS_BRYCE_APA"},
                {"analysis_run_id": "RUN-TEST-API", "datasets_used": ""},
                {"analysis_run_id": "RUN-TEST-UNK", "datasets_used": "DS_UNREGISTERED_FAKE"},
                {"analysis_run_id": "RUN-TEST-DUP", "datasets_used": "DS_CRYPTIC;DS_CRYPTIC"},
                {"analysis_run_id": "RUN-TEST-BLANK", "datasets_used": "DS_CRYPTIC;;DS_BRYCE_APA"},
                {"analysis_run_id": "RUN-TEST-PAD", "datasets_used": " DS_CRYPTIC"},
                {"analysis_run_id": "RUN-TEST-WS", "datasets_used": "   "},
            ],
            dm_ids,
        )
        self.assertEqual(len(bad_errs), 5, f"Expected exactly 5 synthetic FK/format failures, got: {bad_errs}")
        self.assertTrue(any("unknown dataset_id 'DS_UNREGISTERED_FAKE'" in e for e in bad_errs))
        self.assertTrue(any("duplicate dataset_id 'DS_CRYPTIC'" in e for e in bad_errs))
        self.assertTrue(any("RUN-TEST-BLANK" in e and "malformed or padded" in e for e in bad_errs))
        self.assertTrue(any("RUN-TEST-PAD" in e and "malformed or padded" in e for e in bad_errs))
        self.assertTrue(any("RUN-TEST-WS" in e and "whitespace-only" in e for e in bad_errs))

    def test_cross_surface_parity_truncation_sync_claims_and_year_lock(self) -> None:
        """Layer-1 v2.12.3+ hardenings: zero mid-token accession truncation, 100% HTML PMID lock,
        8/8 standalone monograph parity, whole-surface retired-claim ban, UPD-* sync-claim parity,
        and forward-looking author-year lock parity."""
        import csv
        import json
        import re

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        self.assertTrue(html_path.is_file(), f"Missing Explorer HTML at {html_path}")
        html_txt = html_path.read_text(encoding="utf-8")
        mono_dir = html_path.parent / "monographs"
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        pmids_lk = lk.get("pmids", {})

        def _js(src: str, name: str):
            m = re.search(rf"^const {name} = (.*);$", src, re.M)
            self.assertIsNotNone(m, f"Missing JS payload {name}")
            return json.loads(m.group(1))

        dm_idx = _js(html_txt, "DATA_MONOGRAPHS")
        ds_idx = _js(html_txt, "DATA_SUM")
        ev_idx = _js(html_txt, "DATA_EV")
        upd_idx = _js(html_txt, "DATA_UPDATES")

        # 1. Zero mid-token accession truncation & 100% HTML PMID lock across index.html + all 8 monographs
        mono_ids = ("EALS-001", "EALS-030", "EALS-002", "EALS-006", "EALS-031", "EALS-007", "EALS-034", "EALS-037")
        surfaces: list[tuple[str, str]] = [("docs/index.html", html_txt)]
        for mcid in mono_ids:
            mfp = mono_dir / f"{mcid}.html"
            self.assertTrue(mfp.is_file(), f"Missing standalone monograph {mfp}")
            mtxt = mfp.read_text(encoding="utf-8")
            surfaces.append((f"docs/monographs/{mcid}.html", mtxt))
            # 2. Standalone monograph parity (DATA_MONOGRAPHS, DATA_EV, DATA_UPDATES_COUNT, clean hrefs)
            self.assertNotIn("CARBON_ALS_INTERACTIVE_EXPLORER.html", mtxt, f"{mcid}.html has unrewritten Explorer link")
            self.assertEqual(_js(mtxt, "DATA_MONOGRAPHS")[mcid], dm_idx[mcid], f"{mcid}.html DATA_MONOGRAPHS drift")
            self.assertEqual(_js(mtxt, "DATA_EV")[mcid], ev_idx[mcid], f"{mcid}.html DATA_EV drift")
            exp_cnt = sum(1 for u in upd_idx if mcid in u["ids"] or any(x.startswith(mcid + ".") for x in u["ids"]))
            self.assertEqual(_js(mtxt, "DATA_UPDATES_COUNT"), {mcid: exp_cnt}, f"{mcid}.html DATA_UPDATES_COUNT drift")

        for sname, stxt in surfaces:
            short_p = re.findall(r"PMID:\d{1,5}(?!\d)", stxt)
            short_n = re.findall(r"\bNCT\d{1,7}(?!\d)", stxt)
            self.assertEqual(short_p, [], f"Truncated PMID token(s) in {sname}: {short_p}")
            self.assertEqual(short_n, [], f"Truncated NCT token(s) in {sname}: {short_n}")
            miss_p = sorted({p for p in re.findall(r"PMID:(\d+)", stxt) if p not in pmids_lk})
            self.assertEqual(miss_p, [], f"Unlocked PMID(s) in {sname}: {miss_p}")

        # 3. Whole-surface retired-claim ban across all HTMLs, active CSVs, and run_p4_032 JSON
        r32_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_032_v2123_sarm1_baricitinib_phospho_eval.json"
        extra_surfaces = [
            *surfaces,
            ("living_evidence_updates.csv", (ROOT / "registries" / "living_evidence_updates.csv").read_text(encoding="utf-8")),
            ("phase4_unified_portfolio.csv", (ROOT / "registries" / "phase4_unified_portfolio.csv").read_text(encoding="utf-8")),
            ("run_p4_032.json", r32_fp.read_text(encoding="utf-8")),
        ]
        retired_claims = (
            "is >90-95% ecto-CD38/BST1-generated",
            "uncontrolled 41/52 (21.2% attrition)",
            "plasma EV (L1CAM+-enriched) CFL1",
            "plasma extracellular vesicle (L1CAM+-enriched) CFL1",
            "tool mouse-selective TDI-6570",
            "(22/29.8 LoF) (10/11.2 LoF",
            "38.2% (2:2) to 61.8% (4:0)",
            "Watts 2024",
            "Watts et al. 2024",
        )
        for sname, stxt in extra_surfaces:
            for claim in retired_claims:
                self.assertNotIn(claim, stxt, f"Retired claim {claim!r} resurfaced in {sname}")

        # 4 & 5. Forward-looking (v2.12.3+) UPD-* sync-claim parity & author-year lock parity
        def _ver_tuple(tag: str) -> tuple[int, int, int]:
            m = re.match(r"^v(\d+)\.(\d+)(?:\.(\d+))?$", (tag or "").strip())
            return tuple(int(x or 0) for x in m.groups()) if m else (0, 0, 0)

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                if _ver_tuple(row.get("release_tag", "")) < (2, 12, 3):
                    continue
                uid = row["update_id"]
                conseq = row["portfolio_and_gate_consequence"]
                if re.search(r"\b(?:Syncs|Updates)\b", conseq):
                    sync_clause = conseq.split(".")[0]
                    cids = sorted(set(re.findall(r"EALS-\d{3}", sync_clause)))
                    srcs = sorted(set(re.findall(r"(?:PMID:\d+|NCT\d{8}|10\.\d{4,9}/[^\s;,\)\]]+)", row["primary_sources"])))
                    for cid in cids:
                        blob = json.dumps(dm_idx.get(cid, {})) + "\n" + json.dumps(ds_idx.get(cid, {}))
                        matched = [s for s in srcs if s in blob]
                        self.assertTrue(
                            matched,
                            f"{uid} claims to sync {cid} in consequence, but 0/{len(srcs)} primary_sources appear on {cid} card/monograph",
                        )
                txt = row["new_evidence_or_revision"] + " " + conseq
                for m in re.finditer(r"([A-Z][A-Za-z\-]+)(?:\s+et\s+al\.)?\s+(19\d\d|20\d\d)\s*\((?:[^();]{0,35})?PMID:(\d+)", txt):
                    au, yr, pid = m.group(1), m.group(2), m.group(3)
                    lk_yr = str(pmids_lk.get(pid, {}).get("year") or "")
                    if lk_yr:
                        self.assertEqual(yr, lk_yr, f"{uid}: {au} {yr} != locked PubMed year {lk_yr} for PMID:{pid}")

    def test_retrospective_h1_to_h6_hardening_gates(self) -> None:
        """Unit + integration gates for retrospective code hardenings H1-H6."""
        import json
        import check_work_outputs as cwo
        import phase4_gates as p4g
        from carbon_als.gtf_splice_index import SpliceJunctionSummary, validate_exon_span_coverage
        from carbon_als.loaders import check_cross_study_housekeeping_offset

        # H1: Real JS formatHurdle() via Node VM catches repeated-digit scars ('Non-TDP-4343') & 3/4-letter unmapped acronyms
        buggy_hurdle_html = (
            "const HURDLE_TOK = {FTO:'FTO', UCL:'UCL', ASO:'ASO'};\n"
            "function formatHurdle(code){\n"
            "  const pre = String(code).replace(/NON_TDP/g, 'non-TDP-43');\n"
            "  const out = pre.split('_').map(w => HURDLE_TOK[w] || (/^non-/.test(w) ? w : w.toLowerCase())).join(' ');\n"
            "  return out ? out[0].toUpperCase() + out.slice(1) : code;\n"
            "}\n"
        )
        fixed_hurdle_html = buggy_hurdle_html.replace(
            ".replace(/NON_TDP/g, 'non-TDP-43')",
            ".replace(/NON_TDP(?:43)?(?=_|$)/g, 'non-TDP-43')",
        )
        row_tdp43 = [{"accession_id": "EALS-060", "unsolved_hurdles_structured": "NON_TDP43_ASO_FTO_CHECK"}]
        if HAS_NODE:
            errs_bug = p4g.check_hurdle_token_coverage(buggy_hurdle_html, row_tdp43, "syn_bug")
            self.assertTrue(any("Non-TDP-4343" in e for e in errs_bug), f"Expected Node VM H1 catch, got {errs_bug}")
        self.assertEqual(p4g.check_hurdle_token_coverage(fixed_hurdle_html, row_tdp43, "syn_ok"), [])
        errs_acr = p4g.check_hurdle_token_coverage(
            fixed_hurdle_html,
            [{"accession_id": "EALS-061", "unsolved_hurdles_structured": "FDA_FTLD_CHECK"}],
            "syn_acr",
        )
        self.assertTrue(any("'FDA'" in e for e in errs_acr), f"Expected 3-letter acronym catch, got {errs_acr}")
        self.assertTrue(any("'FTLD'" in e for e in errs_acr), f"Expected 4-letter consonant acronym catch, got {errs_acr}")

        # H2: Citation-lock banned PMID, superseded-preprint orphan, >1yr author-year drift & same-release year inconsistency
        with tempfile.TemporaryDirectory() as tmp_d:
            td = Path(tmp_d)
            lk_fp = td / "lock.json"
            lk_fp.write_text(
                json.dumps({
                    "banned_mismatched_ids": ["99999999"],
                    "dois": {},
                    "pmids": {
                        "99999999": {"title": "Banned entry title with enough length for check", "journal": "Cell", "year": "2024"},
                        "41497595": {"title": "TDP-43 loss induces widespread cryptic splicing and neuronal protein collapse in ALS", "journal": "bioRxiv", "year": "2025"},
                        "40157355": {"title": "TDP-43 loss induces widespread cryptic splicing and neuronal protein collapse in ALS", "journal": "Neuron", "year": "2025", "first_author": "Scialo C"},
                        "41286450": {"title": "Large-scale drug screening in iPSC-derived motor neurons from sporadic ALS patients", "journal": "Nat Neurosci", "year": "2026", "first_author": "Bye CR"},
                        "31031012": {"title": "Mutations in ACTL6B cause neurodevelopmental deficits and epilepsy", "journal": "Am J Hum Genet", "year": "2019", "first_author": "Bell S"},
                        "41581503": {"title": "Erratum: PIKFYVE inhibition mitigates disease in models of diverse forms of ALS", "journal": "Cell", "year": "2026", "first_author": "Hung ST"},
                    },
                }),
                encoding="utf-8",
            )
            self.assertTrue(any("CITATION_LOCK_BANNED_PMID_PRESENT" in e for e in p4g.check_citation_lock_doi_hygiene(lk_fp)))
            upd_fp = td / "living_evidence_updates.csv"
            upd_fp.write_text(
                "update_id,release_tag,new_evidence_or_revision,primary_sources\n"
                "UPD-1,v2.14.0,\"Bye 2025 (PMID:41286450) and Bell 2023 (PMID:31031012) plus errata on Hung 2023 [PMID:41581503 on PMID:36754049]\",PMID:40157355;PMID:41286450;PMID:31031012;PMID:41581503\n"
                "UPD-2,v2.14.0,\"Bye 2026 (PMID:41286450) follow-up\",PMID:41286450\n",
                encoding="utf-8",
            )
            h2_errs = p4g.check_citation_lock_pmid_and_year_hygiene(lk_fp, [upd_fp], grandfathered_preprints=frozenset())
            self.assertTrue(any("CITATION_LOCK_SUPERSEDED_PREPRINT_ORPHAN" in e and "41497595" in e for e in h2_errs), h2_errs)
            self.assertTrue(any("CITATION_AUTHOR_YEAR_DRIFT" in e and "Bell 2023" in e for e in h2_errs), h2_errs)
            self.assertTrue(any("CITATION_SAME_RELEASE_YEAR_INCONSISTENCY" in e and "41286450" in e for e in h2_errs), h2_errs)
            self.assertFalse(any("Hung 2023" in e for e in h2_errs), f"Erratum cross-ref false positive: {h2_errs}")
            self.assertEqual([r["pmid"] for r in p4g.list_preprint_lock_entries(lk_fp)], ["41497595"])

        # H3: Universal --dir exploratory campaign check catches all universal defect classes & passes clean campaign
        with tempfile.TemporaryDirectory() as tmp_d:
            td = Path(tmp_d)
            bad_dir = td / "bad_camp"
            (bad_dir / "outputs").mkdir(parents=True)
            (bad_dir / "cache").mkdir(parents=True)
            (bad_dir / "01_bad.py").write_text(
                "URL = 'ftp://files.rcsb.org/pub/pdb/foo.cif'\n"
                "def f(root):\n"
                "    _ = root.findall('.//ArticleIdList/ArticleId')\n"
                "    return {'published_benchmark_passed': True}\n",
                encoding="utf-8",
            )
            (bad_dir / "outputs" / "out.json").write_bytes(
                b'{"_meta":{"controls_passed":true},"note":"undetected in 0/6 cohorts","contradictions_and_exclusions":{}}\r\n'
            )
            (bad_dir / "cache" / "c.json").write_text('{"seq":"ACGTACGTACGTACGTAC"}', encoding="utf-8")
            rep_bad = cwo.audit_exploratory_dir(td, bad_dir)
            self.assertFalse(rep_bad["passed"])
            joined_bad = "\n".join(rep_bad["errors"])
            for tok in (
                "FTP_URL_IN_SCRIPT",
                "UNSCOPED_PUBMED_ARTICLEID_XPATH",
                "HARDCODED_BENCHMARK_PASS_TRUE",
                "CRLF_LINE_ENDINGS",
                "DOUBLE_NEGATIVE_DETECTION_PHRASE",
                "EMPTY_CONTRADICTIONS_BLOCK",
                "BIOSECURITY_HIT_CACHE",
            ):
                self.assertIn(tok, joined_bad, f"H3 missed {tok} in {rep_bad['errors']}")

            ok_dir = td / "ok_camp"
            (ok_dir / "outputs").mkdir(parents=True)
            (ok_dir / "01_ok.py").write_text(
                "def f(art, ok):\n"
                "    _ = art.findall('./PubmedData/ArticleIdList/ArticleId')\n"
                "    return {'published_benchmark_passed': bool(ok)}\n",
                encoding="utf-8",
            )
            (ok_dir / "outputs" / "out.json").write_bytes(
                b'{"_meta":{"controls_passed":true},"note":"detected in 0/6 cohorts","contradictions_and_exclusions":{"nulls":["x"]}}\n'
            )
            rep_ok = cwo.audit_exploratory_dir(td, ok_dir)
            self.assertTrue(rep_ok["passed"], f"Clean H3 campaign failed: {rep_ok['errors']}")

        # H4: Dynamic bare-PDB auto-linker & renderer hygiene gate
        p4_scripts = ROOT / "work" / "phase4_final_synthesis" / "scripts"
        if str(p4_scripts) not in sys.path:
            sys.path.insert(0, str(p4_scripts))
        from _dossier_js_svg_core import build_dossier_js_svg_core, extract_pdb_ids_from_objects

        disc = extract_pdb_ids_from_objects({"txt": "Cryo-EM PDB 9Z9Z and PDB:7D8Z alongside PDB 9UXC"})
        self.assertEqual(disc, ("7D8Z", "9UXC", "9Z9Z"))
        dyn_js = build_dossier_js_svg_core(disc)
        self.assertEqual(p4g.check_compiled_bare_pdb_coverage(dyn_js, ["9Z9Z", "7D8Z", "9UXC", "8VJB"], "dyn_js"), [])
        self.assertTrue(p4g.check_compiled_bare_pdb_coverage(build_dossier_js_svg_core(), ["9Z9Z"], "base_js"))
        self.assertEqual(p4g.check_renderer_dynamic_pdb_and_contrast_hygiene(ROOT), [])

        # H5: Shared trial-blob stripper preserves editorial prose while stripping structured registry metadata
        syn_html = (
            'const DATA_UPDATES = [{"body":"Clean editorial text"}];\n'
            'const DATA_TRIALS = [{"nct":"NCT04903509","sponsor":"Boehringer Ingelheim"}];\n'
            'const DATA_INTL_TRIALS = [{"id":"EUCT-1","sponsor":"Boehringer Ingelheim"}];\n'
        )
        stripped = p4g.strip_structured_trial_blobs(syn_html)
        self.assertNotIn("Boehringer Ingelheim", stripped)
        self.assertIn("Clean editorial text", stripped)
        self.assertIn("Boehringer Ingelheim", p4g.strip_structured_trial_blobs(syn_html.replace("Clean editorial", "Boehringer Ingelheim")))

        # H6: Exon-span coverage guard, SpliceJunctionSummary polarity guard & cross-study housekeeping offset guard
        insr_exons_10_to_12 = [(7152726, 7152931), (7150497, 7150532), (7142816, 7143090)]
        with self.assertRaisesRegex(ValueError, "EXON_SPAN_TRUNCATED"):
            validate_exon_span_coverage("INSR", 2, 7149000, 7154000, insr_exons_10_to_12, "-")
        cov_ok = validate_exon_span_coverage("INSR", 2, 7142000, 7154000, insr_exons_10_to_12, "-")
        self.assertTrue(cov_ok["covered"])
        self.assertEqual(cov_ok["required_start_1b"], 7142816)

        sj = SpliceJunctionSummary.from_counts("INSR_EX11", inclusion_reads=0, skipping_reads=123, min_den=10)
        self.assertEqual(sj.total_reads, 123)
        self.assertAlmostEqual(sj.psi_inclusion or 0.0, 0.0)
        self.assertAlmostEqual(sj.psi_skipping or 0.0, 1.0)
        self.assertEqual(
            sj.format_unambiguous_counts("INSR-B", "INSR-A"),
            "0/123 INSR-B inclusion reads (123/123 INSR-A skipping reads; 100.0% INSR-A)",
        )

        study_a = {"STMN2": [7.0, 7.1], "ACTB": [10.0, 10.2], "GAPDH": [11.0, 11.1]}
        study_b_offset = {"STMN2": [8.4, 8.5], "ACTB": [11.3, 11.5], "GAPDH": [12.2, 12.4]}
        study_b_clean = {"STMN2": [7.1, 7.2], "ACTB": [10.1, 10.0], "GAPDH": [10.9, 11.1]}
        with self.assertRaisesRegex(AssertionError, "CROSS_STUDY_BATCH_OFFSET_BLOCKED"):
            check_cross_study_housekeeping_offset(study_a, study_b_offset, context="GSE93939_vs_GSE115130")
        ok_batch = check_cross_study_housekeeping_offset(study_a, study_b_clean, context="aligned_cohorts")
        self.assertFalse(ok_batch["batch_offset_detected"])

    def test_retrospective_w4_phase3_eol_sha_gates(self) -> None:
        """Unit gate for W4 EOL-normalized Phase 3A/3B SHA-12 concordance checks."""
        import phase3_gates as p3g

        with tempfile.TemporaryDirectory() as tmp_d:
            td = Path(tmp_d)
            f_lf = td / "a_lf.csv"
            f_crlf = td / "a_crlf.csv"
            f_mut = td / "a_mut.csv"
            f_lf.write_bytes(b"col1,col2\nval1,val2\n")
            f_crlf.write_bytes(b"col1,col2\r\nval1,val2\r\n")
            f_mut.write_bytes(b"col1,col2\nval1,val3\n")
            self.assertIn(p3g._sha12(f_lf), p3g._sha12_variants(f_crlf))
            self.assertIn(p3g._sha12(f_crlf), p3g._sha12_variants(f_lf))
            self.assertNotIn(p3g._sha12(f_mut), p3g._sha12_variants(f_lf))

    def test_whitespace_hybrid1_sort_and_orthogonal_filter_gates(self) -> None:
        """Verify 4-band clinical/patent whitespace partition, Hybrid-1 sort invariants, AST no-ID guard, and HTML controls."""
        import csv
        import json
        import re
        from collections import Counter

        import _phase4_helpers as p4h
        import phase4_gates as p4g

        # 1. AST anti-override check covers whitespace_novelty_sort_key too (live + synthetic negative)
        helpers_fp = ROOT / "work" / "phase4_final_synthesis" / "scripts" / "_phase4_helpers.py"
        self.assertEqual(p4g.check_deterministic_sort_no_id_overrides(helpers_fp), [])
        with tempfile.TemporaryDirectory() as td:
            bad_ws = Path(td) / "bad_ws.py"
            bad_ws.write_text('def whitespace_novelty_sort_key(row):\n    return (0 if row["portfolio_id"] == "C015" else 1,)\n', encoding="utf-8")
            ws_ast_errs = p4g.check_deterministic_sort_no_id_overrides(bad_ws)
            self.assertTrue(any("whitespace_novelty_sort_key" in e and "C015" in e for e in ws_ast_errs), ws_ast_errs)

        # 2. Live 61-candidate partition + Hybrid-1 ordering + trial-ledger consistency + HTML parity
        port_rows = load_csv("phase4_unified_portfolio.csv")
        trials_rows = load_csv("clinical_trials_ledger.csv")
        html_path, html_txt = cached_explorer_html()
        self.assertEqual(p4g.check_whitespace_tier_consistency(port_rows, trials_rows, html_txt, p4h, lbl=html_path.name), [])

        ws_counts = Counter(p4h.resolve_whitespace_tier(r) for r in port_rows)
        self.assertEqual(sum(ws_counts.values()), len(port_rows))
        self.assertGreaterEqual(ws_counts["OPEN_WHITESPACE"], 14)
        self.assertGreaterEqual(ws_counts["PRECLINICAL_IP_OR_NON_ALS_PRECEDENT"], 10)
        self.assertGreaterEqual(ws_counts["NEW_MODALITY_ON_CLINICAL_TARGET"], 4)
        self.assertGreaterEqual(ws_counts["ACTIVE_CLINICAL_OR_REPURPOSED"], 10)
        self.assertEqual(ws_counts["NON_THERAPEUTIC_OR_EXCLUDED"], sum(1 for r in port_rows if p4h.TIER_ORDER[r["scientific_actionability_tier"]] >= 5))

        # Key scientific invariants: EALS-059 (KER-0193 FXS Ph1) is Band 2, not Open Whitespace; EALS-030/006/018/019 are Band 3
        ws_by_acc = {r["accession_id"]: p4h.resolve_whitespace_tier(r) for r in port_rows}
        self.assertEqual(ws_by_acc["EALS-059"], "PRECLINICAL_IP_OR_NON_ALS_PRECEDENT")
        for acc_b1 in ("EALS-015", "EALS-057", "EALS-023", "EALS-056", "EALS-058", "EALS-016", "EALS-054"):
            self.assertEqual(ws_by_acc[acc_b1], "OPEN_WHITESPACE", acc_b1)
        for acc_b3 in ("EALS-030", "EALS-006", "EALS-018", "EALS-019"):
            self.assertEqual(ws_by_acc[acc_b3], "NEW_MODALITY_ON_CLINICAL_TARGET", acc_b3)

        ws_sorted = sorted([{**r, "whitespace_tier": ws_by_acc[r["accession_id"]]} for r in port_rows], key=p4h.whitespace_novelty_sort_key)
        ws_order_ids = [r["accession_id"] for r in ws_sorted]
        # Top 5 in Hybrid-1 are the 5 EV=1 Mendelian/GWAS Open Whitespace targets
        self.assertEqual(set(ws_order_ids[:5]), {"EALS-015", "EALS-057", "EALS-023", "EALS-056", "EALS-058"})
        # Active Tier 2-3 strictly precede Tier 4 Parked Watchlist (even Open Whitespace EALS-016 / EALS-054)
        self.assertLess(ws_order_ids.index("EALS-001"), ws_order_ids.index("EALS-016"))
        self.assertLess(ws_order_ids.index("EALS-033"), ws_order_ids.index("EALS-054"))
        # Within New Modality Active, EALS-030 (EV=1) precedes EALS-006 (EV=3) precedes EALS-018 (EV=5)
        self.assertLess(ws_order_ids.index("EALS-030"), ws_order_ids.index("EALS-006"))
        self.assertLess(ws_order_ids.index("EALS-006"), ws_order_ids.index("EALS-018"))

        # 3. Synthetic negative checks: active single-target ALS trial misclassified as OPEN_WHITESPACE must fail!
        fake_trials = [{"nct_id": "NCT99999999", "trial_role": "ACTIVE_PORTFOLIO_READOUT", "indication_scope": "ALS_CLINICAL", "affected_eals_ids": "EALS-015"}]
        neg_errs = p4g.check_whitespace_tier_consistency(port_rows, fake_trials, "", p4h, lbl="syn_neg")
        self.assertTrue(any("WHITESPACE_ACTIVE_TRIAL_CONTRADICTION[EALS-015]" in e for e in neg_errs), neg_errs)

        # 4. H9 Node V8 interactive Tab-1 filter/sort/reset/history runtime gate (live Explorer + synthetic broken-filter negative)
        if HAS_NODE and html_path.is_file():
            self.assertEqual(p4g.check_explorer_js_update_citation_conservation(html_path), [])
            with tempfile.TemporaryDirectory() as td_v8:
                broken_html = Path(td_v8) / "broken_ws.html"
                broken_html.write_text(
                    '<script>/*noop*/</script><script>'
                    'const DATA_PORT=[{"id":"EALS-015","rk":6,"brk":6,"wrk":1,"ws":"OPEN_WHITESPACE"},{"id":"EALS-001","rk":1,"brk":1,"wrk":2,"ws":"ACTIVE_CLINICAL_OR_REPURPOSED"}];'
                    'const DATA_SUM={}; const DATA_UPDATES=[]; const DATA_RELEASE_META=[]; const DATA_MONOGRAPHS={};'
                    'function renderPortfolio(){'
                    '  document.getElementById("p-tbody").innerHTML = DATA_PORT.map(r => `<tr data-select-cand="${r.id}"></tr>`).join("");'
                    '}'
                    '</script>',
                    encoding="utf-8",
                )
                v8_bad = p4g.check_explorer_js_update_citation_conservation(broken_html)
                self.assertTrue(any("JS_PORTFOLIO_DEFAULT_SORT_DRIFT" in e for e in v8_bad), v8_bad)
                self.assertTrue(any("JS_PORTFOLIO_WS_FILTER_DRIFT" in e for e in v8_bad), v8_bad)

if __name__ == "__main__":
    unittest.main()
