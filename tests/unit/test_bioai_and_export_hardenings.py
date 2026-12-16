"""Unit tests for bio-AI, structural, SNP-allele, work-output, and export-sanitization hardenings (#1-#8):
- #1: Public export sanitization (.synapseConfig / Synapse PAT JWT / non-commercial AF3 .cif & PAE / restricted Synapse files)
- #2: Phase 4 release gates (unproven in-silico models barred from green proves_bullets; retired v2.12.9 active-surface mislabels)
- #3 & #8: Work-output AST/freshness/calibration gates (blind alleles[1], unpaginated esearch retmax, stale synthesis, bio-AI benchmark)
- #4: Safe multiallelic & palindromic SNP resolution against GWAS/QTL effect/other alleles
- #5: Cross-docked vs. native co-crystal ligand mode classification on mmCIF files
- #6: Root sanitizer parity across DATA_SUM, DATA_UPDATES, and monograph surfaces (KALRN O60229-2 vs O60229-4)
- #7: Bio-AI calibration registry & AlphaFold 3 Web Server jobpack validator
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from tests._bootstrap import ROOT, ensure_paths

ensure_paths()

from carbon_als.finemapping import resolve_biallelic_variant_from_sumstats  # noqa: E402
from carbon_als.mmcif_parser import classify_docking_mode  # noqa: E402
from carbon_als.release_guards import (  # noqa: E402
    BIOAI_TOOL_CALIBRATION_REGISTRY,
    get_bioai_tool_status,
    validate_af3_web_job_spec,
)


class TestBioAIAndExportHardenings(unittest.TestCase):
    def test_h1_sanitization_blocks_synapse_pat_and_af3_noncommercial_files(self) -> None:
        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import audit_public_sanitization as aps  # noqa: E402

        aps._run_selftest()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fake_jwt = "eyJ0eXAi" + "OiJKV1Qi" + "LCJhbGci" + "OiJIUzI1NiJ9.abc.def"
            (root / ".synapseConfig").write_text(f"[authentication]\nauthtoken = {fake_jwt}\n", encoding="utf-8")
            af3_dir = root / "work" / "phase4_final_synthesis" / "cache" / "af3_returned"
            af3_dir.mkdir(parents=True)
            (af3_dir / "fold_af3_22c_02_model_0.cif").write_text(("data_" + "fold_af3_22c_02") + "\n", encoding="utf-8")
            syn_dir = root / "work" / "phase4_final_synthesis" / "cache" / "synapse_wingo_fujita"
            syn_dir.mkdir(parents=True)
            (syn_dir / "Wingo_NHW.tsv.gz").write_bytes(b"fake")
            (root / "ok.md").write_text("Clean prose referencing syn52363777 accession safely.\n", encoding="utf-8")

            errs = aps.audit_directory(root)
            joined = "\n".join(errs)
            self.assertIn("SECRET_CONFIG_LEAK", joined)
            self.assertIn("NONCOMMERCIAL_AF3_EXPORT", joined)
            self.assertIn("RESTRICTED_SYNAPSE_EXPORT", joined)
            self.assertNotIn("ok.md", joined)

    def test_h2_phase4_unproven_model_polarity_and_retired_v2129_claims(self) -> None:
        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import phase4_gates as p4g  # noqa: E402

        bad_sum = {
            "EALS-055": {
                "triage_v2": {
                    "proves_bullets": [["WRC Loss", "Exploratory AlphaFold 3 cuts NCKAP1 contacts by 80.24%."]],
                    "disproves_bullets": [["Other", "Caveat text."]],
                }
            }
        }
        bad_html = f"const DATA_SUM = {json.dumps(bad_sum)};\nconst DATA_PORT = [];\n"
        errs = p4g.check_unproven_model_polarity_in_dossiers(bad_html)
        self.assertEqual(len(errs), 1)
        self.assertIn("UNPROVEN_MODEL_IN_GREEN_PROVES", errs[0])

        good_sum = {
            "EALS-055": {
                "triage_v2": {
                    "proves_bullets": [["Empirical Loss", "Measured spinal cord RNA loss in NYGC."]],
                    "disproves_bullets": [["Exploratory AF3 Model", "AlphaFold 3 WRC model is strictly unproven."]],
                }
            }
        }
        good_html = f"const DATA_SUM = {json.dumps(good_sum)};\n"
        self.assertEqual(p4g.check_unproven_model_polarity_in_dossiers(good_html), [])

        retired_html = (
            "const DATA_SUM = {\"EALS-053\": \"crystal inhibitor G150 in 9MDC\", "
            "\"EALS-035\": \"spared O60229-4 180.2 kb upstream\", "
            "\"EALS-002\": \"SEP 62 phosphor\", "
            "\"EALS-030\": \"unresolved pending Synapse weights\"};\n"
            "const DATA_UPDATES = [{\"id\": \"UPD-OLD\", \"post\": \"unresolved pending Synapse weights\"}];\n"
        )
        r_errs = p4g.check_active_surface_retired_audit_claims(retired_html)
        joined_r = "\n".join(r_errs)
        self.assertIn("G150", joined_r)
        self.assertIn("O60229-4", joined_r)
        self.assertIn("180.2 kb", joined_r)
        self.assertIn("SEP 62", joined_r)
        self.assertIn("SUPERSEDED_ACTIVE_CLAIM", joined_r)

        # Historical DATA_UPDATES line alone must NOT trigger SUPERSEDED_ACTIVE_CLAIM
        hist_only_html = (
            "const DATA_SUM = {\"EALS-030\": \"resolved in v2.12.9\"};\n"
            "const DATA_UPDATES = [{\"id\": \"UPD-OLD\", \"post\": \"unresolved pending Synapse weights\"}];\n"
        )
        self.assertEqual(p4g.check_active_surface_retired_audit_claims(hist_only_html), [])

    def test_h3_h8_work_output_ast_freshness_and_bioai_calibration_gates(self) -> None:
        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import check_work_outputs as cwo  # noqa: E402

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p23_scripts = root / "work" / "phase23a_test" / "scripts"
            p23_outs = root / "work" / "phase23a_test" / "outputs"
            p23_scripts.mkdir(parents=True)
            p23_outs.mkdir(parents=True)

            # Bad script: blind alleles[1] + unpaginated esearch retmax
            (p23_scripts / "01_bad.py").write_text(
                'url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?retmax=250"\n'
                'alleles = "C/G/T".split("/")\n'
                'alt = alleles[1]\n',
                encoding="utf-8",
            )
            # Bio-AI output missing calibration_gate + synthesis older than sibling leaf
            (p23_outs / "ws1_vina_docking.json").write_text(
                json.dumps({"_meta": {"generated_utc": "2026-12-16T02:00:00Z", "controls_passed": True}, "controls_passed": True}),
                encoding="utf-8",
            )
            (p23_outs / "phase23a_synthesis_summary.json").write_text(
                json.dumps({"_meta": {"generated_utc": "2026-12-16T01:00:00Z", "controls_passed": True}, "controls_passed": True}),
                encoding="utf-8",
            )

            rep = cwo.audit_work_outputs(root, scope="active", phases={23})
            joined = "\n".join(rep["errors"])
            self.assertIn("UNPAGINATED_ESEARCH_RETMAX", joined)
            self.assertIn("BLIND_ENSEMBL_ALLELES_INDEX1", joined)
            self.assertIn("BIOAI_MISSING_CALIBRATION_BENCHMARK", joined)
            self.assertIn("STALE_SYNTHESIS_OLDER_THAN_LEAF", joined)

            # Clean counterpart passes all 4 checks
            (p23_scripts / "01_bad.py").write_text(
                'from carbon_als.finemapping import resolve_biallelic_variant_from_sumstats\n'
                'from carbon_als.release_guards import check_paginated_api_completeness\n'
                'url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?retmax=250&retstart=0"\n',
                encoding="utf-8",
            )
            (p23_outs / "ws1_vina_docking.json").write_text(
                json.dumps({
                    "_meta": {"generated_utc": "2026-12-16T01:00:00Z", "controls_passed": True},
                    "controls_passed": True,
                    "published_benchmark_passed": False,
                    "calibration_gate": {"published_benchmark_passed": False, "decoy": "Apilimod"},
                    "contradictions_and_exclusions": {
                        "adjusted_nulls": ["Apilimod decoy failed"],
                        "opposite_or_companion_arms": ["none"],
                        "unmeasured_denominators": ["none"],
                        "status_downgrades": ["quarantined"],
                        "confounding_notes": ["rigid receptor"],
                    },
                }),
                encoding="utf-8",
            )
            (p23_outs / "phase23a_synthesis_summary.json").write_text(
                json.dumps({
                    "_meta": {"generated_utc": "2026-12-16T02:00:00Z", "controls_passed": True},
                    "controls_passed": True,
                    "contradictions_and_exclusions": {
                        "adjusted_nulls": ["none"],
                        "opposite_or_companion_arms": ["none"],
                        "unmeasured_denominators": ["none"],
                        "status_downgrades": ["none"],
                        "confounding_notes": ["none"],
                    },
                }),
                encoding="utf-8",
            )
            rep_ok = cwo.audit_work_outputs(root, scope="active", phases={23})
            self.assertEqual(rep_ok["errors"], [], rep_ok["errors"])

    def test_h4_resolve_biallelic_variant_from_sumstats(self) -> None:
        # Multiallelic CFL1 rs1939212 (C/G/T): must refuse blind alleles[1] when sumstats omitted
        with self.assertRaises(ValueError):
            resolve_biallelic_variant_from_sumstats("C/G/T")

        # Matching Wingo sumstats C/T selects true ALT=T (not G!)
        cfl1 = resolve_biallelic_variant_from_sumstats("C/G/T", effect_allele="T", other_allele="C")
        self.assertEqual((cfl1["ref"], cfl1["alt"], cfl1["effect_is_alt"], cfl1["sign_multiplier_to_effect"]), ("C", "T", True, 1))
        self.assertTrue(cfl1["is_multiallelic_in_ensembl"])

        # MOBP rs631312 (REF=G is ALS risk, ALT=A protective): sign multiplier flips cleanly to -1
        mobp = resolve_biallelic_variant_from_sumstats("G/A", effect_allele="G", other_allele="A")
        self.assertEqual((mobp["ref"], mobp["alt"], mobp["effect_is_alt"], mobp["sign_multiplier_to_effect"]), ("G", "A", False, -1))

        # Palindromic SPATA2 rs17785991 T/A: rejects ambiguous EAF near 0.50, accepts verified EAF=0.357 vs ref_alt=0.353
        with self.assertRaises(ValueError):
            resolve_biallelic_variant_from_sumstats("T/A", effect_allele="A", other_allele="T", effect_allele_freq=0.49)
        spata2 = resolve_biallelic_variant_from_sumstats(
            "T/A", effect_allele="A", other_allele="T", effect_allele_freq=0.357, ref_alt_freq=0.353
        )
        self.assertTrue(spata2["is_palindromic"] and spata2["effect_is_alt"])

        # Strict biallelic without sumstats is allowed cleanly
        bi = resolve_biallelic_variant_from_sumstats("C/T")
        self.assertEqual((bi["ref"], bi["alt"], bi["resolution_mode"]), ("C", "T", "STRICT_BIALLELIC_NO_SUMSTATS"))

    def test_h5_classify_docking_mode_native_vs_cross_docked_vs_apo(self) -> None:
        cif_9mdc_like = (
            "data_9MDC_MINI\n"
            "loop_\n_atom_site.group_PDB\n_atom_site.label_atom_id\n_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n"
            "_atom_site.Cartn_z\n_atom_site.B_iso_or_equiv\n_atom_site.type_symbol\n_atom_site.occupancy\n"
            "ATOM CA ALA A 10 0.0 0.0 0.0 20.0 C 1.0\n"
            "HETATM C1 A1BJA A 601 2.0 0.0 0.0 18.0 C 1.0\n"
            "HETATM MN MN A 602 4.0 0.0 0.0 15.0 MN 1.0\n"
            "HETATM O HOH A 701 6.0 0.0 0.0 30.0 O 1.0\n#\n"
        )
        cif_apo_like = (
            "data_APO_MINI\n"
            "loop_\n_atom_site.group_PDB\n_atom_site.label_atom_id\n_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n"
            "_atom_site.Cartn_z\n_atom_site.B_iso_or_equiv\n_atom_site.type_symbol\n_atom_site.occupancy\n"
            "ATOM CA ALA A 10 0.0 0.0 0.0 20.0 C 1.0\n"
            "HETATM O HOH A 701 6.0 0.0 0.0 30.0 O 1.0\n#\n"
        )
        with tempfile.TemporaryDirectory() as td:
            p_holo = Path(td) / "9mdc_mini.cif"
            p_apo = Path(td) / "apo_mini.cif"
            p_holo.write_text(cif_9mdc_like, encoding="utf-8")
            p_apo.write_text(cif_apo_like, encoding="utf-8")

            cross = classify_docking_mode(p_holo, "JUJ")
            self.assertEqual(cross["docking_mode"], "CROSS_DOCKED_NON_NATIVE")
            self.assertFalse(cross["is_native_cocrystal"])
            self.assertEqual(cross["native_cocrystal_ligands"], ["A1BJA"])
            self.assertIn("cross-docked JUJ", cross["prose_label_guard"])

            native = classify_docking_mode(p_holo, "A1BJA")
            self.assertEqual(native["docking_mode"], "REDOCKED_NATIVE_COCRYSTAL")
            self.assertTrue(native["is_native_cocrystal"])

            apo = classify_docking_mode(p_apo, "JUJ")
            self.assertEqual(apo["docking_mode"], "APO_STRUCTURE_DOCKING")

    def test_h6_root_sanitizer_fixes_kalrn_o60229_across_all_surfaces(self) -> None:
        p4_scripts = str(ROOT / "work" / "phase4_final_synthesis" / "scripts")
        if p4_scripts not in sys.path:
            sys.path.insert(0, p4_scripts)
        from _public_taxonomy import polish_evergreen_prose, sanitize_public_prose  # noqa: E402

        raw_1 = "Kalirin-7 ENST00000240874.7 / O60229-4 1,663 aa ends 180.2 kb upstream at 124,519,850(+)"
        raw_2 = "MOESM1 DIA quantifies spared O60229-4 [row 5358, 144 kDa Kalirin-7: homogenate p=0.505]"
        out_1 = polish_evergreen_prose(sanitize_public_prose(raw_1))
        out_2 = polish_evergreen_prose(sanitize_public_prose(raw_2))
        self.assertIn("O60229-2 1,663 aa ends 181.2 kb upstream", out_1)
        self.assertNotIn("O60229-4", out_1)
        self.assertIn("C-terminal DUET/TRAD isoform O60229-4 [row 5358, 144 kDa:", out_2)
        self.assertNotIn("spared O60229-4", out_2)

    def test_h7_bioai_registry_and_af3_web_job_validator(self) -> None:
        self.assertEqual(get_bioai_tool_status("synapse_fujita_wingo_qtls")["status"], "VALIDATED_EMPIRICAL")
        self.assertEqual(get_bioai_tool_status("humap3_omnipath_complexes")["status"], "VALIDATED_EMPIRICAL")
        self.assertEqual(get_bioai_tool_status("spliceai_gtex_v10_encori_opencravat")["status"], "VALIDATED_EMPIRICAL")
        self.assertEqual(get_bioai_tool_status("swissadme_boiled_egg_pgp")["status"], "DOMAIN_BOUNDED_OPT_IN")
        self.assertEqual(get_bioai_tool_status("alphafold3_web_multimers")["status"], "EXPLORATORY_UNPROVEN")
        self.assertEqual(get_bioai_tool_status("rigid_autodock_vina")["status"], "QUARANTINED_FAILED_CALIBRATION")
        self.assertEqual(get_bioai_tool_status("c2s_scale_gemma2_2b")["status"], "QUARANTINED_FAILED_CALIBRATION")
        self.assertEqual(get_bioai_tool_status("bindingdb_compound_targets")["status"], "QUARANTINED_FAILED_CALIBRATION")
        self.assertEqual(get_bioai_tool_status("esmfold_api_and_admetai_and_phobius")["status"], "UNAVAILABLE_UPSTREAM")
        self.assertGreaterEqual(len(BIOAI_TOOL_CALIBRATION_REGISTRY), 25)
        with self.assertRaises(KeyError):
            get_bioai_tool_status("nonexistent_engine")

        good_jobs = [{
            "name": "AF3_STMN2_pS62_MINI",
            "sequences": [
                {"proteinChain": {"sequence": "MASD", "count": 1, "modifications": [{"ptmType": "CCD_SEP", "ptmPosition": 3}]}},
                {"ligand": {"ligand": "CCD_ATP", "count": 1}},
                {"ion": {"ion": "MG", "count": 1}},
            ],
        }]
        res_ok = validate_af3_web_job_spec(good_jobs)
        self.assertTrue(res_ok["valid"], res_ok)

        bad_jobs = [{
            "name": "AF3_BAD_LIGAND_AND_PTM",
            "sequences": [
                {"proteinChain": {"sequence": "MAAA", "count": 1, "modifications": [{"ptmType": "CCD_SEP", "ptmPosition": 3}]}},
                {"ligand": {"ligand": "CCD_PLP", "count": 1}},
                {"ligand": {"ligand": "CCD_ATP", "smiles": "CC(=O)O", "count": 1}},
            ],
        }]
        res_bad = validate_af3_web_job_spec(bad_jobs)
        self.assertFalse(res_bad["valid"])
        joined = "\n".join(res_bad["errors"])
        self.assertIn("AF3_PTM_RESIDUE_MISMATCH", joined)
        self.assertIn("AF3_UNSUPPORTED_WEB_LIGAND", joined)
        self.assertIn("AF3_UNSUPPORTED_SMILES_ON_WEB", joined)

    def test_h9_collective_name_pubmed_xml_fallback(self) -> None:
        from carbon_als.public_apis import resolve_live_citations

        gtex_xml = (
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><Article>"
            "<ArticleTitle>The GTEx Consortium atlas of genetic regulatory effects across human tissues.</ArticleTitle>"
            "<Journal><Title>Science</Title><JournalIssue><PubDate><Year>2020</Year></PubDate></JournalIssue></Journal>"
            "<AuthorList><Author><CollectiveName>GTEx Consortium</CollectiveName></Author></AuthorList>"
            "</Article></MedlineCitation><PubmedData><ArticleIdList>"
            "<ArticleId IdType='pubmed'>32913098</ArticleId>"
            "<ArticleId IdType='doi'>10.1126/science.aaz1776</ArticleId>"
            "</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"
        )
        authorless_erratum_xml = (
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><Article>"
            "<ArticleTitle>Correction to 'Pharos 2023'.</ArticleTitle>"
            "<Journal><Title>Nucleic Acids Res</Title><JournalIssue><PubDate><Year>2023</Year></PubDate></JournalIssue></Journal>"
            "<AuthorList></AuthorList>"
            "</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"
        )
        resolved = resolve_live_citations(["PMID:32913098"], _http_get_text=lambda _u: gtex_xml)
        rec = resolved["PMID:32913098"]
        self.assertEqual(rec["first_author"], "GTEx Consortium")
        self.assertEqual(rec["doi"], "10.1126/science.aaz1776")

        with self.assertRaisesRegex(LookupError, "first_author_36744505"):
            resolve_live_citations(["PMID:36744505"], _http_get_text=lambda _u: authorless_erratum_xml)

    def test_h10_named_version_pmid_drift_gate(self) -> None:
        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from phase4_gates import check_named_version_pmid_drift  # noqa: E402

        mock_lock = {
            "pmids": {
                "33973408": {"title": "hu.MAP 2.0: integration of over 15,000 proteomic experiments builds a global compendium of human multiprotein assemblies."},
                "40425816": {"title": "hu.map3.0: atlas of human protein complexes by integration of >25,000 proteomic experiments."},
                "24297251": {"title": "starBase v2.0: decoding miRNA-ceRNA, miRNA-ncRNA and protein-RNA interaction networks from large-scale CLIP-Seq data."},
            }
        }
        with tempfile.TemporaryDirectory() as td:
            lk = Path(td) / "lock.json"
            lk.write_text(json.dumps(mock_lock), encoding="utf-8")

            bad_errs = check_named_version_pmid_drift([("test", "Complex verified in hu.MAP 3.0 (PMID:33973408).")], lk)
            self.assertTrue(any("NAMED_VERSION_PMID_DRIFT" in e and "33973408" in e for e in bad_errs), bad_errs)

            ok_errs = check_named_version_pmid_drift(
                [
                    ("test", "Complex verified in hu.MAP 3.0 (PMID:40425816)."),
                    ("test2", "ENCORI CLIP-seq (starBase 2.0 lineage, PMID:24297251) confirms occupancy."),
                    ("test3", "hu.MAP 3.0 supersedes hu.MAP 2.0 (PMID:33973408)."),
                ],
                lk,
            )
            self.assertEqual(ok_errs, [])

    def test_h11_release_bullet_bold_and_dynamic_workbench_gate(self) -> None:
        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from phase4_gates import check_release_bullet_bold_and_dynamic_workbench  # noqa: E402

        ok_html = 'const DATA_RELEASE_META = [{"tag":"v2.12.11","bullets":["Short Boldable Prefix: body text."]}];'
        self.assertEqual(check_release_bullet_bold_and_dynamic_workbench(ok_html, ROOT), [])

        long_prefix = "A" * 68 + ": body text that would silently fail to bold."
        bad_html = f'const DATA_RELEASE_META = [{{"tag":"v2.12.11","bullets":[{json.dumps(long_prefix)}]}}];'
        bad_errs = check_release_bullet_bold_and_dynamic_workbench(bad_html, ROOT)
        self.assertTrue(any("RELEASE_BULLET_UNBOLDED" in e for e in bad_errs), bad_errs)

    def test_h12_evaluate_binary_classifier_small_n(self) -> None:
        from carbon_als.io_guards import evaluate_binary_classifier_small_n

        # Exact SwissADME matched A-L n=17 benchmark (10 CNS+, 7 CNS-; TP=6, TN=7, FP=0, FN=4)
        y_true = [1] * 10 + [0] * 7
        y_pred = [1] * 6 + [0] * 4 + [0] * 7
        y_ord = [3, 3, 3, 3, 2, 2, 1, 1, 1, 0] + [1, 0, 0, 0, 0, 0, 0]
        res = evaluate_binary_classifier_small_n(y_true, y_pred, y_score=y_ord)
        self.assertEqual((res["tp"], res["tn"], res["fp"], res["fn"]), (6, 7, 0, 4))
        self.assertAlmostEqual(res["sensitivity"], 0.6, places=4)
        self.assertAlmostEqual(res["specificity"], 1.0, places=4)
        self.assertEqual(res["specificity_ci95_clopper_pearson"], [0.5904, 1.0])
        self.assertAlmostEqual(res["native_binary_auroc"], 0.8, places=4)
        self.assertAlmostEqual(res["custom_score_auroc"], 0.9214, places=4)
        with self.assertRaises(ValueError):
            evaluate_binary_classifier_small_n([1, 1, 1], [1, 0, 1])


if __name__ == "__main__":
    unittest.main()
