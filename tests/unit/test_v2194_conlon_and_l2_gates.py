"""Clean-clone-safe unit and prospective gate tests for ExploreALS v2.19.4:
  1. load_conlon2018_leafcutter() exact sample bijection, alphabetical sign-inversion detection,
     pure Control vs Control+SOD1 separation, internal-k flagging, missing-from-ratios tracking,
     and fail-closed unmatched-column rejection (plus staged DS_GSE116622_CONLON check when present).
  2. L2 non-commercial research licensing invariants across LICENSE (PolyForm-Noncommercial-1.0.0),
     LICENSE-DATA.md (CC BY-NC 4.0), pyproject.toml, and CITATION.cff.
"""
from __future__ import annotations

import gzip
from pathlib import Path
import tempfile
import unittest

import tests._bootstrap  # noqa: F401
from carbon_als.loaders import CONLON2018_PUBLISHED_SIGN_ORIENTATION, load_conlon2018_leafcutter

ROOT = Path(__file__).resolve().parents[2]


def _write_gz(fp: Path, text: str) -> None:
    with gzip.open(fp, "wt", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


class TestConlon2018LeafCutterLoader(unittest.TestCase):
    def test_synthetic_sign_inversion_sod1_pooling_and_internal_k(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            sids = [
                "EC01", "EC02",
                "EC03", "EC04",
                "EC05", "EC06",
                "EC07-internal-k", "EC08",
                "EC09", "EC10",
                "EC11", "EC12",
            ]
            grps = [
                "Control", "Control",
                "SOD1", "SOD1",
                "ALShigh", "ALShigh",
                "ALSlow", "ALSlow",
                "C9", "C9",
                "FTD", "FTD",
            ]
            sm_txt = (
                "!Sample_title\t" + "\t".join(f"S{i}" for i in range(len(sids))) + "\n"
                "!Sample_description\t" + "\t".join(f"d0_{i}" for i in range(len(sids))) + "\n"
                "!Sample_description\t" + "\t".join(sids) + "\n"
                "!Sample_characteristics_ch1\t" + "\t".join(f"sample group: {g}" for g in grps) + "\n"
                "!Sample_characteristics_ch1\t" + "\t".join("tissue: Cerebellum" for _ in sids) + "\n"
            )
            _write_gz(d / "GSE116622_series_matrix.txt.gz", sm_txt)

            # Junction 1: Control=0.10, SOD1=0.05, ALShigh=0.30, ALSlow=0.20, C9=0.35, FTD=0.40
            # Junction 2: Control=0.80, SOD1=0.85, ALShigh=0.50, ALSlow=0.70, C9=0.45, FTD=0.40
            # Published sig.junctions.padj01 mimics LeafCutter alphabetical flip:
            #   ALShigh/ALSlow/C9 = Ref - Case (negative for J1, positive for J2)
            #   FTD = Case - Ref (positive for J1, negative for J2)
            rat_txt = (
                " ".join(sids) + "\n"
                "chr6:100:200:clu_1 0.10 0.10 0.05 0.05 0.30 0.30 0.20 0.20 0.35 0.35 0.40 0.40\n"
                "chr6:100:300:clu_1 0.80 0.80 0.85 0.85 0.50 0.50 0.70 0.70 0.45 0.45 0.40 0.40\n"
            )
            _write_gz(d / "GSE116622_DS_leafcutter.ratios_Conlon_et_al_2018.txt.gz", rat_txt)

            sig_txt = (
                "ALShigh ALSlow C9 FTD\n"
                '"chr6:100:200 GENE1" -0.22 -0.12 -0.27 0.32\n'
                '"chr6:100:300 GENE1" 0.32 0.12 0.37 -0.42\n'
                '"chrY:500:600 ZFY" -0.10 0.0 0.0 0.15\n'
            )
            _write_gz(d / "GSE116622_sig.junctions.padj01.sorted_by_max_deltapsi_Conlon_et_al_2018.txt.gz", sig_txt)

            res = load_conlon2018_leafcutter(
                junctions=["chr6:100:200", "chr6:100:300"],
                data_dir=d,
                verify_hash=False,
                include_sod1_pooled=True,
            )
            self.assertEqual(res["n_samples_matched"], 12)
            self.assertEqual(res["n_sig_junctions_total"], 3)
            self.assertEqual(res["n_sig_missing_from_ratios"], 1)
            self.assertEqual(len(res["internal_k_samples"]), 1)
            self.assertEqual(res["internal_k_samples"][0]["sample_id"], "EC07-internal-k")
            self.assertEqual(res["published_sign_orientation"], CONLON2018_PUBLISHED_SIGN_ORIENTATION)

            # Verify inverted vs concordant sign audit
            self.assertLess(res["sign_audit"]["ALShigh"]["pearson_r_vs_case_minus_pure_ctl"], -0.99)
            self.assertEqual(res["sign_audit"]["ALShigh"]["opposite_sign_vs_pure_ctl_pct"], 100.0)
            self.assertGreater(res["sign_audit"]["FTD"]["pearson_r_vs_case_minus_pure_ctl"], 0.99)
            self.assertEqual(res["sign_audit"]["FTD"]["opposite_sign_vs_pure_ctl_pct"], 0.0)

            # Verify pure Control (0.10) vs pooled Control+SOD1 (0.075) exact separation
            j1 = res["junctions"]["chr6:100:200"]["raw_groups"]["ALShigh"]
            self.assertAlmostEqual(j1["raw_dpsi_case_minus_pure_ctl"], 0.20, places=5)
            self.assertAlmostEqual(j1["raw_dpsi_case_minus_ctl_plus_sod1"], 0.225, places=5)

    def test_unmatched_columns_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            _write_gz(
                d / "GSE116622_series_matrix.txt.gz",
                "!Sample_description\tA\tB\n!Sample_characteristics_ch1\tsample group: Control\tsample group: FTD\n",
            )
            _write_gz(d / "GSE116622_DS_leafcutter.ratios_Conlon_et_al_2018.txt.gz", "A WRONG\nchr1:1:2:clu_1 0.1 0.2\n")
            _write_gz(
                d / "GSE116622_sig.junctions.padj01.sorted_by_max_deltapsi_Conlon_et_al_2018.txt.gz",
                "ALShigh ALSlow C9 FTD\n",
            )
            with self.assertRaisesRegex(ValueError, "bijection failed"):
                load_conlon2018_leafcutter(data_dir=d, verify_hash=False)

    def test_staged_conlon_dataset_when_present(self) -> None:
        staged = ROOT / "data" / "expansion_2026_12_p19" / "gse116622_conlon"
        if not staged.is_dir():
            return
        res = load_conlon2018_leafcutter(
            junctions=["chr20:63408536:63413408"],
            data_dir=staged,
            verify_hash=False,
            include_sod1_pooled=True,
        )
        self.assertEqual(res["modality"], "RNA_SPLICING_LEAFCUTTER")
        self.assertEqual(res["n_samples_matched"], 77)
        self.assertEqual(res["group_counts"]["Control"], 6)
        self.assertEqual(res["group_counts"]["SOD1"], 5)
        self.assertEqual(len(res["internal_k_samples"]), 2)
        self.assertEqual(res["n_sig_missing_from_ratios"], 604)
        kcnq = res["junctions"]["chr20:63408536:63413408"]
        self.assertLess(kcnq["published_sig"]["ALShigh"], 0.0)
        self.assertGreater(kcnq["raw_groups"]["ALShigh"]["raw_dpsi_case_minus_pure_ctl"], 0.0)
        res75 = load_conlon2018_leafcutter(
            junctions=["chr20:63408536:63413408"],
            data_dir=staged,
            verify_hash=False,
            exclude_internal_k=True,
        )
        self.assertEqual(sum(res75["group_counts"].values()), 75)


class TestV2194NonCommercialLicenseInvariants(unittest.TestCase):
    def test_l2_license_files_aligned(self) -> None:
        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        lic_data = (ROOT / "LICENSE-DATA.md").read_text(encoding="utf-8")
        pyproj = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")

        self.assertIn("PolyForm Noncommercial License 1.0.0", lic)
        self.assertIn("https://polyformproject.org/licenses/noncommercial/1.0.0", lic)
        self.assertIn("CC BY-NC 4.0", lic_data)
        self.assertIn("PolyForm-Noncommercial-1.0.0", lic_data)
        self.assertIn('license = { text = "PolyForm-Noncommercial-1.0.0" }', pyproj)
        self.assertIn("license: PolyForm-Noncommercial-1.0.0", cff)
        # No retrospective earlier-archive wording in LICENSE or LICENSE-DATA.md
        self.assertNotIn("earlier archived releases", lic.lower())
        self.assertNotIn("earlier archived releases", lic_data.lower())


if __name__ == "__main__":
    unittest.main()
