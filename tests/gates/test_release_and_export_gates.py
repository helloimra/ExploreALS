"""Gate tests for phase4_gates, provenance_gates, release_guards, audit_public_sanitization, and governance invariants."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests._bootstrap import HAS_NODE, ROOT, ensure_paths, has_ds, load_csv, skip_unless_tag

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

    def test_v291_citation_lock_hygiene_and_update_primary_sources_parity(self) -> None:
        from scripts.verify_carbon_als import validate_citations_lock_hygiene, verify_option_c_atomic_update

        # 1. Citation lock key-sorting & verified_via metadata guard
        good_lock = {
            "pmids": {
                "10000001": {"title": "A", "first_author": "Alpha", "pubdate": "2024 Jan", "journal": "Nat", "verified_via": "v291"},
                "20000002": {"title": "B", "first_author": "Beta", "pubdate": "2025 Feb", "journal": "Sci", "verified_via": "v291"},
            },
            "dois": {"10.1000/a": {"title": "A"}, "10.1000/b": {"title": "B"}},
        }
        self.assertEqual(validate_citations_lock_hygiene(good_lock), [])
        unsorted_lock = {
            "pmids": {
                "20000002": {"title": "B", "first_author": "Beta", "pubdate": "", "journal": "Sci", "verified_via": "v291"},
                "10000001": {"title": "A"},
            },
            "dois": {"10.1000/b": {"title": "B"}, "10.1000/a": {"title": "A"}},
        }
        u_errs = validate_citations_lock_hygiene(unsorted_lock)
        self.assertTrue(any("CITATIONS_LOCK_UNSORTED_PMIDS" in e for e in u_errs), u_errs)
        self.assertTrue(any("CITATIONS_LOCK_UNSORTED_DOIS" in e for e in u_errs), u_errs)
        self.assertTrue(any("CITATIONS_LOCK_MISSING_PUBDATE" in e for e in u_errs), u_errs)

        # 2. >= v2.9.1 UPD-* inline PMID/NCT vs primary_sources 1-to-1 parity guard
        base_upd = {
            "update_id": "UPD-2026-12-11-99",
            "date_iso": "2026-12-11",
            "release_tag": "v2.9.1",
            "headline": "Test Atomic Update Title",
            "decision_impact": "Retains candidate with zero tier shifts.",
            "prior_state_or_assumption": "Prior baseline state.",
            "new_evidence_or_revision": "(1) Verified PMID:43106601 and NCT07369076.",
            "portfolio_and_gate_consequence": "No rank shifts.",
            "primary_sources": "PMID:43106601;NCT07369076",
        }
        self.assertEqual(verify_option_c_atomic_update(base_upd), [])
        bad_orphan = {**base_upd, "primary_sources": "PMID:43106601;NCT07369076;NCT05492201"}
        o_errs = verify_option_c_atomic_update(bad_orphan)
        self.assertTrue(any("absent from inline prose" in e for e in o_errs), o_errs)
        bad_missing = {**base_upd, "primary_sources": "PMID:43106601"}
        m_errs = verify_option_c_atomic_update(bad_missing)
        self.assertTrue(any("absent from primary_sources" in e for e in m_errs), m_errs)
        # Pre-v2.9.1 historical updates stay exempt
        legacy_exempt = {**bad_orphan, "release_tag": "v2.9.0"}
        self.assertEqual(verify_option_c_atomic_update(legacy_exempt), [])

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

    def test_v2101_external_audit_invariants(self) -> None:
        import csv
        import json
        import re

        # 1. MIROCALS contrasts must link cleanly to OVL_MIROCALS_N220 and >=100 total / >=83 primary SE/CI rows populated + EV-B3-020 normalized
        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            smc = list(csv.DictReader(fh))
        by_eid = {r["evidence_id"]: r for r in smc}
        for eid in ("EV-B6-046", "EV-B6-047"):
            self.assertEqual(by_eid[eid]["overlap_group_id"], "OVL_MIROCALS_N220", f"{eid} must link to OVL_MIROCALS_N220")
        self.assertIn("1.73", by_eid["EV-B1-002"]["se_or_ci95"])
        self.assertTrue(
            by_eid["EV-B1-002"]["anchor_relpath"].endswith("Brown2022_41586_2022_4436_MOESM6_ESM.xls"),
            f"EV-B1-002 must anchor to Brown MOESM6, got {by_eid['EV-B1-002']['anchor_relpath']}",
        )
        self.assertTrue(
            by_eid["EV-B3-020"]["se_or_ci95"].startswith("SE=4.71 (active) / 6.89 (placebo); 95% CI [-19.5, +13.5]"),
            f"EV-B3-020 se_or_ci95 must be normalized, got {by_eid['EV-B3-020']['se_or_ci95']}",
        )
        self.assertGreaterEqual(sum(bool(r["se_or_ci95"].strip()) for r in smc), 100)
        self.assertGreaterEqual(
            sum(r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE" and bool(r["se_or_ci95"].strip()) for r in smc),
            83,
        )

        # 2. Public 53-row calibration benchmark & metadata exported with multi-gene aggregation + 2/4 Core note
        cal_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "phase3_calibration_53_benchmark.csv"
        cal_meta_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "phase3_calibration_53_benchmark_metadata.json"
        self.assertTrue(cal_fp.is_file(), f"Missing public calibration benchmark at {cal_fp}")
        self.assertTrue(cal_meta_fp.is_file(), f"Missing calibration metadata at {cal_meta_fp}")
        with cal_fp.open(encoding="utf-8-sig") as fh:
            cal_rows = list(csv.DictReader(fh))
        cal_meta = json.loads(cal_meta_fp.read_text(encoding="utf-8"))
        self.assertEqual(len(cal_rows), 53)
        self.assertEqual(sum(r["v14_decision"] == "DROP" for r in cal_rows), 16)
        self.assertEqual(sum(r["v14_decision"] == "DROP" and r["qualifies_gate"] == "True" for r in cal_rows), 0)
        self.assertEqual(cal_meta["n_core_passing_novel_gate"], 2)
        self.assertIn("candidate_multigene_aggregation", cal_meta)
        self.assertIn("EALS-017", cal_meta["candidate_multigene_aggregation"])

        # 3. Stage C provenance & epistemic guardrails in RUN-P4-023 + backfill JSON
        r23 = json.loads((ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_023_v2101_external_audit_verification.json").read_text(encoding="utf-8"))
        self.assertIn("C9orf72_vs_HC_interaction_plus_ALB", r23["trautwig_2025_nptx2_c1q_alb_specificity"]["hc3_finite_df_models"])
        self.assertTrue(all(str(c.get("doi", "")).strip() for c in r23["citations_verified"]), "All RUN-P4-023 citations must carry non-empty DOI")
        bf = json.loads((ROOT / "work" / "phase4_final_synthesis" / "outputs" / "v2101_verified_se_ci_backfill.json").read_text(encoding="utf-8"))
        self.assertEqual(bf["n_backfilled"], 78)
        self.assertEqual(bf["n_total_populated_after_backfill"], 100)
        self.assertEqual(bf["n_primary_frequentist_populated_after"], 83)
        self.assertFalse(any("legacy batch summary" in v or "not recorded in this summary table" in v for v in bf["uncertainty_reason_when_blank"].values()))
        self.assertEqual(sum("8-DIA ANOVA" in v for v in bf["uncertainty_reason_when_blank"].values()), 13)
        for eid, rec in bf["backfill_by_evidence_id"].items():
            est = rec.get("verified_point_estimate")
            m_ci = re.search(r"95%\s*CI\s*\[\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\s*\]", rec["se_or_ci95"])
            if est is not None and m_ci:
                lo_v, hi_v = float(m_ci.group(1)), float(m_ci.group(2))
                self.assertLessEqual(lo_v, float(est) + 0.002, f"{eid} point estimate below CI lower bound")
                self.assertLessEqual(float(est), hi_v + 0.002, f"{eid} point estimate above CI upper bound")

        # 4. EALS-001/002/006 monograph factual fixes & balanced L1CAM caveat verified in compiled HTML
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        dm = json.loads(re.search(r"^const DATA_MONOGRAPHS = (.*);$", html, re.M).group(1))
        m1 = json.dumps(dm["EALS-001"])
        m2 = json.dumps(dm["EALS-002"])
        m6 = json.dumps(dm["EALS-006"])
        self.assertNotIn("in NYGC cords", m1)
        self.assertNotIn("glutamatergic neuromuscular", m1)
        self.assertNotIn("0.052 on one pooled MN electrophysiology", m1)
        self.assertNotIn("protein deficit threshold", m1)
        self.assertNotIn("active-site count", m1)
        self.assertNotIn("most soluble L1CAM", m1)
        self.assertIn("VGlut1", m1)
        self.assertIn("40707625", m1)
        self.assertIn("0.373", m1)
        for blob in (m1, m2, m6):
            self.assertIn("34092791", blob)
            self.assertIn("38868956", blob)
            self.assertIn("40210837", blob)
            self.assertIn("in blood", blob)
            self.assertNotIn("absent target engagement", blob)
        self.assertNotIn("-1.003", html)
        self.assertIn("-1.002", html)
        # Whole-HTML blast-radius assertions (covers DATA_SUM + DATA_PORT + DATA_MONOGRAPHS + DATA_RUNS)
        self.assertNotIn("protein deficit threshold", html)
        self.assertNotIn("~35.8% splicing", html)
        self.assertNotIn("Fig. 4c-e p=0.052", html)
        self.assertNotIn("Brown MOESM6", html)

    def test_v2102_dargan_offportfolio_invariants(self) -> None:
        import csv
        import hashlib
        import json
        import re

        # 1. RUN-P4-024 JSON controls, benchmark, NEALS 14-patient ICC, and 9 verified DOIs
        r24_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_024_v2102_dargan_compartment_and_offportfolio_eval.json"
        self.assertTrue(r24_fp.is_file(), f"Missing RUN-P4-024 JSON at {r24_fp}")
        r24 = json.loads(r24_fp.read_text(encoding="utf-8"))
        self.assertTrue(r24["controls_passed"])
        self.assertTrue(r24["published_benchmark_passed"])
        self.assertEqual(r24["dargan_gse299341_compartment_audit"]["n_libraries_retained"], 19)
        self.assertEqual(r24["dargan_gse299341_compartment_audit"]["dropped_low_depth_libs"], {"TDP43.20": 541})
        self.assertAlmostEqual(
            r24["dargan_gse299341_compartment_audit"]["derived_ratio_interactions"]["NADSYN1_minus_CYFIP2"]["interaction_delta"],
            -0.8614,
            places=3,
        )
        neals = r24["offportfolio_negative_checks"]["neals_pxd035026_longitudinal_icc"]
        self.assertEqual(neals["LDHA_minus_LDHB"]["n_patients"], 14)
        self.assertEqual(neals["LDHA_minus_LDHB"]["n_visits"], 54)
        self.assertLess(neals["LDHA_minus_LDHB"]["icc"], 0.05)
        self.assertGreater(neals["CHI3L1"]["icc"], 0.85)
        self.assertEqual(len(r24["citations_verified"]), 9)
        self.assertTrue(all(str(c.get("doi", "")).strip() and not c.get("retracted") for c in r24["citations_verified"]))

        # 2. Refreshed RUN-P4-006 LF-only + hardened 5v5/4v5 Dargan + EV-LIV-004/005/006 SHA-256 parity
        r06_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_006_living_nadsyn1_cyfip2_eval.json"
        r06_bytes = r06_fp.read_bytes()
        self.assertNotIn(b"\r\n", r06_bytes)
        r06_sha = hashlib.sha256(r06_bytes).hexdigest()
        r06 = json.loads(r06_bytes.decode("utf-8"))
        pc = r06["pack_c_multi_cohort_replication_and_crosslinks"]
        self.assertEqual(pc["dargan_keuss2025_neurite"]["NADSYN1"]["n_ctrl"], 5)
        self.assertEqual(pc["dargan_keuss2025_soma"]["NADSYN1"]["n_case"], 4)
        self.assertAlmostEqual(pc["dargan_keuss2025_soma"]["NADSYN1"]["diff"], 0.4974, places=3)
        self.assertAlmostEqual(pc["dargan_keuss2025_neurite"]["NADSYN1"]["diff"], -0.2364, places=3)
        self.assertAlmostEqual(pc["dargan_keuss2025_soma"]["CYFIP2"]["diff"], -0.7872, places=3)
        self.assertAlmostEqual(pc["dargan_keuss2025_neurite"]["CYFIP2"]["diff"], -0.6846, places=3)

        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            smc = list(csv.DictReader(fh))
        by_eid = {r["evidence_id"]: r for r in smc}
        for eid in ("EV-LIV-004", "EV-LIV-005", "EV-LIV-006"):
            self.assertEqual(by_eid[eid]["sha64"], r06_sha, f"{eid} sha64 out of sync with refreshed RUN-P4-006")

        # 3. RUN-P4-024 and UPD-2026-12-12-09 registered cleanly with global monotonic chronology & tk word cap
        import _living_updates_display as lud
        import _public_taxonomy as pt

        self.assertEqual(
            pt.deaudit_prose("Audited 3 negative leads; audited SQSTM1."),
            "Evaluated 3 negative leads; evaluated SQSTM1.",
        )
        for uid, rec in lud.UPDATES_DISPLAY.items():
            wc = len(str(rec.get("tk", "")).split())
            self.assertLessEqual(wc, 65, f"UPDATES_DISPLAY[{uid}]['tk'] exceeds 65w historical ceiling ({wc}w)")
            if uid >= "UPD-2026-12-12-09":
                self.assertLessEqual(wc, 50, f"UPDATES_DISPLAY[{uid}]['tk'] exceeds 50w net-new ceiling ({wc}w)")

        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        for doi_k, exp_pmid in (
            ("10.1038/s41586-022-04436-3", "35197628"),
            ("10.1002/acn3.51890", "37646115"),
            ("10.1093/nar/gkaf709", "40737092"),
        ):
            self.assertEqual(lk["dois"][doi_k].get("pmid"), exp_pmid, f"lock['dois'][{doi_k!r}] missing backfilled pmid")

        spill_r24 = r24["offportfolio_negative_checks"]["spillman_2026_c9ftd_moesm1"]
        self.assertEqual(spill_r24["LDHA"]["accession"], "P00338")
        self.assertEqual(
            r24["offportfolio_negative_checks"]["gnomad_v41_missing_genes"].get("ELK1"),
            "chrX_absent_in_autosomal_staged_gnomad_v41_table",
        )

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar = list(csv.DictReader(fh))
        ar_by_id = {r["analysis_run_id"]: r for r in ar}
        self.assertIn("RUN-P4-024", ar_by_id)
        max_upstream_ts = max(
            r["run_timestamp_utc"] for r in ar if r["analysis_run_id"] not in ("RUN-P4-001", "RUN-P4-002")
        )
        self.assertLess(max_upstream_ts, ar_by_id["RUN-P4-001"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-001"]["run_timestamp_utc"], ar_by_id["RUN-P4-002"]["run_timestamp_utc"])
        self.assertLessEqual(ar_by_id["RUN-P4-023"]["run_timestamp_utc"], ar_by_id["RUN-P4-024"]["run_timestamp_utc"])
        self.assertNotIn("verified 3 negative", ar_by_id["RUN-P4-024"]["summary"].lower())
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu = list(csv.DictReader(fh))
        lu_by_id = {r["update_id"]: r for r in lu}
        self.assertIn("UPD-2026-12-12-09", lu_by_id)
        self.assertEqual(lu_by_id["UPD-2026-12-12-09"]["release_tag"], "v2.10.2")

        # 4. Active compiled HTML surfaces, monographs, + Chat KB carry zero stale Dargan strings & zero deaudit inversion
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertNotIn("verified three external off-portfolio", html.lower())
        self.assertNotIn("verified 3 negative off-portfolio", html.lower())
        self.assertNotIn("0.000981", html)
        self.assertNotIn("-1.330 to -0.393", html)
        self.assertNotIn("[-1.330, -0.393]", html)
        for var_name in ("DATA_PORT", "DATA_SUM", "DATA_EV", "DATA_MONOGRAPHS", "DATA_CONTRASTS"):
            m = re.search(rf"^const {var_name} = (.*);$", html, re.M)
            self.assertIsNotNone(m, f"Missing {var_name} in Explorer HTML")
            blob = m.group(1)
            for stale in ("-0.3841", "-0.384, p=0.004", "-0.7840, Welch", "Dargan neurite loss (-0.784", "Dargan neurite RNA"):
                self.assertNotIn(stale, blob, f"Stale pre-hardening Dargan string {stale!r} lingered in {var_name}")
        mono_dir = html_path.parent / "monographs"
        if mono_dir.is_dir():
            for mp in sorted(mono_dir.glob("*.html")):
                self.assertNotIn("Dargan neurite RNA", mp.read_text(encoding="utf-8"), f"Stale Dargan phrase in {mp.name}")

    def test_v2103_motor_unit_resilience_invariants(self) -> None:
        import csv
        import json

        r25_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_025_v2103_motor_unit_resilience_eval.json"
        self.assertTrue(r25_fp.is_file(), f"Missing RUN-P4-025 JSON at {r25_fp}")
        r25_bytes = r25_fp.read_bytes()
        self.assertNotIn(b"\r\n", r25_bytes)
        r25 = json.loads(r25_bytes.decode("utf-8"))
        self.assertTrue(r25["controls_passed"])
        self.assertTrue(r25["published_benchmark_passed"])
        ext = r25["gse249484_and_elife92644_verification"]
        self.assertEqual(ext["gse249484_primary_count"], 12)
        self.assertEqual(ext["gse249484_excluded_separate_experiment_count"], 4)
        qpcr = ext["elife_92644_fig7_qpcr_discrepancy"]
        self.assertEqual(qpcr["matching_numeric_values"], 288)
        self.assertEqual(qpcr["matching_text_values"], 288)
        self.assertEqual(qpcr["rows_per_table"], 72)
        self.assertEqual(qpcr["batch_labels_per_table"], 24)
        self.assertTrue(qpcr["synthetic_1cell_perturbation_check"]["passed"])
        hum = r25["human_als_genetics_omics_and_trial_crosscheck"]
        self.assertEqual(hum["human_musk_clinical_trial_anchor"]["nct_id"], "NCT06441682")
        self.assertEqual(hum["human_musk_clinical_trial_anchor"]["overall_status"], "TERMINATED")
        self.assertEqual(hum["human_musk_clinical_trial_anchor"]["enrollment_type"], "ACTUAL")
        self.assertTrue(str(hum["human_musk_clinical_trial_anchor"]["why_stopped"]).strip())
        self.assertIn("comp_adj_hc3_beta", hum["nygc_3region_bulk_deseq2"]["CXCL12"]["LSC"])
        self.assertEqual(len(r25["citations_verified"]), 17)
        self.assertTrue(all(str(c.get("doi", "")).strip() and not c.get("retracted") for c in r25["citations_verified"]))

        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(len(lk["pmids"]), 1005)
        self.assertGreaterEqual(len(lk["dois"]), 877)
        self.assertGreaterEqual(len(lk["ncts"]), 233)
        dois_low = {k.lower(): v for k, v in lk["dois"].items()}
        for c in r25["citations_verified"]:
            pid = str(c["pmid"])
            doi_s = str(c["doi"]).lower()
            self.assertIn(pid, lk["pmids"], f"Missing PMID:{pid} in verified_citations_lock.json")
            self.assertIn(doi_s, dois_low, f"Missing DOI {doi_s} in lock['dois']")
            self.assertEqual(dois_low[doi_s].get("pmid"), pid, f"Reverse DOI->PMID mismatch for {doi_s}")

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar = list(csv.DictReader(fh))
        ar_by_id = {r["analysis_run_id"]: r for r in ar}
        self.assertIn("RUN-P4-025", ar_by_id)
        self.assertLessEqual(ar_by_id["RUN-P4-024"]["run_timestamp_utc"], ar_by_id["RUN-P4-025"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-025"]["run_timestamp_utc"], ar_by_id["RUN-P4-001"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-001"]["run_timestamp_utc"], ar_by_id["RUN-P4-002"]["run_timestamp_utc"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu = list(csv.DictReader(fh))
        lu_by_id = {r["update_id"]: r for r in lu}
        self.assertIn("UPD-2026-12-13-01", lu_by_id)
        self.assertEqual(lu_by_id["UPD-2026-12-13-01"]["release_tag"], "v2.10.3")

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertIn("UPD-2026-12-13-01", html)
        self.assertIn("NCT06441682", html)
        self.assertIn("288/288", html)
        self.assertIn("eLife and PMC mirrors", html)
        self.assertIn("Chen 2024 preprint", html)
        self.assertIn("compartment-RNA leads such as EALS-054", html)
        self.assertNotIn("neurite RNA leads such as EALS-054", html)
        self.assertIn("<0.60 in gnomAD v4.1", html)
        self.assertNotIn("below 0.35 indicates strong constraint", html)

    def test_v2104_nonsplicing_guise_and_cgas_sar_invariants(self) -> None:
        import csv
        import json

        r26_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_026_v2104_nonsplicing_guise_and_cgas_sar_eval.json"
        self.assertTrue(r26_fp.is_file(), f"Missing RUN-P4-026 JSON at {r26_fp}")
        r26_bytes = r26_fp.read_bytes()
        self.assertNotIn(b"\r\n", r26_bytes)
        r26 = json.loads(r26_bytes.decode("utf-8"))
        self.assertTrue(r26["controls_passed"])
        self.assertTrue(r26["published_benchmark_passed"])
        ns = r26["nonsplicing_tdp43_and_guise_baseline_audit"]
        self.assertEqual(ns["nonsplicing_gene_count"], 66)
        self.assertEqual(ns["splicing_or_ale_gene_count"], 34)
        self.assertEqual(ns["portfolio_overlap_nonsplicing"], {})
        self.assertEqual(ns["synthetic_permutation_null_control"]["n_permutations"], 1000)
        self.assertEqual(ns["e3_panel_detection_ceiling"]["guise_n_missing_union"], 15)
        self.assertEqual(ns["e3_panel_detection_ceiling"]["guise_single_mn_union_detected"], ["CRBN", "HUWE1", "STUB1"])
        self.assertAlmostEqual(ns["proteome_own_nullbg_benchmarks"]["Guise_ALS_MNs_non"]["all_detected_pct_down"], 71.4, places=1)
        self.assertAlmostEqual(ns["proteome_own_nullbg_benchmarks"]["C9_FTLD_Proteomics"]["nonspl_mwu_p_one_sided_less"], 0.0293, places=4)
        cg = r26["human_cgas_assay_stratified_sar_and_ddi_bounds"]
        self.assertEqual(cg["assay_stratified_chembl_sar"]["CHEMBL5174318"]["biochem_ic50_median_nm"], 14.0)
        self.assertEqual(cg["assay_stratified_chembl_sar"]["CHEMBL5174318"]["thp1_cellular_ic50_median_nm"], 1700.0)
        self.assertEqual(cg["assay_stratified_chembl_sar"]["CHEMBL6142403"]["biochem_to_thp1_shift_fold"], 1.88)
        self.assertEqual(cg["clean_ctgov_cgas_sting_audit"]["als_direct_cgas_inhibitor_trials"], 0)
        self.assertEqual(cg["clean_ctgov_cgas_sting_audit"]["als_direct_sting_inhibitor_trials"], 0)
        self.assertIn("NCT00114894", cg["clean_ctgov_cgas_sting_audit"]["excluded_false_positive_ncts"])
        for sc in cg["poppk_1cpt_static_kpuu_model_prior"]["scenarios"].values():
            self.assertLessEqual(sc["occ_24h_time_averaged_median_pct"], sc["occ_24h_naive_f_mean_ref_pct"])
        ddi100 = cg["ich_m12_2024_riluzole_cyp1a2_ddi_model_prior"]["matched_dose_gates"]["100mg_BID"]
        self.assertAlmostEqual(ddi100["aucr_lt_1p25_by_fm_cyp1a2_sensitivity"]["fm_90"]["min_ki_u_aucr_lt_1p25_p95_uM"], 7.23, places=2)
        self.assertEqual(len(r26["citations_verified"]), 17)
        self.assertTrue(all(str(c.get("doi", "")).strip() and not c.get("retracted") for c in r26["citations_verified"]))

        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(len(lk["pmids"]), 1013)
        self.assertGreaterEqual(len(lk["dois"]), 883)
        self.assertGreaterEqual(len(lk["ncts"]), 233)
        self.assertNotIn("NCT03059537", lk["ncts"])
        dois_low = {k.lower(): v for k, v in lk["dois"].items()}
        for c in r26["citations_verified"]:
            pid = str(c["pmid"])
            doi_s = str(c["doi"]).lower()
            self.assertIn(pid, lk["pmids"], f"Missing PMID:{pid} in verified_citations_lock.json")
            self.assertIn(doi_s, dois_low, f"Missing DOI {doi_s} in lock['dois']")
            self.assertEqual(dois_low[doi_s].get("pmid"), pid, f"Reverse DOI->PMID mismatch for {doi_s}")

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar = list(csv.DictReader(fh))
        ar_by_id = {r["analysis_run_id"]: r for r in ar}
        self.assertIn("RUN-P4-026", ar_by_id)
        self.assertEqual(ar_by_id["RUN-P4-026"]["datasets_used"], "DS_CRYPTIC;DS_BRYCE_APA")
        self.assertLessEqual(ar_by_id["RUN-P4-025"]["run_timestamp_utc"], ar_by_id["RUN-P4-026"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-026"]["run_timestamp_utc"], ar_by_id["RUN-P4-001"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-001"]["run_timestamp_utc"], ar_by_id["RUN-P4-002"]["run_timestamp_utc"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu = list(csv.DictReader(fh))
        lu_by_id = {r["update_id"]: r for r in lu}
        self.assertIn("UPD-2026-12-13-02", lu_by_id)
        u02 = lu_by_id["UPD-2026-12-13-02"]
        self.assertEqual(u02["release_tag"], "v2.10.4")
        self.assertIn("15/18", u02["new_evidence_or_revision"])
        self.assertIn("0.0293", u02["new_evidence_or_revision"])
        self.assertNotIn("16/18", u02["new_evidence_or_revision"])
        self.assertNotIn("0.0294", u02["new_evidence_or_revision"])

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertIn("UPD-2026-12-13-02", html)
        self.assertIn("CHEMBL5174318", html)
        self.assertIn("WO2024137752A1", html)
        self.assertIn("15/18", html)
        self.assertNotIn("NCT03059537", html)
        self.assertNotIn("DS010_BROWN", html)
        self.assertNotIn("ChEMBL B-type", html)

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

    def test_v2105_and_v2110_external_audit_and_governance_invariants(self) -> None:
        import csv
        import json

        # 1. RUN-P4-027 (v2.10.5) & RUN-P4-028 (v2.11.0) JSON outputs LF-only + controls/benchmarks passing
        r27_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_027_v2105_external_audit_gnomad_chembl_icerguastat.json"
        r28_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_028_v2110_horizon_2026_and_governance_eval.json"
        for fp in (r27_fp, r28_fp):
            self.assertTrue(fp.is_file(), f"Missing output JSON at {fp}")
            raw = fp.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in {fp.name}")
            obj = json.loads(raw.decode("utf-8"))
            self.assertTrue(obj["controls_passed"], f"controls_passed=False in {fp.name}")
            self.assertTrue(obj["published_benchmark_passed"], f"published_benchmark_passed=False in {fp.name}")

        r27 = json.loads(r27_fp.read_text(encoding="utf-8"))
        self.assertEqual(r27["gnomad_v411_vs_v410_tsv_and_v211_audit"]["n_ot_v4_matching_gnomad_v411"], 14)
        self.assertEqual(r27["gnomad_v411_vs_v410_tsv_and_v211_audit"]["n_ot_v4_matching_gnomad_v211"], 0)
        self.assertEqual(r27["eals004_ceftriaxone_chembl_audit"]["assay_chembl_id"], "CHEMBL5130945")
        self.assertEqual(r27["icerguastat_phase2_brain_2026_audit"]["pmid"], "43152665")

        r28 = json.loads(r28_fp.read_text(encoding="utf-8"))
        self.assertEqual(r28["horizon_2026_partition"]["n_human_or_translational"], 7)
        self.assertEqual(r28["horizon_2026_partition"]["n_mouse_only_context"], 1)
        self.assertEqual(
            [k for k, v in r28["horizon_2026_partition"]["studies"].items() if v.get("species_scope_auto") == "MOUSE_ONLY"],
            ["42420559"],
        )
        self.assertEqual(len(r28["clinical_trials_2026_expansion"]["new_ncts_added"]), 5)

        # 2. Citation lock (2.11.0: >=1,023 PMIDs, >=893 DOIs, >=238 NCTs) & registries chronology
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(len(lk["pmids"]), 1023)
        self.assertGreaterEqual(len(lk["dois"]), 893)
        self.assertGreaterEqual(len(lk["ncts"]), 238)
        for nct in ("NCT05151471", "NCT07688239", "NCT04745299", "NCT05903690", "NCT07987694"):
            self.assertIn(nct, lk["ncts"], f"Missing new v2.11.0 trial {nct} in citation lock")

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar_by_id = {r["analysis_run_id"]: r for r in csv.DictReader(fh)}
        self.assertLessEqual(ar_by_id["RUN-P4-026"]["run_timestamp_utc"], ar_by_id["RUN-P4-027"]["run_timestamp_utc"])
        self.assertLessEqual(ar_by_id["RUN-P4-027"]["run_timestamp_utc"], ar_by_id["RUN-P4-028"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-028"]["run_timestamp_utc"], ar_by_id["RUN-P4-001"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-001"]["run_timestamp_utc"], ar_by_id["RUN-P4-002"]["run_timestamp_utc"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(lu_by_id["UPD-2026-12-13-03"]["release_tag"], "v2.10.5")
        self.assertEqual(lu_by_id["UPD-2026-12-13-04"]["release_tag"], "v2.11.0")
        self.assertEqual(lu_by_id["UPD-2026-12-13-05"]["release_tag"], "v2.11.0")

        # 3. Evidence-first portfolio sort (F-008) & EALS-034 Tier 3 reclassification (F-009)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port = list(csv.DictReader(fh))
        t2_ids = [r["accession_id"] for r in port if r["scientific_actionability_tier"] == "TIER_2_FOCUSED_GATE_FIRST"]
        self.assertEqual(t2_ids, ["EALS-001", "EALS-002", "EALS-006", "EALS-030", "EALS-031"])
        p_by_id = {r["accession_id"]: r for r in port}
        self.assertEqual(p_by_id["EALS-034"]["scientific_actionability_tier"], "TIER_3_EXPLORATORY_DISCOVERY")
        self.assertEqual(p_by_id["EALS-020"]["primary_evidence_basis"], "MEASURED_HUMAN_RCT_SUBGROUP")
        self.assertEqual(p_by_id["EALS-033"]["primary_evidence_basis"], "MEASURED_HUMAN_RCT_SUBGROUP")
        self.assertLess(int(p_by_id["EALS-020"]["unified_rank"]), int(p_by_id["EALS-050"]["unified_rank"]))
        self.assertLess(int(p_by_id["EALS-020"]["unified_rank"]), int(p_by_id["EALS-052"]["unified_rank"]))
        # Stage C cross-surface synchronization invariants (EALS-034 Tier 3 prose, EALS-030 T-lock, EALS-021/056 PMID:43152665, UPD-03 quote fidelity)
        self.assertNotIn("Held in Tier 2", p_by_id["EALS-034"]["key_quantitative_anchor"])
        self.assertNotIn("Retention-Gate Watch", p_by_id["EALS-034"]["discriminating_next_test"])
        self.assertIn("0/57 RCSB PDB", p_by_id["EALS-030"]["key_quantitative_anchor"])
        self.assertIn("PMID:43152665", p_by_id["EALS-021"]["key_quantitative_anchor"])
        self.assertIn("PMID:43152665", p_by_id["EALS-056"]["discriminating_next_test"])
        self.assertIn("previously labeled 'Open Targets v2.1.1'", lu_by_id["UPD-2026-12-13-03"]["new_evidence_or_revision"])
        self.assertNotIn("previously labeled 'gnomAD v4.1.1", lu_by_id["UPD-2026-12-13-03"]["new_evidence_or_revision"])
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_nct = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(tr_by_nct["NCT05508074"]["affected_eals_ids"], "EALS-021;EALS-056")

        # 4. Compiled Explorer HTML, Slim Monographs, & Chat KB hygiene
        import re

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        # Structural/global forbidden strings must be absent from the entire HTML
        for forbidden in (
            "Modeled: modeled",
            "excluded TBK1 (",
            "min-w-[380px]",
            "Bio/PD (",
            "Held in Tier 2",
            "YET held in Tier 2",
            "previously labeled 'gnomAD v4.1.1",
            ">10 uM ChEMBL/HTS potency",
            ">10 uM ChEMBL EAAT2 potency",
            ">10 uM ChEMBL EC50",
            "CHMP7 LOEUF 0.496",
            'id="home-top-leads"',
        ):
            self.assertNotIn(forbidden, html, f"Forbidden stale string {forbidden!r} in Explorer HTML")
        # Active portfolio/summary/monograph cards must have 0 stale Tier-2 ATG4B retention language
        for var_name in ("DATA_PORT", "DATA_SUM", "DATA_MONOGRAPHS"):
            m_var = re.search(rf"^const {var_name} = (.*);$", html, re.M)
            self.assertIsNotNone(m_var, f"Missing {var_name} in Explorer HTML")
            blob = m_var.group(1)
            for forbidden in ("Retention-Gate Watch", "Tier-2 IT-ASO", "Tier 2 to Tier 3 retention trigger"):
                self.assertNotIn(forbidden, blob, f"Forbidden stale string {forbidden!r} in active {var_name}")
        # Historical erratum strings must be 0 across ALL active candidate/monograph/subunit/evidence/run payloads
        for var_name in ("DATA_PORT", "DATA_SUM", "DATA_SUB", "DATA_EV", "DATA_MONOGRAPHS", "DATA_RUNS", "DATA_FORMULAS", "DATA_CONTRASTS"):
            m_var = re.search(rf"^const {var_name} = (.*);$", html, re.M)
            self.assertIsNotNone(m_var, f"Missing {var_name} in Explorer HTML")
            blob = m_var.group(1)
            if var_name == "DATA_RUNS":
                # Permit only RUN-P4-027's explicit historical erratum quotation
                blob = blob.replace("from 'Open Targets v2.1.1' to gnomAD v4.1.1", "from '[ERRATUM_QUOTE]' to gnomAD v4.1.1")
            for forbidden in ("Open Targets v2.1.1", "OT v2.1.1", "transcriptional potency", "Modeled: modeled", "excluded TBK1 ("):
                self.assertNotIn(forbidden, blob, f"Forbidden stale string {forbidden!r} in {var_name}")
        for required in (
            'id="home-contrasts-strip"',
            'id="home-upd-digest"',
            '"naive_short"',
            '"finding_short"',
            '"digest"',
            'id="glossary-tip"',
            'role="dialog"',
            "<kbd>",
            "CHEMBL5130945",
            "43152665",
            "NCT07688239",
            "Portfolio-Wide",
        ):
            self.assertIn(required, html, f"Missing expected v2.10.5/v2.11.0 token {required!r} in Explorer HTML")

        mono_dir = html_path.parent / "monographs"
        if mono_dir.is_dir():
            mono_files = sorted(mono_dir.glob("*.html"))
            self.assertEqual(len(mono_files), 8, "Expected 8 standalone monographs (5 Tier 2 + 3 Tier 3 Deep-Dive)")
            self.assertTrue((mono_dir / "EALS-034.html").is_file(), "EALS-034 standalone monograph must remain live")
            eals034_mono = (mono_dir / "EALS-034.html").read_text(encoding="utf-8")
            for forbidden in ("Retention-Gate Watch", "Held in Tier 2", "Tier-2 IT-ASO", "Tier 2 to Tier 3 retention trigger"):
                self.assertNotIn(forbidden, eals034_mono, f"Forbidden stale string {forbidden!r} in EALS-034.html")
            max_sz = max(p.stat().st_size for p in mono_files)
            self.assertLess(max_sz, 650_000, f"Standalone monograph bloat regression: max {max_sz} bytes >= 650 KB")

        # Anti-mid-sentence-truncation gate on Tab 1 Triage preview cards & hurdles (zero '...' or '…' slicing)
        m_fgs = re.search(r"function firstGateSummary\([\s\S]*?\n\}", html)
        self.assertIsNotNone(m_fgs, "Missing firstGateSummary in Explorer HTML")
        self.assertNotIn("\\u2026", m_fgs.group(0), "firstGateSummary must never chop sentences with ellipsis")
        self.assertNotIn("\u2026", m_fgs.group(0), "firstGateSummary must never chop sentences with ellipsis")
        self.assertNotIn("full.slice(0, 49)", html, "compactHurdleLabel must never chop hurdle pills mid-phrase")
        self.assertNotIn("rawBsum.slice(0, 260)", html, "Trial summary preview must break on full sentences, not mid-word")

        # Packaging version parity: pyproject.toml == uv.lock (carbon-als) == CITATION.cff
        pyp_ver = re.search(r'^version\s*=\s*"([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"), re.M)
        cit_ver = re.search(r'^version:\s*"?([^"\r\n]+)"?', (ROOT / "CITATION.cff").read_text(encoding="utf-8"), re.M)
        uvl_ver = re.search(r'name\s*=\s*"carbon-als"\s*\nversion\s*=\s*"([^"]+)"', (ROOT / "uv.lock").read_text(encoding="utf-8"))
        self.assertIsNotNone(pyp_ver, "Missing version in pyproject.toml")
        self.assertIsNotNone(cit_ver, "Missing version in CITATION.cff")
        self.assertIsNotNone(uvl_ver, "Missing carbon-als version in uv.lock")
        self.assertEqual(pyp_ver.group(1), uvl_ver.group(1), "uv.lock carbon-als version out of sync with pyproject.toml")
        self.assertEqual(pyp_ver.group(1), cit_ver.group(1), "CITATION.cff version out of sync with pyproject.toml")

    def test_v2120_release_gates(self) -> None:
        import csv
        import json
        import re
        from collections import Counter

        # 1. RUN-P4-029 empirical JSON (LF-only, controls & benchmarks passing) + gnomAD v4.1.1 snapshot
        r29_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_029_v2120_gnomad_biophysics_and_horizon_eval.json"
        self.assertTrue(r29_fp.is_file(), f"Missing RUN-P4-029 JSON at {r29_fp}")
        raw29 = r29_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw29, "CRLF detected in RUN-P4-029 JSON")
        r29 = json.loads(raw29.decode("utf-8"))
        self.assertTrue(r29["controls_passed"])
        self.assertTrue(r29["published_benchmark_passed"])
        self.assertEqual(r29["gnomad_v411_audit"]["n_genes_queried"], 72)
        self.assertEqual(r29["gnomad_v411_audit"]["n_qualitative_constraint_flips"], 6)
        self.assertAlmostEqual(r29["kcnq2_joseph_calibrated_model"]["lsv1_brown_row4527"]["calibrated_linear_loss_pct"], 18.72, places=1)
        self.assertAlmostEqual(r29["kcnq2_joseph_calibrated_model"]["lsv1_brown_row4527"]["calibrated_3to1_cryoem_het_loss_pct"], 20.78, places=1)
        self.assertEqual(r29["sarm1_octamer_mwc_schematic"]["n_protomers"], 8.0)
        self.assertAlmostEqual(r29["sarm1_octamer_mwc_schematic"]["ic50_activity_over_baseline"], 0.5, places=3)
        self.assertEqual(r29["pgam5_living_watch_triage"]["pmid"], "41819100")

        snap_fp = ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json"
        self.assertTrue(snap_fp.is_file(), "Missing live gnomAD v4.1.1 snapshot")
        snap = json.loads(snap_fp.read_text(encoding="utf-8"))
        self.assertGreaterEqual(snap["n_genes"], 72)

        # 2. Citation lock (2.12.0: >=1,032 PMIDs, >=902 DOIs, >=249 NCTs) & registries chronology
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        self.assertGreaterEqual(len(lk["pmids"]), 1032)
        self.assertGreaterEqual(len(lk["dois"]), 902)
        self.assertGreaterEqual(len(lk["ncts"]), 249)
        for pmid in ("41665049", "41819100", "41830063", "42112660", "42309005", "42385702", "42636000", "42677823", "42736600"):
            self.assertIn(pmid, lk["pmids"], f"Missing net-new v2.12.0 PMID:{pmid} in citation lock")
        for nct in ("NCT07401121", "NCT06671236", "NCT06556394", "NCT07080801", "NCT07095712", "NCT07743268", "NCT07294144", "NCT06973629", "NCT07169175", "NCT07138014", "NCT05683860"):
            self.assertIn(nct, lk["ncts"], f"Missing net-new v2.12.0 NCT {nct} in citation lock")

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar_rows = list(csv.DictReader(fh))
        ar_by_id = {r["analysis_run_id"]: r for r in ar_rows}
        self.assertGreaterEqual(len(ar_rows), 75)
        self.assertIn("RUN-P4-029", ar_by_id)
        self.assertLessEqual(ar_by_id["RUN-P4-028"]["run_timestamp_utc"], ar_by_id["RUN-P4-029"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-029"]["run_timestamp_utc"], ar_by_id["RUN-P4-001"]["run_timestamp_utc"])
        self.assertLess(ar_by_id["RUN-P4-001"]["run_timestamp_utc"], ar_by_id["RUN-P4-002"]["run_timestamp_utc"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_rows = list(csv.DictReader(fh))
        self.assertGreaterEqual(len(lu_rows), 118)
        lu_by_id = {r["update_id"]: r for r in lu_rows}
        self.assertEqual(lu_by_id["UPD-2026-12-14-01"]["release_tag"], "v2.12.0")
        self.assertEqual(lu_by_id["UPD-2026-12-14-02"]["release_tag"], "v2.12.0")
        self.assertNotIn("portfolio_sort_key", lu_by_id["UPD-2026-12-13-04"]["new_evidence_or_revision"])

        # 3. Portfolio governance counts (3 Core, 33 Exploratory, 7 Benchmark/Biomarker, 15 Drop)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port = list(csv.DictReader(fh))
        p_by_id = {r["accession_id"]: r for r in port}
        dec_cnt = Counter(r["decision"] for r in port)
        tier_cnt = Counter(r["scientific_actionability_tier"] for r in port)
        self.assertEqual(dec_cnt["KEEP_CORE"], 3)
        self.assertGreaterEqual(dec_cnt["KEEP_EXPLORATORY_UNPROVEN"], 33)
        self.assertEqual(dec_cnt["RECLASSIFY_BENCHMARK_OR_BIOMARKER"], 7)
        self.assertEqual(dec_cnt["DROP"], 15)
        self.assertEqual(tier_cnt["TIER_2_FOCUSED_GATE_FIRST"], 5)
        self.assertGreaterEqual(tier_cnt["TIER_3_EXPLORATORY_DISCOVERY"], 21)
        self.assertGreaterEqual(tier_cnt["TIER_4_PARKED_INSUFFICIENT_EVIDENCE"], 9)

        # EALS-030 decoupling & EALS-021 Tier 4 reclassification
        self.assertEqual(p_by_id["EALS-030"]["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p_by_id["EALS-030"]["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertEqual(p_by_id["EALS-030"]["clinical_readiness_trl"], "TRL_2_PRECLINICAL_MODALITY_DISCOVERY")
        self.assertEqual(p_by_id["EALS-030"]["next_gate_experimental_class"], "DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE")
        self.assertEqual(int(p_by_id["EALS-030"]["unified_rank"]), 4)
        self.assertEqual(p_by_id["EALS-021"]["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p_by_id["EALS-021"]["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertEqual(p_by_id["EALS-021"]["scientific_actionability_tier"], "TIER_4_PARKED_INSUFFICIENT_EVIDENCE")
        self.assertEqual(int(p_by_id["EALS-021"]["unsolved_hurdle_count"]), 3)
        self.assertIn("18.7-20.8%", p_by_id["EALS-006"]["key_quantitative_anchor"])
        self.assertNotIn("61.8%", p_by_id["EALS-006"]["key_quantitative_anchor"])
        self.assertNotIn("64/81", p_by_id["EALS-020"]["key_quantitative_anchor"])
        self.assertNotIn("64/81", p_by_id["EALS-020"]["discriminating_next_test"])
        self.assertIn("PMID:42677823", p_by_id["EALS-045"]["key_quantitative_anchor"])
        self.assertIn("missense Z=4.018", p_by_id["EALS-045"]["key_quantitative_anchor"])
        self.assertIn("missense Z=8.295", p_by_id["EALS-055"]["key_quantitative_anchor"])
        self.assertIn("PMID:41830063", p_by_id["EALS-033"]["key_quantitative_anchor"])
        self.assertNotIn("9TZY, PMID:42156967 weighted low", lu_by_id["UPD-2026-12-14-01"]["new_evidence_or_revision"])

        # 4. Clinical trials ledger (>=249 CT.gov rows, CTx1000 & Novabio linked) + manifest zero shell-brace URLs
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_rows = list(csv.DictReader(fh))
        self.assertGreaterEqual(len(tr_rows), 249)
        tr_by_nct = {r["nct_id"]: r for r in tr_rows}
        self.assertEqual(tr_by_nct["NCT07401121"]["affected_eals_ids"], "EALS-001;EALS-002;EALS-006;EALS-034")
        self.assertEqual(tr_by_nct["NCT06671236"]["affected_eals_ids"], "EALS-031")

        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            for drow in csv.DictReader(fh):
                self.assertNotIn("{", drow.get("source_url", ""), f"Shell-brace URL in datasets_manifest.csv {drow.get('dataset_id')}")

        # 5. SCHEMAS.md parity (>=v2.12.0, governance counts, evidence-first sort key)
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"v2\.(?:12|1[3-9])\.")
        self.assertRegex(sch_txt, r"`3[3-9] KEEP_EXPLORATORY_UNPROVEN`")
        for req_s in ("`3 KEEP_CORE`", "`15 DROP`", "(tier, decision_is_not_core, primary_evidence_basis_order, unsolved_hurdle_count, accession_id)"):
            self.assertIn(req_s, sch_txt, f"SCHEMAS.md missing v2.12+ anchor {req_s!r}")
        m_tr = re.search(r"ClinicalTrials\.gov v2 registry ledger \(`(\d+)` rows", sch_txt)
        self.assertIsNotNone(m_tr, "SCHEMAS.md missing ClinicalTrials.gov ledger row count")
        self.assertGreaterEqual(int(m_tr.group(1)), 249)

        # 6. Explorer HTML active surfaces, monographs & Chat KB hygiene
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        self.assertRegex(html, r"Updated Dec 2026 \(v2\.(?:12\.\d+|1[3-9]\.\d+)\)")
        m_vct = re.search(r"(\d+) Verified Clinical Trials", html)
        self.assertIsNotNone(m_vct, "Missing Verified Clinical Trials banner")
        self.assertGreaterEqual(int(m_vct.group(1)), 274)
        self.assertNotIn("263 Verified Clinical Trials", html)
        self.assertIn("Drop \u00b7 Excluded", html)
        self.assertNotIn("Drop \u00b7 Falsified", html)
        self.assertIn("Historical Stage Run", html)
        self.assertIn('id="rep-overlap-cards"', html)
        self.assertIn("3 Intrathecal SSO", html)

        dsum = json.loads(re.search(r"^const DATA_SUM = (\{.*\});$", html, re.M).group(1))
        dmono = json.loads(re.search(r"^const DATA_MONOGRAPHS = (\{.*\});$", html, re.M).group(1))
        dupd = json.loads(re.search(r"^const DATA_UPDATES = (\[.*\]);$", html, re.M).group(1))
        self.assertNotIn("portfolio_sort_key", json.dumps(dupd))
        self.assertNotIn("61.8%", json.dumps(dsum["EALS-006"]))
        self.assertNotIn("61.8%", json.dumps(dmono["EALS-006"]))
        self.assertNotIn("64/81", json.dumps(dsum["EALS-020"]))
        self.assertNotIn("1.413", json.dumps(dsum["EALS-030"]))
        self.assertNotIn("1.413", json.dumps(dmono["EALS-030"]))
        self.assertEqual(dsum["EALS-021"]["edge_kind"], "TIER4_PARKED_WATCHLIST")

        mono_dir = html_path.parent / "monographs"
        mono_paths = sorted(mono_dir.glob("*.html")) if mono_dir.is_dir() else []
        if mono_dir.is_dir():
            for t3_id in ("EALS-007", "EALS-034", "EALS-037"):
                mtxt = (mono_dir / f"{t3_id}.html").read_text(encoding="utf-8")
                self.assertIn("Tier 3 \u00b7", mtxt, f"Missing Tier 3 title label in {t3_id}.html")
                self.assertIn("data-print-page", mtxt, f"Missing Print button in {t3_id}.html")

        # 7. Permanent Layer-1 gates: Python-vs-JS MWC single-Kd parity, active gnomAD v4.1.1 snapshot parity,
        # dynamic synthesis Tier-2 arithmetic, and Chat KB alias accuracy (with negative break-tests)
        from phase4_gates import (
            check_active_gnomad_v411_snapshot_parity,
            check_biophysical_js_python_parity,
            check_synthesis_tier_partition_arithmetic,
        )

        self.assertEqual(check_biophysical_js_python_parity(html, mono_paths, lbl="index.html"), [])
        self.assertTrue(
            check_biophysical_js_python_parity("function renderMwcSarm1Svg(){ const z = Math.pow(1 + 5.154*u, 6); }"),
            "Negative test: retired 5.154 6-site MWC formula must trigger BIOPHYSICAL_JS_RETIRED_MWC",
        )
        self.assertEqual(check_active_gnomad_v411_snapshot_parity(html, snap_fp, lbl="index.html"), [])
        self.assertTrue(
            check_active_gnomad_v411_snapshot_parity('const DATA_SUM = {"EALS-053": {"proves": "gnomAD v4.1 LOEUF=1.529"}};\n', snap_fp),
            "Negative test: un-synced v4.1.0 LOEUF=1.529 must trigger GNOMAD_V411_ACTIVE_STALE_LOEUF",
        )
        synth_fp = ROOT / "reports" / "CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md"
        if synth_fp.is_file():
            self.assertEqual(check_synthesis_tier_partition_arithmetic(synth_fp.read_text(encoding="utf-8"), port), [])
            self.assertTrue(
                check_synthesis_tier_partition_arithmetic("| **`TIER_2_FOCUSED_GATE_FIRST`** (`4 KEEP_CORE` + `2 KEEP_EXPLORATORY`) |", port),
                "Negative test: stale (4 KEEP_CORE + 2 KEEP_EXPLORATORY) must fail arithmetic gate",
            )

    def test_v2121_codex_audit_remediation_gates(self) -> None:
        """v2.12.1 CODEX-B1..B5 clinical/safety/attribution precision, dynamic checks, and permanent Layer-1 prevention gates."""
        import csv
        import json
        import tempfile

        from phase4_gates import (
            check_active_surface_retired_audit_claims,
            check_citation_lock_doi_hygiene,
            check_evaluator_no_hardcoded_benchmark_pass,
        )

        # 1. RUN-P4-030 & hardened RUN-P4-029 empirical JSONs (dynamic flags, 59/69 comparable, 12.8-31.0% 3-rec span)
        r29_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_029_v2120_gnomad_biophysics_and_horizon_eval.json"
        r30_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_030_v2121_audit_remediation_eval.json"
        for fp in (r29_fp, r30_fp):
            self.assertTrue(fp.is_file(), f"Missing {fp.name}")
            raw = fp.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"CRLF detected in {fp.name}")
        r29 = json.loads(r29_fp.read_text(encoding="utf-8"))
        r30 = json.loads(r30_fp.read_text(encoding="utf-8"))
        self.assertTrue(r29.get("controls_passed") and r29.get("published_benchmark_passed"))
        self.assertTrue(r30.get("controls_passed") and r30.get("published_benchmark_passed"))
        self.assertEqual(r29["gnomad_v411_audit"]["n_genes_comparable_v410_v411"], 69)
        self.assertEqual(r29["kcnq2_joseph_calibrated_model"]["recording_level_sensitivity"]["lsv1_full_span_pct"], [12.8, 31.0])
        self.assertAlmostEqual(r29["pgam5_living_watch_triage"]["spillman2026_c9ftd_proteomics"]["Homogenate"]["p_adj_publisher"], 0.1578, places=3)
        self.assertAlmostEqual(r29["pgam5_living_watch_triage"]["spillman2026_c9ftd_proteomics"]["Synaptosome"]["p_welch"], 0.1475, places=3)
        self.assertEqual(r30["eu_ctis_live_snapshot"]["axn027"]["planned_recruitment_subject_count"], 64)
        self.assertEqual(r30["eu_ctis_live_snapshot"]["axn027"]["start_of_recruitment_date"], "2026-07-03")
        self.assertEqual(r30["eu_ctis_live_snapshot"]["unite_als"]["halt_date"], "2026-11-06")
        self.assertEqual(len(r30["eu_ctis_live_snapshot"]["unite_als"]["countries_halted"]), 9)

        # 2. Citation lock DOI hygiene (orphan Arabidopsis 02293-0 removed & banned; 3 Dec-2026 horizon records locked)
        lk_fp = ROOT / "schemas" / "verified_citations_lock.json"
        lk = json.loads(lk_fp.read_text(encoding="utf-8-sig"))
        self.assertEqual(check_citation_lock_doi_hygiene(lk_fp), [])
        self.assertNotIn("10.1038/s41588-025-02293-0", lk["dois"])
        self.assertIn("10.1038/s41588-025-02293-0", lk["banned_mismatched_ids"])
        self.assertIn("10.1038/s41588-025-02291-2", lk["dois"])
        self.assertIn("43159808", lk["pmids"])
        self.assertIn("10.64898/2026.12.08.26369462", lk["dois"])
        self.assertIn("10.64898/2026.11.15.26368153", lk["dois"])
        # Negative break-test: duplicate-title same-journal/year orphan DOI must trigger gate
        with tempfile.TemporaryDirectory() as td:
            bad_lk = Path(td) / "bad_lock.json"
            bad_lk.write_text(json.dumps({
                "banned_mismatched_ids": [],
                "dois": {
                    "10.1038/s41588-025-02291-2": {"title": "Multiancestry brain pQTL fine-mapping and integration with GWAS", "journal": "Nat Genet", "year": 2025},
                    "10.1038/s41588-025-02293-0": {"title": "Multiancestry brain pQTL fine-mapping and integration with GWAS", "journal": "Nat Genet", "year": 2025},
                },
            }), encoding="utf-8")
            self.assertTrue(check_citation_lock_doi_hygiene(bad_lk), "Negative test: duplicate-title same-journal/year DOI must fail hygiene gate")

        # 3. Evaluator AST gate: 30b & 31b pass; synthetic literal True / static fetched_at_utc fail
        eval_scripts = sorted((ROOT / "work" / "phase4_final_synthesis" / "scripts").glob("3[0-9]b_*.py"))
        self.assertGreaterEqual(len(eval_scripts), 2)
        self.assertEqual(check_evaluator_no_hardcoded_benchmark_pass(eval_scripts), [])
        with tempfile.TemporaryDirectory() as td:
            bad_py = Path(td) / "bad_eval.py"
            bad_py.write_text('out = {"published_benchmark_passed": True, "fetched_at_utc": "2026-12-14T03:45:00Z"}\n', encoding="utf-8")
            bad_errs = check_evaluator_no_hardcoded_benchmark_pass([bad_py])
            self.assertEqual(len(bad_errs), 2, f"Expected 2 AST gate failures, got: {bad_errs}")

        # 4. Active registries & international trials snapshot (A04, A05, A09, A16, A18, A26)
        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            dm_by_id = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("KCC3/SLC12A6", dm_by_id["DS_PDB_EAAT2_KCC2"]["description"])
        self.assertIn("mouse Kcc2", dm_by_id["DS_PDB_EAAT2_KCC2"]["description"])

        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            smc_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(smc_by_id["EV-LIV-007"]["n_statistical_units"], "82913")
        self.assertEqual(smc_by_id["EV-LIV-011"]["n_statistical_units"], "82913")
        self.assertIn("13,138", smc_by_id["EV-LIV-007"]["exact_contrast"])
        self.assertNotIn("Open Targets v2.1.1", smc_by_id["EV-B1-019"]["effect_estimate"])
        self.assertNotIn("Open Targets v2.1.1", smc_by_id["EV-B1-021"]["effect_estimate"])

        intl = json.loads((ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json").read_text(encoding="utf-8"))
        axn_row = next(r for r in intl["trials"] if r["nct"] == "EUCT:2025-524019-35-00")
        self.assertEqual(axn_row["enr"], "64")
        self.assertEqual(axn_row["lup"], "2026-07-03")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("UPD-2026-12-14-03", lu_by_id)
        self.assertIn("UPD-2026-12-14-04", lu_by_id)
        self.assertIn("2025-522580-15-00", lu_by_id["UPD-2026-12-14-03"]["new_evidence_or_revision"])
        self.assertIn("PMID:43159808", lu_by_id["UPD-2026-12-14-04"]["new_evidence_or_revision"])
        self.assertIn("59/69", lu_by_id["UPD-2026-12-14-01"]["new_evidence_or_revision"])
        self.assertIn("0.158", lu_by_id["UPD-2026-12-14-02"]["new_evidence_or_revision"])

        # 5. Active HTML/monograph retired-audit-claim gate (positive + negative break-test)
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        mono_dir = html_path.parent / "monographs"
        mono_paths = sorted(mono_dir.glob("*.html")) if mono_dir.is_dir() else []
        self.assertRegex(html, r"Updated Dec 2026 \(v2\.(?:12\.(?:[1-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        self.assertEqual(check_active_surface_retired_audit_claims(html, mono_paths, lbl="index.html"), [])
        self.assertTrue(
            check_active_surface_retired_audit_claims("WO2023235719A1 and 41/52 attrition and All 995 ChEMBL ATG4B"),
            "Negative test: retired audit strings must fail active-surface gate",
        )

    def test_v2121_retrospective_hardening_gates(self) -> None:
        import json
        import tempfile

        from audit_live_external_links_and_ctis import (
            audit_estimated_enrollment_qualifiers,
            collect_active_patents,
            collect_ctis_priority_queue,
            parse_eu_ctis_payload,
        )
        from phase4_gates import (
            check_active_surface_retired_audit_claims,
            check_post_sanitizer_grammar_scars,
            check_run_artifact_chronology,
        )

        # Gate A: Artifact generated_utc vs analysis_runs.csv chronology (positive + negative break-test)
        self.assertEqual(check_run_artifact_chronology(ROOT), [])
        with tempfile.TemporaryDirectory() as td:
            troot = Path(td)
            (troot / "registries").mkdir()
            (troot / "work" / "phase4_final_synthesis" / "outputs").mkdir(parents=True)
            (troot / "registries" / "analysis_runs.csv").write_text(
                "analysis_run_id,run_timestamp_utc\n"
                "RUN-P4-030,2026-12-14T09:50:00Z\n"
                "RUN-P4-001,2026-12-14T09:50:05Z\n"
                "RUN-P4-002,2026-12-14T09:50:10Z\n",
                encoding="utf-8",
            )
            (troot / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_030_eval.json").write_text(
                json.dumps({"generated_utc": "2026-12-14T09:53:07Z", "release_as_of_utc": "2026-12-14T09:50:00Z"}),
                encoding="utf-8",
            )
            chron_errs = check_run_artifact_chronology(troot)
            self.assertGreaterEqual(len(chron_errs), 2, f"Negative test must catch generated_utc > RUN-P4-030/001: {chron_errs}")

        # Gate B1 & B2: Unstripped active CSVs + optional JSON retired claims & post-sanitizer grammar scars
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html = html_path.read_text(encoding="utf-8")
        mono_paths = sorted((html_path.parent / "monographs").glob("*.html")) if (html_path.parent / "monographs").is_dir() else []
        active_csvs = [
            ROOT / "registries" / fn
            for fn in (
                "phase4_unified_portfolio.csv",
                "statistical_models_and_contrasts.csv",
                "living_evidence_updates.csv",
                "datasets_manifest.csv",
                "analysis_runs.csv",
            )
        ]
        self.assertEqual(
            check_active_surface_retired_audit_claims(
                html,
                mono_paths,
                lbl="index.html",
                active_csv_paths=active_csvs,
            ),
            [],
        )
        self.assertEqual(check_post_sanitizer_grammar_scars(html, mono_paths, lbl="index.html"), [])
        self.assertTrue(
            check_post_sanitizer_grammar_scars("Combinatorial evaluates factorial 2-plex; factorial combination-contribution principles 2- vs 3-plex"),
            "Negative test: blind sanitizer substitution scars must fail grammar-scar gate",
        )
        with tempfile.TemporaryDirectory() as td:
            bad_csv = Path(td) / "bad_smc.csv"
            bad_csv.write_text("EV-X,FBXL5 (OT v2.1.1 oe_lof=0.3321),PET-saturated (>85-90% brain MAOB)\n", encoding="utf-8")
            bad_json = Path(td) / "bad_bundle.json"
            bad_json.write_text('{"banned_ids":["10.1038/S41588-025-02293-0"],"body":"68-gene gnomAD"}\n', encoding="utf-8")
            csv_json_errs = check_active_surface_retired_audit_claims("", active_csv_paths=[bad_csv], extra_json_paths=[bad_json])
            self.assertEqual(len(csv_json_errs), 3, f"Expected 3 unstripped CSV/JSON catches (OT v2.1.1, >85-90%, 68-gene), got: {csv_json_errs}")

        # Gate C: Offline external-audit primitives (patents, CTIS priority queue, ESTIMATED N, EU CTIS nested events parser)
        patents = collect_active_patents(ROOT)
        self.assertIn("WO2023235719A2", patents)
        self.assertNotIn("WO2023235719A1", patents)
        ctis_q, tracked_euct = collect_ctis_priority_queue(ROOT)
        self.assertIn("NCT07023835", {r["nct_id"] for r in ctis_q})
        self.assertIn("2025-524019-35-00", tracked_euct)
        self.assertEqual(audit_estimated_enrollment_qualifiers(ROOT), [])
        parsed_halt = parse_eu_ctis_payload(
            "2025-522580-15-00",
            {
                "ctStatus": "Authorised",
                "events": {
                    "temporaryHaltList": [
                        {
                            "haltDate": "2026-11-06",
                            "submissionDate": "2026-11-19",
                            "isBenefitRiskBalanceChange": True,
                            "isTreatmentStopped": False,
                            "mscList": [{"mscCountryName": "France"}, {"mscCountryName": "Germany"}],
                        }
                    ]
                },
            },
        )
        self.assertEqual(parsed_halt["n_temporary_halts"], 1)
        self.assertEqual(parsed_halt["halt_countries"], ["France", "Germany"])

    def test_v2122_kinome_phospho_option1_gates(self) -> None:
        """v2.12.2 Option 1 Living Research Log ingestion (UPD-2026-12-14-05/06, RUN-P4-031, LICENSE-DATA Section 4)."""
        import csv
        import json

        from audit_public_sanitization import AF_KINOME_CC_BY_NC_LEAK_RE, _run_selftest

        _run_selftest()

        # 1. LICENSE-DATA.md Section 4 & README.md CC BY-NC 4.0 notice
        lic_txt = (ROOT / "LICENSE-DATA.md").read_text(encoding="utf-8")
        self.assertIn("## 4. EMBL-EBI / Google DeepMind AlphaFold Kinome Non-Commercial Notice", lic_txt)
        self.assertIn("CC BY-NC 4.0", lic_txt)
        self.assertIn("https://creativecommons.org/licenses/by-nc/4.0/", lic_txt)
        self.assertIn("never re-hosted", lic_txt)
        readme_fp = ROOT / "README.md"
        if readme_fp.is_file() and "Data & Tool Attributions" in readme_fp.read_text(encoding="utf-8"):
            rd_txt = readme_fp.read_text(encoding="utf-8")
            self.assertIn("AlphaFold Kinome", rd_txt)
            self.assertIn("CC BY-NC 4.0", rd_txt)
            self.assertNotIn("Konig 2026 CRISPRi", rd_txt)

        # 2. RUN-P4-031 JSON (LF-only, dynamic controls & benchmarks, zero raw AF-Kinome leaks, no 0.0 q underflow)
        r31_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_031_v2122_kinome_phospho_kcnq2_eval.json"
        self.assertTrue(r31_fp.is_file(), f"Missing {r31_fp}")
        raw_bytes = r31_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-031 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(AF_KINOME_CC_BY_NC_LEAK_RE.search(raw_txt), "RUN-P4-031 must not contain raw AF-Kinome payload/URL tokens")
        r31 = json.loads(raw_txt)
        self.assertTrue(r31.get("controls_passed"))
        self.assertTrue(r31.get("published_benchmark_passed"))
        comp = r31.get("component_verification", {})
        self.assertIn("kcnq2_apa_zeng_brycesmith_reconciliation", comp)
        for d_name, d_rec in comp.get("bye2026_107drug_kinome_audit", {}).get("key_drugs", {}).items():
            self.assertGreater(float(d_rec.get("q_bh_107_ttest_2s", 0.0)), 0.0, f"{d_name} q rounded to 0.0")

        # 3. Citation lock >= v2.12.2 + net-new mechanistic PMIDs/DOIs (Xu 2015 & Zhang 2023)
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        ver_t = tuple(int(x) for x in str(lk.get("schema_version", "0.0.0")).split("."))
        self.assertGreaterEqual(ver_t, (2, 12, 2))
        self.assertGreaterEqual(len(lk.get("pmids", {})), 1035)
        self.assertGreaterEqual(len(lk.get("dois", {})), 905)
        self.assertIn("25998125", lk["pmids"])
        self.assertIn("37384704", lk["pmids"])
        doi_lower = {k.lower() for k in lk["dois"]}
        self.assertIn("10.1074/jbc.m115.638932", doi_lower)
        self.assertIn("10.1126/science.abn1725", doi_lower)

        # 4. Option 1 Living Research Log entries registered (0 new candidates -> 58 unchanged; zero Stage-C regressions)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_rows = list(csv.DictReader(fh))
        self.assertGreaterEqual(len(port_rows), 58)
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("UPD-2026-12-14-05", lu_by_id)
        self.assertIn("UPD-2026-12-14-06", lu_by_id)
        self.assertIn("PMID:25998125", lu_by_id["UPD-2026-12-14-05"]["new_evidence_or_revision"])
        self.assertIn("PMID:37384704", lu_by_id["UPD-2026-12-14-06"]["new_evidence_or_revision"])
        self.assertIn("LICENSE-DATA.md Section 4", lu_by_id["UPD-2026-12-14-06"]["new_evidence_or_revision"])
        for uid in ("UPD-2026-12-14-05", "UPD-2026-12-14-06"):
            body = lu_by_id[uid]["new_evidence_or_revision"]
            for banned in ("at/below", "at or below", "404-as-zero", "404s as zero", "PRKAA1/2 T172", "AMPK-inhibitory", "q_W="):
                self.assertNotIn(banned, body, f"{uid} regressed banned phrase {banned!r}")

    def test_v2123_sarm1_baricitinib_phospho_gates(self) -> None:
        """v2.12.3 Option 1 + Monograph/Card sync (UPD-2026-12-14-07/08/09, RUN-P4-032, EALS-030/002/019)."""
        import csv
        import json

        # 1. RUN-P4-032 JSON (LF-only, dynamic controls & benchmarks, non-zero q formatting)
        r32_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_032_v2123_sarm1_baricitinib_phospho_eval.json"
        self.assertTrue(r32_fp.is_file(), f"Missing {r32_fp}")
        raw_bytes = r32_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-032 JSON must be LF-only")
        r32 = json.loads(raw_bytes.decode("utf-8"))
        self.assertTrue(r32.get("controls_passed"))
        self.assertTrue(r32.get("published_benchmark_passed"))
        comp = r32.get("component_verification", {})
        self.assertIn("sarm1_gencode_v46_k641_e642_and_17q11_lock", comp)
        self.assertIn("bye2026_table3_table9_table12_censoring_audit", comp)
        self.assertIn("pdb_6vn8_jak2_baricitinib_hbond_water_audit", comp)
        self.assertIn("konig2026_cas9_crisprko_alias_rank_audit", comp)
        bye_c = comp["bye2026_table3_table9_table12_censoring_audit"]
        if bye_c.get("status") == "COMPUTED":
            self.assertGreater(float(bye_c["baricitinib_q_bh_107"]), 0.0)
            self.assertEqual(bye_c["baricitinib_donors_at_exact_donor_max"], 14)

        # 2. Citation lock v2.12.3 + pilavapadin trials ledger 252-to-252 bijection + SCHEMAS.md 78/86 parity
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        ver_t = tuple(int(x) for x in str(lk.get("schema_version", "0.0.0")).split("."))
        self.assertGreaterEqual(ver_t, (2, 12, 3))
        self.assertGreaterEqual(len(lk.get("pmids", {})), 1054)
        self.assertGreaterEqual(len(lk.get("dois", {})), 924)
        self.assertGreaterEqual(len(lk.get("ncts", {})), 252)
        for pid in ("16618812", "23188802", "26853940", "28334607", "29191878", "31439792", "32473600", "33570945", "38314348", "41980068"):
            self.assertIn(pid, lk["pmids"], f"Missing locked PMID:{pid}")
            self.assertFalse(lk["pmids"][pid].get("retracted", False))
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lk.get("ncts", {})))
        for nct in ("NCT04455633", "NCT04662281", "NCT06203002"):
            self.assertIn(nct, tr_by_id)
            self.assertEqual(tr_by_id[nct]["indication_scope"], "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")
            self.assertEqual(tr_by_id[nct]["trial_role"], "SAFETY_OR_FUTILITY_BENCHMARK")
            self.assertEqual(tr_by_id[nct]["affected_eals_ids"], "EALS-019")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:7[89]|[89]\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:8[6-9]|9\d|1\d\d)`-pipeline")

        # 3. Living Research Log entries & active surface Konig Cas9 CRISPRko + EALS-030/002/019 sync + Stage C regression bans
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 58)
        self.assertIn("Konig 2026 Cas9 CRISPRko", port_by_acc["EALS-019"]["key_quantitative_anchor"])
        self.assertNotIn("Konig 2026 CRISPRi", port_by_acc["EALS-019"]["key_quantitative_anchor"])
        self.assertIn("unattributable high-dose polypharmacology", port_by_acc["EALS-019"]["key_quantitative_anchor"])
        self.assertIn("PMID:26853940", port_by_acc["EALS-019"]["key_quantitative_anchor"])
        self.assertIn("ENST00000585482", port_by_acc["EALS-030"]["key_quantitative_anchor"])
        self.assertIn("PMID:38314348", port_by_acc["EALS-002"]["key_quantitative_anchor"])
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        for uid in ("UPD-2026-12-14-07", "UPD-2026-12-14-08", "UPD-2026-12-14-09"):
            self.assertIn(uid, lu_by_id)
            body = lu_by_id[uid]["new_evidence_or_revision"]
            self.assertNotIn("/100", body)
            for banned in ("CFAP410 S14A", "TDP-43^Q331K (Anderson", "4W9X vs 6VN8 hinge parity PMID:32473600", "gene-ownership inspecting", "ceiling inspecting", "UNATTRIBUTABLE_HIGH_DOSE_POLYPHARMACOLOGY"):
                self.assertNotIn(banned, body, f"{uid} regressed banned Stage-C phrase {banned!r}")
        self.assertIn("NEK1 S14A/T156A/S418A", lu_by_id["UPD-2026-12-14-09"]["new_evidence_or_revision"])
        self.assertIn("TTBK1/TTBK2-KO", lu_by_id["UPD-2026-12-14-09"]["new_evidence_or_revision"])
        self.assertIn("PMID:26853940", lu_by_id["UPD-2026-12-14-08"]["new_evidence_or_revision"])
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"\b(?:2(?:7[7-9]|[89]\d)|3\d\d)\s+Verified Clinical Trials\b")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[3-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        mono_dir = html_path.parent / "monographs"
        if (mono_dir / "EALS-030.html").is_file():
            m30 = (mono_dir / "EALS-030.html").read_text(encoding="utf-8")
            self.assertIn("ENST00000585482", m30)
            self.assertIn("PMID:38314348", m30)
            self.assertIn("pS373", m30)
            self.assertIn("PMID:43106601", m30)
        if (mono_dir / "EALS-002.html").is_file():
            m02 = (mono_dir / "EALS-002.html").read_text(encoding="utf-8")
            self.assertIn("PMID:38314348", m02)
            self.assertIn("PMID:16618812", m02)
            self.assertIn("PMID:43159808", m02)
        if (mono_dir / "EALS-006.html").is_file():
            m06 = (mono_dir / "EALS-006.html").read_text(encoding="utf-8")
            self.assertIn("PMID:25998125", m06)
            self.assertIn("EFR3A", m06)
        if (mono_dir / "EALS-001.html").is_file():
            m01 = (mono_dir / "EALS-001.html").read_text(encoding="utf-8")
            self.assertIn("NCT04768972", m01)
            self.assertIn("PMID:36731429", m01)
        # Verify all 8 standalone monographs embed exact non-zero DATA_UPDATES_COUNT parity
        import re as _re
        upd_list = json.loads(_re.search(r"^const DATA_UPDATES = (.*);$", html_txt, _re.M).group(1))
        for mcid in ("EALS-001", "EALS-030", "EALS-002", "EALS-006", "EALS-031", "EALS-007", "EALS-034", "EALS-037"):
            mfp = mono_dir / f"{mcid}.html"
            if mfp.is_file():
                m_txt = mfp.read_text(encoding="utf-8")
                m_cnt = _re.search(r"^const DATA_UPDATES_COUNT = (.*);$", m_txt, _re.M)
                self.assertIsNotNone(m_cnt, f"{mcid}.html missing DATA_UPDATES_COUNT")
                cnt_obj = json.loads(m_cnt.group(1))
                exp_cnt = sum(1 for u in upd_list if mcid in u["ids"] or any(x.startswith(mcid + ".") for x in u["ids"]))
                self.assertEqual(cnt_obj.get(mcid), exp_cnt, f"{mcid}.html DATA_UPDATES_COUNT mismatch")
                self.assertGreater(exp_cnt, 0)
        # Verify catch-up triage/biomarker syncs in DATA_SUM
        ds_map = json.loads(_re.search(r"^const DATA_SUM = (.*);$", html_txt, _re.M).group(1))
        for cid, req_toks in (
            ("EALS-014", ("GSE254209", "PMID:39486415")),
            ("EALS-015", ("PMID:40672339", "3.2%")),
            ("EALS-053", ("PMID:39291029", "CYP1A2", "SS-1386", "1.37x")),
            ("EALS-057", ("PMID:42947405", "S177", "PMID:41171761")),
            ("EALS-058", ("PMID:37384704", "RB1CC1", "Fisher p=0.0045", "PMID:38314348", "PRKD2 S710")),
            ("EALS-043", ("PMID:43159808", "PMID:40830661", "PMID:40681694")),
            ("EALS-044", ("PMID:43159808", "PMID:40830661", "PMID:40681694")),
            ("EALS-045", ("PMID:43159808", "PMID:40830661", "PMID:40681694", "total plasma EV-CFL1")),
            ("EALS-050", ("FAAH2", "rs324420", "PMID:15254019", "4 studies")),
        ):
            blob_c = json.dumps(ds_map[cid])
            for tk in req_toks:
                self.assertIn(tk, blob_c, f"{cid} missing synced token {tk!r} in DATA_SUM")
        # Stage C catch-up regression bans across compiled DATA_SUM / DATA_SUB / DATA_EV
        for banned_pub in (
            "is >90-95% ecto-CD38/BST1-generated",
            "uncontrolled 41/52 (21.2% attrition)",
            "plasma EV (L1CAM+-enriched) CFL1",
            "plasma extracellular vesicle (L1CAM+-enriched) CFL1",
            "tool mouse-selective TDI-6570",
            "(22/29.8 LoF) (10/11.2 LoF",
            "38.2% (2:2) to 61.8% (4:0)",
            "Watts 2024",
            "Watts et al. 2024",
        ):
            self.assertNotIn(banned_pub, html_txt, f"Stage C remediated defect regressed in index.html: {banned_pub!r}")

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
                    srcs = sorted(set(re.findall(r"(?:PMID:\d+|NCT\d{8})", row["primary_sources"])))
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

    def test_v2124_primary_hygiene_and_crosstalk_option1_gates(self) -> None:
        """v2.12.4 Option 1 + Monograph/Card sync (UPD-2026-12-14-10..13, RUN-P4-033, EALS-001/006/030/034/053)."""
        import csv
        import json
        import re

        # 1. RUN-P4-033 JSON (LF-only, dynamic controls & benchmarks, zero raw oligo sequences)
        r33_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_033_v2124_primary_hygiene_and_crosstalk_eval.json"
        self.assertTrue(r33_fp.is_file(), f"Missing {r33_fp}")
        raw_bytes = r33_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-033 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-033")
        r33 = json.loads(raw_txt)
        self.assertTrue(r33.get("controls_passed"))
        self.assertTrue(r33.get("published_benchmark_passed"))
        comp = r33.get("component_verification", {})
        for key in (
            "citation_lock_trials_and_sanitization",
            "yadav2023_spinal_lineage_crosstalk_atlas",
            "gnomad_v41_crosstalk_constraint_reference",
            "pdb_7cr2_kcnq2_and_6mjw_cgas_structural_locks",
        ):
            self.assertIn(key, comp)
        loc = r33.get("local_staged_hygiene_and_screens_audit", {})
        if loc.get("status") == "COMPUTED":
            self.assertEqual(loc["guise2024_mmc3_mmc7_firewall"]["mmc7_col_a_misaligned_n"], 2237)
            self.assertEqual(loc["ryan2025_table_s1_halo_vs_if_inversion"]["n_inverted_to_down"], 11)
            self.assertEqual(loc["ryan2025_table_s1_halo_vs_if_inversion"]["concordant_up_genes"], ["UBA3", "METTL21A"])
            tian_aud = loc["tian2021_bax_ppif_chmp7_hdac6_audit"]
            self.assertGreater(tian_aud["CellRox_CRISPRi"]["PSAP"]["phenotype"], 3.0)
            self.assertGreater(tian_aud["Lysotracker_CRISPRi"]["PSAP"]["phenotype"], 20.0)
            self.assertLess(tian_aud["CellRox_CRISPRi"]["HDAC6"]["phenotype"], -6.0)
        for req_tok in ("T110", "Purkinje", "17.02"):
            self.assertIn(req_tok, raw_txt, f"RUN-P4-033 JSON missing Stage C verified token {req_tok!r}")
        for banned_r33 in (
            "cardiomyocytes/non-neuronal",
            "Cortical-vs-Spinal Excitability",
            "Cortical-vs-Spinal Assay Polarity",
            "HDAC6\u2192cGAS",
            "creating an innate-immune derepression hazard",
            "STOP-M21A",
            "Boehringer Ingelheim",
        ):
            self.assertNotIn(banned_r33, raw_txt, f"RUN-P4-033 JSON contains retired Stage C phrase {banned_r33!r}")

        # 2. Citation lock v2.12.4 + trials ledger 256-to-256 bijection + SCHEMAS.md 79/87 parity
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        ver_t = tuple(int(x) for x in str(lk.get("schema_version", "0.0.0")).split("."))
        self.assertGreaterEqual(ver_t, (2, 12, 4))
        self.assertGreaterEqual(len(lk.get("pmids", {})), 1067)
        self.assertGreaterEqual(len(lk.get("dois", {})), 937)
        self.assertGreaterEqual(len(lk.get("ncts", {})), 256)
        for pid in (
            "16307917", "16928866", "25799991", "26679998", "30166313", "32710818", "33082318",
            "33872507", "37532939", "39747662", "39806097", "40147578", "41364765", "42665659",
        ):
            self.assertIn(pid, lk["pmids"], f"Missing locked PMID:{pid}")
            self.assertFalse(lk["pmids"][pid].get("retracted", False))
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lk.get("ncts", {})))
        self.assertEqual(tr_by_id["NCT04562831"]["overall_status"], "COMPLETED")
        self.assertEqual(tr_by_id["NCT04562831"]["enrollment"], "394")
        self.assertEqual(tr_by_id["NCT07364513"]["affected_eals_ids"], "EALS-053")
        self.assertEqual(tr_by_id["NCT06961344"]["overall_status"], "TERMINATED")
        self.assertEqual(tr_by_id["NCT04722991"]["has_results"], "true")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        m_runs = re.search(r"`(\d+)` core computational", sch_txt)
        self.assertIsNotNone(m_runs)
        self.assertGreaterEqual(int(m_runs.group(1)), 79)
        m_pipe = re.search(r"`(\d+)`-pipeline", sch_txt)
        self.assertIsNotNone(m_pipe)
        self.assertGreaterEqual(int(m_pipe.group(1)), 87)
        m_upd = re.search(r"`(\d+)` rows: `UPD-\*`", sch_txt)
        self.assertIsNotNone(m_upd)
        self.assertGreaterEqual(int(m_upd.group(1)), 129)
        m_tr = re.search(r"`(\d+)` rows; `(\d+)` total trials", sch_txt)
        self.assertIsNotNone(m_tr)
        self.assertGreaterEqual(int(m_tr.group(1)), 256)
        self.assertGreaterEqual(int(m_tr.group(2)), 281)

        # 3. Portfolio & Living Research Log parity (0 new candidates; zero sanitizer scars or STOP-ALS leaks)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 58)
        self.assertIn("SYT7", port_by_acc["EALS-001"]["key_quantitative_anchor"])
        self.assertIn("2,237/2,238", port_by_acc["EALS-034"]["key_quantitative_anchor"])
        self.assertIn("PMID:42234776", port_by_acc["EALS-006"]["key_quantitative_anchor"])
        self.assertIn("NCT04562831", port_by_acc["EALS-030"]["key_quantitative_anchor"])
        self.assertIn("PMID:39747662", port_by_acc["EALS-053"]["key_quantitative_anchor"])
        self.assertIn("NCT07364513", port_by_acc["EALS-053"]["key_quantitative_anchor"])
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        stage_c_banned = (
            "cohort re-analysis n=8",
            "STOP-M21A",
            "Campaign STOP-ALS",
            "Boehringer Ingelheim",
            "cardiomyocytes/non-neuronal",
            "Cortical-vs-Spinal Excitability",
            "Cortical-vs-Spinal Assay Polarity",
            "HDAC6\u2192cGAS",
            "creating an innate-immune derepression hazard",
        )
        for uid in ("UPD-2026-12-14-10", "UPD-2026-12-14-11", "UPD-2026-12-14-12", "UPD-2026-12-14-13"):
            self.assertIn(uid, lu_by_id)
            body = lu_by_id[uid]["new_evidence_or_revision"]
            for banned in (*stage_c_banned, "->"):
                self.assertNotIn(banned, body, f"{uid} contains banned phrase {banned!r}")
        self.assertIn("T110", lu_by_id["UPD-2026-12-14-11"]["new_evidence_or_revision"])
        self.assertIn("Purkinje", lu_by_id["UPD-2026-12-14-13"]["new_evidence_or_revision"])
        self.assertIn("PMID:41803120", lu_by_id["UPD-2026-12-14-11"]["primary_sources"])
        for acc_chk in ("EALS-001", "EALS-006", "EALS-030", "EALS-034", "EALS-053"):
            anchor_txt = port_by_acc[acc_chk]["key_quantitative_anchor"]
            for banned in stage_c_banned:
                self.assertNotIn(banned, anchor_txt, f"{acc_chk} anchor contains banned phrase {banned!r}")

        # 4. Compiled Explorer & standalone monographs parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"\b(?:28[1-9]|29\d|[3-9]\d\d) Verified Clinical Trials")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[4-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        from phase4_gates import strip_structured_trial_blobs

        html_no_trials = strip_structured_trial_blobs(html_txt)
        for banned in stage_c_banned:
            self.assertNotIn(banned, html_no_trials, f"Compiled docs/index.html (editorial prose) contains banned phrase {banned!r}")
        mono_dir = html_path.parent / "monographs"
        if (mono_dir / "EALS-001.html").is_file():
            self.assertIn("SYT7", (mono_dir / "EALS-001.html").read_text(encoding="utf-8"))
        if (mono_dir / "EALS-034.html").is_file():
            m34 = (mono_dir / "EALS-034.html").read_text(encoding="utf-8")
            self.assertIn("2,237/2,238", m34)
            self.assertIn("PMID:40970386", m34)
        if (mono_dir / "EALS-006.html").is_file():
            m06 = (mono_dir / "EALS-006.html").read_text(encoding="utf-8")
            self.assertIn("PMID:42234776", m06)
            self.assertIn("PMID:30166313", m06)
            self.assertIn("PMID:30166314", m06)
            self.assertIn("Perturbation Excitability Polarity", m06)
            self.assertNotIn("Cortical-vs-Spinal Assay Polarity", m06)
        if (mono_dir / "EALS-030.html").is_file():
            m30 = (mono_dir / "EALS-030.html").read_text(encoding="utf-8")
            self.assertIn("N=394 actual", m30)
            self.assertIn("PMID:41364765", m30)
            self.assertIn("PMID:16928866", m30)
            self.assertIn("PMID:42665659", m30)
        ds_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        blob53 = json.dumps(ds_map["EALS-053"])
        for tok in ("PMID:39747662", "T110", "NCT07364513", "WO2026175940A1", "PMID:26679998"):
            self.assertIn(tok, blob53, f"EALS-053 missing synced v2.12.4 token {tok!r}")

    def test_v2125_it_aso_csf_and_mune_option1_gates(self) -> None:
        """v2.12.5 Option 1 + Monograph/Card sync (UPD-2026-12-15-01..02, RUN-P4-034, EALS-001/002/006/017/030)."""
        import csv
        import json
        import re

        # 1. RUN-P4-034 JSON (LF-only, dynamic controls & benchmarks, zero raw oligo sequences, DS045_TRAUT verified)
        r34_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_034_v2125_it_aso_csf_and_mune_calibration_eval.json"
        self.assertTrue(r34_fp.is_file(), f"Missing {r34_fp}")
        raw_bytes = r34_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-034 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-034")
        r34 = json.loads(raw_txt)
        self.assertTrue(r34.get("controls_passed"))
        self.assertTrue(r34.get("published_benchmark_passed"))
        comp = r34.get("component_verification", {})
        self.assertIn("citation_lock_trials_and_sanitization", comp)
        self.assertIn("ds045_trautwig2025_csf_canonical_and_site_audit", comp)
        ds45 = comp["ds045_trautwig2025_csf_canonical_and_site_audit"]
        if ds45.get("status") == "COMPUTED":
            self.assertTrue(ds45.get("canonical_compartment_positive_controls_passed"))
            self.assertTrue(ds45.get("multicenter_site_imbalance_verified"))
            self.assertEqual(ds45["cohort2_dia_multicenter_n"], 259)
            self.assertEqual(ds45["cohort2_dia_site_by_diagnosis"]["UMilan"].get("Control", 0), 0)
            self.assertEqual(ds45["cohort2_dia_site_by_diagnosis"]["MGH"].get("sALS", 0), 0)
        vloc = r34.get("local_valor_mmc2_x_trautwig_bifurcation_audit", {})
        if vloc.get("status") == "COMPUTED":
            self.assertEqual(vloc["valor_day113_n_padj_lt_0_05"], 51)
            self.assertEqual(vloc["valor_day113_n_padj_lt_0_10"], 56)
            corrs = vloc["valor_x_trautwig_uniprot_correlations"]
            self.assertGreater(corrs["valor_non_ig49_vs_tmt_sporadic_ctrl"]["pearson_r"], 0.70)
            self.assertGreater(corrs["valor_non_ig49_vs_tmt_c9_ctrl"]["pearson_r"], 0.65)
            self.assertGreater(corrs["valor_non_ig49_vs_dia_als_ctrl"]["pearson_r"], 0.80)

        v2125_banned = (
            "Trautwig TMT is null",
            "immunodepleted TMT",
            "oppose immunodepletion",
            "0.0% in historical EMPOWER",
            "0.0% EMPOWER",
            "Essen/Ulm/Dresden",
            "51% of adult SMA",
            "floor-free ATEND",
            "sham-LP",
            "PLASMA_16<=0",
            "+3.03x ELISA",
            "z = +5.426",
            "z=+5.426",
            "nusinophages",
            "STOP-ALS",
            "campaign_stop_als",
            "serendipity_lightbulb_log",
            "60.0% (p=0.0023)",
            "33/55 (p=0.0023)",
        )
        for bad in v2125_banned:
            self.assertNotIn(bad, raw_txt, f"RUN-P4-034 JSON contains banned phrase {bad!r}")
        self.assertNotIn("84.0%", raw_txt, "RUN-P4-034 JSON contains false decimal precision 84.0% on 186/222")

        # 2. Citation lock v2.12.5 + trials ledger 258-to-258 bijection + SCHEMAS.md 80/88/131/258/283 parity
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        ver_t = tuple(int(x) for x in str(lk.get("schema_version", "0.0.0")).split("."))
        self.assertGreaterEqual(ver_t, (2, 12, 5))
        self.assertGreaterEqual(len(lk.get("pmids", {})), 1076)
        self.assertGreaterEqual(len(lk.get("dois", {})), 946)
        self.assertGreaterEqual(len(lk.get("ncts", {})), 258)
        for pid in (
            "31903607", "33106369", "36129998", "36894607", "37543540", "38750052",
            "40085221", "40375307", "41174958", "41369146", "41661214", "41850233",
            "42235092", "42534524",
        ):
            self.assertIn(pid, lk["pmids"], f"Missing locked PMID:{pid}")
            self.assertFalse(lk["pmids"][pid].get("retracted", False))
            self.assertTrue(str(lk["pmids"][pid].get("doi") or "").strip(), f"PMID:{pid} missing DOI")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lk.get("ncts", {})))
        self.assertEqual(tr_by_id["NCT02193074"]["overall_status"], "TERMINATED")
        self.assertEqual(tr_by_id["NCT02193074"]["enrollment"], "122")
        self.assertEqual(tr_by_id["NCT02193074"]["trial_role"], "PORTFOLIO_BENCHMARK_OR_HISTORY")
        self.assertEqual(tr_by_id["NCT02193074"]["affected_eals_ids"], "EALS-001;EALS-002;EALS-006")
        self.assertEqual(tr_by_id["NCT02292537"]["overall_status"], "COMPLETED")
        self.assertEqual(tr_by_id["NCT02292537"]["enrollment"], "126")
        self.assertEqual(tr_by_id["NCT02292537"]["trial_role"], "PORTFOLIO_BENCHMARK_OR_HISTORY")
        self.assertEqual(tr_by_id["NCT02292537"]["affected_eals_ids"], "EALS-001;EALS-002;EALS-006")
        self.assertEqual(tr_by_id["NCT02623699"]["enrollment"], "176")
        self.assertEqual(tr_by_id["NCT03070119"]["enrollment"], "139")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        m_runs = re.search(r"`(\d+)` core computational", sch_txt)
        self.assertIsNotNone(m_runs)
        self.assertGreaterEqual(int(m_runs.group(1)), 80)
        m_pipe = re.search(r"`(\d+)`-pipeline", sch_txt)
        self.assertIsNotNone(m_pipe)
        self.assertGreaterEqual(int(m_pipe.group(1)), 88)
        m_upd = re.search(r"`(\d+)` rows: `UPD-\*`", sch_txt)
        self.assertIsNotNone(m_upd)
        self.assertGreaterEqual(int(m_upd.group(1)), 131)
        m_tr = re.search(r"`(\d+)` rows; `(\d+)` total trials", sch_txt)
        self.assertIsNotNone(m_tr)
        self.assertGreaterEqual(int(m_tr.group(1)), 258)
        self.assertGreaterEqual(int(m_tr.group(2)), 283)

        # 3. Portfolio & Living Research Log parity (0 new candidates; zero banned phrases)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 58)
        for acc_id, req_tok in (
            ("EALS-001", "t_pred=+4.136"),
            ("EALS-002", "NCT02193074"),
            ("EALS-006", "NCT02292537"),
            ("EALS-017", "r=+0.7369"),
            ("EALS-030", "PMID:42534524"),
        ):
            anc = port_by_acc[acc_id]["key_quantitative_anchor"]
            self.assertIn(req_tok, anc, f"{acc_id} anchor missing v2.12.5 token {req_tok!r}")
            for bad in v2125_banned:
                self.assertNotIn(bad, anc, f"{acc_id} anchor contains banned phrase {bad!r}")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        for uid in ("UPD-2026-12-15-01", "UPD-2026-12-15-02"):
            self.assertIn(uid, lu_by_id)
            body = lu_by_id[uid]["new_evidence_or_revision"]
            for bad in (*v2125_banned, "->"):
                self.assertNotIn(bad, body, f"{uid} contains banned phrase {bad!r}")
        self.assertIn("t_pred=+4.136", lu_by_id["UPD-2026-12-15-01"]["new_evidence_or_revision"])
        self.assertIn("PMID:42534524", lu_by_id["UPD-2026-12-15-02"]["primary_sources"])

        # 4. Compiled Explorer & standalone monographs parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"\b(?:28[3-9]|29\d|[3-9]\d\d) Verified Clinical Trials")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[5-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v2125_banned:
            self.assertNotIn(bad, html_editorial, f"Compiled docs/index.html contains banned phrase {bad!r}")
        mono_dir = html_path.parent / "monographs"
        for m_id, m_tok in (
            ("EALS-001", "t_pred=+4.136"),
            ("EALS-002", "PMID:41661214"),
            ("EALS-006", "NCT02193074"),
            ("EALS-030", "PMID:42534524"),
        ):
            if (mono_dir / f"{m_id}.html").is_file():
                m_txt = (mono_dir / f"{m_id}.html").read_text(encoding="utf-8")
                self.assertIn(m_tok, m_txt, f"{m_id}.html missing synced v2.12.5 token {m_tok!r}")
                for bad in v2125_banned:
                    self.assertNotIn(bad, m_txt, f"{m_id}.html contains banned phrase {bad!r}")
        ds_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        blob17 = json.dumps(ds_map["EALS-017"])
        for tok in ("PMID:41850233", "PMID:40085221", "r=+0.7369"):
            self.assertIn(tok, blob17, f"EALS-017 missing synced v2.12.5 token {tok!r}")

    def test_v2126_donor_overlap_qc_and_target_a_option1_gates(self) -> None:
        """v2.12.6 Option 1 + Overlap/QC/NMJ sync (UPD-2026-12-15-03..04, RUN-P4-035, EALS-007/018/053/055)."""
        import csv
        import json
        import re

        # 1. RUN-P4-035 JSON (LF-only, dynamic controls & benchmarks, zero raw oligo sequences, Tier-A verified)
        r35_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_035_v2126_donor_overlap_qc_and_target_a_eval.json"
        self.assertTrue(r35_fp.is_file(), f"Missing {r35_fp}")
        raw_bytes = r35_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-035 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-035")
        r35 = json.loads(raw_txt)
        self.assertTrue(r35.get("controls_passed"))
        self.assertTrue(r35.get("published_benchmark_passed"))

        yres = r35.get("tier_a_yadav_2023_verification", {})
        self.assertEqual(yres.get("n_nuclei"), 55289)
        self.assertEqual(yres.get("n_lineages"), 12)
        self.assertEqual(yres.get("pericytes_n"), 145)
        self.assertGreater(yres["pooled_mn_microglial_soup_firewall"]["mn_to_microglia_AIF1_pct"], 30.0)
        self.assertGreater(yres["igfbp7_all11_non_mn_umi_share_pct"]["Pericytes"], 3.5)

        edny = r35.get("tier_a_edinburgh_and_nygc_verification", {})
        self.assertTrue(edny.get("edinburgh_SD004_16_verified"))
        self.assertTrue(edny.get("nygc_NEUDM397JGD_verified"))
        cerv = edny["nygc_spinal_hc3_firewalls"]["Spinal_Cord_Cervical"]
        lumb = edny["nygc_spinal_hc3_firewalls"]["Spinal_Cord_Lumbar"]
        self.assertLess(cerv["STMN2_plus_AHS_hc3"]["p_hc3"], 1e-4)
        self.assertLess(lumb["STMN2_plus_AHS_hc3"]["p_hc3"], 1e-7)
        self.assertGreater(cerv["BSG_plus_AHS_CLDN5_only_hc3"]["p_hc3"], 0.25)
        self.assertLess(cerv["BSG_plus_AHS_PLP1_only_hc3"]["p_hc3"], 0.005)
        self.assertGreater(lumb["pearson_r_IGFBP7_COL1A2"], 0.55)

        v2126_banned = (
            "STOP-ALS",
            "campaign_stop_als",
            "serendipity_lightbulb_log",
            "PMID:31304791",
            "NCT06078553",
            "failed 0/5 trials",
            "NYGC Visium lumbar ventral horn (GSE330224",
            "NYGC lumbar spinal microglia (GSE330130",
            "GSE330130 lumbar spinal cord snRNA [22 donors",
        )
        for bad in v2126_banned:
            self.assertNotIn(bad, raw_txt, f"RUN-P4-035 JSON contains banned token {bad!r}")

        # 2. Cohort overlap map 19-cluster sync (SD004/16 & NEUDM397JGD across all 3 clusters)
        with (ROOT / "registries" / "cohort_overlap_map.csv").open(encoding="utf-8-sig") as fh:
            ovl_by_id = {r["overlap_group_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(len(ovl_by_id), 19)
        self.assertIn("SD004/16", ovl_by_id["OVL_BARRETTO_LSC_MTC"]["donor_accounting_and_anti_pseudoreplication_rule"])
        self.assertIn("NEUDM397JGD", ovl_by_id["OVL_BARRETTO_LSC_MTC"]["donor_accounting_and_anti_pseudoreplication_rule"])
        self.assertIn("SD004/16", ovl_by_id["OVL_EDINBURGH_SNRNA"]["donor_accounting_and_anti_pseudoreplication_rule"])
        self.assertIn("NEUDM397JGD", ovl_by_id["OVL_NYGC_POSTMORTEM"]["donor_accounting_and_anti_pseudoreplication_rule"])

        # 3. Citation lock v2.12.6 + trials ledger 267-to-267 bijection + SCHEMAS.md 81/89/133/267/292 parity
        lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8-sig"))
        ver_t = tuple(int(x) for x in str(lk.get("schema_version", "0.0.0")).split("."))
        self.assertGreaterEqual(ver_t, (2, 12, 6))
        self.assertGreaterEqual(len(lk.get("pmids", {})), 1091)
        self.assertGreaterEqual(len(lk.get("dois", {})), 961)
        self.assertGreaterEqual(len(lk.get("ncts", {})), 267)
        for pid in (
            "1271053", "11090982", "16478798", "19029516", "23469062",
            "26982815", "28139349", "31081694", "32969758", "38507469",
            "39079071", "39651850", "40818473", "40944442", "42153453",
        ):
            self.assertIn(pid, lk["pmids"], f"Missing locked PMID:{pid}")
            self.assertFalse(lk["pmids"][pid].get("retracted", False))
            self.assertTrue(str(lk["pmids"][pid].get("doi") or "").strip(), f"PMID:{pid} missing DOI")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lk.get("ncts", {})))
        self.assertEqual(tr_by_id["NCT06441682"]["overall_status"], "TERMINATED")
        self.assertEqual(tr_by_id["NCT06441682"]["enrollment"], "60")
        self.assertEqual(tr_by_id["NCT04944784"]["overall_status"], "TERMINATED")
        self.assertEqual(tr_by_id["NCT04944784"]["has_results"], "true")
        self.assertEqual(tr_by_id["NCT05156320"]["overall_status"], "COMPLETED")
        self.assertEqual(tr_by_id["NCT05156320"]["indication_scope"], "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")
        self.assertEqual(tr_by_id["NCT02496767"]["indication_scope"], "ALS_CLINICAL")
        self.assertEqual(tr_by_id["NCT07287982"]["indication_scope"], "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")
        self.assertEqual(tr_by_id["NCT05794139"]["indication_scope"], "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[1-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:3[5-9]|[4-9]\d)")
        self.assertRegex(sch_txt, r"`(?:89|9\d|1\d\d)`-pipeline")
        self.assertRegex(sch_txt, r"`(?:13[3-9]|1[4-9]\d)` rows: `UPD-\*`")
        m_tr = re.search(r"`(\d+)` rows; `(\d+)` total trials", sch_txt)
        self.assertIsNotNone(m_tr, "SCHEMAS.md missing ClinicalTrials.gov ledger count")
        self.assertGreaterEqual(int(m_tr.group(1)), 267)
        self.assertGreaterEqual(int(m_tr.group(2)), 292)

        # 4. Portfolio & Living Research Log parity (0 new candidates; zero banned tokens)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 58)
        for acc_id, req_tok in (
            ("EALS-002", "+AIF1+HBB+SNAP25"),
            ("EALS-007", "SD004/16"),
            ("EALS-018", "n=20 unique LSC donors"),
            ("EALS-022", "rho=-0.8369"),
            ("EALS-053", "30.96%"),
            ("EALS-055", "Barretto Visium lumbar ventral horn (GSE330224"),
        ):
            anc = port_by_acc[acc_id]["key_quantitative_anchor"]
            self.assertIn(req_tok, anc, f"{acc_id} anchor missing v2.12.6 token {req_tok!r}")
            for bad in v2126_banned:
                self.assertNotIn(bad, anc, f"{acc_id} anchor contains banned token {bad!r}")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        for uid in ("UPD-2026-12-15-03", "UPD-2026-12-15-04"):
            self.assertIn(uid, lu_by_id)
            body = lu_by_id[uid]["new_evidence_or_revision"]
            for bad in (*v2126_banned, "->"):
                self.assertNotIn(bad, body, f"{uid} contains banned token {bad!r}")
        self.assertIn("SD004/16", lu_by_id["UPD-2026-12-15-03"]["new_evidence_or_revision"])
        self.assertIn("n=156 pediatric age 2-12", lu_by_id["UPD-2026-12-15-04"]["new_evidence_or_revision"])
        self.assertIn("NCT06441682", lu_by_id["UPD-2026-12-15-04"]["primary_sources"])
        self.assertIn("PMID:40818473", lu_by_id["UPD-2026-12-15-04"]["primary_sources"])

        # 5. Compiled Explorer & standalone monographs parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"\b(?:29[2-9]|[3-9]\d\d) Verified Clinical Trials")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[6-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v2126_banned:
            self.assertNotIn(bad, html_editorial, f"Compiled docs/index.html contains banned token {bad!r}")
        mono_dir = html_path.parent / "monographs"
        if (mono_dir / "EALS-001.html").is_file():
            m01 = (mono_dir / "EALS-001.html").read_text(encoding="utf-8")
            for tok in ("30.96% microglial AIF1 soup", "SD004/16", "NEUDM397JGD"):
                self.assertIn(tok, m01, f"EALS-001.html missing synced v2.12.6 token {tok!r}")
        if (mono_dir / "EALS-002.html").is_file():
            m02 = (mono_dir / "EALS-002.html").read_text(encoding="utf-8")
            for tok in ("+AIF1+HBB+SNAP25", "3.51e-5", "SD004/16", "NEUDM397JGD"):
                self.assertIn(tok, m02, f"EALS-002.html missing synced v2.12.6 token {tok!r}")
        if (mono_dir / "EALS-007.html").is_file():
            m07 = (mono_dir / "EALS-007.html").read_text(encoding="utf-8")
            for tok in ("SD004/16", "NEUDM397JGD", "rho=-0.8369", "r=+0.6031"):
                self.assertIn(tok, m07, f"EALS-007.html missing synced v2.12.6 token {tok!r}")
        ds_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        for acc_id, tok in (
            ("EALS-002", "+AIF1+HBB+SNAP25"),
            ("EALS-018", "SD004/16"),
            ("EALS-022", "rho=-0.8369"),
            ("EALS-053", "30.96%"),
            ("EALS-055", "HNRNPA1-Neurite-KD"),
        ):
            blob = json.dumps(ds_map[acc_id])
            self.assertIn(tok, blob, f"{acc_id} DATA_SUM missing synced v2.12.6 token {tok!r}")

    def test_v2127_barretto_visium_attribution_sweep_gates(self) -> None:
        """v2.12.7 whole-surface Barretto GSE330224/GSE330130 attribution sweep & EV-LIV-005/008 OVL alignment."""
        import csv
        import json
        import re

        from phase4_gates import check_barretto_visium_attribution_parity

        # 1. RUN-P4-036 JSON (LF-only, dynamic flags, zero raw oligo sequences, Tier-A verified)
        r36_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_036_v2127_barretto_visium_projection_audit.json"
        self.assertTrue(r36_fp.is_file(), f"Missing {r36_fp}")
        raw_bytes = r36_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-036 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-036")
        r36 = json.loads(raw_txt)
        self.assertTrue(r36.get("controls_passed"))
        self.assertTrue(r36.get("published_benchmark_passed"))
        ta = r36.get("tier_a_cross_biobank_anchors", {})
        self.assertTrue(ta.get("edinburgh_SD004_16_verified"))
        self.assertEqual(ta.get("edinburgh_SD004_16_record", {}).get("region"), "BA44")
        self.assertTrue(ta.get("nygc_NEUDM397JGD_verified"))
        self.assertEqual(ta.get("nygc_NEUDM397JGD_library_count"), 7)
        inv = r36.get("barretto_attribution_sweep_inventory", {})
        self.assertEqual(inv.get("total_echoes_swept"), 12)
        self.assertEqual(sum(inv.get("closed_partition_by_surface", {}).values()), 12)
        san = r36.get("projection_sanitizer_verification", {})
        self.assertTrue(san.get("all_sanitizer_checks_passed"))
        self.assertTrue(san.get("frozen_ev_liv_005_projected_clean"))
        self.assertTrue(san.get("frozen_cand_l02_projected_clean"))
        self.assertEqual(san.get("public_prose_sanitizer_passed"), 7)
        self.assertEqual(san.get("evidence_resolver_sanitizer_passed"), 3)
        self.assertEqual(san.get("true_nygc_preservation_passed"), 4)

        # 2. Active registries: statistical_models_and_contrasts (EV-LIV-005 & EV-LIV-008), portfolio (EALS-054), updates, SCHEMAS
        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            st_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(st_by_id["EV-LIV-005"]["overlap_group_id"], "OVL_BARRETTO_LSC_MTC")
        self.assertEqual(st_by_id["EV-LIV-008"]["overlap_group_id"], "OVL_BARRETTO_LSC_MTC")
        self.assertTrue(
            st_by_id["EV-LIV-005"]["exact_contrast"].startswith("Barretto GSE330224 lumbar spinal cord Visium ventral horn CYFIP2"),
            f"EV-LIV-005 exact_contrast not aligned: {st_by_id['EV-LIV-005']['exact_contrast']!r}",
        )

        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("Barretto Visium lumbar ventral horn (GSE330224, -0.088, p=0.437)", port_by_acc["EALS-054"]["key_quantitative_anchor"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("UPD-2026-12-15-05", lu_by_id)
        self.assertEqual(lu_by_id["UPD-2026-12-15-05"]["release_tag"], "v2.12.7")
        self.assertIn("OVL_BARRETTO_LSC_MTC", lu_by_id["UPD-2026-12-15-05"]["new_evidence_or_revision"])

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[2-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:3[6-9]|[4-9]\d)")
        self.assertRegex(sch_txt, r"`(?:9\d|1\d\d)`-pipeline")
        self.assertRegex(sch_txt, r"`(?:13[4-9]|1[4-9]\d)` rows: `UPD-\*`")

        # 3. Whole-surface compiled HTML, monographs & active CSV Layer-1 gate (+ negative break-tests)
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[7-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        mono_dir = html_path.parent / "monographs"
        mono_paths = sorted(mono_dir.glob("*.html")) if mono_dir.is_dir() else []
        active_csvs = [
            ROOT / "registries" / "phase4_unified_portfolio.csv",
            ROOT / "registries" / "statistical_models_and_contrasts.csv",
            ROOT / "registries" / "living_evidence_updates.csv",
        ]
        self.assertEqual(
            check_barretto_visium_attribution_parity(html_txt, mono_paths, lbl="index.html", active_csv_paths=active_csvs),
            [],
        )
        # Negative break-tests: every retired Barretto-as-NYGC pattern must fail; true NYGC/Petrescu must pass
        for bad_sample in (
            "NYGC Visium lumbar ventral horn (n=24 ALS vs 8 Ctrl)",
            "NYGC lumbar Visium ventral horn (-0.719, q=0.0083)",
            "NYGC GSE330224 lumbar spinal cord Visium",
            "in non-overlapping NYGC Visium motor-cortex donors",
            "in NYGC lumbar spinal microglia (n=18 complete covariates / n=20 total)",
            "Barretto 2026 NYGC lumbar motor neurons (GSE330130)",
        ):
            self.assertTrue(
                check_barretto_visium_attribution_parity(bad_sample, lbl="synthetic_bad"),
                f"Negative test failed to flag {bad_sample!r}",
            )
        for good_sample in (
            "NYGC lumbar cord, ventral-horn Visium, sorted TDP-43-low L2/3 nuclei",
            "NYGC & Barretto Visium",
            "Petrescu 2026 spatial Visium (GSE313918, 19 NYGC donors including 13 also in Edinburgh)",
        ):
            self.assertEqual(
                check_barretto_visium_attribution_parity(good_sample, lbl="synthetic_good"),
                [],
                f"False positive on valid sample {good_sample!r}",
            )

        # 4. Direct parsed-JSON spot checks on EALS-055/056 DATA_EV, EALS-054/055 DATA_SUM, and UPD-2026-12-15-05 grammar
        dev_map = json.loads(re.search(r"^const DATA_EV = (.*);$", html_txt, re.M).group(1))
        dsum_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        dupd_list = json.loads(re.search(r"^const DATA_UPDATES = (\[.*\]);$", html_txt, re.M).group(1))
        ev55_blob = json.dumps(dev_map["EALS-055"])
        ev56_blob = json.dumps(dev_map["EALS-056"])
        self.assertIn("Barretto et al. 2026 (preprint) + Brown & Ma 2022", ev55_blob)
        self.assertIn("GSE330224", ev55_blob)
        self.assertIn("DOI:10.64898/2026.07.24.740361", ev55_blob)
        self.assertIn("Barretto Visium lumbar ventral horn", ev55_blob)
        self.assertNotIn("NYGC Visium", ev55_blob)
        self.assertIn("Barretto et al. 2026 (preprint) + NYGC ALS Consortium", ev56_blob)
        self.assertIn("DOI:10.64898/2026.07.24.740361", ev56_blob)
        self.assertIn("Barretto lumbar Visium ventral horn (GSE330224;", dsum_map["EALS-055"]["verdict"])
        self.assertIn("Barretto Visium lumbar ventral horn (GSE330224, -0.088, p=0.437)", json.dumps(dsum_map["EALS-054"]))
        upd05 = next(u for u in dupd_list if u["id"] == "UPD-2026-12-15-05")
        upd05_blob = json.dumps(upd05)
        for scar in ("aligns and", "with and", ",'s", " () "):
            self.assertNotIn(scar, upd05_blob, f"UPD-2026-12-15-05 rendered HTML contains grammar scar {scar!r}")

    def test_v2128_it_aso_factorial_and_splicing_qc_gates(self) -> None:
        """v2.12.8 Option 1 Living Log (13-trial / 8-drug IT-ASO calibration & TDP-43 cryptic-exon QC firewalls)."""
        import csv
        import json
        import re

        # 1. RUN-P4-037 JSON (LF-only, dynamic flags, zero raw oligo sequences, Brown 2022 + GENCODE + IT-ASO verified)
        r37_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_037_v2128_it_aso_factorial_and_splicing_qc_eval.json"
        self.assertTrue(r37_fp.is_file(), f"Missing {r37_fp}")
        raw_bytes = r37_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-037 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-037")
        r37 = json.loads(raw_txt)
        self.assertTrue(r37.get("controls_passed"))
        self.assertTrue(r37.get("published_benchmark_passed"))

        br = r37.get("brown2022_offby1_and_focal_events", {})
        self.assertEqual(br.get("n_rows_with_exon_coords"), 6423)
        self.assertEqual(br.get("n_rows_missing_plus1"), 6423)
        self.assertEqual(br.get("pct_missing_plus1"), 100.0)
        gc = r37.get("gencode_v46_focal_coordinates", {})
        self.assertEqual(gc.get("mane_select_genes_verified"), 7)
        self.assertEqual(gc.get("pde9a_catalytic_enst00000335512_8_exons"), 19)

        it = r37.get("interventional_it_aso_calibration", {})
        self.assertEqual(it.get("trial_matrix_scope", {}).get("n_total_trials_incl_biib078_ph1"), 13)
        self.assertEqual(it.get("trial_matrix_scope", {}).get("n_distinct_drugs"), 8)
        self.assertEqual(it.get("anchor_2_devote_steric_floor_non_extrapolated", {}).get("strict_rct_steric_neuro_sae", {}).get("count"), "0/263")
        self.assertEqual(it.get("anchor_2_devote_steric_floor_non_extrapolated", {}).get("pre_tolerant_open_label_adults_neuro_sae", {}).get("clopper_pearson_95_ub"), 0.14247)
        self.assertEqual(it.get("anchor_3_trough_cap_retraction_and_composite_sentinel", {}).get("biib080_115mg_q12w_harmonized_ann_mg_yr"), 498.3)

        # 2. Citation lock v2.12.8 & clinical_trials_ledger bijection (273+ CT.gov)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 12, 8))
        for pid in ("29091570", "29443664", "32640130", "35289316", "37095250", "38055260", "41287980", "41634391", "42026265"):
            self.assertIn(pid, lock["pmids"], f"Missing locked PMID:{pid}")
        for nct in ("NCT02519036", "NCT03186989", "NCT03342053", "NCT03761849", "NCT04089566", "NCT05032196"):
            self.assertIn(nct, lock["ncts"], f"Missing locked {nct}")

        # 3. Living updates & retired Cycle-5 error strings banned from new updates & rendered HTML
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        for uid in ("UPD-2026-12-15-06", "UPD-2026-12-15-07"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.12.8")
        v2128_banned = (
            "0/309 across 3 steric RCTs",
            "8.144e-16",
            "SSO-Mandatory",
            "GSE310722",
            "STMN2 (EALS-001)",
            "UNC13A (EALS-002)",
            "13 trials, 7 drugs",
        )
        for uid in ("UPD-2026-12-15-06", "UPD-2026-12-15-07"):
            blob = json.dumps(lu_by_id[uid])
            for bad in v2128_banned:
                self.assertNotIn(bad, blob, f"Retired error string {bad!r} leaked into {uid}")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[3-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:3[7-9]|[4-9]\d)")
        self.assertRegex(sch_txt, r"`(?:13[6-9]|1[4-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:27[3-9]|2[8-9]\d|3\d\d)` rows; `(?:29[8-9]|3\d\d)` total trials")

        # 4. Synced portfolio anchors, standalone monographs, SHARED_PLATFORM_PRIORS & DATA_SUM
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        for acc_id, tok in (
            ("EALS-001", "6,423/6,423"),
            ("EALS-002", "PMID:30643292"),
            ("EALS-006", "dispersed GRCh38 Intron-4"),
            ("EALS-017", "PMID:40865525"),
        ):
            anc = port_by_acc[acc_id]["key_quantitative_anchor"]
            self.assertIn(tok, anc, f"{acc_id} portfolio anchor missing synced v2.12.8 token {tok!r}")
            for bad in v2128_banned:
                self.assertNotIn(bad, anc, f"{acc_id} anchor contains retired string {bad!r}")

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:[8-9]|[1-9]\d)|1[3-9]\.\d+)\)")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v2128_banned:
            self.assertNotIn(bad, html_editorial, f"Retired error string {bad!r} leaked into compiled Explorer HTML")
        self.assertIn("13-Trial Interventional IT-ASO Spacing, DEVOTE Steric Bounds & Composite Sentinel", html_txt)
        mono_dir = html_path.parent / "monographs"
        for m_id in ("EALS-001", "EALS-002", "EALS-006"):
            if (mono_dir / f"{m_id}.html").is_file():
                m_txt = (mono_dir / f"{m_id}.html").read_text(encoding="utf-8")
                self.assertIn("13-Trial Interventional IT-ASO Spacing, DEVOTE Steric Bounds & Composite Sentinel", m_txt)
                for bad in v2128_banned:
                    self.assertNotIn(bad, m_txt, f"Retired error string {bad!r} leaked into {m_id}.html")
        dsum_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        self.assertIn("PMID:40865525", json.dumps(dsum_map["EALS-017"]))

    def test_v2129_empirical_qtl_and_audit_guardrails_gates(self) -> None:
        """v2.12.9 Option 1 Living Log (14q12/17q11.2 QTL/pQTL, Bio-AI calibration firewalls & Section 5 legal triad)."""
        import csv
        import json
        import re

        # 1. RUN-P4-038 JSON (LF-only, dynamic flags, zero raw oligo sequences, Tier-A & closed-form verified)
        r38_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_038_v2129_empirical_qtl_and_audit_guardrails_eval.json"
        self.assertTrue(r38_fp.is_file(), f"Missing {r38_fp}")
        raw_bytes = r38_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-038 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-038")
        r38 = json.loads(raw_txt)
        self.assertTrue(r38.get("controls_passed"))
        self.assertTrue(r38.get("published_benchmark_passed"))

        ct = r38.get("citation_and_trials_gate", {})
        self.assertTrue(ct.get("ctgov_ledger_bijection_ok"))
        self.assertEqual(ct.get("total_ctgov_ncts"), 273)

        cf = r38.get("closed_form_guardrail_verifications", {})
        self.assertEqual(cf.get("wingo2025_smr_ratio_exact_reconciliation", {}).get("sarm1_abs_diff"), 0.0)
        self.assertEqual(cf.get("wingo2025_smr_ratio_exact_reconciliation", {}).get("scfd1_abs_diff"), 0.0)
        pdb_2z0d = r38.get("tier_a_dataset_verifications", {}).get("DS_PDB_STRUCTURES", {}).get("DS_PDB_2Z0D", {})
        self.assertEqual(pdb_2z0d.get("atg4b_cterm_ge320_interface_residues"), 3)
        gencode_v46 = r38.get("tier_a_dataset_verifications", {}).get("DS_GENCODE_V46_COMP_GTF", {})
        self.assertEqual(gencode_v46.get("nek1_clcn3_bidirectional_boundary", {}).get("gene_span_boundary_bp"), 1)
        kalrn_blk = gencode_v46.get("kalrn_kalirin7_vs_kalirin12_cryptic_sparing", {})
        self.assertTrue(kalrn_blk.get("kalirin7_structurally_spared"))
        self.assertTrue(kalrn_blk.get("kalirin12_spans_cryptic_exon"))
        self.assertEqual(kalrn_blk.get("kalirin7_upstream_distance_bp"), 181242)

        # 2. Citation lock v2.12.9 & clinical_trials_ledger bijection (273+ CT.gov)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 12, 9))
        for pid in ("38514782", "37733863", "38718835", "39779956", "22612593", "21341745", "41120750", "41120751", "41917433", "41986690", "42789089"):
            self.assertIn(pid, lock["pmids"], f"Missing locked PMID:{pid}")

        # 3. Living updates & retired/banned error strings absent from v2.12.9 updates & rendered HTML
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        v2129_uids = ("UPD-2026-12-15-08", "UPD-2026-12-15-09", "UPD-2026-12-16-01", "UPD-2026-12-16-02")
        for excluded_uid in ("UPD-2026-12-15-10", "UPD-2026-12-15-11"):
            self.assertNotIn(excluded_uid, lu_by_id, f"Deferred update {excluded_uid} must not appear in v2.12.9")
        v2129_banned = (
            "21 CFR 300.50",
            "Wave 48",
            "Wave 49",
            "Wave 50",
            "Wave 51",
            "Wave 52",
            "Wave 53",
            "Cycle 6",
            "Cycle 7",
            "Kp,uu (0.10)",
            "CSF metabolomics MR",
            "reinforcing exclusion of L-Serine",
        )
        for uid in v2129_uids:
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.12.9")
            blob = json.dumps(lu_by_id[uid])
            for bad in v2129_banned:
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[4-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:3[8-9]|[4-9]\d)")
        self.assertRegex(sch_txt, r"`(?:14[0-9]|1[5-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:27[3-9]|2[8-9]\d|3\d\d)` rows; `(?:29[8-9]|3\d\d)` total trials")

        # 4. Atomic Section 5 Legal-Notice Triad across LICENSE-DATA.md, CITATION.cff, README.md & HTML footers
        lic_txt = (ROOT / "LICENSE-DATA.md").read_text(encoding="utf-8")
        cff_txt = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("Sections 3 to 5", lic_txt)
        self.assertIn("## 5. Google DeepMind HAI-DEF", lic_txt)
        self.assertIn("UPD-2026-12-16-02", lic_txt)
        self.assertIn(".cif`/PAE", lic_txt)
        self.assertNotIn("private Phase 22", lic_txt)
        self.assertIn("Sections 3-5", cff_txt)
        readme_fp = ROOT / "README.md"
        if (ROOT / "reports" / "github_pages" / "README.md").is_file():
            readme_fp = ROOT / "reports" / "github_pages" / "README.md"
        if readme_fp.is_file():
            rd_txt = readme_fp.read_text(encoding="utf-8")
            self.assertIn("Sections 3\u20135", rd_txt)
            self.assertIn("LICENSE-DATA.md` Section 5", rd_txt)
            self.assertRegex(rd_txt, r"`(?:14[0-9]|1[5-9]\d)`-entry Living Research Log")
        # Ensure zero returned AF3 .cif or PAE files are ever exported publicly
        pub_root = ROOT / "reports" / "github_pages"
        if pub_root.is_dir():
            leaked_af3 = [p.as_posix() for p in pub_root.rglob("*") if "af3_returned" in p.as_posix().lower() or "phase22c" in p.as_posix().lower()]
            self.assertEqual(leaked_af3, [], f"Non-commercial Phase 22C / AF3 files leaked to public export: {leaked_af3}")

        # 5. Synced portfolio anchors, standalone monographs & compiled HTML
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        for acc_id, tok in (
            ("EALS-002", "pSer62"),
            ("EALS-006", "1.82 \u00c5"),
            ("EALS-007", "216.8x"),
            ("EALS-014", "luminal SUN1"),
            ("EALS-015", "ARHGAP5"),
            ("EALS-017", "2.41e-68"),
            ("EALS-019", "PMID:22612593"),
            ("EALS-020", "PMID:21341745"),
            ("EALS-023", "35.12 \u00c5"),
            ("EALS-030", "2.54e-105"),
            ("EALS-031", "1.27e-11"),
            ("EALS-034", "33.3-38.3%"),
            ("EALS-035", "181.2 kb"),
            ("EALS-035", "DUET/TRAD"),
            ("EALS-044", "5.45e-54"),
            ("EALS-045", "1.41e-37"),
            ("EALS-053", "cross-docked"),
            ("EALS-055", "80.24%"),
            ("EALS-056", "4.08 \u00c5"),
            ("EALS-057", "88.9%"),
            ("EALS-058", "PWAS Z=-7.32"),
        ):
            self.assertIn(tok, port_by_acc[acc_id]["key_quantitative_anchor"], f"{acc_id} missing synced v2.12.9 token {tok!r}")
        self.assertNotIn("crystal inhibitor G150", port_by_acc["EALS-053"]["key_quantitative_anchor"])

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:9|1\d)|1[3-9]\.\d+)\)")
        self.assertIn("LICENSE-DATA.md Section 4", html_txt)
        self.assertIn("LICENSE-DATA.md Section 5", html_txt)
        self.assertNotIn("crystal inhibitor G150", html_txt)
        self.assertNotIn("spared O60229-4", html_txt)
        self.assertNotIn("O60229-4 1,663 aa", html_txt)
        mono_dir_chk = html_path.parent / "monographs"
        if mono_dir_chk.is_dir():
            for mf in sorted(mono_dir_chk.glob("*.html")):
                m_txt = mf.read_text(encoding="utf-8")
                self.assertNotIn("crystal inhibitor G150", m_txt, f"Retired G150 mislabel in {mf.name}")
                self.assertNotIn("spared O60229-4", m_txt, f"Retired O60229-4 mislabel in {mf.name}")
                self.assertNotIn("O60229-4 1,663 aa", m_txt, f"Retired O60229-4 mislabel in {mf.name}")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v2129_banned:
            self.assertNotIn(bad, html_editorial, f"Banned string {bad!r} leaked into compiled Explorer HTML")
        for uid in v2129_uids:
            self.assertIn(uid, html_txt, f"Missing {uid} in compiled Explorer HTML")
        self.assertNotIn("UPD-2026-12-15-10", html_txt)
        self.assertNotIn("UPD-2026-12-15-11", html_txt)
        mono_dir = html_path.parent / "monographs"
        if (mono_dir / "EALS-030.html").is_file():
            m30 = (mono_dir / "EALS-030.html").read_text(encoding="utf-8")
            self.assertIn("2.54e-105", m30)
            self.assertIn("LICENSE-DATA.md Section 5", m30)
            self.assertNotIn("pending Synapse weights", m30)
        for mid, mtok in (
            ("EALS-002", "pSer62"),
            ("EALS-006", "TIGYGD"),
            ("EALS-007", "216.8x"),
            ("EALS-031", "1.27e-11"),
        ):
            if (mono_dir / f"{mid}.html").is_file():
                self.assertIn(mtok, (mono_dir / f"{mid}.html").read_text(encoding="utf-8"), f"{mid}.html missing {mtok!r}")

    def test_v21210_paralog_trial_peptidomics_splicing_gates(self) -> None:
        """v2.12.10 gates: RUN-P4-039 LF-only/dataset parity, 277-NCT bijection, UPD-2026-12-16-03..07 & zero internal leaks."""
        import csv
        import json
        import re
        # 1. RUN-P4-039 output JSON parity & LF-only biosecurity check
        r39_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_039_v21210_paralog_trial_peptidomics_splicing_eval.json"
        self.assertTrue(r39_fp.is_file(), f"Missing RUN-P4-039 JSON: {r39_fp}")
        raw_bytes = r39_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-039 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-039")
        r39 = json.loads(raw_txt)
        self.assertTrue(r39.get("controls_passed"))
        self.assertTrue(r39.get("published_benchmark_passed"))

        ct = r39.get("citation_and_trials_gate", {})
        self.assertTrue(ct.get("ctgov_ledger_bijection_ok"))
        self.assertGreaterEqual(ct.get("total_pmids", 0), 1136)
        self.assertGreaterEqual(ct.get("total_dois", 0), 1006)
        self.assertGreaterEqual(ct.get("total_ctgov_ncts", 0), 277)

        ds = r39.get("primary_dataset_verifications", {})
        self.assertEqual(ds.get("DS_PDB_7CR2", {}).get("fbx_chainA_contacts_4p5A_count"), 11)
        self.assertTrue(ds.get("DS_PDB_7CR2", {}).get("cross_subunit_B_ILE300_present"))
        self.assertEqual(ds.get("DS_GENCODE_V46_GTF", {}).get("kif5a_mane_exon27_interval", {}).get("width_bp"), 28)
        self.assertAlmostEqual(ds.get("DS_GSE190442_YADAV", {}).get("non_mn_neuron_sort1_over_igf2r_plus_lrp1_ratio", 0.0), 0.5774, places=3)
        self.assertAlmostEqual(ds.get("DS_GSE190442_YADAV", {}).get("oligo_sort1_umi_share_excl_mn_pct", 0.0), 82.90, places=1)
        self.assertEqual(ds.get("DS_CRYPTIC", {}).get("total_junction_rows"), 7033)

        cf = r39.get("closed_form_guardrail_verifications", {})
        self.assertEqual(cf.get("npc_62node_decoupled_partition", {}).get("total_nodes"), 62)
        self.assertAlmostEqual(cf.get("syk_zap70_chembl_pooling", {}).get("ic50_over_kd_ki_inflation_x", 0.0), 4.81, places=2)
        self.assertAlmostEqual(cf.get("pxd062419_axonal_bond_dedup", {}).get("clopper_pearson_0_of_16_ub_pct", 0.0), 20.59, places=2)
        self.assertAlmostEqual(cf.get("healey_platform_biostatistics", {}).get("regf_120_vs_240mg_p", 0.0), 0.6604, places=4)
        self.assertEqual(cf.get("infront3_wk96_attrition_and_cdr", {}).get("cdr_ftld_sb_wk96_diff"), 1.509)
        self.assertAlmostEqual(cf.get("risdiplam_evrysdi_5mg_qd_unbound_margin", {}).get("c_avg_unbound_nM", 0.0), 23.63, places=2)
        self.assertAlmostEqual(cf.get("pan2_high_baseline_ceiling_normalization", {}).get("normalized_pct_of_max_rescue", 0.0), 94.85, places=1)

        # 2. Citation lock v2.12.10 & exact 277-to-277 CT.gov bijection
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 12, 10))
        for pid in (
            "24240615", "26370502", "26883171", "30728453", "31285604", "31636429",
            "31767681", "32203494", "33044808", "34115105", "36059459", "36163383",
            "36651622", "38429943", "38554107", "39389991", "40343270", "41225259",
            "41486180", "41559416", "41739645", "41787388", "42207242", "42709471",
            "42904859",
        ):
            self.assertIn(pid, lock["pmids"], f"Missing v2.12.10 locked PMID:{pid}")
        for nct in ("NCT03491462", "NCT03666988", "NCT03945279", "NCT05111249"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.12.10 locked {nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            ct_ncts = {r["nct_id"] for r in csv.DictReader(fh)}
        self.assertEqual(ct_ncts, set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        self.assertGreaterEqual(len(ct_ncts), 277)

        # 3. Living Research Log v2.12.10 entries & zero retired/internal leak strings
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        v21210_uids = (
            "UPD-2026-12-16-03",
            "UPD-2026-12-16-04",
            "UPD-2026-12-16-05",
            "UPD-2026-12-16-06",
            "UPD-2026-12-16-07",
        )
        v21210_banned = (
            "Campaign STOP-ALS",
            "Wave 54",
            "Wave 55",
            "Wave 56",
            "Wave 57",
            "Wave 58",
            "Wave 59",
            "Wave 60",
            "Wave 61",
            "Wave 62",
            "Cycle 8",
            "Cycle 9",
            "Cycle 10",
            "EXT-24",
            "EXT-25",
            "PMID:36752105",
            "PMID:40772748",
            "74.2% (46/62)",
            "1917-1982",
            "0 immutable SMARTS",
            "ULR_SMN_CY",
            "Marquez 2023",
            "W40-QC-1",
            "21 CFR 300.50",
        )
        for uid in v21210_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.12.10")
            blob = json.dumps(lu_by_id[uid])
            for bad in (*v21210_banned, "novel_exon_skip", "donor_TIC", "C_avg,u"):
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[5-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:39|[4-9]\d)")
        self.assertRegex(sch_txt, r"`(?:14[5-9]|1[5-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:27[7-9]|2[8-9]\d|3\d\d)` rows; `(?:30[2-9]|3[1-9]\d)` total trials")

        # 4. Synced portfolio anchors, compiled HTML, README & monographs
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        for acc_id, tok in (
            ("EALS-001", "23.63 nM"),
            ("EALS-002", "MAP1B:747"),
            ("EALS-006", "Ile300"),
            ("EALS-009", "0.6604"),
            ("EALS-014", "20/62"),
            ("EALS-017", "PMID:42934864"),
            ("EALS-020", "4.81x"),
            ("EALS-021", "NCT03491462"),
            ("EALS-024", "97.87%"),
            ("EALS-030", "S209C"),
            ("EALS-047", "1.685"),
            ("EALS-053", "6PEN"),
            ("EALS-056", "4Y00"),
            ("EALS-057", "57,582,602"),
            ("EALS-058", "NCT03666988"),
        ):
            self.assertIn(tok, port_by_acc[acc_id]["key_quantitative_anchor"], f"{acc_id} missing synced v2.12.10 token {tok!r}")

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:1[0-9]|[2-9]\d)|1[3-9]\.\d+)\)")
        for uid in v21210_uids:
            self.assertIn(uid, html_txt, f"Missing {uid} in compiled Explorer HTML")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v21210_banned:
            self.assertNotIn(bad, html_editorial, f"Banned string {bad!r} leaked into compiled Explorer HTML")
        readme_fp = ROOT / "reports" / "github_pages" / "README.md"
        if not readme_fp.is_file():
            readme_fp = ROOT / "README.md"
        if readme_fp.is_file():
            rd_txt = readme_fp.read_text(encoding="utf-8")
            self.assertRegex(rd_txt, r"`(?:14[5-9]|1[5-9]\d)`-entry Living Research Log")
            self.assertRegex(rd_txt, r"(?:27[7-9]|2[8-9]\d|3\d\d) verified ClinicalTrials\.gov records")
            self.assertRegex(rd_txt, r"(?:30[2-9]|3[1-9]\d) (?:verified studies total|registry records)")

    def test_v21211_exploratory_tools_calibration_gates(self) -> None:
        """v2.12.11 gates: RUN-P4-040 LF-only/Tier-A parity, lock v2.12.11, UPD-2026-12-16-08..10 & zero internal/cache leaks."""
        import csv
        import json
        import re

        # 1. RUN-P4-040 output JSON parity, LF-only & zero raw sequence biosecurity check
        r40_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_040_v21211_exploratory_tools_calibration_eval.json"
        self.assertTrue(r40_fp.is_file(), f"Missing RUN-P4-040 JSON: {r40_fp}")
        raw_bytes = r40_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-040 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-040")
        r40 = json.loads(raw_txt)
        self.assertTrue(r40.get("controls_passed"))
        self.assertTrue(r40.get("published_benchmark_passed"))

        ct = r40.get("citation_and_trials_gate", {})
        self.assertTrue(ct.get("ctgov_ledger_bijection_ok"))
        self.assertGreaterEqual(ct.get("total_pmids", 0), 1152)
        self.assertGreaterEqual(ct.get("total_dois", 0), 1024)
        self.assertGreaterEqual(ct.get("total_ctgov_ncts", 0), 277)

        gc = r40.get("primary_dataset_verifications", {}).get("DS_GENCODE_V46_COMP_GTF", {})
        self.assertTrue(gc.get("rs739439_dual_sarm1_slc46a1_overlap"))
        self.assertEqual(gc.get("cfl1_rs1939212_to_gtex_top_rs2308217_bp"), 28558)
        self.assertEqual(gc.get("mobp_rs631312_to_gtex_top_rs1768149_bp"), 1388)

        cal = r40.get("calibration_and_statistical_verifications", {})
        self.assertAlmostEqual(cal.get("swissadme_three_way_matched_n17", {}).get("swiss_native_binary_bbb", {}).get("auroc", 0.0), 0.8000, places=3)
        self.assertAlmostEqual(cal.get("swissadme_three_way_matched_n17", {}).get("swiss_custom_ordinal_bbb_plus_nonpgp", {}).get("auroc", 0.0), 0.9214, places=3)
        self.assertAlmostEqual(cal.get("swissadme_three_way_non_tdc_n11", {}).get("swiss_custom_ordinal_bbb_plus_nonpgp", {}).get("auroc", 0.0), 1.0, places=3)
        self.assertEqual(cal.get("swissadme_three_way_matched_n17", {}).get("swiss_bbb_fp"), 0)
        self.assertGreaterEqual(cal.get("tool_calibration_registry", {}).get("total_registered_tools_cumulative_v2129_to_v21211", 0), 27)
        self.assertEqual(cal.get("tool_calibration_registry", {}).get("v21211_scorecard_distinct_tools"), 25)
        self.assertEqual(cal.get("tool_calibration_registry", {}).get("v21211_scorecard_rows_gencc_clingen_paired"), 24)

        # 2. Citation lock v2.12.11 & 277-to-277 CT.gov bijection
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 12, 11))
        for pid in (
            "24297251", "26014595", "28256516", "29420694", "30661751",
            "32228266", "32913098", "33749993", "35507016", "36305825",
            "36424442", "36624666", "36778668", "39470701", "40133787",
            "40425816",
        ):
            self.assertIn(pid, lock["pmids"], f"Missing v2.12.11 locked PMID:{pid}")
        self.assertIn("10.1101/2025.04.14.648850", lock["dois"], "Missing v2.12.11 C2S-Scale preprint DOI")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            ct_ncts = {r["nct_id"] for r in csv.DictReader(fh)}
        self.assertEqual(ct_ncts, set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")

        # 3. Living Research Log v2.12.11 entries & zero internal/retired leaks
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        v21211_uids = (
            "UPD-2026-12-16-08",
            "UPD-2026-12-16-09",
            "UPD-2026-12-16-10",
        )
        v21211_banned = (
            "Phase 23",
            "WS1",
            "WS2",
            "WS3A",
            "WS3B",
            "WS3C",
            "CP-0",
            "ASSIGN-PHASE23",
            "independent CORUM curation for CFAP410-NEK1",
            "all prostate",
            "PMID:36744505",
            "0/5 ALS drugs",
            "unmeasured null",
            "motor_neurons",
            "hu.MAP 3.0 (PMID:33973408)",
            "corroborates donor loss (0.075",
            "RUN-P4-038 for current",
        )
        for uid in v21211_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.12.11")
            blob = json.dumps(lu_by_id[uid])
            for bad in v21211_banned + ("Brain_Cortex",):
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")

        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[6-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"RUN-P4-0(?:4\d|[5-9]\d)")
        self.assertRegex(sch_txt, r"`(?:14[8-9]|1[5-9]\d)` rows: `UPD-\*`")

        # 4. Synced portfolio anchors, compiled Explorer HTML, monographs & zero private cache export
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        for acc_id, tok in (
            ("EALS-001", "PMID:24297251"),
            ("EALS-002", "MAPK10/MAPK3"),
            ("EALS-006", "human motor neurons"),
            ("EALS-007", "1.21e-36"),
            ("EALS-019", "PMID:28256516"),
            ("EALS-020", "pAct [-log10 M] = 7.85"),
            ("EALS-023", "TCS=0.525"),
            ("EALS-030", "PMID:32228266"),
            ("EALS-031", "10.1101/2025.04.14.648850"),
            ("EALS-045", "28,558 bp"),
            ("EALS-055", "DEE65"),
            ("EALS-057", "huMAP3_02277.1"),
        ):
            self.assertIn(tok, port_by_acc[acc_id]["key_quantitative_anchor"], f"{acc_id} missing synced v2.12.11 token {tok!r}")

        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.(?:12\.(?:1[1-9]|[2-9]\d)|1[3-9]\.\d+)\)")
        for uid in v21211_uids:
            self.assertIn(uid, html_txt, f"Missing {uid} in compiled Explorer HTML")
        from phase4_gates import strip_structured_trial_blobs

        html_editorial = strip_structured_trial_blobs(html_txt)
        for bad in v21211_banned:
            self.assertNotIn(bad, html_editorial, f"Banned string {bad!r} leaked into compiled Explorer HTML")

        mono_dir = html_path.parent / "monographs"
        for mid, mtok in (
            ("EALS-002", "MAPK10/MAPK3"),
            ("EALS-006", "human motor neurons"),
            ("EALS-007", "1.21e-36"),
            ("EALS-030", "PMID:32228266"),
        ):
            if (mono_dir / f"{mid}.html").is_file():
                self.assertIn(mtok, (mono_dir / f"{mid}.html").read_text(encoding="utf-8"), f"{mid}.html missing {mtok!r}")

        pub_root = ROOT / "reports" / "github_pages"
        if pub_root.is_dir():
            self.assertFalse((pub_root / "work" / "phase23_exploratory_tools_pilot").exists(), "Private Phase 23 directory leaked into reports/github_pages!")
            rd_txt = (pub_root / "README.md").read_text(encoding="utf-8")
            self.assertRegex(rd_txt, r"`(?:14[8-9]|1[5-9]\d)`-entry Living Research Log")

    def test_v2130_kcnma1_and_orbital_resilience_gates(self) -> None:
        """v2.13.0 Option-2 gates: EALS-059 (KCNMA1, L07), DS_PDB_KCNMA1 (9JO3), RUN-P4-041 & UPD-2026-12-16-11..12."""
        import csv
        import json
        import re

        # 1. RUN-P4-041 JSON (LF-only, dynamic controls & benchmarks, zero raw >=15-nt oligo leaks)
        r41_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_041_v2130_kcnma1_and_orbital_pillars_eval.json"
        self.assertTrue(r41_fp.is_file(), f"Missing RUN-P4-041 JSON: {r41_fp}")
        raw_bytes = r41_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-041 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-041")
        r41 = json.loads(raw_txt)
        self.assertTrue(r41.get("controls_passed"))
        self.assertTrue(r41.get("published_benchmark_passed"))

        pdb9 = r41.get("pdb_9jo3_audit", {})
        self.assertEqual(pdb9.get("ligand_n_atoms_chain_A"), 23)
        self.assertEqual(pdb9.get("chain_A_polar_nos_le_3p5A"), [])
        self.assertAlmostEqual(pdb9.get("tetramer_min_dist_to_auth_ASP369_Q12791_D434_A", 0.0), 53.015, places=2)
        self.assertAlmostEqual(pdb9.get("tetramer_min_dist_to_auth_ASN988_Q12791_N1053_A", 0.0), 59.260, places=2)
        syt7 = r41.get("gencode_v46_audit", {}).get("syt7_mane_enst00000539008", {})
        self.assertEqual(syt7.get("ce_len_nt"), 91)
        self.assertEqual(syt7.get("ptc_nt_0based_start"), 306)
        self.assertEqual(syt7.get("ptc_codon_1based"), 103)
        self.assertEqual(syt7.get("ptc_dist_upstream_last_ejc_nt"), 1741)
        self.assertEqual(syt7.get("ptc_dist_3prime_to_last_ejc_nt"), 1738)
        bryce = r41.get("bryce_smith_2025_kcnma1_ale", {})
        self.assertEqual(bryce.get("n_proximal_cohorts"), 4)
        gn = r41.get("gnomad_v41_audit", {}).get("genes", {})
        self.assertAlmostEqual(gn.get("KCNMA1", {}).get("lof_oe_ci_upper", 0.0), 0.331, places=3)
        gn411 = r41.get("gnomad_v411_live_kcnma1", {})
        self.assertAlmostEqual(float(gn411.get("loeuf", 0.0)), 0.2824, places=3)
        self.assertAlmostEqual(float(gn411.get("mis_z", 0.0)), 7.695, places=2)

        # 2. Citation lock v2.13.0, CT.gov bijection & DS_PDB_KCNMA1 manifest lock
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 13, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1165)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1037)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 278)
        for pid in (
            "12481191", "12814959", "15502007", "22560226", "23669350",
            "24951278", "28490573", "29618798", "32414179", "38194969",
            "39947888", "40601686", "41596266",
        ):
            self.assertIn(pid, lock["pmids"], f"Missing v2.13.0 locked PMID:{pid}")
        self.assertIn("NCT01999803", lock["ncts"], "Missing v2.13.0 locked NCT01999803 (sNN0029)")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        self.assertEqual(tr_by_id["NCT01999803"]["overall_status"], "TERMINATED")
        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            ds_by_id = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("DS_PDB_KCNMA1", ds_by_id)
        self.assertGreaterEqual(len(ds_by_id), 66)

        # 3. Portfolio EALS-059 (59 rows), Living Evidence (L07, EV-LIV-013/014, 216 contrasts) & Updates (150 rows)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 59)
        self.assertIn("EALS-059", port_by_acc)
        p59 = port_by_acc["EALS-059"]
        self.assertEqual(p59["gene_or_drug"], "KCNMA1")
        self.assertEqual(p59["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p59["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertEqual(p59["scientific_actionability_tier"], "TIER_3_EXPLORATORY_DISCOVERY")
        self.assertEqual(p59["unsolved_hurdle_count"], "4")
        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            st_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(st_by_id), 216)
        self.assertIn("EV-LIV-013", st_by_id)
        self.assertIn("EV-LIV-014", st_by_id)
        # Paired-contrast hygiene: EV-LIV-013 nominal != adjusted (Bryce-Smith brown_i3_cortical) & EV-LIV-014 non-frequentist blank scalars
        self.assertEqual(st_by_id["EV-LIV-013"]["unadjusted_or_primary_nominal_p"], "5.82e-10")
        self.assertEqual(st_by_id["EV-LIV-013"]["multiplicity_adjusted_p"], "4.03e-8")
        self.assertEqual(st_by_id["EV-LIV-013"]["n_statistical_units"], "")
        self.assertEqual(st_by_id["EV-LIV-014"]["unadjusted_or_primary_nominal_p"], "")
        self.assertEqual(st_by_id["EV-LIV-014"]["multiplicity_adjusted_p"], "")
        self.assertEqual(st_by_id["EV-LIV-014"]["n_statistical_units"], "")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 150)
        v2130_uids = ("UPD-2026-12-16-11", "UPD-2026-12-16-12")
        v2130_banned = ("Wave 1", "Wave 2", "Pillar 4", "benzothiazole opener NS19504", "codon-102", "Orbital-Resilience")
        for uid in v2130_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.13.0")
            blob = json.dumps(lu_by_id[uid])
            for bad in v2130_banned:
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")
        self.assertIn("91-nt frameshift cryptic exon", lu_by_id["UPD-2026-12-16-12"]["new_evidence_or_revision"])
        self.assertIn("1-based codon 103", lu_by_id["UPD-2026-12-16-12"]["new_evidence_or_revision"])
        self.assertIn("PMID:42789089", lu_by_id["UPD-2026-12-16-12"]["primary_sources"])

        # 4. Compiled Explorer HTML & SCHEMAS/README parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[3-9]\.\d+\)")
        for tok in ("EALS-059", "KCNMA1", "9JO3", "UPD-2026-12-16-11", "UPD-2026-12-16-12"):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[7-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:15[0-9]|1[6-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:27[8-9]|2[8-9]\d|3\d\d)` rows; `(?:30[3-9]|3[1-9]\d)` total trials")

    def test_v2140_actl6b_insr_and_orbital_gates(self) -> None:
        """v2.14.0 Option-2 gates: EALS-060 (ACTL6B, L08), EALS-061 (INSR, L09), DS_PDB_ACTL6B_BAF, DS_PDB_INSR_IRA, RUN-P4-042 & UPD-2026-12-17-01..04."""
        import csv
        import json
        import re

        # 1. RUN-P4-042 JSON (LF-only, dynamic controls & benchmarks, zero raw >=15-nt oligo leaks)
        r42_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_042_v2140_actl6b_insr_and_orbital_eval.json"
        self.assertTrue(r42_fp.is_file(), f"Missing RUN-P4-042 JSON: {r42_fp}")
        raw_bytes = r42_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-042 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-042")
        r42 = json.loads(raw_txt)
        self.assertTrue(r42.get("controls_passed"))
        self.assertTrue(r42.get("published_benchmark_passed"))

        actl_s = r42["actl6b_baf_structures"]
        self.assertEqual(actl_s["afdb_actl6b_o94805"]["n_residues"], 426)
        self.assertEqual(actl_s["afdb_actl6b_o94805"]["experimental_human_actl6b_pdb_count"], 0)
        self.assertAlmostEqual(actl_s["afdb_actl6b_o94805"]["insertion_flank_Pro123_plddt"], 96.38, places=1)
        self.assertAlmostEqual(actl_s["pdb_9uxc_paralog_actl6a_baf_arp"]["paralog_Trp128_min_dist_to_ATP_A"], 6.924, places=2)

        insr_s = r42["insr_8vjb_structure"]
        self.assertEqual(insr_s["signal_peptide_offset"], 27)
        self.assertTrue(insr_s["prepro_Ser494_maps_to_auth_SER467"])
        self.assertEqual(insr_s["chain_A_n_ca"], 816)
        self.assertEqual(insr_s["igf2_chains_contacts"]["D"]["chain_B_contacts_le_4p0A"], 13)

        gtf = r42["gencode_v46_audit"]
        self.assertEqual(gtf["actl6b_mane_enst00000160382"]["ce_len_nt"], 69)
        self.assertEqual(gtf["actl6b_mane_enst00000160382"]["pre_ce_cds_nt"], 369)
        self.assertEqual(gtf["insr_mane_enst00000302850_and_insra_enst00000341500"]["ce_len_nt"], 112)
        self.assertEqual(gtf["insr_mane_enst00000302850_and_insra_enst00000341500"]["ptc_codon_1based"], 500)
        self.assertEqual(gtf["insr_mane_enst00000302850_and_insra_enst00000341500"]["ptc_dist_upstream_last_ejc_nt"], 2409)
        self.assertEqual(gtf["insr_mane_enst00000302850_and_insra_enst00000341500"]["ptc_dist_3prime_to_last_ejc_nt"], 2406)

        # 2. Citation lock v2.14.0, CT.gov bijection & DS_PDB_ACTL6B_BAF / DS_PDB_INSR_IRA manifest lock
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 14, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1191)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1063)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 284)
        for pid in ("31031012", "41657245", "38521788", "40157355", "31815672", "38514618", "40653481", "27180807", "26220792", "27387371", "32820007", "17417650", "24963029", "22522930", "19906865", "24633809", "16476929", "32873593", "39373311", "40619099", "22715372", "38782015", "27379008"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.14.0 locked PMID:{pid}")
        for nct in ("NCT00068913", "NCT00690118", "NCT00954642", "NCT04903509", "NCT05021991", "NCT05122650"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.14.0 locked {nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        self.assertEqual(tr_by_id["NCT00690118"]["overall_status"], "TERMINATED")
        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            ds_by_id = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("DS_PDB_ACTL6B_BAF", ds_by_id)
        self.assertIn("DS_PDB_INSR_IRA", ds_by_id)
        self.assertGreaterEqual(len(ds_by_id), 68)

        # 3. Portfolio EALS-060/EALS-061 (61 rows), Living Evidence (L08/L09, EV-LIV-015..018, 220 contrasts) & Updates (154 rows)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 61)
        for acc, sym in (("EALS-060", "ACTL6B"), ("EALS-061", "INSR")):
            self.assertIn(acc, port_by_acc)
            p = port_by_acc[acc]
            self.assertEqual(p["gene_or_drug"], sym)
            self.assertGreaterEqual(int(p["unified_rank"]), 1)
            self.assertLessEqual(int(p["unified_rank"]), len(port_by_acc))
            self.assertEqual(p["decision"], "KEEP_EXPLORATORY_UNPROVEN")
            self.assertEqual(p["epistemic_state"], "UNPROVEN_UNTESTED")
            self.assertEqual(p["scientific_actionability_tier"], "TIER_3_EXPLORATORY_DISCOVERY")
            self.assertEqual(p["unsolved_hurdle_count"], "4")
        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            st_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(st_by_id), 220)
        for eid in ("EV-LIV-015", "EV-LIV-016", "EV-LIV-017", "EV-LIV-018"):
            self.assertIn(eid, st_by_id)
        self.assertEqual(st_by_id["EV-LIV-015"]["unadjusted_or_primary_nominal_p"], "4.67e-29")
        self.assertEqual(st_by_id["EV-LIV-015"]["multiplicity_adjusted_p"], "6.18e-27")
        self.assertEqual(st_by_id["EV-LIV-016"]["unadjusted_or_primary_nominal_p"], "")
        self.assertEqual(st_by_id["EV-LIV-017"]["unadjusted_or_primary_nominal_p"], "2.61e-25")
        self.assertEqual(st_by_id["EV-LIV-017"]["multiplicity_adjusted_p"], "2.89e-23")
        self.assertEqual(st_by_id["EV-LIV-018"]["unadjusted_or_primary_nominal_p"], "")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 154)
        v2140_uids = ("UPD-2026-12-17-01", "UPD-2026-12-17-02", "UPD-2026-12-17-03", "UPD-2026-12-17-04")
        v2140_banned = (
            "EXP_0a", "Track B", "Track A", "Wave 1", "Wave 2", "whitespace",
            "PMID:18971451", "PMID:31853057", "PMID:39289543", "PMID:41497595",
            "0/123 Exon-11 skips", "0/123 skips", "Bye 2026", "GDPD3", "APBA1",
        )
        for uid in v2140_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.14.0")
            blob = json.dumps(lu_by_id[uid])
            for bad in v2140_banned:
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")

        # 4. Compiled Explorer HTML & SCHEMAS/README parity (plus Stage C regression locks)
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[4-9]\.\d+\)")
        for tok in ("EALS-060", "ACTL6B", "9UXC", "EALS-061", "INSR", "8VJB", "9UXC|8VJB|6V22|8QUD", *v2140_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        for bad_html in ("TDP-4343", "0/123 Exon-11 skips", "0/123 skips", "213 candidate-linked rows", "PMID:41497595"):
            self.assertNotIn(bad_html, html_txt, f"Stage C regression leaked into docs/index.html: {bad_html!r}")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[8-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:15[4-9]|1[6-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:28[4-9]|29\d|3\d\d)` rows; `(?:309|3[1-9]\d)` total trials")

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

    def test_v2150_eals059_060_061_discriminating_tests_gates(self) -> None:
        """v2.15.0 Option-1 gates: RUN-P4-043, UPD-2026-12-17-05..07, 16 net-new PMIDs, 3 BK provocation NCTs & triage-card syncs."""
        import csv
        import json
        import re

        # 1. RUN-P4-043 JSON (LF-only, decoupled controls & benchmarks, zero raw >=15-nt oligo leaks)
        r43_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_043_v2150_eals059_060_061_discriminating_tests_eval.json"
        self.assertTrue(r43_fp.is_file(), f"Missing RUN-P4-043 JSON: {r43_fp}")
        raw_bytes = r43_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-043 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-043")
        r43 = json.loads(raw_txt)
        self.assertTrue(r43.get("controls_passed"))
        self.assertTrue(r43.get("published_benchmark_passed"))
        self.assertEqual(len(r43.get("datasets_verified_sha256", {})), 10)
        self.assertEqual(r43["slamseq_gse296716_0h_adj_kinetics"]["insr_1h_rank_in_panel"], "1/23")
        self.assertEqual(r43["slamseq_gse296716_0h_adj_kinetics"]["insr_4h_rank_in_panel"], "2/23")
        self.assertAlmostEqual(r43["yadav_2023_spinal_mass_balance"]["insr_endothelial_plus_pericytes_umi_pct"], 1.98, places=2)
        self.assertAlmostEqual(r43["yadav_2023_spinal_mass_balance"]["umi_share_pct"]["KCNMA1"]["Non_Neuronal_Total"], 79.96, places=2)
        self.assertAlmostEqual(r43["yadav_2023_spinal_mass_balance"]["umi_share_pct"]["KCNMB4"]["Oligodendrocytes"], 90.15, places=2)
        self.assertEqual(r43["core_structures_gtf_de_gnomad"]["pdb_9jo3_kcnma1_topology"]["a1l4e_element_counts"].get("F"), 7)
        self.assertEqual(r43["core_structures_gtf_de_gnomad"]["pdb_9jo3_kcnma1_topology"]["a1l4e_element_counts"].get("CL", 0), 0)
        self.assertEqual(r43["external_audited_wave1_to_3_metrics"]["eals_059_kcnma1"]["clinvar_kcnma1_single_gene_plp"], 44)
        self.assertEqual(r43["external_audited_wave1_to_3_metrics"]["eals_059_kcnma1"]["clinvar_kcnmb4_single_gene_plp"], 0)
        self.assertEqual(
            r43["external_audited_wave1_to_3_metrics"]["eals_061_insr"]["clean_18nt_3ss_windows_grch38"],
            ["chr19:7169815-7169832(-)", "chr19:7169818-7169835(-)", "chr19:7169821-7169838(-)", "chr19:7169824-7169841(-)"],
        )
        self.assertAlmostEqual(r43["slamseq_gse296716_0h_adj_kinetics"]["insr_1h_ddntr_0h_adj"], 0.0492, places=4)
        self.assertAlmostEqual(r43["slamseq_gse296716_0h_adj_kinetics"]["insr_4h_ddntr_0h_adj"], 0.1273, places=4)

        # 2. Citation lock v2.15.0, CT.gov bijection & gnomAD v4.1.1 snapshot (83 genes)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 15, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1207)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1079)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 287)
        for pid in ("11283675", "11890900", "16261134", "30656450", "31152168", "31427379", "32001526", "32312822", "34252916", "35477757", "35660159", "37098056", "38553946", "38890563", "39275948", "41591909"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.15.0 locked PMID:{pid}")
        for nct in ("NCT03887325", "NCT05378074", "NCT07955857"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.15.0 locked {nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        self.assertEqual(tr_by_id["NCT03887325"]["affected_eals_ids"], "EALS-059")
        self.assertEqual(tr_by_id["NCT05378074"]["affected_eals_ids"], "EALS-059")
        self.assertEqual(tr_by_id["NCT07955857"]["affected_eals_ids"], "EALS-059")
        self.assertEqual(tr_by_id["NCT00035815"]["affected_eals_ids"], "EALS-061")
        gn_snap = json.loads((ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(gn_snap["n_genes"], 83)
        for sym in ("KCNMB4", "KCNMB1", "SMARCC2", "SMARCA2", "SMARCD3", "IGF1R", "INSRR"):
            self.assertIn(sym, gn_snap["genes"], f"Missing gnomAD v4.1.1 snapshot gene {sym}")

        # 3. Zero rank/tier/decision drift on EALS-059/060/061 & UPD-2026-12-17-05..07 hygiene
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 61)
        for acc, sym in (("EALS-059", "KCNMA1"), ("EALS-060", "ACTL6B"), ("EALS-061", "INSR")):
            p = port_by_acc[acc]
            self.assertEqual(p["gene_or_drug"], sym)
            self.assertEqual(p["decision"], "KEEP_EXPLORATORY_UNPROVEN")
            self.assertEqual(p["epistemic_state"], "UNPROVEN_UNTESTED")
            self.assertEqual(p["scientific_actionability_tier"], "TIER_3_EXPLORATORY_DISCOVERY")
            self.assertEqual(p["unsolved_hurdle_count"], "4")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 157)
        self.assertEqual(port_by_acc["EALS-059"]["primary_modality_specific"], "CNS_beta4_Selective_BK_Modulator_Pre_Electrophysiology_Gate")
        v2150_uids = ("UPD-2026-12-17-05", "UPD-2026-12-17-06", "UPD-2026-12-17-07")
        v2150_banned = ("Wave 1", "Wave 2", "Wave 3", "CP-0", "EXP_0a", "kill-switch", "mis_z", "padj=", "Zhou 2025", "NYGC spinal MNs", "NYGC GSE330130", "ClinVar 206", "Stage 1")
        for uid in v2150_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.15.0")
            blob = json.dumps(lu_by_id[uid])
            for bad in v2150_banned:
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")

        # 4. Compiled Explorer HTML & SCHEMAS parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[5-9]\.\d+\)")
        for tok in ("7S0Q", "6LTJ", "7VDV", "6V35", "9JO4", "10AD", "8GHF", "8S3E", "NCT03887325", "NCT05378074", "NCT07955857", *v2150_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:89|9\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:15[7-9]|1[6-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:28[7-9]|29\d|3\d\d)` rows; `(?:31[2-9]|3[2-9]\d)` total trials")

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
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8") if html_path.is_file() else ""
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

    def test_v2151_csf_survivorship_safety_and_errata_gates(self) -> None:
        """v2.15.1 Option-1 gates: RUN-P4-044, UPD-2026-12-18-01..03, UPD-2026-12-14-13/04-03 errata, 7 PMIDs, 8 NCTs & card syncs."""
        import csv
        import json
        import re

        # 1. RUN-P4-044 JSON (LF-only, decoupled controls & benchmarks, zero raw >=15-nt oligo leaks)
        r44_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_044_v2151_csf_proteomics_survivorship_and_safety_eval.json"
        self.assertTrue(r44_fp.is_file(), f"Missing RUN-P4-044 JSON: {r44_fp}")
        raw_bytes = r44_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-044 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-044")
        r44 = json.loads(raw_txt)
        self.assertTrue(r44.get("controls_passed"))
        self.assertTrue(r44.get("published_benchmark_passed"))
        self.assertEqual(len(r44.get("datasets_verified_sha256", {})), 6)
        self.assertAlmostEqual(r44["gencode_v46_spans"]["gucy1a2_over_gucy1a1_ratio"], 4.897, places=3)
        self.assertAlmostEqual(r44["yadav_2023_cpm_and_survivorship"]["erratum_v2124_corrections"]["prkg1_ast_over_mn_cpm"], 3.674, places=3)
        self.assertAlmostEqual(r44["yadav_2023_cpm_and_survivorship"]["erratum_v2124_corrections"]["pde9a_end_over_mn_cpm"], 3.195, places=3)
        self.assertGreater(r44["pxd063188_fractionation_firewall"]["inner_mito_ndown_cup_strict_0p5"]["odds_ratio"], 20.0)
        self.assertLess(r44["pxd063188_fractionation_firewall"]["key_targets_and_confounders"]["YKT6"]["nuc_log2fc"], -0.9)
        self.assertLess(abs(r44["pxd063188_fractionation_firewall"]["key_targets_and_confounders"]["YKT6"]["cyto_log2fc"]), 0.1)
        self.assertEqual(r44["external_audited_primary_receipts"]["ugcg_infilbray_and_gba2_spg46"]["gba2_clinvar_single_gene_plp_spg46"], 52)

        # 2. Citation lock v2.15.1, CT.gov bijection (295 NCTs) & gnomAD v4.1.1 snapshot (94 genes)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 15, 1))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1214)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1086)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 295)
        for pid in ("23910461", "32821252", "38467937", "39862880", "40454347", "42649293", "43150395"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.15.1 locked PMID:{pid}")
        for nct in ("NCT02906020", "NCT03235752", "NCT03523728", "NCT04221451", "NCT04963270", "NCT05206773", "NCT05222906", "NCT06411912"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.15.1 locked {nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        self.assertEqual(tr_by_id["NCT02469896"]["affected_eals_ids"], "EALS-019;EALS-033")
        self.assertEqual(tr_by_id["NCT05959850"]["affected_eals_ids"], "EALS-052")
        self.assertEqual(tr_by_id["NCT06411912"]["indication_scope"], "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR")
        gn_snap = json.loads((ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(gn_snap["n_genes"], 94)
        for sym in ("AR", "NR3C1", "HDAC6", "BTK", "IL6ST", "ADAM17", "IL6R", "UGCG", "GBA2", "SIRT3", "SIRT1"):
            self.assertIn(sym, gn_snap["genes"], f"Missing gnomAD v4.1.1 snapshot gene {sym}")

        # 3. Living Research Log (160 rows), errata retraction & zero internal STOP-ALS leaks
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 160)
        v2151_uids = ("UPD-2026-12-18-01", "UPD-2026-12-18-02", "UPD-2026-12-18-03")
        v2151_banned = ("STOP-ALS", "LB-0", "W105", "W78-QC-2", "EXT-43B", "EXT-59B", "Serendipity", "Motor-Neuron GC-2 Dominance", "GUCY1A2 dominance (5.15x")
        for uid in (*v2151_uids, "UPD-2026-12-14-13", "UPD-2026-12-04-03"):
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            blob = json.dumps(lu_by_id[uid])
            for bad in v2151_banned:
                self.assertNotIn(bad, blob, f"Banned string {bad!r} leaked into {uid}")
        for uid in v2151_uids:
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.15.1")
        self.assertIn("3.67x", lu_by_id["UPD-2026-12-14-13"]["new_evidence_or_revision"])
        self.assertIn("G6_SPINAMUSCOTH", lu_by_id["UPD-2026-12-04-03"]["new_evidence_or_revision"])

        # 4. Compiled Explorer HTML & SCHEMAS parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.15\.[1-9]\d*|v2\.1[6-9]\.\d+\)")
        for tok in ("26QI", "26QH", "26QJ", "9KTK", "8V15", "8V5U", "8BBK", "NCT06411912", "NCT02906020", "NCT04963270", "NCT05206773", *v2151_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        for bad in (
            "GUCY1A2 dominance (5.15x",
            "Motor-Neuron GC-2 Dominance",
            "AD-null Trautwig",
            "terminated MOVES-PD/STAGED-PKD/AMETHIST/PERIDOT",
        ):
            self.assertNotIn(bad, html_txt, f"Retracted/incorrect string {bad!r} leaked into compiled Explorer HTML")
        m_acc = re.search(r"const ACC_TOKEN_RE\s*=\s*/(.*?)/g;", html_txt)
        self.assertIsNotNone(m_acc, "ACC_TOKEN_RE missing in compiled Explorer HTML")
        for pid in ("26QI", "26QH", "26QJ", "9KTK", "8V15", "8V5U", "8BBK"):
            self.assertIn(pid, m_acc.group(1), f"PDB {pid} missing from dynamic ACC_TOKEN_RE auto-linkifier")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:9[0-9])` core computational")
        self.assertRegex(sch_txt, r"`(?:16[0-9]|1[7-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:29[5-9]|3\d\d)` rows; `(?:32[0-9]|3[3-9]\d)` total trials")

    def test_v2160_dec2026_catalysts_tmem175_and_c1q_tier4_gates(self) -> None:
        """v2.16.0 Option-2/A2/C1 gates: EALS-062 (TMEM175, L10), EALS-018 Tier 4 parking, DS_PDB_TMEM175_LYPAP/DEC2026_IMMUNE, RUN-P4-045 & UPD-2026-12-19-01..07."""
        import csv
        import json
        import re

        # 1. RUN-P4-045 JSON (LF-only, decoupled controls & benchmarks, zero raw >=15-nt oligo leaks)
        r45_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_045_v2160_dec2026_catalysts_and_tmem175_eval.json"
        self.assertTrue(r45_fp.is_file(), f"Missing RUN-P4-045 JSON: {r45_fp}")
        raw_bytes = r45_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-045 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-045")
        r45 = json.loads(raw_txt)
        self.assertTrue(r45.get("controls_passed"))
        self.assertTrue(r45.get("published_benchmark_passed"))
        self.assertEqual(len(r45.get("datasets_sha256", {})), 5)
        self.assertEqual(r45["brown2022_tmem175_splicing_and_expression"]["unique_physical_junctions"], ["chr4:932540-951207"])
        skip_g = r45["chr4p16_3_gencode_v46"]["junction_chr4_932540_951207_skip_geometry"]
        self.assertEqual(skip_g["skipped_mane_exons"], [2, 3, 4])
        self.assertEqual(skip_g["skipped_total_nt"], 321)
        self.assertEqual(skip_g["skipped_cds_nt"], 290)
        self.assertTrue(skip_g["excises_canonical_exon2_atg_and_tm1_ile46"])
        self.assertEqual(r45["citations_verified"]["PMID_35750034"]["year"], 2022)
        self.assertIn("PMID_42698373", r45["citations_verified"])
        self.assertIn("PMID_42112660", r45["citations_verified"])
        self.assertLess(r45["tmem175_eals062_3d_structures"]["ile271_closed_minus_open_angstrom"], -0.5)

        # 2. Citation lock v2.16.0 (0 DOI case duplicates), CT.gov bijection (306 NCTs), intl EUCT UNITE-ALS & gnomAD (114 genes)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 16, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1277)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1164)
        doi_keys = list((lock.get("dois") or {}).keys())
        self.assertEqual(len(doi_keys), len({d.lower() for d in doi_keys}), "Case-duplicate DOIs detected in verified_citations_lock.json")
        self.assertGreaterEqual(len(lock.get("ncts", {})), 306)
        for pid in ("26317472", "28193887", "29451032", "35608336", "35750034", "42336656", "43161380", "43183117", "43184217", "43199567", "43199574"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.16.0 locked PMID:{pid}")
        for nct in ("NCT01925196", "NCT04116606", "NCT04729907", "NCT06201650", "NCT07444476", "NCT07990970"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.16.0 locked {nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(set(tr_by_id), set(lock["ncts"].keys()), "ClinicalTrials ledger/lock bijection mismatch")
        intl_obj = json.loads((ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json").read_text(encoding="utf-8"))
        intl_ids = {t.get("nct") for t in intl_obj.get("trials", [])}
        self.assertIn("EUCT:2025-522580-15-00", intl_ids)
        self.assertGreaterEqual(len(intl_ids), 26)
        gn_snap = json.loads((ROOT / "cache" / "api_snapshots" / "gnomad_v411_portfolio_subnodes_snapshot.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(gn_snap["n_genes"], 114)
        for sym in ("TMEM175", "DGKQ", "GAK", "IDUA", "CPLX1", "P2RX7", "RILP", "CLCN7", "NCKAP1", "TIA1"):
            self.assertIn(sym, gn_snap["genes"], f"Missing gnomAD v4.1.1 snapshot gene {sym}")

        # 3. Portfolio EALS-062 (Tier 3) & EALS-018 (Tier 4 Parked Watchlist, KEEP_EXPLORATORY_UNPROVEN), 70 datasets, 222 stat models, 167 updates
        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            ds_by_id = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("DS_PDB_TMEM175_LYPAP", ds_by_id)
        self.assertIn("DS_PDB_DEC2026_IMMUNE", ds_by_id)
        self.assertGreaterEqual(len(ds_by_id), 70)
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(port_by_acc), 62)
        p62 = port_by_acc["EALS-062"]
        self.assertEqual(p62["gene_or_drug"], "TMEM175")
        self.assertEqual(p62["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p62["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertIn(
            p62["scientific_actionability_tier"],
            {"TIER_3_EXPLORATORY_DISCOVERY", "TIER_4_PARKED_INSUFFICIENT_EVIDENCE"},
        )
        self.assertEqual(p62["unsolved_hurdle_count"], "4")
        p18 = port_by_acc["EALS-018"]
        self.assertEqual(p18["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p18["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertEqual(p18["scientific_actionability_tier"], "TIER_4_PARKED_INSUFFICIENT_EVIDENCE")
        with (ROOT / "registries" / "statistical_models_and_contrasts.csv").open(encoding="utf-8-sig") as fh:
            st_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(st_by_id), 222)
        self.assertIn("EV-LIV-019", st_by_id)
        self.assertIn("EV-LIV-020", st_by_id)
        self.assertEqual(st_by_id["EV-LIV-019"]["unadjusted_or_primary_nominal_p"], "0.0184")
        self.assertEqual(st_by_id["EV-LIV-019"]["multiplicity_adjusted_p"], "0.0701")
        self.assertEqual(st_by_id["EV-LIV-020"]["unadjusted_or_primary_nominal_p"], "")
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 167)
        v2160_uids = tuple(f"UPD-2026-12-19-0{i}" for i in range(1, 8))
        for uid in v2160_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.16.0")

        # 4. Compiled Explorer HTML & SCHEMAS parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[6-9]\.\d+\)")
        for tok in ("EALS-062", "TMEM175", "7UNL", "7UNM", "23QZ", "32SR", "47NH", "PMID:43183117", "PMID:42698373", "PMID:42112660", "EUCT:2025-522580-15-00", *v2160_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        for banned in ("a antemortem", "Code-6 safety early termination", "ranks CELF1 #1", "ranks paralog CELF1 #1", "skipping 280 bp across Exons 2-3"):
            self.assertNotIn(banned, html_txt, f"Banned post-Stage-C string survived in compiled Explorer HTML: {banned!r}")
        for uid in v2160_uids:
            self.assertNotIn("0 frozen-CSV diffs", " ".join(lu_by_id[uid].values()), f"CI jargon in {uid}")
        m_rm = re.search(r"^const DATA_RELEASE_META = (\[.*\]);$", html_txt, re.M)
        self.assertIsNotNone(m_rm)
        rm_all = json.loads(m_rm.group(1))
        rm_v2160 = next((x for x in rm_all if x.get("tag") == "v2.16.0"), None)
        self.assertIsNotNone(rm_v2160, "Missing v2.16.0 entry in DATA_RELEASE_META")
        self.assertEqual(rm_v2160["tag"], "v2.16.0")
        self.assertNotIn("frozen-CSV", json.dumps(rm_v2160))
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:9[1-9])` core computational")
        self.assertRegex(sch_txt, r"`(?:16[7-9]|1[7-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:30[6-9]|3[1-9]\d)` rows; `(?:33[2-9]|3[4-9]\d)` total trials")

    def test_v2160_post_release_hardening_c1_through_c6_gates(self) -> None:
        """Regression tests (positive + negative) for C1-C6 permanent Layer-1 gates and clean-clone CLI presets."""
        import json
        import subprocess
        import sys
        import tempfile

        if str(ROOT / "scripts") not in sys.path:
            sys.path.insert(0, str(ROOT / "scripts"))
        p4_scripts = ROOT / "work" / "phase4_final_synthesis" / "scripts"
        if p4_scripts.is_dir() and str(p4_scripts) not in sys.path:
            sys.path.insert(0, str(p4_scripts))
        import phase4_gates as p4g

        # C1: Author <-> PMID/DOI proximity concordance (positive live + co-author pairs + 3 negative break-tests)
        lock_fp = ROOT / "schemas" / "verified_citations_lock.json"
        reg_dir = ROOT / "registries"
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8") if html_path.is_file() else ""
        self.assertEqual(
            p4g.check_author_citation_proximity_concordance(
                lock_fp,
                [
                    reg_dir / "living_evidence_updates.csv",
                    reg_dir / "phase4_unified_portfolio.csv",
                    reg_dir / "living_evidence_candidates.csv",
                    reg_dir / "statistical_models_and_contrasts.csv",
                ],
                html_text=html_txt,
                lbl=html_path.name,
            ),
            [],
        )
        with tempfile.TemporaryDirectory() as td:
            syn_csv = Path(td) / "living_evidence_updates.csv"
            syn_csv.write_text(
                "update_id,new_evidence_or_revision\n"
                "UPD-OK-1,\"Coyne, Rothstein et al. 2021 PMID:34321318 and Jeong & Rouault 2011 PMID:22003390.\"\n"
                "UPD-BAD-DOI,\"Pan 2026 pre-diagnostic plasma null p=0.1890, DOI:10.64898/2026.12.07.26355857.\"\n"
                "UPD-BAD-PMID,\"Maragakis 2026 (PMID:35750034) lysosomal channel.\"\n",
                encoding="utf-8",
            )
            syn_html = (
                'const DATA_SUM = {"EALS-062": {"proves": "Pan et al. 2026 DOI:10.64898/2026.12.07.26355857"}};\n'
                'const DATA_RELEASE_META = [];\n'
                'const DATA_MONOGRAPHS = {"EALS-001": {"note": "Maragakis 2026 (PMID:35750034)"}};\n'
            )
            c1_errs = p4g.check_author_citation_proximity_concordance(
                lock_fp,
                [syn_csv],
                html_text=syn_html,
                lbl="syn.html",
            )
            self.assertEqual(len(c1_errs), 4, f"Expected 4 synthetic C1 errors, got: {c1_errs}")
            self.assertTrue(any("UPD-BAD-DOI" in e and "'Pan'" in e and "Spence" in e for e in c1_errs), c1_errs)
            self.assertTrue(any("UPD-BAD-PMID" in e and "'Maragakis'" in e and "Hu" in e for e in c1_errs), c1_errs)
            self.assertTrue(any("syn.html:DATA_SUM" in e and "'Pan'" in e for e in c1_errs), c1_errs)
            self.assertTrue(any("syn.html:DATA_MONOGRAPHS" in e and "'Maragakis'" in e for e in c1_errs), c1_errs)

        # C2: Two-digit living IDs L10..L99 covered in legacy sanitizer and sort-override AST regexes
        self.assertIsNotNone(p4g.SITE_LEGACY_ID_OR_ALIAS_RE.search("candidate L10"))
        self.assertIsNotNone(p4g.SITE_LEGACY_ID_OR_ALIAS_RE.search("candidate L11"))
        self.assertIsNotNone(p4g.SITE_LEGACY_ID_OR_ALIAS_RE.search("candidate L99"))
        self.assertIsNone(p4g.SITE_LEGACY_ID_OR_ALIAS_RE.search("layer L5 excitatory neurons"))
        self.assertIsNotNone(p4g._SORT_ID_LITERAL_RE.match("L10"))
        self.assertIsNotNone(p4g._SORT_ID_LITERAL_RE.match("L11"))
        with tempfile.TemporaryDirectory() as td:
            bad_sort = Path(td) / "bad_sort.py"
            bad_sort.write_text('def portfolio_sort_key(row):\n    return (0 if row["portfolio_id"] == "L11" else 1,)\n', encoding="utf-8")
            c2_errs = p4g.check_deterministic_sort_no_id_overrides(bad_sort)
            self.assertTrue(any("L11" in e for e in c2_errs), c2_errs)

        # C3: SCHEMAS.md section 13 primary_evidence_basis enum parity against EVIDENCE_BASIS_ORDER
        if (p4_scripts / "_phase4_helpers.py").is_file():
            import _phase4_helpers as p4h

            self.assertEqual(p4g._CANONICAL_EVIDENCE_BASIS_ENUMS, set(p4h.EVIDENCE_BASIS_ORDER.keys()))
        with tempfile.TemporaryDirectory() as td:
            pub_root = Path(td)
            (pub_root / "schemas").mkdir()
            (pub_root / "schemas" / "SCHEMAS.md").write_text(
                "## 13. `registries/phase4_unified_portfolio.csv`\n"
                "| `primary_evidence_basis` | `MEASURED_HUMAN_GENETICS_AND_SPLICING` | drifted |\n"
                "## 14. Next\n",
                encoding="utf-8",
            )
            c3_errs = p4g.check_public_doc_release_parity(
                pub_root,
                expected_version="2.16.0",
                n_port=62,
                n_cis=43,
                n_ds=70,
                n_ovl=23,
                n_upd=167,
                n_trials=306,
            )
            self.assertTrue(any("SCHEMAS.md#13" in e and "MEASURED_HUMAN_GENETICS_AND_SPLICING" in e for e in c3_errs), c3_errs)

        # C4a: Case-duplicate DOI key gate inside check_citation_lock_doi_hygiene
        self.assertEqual(p4g.check_citation_lock_doi_hygiene(lock_fp), [])
        with tempfile.TemporaryDirectory() as td:
            dup_lk = Path(td) / "dup_lock.json"
            dup_lk.write_text(
                json.dumps(
                    {
                        "banned_mismatched_ids": [],
                        "pmids": {},
                        "dois": {
                            "10.1016/j.cell.2022.05.021": {"title": "Human TMEM175", "journal": "Cell", "year": 2022},
                            "10.1016/J.CELL.2022.05.021": {"title": "Human TMEM175", "journal": "Cell", "year": 2022},
                        },
                    }
                ),
                encoding="utf-8",
            )
            c4_errs = p4g.check_citation_lock_doi_hygiene(dup_lk)
            self.assertTrue(any("CITATION_LOCK_CASE_DUPLICATE_DOI" in e for e in c4_errs), c4_errs)

        # C5: Indefinite-article vowel-swap scar, M2a/M2b/Code-6 raw prose tokens, and Home CI jargon gate
        self.assertTrue(
            any("POST_SANITIZER_SCAR" in e for e in p4g.check_post_sanitizer_grammar_scars("Using a antemortem CSF biomarker.")),
            "Expected POST_SANITIZER_SCAR on 'a antemortem'",
        )
        self.assertEqual(sorted(p4g.RAW_PROSE_TOKEN_RE.findall("Lumbar M2a, M2b, and Code-6 safety")), ["Code-6", "M2a", "M2b"])
        c5_raw_errs = p4g.check_rendered_prose_and_tier4_integrity(
            'const DATA_SUM = {"EALS-018": {"verdict": "NYGC Lumbar M2b and Code-6 safety"}};\n',
            "syn.html",
        )
        self.assertTrue(any("M2b" in e and "Code-6" in e for e in c5_raw_errs), c5_raw_errs)
        c5_ci_errs = p4g.check_release_bullet_bold_and_dynamic_workbench(
            'const DATA_RELEASE_META = [{"tag":"v2.16.0","digest":"Updated with 0 frozen-CSV diffs.","bullets":["Audit: clean"]}];\n',
            ROOT,
            lbl="syn.html",
        )
        self.assertTrue(any("RELEASE_HOME_CI_JARGON" in e for e in c5_ci_errs), c5_ci_errs)

        # C6: test_shared_loaders.py --clean-clone preset & mutual exclusion with --require-all
        runner_fp = ROOT / "scripts" / "test_shared_loaders.py"
        r_mut1 = subprocess.run([sys.executable, str(runner_fp), "--require-all", "--clean-clone"], capture_output=True, text=True)
        self.assertEqual(r_mut1.returncode, 2, r_mut1.stderr)
        self.assertIn("--require-all cannot be combined", r_mut1.stderr)
        r_mut2 = subprocess.run([sys.executable, str(runner_fp), "--require-all", "--allow-skip-tags", "rdkit"], capture_output=True, text=True)
        self.assertEqual(r_mut2.returncode, 2, r_mut2.stderr)
        r_ok = subprocess.run(
            [sys.executable, str(runner_fp), "--suite", "unit", "--clean-clone", "-k", "test_load_locked_citations_extract_and_non_vacuous"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)

    def test_v2170_eals062_chr4p16_dissection_and_tier4_park_gates(self) -> None:
        """v2.17.0 Option B gates: EALS-062 (TMEM175) Tier 4 parking (Unproven preserved), RUN-P4-046, 1,280 PMIDs, UPD-2026-12-19-08..09."""
        import csv
        import json
        import re

        # 1. RUN-P4-046 JSON (LF-only, decoupled controls & benchmarks, zero raw >=15-nt oligo leaks)
        r46_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_046_v2170_eals062_chr4p16_park_eval.json"
        self.assertTrue(r46_fp.is_file(), f"Missing RUN-P4-046 JSON: {r46_fp}")
        raw_bytes = r46_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-046 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I), "Raw oligo leak in RUN-P4-046")
        r46 = json.loads(raw_txt)
        self.assertTrue(r46.get("controls_passed"))
        self.assertTrue(r46.get("published_benchmark_passed"))
        self.assertEqual(len(r46.get("datasets_sha256", {})), 4)
        self.assertEqual(r46["chr4p16_3_9gene_gencode_v46"]["gak_to_tmem175_intervening_bp"], 13)
        self.assertEqual(r46["chr4p16_3_9gene_gencode_v46"]["tmem175_to_dgkq_intervening_bp"], 230)
        self.assertEqual(r46["chr4p16_3_9gene_gencode_v46"]["tmem175_mane_intron1_to_intron3_total_bp"], 17657)
        self.assertEqual(
            r46["tmem175_3d_geometry"]["pdb_7unl_open"]["intrachain_variant_to_i46_pore"]["A"]["ca_dist_M393_to_I46_A"],
            23.48,
        )
        self.assertEqual(
            r46["tmem175_3d_geometry"]["pdb_7unm_closed"]["intrachain_variant_to_i46_pore"]["A"]["ca_dist_M393_to_I46_A"],
            22.67,
        )
        self.assertEqual(r46["tmem175_3d_geometry"]["pdb_7unl_open"]["non_polymer_ions"].get("K"), 8)
        self.assertEqual(r46["tmem175_3d_geometry"]["pdb_7unm_closed"]["non_polymer_ions"].get("K"), 5)
        self.assertFalse(r46["tmem175_3d_geometry"]["pdb_7unl_open"]["has_lamp_partner_entity"])
        self.assertIsNotNone(r46["gnomad_chr4p16_constraint"]["gnomad_v41_tsv_9genes"]["PCGF3"]["loeuf"])

        # 2. Citation lock v2.17.0 (1,281+ PMIDs, 1,168+ canonical lowercase DOIs, 0 case dups, ErratumIn on 33505021)
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 17, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1281)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1168)
        doi_keys = list((lock.get("dois") or {}).keys())
        self.assertEqual(len(doi_keys), len({d.lower() for d in doi_keys}), "Case-duplicate DOIs detected in v2.17.0 lock")
        for pid in ("31261387", "31658403", "33505021", "33790472", "36279431", "37390818"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.17.0 locked PMID:{pid}")
            self.assertTrue(lock["pmids"][pid].get("year"), f"Missing year on PMID:{pid}")
            self.assertTrue(lock["pmids"][pid].get("doi"), f"Missing doi on PMID:{pid}")
        wie_corr = lock["pmids"]["33505021"].get("corrections_noted") or []
        self.assertTrue(any(c.get("pmid") == "33790472" for c in wie_corr), f"Missing ErratumIn 33790472 on 33505021: {wie_corr}")

        # 3. Portfolio EALS-062 parked in Tier 4 Watchlist (Unproven preserved; 23 Tier 3 / 11 Tier 4) & UPD-08..09
        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_rows = list(csv.DictReader(fh))
        port_by_acc = {r["accession_id"]: r for r in port_rows}
        p62 = port_by_acc["EALS-062"]
        self.assertEqual(p62["gene_or_drug"], "TMEM175")
        self.assertEqual(p62["decision"], "KEEP_EXPLORATORY_UNPROVEN")
        self.assertEqual(p62["epistemic_state"], "UNPROVEN_UNTESTED")
        self.assertEqual(p62["scientific_actionability_tier"], "TIER_4_PARKED_INSUFFICIENT_EVIDENCE")
        self.assertEqual(p62["unsolved_hurdle_count"], "4")
        self.assertNotIn("placed in Tier 3", p62["key_quantitative_anchor"])
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 169)
        v2170_uids = ("UPD-2026-12-19-08", "UPD-2026-12-19-09")
        for uid in v2170_uids:
            self.assertIn(uid, lu_by_id, f"Missing {uid}")
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.17.0")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-046")
            self.assertNotIn("pH-polarity inspecting", json.dumps(lu_by_id[uid]))

        # 4. Compiled Explorer HTML & SCHEMAS parity
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[7-9]\.\d+\)")
        for tok in ("PMID:33505021", "PMID:31261387", "PMID:31658403", "PMID:37390818", *v2170_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        self.assertNotIn("pH-polarity inspecting", html_txt)
        dsum_map = json.loads(re.search(r"^const DATA_SUM = (.*);$", html_txt, re.M).group(1))
        e62_blob = json.dumps(dsum_map["EALS-062"])
        for bad_tok in ("apo K+-bound", "S20=False", "NMD_Candidate=No", "Kplus"):
            self.assertNotIn(bad_tok, e62_blob, f"Unremediated token {bad_tok!r} in DATA_SUM['EALS-062']")
        m_rm = re.search(r"^const DATA_RELEASE_META = (\[.*\]);$", html_txt, re.M)
        self.assertIsNotNone(m_rm)
        rm_all = json.loads(m_rm.group(1))
        rm_v2170 = next((x for x in rm_all if x.get("tag") == "v2.17.0"), None)
        self.assertIsNotNone(rm_v2170, "Missing v2.17.0 entry in DATA_RELEASE_META")
        self.assertNotIn("frozen-CSV", json.dumps(rm_v2170))
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:9[2-9])` core computational")
        self.assertRegex(sch_txt, r"`(?:169|1[7-9]\d)` rows: `UPD-\*`")

    def test_v2170_g1_to_g5_retrospective_gates_and_helpers(self) -> None:
        """G1-G5 post-v2.17.0 retrospective gates: Node formatModality/formatNextTest, Tier-4 prose & S1 edge, manifest SHA/tier, mmCIF _entity, gnomAD ENST, and PubMed ErratumIn."""
        import json
        import shutil
        import tempfile
        import phase4_gates as p4g
        from carbon_als.loaders import load_gnomad_v41_gene_constraints, verify_datasets_against_manifest
        from carbon_als.mmcif_parser import summarize_mmcif_entities
        from carbon_als.public_apis import find_unlocked_erratum_pmids, parse_pubmed_efetch_xml

        # G1: Compiled HTML formatModality() & formatNextTest() pass live Node VM, and negative fixtures fail loud
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertEqual(p4g.check_modality_and_next_test_js_rendering(html_txt, lbl="index.html"), [])
        if shutil.which("node"):
            syn_bad_html = (
                'const ENUM_LABELS = {\n};\n'
                'const DATA_PORT = [{"id":"EALS-999","mod":"Lysosomal Kplus Selective Stabilization Pre Polarity Gate","nxt":"Trigger: (1) GWAS; OR (2) iPSC rescue"}];\n'
                'function formatModality(s){\n  return String(s);\n}\n'
                'function splitTopClauses(raw, sepRe){\n  return String(raw).split(sepRe).map(x=>x.trim()).filter(Boolean);\n}\n'
                'function formatNextTest(s){\n  return "<ul>" + splitTopClauses(s, /;\\s+|(?=\\([12]\\)\\s)/).map(c=>"<li>"+c+"</li>").join("") + "</ul>";\n}\n'
            )
            g1_errs = p4g.check_modality_and_next_test_js_rendering(syn_bad_html, lbl="syn.html")
            self.assertTrue(any("MODALITY_FORMAT_LEAK" in e for e in g1_errs), g1_errs)
            self.assertTrue(any("NEXT_TEST_ORPHAN_BULLET" in e for e in g1_errs), g1_errs)

        # G2: Active-portfolio Tier-4 stale 'placed in Tier 3' prose gate
        g2_bad = p4g.check_active_portfolio_tier_prose_parity(
            [{
                "accession_id": "EALS-999",
                "scientific_actionability_tier": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
                "key_quantitative_anchor": "Gene X is placed in Tier 3 Exploratory Discovery on pilot data.",
            }]
        )
        self.assertTrue(any("ACTIVE_TIER4_STALE_TIER3_OPENER" in e for e in g2_bad), g2_bad)
        g2_ok = p4g.check_active_portfolio_tier_prose_parity(
            [{
                "accession_id": "EALS-999",
                "scientific_actionability_tier": "TIER_4_PARKED_INSUFFICIENT_EVIDENCE",
                "key_quantitative_anchor": "Gene X is parked from Tier 3 to Tier 4 Watchlist strictly as unproven.",
            }]
        )
        self.assertEqual(g2_ok, [])

        # G3: Tier-4 edge_text Sentence-1 contrast gate & awkward 'inspecting' sanitizer-scar gate
        g3_scar = p4g.check_post_sanitizer_grammar_scars("Reviewed without ALS lysosomal pH-polarity inspecting.")
        self.assertTrue(any("POST_SANITIZER_SCAR" in e for e in g3_scar), g3_scar)
        syn_t4_s1 = (
            'const DATA_PORT = [{"id":"EALS-999","tier":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED"}];\n'
            'const DATA_SUM = {"EALS-999":{"verdict":"Parked in Tier 4 Watchlist.","edge_kind":"TIER4_PARKED_WATCHLIST",'
            '"edge_text":"Brain pQTL confounding is retired and conditional GWAS peaks at coding variant M393T. However, postmortem nulls persist."}};\n'
        )
        g3_edge = p4g.check_rendered_prose_and_tier4_integrity(syn_t4_s1, "syn_t4.html")
        self.assertTrue(any("TIER4_EDGE_S1_MISSING_BLOCKER" in e for e in g3_edge), g3_edge)

        # G4: Shared manifest SHA/tier verifier, mmCIF _entity parser, and gnomAD v4.1 ENST constraint loader
        with tempfile.TemporaryDirectory() as td:
            troot = Path(td)
            (troot / "data").mkdir()
            (troot / "registries").mkdir()
            f_ok = troot / "data" / "a.txt"
            f_ok.write_bytes(b"hello-carbon-als\n")
            import hashlib
            h_ok = hashlib.sha256(b"hello-carbon-als\n").hexdigest()
            (troot / "registries" / "datasets_manifest.csv").write_text(
                "dataset_id,local_relpath,sha256,redistribution_tier\n"
                f"DS_A,data/a.txt,{h_ok},TIER_A_OPEN_REDISTRIBUTABLE\n"
                f"DS_B,data/a.txt,{'0' * 64},TIER_B_PUBLISHER_HTTPS_FETCH\n",
                encoding="utf-8",
            )
            res_ok = verify_datasets_against_manifest(["DS_A"], root=troot)
            self.assertTrue(res_ok["all_matched"])
            self.assertEqual(res_ok["redistribution_tiers"]["DS_A"], "TIER_A_OPEN_REDISTRIBUTABLE")
            res_bad = verify_datasets_against_manifest(["DS_A", "DS_B"], root=troot)
            self.assertFalse(res_bad["all_matched"])
            self.assertTrue(any("DS_B:SHA_MISMATCH" in m for m in res_bad["mismatches"]))

            # Synthetic mmCIF _entity loop_ test
            cif_fp = troot / "syn.cif"
            cif_fp.write_text(
                "data_SYN\n#\nloop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n_entity.pdbx_number_of_molecules\n"
                "1 polymer 'Endosomal/lysosomal potassium channel TMEM175' 2\n"
                "2 non-polymer 'POTASSIUM ION' 8\n"
                "3 water water 120\n#\n",
                encoding="utf-8",
            )
            esum = summarize_mmcif_entities(cif_fp)
            self.assertEqual(esum["non_polymer_ions"], {"K": 8})
            self.assertEqual(esum["water_count"], 120)
            self.assertFalse(any("lamp" in d.lower() for d in esum["polymer_entities"]))

            # Synthetic gnomAD v4.1 ENST prioritization test (NM_* null must not shadow ENST canonical)
            gn_fp = troot / "gnomad.tsv"
            gn_fp.write_text(
                "gene\ttranscript\tmane_select\tcanonical\tlof.oe_ci.upper\tlof.pLI\n"
                "PCGF3\tNM_006315.5\tTrue\tFalse\t\t\n"
                "PCGF3\tENST00000362003\tFalse\tTrue\t0.500\t0.9715\n",
                encoding="utf-8",
            )
            gn_res = load_gnomad_v41_gene_constraints(["PCGF3"], gnomad_tsv=gn_fp)
            self.assertEqual(gn_res["PCGF3"]["transcript"], "ENST00000362003")
            self.assertAlmostEqual(gn_res["PCGF3"]["loeuf"], 0.5, places=4)

        # G5: Shared PubMed efetch XML parser with automatic ErratumIn extraction & unlocked erratum detector
        syn_xml = (
            b"<PubmedArticleSet><PubmedArticle><MedlineCitation>"
            b"<PMID>33505021</PMID><Article><Journal><ISOAbbreviation>Nature</ISOAbbreviation>"
            b"<JournalIssue><PubDate><Year>2021</Year><Month>Mar</Month></PubDate></JournalIssue></Journal>"
            b"<ArticleTitle>A growth-factor-activated lysosomal K+ channel.</ArticleTitle>"
            b"<AuthorList><Author><LastName>Wie</LastName><Initials>J</Initials></Author></AuthorList>"
            b"<PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList></Article>"
            b"<CommentsCorrectionsList><CommentsCorrections RefType=\"ErratumIn\">"
            b"<RefSource>Nature. 2021 Apr;592(7855):E10.</RefSource><PMID>33790472</PMID>"
            b"</CommentsCorrections></CommentsCorrectionsList></MedlineCitation>"
            b"<PubmedData><ArticleIdList><ArticleId IdType=\"doi\">10.1038/S41586-021-03185-Z</ArticleId>"
            b"</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"
        )
        parsed = parse_pubmed_efetch_xml(syn_xml, verified_via="ncbi_efetch_test")
        rec = parsed["33505021"]
        self.assertEqual(rec["year"], 2021)
        self.assertIsInstance(rec["year"], int)
        self.assertEqual(rec["doi"], "10.1038/s41586-021-03185-z")
        self.assertEqual(rec["corrections_noted"][0]["pmid"], "33790472")
        self.assertEqual(find_unlocked_erratum_pmids(parsed, {"33505021"}), ["33790472"])
        self.assertEqual(find_unlocked_erratum_pmids(parsed, {"33505021", "33790472"}), [])

    def test_v2180_audit_remediation_and_horizon_gates(self) -> None:
        """v2.18.0 Packs A+B+C & Option-1 Errata gates: RUN-P4-047, CT.gov native types, live EU CTIS HALTED, ATG4B +0.215, BIOMIND retirement, UX & 7+5 horizon."""
        import csv
        import json
        import re
        import tempfile
        from carbon_als.mmcif_parser import summarize_mmcif_entities

        # 1. RUN-P4-047 JSON (LF-only, decoupled controls & benchmarks, zero >=15-nt oligo leaks)
        r47_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_047_v2180_audit_remediation_and_horizon_eval.json"
        self.assertTrue(r47_fp.is_file(), f"Missing RUN-P4-047 JSON: {r47_fp}")
        raw_bytes = r47_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-047 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r47 = json.loads(raw_txt)
        self.assertTrue(r47.get("controls_passed"))
        self.assertTrue(r47.get("published_benchmark_passed"))
        self.assertEqual(r47["brown2022_atg4b_remediation"]["deltaPSI_3dp"], 0.215)
        self.assertEqual(r47["brown2022_atg4b_remediation"]["tdp_kd_e_psi"], 0.243)
        self.assertEqual(r47["ma2022_moesm6_unc13a_remediation"]["tdp_positive_libraries"], "61/860")
        self.assertEqual(r47["ma2022_moesm6_unc13a_remediation"]["als_ad_libraries"], "1/45")
        self.assertTrue(r47["pdb_32sr_a1kfl_verification"]["phenolic_pyridazine_a1kfl_verified"])

        # 2. Citation lock v2.18.0 (1,288+ PMIDs, 43203776 retired, 1,179+ DOIs, 311+ NCTs) + native CT.gov types + EU CTIS HALTED
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 18, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1288)
        self.assertIn("PMID:43203776", lock.get("banned_mismatched_ids", []))
        self.assertNotIn("43203776", lock.get("pmids", {}))
        self.assertIn("10.1002/alz71967_000914", lock.get("dois", {}))
        self.assertEqual(lock["pmids"]["43166386"].get("pmcid"), "PMC13885121")
        for pid in ("31857710", "32303654", "34008857", "34145292", "40682810", "41171096", "41643661", "42223334"):
            self.assertIn(pid, lock["pmids"], f"Missing v2.18.0 PMID:{pid}")
        for doi in ("10.64898/2026.09.17.752342", "10.64898/2026.10.27.762172", "10.64898/2026.12.16.26369319"):
            self.assertIn(doi, lock["dois"], f"Missing v2.18.0 preprint DOI:{doi}")
        for nct in ("NCT03488524", "NCT07396818", "NCT07703462", "NCT07834450", "NCT07922031"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.18.0 NCT:{nct}")
        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            tr_rows = list(csv.DictReader(fh))
        self.assertGreaterEqual(len(tr_rows), 311)
        for col in ("enrollment_type", "primary_completion_date_type", "completion_date_type"):
            self.assertIn(col, tr_rows[0], f"Missing CT.gov native column {col}")
        intl_obj = json.loads((ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json").read_text(encoding="utf-8"))
        unite = next((t for t in intl_obj.get("trials", []) if t.get("nct") == "EUCT:2025-522580-15-00"), {})
        self.assertEqual(unite.get("st"), "HALTED")
        self.assertEqual(unite.get("cross"), "NCT07023835")
        self.assertEqual(unite.get("sp"), "Zydus Therapeutics Inc.")
        self.assertEqual(str(unite.get("cd", "")), "")

        # 3. Living CSV parity (L10 Tier 4, EV-LIV-007/011 82913, UPD-2026-12-19-10..12)
        with (ROOT / "registries" / "living_evidence_candidates.csv").open(encoding="utf-8-sig") as fh:
            lc_by_id = {r["living_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(lc_by_id["L10"]["scientific_actionability_tier"], "TIER_4_PARKED_INSUFFICIENT_EVIDENCE")
        with (ROOT / "registries" / "living_evidence_candidate_evidence.csv").open(encoding="utf-8-sig") as fh:
            le_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(le_by_id["EV-LIV-007"]["sample_size_n"], "82913")
        self.assertEqual(le_by_id["EV-LIV-011"]["sample_size_n"], "82913")
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 172)
        for uid in ("UPD-2026-12-19-10", "UPD-2026-12-19-11", "UPD-2026-12-19-12"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.18.0")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-047")

        # 4. Compiled Explorer HTML, EALS-034 monograph & Pack B UX anchors
        html_path = ROOT / "docs" / "index.html"
        if not html_path.is_file():
            html_path = ROOT / "reports" / "github_pages" / "docs" / "index.html"
        html_txt = html_path.read_text(encoding="utf-8")
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[89]\.\d+\)")
        for tok in (
            'id="mob-tab-select"',
            'id="p-mob-filters-btn"',
            "How assumptions change the result",
            "Print / Cite Report",
            "Donor-Level Parsers",
            "Halted (Temporary)",
            "DATA_RELEASE_META.slice(1)",
            "hidden sm:grid sm:grid-cols-3 xl:grid-cols-6 gap-2.5",
            "decBadge(p.dec, p.id, p.epi)",
            "['EALS-001','EALS-002','EALS-006','EALS-030','EALS-031','EALS-007','EALS-034','EALS-037']",
            "label-reported 5.7%; raw 5.6%",
            "UPD-2026-12-19-10",
            "UPD-2026-12-19-11",
            "UPD-2026-12-19-12",
        ):
            self.assertIn(tok, html_txt, f"Missing v2.18.0 UX/release token {tok!r}")
        for banned in ("PMID:43203776", "Exon-10a dPSI = +0.243", "ctrl PSI 0.026", "UNITE-ALS safety early termination", "32SR (NLRP3 hERG)"):
            self.assertNotIn(banned, html_txt, f"Retired v2.18.0 string leaked: {banned!r}")
        m_port = re.search(r"^const DATA_PORT = (\[.*\]);$", html_txt, re.M)
        self.assertIsNotNone(m_port)
        port_js = json.loads(m_port.group(1))
        self.assertTrue(all("rkc" in r and "rkt" in r for r in port_js), "Missing competition-rank tie metadata in DATA_PORT")
        mono34 = html_path.parent / "monographs" / "EALS-034.html"
        if mono34.is_file():
            m34_txt = mono34.read_text(encoding="utf-8")
            self.assertIn("+0.215", m34_txt)
            self.assertNotIn("Exon-10a dPSI = +0.243", m34_txt)

        # 5. Semicolon-multiline mmCIF _entity parser regression (PDB 32SR pattern)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "ml_entity.cif"
            p.write_text(
                "data_ML\n#\nloop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n_entity.pdbx_number_of_molecules\n"
                "1 polymer\n;Multiline polymer\ndescription\n;\n1\n"
                "2 non-polymer 'Phenolic-pyridazine A1KFL' 1\n#\n",
                encoding="utf-8",
            )
            es = summarize_mmcif_entities(p)
            self.assertEqual(len(es["polymer_entities"]), 1)
            self.assertEqual(len(es["other_non_polymers"]), 1)
            self.assertIn("A1KFL", es["other_non_polymers"][0]["description"])


if __name__ == "__main__":
    unittest.main()
