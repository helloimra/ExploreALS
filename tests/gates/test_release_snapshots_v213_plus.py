"""Release snapshot and audit-remediation gate tests covering ExploreALS v2.13.0 through v2.18.0+."""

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


class TestReleaseSnapshotsV213Plus(unittest.TestCase):
    def test_v2130_kcnma1_and_orbital_resilience_gates(self) -> None:
        """v2.13.0 Option-2 gates: EALS-059 (KCNMA1, L07), DS_PDB_KCNMA1 (9JO3), RUN-P4-041 & UPD-2026-12-16-11..12."""
        import csv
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
        html_path, html_txt = cached_explorer_html()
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
        html_path, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[4-9]\.\d+\)")
        for tok in ("EALS-060", "ACTL6B", "9UXC", "EALS-061", "INSR", "8VJB", "9UXC|8VJB|6V22|8QUD", *v2140_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        for bad_html in ("TDP-4343", "0/123 Exon-11 skips", "0/123 skips", "213 candidate-linked rows", "PMID:41497595"):
            self.assertNotIn(bad_html, html_txt, f"Stage C regression leaked into docs/index.html: {bad_html!r}")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:8[8-9]|9\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:15[4-9]|1[6-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:28[4-9]|29\d|3\d\d)` rows; `(?:309|3[1-9]\d)` total trials")

    def test_v2150_eals059_060_061_discriminating_tests_gates(self) -> None:
        """v2.15.0 Option-1 gates: RUN-P4-043, UPD-2026-12-17-05..07, 16 net-new PMIDs, 3 BK provocation NCTs & triage-card syncs."""
        import csv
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
        html_path, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.1[5-9]\.\d+\)")
        for tok in ("7S0Q", "6LTJ", "7VDV", "6V35", "9JO4", "10AD", "8GHF", "8S3E", "NCT03887325", "NCT05378074", "NCT07955857", *v2150_uids):
            self.assertIn(tok, html_txt, f"Missing {tok!r} in compiled Explorer HTML")
        sch_txt = (ROOT / "schemas" / "SCHEMAS.md").read_text(encoding="utf-8")
        self.assertRegex(sch_txt, r"`(?:89|9\d)` core computational")
        self.assertRegex(sch_txt, r"`(?:15[7-9]|1[6-9]\d)` rows: `UPD-\*`")
        self.assertRegex(sch_txt, r"`(?:28[7-9]|29\d|3\d\d)` rows; `(?:31[2-9]|3[2-9]\d)` total trials")

    def test_v2151_csf_survivorship_safety_and_errata_gates(self) -> None:
        """v2.15.1 Option-1 gates: RUN-P4-044, UPD-2026-12-18-01..03, UPD-2026-12-14-13/04-03 errata, 7 PMIDs, 8 NCTs & card syncs."""
        import csv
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
        html_path, html_txt = cached_explorer_html()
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
        html_path, html_txt = cached_explorer_html()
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
        html_path, html_txt = cached_explorer_html()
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

        # C6: test_shared_loaders.py --clean-clone preset & mutual exclusion with --require-all (in-process)
        import io
        from contextlib import redirect_stderr, redirect_stdout
        import test_shared_loaders as tsl

        buf_err1 = io.StringIO()
        with redirect_stderr(buf_err1):
            rc_mut1 = tsl.main(["--require-all", "--clean-clone"])
        self.assertEqual(rc_mut1, 2, buf_err1.getvalue())
        self.assertIn("--require-all cannot be combined", buf_err1.getvalue())

        buf_err2 = io.StringIO()
        with redirect_stderr(buf_err2):
            rc_mut2 = tsl.main(["--require-all", "--allow-skip-tags", "rdkit"])
        self.assertEqual(rc_mut2, 2, buf_err2.getvalue())

        buf_out, buf_err = io.StringIO(), io.StringIO()
        with redirect_stdout(buf_out), redirect_stderr(buf_err):
            rc_ok = tsl.main(["--suite", "unit", "--clean-clone", "-k", "test_load_locked_citations_extract_and_non_vacuous"])
        self.assertEqual(rc_ok, 0, buf_out.getvalue() + buf_err.getvalue())

    def test_v2170_eals062_chr4p16_dissection_and_tier4_park_gates(self) -> None:
        """v2.17.0 Option B gates: EALS-062 (TMEM175) Tier 4 parking (Unproven preserved), RUN-P4-046, 1,280 PMIDs, UPD-2026-12-19-08..09."""
        import csv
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
        html_path, html_txt = cached_explorer_html()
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
        html_path, html_txt = cached_explorer_html()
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
        html_path, html_txt = cached_explorer_html()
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

    def test_v2190_noncommercial_full_ingestion_gates(self) -> None:
        """v2.19.0 gates: RUN-P4-048, 2 direct-fetch non-commercial Tier-B datasets (72 total, never redistributed),
        22 overlap clusters, 1,289+ PMIDs / 1,182+ DOIs / 313+ NCTs, UPD-2026-12-20-01..03, LICENSE-DATA Sec 6, and HTML parity."""
        import csv
        import json
        import re

        # 1. RUN-P4-048 JSON (LF-only, decoupled controls & benchmarks, zero >=15-nt oligo leaks)
        r48_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_048_v2190_noncommercial_evidence_eval.json"
        self.assertTrue(r48_fp.is_file(), f"Missing RUN-P4-048 JSON: {r48_fp}")
        raw_bytes = r48_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-048 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r48 = json.loads(raw_txt)
        self.assertTrue(r48.get("controls_passed"))
        self.assertTrue(r48.get("published_benchmark_passed"))
        self.assertEqual(r48["zenodo_18931240_zfhx3"]["total_unique_samples"], 7552)
        self.assertEqual(r48["zenodo_18931240_zfhx3"]["als_ge42_sca4_carriers"], 0)
        self.assertTrue(r48["zenodo_18931240_zfhx3"]["motif_country_separation_quarantined"])
        self.assertEqual(r48["shibata2026_setd5_and_multiomics"]["shibata_moesm3_total_tabs"], 43)
        self.assertTrue(r48["trautwig2025_dia_center_ols_and_saloner_ceiling"]["dlg4_sparse_raw_dia_below_50pct_anova_qc_and_null"])
        self.assertGreater(r48["trautwig2025_dia_center_ols_and_saloner_ceiling"]["genes"]["IGFBP2"]["center_ols_p"], 0.10)

        # 2. Datasets manifest (72+ total; both non-commercial sets strictly TIER_B_PUBLISHER_HTTPS_FETCH) + 22+ overlap clusters
        with (ROOT / "registries" / "datasets_manifest.csv").open(encoding="utf-8-sig") as fh:
            dm_by_id = {r["dataset_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(dm_by_id), 72)
        for did, lic_tok in (
            ("DS_ZENODO_18931240_ZFHX3", "CC BY-NC 4.0"),
            ("DS_SHIBATA2026_SETD5_ESM", "CC BY-NC-ND 4.0"),
        ):
            self.assertIn(did, dm_by_id, f"Missing {did} in datasets_manifest.csv")
            self.assertEqual(dm_by_id[did]["redistribution_tier"], "TIER_B_PUBLISHER_HTTPS_FETCH")
            self.assertIn(lic_tok, dm_by_id[did]["license_or_access"])
        with (ROOT / "registries" / "cohort_overlap_map.csv").open(encoding="utf-8-sig") as fh:
            ovl_by_id = {r["overlap_group_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(ovl_by_id), 22)
        for oid in ("OVL_PROJECT_MINE_WGS_EXOME", "OVL_UKB_OLINK_PLASMA", "OVL_UCSF_ALLFTD_CSF"):
            self.assertIn(oid, ovl_by_id, f"Missing overlap cluster {oid}")
        self.assertIn("Klimovski2026", ovl_by_id["OVL_OXFORD_AMBROSIA_UK_CSF"]["datasets_involved"])

        # 3. Citation lock v2.19.0 (1,289+ PMIDs, 1,182+ DOIs, 313+ NCTs) & UPD-2026-12-20-01..03
        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 19, 0))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1289)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1182)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 313)
        self.assertIn("22895718", lock["pmids"])
        for doi in ("10.5281/zenodo.18931240", "10.17632/stcztggnnp.3", "10.1038/s42003-026-11466-4"):
            self.assertIn(doi, lock["dois"])
        for nct in ("NCT04363684", "NCT05184569"):
            self.assertIn(nct, lock["ncts"])
        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 175)
        for uid in ("UPD-2026-12-20-01", "UPD-2026-12-20-02", "UPD-2026-12-20-03"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.19.0")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-048")

        # 4. Legal triad (LICENSE-DATA Section 6) & compiled Explorer HTML v2.19.0 parity
        lic_txt = (ROOT / "LICENSE-DATA.md").read_text(encoding="utf-8")
        self.assertIn("## 6. Third-Party Non-Commercial Datasets", lic_txt)
        self.assertIn("DS_ZENODO_18931240_ZFHX3", lic_txt)
        self.assertIn("DS_SHIBATA2026_SETD5_ESM", lic_txt)
        _, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.19\.\d+\)")
        for tok in ("UPD-2026-12-20-01", "UPD-2026-12-20-02", "UPD-2026-12-20-03", "OVL_PROJECT_MINE_WGS_EXOME", "OVL_UCSF_ALLFTD_CSF", "OVL_UKB_OLINK_PLASMA", "LICENSE-DATA.md Section 6", "Sections 3&ndash;6", "ATP-bound human KCC2b PDB 9RNJ", "polyampholyte motif (PAM)"):
            self.assertIn(tok, html_txt, f"Missing v2.19.0 token {tok!r} in Explorer HTML")
        # 5. Ensure zero non-commercial raw third-party datasets or Phase 27 downloads leak into public export
        pub_root = ROOT / "reports" / "github_pages"
        if pub_root.is_dir():
            leaked_nc = [
                p.as_posix()
                for p in pub_root.rglob("*")
                if any(tok in p.as_posix().lower() for tok in ("expansion_2026_12_p27", "phase27_bucket1a", "primary_downloads", "zfhx3_genotypes", "42003_2026_11466_moesm3"))
            ]
            self.assertEqual(leaked_nc, [], f"Non-commercial raw files leaked into public export: {leaked_nc}")

    def test_v2191_pav_and_circrna_firewall_gates(self) -> None:
        """v2.19.1 Option-1 gates: RUN-P4-049 (5 SHA-256-verified datasets), SRL rs58255304 486/932/857/473 aa,
        RLIG1 Exon-2 118-nt frameshift 38-aa NMD correction, Spillman RTCB padj<0.05, CIRI2 GT-AG firewall,
        1,299+ PMIDs / 1,193+ DOIs, UPD-2026-12-20-04..05, and Explorer HTML parity."""
        import csv
        import json
        import re

        r49_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_049_v2191_conjectures_firewall_eval.json"
        self.assertTrue(r49_fp.is_file(), f"Missing RUN-P4-049 JSON: {r49_fp}")
        raw_bytes = r49_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-049 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r49 = json.loads(raw_txt)
        self.assertTrue(r49.get("controls_passed"))
        self.assertTrue(r49.get("published_benchmark_passed"))
        self.assertEqual(len(r49.get("datasets_sha256", {})), 5)
        srl = r49["srl_conjecture281_pav_benchmark"]
        self.assertEqual(srl["ENST00000572111_grch38_ref"]["protein_len_aa"], 486)
        self.assertTrue(srl["ENST00000572111_grch38_ref"]["triggers_50nt_ejc_nmd_rule"])
        self.assertEqual(srl["ENST00000572111_rs58255304_alt_rescue"]["protein_len_aa"], 932)
        self.assertEqual(srl["ENST00000572111_upstream_4206953_bypass"]["protein_len_aa"], 857)
        self.assertEqual(srl["mane_select_ENST00000399609_7"]["protein_len_aa"], 473)
        rlig1 = r49["rlig1_tdp43_exon2_118nt_nmd_correction"]
        self.assertEqual(rlig1["gencode_v46_exon2_1based_closed"]["len"], 118)
        self.assertEqual(rlig1["brown2022_moesm11_reported_exon_length_off_by_one"], 117)
        self.assertEqual(rlig1["canonical_exon2_included"]["protein_len_aa"], 325)
        self.assertEqual(rlig1["tdp43_kd_exon2_skipped"]["protein_len_aa"], 38)
        self.assertTrue(rlig1["tdp43_kd_exon2_skipped"]["triggers_50nt_ejc_nmd_rule"])
        self.assertLess(r49["spillman2026_c9ftd_proteomics"]["RTCB"]["homogenate_protein"]["padj"], 0.05)

        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 19, 1))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1299)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1193)
        for pm in ("28334140", "36050321", "38823018", "39845873", "39966646", "40112111", "41310232", "41748288", "42097137", "43132787"):
            self.assertIn(pm, lock["pmids"], f"Missing v2.19.1 locked PMID:{pm}")
        self.assertIn("10.64898/2026.12.17.774882", lock["dois"])

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 177)
        for uid in ("UPD-2026-12-20-04", "UPD-2026-12-20-05"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.19.1")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-049")

        _, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.19\.[1-9]\d*\)")
        for tok in ("UPD-2026-12-20-04", "UPD-2026-12-20-05", "rs58255304", "PMID:28334140", "118-nt frameshift"):
            self.assertIn(tok, html_txt, f"Missing v2.19.1 token {tok!r} in Explorer HTML")

    def test_v2192_bucket1b_noncommercial_full_ingestion_gates(self) -> None:
        """v2.19.2 Option-1 gates: RUN-P4-050 (7 SHA-256-verified datasets), NEALS clean-52 exact
        OVL_NEALS_CSF NPTX2/VGF parity, SLAM-seq RPTOR/EHMT1, Scialo TARDBP KD, Yadav TMEM173 alias,
        1,300+ PMIDs / 1,195+ DOIs / 314+ NCTs / 23+ overlaps, UPD-2026-12-20-06..09, and Explorer HTML parity."""
        import csv
        import json
        import re

        r50_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_050_v2192_bucket1b_noncommercial_eval.json"
        self.assertTrue(r50_fp.is_file(), f"Missing RUN-P4-050 JSON: {r50_fp}")
        raw_bytes = r50_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-050 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r50 = json.loads(raw_txt)
        self.assertTrue(r50.get("controls_passed"))
        self.assertTrue(r50.get("published_benchmark_passed"))
        self.assertEqual(len(r50.get("datasets_sha256", {})), 7)
        neals = r50["neals_clean52_longitudinal_csf"]["genes"]
        self.assertAlmostEqual(neals["NPTX2"]["within_patient_fe_slope_per_visit"], -0.2673, places=3)
        self.assertAlmostEqual(neals["VGF"]["within_patient_fe_slope_per_visit"], -0.1081, places=3)
        self.assertLess(r50["slamseq_gse296716_tdpkd"]["genes"]["RPTOR"]["log2fc_tdpkd_vs_ctrl"], -0.4)
        self.assertLess(r50["slamseq_gse296716_tdpkd"]["genes"]["EHMT1"]["log2fc_tdpkd_vs_ctrl"], -0.4)
        self.assertLess(r50["scialo_pxd058981_shsy5y"]["TARDBP"]["log2fc_kd_vs_neg"], -1.5)
        self.assertGreater(r50["yadav_spinal_controls_and_aliases"]["genes"]["TMEM173"]["non_neuronal_cpm"], 5.0)
        self.assertTrue(r50["synthetic_mathematical_controls"]["all_passed"])

        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 19, 2))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1300)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1195)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 314)
        self.assertIn("19743466", lock["pmids"])
        self.assertIn("NCT00136110", lock["ncts"])
        self.assertIn("10.6084/m9.figshare.29628653.v1", lock["dois"])

        with (ROOT / "registries" / "cohort_overlap_map.csv").open(encoding="utf-8-sig") as fh:
            ov_ids = {r["overlap_group_id"] for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(ov_ids), 23)
        self.assertIn("OVL_UNC_DUKE_CYTOF_PBMC", ov_ids)

        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            ct_ids = {r["nct_id"] for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(ct_ids), 314)
        self.assertIn("NCT00136110", ct_ids)

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 181)
        for uid in ("UPD-2026-12-20-06", "UPD-2026-12-20-07", "UPD-2026-12-20-08", "UPD-2026-12-20-09"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.19.2")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-050")
        self.assertIn("RUN-P4-050", lu_by_id["UPD-2026-12-19-05"]["verification_anchor"])
        self.assertNotIn("PFN1-regulated protective", lu_by_id["UPD-2026-12-19-05"]["new_evidence_or_revision"])

        with (ROOT / "registries" / "phase4_unified_portfolio.csv").open(encoding="utf-8-sig") as fh:
            port_by_acc = {r["accession_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("SLC25A51", port_by_acc["EALS-030"]["key_quantitative_anchor"])
        self.assertNotIn("OVL_UNC_DUKE_CYTOF_PBMC", port_by_acc["EALS-030"]["key_quantitative_anchor"])
        self.assertIn("OVL_UNC_DUKE_CYTOF_PBMC", port_by_acc["EALS-031"]["key_quantitative_anchor"])
        for synced_acc in ("EALS-039", "EALS-049", "EALS-054"):
            self.assertIn("RUN-P4-050", port_by_acc[synced_acc]["key_quantitative_anchor"])
        self.assertNotIn("PFN1-regulated protective", port_by_acc["EALS-053"]["key_quantitative_anchor"])
        self.assertNotIn("PFN1-regulated protective", port_by_acc["EALS-058"]["key_quantitative_anchor"])

        with (ROOT / "registries" / "cohort_overlap_map.csv").open(encoding="utf-8-sig") as fh:
            ov_by_id = {r["overlap_group_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(ov_by_id["OVL_MIT_PINEDA_CORTEX"]["donor_accounting_and_anti_pseudoreplication_rule"].count("van Dijk & Kenna 2026"), 1)
        self.assertNotIn("Phase 15", ov_by_id["OVL_UNC_DUKE_CYTOF_PBMC"]["donor_accounting_and_anti_pseudoreplication_rule"])

        _, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.19\.[2-9]\d*\)")
        self.assertNotIn("PFN1-regulated protective", html_txt)
        self.assertNotIn("ANOVA omnibus ANOVA", html_txt)
        for tok in ("UPD-2026-12-20-06", "UPD-2026-12-20-07", "UPD-2026-12-20-08", "UPD-2026-12-20-09", "PMID:19743466", "NCT00136110"):
            self.assertIn(tok, html_txt, f"Missing v2.19.2 token {tok!r} in Explorer HTML")

    def test_v2193_clinical_paralog_pkpd_guardrails_gates(self) -> None:
        """v2.19.3 Option-1 gates: RUN-P4-051 (5 Tier-A SHA-256 datasets), EALS-031 non-depleting comparator fix,
        1,329+ PMIDs / 1,224+ DOIs / 319+ NCTs / 28+ international trials (347 records / 344 unique protocols),
        EU CTIS AB23005 SUSPENDED & AB19001 HALTED, EXPERTS-ALS ISRCTN15525855, UPD-2026-12-20-10..12, and HTML parity."""
        import csv
        import json
        import re

        r51_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_051_v2193_clinical_paralog_pkpd_guardrails_eval.json"
        self.assertTrue(r51_fp.is_file(), f"Missing RUN-P4-051 JSON: {r51_fp}")
        raw_bytes = r51_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-051 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r51 = json.loads(raw_txt)
        self.assertTrue(r51.get("controls_passed"))
        self.assertTrue(r51.get("published_benchmark_passed"))
        self.assertEqual(len(r51.get("datasets_sha256", {})), 5)
        self.assertAlmostEqual(r51["mathematical_and_pkpd_controls"]["nct01786174_4wk_mde80"]["alsfrs_r_mde80_pts_4wk"], 2.52, places=2)
        self.assertIn("ATP1A2_base", r51["nygc_spinal_deconvolution"]["Lumbar"])
        self.assertIn("SLC1A2_base", r51["nygc_spinal_deconvolution"]["Cervical"])
        self.assertGreater(r51["nygc_spinal_deconvolution"]["Lumbar"]["S1PR5_bio7_plus_MOG"]["p_hc3"], 0.40)
        self.assertGreater(r51["nygc_spinal_deconvolution"]["Lumbar"]["IL34_plus_PMP22"]["p_hc3"], 0.50)
        self.assertGreater(r51["nygc_spinal_deconvolution"]["Lumbar"]["ATP1A2_plus_AQP4"]["p_hc3"], 0.40)
        self.assertLess(r51["nygc_spinal_deconvolution"]["Cervical"]["SLC1A2_plus_AQP4"]["p_hc3"], 0.01)

        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 19, 3))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1329)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1224)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 319)
        for pm in ("28662296", "29576505", "30496099", "41287056", "28920954", "43095974", "25344630", "40541176"):
            self.assertIn(pm, lock["pmids"], f"Missing v2.19.3 PMID:{pm}")
        for nct in ("NCT01786174", "NCT01665144", "NCT06141486", "NCT03435861", "NCT02646982"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.19.3 {nct}")

        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            ct_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(ct_by_id), 319)
        self.assertEqual(ct_by_id["NCT01786174"]["affected_eals_ids"], "EALS-031")
        self.assertEqual(ct_by_id["NCT04322149"]["affected_eals_ids"], "EALS-031")

        intl_obj = json.loads((ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json").read_text(encoding="utf-8-sig"))
        intl_by_id = {t["nct"]: t for t in intl_obj.get("trials", [])}
        self.assertGreaterEqual(len(intl_by_id), 28)
        self.assertEqual(intl_by_id["EUCT:2024-511244-12-01"]["st"], "SUSPENDED")
        self.assertEqual(intl_by_id["EUCT:2024-511244-12-01"]["cross"], "NCT07174492")
        self.assertEqual(intl_by_id["EUCT:2024-516671-33-00"]["st"], "HALTED")
        self.assertEqual(intl_by_id["EUCT:2024-516671-33-00"]["cross"], "NCT03127267")
        self.assertIn("neflamapimod", intl_by_id["ISRCTN15525855"]["bsum"].lower())

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 184)
        for uid in ("UPD-2026-12-20-10", "UPD-2026-12-20-11", "UPD-2026-12-20-12"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.19.3")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-051")

        html_path, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.19\.[3-9]\d*\)")
        self.assertNotIn("immune depletion trials (basiliximab, tegoprubart", html_txt)
        for tok in ("UPD-2026-12-20-10", "UPD-2026-12-20-11", "UPD-2026-12-20-12", "NCT01786174", "EUCT:2024-511244-12-01", "EUCT:2024-516671-33-00", "PMID:28662296", "PMID:40541176"):
            self.assertIn(tok, html_txt, f"Missing v2.19.3 token {tok!r} in Explorer HTML")
        mono31 = html_path.parent / "monographs" / "EALS-031.html"
        if mono31.is_file():
            m31_txt = mono31.read_text(encoding="utf-8")
            self.assertNotIn("immune depletion trials (basiliximab, tegoprubart", m31_txt)
            self.assertIn("Fc-silenced non-depleting anti-CD40LG", m31_txt)
            self.assertIn("NCT01786174", m31_txt)

    def test_v2194_conlon_rock_pde4_abl_and_l2_gates(self) -> None:
        """v2.19.4 Option-1 & L2 license gates: RUN-P4-052 (4 Tier-A SHA-256 datasets, full genome-wide
        Conlon 2018 77/77 sign audit across ALShigh/ALSlow/C9/FTD, KCNQ2 Intron-15 sign reconciliation),
        1,357+ PMIDs / 1,252+ DOIs (incl. CrossRef Nov 2026 BMC Medicine iDReAM Ph2) / 330+ NCTs /
        30+ international trials (360 records / 355 unique protocols), UPD-2026-12-22-01..04,
        PolyForm-Noncommercial-1.0.0 + CC BY-NC 4.0 licensing, and Explorer / EALS-030 HTML parity."""
        import csv
        import json
        import re

        r52_fp = ROOT / "work" / "phase4_final_synthesis" / "outputs" / "run_p4_052_v2194_conlon_rock_pde4_abl_guardrails_eval.json"
        self.assertTrue(r52_fp.is_file(), f"Missing RUN-P4-052 JSON: {r52_fp}")
        raw_bytes = r52_fp.read_bytes()
        self.assertNotIn(b"\r\n", raw_bytes, "RUN-P4-052 JSON must be LF-only")
        raw_txt = raw_bytes.decode("utf-8")
        self.assertIsNone(re.search(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", raw_txt, re.I))
        r52 = json.loads(raw_txt)
        self.assertTrue(r52.get("controls_passed"))
        self.assertTrue(r52.get("published_benchmark_passed"))
        self.assertEqual(len(r52.get("datasets_sha256", {})), 4)
        con = r52["conlon_2018_audit"]
        self.assertEqual(con["n_samples_matched"], 77)
        self.assertEqual(con["n_sig_missing_from_ratios"], 604)
        self.assertEqual(len(con["internal_k_samples"]), 2)
        sa = con["sign_audit"]
        self.assertGreaterEqual(sa["ALShigh"]["n_nonzero_sig"], 19000)
        self.assertGreaterEqual(sa["ALSlow"]["n_nonzero_sig"], 50)
        self.assertGreaterEqual(sa["C9"]["n_nonzero_sig"], 20000)
        self.assertGreaterEqual(sa["FTD"]["n_nonzero_sig"], 45000)
        self.assertLess(sa["ALShigh"]["pearson_r_vs_case_minus_ctl_plus_sod1"], -0.96)
        self.assertLess(sa["ALSlow"]["pearson_r_vs_case_minus_ctl_plus_sod1"], -0.98)
        self.assertGreater(sa["FTD"]["opposite_sign_vs_pure_ctl_pct"], 7.0)
        self.assertLess(sa["FTD"]["opposite_sign_vs_ctl_plus_sod1_pct"], 5.0)
        kcnq2 = con["kcnq2_intron15_reconciliation"]
        self.assertLess(kcnq2["published_sig"]["ALShigh"], 0.0)
        self.assertGreater(kcnq2["raw_groups"]["ALShigh"]["raw_dpsi_case_minus_pure_ctl"], 0.0)
        self.assertAlmostEqual(r52["pkpd_bounds"]["belumosudil_nda214783"]["cmax_u_plasma_nm"], 1.072, places=3)
        self.assertAlmostEqual(r52["pkpd_bounds"]["nerandomilast_nda218764"]["cu_plasma_avg_18mg_bid_nm"], 50.55, places=2)

        lock = json.loads((ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(tuple(int(x) for x in str(lock["schema_version"]).split(".")), (2, 19, 4))
        self.assertGreaterEqual(len(lock.get("pmids", {})), 1357)
        self.assertGreaterEqual(len(lock.get("dois", {})), 1252)
        self.assertGreaterEqual(len(lock.get("ncts", {})), 330)
        self.assertIn("10.1186/s12916-026-05410-w", lock["dois"])
        for pm in ("29229983", "42372734", "38416402", "17903999", "40387033", "34016561", "41634026", "41721133"):
            self.assertIn(pm, lock["pmids"], f"Missing v2.19.4 PMID:{pm}")
        for nct in ("NCT05218668", "NCT01935518", "NCT02238626", "NCT02714036", "NCT03655236", "NCT03888222"):
            self.assertIn(nct, lock["ncts"], f"Missing v2.19.4 {nct}")

        with (ROOT / "registries" / "clinical_trials_ledger.csv").open(encoding="utf-8-sig") as fh:
            ct_by_id = {r["nct_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(ct_by_id), 330)
        self.assertEqual(ct_by_id["NCT05218668"]["affected_eals_ids"], "EALS-038;EALS-045")
        self.assertEqual(ct_by_id["NCT01935518"]["affected_eals_ids"], "EALS-038;EALS-045")

        intl_obj = json.loads((ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json").read_text(encoding="utf-8-sig"))
        intl_by_id = {t["nct"]: t for t in intl_obj.get("trials", [])}
        self.assertGreaterEqual(len(intl_by_id), 30)
        self.assertEqual(intl_by_id["jRCT2051190001"]["cross"], "NCT04744532")
        self.assertEqual(intl_by_id["jRCT2051220002"]["cross"], "NCT04744532")

        with (ROOT / "registries" / "living_evidence_updates.csv").open(encoding="utf-8-sig") as fh:
            lu_by_id = {r["update_id"]: r for r in csv.DictReader(fh)}
        self.assertGreaterEqual(len(lu_by_id), 188)
        for uid in ("UPD-2026-12-22-01", "UPD-2026-12-22-02", "UPD-2026-12-22-03", "UPD-2026-12-22-04"):
            self.assertIn(uid, lu_by_id)
            self.assertEqual(lu_by_id[uid]["release_tag"], "v2.19.4")
            self.assertEqual(lu_by_id[uid]["verification_anchor"], "RUN-P4-052")
        self.assertNotIn("54.8 nM", lu_by_id["UPD-2026-12-22-03"]["new_evidence_or_revision"])
        self.assertNotIn("P-gp/BCRP efflux", lu_by_id["UPD-2026-12-22-02"]["new_evidence_or_revision"])
        self.assertIn("2.53-5.06 nM", lu_by_id["UPD-2026-12-22-03"]["new_evidence_or_revision"])

        with (ROOT / "registries" / "analysis_runs.csv").open(encoding="utf-8-sig") as fh:
            ar_by_id = {r["analysis_run_id"]: r for r in csv.DictReader(fh)}
        self.assertIn("to 1,329", ar_by_id["RUN-P4-002"]["summary"])
        self.assertIn("to 1,300", ar_by_id["RUN-P4-002"]["summary"])
        self.assertIn("19 cohort-overlap clusters", ar_by_id["RUN-P4-002"]["summary"])

        html_path, html_txt = cached_explorer_html()
        self.assertRegex(html_txt, r"Updated Dec 2026 \(v2\.19\.[4-9]\d*\)")
        for tok in (
            "UPD-2026-12-22-01",
            "UPD-2026-12-22-02",
            "UPD-2026-12-22-03",
            "UPD-2026-12-22-04",
            "NCT05218668",
            "jRCT2051220002",
            "PolyForm-Noncommercial-1.0.0",
            "CC BY-NC 4.0",
            "deduplicating 5 dual-registered NCT/international pairs",
        ):
            self.assertIn(tok, html_txt, f"Missing v2.19.4 token {tok!r} in Explorer HTML")
        self.assertNotIn("54.8 nM", html_txt)
        self.assertIn("clinical P-gp/BCRP/OATP1B1 DDI", html_txt)
        mono30 = html_path.parent / "monographs" / "EALS-030.html"
        if mono30.is_file():
            m30_txt = mono30.read_text(encoding="utf-8")
            self.assertIn("NCT05218668", m30_txt)
            self.assertIn("PMID:42372734", m30_txt)
            self.assertIn("PolyForm-Noncommercial-1.0.0", m30_txt)
            self.assertIn("CC BY-NC 4.0", m30_txt)

if __name__ == "__main__":
    unittest.main()
