"""Clean-clone-safe unit tests for v2.19.2 retrospective code hardenings (P0/P1/P2 gates & shared loaders)."""

from __future__ import annotations

import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from tests._bootstrap import ROOT, ensure_paths

ensure_paths()

from carbon_als.citation_lock import (  # noqa: E402
    normalize_doi_key,
    upsert_doi,
    upsert_nct,
    upsert_pmid,
    validate_citation_lock_integrity,
)
from carbon_als.loaders import expansion_loaders as el  # noqa: E402
import audit_public_sanitization as aps  # noqa: E402
import phase4_gates as pg  # noqa: E402


class TestCitationLockUpsertAndIntegrity(unittest.TestCase):
    def test_upsert_doi_preserves_reverse_pmid_and_blocks_conflict(self) -> None:
        lock: dict = {
            "pmids": {"41809005": {"pmid": "41809005", "doi": "10.64898/2026.02.24.707791", "title": "Liu cGAS"}},
            "dois": {"10.64898/2026.02.24.707791": {"doi": "10.64898/2026.02.24.707791", "pmid": "41809005", "pmcid": "PMC123"}},
            "ncts": {},
        }
        # Metadata backfill omitting pmid/pmcid must preserve existing reverse links
        rec = upsert_doi(lock, "DOI:10.64898/2026.02.24.707791.", {"title": "Updated Title", "year": 2026})
        self.assertEqual(rec["pmid"], "41809005")
        self.assertEqual(rec["pmcid"], "PMC123")
        self.assertEqual(normalize_doi_key("https://doi.org/10.1002/ANA.21620."), "10.1002/ana.21620")

        # Conflicting PMID overwrite must fail closed
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
            upsert_doi(lock, "10.64898/2026.02.24.707791", {"pmid": "99999999"})

        # Auto-recovery from lock['pmids'] when creating a brand-new DOI record
        lock2: dict = {
            "pmids": {"19743466": {"pmid": "19743466", "doi": "10.1002/ana.21620"}},
            "dois": {},
            "ncts": {},
        }
        rec2 = upsert_doi(lock2, "10.1002/ANA.21620", {"title": "Piepers VPA"})
        self.assertEqual(rec2["pmid"], "19743466")

        # upsert_pmid syncs existing DOI reverse link
        upsert_pmid(lock2, "PMID:19743466", {"doi": "10.1002/ana.21620", "pmcid": "PMC999"})
        self.assertEqual(lock2["dois"]["10.1002/ana.21620"]["pmcid"], "PMC999")

    def test_upsert_nct_and_validate_lock_integrity(self) -> None:
        lock: dict = {"pmids": {}, "dois": {}, "ncts": {}}
        rec = upsert_nct(lock, "nct00136110", {"title": "Valproate in ALS", "status": "COMPLETED", "has_results": "false"})
        self.assertEqual(rec["nct_id"], "NCT00136110")
        self.assertEqual(rec["official_title"], "Valproate in ALS")
        self.assertIs(rec["has_results"], False)
        self.assertEqual(validate_citation_lock_integrity(lock), [])

        with self.assertRaisesRegex(ValueError, "non-empty 'title'"):
            upsert_nct(lock, "NCT00136110", {"title": "", "status": "COMPLETED"})

        broken = {
            "pmids": {"11111111": {"pmid": "11111111", "doi": "10.1000/abc"}},
            "dois": {
                "10.1000/abc": {"doi": "10.1000/abc", "pmid": "22222222"},
            },
            "ncts": {
                "NCT00000001": {"title": "", "status": "COMPLETED", "has_results": "yes_bad"},
            },
        }
        errs = validate_citation_lock_integrity(broken)
        self.assertTrue(any("CITATION_LOCK_BIDIR_CONFLICT" in e for e in errs), errs)
        self.assertTrue(any("CITATION_LOCK_DANGLING_DOI_PMID" in e for e in errs), errs)
        self.assertTrue(any("CITATION_LOCK_NCT_MISSING_TITLE" in e for e in errs), errs)
        self.assertTrue(any("CITATION_LOCK_NCT_BAD_HAS_RESULTS" in e for e in errs), errs)

        live_lk = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertEqual(validate_citation_lock_integrity(live_lk), [])


class TestOverrideKeysAndMonographParity(unittest.TestCase):
    def test_normalize_override_map_accepts_eals_and_blocks_collisions(self) -> None:
        p4_scripts = str(ROOT / "work" / "phase4_final_synthesis" / "scripts")
        if p4_scripts not in sys.path:
            sys.path.insert(0, p4_scripts)
        b01 = importlib.import_module("01_build_phase4_unified_portfolio")
        valid = {"S06", "S07", "DN-06"}

        norm = b01.normalize_override_map({"EALS-030": {"k": 1}, "S07": {"k": 2}}, valid, label="test")
        self.assertEqual(norm, {"S06": {"k": 1}, "S07": {"k": 2}})

        with self.assertRaisesRegex(AssertionError, "Duplicate target"):
            b01.normalize_override_map({"EALS-030": {"k": 1}, "S06": {"k": 2}}, valid, label="dup")

        with self.assertRaisesRegex(AssertionError, "Unknown candidate ID"):
            b01.normalize_override_map({"C030": {"k": 1}}, valid, label="bad")

    def test_override_parity_catches_missing_doi_and_monograph_drift(self) -> None:
        html_stub = (
            'const DATA_SUM = {"EALS-030": {"verdict": "Synced PMID:42926506 DOI:10.64898/2026.09.17.752342"}};\n'
            'const DATA_MONOGRAPHS = {"EALS-030": {"verdict": "Stale text without preprint DOI"}};\n'
        )
        ovs = {
            "EALS-030": {
                "key_quantitative_anchor_append": " Added Barbar (PMID:42926506) and Dattilo (DOI:10.64898/2026.09.17.752342)."
            }
        }
        errs = pg.check_portfolio_override_dossier_parity(
            html_stub,
            ovs,
            {},
            {},
            "index.html",
            include_dois=True,
            check_monographs=True,
            monograph_htmls={"EALS-030": "<html>Stale standalone monograph</html>"},
        )
        self.assertTrue(any("DATA_MONOGRAPHS[EALS-030]" in e for e in errs), errs)
        self.assertTrue(any("standalone monograph[EALS-030]" in e for e in errs), errs)
        self.assertFalse(any("DATA_SUM[EALS-030]" in e for e in errs), errs)

        html_ok = (
            'const DATA_SUM = {"EALS-030": {"verdict": "PMID:42926506 10.64898/2026.09.17.752342"}};\n'
            'const DATA_MONOGRAPHS = {"EALS-030": {"verdict": "PMID:42926506 DOI:10.64898/2026.09.17.752342"}};\n'
        )
        ok_errs = pg.check_portfolio_override_dossier_parity(
            html_ok,
            ovs,
            {},
            {},
            "index.html",
            include_dois=True,
            check_monographs=True,
            monograph_htmls={"EALS-030": "<html>PMID:42926506 DOI:10.64898/2026.09.17.752342</html>"},
        )
        self.assertEqual(ok_errs, [])

    def test_override_affected_ids_and_license_section_parity(self) -> None:
        upd_rows = [{"release_tag": "v2.99.0", "affected_ids": "EALS-030;EALS-031"}]
        self.assertEqual(pg.check_override_affected_ids_parity("v2.99.0", {"S06": {}, "EALS-031": {}}, upd_rows), [])
        bad = pg.check_override_affected_ids_parity("v2.99.0", {"EALS-001": {}}, upd_rows)
        self.assertEqual(len(bad), 1)
        self.assertIn("OVERRIDE_AFFECTED_ID_MISMATCH", bad[0])

        with tempfile.TemporaryDirectory() as td:
            pr = Path(td)
            (pr / "docs" / "monographs").mkdir(parents=True)
            (pr / "LICENSE-DATA.md").write_text("## 1. A\n## 6. Non-Commercial\n", encoding="utf-8")
            (pr / "README.md").write_text("See LICENSE-DATA.md Sections 3–5.\n", encoding="utf-8")
            (pr / "CITATION.cff").write_text("See LICENSE-DATA.md Sections 3-6.\n", encoding="utf-8")
            (pr / "docs" / "index.html").write_text("LICENSE-DATA.md Sections 3&ndash;6", encoding="utf-8")
            (pr / "docs" / "monographs" / "EALS-001.html").write_text("LICENSE-DATA.md Section 5 only", encoding="utf-8")
            l_errs = pg.check_license_data_section_parity(pr)
            self.assertTrue(any("LICENSE_SECTION_DRIFT[README.md]" in e for e in l_errs), l_errs)
            self.assertTrue(any("LICENSE_SECTION_MISSING[docs/monographs/EALS-001.html]" in e for e in l_errs), l_errs)


class TestSharedExpansionProteomicsAndSanitization(unittest.TestCase):
    def test_scialo_loader_enforces_maxlfq_not_quantity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # Missing PG.MaxLFQ must refuse PG.Quantity fallback
            bad_tsv = Path(td) / "no_maxlfq.tsv"
            bad_tsv.write_text("Genes\tRun\tPG.Quantity\nRPTOR\tr_neg_1\t100\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "PG.MaxLFQ"):
                el.load_scialo_pxd058981_maxlfq(bad_tsv, targets=("RPTOR",))

            # Divergent PG.Quantity vs PG.MaxLFQ proves PG.MaxLFQ is strictly read
            good_tsv = Path(td) / "with_maxlfq.tsv"
            good_tsv.write_text(
                "Genes\tRun\tPG.Quantity\tPG.MaxLFQ\n"
                "RPTOR\tr_neg_1\t100\t1000\n"
                "RPTOR\tr_neg_2\t100\t1048.576\n"
                "RPTOR\tr_kd_1\t9999\t500\n"
                "RPTOR\tr_kd_2\t9999\t524.288\n"
                "RPTOR\tr_atto_1\t1\t1000\n"
                "RPTOR\tr_atto_2\t1\t1048.576\n",
                encoding="utf-8",
            )
            res = el.load_scialo_pxd058981_maxlfq(good_tsv, targets=("RPTOR",))
            self.assertEqual(res["quant_column"], "PG.MaxLFQ")
            self.assertAlmostEqual(res["genes"]["RPTOR"]["log2fc_kd_vs_neg"], -1.0, places=3)
            self.assertAlmostEqual(res["genes"]["RPTOR"]["log2fc_atto_vs_neg"], 0.0, places=3)

        staged = ROOT / "data" / "expansion_2026_12_v27" / "pxd058981_seeded_tdp43" / "report.tsv"
        if staged.is_file():
            live = el.load_scialo_pxd058981_maxlfq(staged)
            self.assertAlmostEqual(live["genes"]["RPTOR"]["log2fc_kd_vs_neg"], -0.2433, places=3)
            self.assertAlmostEqual(live["genes"]["EHMT1"]["log2fc_kd_vs_neg"], -0.4449, places=3)

    def test_neals_longitudinal_loader_deterministic_and_excludes_qc_runs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pg_fp = Path(td) / "proteinGroups.txt"
            pg_fp.write_text(
                "Gene names\tReverse\tPotential contaminant\tOnly identified by site\t"
                "LFQ intensity MasterMix1\tLFQ intensity 844009V4\t"
                "LFQ intensity 844001V1\tLFQ intensity 844001V2\tLFQ intensity 844001V3\t"
                "LFQ intensity 844002V1\tLFQ intensity 844002V2\tLFQ intensity 844002V3\n"
                "NPTX2\t\t\t\t1000\t1000\t1024\t512\t256\t1024\t512\t256\n"
                "NPTX2\t+\t\t\t1000\t1000\t1\t9999\t99999\t1\t9999\t99999\n"
                "BG1\t\t\t\t1000\t1000\t1000\t1000\t1000\t1000\t1000\t1000\n",
                encoding="utf-8",
            )
            r1 = el.load_neals_pxd035026_longitudinal(pg_fp, targets=("NPTX2",), seed=42, n_perm=200)
            r2 = el.load_neals_pxd035026_longitudinal(pg_fp, targets=("NPTX2",), seed=42, n_perm=200)
            self.assertEqual(r1["n_clean_single_injection_visits"], 6)
            self.assertEqual(r1["n_unique_patients"], 2)
            self.assertEqual(r1["genes"]["NPTX2"], r2["genes"]["NPTX2"])
            self.assertLess(r1["genes"]["NPTX2"]["within_patient_fe_slope_per_visit"], 0.0)

    def test_sanitization_blocks_noncommercial_third_party_export(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tr = Path(td)
            (tr / "registries").mkdir(parents=True)
            (tr / "registries" / "datasets_manifest.csv").write_text(
                "dataset_id,local_relpath,license_or_access,redistribution_tier\n"
                "DS_NC,data/custom_nc/secret_table.xlsx,CC BY-NC 4.0,TIER_B_PUBLISHER_HTTPS_FETCH\n",
                encoding="utf-8",
            )
            (tr / "data" / "custom_nc").mkdir(parents=True)
            (tr / "data" / "custom_nc" / "secret_table.xlsx").write_bytes(b"PK\x03\x04")
            (tr / "data" / "figshare_29628653").mkdir(parents=True)
            (tr / "data" / "figshare_29628653" / "wald.csv").write_text("gene,p\nGRM5,1e-4\n", encoding="utf-8")
            errs = aps.audit_directory(tr)
            self.assertTrue(any("NONCOMMERCIAL_THIRD_PARTY_EXPORT" in e and "secret_table.xlsx" in e for e in errs), errs)
            self.assertTrue(any("NONCOMMERCIAL_THIRD_PARTY_EXPORT" in e and "wald.csv" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
