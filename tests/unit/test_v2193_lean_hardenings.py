"""Clean-clone-safe unit and prospective gate tests for v2.19.3 lean-cut hardenings (H1–H4)."""

from __future__ import annotations

import ast
import gzip
import re
import tempfile
import unittest
from pathlib import Path

from tests._bootstrap import ROOT, ensure_paths

ensure_paths()

import audit_public_sanitization as aps  # noqa: E402
from carbon_als.citation_lock import upsert_pmid, validate_citation_lock_integrity  # noqa: E402
from carbon_als.loaders import load_gnomad_v41_gene_constraints, load_yadav_spinal_snrna  # noqa: E402
from carbon_als.public_apis import normalize_ctgov_study, parse_pubmed_efetch_xml  # noqa: E402


def _audit_lock_refresh_script_ast(source_text: str, label: str) -> list[str]:
    """AST gate ensuring >=53a lock refresh scripts use carbon_als.citation_lock and avoid raw lock dict writes."""
    errs: list[str] = []
    tree = ast.parse(source_text, filename=label)
    imported_cl = False
    called_funcs: set[str] = set()
    raw_bucket_writes: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and "citation_lock" in node.module:
            imported_cl = True
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if "citation_lock" in alias.name:
                    imported_cl = True
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                called_funcs.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                called_funcs.add(node.func.attr)
        elif isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Subscript) and isinstance(tgt.value, ast.Subscript):
                    inner_slice = tgt.value.slice
                    if isinstance(inner_slice, ast.Constant) and inner_slice.value in {"pmids", "dois", "ncts"}:
                        raw_bucket_writes.append(f"line {node.lineno}: raw write to [{inner_slice.value!r}][...]")

    if not imported_cl:
        errs.append(f"{label}: must import from carbon_als.citation_lock")
    if not (called_funcs & {"upsert_pmid", "upsert_doi", "upsert_nct"}):
        errs.append(f"{label}: must call citation_lock upsert_* helper")
    if "validate_citation_lock_integrity" not in called_funcs:
        errs.append(f"{label}: must call validate_citation_lock_integrity before writing lock")
    errs.extend(f"{label}: {w}" for w in raw_bucket_writes)
    return errs


class TestH1PublicAllowlistSanitization(unittest.TestCase):
    def test_allowlist_blocks_noncanonical_work_dirs_without_private_codenames(self) -> None:
        self.assertTrue(aps._is_noncanonical_work_path("work/phase28_intake/report.md"))
        self.assertTrue(aps._is_noncanonical_work_path("work/.private_cc_by_nc_cache/a.json"))
        self.assertTrue(aps._is_noncanonical_work_path("work/any_new_private_dir/x.py"))
        self.assertFalse(aps._is_noncanonical_work_path("work/phase4_final_synthesis/outputs/run_p4_001.json"))
        self.assertFalse(aps._is_noncanonical_work_path("docs/index.html"))
        src = (ROOT / "scripts" / "audit_public_sanitization.py").read_text(encoding="utf-8")
        self.assertNotIn("campaign_" + "stop_als", src)
        self.assertNotIn("serendipity_" + "lightbulb_log", src)


class TestH2GnomadFallbackAndStrictGuard(unittest.TestCase):
    def test_gnomad_fallback_bool_coercion_and_strict_missing(self) -> None:
        tsv_lines = [
            "gene\ttranscript\tmane_select\tcanonical\tlof.oe_ci.upper\tlof.pLI\tchromosome",
            "S1PR5\tENST00000333430\ttrue\ttrue\tNA\tNA\tchr19",
            "S1PR5\tENST00000590601\tfalse\tfalse\t1.286\t0.4372\tchr19",
            "MAPKAPK2\tENST00000367103\ttrue\ttrue\t0.303\t1.0\tchr1",
            "MAPKAPK2\tENST00000999999\tfalse\tfalse\t0.999\t0.01\tchr1",
        ]
        with tempfile.TemporaryDirectory() as td:
            fp = Path(td) / "mock_gnomad_v41.tsv"
            fp.write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")
            res = load_gnomad_v41_gene_constraints(["S1PR5", "MAPKAPK2", "CD40LG"], gnomad_tsv=fp)
            self.assertEqual(set(res.keys()), {"S1PR5", "MAPKAPK2"})
            # S1PR5 fell back from null-LOEUF MANE Select ENST00000333430
            s5 = res["S1PR5"]
            self.assertEqual(s5["transcript"], "ENST00000590601")
            self.assertFalse(s5["mane_select"])
            self.assertFalse(s5["canonical"])
            self.assertTrue(s5["mane_fallback_used"])
            self.assertEqual(s5["null_loeuf_mane_transcript"], "ENST00000333430")
            self.assertEqual(s5["chromosome"], "chr19")
            self.assertEqual(s5["source_version"], "mock_gnomad_v41.tsv")
            # MAPKAPK2 used MANE Select directly (string 'false' on alt did not win)
            mk2 = res["MAPKAPK2"]
            self.assertEqual(mk2["transcript"], "ENST00000367103")
            self.assertTrue(mk2["mane_select"])
            self.assertFalse(mk2["mane_fallback_used"])
            self.assertIsNone(mk2["null_loeuf_mane_transcript"])
            # strict_all_found raises KeyError listing missing chrX gene CD40LG
            with self.assertRaisesRegex(KeyError, "CD40LG"):
                load_gnomad_v41_gene_constraints(["S1PR5", "CD40LG"], gnomad_tsv=fp, strict_all_found=True)


class TestH3CitationLockAndPublicApis(unittest.TestCase):
    def test_erratum_editorial_author_and_primary_blank_rejection(self) -> None:
        xml_bytes = b"""<?xml version="1.0"?>
        <PubmedArticleSet>
          <PubmedArticle>
            <MedlineCitation>
              <PMID>37861274</PMID>
              <Article>
                <Journal><ISOAbbreviation>Amyotroph Lateral Scler</ISOAbbreviation>
                  <JournalIssue><PubDate><Year>2023</Year></PubDate></JournalIssue>
                </Journal>
                <ArticleTitle>Correction notice.</ArticleTitle>
                <PublicationTypeList><PublicationType>Published Erratum</PublicationType></PublicationTypeList>
              </Article>
            </MedlineCitation>
            <PubmedData><ArticleIdList><ArticleId IdType="doi">10.1080/test.err</ArticleId></ArticleIdList></PubmedData>
          </PubmedArticle>
        </PubmedArticleSet>"""
        parsed = parse_pubmed_efetch_xml(xml_bytes)
        self.assertEqual(parsed["37861274"]["first_author"], "Amyotroph Lateral Scler Editorial")

        lock: dict = {"pmids": {}, "dois": {}, "ncts": {}}
        err_rec = upsert_pmid(
            lock,
            "37861274",
            {"title": "Correction", "journal": "", "first_author": "", "pub_types": ["Published Erratum"]},
        )
        self.assertEqual(err_rec["first_author"], "Published Erratum")

        # Primary article with explicitly blank first_author must fail closed
        with self.assertRaisesRegex(ValueError, "requires non-empty 'first_author'"):
            upsert_pmid(lock, "28662296", {"title": "Fingolimod ALS", "first_author": "", "pub_types": ["Journal Article"]})

        # Partial update must preserve existing populated author & title
        upsert_pmid(lock, "28662296", {"title": "Fingolimod ALS", "first_author": "Berry JD", "journal": "Ann Clin Transl Neurol"})
        patched = upsert_pmid(lock, "28662296", {"title": "", "first_author": "", "pmcid": "PMC555"})
        self.assertEqual(patched["title"], "Fingolimod ALS")
        self.assertEqual(patched["first_author"], "Berry JD")
        self.assertEqual(patched["pmcid"], "PMC555")
        self.assertEqual(validate_citation_lock_integrity(lock), [])

    def test_normalize_ctgov_study_emits_intervention_details_and_outcome_measures(self) -> None:
        raw = {
            "hasResults": True,
            "protocolSection": {
                "identificationModule": {"nctId": "NCT01884571", "briefTitle": "Basiliximab Regimen"},
                "statusModule": {"overallStatus": "COMPLETED"},
                "designModule": {"studyType": "INTERVENTIONAL"},
                "armsInterventionsModule": {
                    "interventions": [
                        {"name": "Basiliximab", "type": "BIOLOGICAL", "description": "IV anti-CD25"},
                        {"name": "Tacrolimus", "type": "DRUG", "description": "PO"},
                    ]
                },
            },
            "resultsSection": {
                "outcomeMeasuresModule": {
                    "outcomeMeasures": [
                        {
                            "type": "PRIMARY",
                            "title": "ALSFRS-R Total Score",
                            "description": "Fingolimod vs Placebo Weeks 0-4",
                            "timeFrame": "Weeks 0 to 4",
                        }
                    ]
                }
            },
        }
        norm = normalize_ctgov_study(raw)
        self.assertEqual(norm["intervention_count"], 2)
        self.assertEqual(norm["intervention_details"][0]["type"], "BIOLOGICAL")
        oms = norm["results_highlights"]["outcome_measures"]
        self.assertEqual(len(oms), 1)
        self.assertEqual(oms[0]["description"], "Fingolimod vs Placebo Weeks 0-4")
        self.assertEqual(oms[0]["time_frame"], "Weeks 0 to 4")

    def test_prospective_53a_plus_citation_lock_ast_gate(self) -> None:
        good_src = (
            "from carbon_als.citation_lock import upsert_pmid, validate_citation_lock_integrity\n"
            "def run(lk):\n    upsert_pmid(lk, '12345678', {'title': 'T', 'first_author': 'A B'})\n"
            "    assert not validate_citation_lock_integrity(lk)\n"
        )
        bad_src = "def run(lk):\n    lk['pmids']['12345678'] = {'title': 'T'}\n"
        self.assertEqual(_audit_lock_refresh_script_ast(good_src, "53a_good.py"), [])
        bad_errs = _audit_lock_refresh_script_ast(bad_src, "53a_bad.py")
        self.assertGreaterEqual(len(bad_errs), 3, bad_errs)

        # Enforce prospectively across all real >=53a refresh scripts
        p4_scripts = ROOT / "work" / "phase4_final_synthesis" / "scripts"
        if p4_scripts.is_dir():
            for fp in sorted(p4_scripts.glob("*a_refresh_citations_lock_*.py")):
                m = re.match(r"^(\d+)a_refresh_citations_lock_", fp.name)
                if m and int(m.group(1)) >= 53:
                    errs = _audit_lock_refresh_script_ast(fp.read_text(encoding="utf-8"), fp.name)
                    self.assertEqual(errs, [], f"Prospective >=53a citation_lock gate failed: {errs}")


class TestH4YadavSpinalLoader(unittest.TestCase):
    def test_yadav_loader_normalizes_astrcytes_exact_mn_and_sub1cpm_dropout(self) -> None:
        meta_rows = [
            ",nCount_RNA,nFeature_RNA,percent.mt,top_level_annotation,subtype_annotation,sample",
            "c1-1_2,1000000,500,1.0,Neurons,Motoneurons,s1",
            "c2-1_2,1000000,500,1.0,Neurons,MN-like-noise,s1",
            "c3-1_2,1000000,500,1.0,Astrcytes,Astro-1,s1",
            "c4-1_2,1000000,500,1.0,OPC,OPC-1,s1",
            "c5-1_2,1000000,500,1.0,Microglia,Micro-1,s1",
        ]
        count_rows = [
            ",c1.1_2,c2.1_2,c3.1_2,c4.1_2,c5.1_2",
            "CHAT,120,0,0,0,0",
            "ATP1A3,0,0,0,0.06,0",
            "TMEM173,0,0,5,0,50",
            "DEADGENE,0,0,0,0,0",
        ]
        with tempfile.TemporaryDirectory() as td:
            yd = Path(td)
            with gzip.open(yd / "GSE190442_aggregated_metadata_postqc.csv.gz", "wt", encoding="utf-8", newline="") as fh:
                fh.write("\n".join(meta_rows) + "\n")
            with gzip.open(yd / "GSE190442_aggregated_counts_postqc.csv.gz", "wt", encoding="utf-8", newline="") as fh:
                fh.write("\n".join(count_rows) + "\n")

            out = load_yadav_spinal_snrna(
                ["CHAT", "ATP1A3", "STING1", "DEADGENE", "NOT_IN_MATRIX"],
                verify_hash=False,
                yadav_dir=yd,
            )
            self.assertEqual(out["aggregation"], "pooled_atlas_cpm")
            # Exact Motoneurons == 1 (MN-like-noise excluded); Astrcytes -> Astrocytes; OPC -> OPCs
            self.assertEqual(out["lineage_nuclei_counts"]["Motoneurons"], 1)
            self.assertEqual(out["lineage_nuclei_counts"]["Astrocytes"], 1)
            self.assertEqual(out["lineage_nuclei_counts"]["OPCs"], 1)
            self.assertNotIn("Astrcytes", out["lineage_nuclei_counts"])
            self.assertEqual(out["genes_cpm"]["CHAT"]["Motoneurons"], 120.0)
            self.assertEqual(out["genes_cpm"]["ATP1A3"]["OPCs"], 0.06)
            self.assertEqual(out["genes_cpm"]["ATP1A3"]["Motoneurons"], 0.0)
            self.assertEqual(out["resolved_aliases"], {"STING1": "TMEM173"})
            self.assertEqual(out["genes_cpm"]["STING1"]["Microglia"], 50.0)
            self.assertEqual(out["missing_from_matrix_genes"], ["NOT_IN_MATRIX"])
            self.assertEqual(out["zero_total_umi_genes"], ["DEADGENE"])
            # Low-capture sub-1 CPM catches BOTH ATP1A3 (0.06 OPC) and DEADGENE (0.0)
            self.assertEqual(out["low_capture_sub1cpm_genes"], ["ATP1A3", "DEADGENE"])
            self.assertIn("Motoneurons", out["zero_cpm_lineages_by_gene"]["ATP1A3"])


class TestPreWave6ACwoGates(unittest.TestCase):
    def test_preprint_doi_regex_parity_and_wave6a_cwo_gates(self) -> None:
        from carbon_als import public_apis as pa
        import check_work_outputs as cwo

        # 0. Exact regex parity between public_apis and standalone check_work_outputs
        self.assertEqual(cwo._PREPRINT_DOI_RE.pattern, pa._PREPRINT_DOI_RE.pattern)

        # 1. Gate 2A: LINEAR_UNIT_MISLABELED_LOG2FC (catches linear bug; spares true fixed point 5.91)
        errs_bad_lin: list[str] = []
        cwo._scan_scale_and_perm_provenance(
            {"node": {"mean_rpm_a": 12.0, "mean_rpm_b": 2.0, "delta_rpm": 10.0, "log2fc": 10.0}},
            "test.json",
            errs_bad_lin,
        )
        self.assertTrue(any("LINEAR_UNIT_MISLABELED_LOG2FC" in e for e in errs_bad_lin), errs_bad_lin)

        errs_fp: list[str] = []
        cwo._scan_scale_and_perm_provenance(
            {"node": {"mean_rpm_a": 5.91, "mean_rpm_b": 0.0, "delta_rpm": 5.91, "log2fc": 5.91}},
            "test.json",
            errs_fp,
        )
        self.assertEqual(errs_fp, [], f"Fixed-point log2((5.91+0.1)/0.1)≈5.91 must not false-trigger: {errs_fp}")

        # 2. Gate 2B: MONTE_CARLO_MISLABELED_EXACT_PERM in status_digest (spares shared exact p)
        errs_mc: list[str] = []
        cwo._scan_scale_and_perm_provenance(
            {
                "tests": {"mc_t": {"method": "MONTE_CARLO_10000", "perm_p": 0.042, "exact_perm_p": 0.042}},
                "status_digest": {"headline": "Adult Lumbar exact perm p=0.042"},
            },
            "test.json",
            errs_mc,
        )
        self.assertTrue(any("MONTE_CARLO_MISLABELED_EXACT_PERM" in e for e in errs_mc), errs_mc)

        errs_mc_ok: list[str] = []
        cwo._scan_scale_and_perm_provenance(
            {
                "tests": {"mc_t": {"method": "MONTE_CARLO_10000", "perm_p": 0.042}},
                "status_digest": {"headline": "Adult Lumbar MC perm p=0.042"},
            },
            "test.json",
            errs_mc_ok,
        )
        self.assertEqual(errs_mc_ok, [])

        # 3. Gate 2C: scalar stem fallback in _check_bh_fdr_monotonicity_dict (immune to _min_possible_p!)
        errs_bh: list[str] = []
        cwo._check_bh_fdr_monotonicity_dict(
            {"strex_exact_perm_p": 0.08, "strex_bh_fdr": 0.04, "strex_min_possible_p": 0.20},
            "test.json",
            "root",
            errs_bh,
        )
        self.assertTrue(any("BH_FDR_LESS_THAN_P" in e for e in errs_bh), errs_bh)

        errs_bh_ok: list[str] = []
        cwo._check_bh_fdr_monotonicity_dict(
            {"strex_exact_perm_p": 0.08, "strex_bh_fdr": 0.12, "strex_min_possible_p": 0.20},
            "test.json",
            "root",
            errs_bh_ok,
        )
        self.assertEqual(errs_bh_ok, [])

        # 4. Gate 2D: IMPOSSIBLE_PERM_POWER_CLAIM
        errs_pow: list[str] = []
        cwo._scan_recursive_invariants(
            {"dpp6": {"min_possible_p": 0.10, "dpp6_powered": True}},
            "test.json",
            errs_pow,
        )
        self.assertTrue(any("IMPOSSIBLE_PERM_POWER_CLAIM" in e for e in errs_pow), errs_pow)

        errs_pow_ok: list[str] = []
        cwo._scan_recursive_invariants(
            {"dpp6": {"min_possible_p": 0.10, "dpp6_powered": False}},
            "test.json",
            errs_pow_ok,
        )
        self.assertEqual(errs_pow_ok, [])


if __name__ == "__main__":
    unittest.main()
