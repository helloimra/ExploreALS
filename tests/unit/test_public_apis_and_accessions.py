"""Unit tests for carbon_als.public_apis, carbon_als.skill_cli, carbon_als.accessions, _flagship_common, and lazy __init__."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path

from tests._bootstrap import ROOT, ensure_paths

ensure_paths()


class TestSkillCLIAndLazyInit(unittest.TestCase):
    def test_chembl_sanitizer_offtarget_filter_banner_strip_and_cache(self) -> None:
        from carbon_als.skill_cli import (
            filter_offtarget_liabilities,
            parse_json_ignoring_banner,
            run_skill_cli_to_file,
            sanitize_chembl_filters,
        )

        self.assertEqual(
            sanitize_chembl_filters(["molecule_properties__mw_freebase__range=175,285", "max_phase=4"]),
            ["molecule_properties__mw_freebase__gte=175", "molecule_properties__mw_freebase__lte=285", "max_phase=4"],
        )
        kept = filter_offtarget_liabilities(
            [{"molecule_chembl_id": "CHEMBL_A"}, {"molecule_chembl_id": "CHEMBL_B"}],
            {"CHEMBL_A": 12.0, "CHEMBL_B": 4500.0},
        )
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0]["molecule_chembl_id"], "CHEMBL_B")
        self.assertEqual(kept[0]["min_known_offtarget_ic50_nM"], 4500.0)

        raw_banner = '[NOTICE] AlphaGenome research-only terms apply.\nWarning: cached schema\n  {"avi_phred": 5.67, "ok": [1, 2]}\n'
        self.assertEqual(parse_json_ignoring_banner(raw_banner), {"avi_phred": 5.67, "ok": [1, 2]})

        with tempfile.TemporaryDirectory() as td:
            cf = Path(td) / "cached.json"
            cf.write_text('{"cached_ok": true, "n": 42}', encoding="utf-8")
            res = run_skill_cli_to_file(ROOT / "nonexistent_script.py", ["noop"], cf, use_cache=True)
            self.assertEqual(res, {"cached_ok": True, "n": 42})

    def test_pep562_lazy_carbon_als_init_defers_heavy_imports(self) -> None:
        res = subprocess.run(
            [
                sys.executable,
                "-c",
                "import sys; sys.path.insert(0, 'src'); import carbon_als; "
                "assert 'pandas' not in sys.modules and 'scipy' not in sys.modules, 'Eager heavy import!'; "
                "assert hasattr(carbon_als.accessions, 'legacy_to_accession')",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


class TestAccessionsAndFlagshipCommon(unittest.TestCase):
    def test_accession_bijection_fuzzy_resolver_and_prose_translator_hermetic(self) -> None:
        from carbon_als.accessions import (
            AMBIGUOUS_SHORT_BIO_TOKENS,
            accession_to_legacy,
            legacy_to_accession,
            resolve_candidate_query,
            translate_legacy_tokens_in_prose,
        )

        # Synthetic rank & subnode maps keep this unit test 100% decoupled from live registry CSVs
        rk_map = {3: "EALS-006", 4: "EALS-030", 11: "EALS-053", 12: "EALS-054", 13: "EALS-055", 14: "EALS-056"}
        sub_slug = {"scfd1": ("EALS-015", "EALS-015.1")}

        for legacy, acc in (
            ("C006", "EALS-006"),
            ("S06", "EALS-030"),
            ("DN-13", "EALS-046"),
            ("L01", "EALS-053"),
            ("L02", "EALS-054"),
            ("L03", "EALS-055"),
            ("L04", "EALS-056"),
            ("C015-N1", "EALS-015.1"),
        ):
            self.assertEqual(legacy_to_accession(legacy), acc)
            self.assertEqual(accession_to_legacy(acc), legacy)

        for q_in, exp_pair in (
            ("c006", ("EALS-006", None)),
            ("c6", ("EALS-006", None)),
            ("eals6", ("EALS-006", None)),
            ("006", ("EALS-006", None)),
            ("#3", ("EALS-006", None)),
            ("#4", ("EALS-030", None)),
            ("kcnq2", ("EALS-006", None)),
            ("dn013", ("EALS-046", None)),
            ("dn-13", ("EALS-046", None)),
            ("d013", ("EALS-046", None)),
            ("maob", ("EALS-046", None)),
            ("s06", ("EALS-030", None)),
            ("sarm1", ("EALS-030", None)),
            ("l01", ("EALS-053", None)),
            ("cgas", ("EALS-053", None)),
            ("#11", ("EALS-053", None)),
            ("l02", ("EALS-054", None)),
            ("nadsyn1", ("EALS-054", None)),
            ("#12", ("EALS-054", None)),
            ("l03", ("EALS-055", None)),
            ("cyfip2", ("EALS-055", None)),
            ("#13", ("EALS-055", None)),
            ("l04", ("EALS-056", None)),
            ("dnajc7", ("EALS-056", None)),
            ("#14", ("EALS-056", None)),
            ("scfd1", ("EALS-015", "EALS-015.1")),
            ("c015-n2", ("EALS-015", "EALS-015.2")),
            ("eals-015.2", ("EALS-015", "EALS-015.2")),
        ):
            self.assertEqual(resolve_candidate_query(q_in, rk_map, sub_slug), exp_pair, q_in)

        self.assertEqual(resolve_candidate_query("sod1", rk_map, sub_slug), (None, None))
        self.assertTrue({"c3", "c9"}.issubset(AMBIGUOUS_SHORT_BIO_TOKENS))
        self.assertEqual(
            translate_legacy_tokens_in_prose("Pair S06 with C006, L01, L02, L03, L04, and C015-N1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)"),
            "Pair EALS-030 with EALS-006, EALS-053, EALS-054, EALS-055, EALS-056, and EALS-015.1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)",
        )
        self.assertEqual(
            translate_legacy_tokens_in_prose("LINKED_TO_C005_TMS; DN-10..12; C017-N1..N4; 01_c019_als_glia.py"),
            "LINKED_TO_EALS-005_TMS; EALS-043\u2013EALS-045; EALS-017.1\u2013EALS-017.4; 01_c019_als_glia.py",
        )

    def test_flagship_verified_check_blocks_mismatches_and_raw_tuples(self) -> None:
        from _flagship_common import assert_close, assert_equal, print_audit_report

        ok_chk = assert_equal("unit_eq", "PASS_CLEAN_GE2MM", "PASS_CLEAN_GE2MM")
        self.assertEqual(ok_chk.status, "PASS")
        for bad_fn in (
            lambda: assert_equal("corrupt_eq", "WARN", "PASS_CLEAN_GE2MM"),
            lambda: assert_close("corrupt_num", 0.51, 0.14, rtol=1e-4),
            lambda: print_audit_report("TEST", "raw_tuple", [("unasserted", "A", "B", "PASS")], "note"),  # type: ignore[list-item]
        ):
            with redirect_stdout(io.StringIO()):
                with self.assertRaises(AssertionError) as ctx:
                    bad_fn()
            self.assertIn("[FAIL]", str(ctx.exception))


class TestPublicAPIsHelpers(unittest.TestCase):
    def test_ctgov_normalization_results_diff_program_concordance_and_benchmark(self) -> None:
        from carbon_als.public_apis import (
            assert_ctgov_program_concordance,
            build_primary_source_card,
            diff_ctgov_vs_locked_ledger,
            normalize_ctgov_study,
            sanitize_ctgov_results,
            should_surface_clinical_trial_benchmark,
        )

        ct = normalize_ctgov_study(
            {
                "hasResults": True,
                "protocolSection": {
                    "identificationModule": {"nctId": "NCT04374136", "briefTitle": "INFRONT-3 &amp; Phase 3"},
                    "statusModule": {"overallStatus": "TERMINATED", "whyStopped": "Did not meet &lt;i&gt;primary&lt;/i&gt;"},
                    "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Alector"}},
                    "designModule": {"enrollmentInfo": {"count": 119, "type": "ACTUAL"}, "phases": ["PHASE3"]},
                    "armsInterventionsModule": {"interventions": [{"name": "AL001"}]},
                },
            }
        )
        self.assertEqual((ct["status"], ct["overall_status"]), ("TERMINATED", "TERMINATED"))
        self.assertNotIn("&amp;", ct["title"])
        self.assertNotIn("&lt;", ct["why_stopped"] or "")

        ct_obs = normalize_ctgov_study(
            {
                "hasResults": False,
                "protocolSection": {
                    "identificationModule": {"nctId": "NCT07259980", "briefTitle": "Tofersen Registry", "secondaryIdInfos": [{"id": "233AS402"}]},
                    "statusModule": {"overallStatus": "RECRUITING"},
                    "designModule": {"studyType": "OBSERVATIONAL", "patientRegistry": True, "enrollmentInfo": {"count": 150}},
                    "conditionsModule": {"conditions": ["Amyotrophic Lateral Sclerosis"]},
                    "outcomesModule": {"primaryOutcomes": [{"measure": f"O{i}", "timeFrame": "5y"} for i in range(16)]},
                },
            }
        )
        self.assertEqual((ct_obs["study_type"], ct_obs["patient_registry"], ct_obs["n_primary_outcomes"]), ("OBSERVATIONAL", True, 16))
        self.assertEqual(ct_obs["secondary_ids"], ["233AS402"])

        ct_res = normalize_ctgov_study(
            {
                "hasResults": True,
                "protocolSection": {"identificationModule": {"nctId": "NCT04066244", "briefTitle": "BLZ945 ALS"}, "statusModule": {"overallStatus": "TERMINATED"}, "designModule": {"studyType": "INTERVENTIONAL", "enrollmentInfo": {"count": 28}}},
                "resultsSection": {
                    "outcomeMeasuresModule": {"outcomeMeasures": [{"title": "Cohort 5: Cardiac Valve Thickness"}]},
                    "adverseEventsModule": {
                        "eventGroups": [{"title": "Total", "seriousNumAffected": 5, "seriousNumAtRisk": 28, "otherNumAffected": 24}],
                        "seriousEvents": [{"term": "Transaminases increased", "stats": [{"numAffected": 1}]}],
                    },
                },
            }
        )
        self.assertEqual(ct_res["results_highlights"]["total_serious_affected"], 5)
        self.assertEqual(ct_res["results_highlights"]["top_serious_events"][0]["term"], "Transaminases increased")

        diff = diff_ctgov_vs_locked_ledger(
            {"overall_status": "RECRUITING", "phases": ["PHASE2"], "enrollment": 380, "has_results": False, "primary_completion_date": "2027-02-28", "completion_date": "2027-05-31", "last_update_post_date": "2026-12-03"},
            {"overall_status": "RECRUITING", "phases": "PHASE2", "enrollment": "380", "has_results": "false", "primary_completion_date": "2026-10-31", "completion_date": "2027-10-31", "last_update_post_date": "2026-10-05"},
        )
        self.assertEqual(set(diff.keys()), {"primary_completion_date", "completion_date", "last_update_post_date"})

        norm_g = {"nct_id": "NCT05842941", "title": "HEALEY ALS Platform Trial - Regimen G DNL343", "interventions": ["DNL343", "Matching Placebo"]}
        self.assertTrue(assert_ctgov_program_concordance("DNL343", r"DNL343|Regimen\s+G", norm_g, fail_loud=True)["concordant"])
        self.assertFalse(assert_ctgov_program_concordance("SPG302", r"SPG302|Tazbentetol", norm_g, fail_loud=False)["concordant"])
        with self.assertRaises(ValueError) as ctx_pg:
            assert_ctgov_program_concordance("SPG302", r"SPG302|Tazbentetol", norm_g, fail_loud=True)
        self.assertIn("CTGOV_PROGRAM_LABEL_MISMATCH", str(ctx_pg.exception))

        self.assertEqual(sanitize_ctgov_results({"p_value_raw": "==0.9203", "note": "DDR \\<1 in <i>SOD1</i> ALS; p == 0.05"}), {"p_value_raw": "0.9203", "note": "DDR <1 in SOD1 ALS; p=0.05"})
        self.assertEqual(should_surface_clinical_trial_benchmark({"start_date": "2017-06-22", "completion_date": "2019-11-25", "overall_status": "TERMINATED", "enrollment": 143, "has_results": True}), (True, "MULTIYEAR_BENCHMARK_COMPLETED_OR_TERMINATED_GE_CUTOFF"))
        self.assertEqual(should_surface_clinical_trial_benchmark({"start_date": "2010-01-01", "completion_date": "2012-06-01", "overall_status": "COMPLETED", "enrollment": 120})[0], False)

        with self.assertRaises(ValueError) as ctx_card:
            build_primary_source_card(
                source_id="PMC13710668",
                assay_compartment="plasma",
                denominators={"enrolled": 119},
                model_system_and_age="human FTD-GRN",
                flip_side_symmetry={"protective_inhibited": "", "pathogenic_bypassed": "x", "assay_ceiling_vs_falsification": "y"},
            )
        self.assertIn("PRIMARY_SOURCE_CARD_INCOMPLETE_FLIP_SIDE", str(ctx_card.exception))
        card = build_primary_source_card(
            source_id="PMC13710668",
            assay_compartment="plasma vs CSF",
            denominators={"enrolled": 119, "fas_symptomatic": 102},
            model_system_and_age="human FTD-GRN adults",
            flip_side_symmetry={"protective_inhibited": "Sortilin uptake", "pathogenic_bypassed": "Intralysosomal rescue", "assay_ceiling_vs_falsification": "FALSIFIED_SUBCLASS"},
        )
        self.assertEqual(card["denominators"]["fas_symptomatic"], 102)

    def test_europepmc_punctuation_lock_delta_preprint_live_citations_and_pubmed_ids(self) -> None:
        from carbon_als.public_apis import (
            compute_lock_delta_vs_baseline,
            compute_search_title_precision,
            extract_pubmed_article_ids,
            normalize_scientific_punctuation,
            resolve_live_citations,
            resolve_preprint_canonical_author,
            validate_europepmc_query,
        )

        self.assertIn("TITLE:", validate_europepmc_query('(TITLE:"ALS" OR TITLE:"amyotrophic lateral sclerosis")'))
        with self.assertRaises(ValueError) as ctx_epmc:
            validate_europepmc_query('"amyotrophic lateral sclerosis"[Title/Abstract] AND "2026"[PDAT]')
        self.assertIn("EPMC_PUBMED_BRACKET_SYNTAX", str(ctx_epmc.exception))

        self.assertTrue(compute_search_title_precision([{"title": "ALS trial"}, {"title": "ALS bio"}, {"title": "ALS drug"}, {"title": "Other"}], r"\bals\b", min_precision=0.75)["passed"])
        self.assertFalse(compute_search_title_precision([{"title": "ALS trial"}, {"title": "Cancer"}, {"title": "Diabetes"}, {"title": "Asthma"}], r"\bals\b", min_precision=0.75)["passed"])
        self.assertEqual(normalize_scientific_punctuation("ALSFRS-R \u221212\u00b76 vs \u221213\u00b74, p=0\u00b749\u00a0(A \u00b7 B)"), "ALSFRS-R -12.6 vs -13.4, p=0.49 (A \u00b7 B)")

        base_lk = {"pmids": {"1": {"title": "A"}}, "dois": {"10.1/a": {"title": "A"}}, "ncts": {"NCT1": {"title": "T1", "status": "COMPLETED"}}, "banned_mismatched_ids": ["PMID:9"]}
        cur_lk = {"pmids": {"1": {"title": "A"}, "2": {"title": "E"}}, "dois": {"10.1/a": {"title": "A"}, "10.1/b": {"title": "B"}}, "ncts": {"NCT1": {"title": "T1", "status": "COMPLETED", "overall_status": "COMPLETED", "has_results": False}, "NCT2": {"title": "T2", "status": "RECRUITING", "overall_status": "RECRUITING", "has_results": False}}, "banned_mismatched_ids": ["PMID:9", "PMID:10"]}
        dl = compute_lock_delta_vs_baseline(cur_lk, base_lk)
        self.assertEqual((dl["added_pmids"], dl["added_dois"], dl["added_ncts"], dl["legacy_ncts_backfilled"]), (1, 1, 1, 1))

        pr = resolve_preprint_canonical_author(
            crossref_msg={"author": [{"family": "Zbinden", "given": "Aurelie"}, {"family": "Polymenidou", "given": "Magdalini"}], "relation": {}},
            biorxiv_collection=[
                {"version": "1", "date": "2026-06-02", "authors": "Polymenidou, M.; Zbinden, A.", "published": "NA"},
                {"version": "2", "date": "2026-11-05", "authors": "Polymenidou, M.; Zbinden, A.", "published": "NA"},
            ],
        )
        self.assertEqual((pr["first_author"], pr["preprint_version"], pr["latest_date"]), ("Zbinden A", "v2", "2026-11-05"))
        self.assertTrue(pr["biorxiv_author0_differs_from_crossref"])

        # Scoped ./PubmedData/ArticleIdList/ArticleId blocks ReferenceList PMCID hijack
        xml_hijack = ET.fromstring(
            "<PubmedArticle><PubmedData>"
            "<ArticleIdList><ArticleId IdType='pubmed'>43045849</ArticleId><ArticleId IdType='doi'>10.1038/test</ArticleId></ArticleIdList>"
            "<ReferenceList><Reference><ArticleIdList><ArticleId IdType='pmc'>6323933</ArticleId><ArticleId IdType='doi'>10.1038/cited</ArticleId></ArticleIdList></Reference></ReferenceList>"
            "</PubmedData></PubmedArticle>"
        )
        self.assertEqual(extract_pubmed_article_ids(xml_hijack), {"pmid": "43045849", "doi": "10.1038/test", "pmcid": ""})
        xml_valid = ET.fromstring("<PubmedArticle><PubmedData><ArticleIdList><ArticleId IdType='pubmed'>43020779</ArticleId><ArticleId IdType='pmc'>PMC13759529</ArticleId></ArticleIdList></PubmedData></PubmedArticle>")
        self.assertEqual(extract_pubmed_article_ids(xml_valid)["pmcid"], "PMC13759529")

        fake_xml = (
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><Article>"
            "<Journal><ISOAbbreviation>Nat Genet</ISOAbbreviation><JournalIssue><PubDate><Year>2021</Year><Month>Dec</Month></PubDate></JournalIssue></Journal>"
            "<ArticleTitle>Synthetic GWAS Title.</ArticleTitle>"
            "<AuthorList><Author><LastName>van Rheenen</LastName><Initials>W</Initials></Author></AuthorList>"
            "<PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList>"
            "</Article><CommentsCorrectionsList>"
            "<CommentsCorrections RefType='ErratumIn'><PMID>35102318</PMID></CommentsCorrections>"
            "<CommentsCorrections RefType='RetractionIn'><PMID>99999999</PMID></CommentsCorrections>"
            "</CommentsCorrectionsList></MedlineCitation><PubmedData><ArticleIdList>"
            "<ArticleId IdType='doi'>10.1038/s41588-021-00973-1</ArticleId><ArticleId IdType='pmc'>PMC8648564</ArticleId>"
            "</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"
        )
        fake_zen = json.dumps({"doi": "10.5281/zenodo.20596444", "conceptdoi": "10.5281/zenodo.20596443", "metadata": {"title": "NYGC ALS CNS eQTLs", "creators": [{"name": "Humphrey, Jack"}], "publication_date": "2026-06-08", "version": "1.0", "license": {"id": "cc-by-4.0"}}, "files": [{"key": "a.tsv.gz"}]})
        fake_dc = json.dumps({"data": {"attributes": {"creators": [{"name": "Costa, Marcos"}], "titles": [{"title": "SGSeq Cryptic Variants"}], "publicationYear": 2026, "publisher": "Mendeley Data", "dates": [{"dateType": "Issued", "date": "2026-01-23T00:00:00Z"}]}}})
        fake_cr = json.dumps({"message": {"title": ["Preprint Splicing Benchmark"], "author": [{"family": "Talukder", "given": "A"}], "posted": {"date-parts": [[2026, 10, 1]]}, "type": "posted-content", "relation": {}}})
        fake_bx = json.dumps({"collection": [{"version": "1", "date": "2026-10-01", "authors": "Senior, S.; Talukder, A.", "published": "NA"}]})

        def _mock_http(url: str) -> str:
            if "efetch.fcgi" in url:
                return fake_xml
            if "zenodo.org" in url:
                return fake_zen
            if "api.datacite.org" in url:
                return fake_dc
            if "api.crossref.org" in url:
                return fake_cr
            if "api.biorxiv.org" in url:
                return fake_bx
            raise AssertionError(f"Unexpected mock URL: {url}")

        with tempfile.TemporaryDirectory() as td:
            res = resolve_live_citations(
                ["PMID:34873335", "DOI:10.5281/zenodo.20596444", "DOI:10.17632/rd8kt4brt5.2", "DOI:10.64898/2026.10.01.756029"],
                cache_path=Path(td) / "cits.json",
                _http_get_text=_mock_http,
            )
            self.assertTrue(res["PMID:34873335"]["has_retraction_notice"])
            self.assertEqual(res["PMID:34873335"]["erratum_in_pmids"], ["35102318"])
            self.assertEqual(res["DOI:10.5281/zenodo.20596444"]["pubdate"], "2026-06-08")
            self.assertEqual(res["DOI:10.17632/rd8kt4brt5.2"]["first_author"], "Costa, Marcos")
            self.assertEqual(res["DOI:10.64898/2026.10.01.756029"]["first_author"], "Talukder A")
            self.assertIsNone(res["DOI:10.64898/2026.10.01.756029"]["peer_reviewed_journal_doi"])
            cached = resolve_live_citations(
                ["PMID:34873335", "DOI:10.5281/zenodo.20596444"],
                cache_path=Path(td) / "cits.json",
                _http_get_text=lambda u: (_ for _ in ()).throw(AssertionError(f"Should have hit cache: {u}")),
            )
            self.assertEqual(cached["PMID:34873335"]["title"], "Synthetic GWAS Title.")

            from carbon_als.public_apis import upsert_verified_citations_lock

            lock_fp = Path(td) / "lock.json"
            lock_fp.write_text(
                json.dumps(
                    {
                        "schema_version": "2.9.0",
                        "pmids": {"90000000": {"title": "Z", "first_author": "Z", "pubdate": "2020", "journal": "J"}},
                        "dois": {"10.9999/z": {"title": "Z"}},
                        "ncts": {},
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            # Retracted PMID blocked by default
            with self.assertRaises(ValueError) as ctx_ret:
                upsert_verified_citations_lock(
                    lock_fp, ["PMID:34873335"], verified_via="test_v291", _http_get_text=_mock_http
                )
            self.assertIn("RETRACTED_CITATION_BLOCKED", str(ctx_ret.exception))

            # Clean non-retracted PMID + DOI upsert sorts keys lexicographically, writes LF-only, detects erratum
            clean_xml = fake_xml.replace("<CommentsCorrections RefType='RetractionIn'><PMID>99999999</PMID></CommentsCorrections>", "")
            def _mock_clean(url: str) -> str:
                return clean_xml if "efetch.fcgi" in url else _mock_http(url)

            rcpt = upsert_verified_citations_lock(
                lock_fp,
                ["PMID:34873335", "DOI:10.5281/zenodo.20596444"],
                verified_via="ncbi_efetch_v291",
                schema_version="2.9.1",
                _http_get_text=_mock_clean,
            )
            self.assertEqual(rcpt["schema_version"], "2.9.1")
            self.assertEqual(rcpt["added_pmids"], ["34873335"])
            self.assertEqual(rcpt["erratum_pmids_detected"], ["35102318"])
            raw_b = lock_fp.read_bytes()
            self.assertNotIn(b"\r\n", raw_b)
            saved = json.loads(raw_b.decode("utf-8"))
            self.assertEqual(list(saved["pmids"].keys()), ["34873335", "90000000"])
            self.assertEqual(list(saved["dois"].keys()), sorted(saved["dois"].keys()))
            self.assertEqual(saved["pmids"]["34873335"]["pubdate"], "2021 Dec")
            self.assertEqual(saved["pmids"]["34873335"]["year"], 2021)

            # Authorless journal supplement DOI (Crossref author=null with container-title)
            fake_supp_cr = json.dumps({
                "message": {
                    "DOI": "10.1080/21678421.2026.2732361",
                    "type": "journal-article",
                    "title": ["Platform Communications"],
                    "container-title": ["Amyotrophic Lateral Sclerosis and Frontotemporal Degeneration"],
                    "published": {"date-parts": [[2026, 9, 7]]},
                    "author": None,
                }
            })

            def _mock_supp(url: str) -> str:
                if "10.1080%2F21678421.2026.2732361" in url or "21678421.2026.2732361" in url:
                    return fake_supp_cr
                return _mock_clean(url)

            supp_res = resolve_live_citations(["DOI:10.1080/21678421.2026.2732361"], _http_get_text=_mock_supp)
            supp_rec = supp_res["DOI:10.1080/21678421.2026.2732361"]
            self.assertEqual(supp_rec["first_author"], "Amyotrophic Lateral Sclerosis and Frontotemporal Degeneration (Supplement)")
            self.assertEqual(supp_rec["author_source"], "crossref_container_no_author")
            self.assertFalse(supp_rec["is_preprint"])
            rcpt_supp = upsert_verified_citations_lock(
                lock_fp,
                ["DOI:10.1080/21678421.2026.2732361"],
                verified_via="crossref_supp_test",
                _http_get_text=_mock_supp,
            )
            self.assertEqual(rcpt_supp["added_dois"], ["10.1080/21678421.2026.2732361"])

    def test_alphafold_kinome_offline_client_validation_and_cc_by_nc_guard(self) -> None:
        import urllib.error as _uerr

        from carbon_als.public_apis import (
            ALPHAFOLD_KINOME_LICENSE_TAG,
            build_alphafold_kinome_annotations_url,
            build_alphafold_kinome_substrates_url,
            build_alphafold_kinome_summary_url,
            load_or_fetch_alphafold_kinome,
            validate_alphafold_kinome_payload,
        )

        self.assertEqual(
            build_alphafold_kinome_annotations_url("o43526", residue=810, confidence_threshold="High"),
            "https://alphafold.ebi.ac.uk/api/kinase-annotations/O43526?residue=810&confidence_threshold=high",
        )
        self.assertEqual(
            build_alphafold_kinome_summary_url("Q9UHD2"),
            "https://alphafold.ebi.ac.uk/api/kinase-summary/Q9UHD2",
        )
        self.assertEqual(
            build_alphafold_kinome_substrates_url("Q9UHD2", limit=50, offset=10, kinase_score_rank=1, confidence_threshold="medium"),
            "https://alphafold.ebi.ac.uk/api/kinase-substrates/Q9UHD2?limit=50&offset=10&kinase_score_rank=1&confidence_threshold=medium",
        )

        for bad_call in (
            lambda: build_alphafold_kinome_annotations_url("NOT_AN_ACC"),
            lambda: build_alphafold_kinome_annotations_url("O43526", residue=0),
            lambda: build_alphafold_kinome_annotations_url("O43526", residue=True),
            lambda: build_alphafold_kinome_annotations_url("O43526", confidence_threshold="ultra"),
            lambda: build_alphafold_kinome_substrates_url("Q9UHD2", limit=5000),
            lambda: build_alphafold_kinome_substrates_url("Q9UHD2", limit=True),
            lambda: build_alphafold_kinome_substrates_url("Q9UHD2", offset=-1),
            lambda: build_alphafold_kinome_substrates_url("Q9UHD2", offset=False),
            lambda: build_alphafold_kinome_substrates_url("Q9UHD2", kinase_score_rank=True),
        ):
            with self.assertRaises(ValueError):
                bad_call()

        ok_payload = {
            "license": {"text": "Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)"},
            "results": [{"residue_number": 810, "kinase_accession": "P48730", "score": 0.91}],
        }
        v_ok = validate_alphafold_kinome_payload(ok_payload, endpoint_kind="annotations")
        self.assertTrue(v_ok["valid"] and v_ok["license_text_present"])
        self.assertEqual(v_ok["n_results"], 1)
        self.assertEqual(v_ok["license_tag"], ALPHAFOLD_KINOME_LICENSE_TAG)

        with self.assertRaises(ValueError) as ctx_det:
            validate_alphafold_kinome_payload({"detail": "Kinase not found"}, endpoint_kind="summary")
        self.assertIn("AF_KINOME_API_ERROR_DETAIL", str(ctx_det.exception))
        with self.assertRaises(ValueError) as ctx_lic:
            validate_alphafold_kinome_payload({"results": []}, endpoint_kind="annotations", require_license_text=True)
        self.assertIn("AF_KINOME_MISSING_CC_BY_NC_LICENSE", str(ctx_lic.exception))

        with tempfile.TemporaryDirectory() as td:
            fake_root = Path(td)
            url_ok = build_alphafold_kinome_annotations_url("O43526")
            # Strict CC BY-NC allowlist must block all TIER_A / public / canonical work paths
            for forbidden in (
                "cache/api_snapshots/af_kinome.json",
                "data/af_kinome.json",
                "registries/af_kinome.json",
                "reports/github_pages/af_kinome.json",
                "work/phase10_structural/af_kinome.json",
                "work/phase4_final_synthesis_exploratory/cache/af_kinome.json",
                "../escape.json",
            ):
                with self.assertRaises(ValueError) as ctx_forb:
                    load_or_fetch_alphafold_kinome(forbidden, url_ok, live_api=False, root=fake_root)
                self.assertIn("AF_KINOME_CC_BY_NC_", str(ctx_forb.exception))

            # Allowed exploratory cache path: missing offline -> FileNotFoundError
            rel_ok = "work/phase20_kinome_exploratory/cache/O43526.json"
            with self.assertRaises(FileNotFoundError):
                load_or_fetch_alphafold_kinome(rel_ok, url_ok, live_api=False, root=fake_root)

            # Live mocked 200 writes cache with CC BY-NC tag and replays offline without calling fetcher
            fetched = load_or_fetch_alphafold_kinome(
                rel_ok,
                url_ok,
                endpoint_kind="annotations",
                live_api=True,
                polite_delay_s=0.0,
                root=fake_root,
                _http_get_json_fn=lambda _u: ok_payload,
            )
            self.assertEqual(fetched["http_status"], 200)
            self.assertEqual(fetched["redistribution_tier"], "NON_COMMERCIAL_PRIVATE_EXPLORATORY_ONLY")
            replayed = load_or_fetch_alphafold_kinome(
                rel_ok,
                url_ok,
                endpoint_kind="annotations",
                live_api=False,
                root=fake_root,
                _http_get_json_fn=lambda _u: (_ for _ in ()).throw(AssertionError("Should replay from cache")),
            )
            self.assertEqual(replayed["response"]["results"][0]["residue_number"], 810)

            # Live mocked 404 (e.g. non-Ser/Thr kinase like JAK1/PIKFYVE) caches cleanly with http_status=404
            def _mock_404(u: str):
                raise _uerr.HTTPError(u, 404, "Not Found", hdrs=None, fp=io.BytesIO(b'{"detail":"Not found"}'))

            rel_404 = "work/.private_cc_by_nc_cache/Q9Y2I7_summary.json"
            url_404 = build_alphafold_kinome_summary_url("Q9Y2I7")
            res_404 = load_or_fetch_alphafold_kinome(
                rel_404,
                url_404,
                endpoint_kind="summary",
                live_api=True,
                polite_delay_s=0.0,
                root=fake_root,
                _http_get_json_fn=_mock_404,
            )
            self.assertEqual(res_404["http_status"], 404)
            self.assertIsNone(res_404["response"])
            replayed_404 = load_or_fetch_alphafold_kinome(
                rel_404, url_404, endpoint_kind="summary", live_api=False, root=fake_root
            )
            self.assertEqual(replayed_404["http_status"], 404)

    def test_ncbi_esearch_translation_guard_and_clinvar_single_gene_split(self) -> None:
        from carbon_als.public_apis import (
            assert_ncbi_esearch_translation_clean,
            split_clinvar_single_vs_multigene,
        )

        # Clean ClinVar esearch translation passes
        ok_es = {
            "esearchresult": {
                "count": "44",
                "querytranslation": 'KCNMA1[Gene Name] AND ("clinsig pathogenic"[Properties] OR "clinsig likely pathogenic"[Properties])',
                "warninglist": {"phrasesignored": [], "quotedphrasesnotfound": []},
            }
        }
        chk = assert_ncbi_esearch_translation_clean(ok_es, require_tags=("[Gene Name]", "[Properties]"))
        self.assertEqual(chk["count"], 44)
        self.assertTrue(chk["warnings_clean"])

        # Silent NCBI [CLNSIG] -> [All Fields] fallback (206 vs 44 bug) MUST fail loudly
        bad_fallback = {
            "esearchresult": {
                "count": "206",
                "querytranslation": 'KCNMA1[Gene Name] AND "pathogenic"[All Fields]',
                "warninglist": {"phrasesignored": [], "quotedphrasesnotfound": []},
            }
        }
        with self.assertRaises(ValueError) as ctx_fb:
            assert_ncbi_esearch_translation_clean(bad_fallback)
        self.assertIn("NCBI_ESEARCH_SILENT_ALL_FIELDS_FALLBACK", str(ctx_fb.exception))

        # Ignored phrases or missing required tags also fail loudly
        bad_warn = {
            "esearchresult": {
                "count": "1",
                "querytranslation": "KCNMB4[Gene Name]",
                "warninglist": {"phrasesignored": ["bad_tag"], "quotedphrasesnotfound": []},
            }
        }
        with self.assertRaises(ValueError) as ctx_w:
            assert_ncbi_esearch_translation_clean(bad_warn)
        self.assertIn("NCBI_ESEARCH_QUERY_WARNINGS", str(ctx_w.exception))

        # Explicit allow_all_fields_terms permits intentional free-text term while still rejecting unexpected fallback
        ok_allow = {
            "esearchresult": {
                "count": "5",
                "querytranslation": 'KCNMA1[Gene Name] AND "ALS"[All Fields]',
                "warninglist": {"phrasesignored": [], "quotedphrasesnotfound": []},
            }
        }
        self.assertEqual(
            assert_ncbi_esearch_translation_clean(ok_allow, allow_all_fields_terms=("ALS",))["count"],
            5,
        )

        # Single-gene vs multi-gene CNV split (GPS2 0/32 & KCNMA1 44 vs 67 CNV pattern)
        esum = {
            "result": {
                "uids": ["101", "102", "103", "104"],
                "101": {"uid": "101", "genes": [{"symbol": "KCNMA1"}]},
                "102": {"uid": "102", "genes": [{"symbol": "KCNMA1"}, {"symbol": "ZMIZ1"}, {"symbol": "PPIF"}]},
                "103": {"uid": "103", "genes": [{"symbol": "kcnma1"}]},
                "104": {"uid": "104", "genes": [{"symbol": "KCNMB4"}]},
            }
        }
        sp = split_clinvar_single_vs_multigene(esum, "KCNMA1")
        self.assertEqual(sp["n_single_gene"], 2)
        self.assertEqual(sp["n_multigene_cnv"], 1)
        self.assertEqual(sp["n_other_or_unmapped"], 1)
        self.assertEqual(sp["single_gene_uids"], ["101", "103"])
        self.assertEqual(sp["multigene_cnv_uids"], ["102"])
        self.assertAlmostEqual(sp["single_gene_fraction_of_target"], round(2 / 3, 4))

    def test_resolve_canonical_uniprot_accession_blocks_synonym_collisions(self) -> None:
        from carbon_als.public_apis import resolve_canonical_uniprot_accession

        # RILP vs PRICKLE1 (Q96MT3 carries 'RILP' as a synonym)
        mixed_payload = {
            "results": [
                {
                    "primaryAccession": "Q96MT3",
                    "uniProtkbId": "PRIC1_HUMAN",
                    "entryType": "UniProtKB reviewed (Swiss-Prot)",
                    "organism": {"taxonId": 9606},
                    "genes": [{"geneName": {"value": "PRICKLE1"}, "synonyms": [{"value": "RILP"}]}],
                    "proteinDescription": {"recommendedName": {"fullName": {"value": "Prickle planar cell polarity protein 1"}}},
                },
                {
                    "primaryAccession": "A0A000",
                    "uniProtkbId": "A0A000_HUMAN",
                    "entryType": "UniProtKB unreviewed (TrEMBL)",
                    "organism": {"taxonId": 9606},
                    "genes": [{"geneName": {"value": "RILP"}}],
                },
                {
                    "primaryAccession": "Q96NA2",
                    "uniProtkbId": "RILP_HUMAN",
                    "entryType": "UniProtKB reviewed (Swiss-Prot)",
                    "organism": {"taxonId": 9606},
                    "genes": [{"geneName": {"value": "RILP"}}],
                    "proteinDescription": {"recommendedName": {"fullName": {"value": "Rab-interacting lysosomal protein"}}},
                },
            ]
        }
        res = resolve_canonical_uniprot_accession("RILP", payload=mixed_payload)
        self.assertEqual(res["accession"], "Q96NA2")
        self.assertEqual(res["primary_gene_symbol"], "RILP")
        self.assertTrue(res["reviewed_swissprot"])

        # Synonym-only payload must raise UNIPROT_SYNONYM_COLLISION_REJECTED
        syn_only = {"results": [mixed_payload["results"][0]]}
        with self.assertRaises(ValueError) as ctx:
            resolve_canonical_uniprot_accession("RILP", payload=syn_only)
        self.assertIn("UNIPROT_SYNONYM_COLLISION_REJECTED", str(ctx.exception))

        # Mouse-only entry must raise UNIPROT_NO_CANONICAL_HUMAN_REVIEWED_MATCH
        mouse_only = {
            "results": [
                {
                    "primaryAccession": "Q5ND29",
                    "uniProtkbId": "RILP_MOUSE",
                    "entryType": "UniProtKB reviewed (Swiss-Prot)",
                    "organism": {"taxonId": 10090},
                    "genes": [{"geneName": {"value": "Rilp"}}],
                }
            ]
        }
        with self.assertRaises(ValueError) as ctx_m:
            resolve_canonical_uniprot_accession("RILP", payload=mouse_only)
        self.assertIn("UNIPROT_NO_CANONICAL_HUMAN_REVIEWED_MATCH", str(ctx_m.exception))


if __name__ == "__main__":
    unittest.main()
