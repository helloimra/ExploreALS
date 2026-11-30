"""Unit and integration self-tests for src/carbon_als/ (loaders, mmcif_parser, skill_cli, allostery_pkpd)."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from carbon_als.allostery_pkpd import (  # noqa: E402
    calibrate_bexi_mwc_to_empirical,
    compute_cd38_cadpr_dilution_and_audit_bound,
    hetero_octamer_tlock_inhibition,
    simulate_coupled_pikfyve_casm_pkpd,
    simulate_pulsed_vs_continuous_pkpd,
    sweep_coupled_pikfyve_casm_sensitivity,
    sweep_pulsed_pkpd_sensitivity,
    sweep_sarm1_mwc_threshold_synergy,
)
from carbon_als.splice_design import (  # noqa: E402
    duplex_tm_moe,
    duplex_tm_moe_physiological,
    score_target_intervals,
)
from carbon_als.loaders import (  # noqa: E402
    assert_1based_exon_coords,
    assert_modality,
    assert_unique_donors,
    download_https_structure,
    load_brown2022_splicing,
    load_bye2025_screen,
    load_edinburgh_pseudobulk,
    load_oneill2025_subtypes,
    load_pineda2024_pseudobulk,
    load_spillman2026_fractions,
    load_zhang2026_spatial,
    resolve_dataset_path,
)
from carbon_als.mmcif_parser import (  # noqa: E402
    ca_rmsd_kabsch,
    load_mmcif_structure,
    score_pocket_steric_complementarity,
)
from carbon_als.skill_cli import (  # noqa: E402
    filter_offtarget_liabilities,
    parse_json_ignoring_banner,
    run_skill_cli_to_file,
    sanitize_chembl_filters,
)


def _has_ds(dataset_id: str) -> bool:
    try:
        return resolve_dataset_path(dataset_id, verify_hash=False).exists()
    except (FileNotFoundError, KeyError):
        return False


def main() -> None:
    is_pub = (ROOT / "docs" / "index.html").is_file() and not (ROOT / "reports" / "candidates").is_dir()
    eff_mode = "cached" if is_pub else "full"

    # 1. Anti-pseudoreplication guard blocks duplicate donors
    try:
        assert_unique_donors(["Donor1", "Donor2", "Donor1"], "unit_test")
        raise AssertionError("Expected assert_unique_donors to fail on duplicate donor!")
    except AssertionError as exc:
        assert "PSEUDOREPLICATION BLOCKED" in str(exc)

    # 2. Modality guard blocks bogus modality tags
    try:
        assert_modality("FAKE_ASSAY", "unit_test")
        raise AssertionError("Expected assert_modality to fail on invalid modality!")
    except ValueError:
        pass

    # 3. Brown 2022 loader verifies multiplex splice targets (when DS_CRYPTIC staged)
    if _has_ds("DS_CRYPTIC"):
        b22 = load_brown2022_splicing(["KCNQ2", "UNC13A", "STMN2", "G2E3"])
        assert b22["splicing_modality"] == "RNA_SPLICING_MAJIQ" and len(b22["junctions_df"]) >= 4

    # 4. Bye 2025 loader verifies bit-exact Riluzole #1 (+3.959 d) (when DS005_BYE staged)
    if _has_ds("DS005_BYE"):
        bye = load_bye2025_screen()
        assert len(bye) == 107 and bye.iloc[0]["drug"] == "Riluzole"
        assert abs(float(bye.iloc[0]["mean_paired_dmso_days"]) - 3.959) < 0.002

    # 5. Spillman 2026 loader separates Synaptosome vs Homogenate DIA protein from MOESM2 RNA-seq
    if _has_ds("DS029_SPILL"):
        sp = load_spillman2026_fractions(["TFRC", "G2E3", "CHMP2B"])
        assert sp["TFRC"]["synaptosome_protein"]["modality"] == "PROTEOMICS_DIA"
        assert sp["G2E3"].get("synaptosome_protein") is None
        assert sp["G2E3"]["homogenate_rnaseq"]["modality"] == "RNASEQ_DESEQ2"

    # 6. 1-based closed exon coordinate guard blocks 0-based BED start offset
    assert assert_1based_exon_coords(63442406, 63442531, 63442406, 63442531, "KCNQ2_Ex5") == 126
    try:
        assert_1based_exon_coords(63442405, 63442531, 63442406, 63442531, "KCNQ2_Ex5")
        raise AssertionError("Expected 0-based BED start 63442405 to be blocked!")
    except AssertionError as exc:
        assert "ZERO_BASED_BED_OFFSET_BLOCKED" in str(exc)

    # 7. HTTPS-only structural downloader blocks passive FTP URLs
    try:
        download_https_structure("ftp://ftp.wwpdb.org/pub/pdb/data/structures/all/mmCIF/7cr2.cif.gz", ROOT / "tmp.cif")
        raise AssertionError("Expected ftp:// URL to be blocked!")
    except ValueError as exc:
        assert "FTP_OR_INSECURE_URL_BLOCKED" in str(exc)

    # 8. Quote-safe mmCIF parser captures polymeric covalent HETATM VI3 at SARM1 seq=311 in 7DJT + quoted O4' in 9TZY
    s_7djt = None
    if _has_ds("DS_PDB_7DJT") and _has_ds("DS_PDB_9TZY"):
        s_7djt = load_mmcif_structure(ROOT / "data/pharmacology_structures/phase2_pdb/pdb_00007djt.cif")
        mod_311 = [a for a in s_7djt.modified_polymer_atoms if a.chain_id == "A" and a.seq_id == 311]
        assert mod_311 and mod_311[0].comp_id == "VI3", "Failed to capture covalent Cys311 HETATM VI3 in 7DJT!"
        s_9tzy = load_mmcif_structure(ROOT / "data/pharmacology_structures/phase2_pdb/pdb_00009tzy.cif")
        assert any(a.comp_id == "A1JZ0" for a in s_9tzy.ligand_atoms), "Failed to capture BEXi adduct A1JZ0 in 9TZY!"
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".cif", delete=False, encoding="utf-8") as tf:
        tf.write(
            "data_test\nloop_\n_atom_site.group_PDB\n_atom_site.label_atom_id\n_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n_atom_site.label_seq_id\n_atom_site.auth_seq_id\n"
            "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "HETATM \"O4'\" 1AD A . 901 1.0 2.0 3.0\n"
        )
        tf_path = Path(tf.name)
    try:
        s_q = load_mmcif_structure(tf_path)
        assert len(s_q.ligand_atoms) == 1 and s_q.ligand_atoms[0].atom_name == "O4'"
    finally:
        tf_path.unlink(missing_ok=True)

    # 9. Kabsch RMSD + 3D pocket steric/off-target scorer
    pts = np.array([[0.0, 0.0, 0.0], [8.5, 0.0, 0.0], [0.0, 8.5, 0.0], [0.0, 0.0, 8.5]])
    tiny_pts = np.array([[0.0, 0.0, 0.0], [4.5, 0.0, 0.0], [0.0, 4.5, 0.0], [0.0, 0.0, 4.5]])
    assert ca_rmsd_kabsch(pts, pts + 2.5) < 1e-9
    clean_sc = score_pocket_steric_complementarity(pts, 230.0, -85.1, min_offtarget_ic50_nm=5000.0)
    promisc_sc = score_pocket_steric_complementarity(pts, 230.0, -85.1, min_offtarget_ic50_nm=15.0)
    clash_sc = score_pocket_steric_complementarity(tiny_pts, 230.0, -85.1, min_offtarget_ic50_nm=5000.0)
    assert clean_sc["offtarget_clean_ge_1uM"] is True and clean_sc["pocket_selectivity_score"] > promisc_sc["pocket_selectivity_score"] > 0.0
    assert clash_sc["steric_clash_flag"] is True and clash_sc["pocket_selectivity_score"] == 0.0

    # 10. ChEMBL __range sanitizer & off-target liability stripper
    sanitized = sanitize_chembl_filters(["molecule_properties__mw_freebase__range=175,285", "max_phase=4"])
    assert sanitized == ["molecule_properties__mw_freebase__gte=175", "molecule_properties__mw_freebase__lte=285", "max_phase=4"]
    kept = filter_offtarget_liabilities(
        [{"molecule_chembl_id": "CHEMBL_A"}, {"molecule_chembl_id": "CHEMBL_B"}],
        {"CHEMBL_A": 12.0, "CHEMBL_B": 4500.0},
    )
    assert len(kept) == 1 and kept[0]["molecule_chembl_id"] == "CHEMBL_B"

    # 11. Empirical 6-site MWC calibration (Leahey 2025 8.6x ratio) & heterozygous WT:GoF SARM1 octamer
    cal = calibrate_bexi_mwc_to_empirical(target_ic50_over_peak_ratio=8.6, target_peak_fold=2.8, n_sites=6)
    assert abs(cal["ic50_to_peak_dose_ratio"] - 8.6) < 0.4 and cal["peak_fold_activation"] > 2.4
    wt_hom = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=0.0)
    het_gof = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=0.5)
    hom_gof = hetero_octamer_tlock_inhibition(1.0, gof_allele_fraction=1.0)
    assert wt_hom["percent_inhibition"] > het_gof["percent_inhibition"] > hom_gof["percent_inhibition"] == 0.0

    # 12. Pulsed vs continuous PK/PD simulation verifies reduced vacuolation stress on 48h-on/120h-off schedule
    cont = simulate_pulsed_vs_continuous_pkpd([float(h) for h in range(0, 336, 12)], 336.0, 4.0, 5.0, 4.5)
    pulsed = simulate_pulsed_vs_continuous_pkpd([0.0, 12.0, 24.0, 36.0, 168.0, 180.0, 192.0, 204.0], 336.0, 4.0, 5.0, 4.5)
    assert pulsed["end_vacuolation_stress_index"] < cont["end_vacuolation_stress_index"]

    # 13. ParsedMMCIF.residue_groups() groups chain/residue atoms (including modified covalent Cys311 VI3 when requested)
    if s_7djt is not None:
        rg_std = s_7djt.residue_groups(chain_id="A", include_modified=False)
        rg_mod = s_7djt.residue_groups(chain_id="A", include_modified=True)
        assert ("A", 311, "VI3") not in rg_std and ("A", 311, "VI3") in rg_mod

    # 14. run_skill_cli_to_file(use_cache=True) serves valid cached JSON without spawning a child uv process
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as cf:
        cf.write('{"cached_ok": true, "n": 42}')
        cf_path = Path(cf.name)
    try:
        cached_res = run_skill_cli_to_file(ROOT / "nonexistent_script.py", ["noop"], cf_path, use_cache=True)
        assert cached_res == {"cached_ok": True, "n": 42}
    finally:
        cf_path.unlink(missing_ok=True)

    # 15. sweep_pulsed_pkpd_sensitivity() quantifies 81-point kill-gate pass rate (79.0% on q48h vs 0.0% continuous BID)
    sw_q48 = sweep_pulsed_pkpd_sensitivity([float(h) for h in range(0, 336, 48)], 336.0, 6.5, 4.5, 1.5)
    sw_bid = sweep_pulsed_pkpd_sensitivity([float(h) for h in range(0, 336, 12)], 336.0, 3.89, 4.5, 1.5)
    assert sw_q48["n_parameter_combinations"] == 81 and sw_q48["killgate_pass_rate"] > 0.75 and sw_q48["end_vac_median"] < 0.05
    assert sw_bid["killgate_pass_rate"] == 0.0 and sw_bid["end_vac_median"] > 0.40

    # 16. v0.4.0 O'Neill pure-FTD guard, Zhang 2026 spatial loader, Edinburgh & Pineda donor-aware snRNA loaders
    if _has_ds("DS001_ONEILL"):
        on_motor = load_oneill2025_subtypes(exclude_pure_ftd=True)
        on_pooled = load_oneill2025_subtypes(exclude_pure_ftd=False)
        assert on_motor["n_non_discordant_cases"] == 303 and on_motor["subtype_counts"]["ALS-TE"] == 41
        assert on_pooled["subtype_counts"]["ALS-TE"] == 66  # 41 motor ALS/ALS+FTD + 25 pure FTD
    if _has_ds("DS031_ZHANG"):
        zh = load_zhang2026_spatial(["IL1RL1", "C1QA", "C1QB", "C1QC"])
        assert zh["modality"] == "SPATIAL_VISIUM_PSEUDOBULK" and not zh["tdp43_niche_df"].empty
    if _has_ds("DS_EDIN_PB"):
        ed = load_edinburgh_pseudobulk("Endothelial", ["IL1RL1", "IL33"], region="donor_collapsed")
        assert ed["modality"] == "SNRNA_PSEUDOBULK_LOG2CPM" and len(ed["donor_df"]) >= 25
        ed_nc9 = load_edinburgh_pseudobulk("Excitatory neuron", ["ELK1"], region="donor_collapsed", exclude_c9=True)
        assert len(ed_nc9["donor_df"]) == 32 and "SD006/17" not in set(ed_nc9["donor_df"]["donor_id"]), "Donor-level C9 exclusion failed on SD006/17!"
    if _has_ds("DS003_PB"):
        pi = load_pineda2024_pseudobulk("BA4", "Excitatory", ["CHMP7", "CHMP2B", "FBXL5"])
        assert pi["modality"] == "SNRNA_PSEUDOBULK_LOG2CPM" and len(pi["donor_df"]) == 32

    # 17. v0.4.1 Directory SHA-256 tree verification passes on multi-file staged directories (including LF-checked-out DS_ELIG_BED) & rejects content edits
    for dsid_dir in ("DS_CRYPTIC", "DS029_SPILL", "DS_PDB", "DS_ELIG_BED"):
        if _has_ds(dsid_dir):
            assert resolve_dataset_path(dsid_dir, verify_hash=True).is_dir()
    if _has_ds("DS_ELIG_BED"):
        from scripts.phase1_batches.batch_runner_utils import _dir_matches_per_file_lock
        import shutil as _shutil
        elig_src = resolve_dataset_path("DS_ELIG_BED", verify_hash=False)
        exp_elig_sha = "79f79fd2e783104681064fc3a1350ccb2eb6e41da0435f165b0aec26a875f21a"
        with tempfile.TemporaryDirectory() as td_elig:
            lf_copy = Path(td_elig) / "elig_lf"
            _shutil.copytree(elig_src, lf_copy)
            for fp_e in lf_copy.rglob("*"):
                if fp_e.is_file():
                    fp_e.write_bytes(fp_e.read_bytes().replace(b"\r\n", b"\n"))
            assert _dir_matches_per_file_lock("DS_ELIG_BED", lf_copy, exp_elig_sha), "LF-normalized DS_ELIG_BED checkout failed per-file lock!"
            tampered = lf_copy / "package.json"
            tampered.write_bytes(tampered.read_bytes() + b" ")
            assert not _dir_matches_per_file_lock("DS_ELIG_BED", lf_copy, exp_elig_sha), "Tampered DS_ELIG_BED content was not rejected!"

    # 18. v0.4.1 parse_json_ignoring_banner() strips non-JSON license/notice headers from stdout payloads
    raw_banner = "[NOTICE] AlphaGenome research-only terms apply.\nWarning: cached schema\n  {\"avi_phred\": 5.67, \"ok\": [1, 2]}\n"
    parsed_b = parse_json_ignoring_banner(raw_banner)
    assert parsed_b == {"avi_phred": 5.67, "ok": [1, 2]}

    # 19. Physiological 150 mM Na+ mixed-PO/PS Tm & WT bystander (UG)8 sponge penalty prioritize ISS Window B over UG8
    tm_1m, _ = duplex_tm_moe("UAGGGCUUCUCUGGAUCA")
    tm_ph = duplex_tm_moe_physiological("UAGGGCUUCUCUGGAUCA")
    assert 48.0 <= tm_ph <= 72.0 and tm_ph < tm_1m - 10.0
    iss_hit = score_target_intervals("chr20", "A" * 15 + "UAGGGCUUCUCUGGAUCA" + "A" * 15, list(range(100, 148)), "+", (18,), mode="INCLUDE_CONSTITUTIVE_EXON", feature_bounds_1b=(70, 80))
    ug8_hit = score_target_intervals("chr20", "C" * 15 + "UGUGUGUGUGUGUGUGCCAA" + "C" * 15, list(range(10, 60)), "+", (20,), mode="INCLUDE_EXON_UPSTREAM_UG", feature_bounds_1b=(75, 95))
    assert iss_hit and ug8_hit and ug8_hit[0]["wt_bystander_sponge_flag"] is True
    assert iss_hit[0]["composite_score"] > ug8_hit[0]["composite_score"]

    # 20. 2D SARM1+STMN2 MWC threshold synergy sweep verifies 1.0x relative IC90 vs multi-fold absolute threshold sparing
    mwc_sw = sweep_sarm1_mwc_threshold_synergy()
    assert mwc_sw["intrinsic_relative_ic90_fold_shift"] == 1.0 and mwc_sw["n_active_threshold_combinations"] >= 10
    assert 2.0 <= float(mwc_sw["threshold_sparing_median_fold"]) <= 12.0

    # 21. Phase 3A pigeonhole 3-seed off-target scanner & antisense G:U wobble polarity verification
    from carbon_als.offtarget_scanner import (
        classify_spliced_hit_region,
        count_mismatch_and_wobble,
        detect_internal_1nt_bulge,
        min_dist_to_sorted_points,
        split_pigeonhole_3seeds,
    )
    seeds18 = split_pigeonhole_3seeds("ACGT" * 4 + "AC")
    assert [len(s) for _, s in seeds18] == [6, 6, 6]
    nm, ngu, nd = count_mismatch_and_wobble("CAG", "TGG")
    assert (nm, ngu, nd) == (2, 2, 0)
    nm2, ngu2, nd2 = count_mismatch_and_wobble("CAG", "CAA")
    assert (nm2, ngu2, nd2) == (1, 0, 1)
    assert min_dist_to_sorted_points(105, 122, [100, 200]) == 5
    assert min_dist_to_sorted_points(95, 110, [100, 200]) == 0

    # 22. Phase 3A v2 1-nt RNA/SSO bulge detector & spliced mRNA EEJ/UTR5/UTR3 steric classifier
    q_b = "AACCGGTT" * 2 + "AA"
    assert detect_internal_1nt_bulge(q_b, q_b[:9] + "G" + q_b[9:], 0) == ("RNA_BULGE_1NT", 19)
    assert detect_internal_1nt_bulge(q_b, q_b[:8] + q_b[9:], 0) == ("SSO_BULGE_1NT", 17)
    assert detect_internal_1nt_bulge(q_b, "G" + q_b, 0) is None
    assert classify_spliced_hit_region(90, 108, {"eej_offsets": [100], "cds_start": 30, "cds_end": 500}) == (0, "EEJ_LE50NT", True)
    assert classify_spliced_hit_region(12, 30, {"eej_offsets": [200], "cds_start": 25, "cds_end": 500}) == (170, "UTR5_OR_AUG_LE25NT", True)
    assert classify_spliced_hit_region(600, 618, {"eej_offsets": [200], "cds_start": 25, "cds_end": 500}) == (400, "UTR3_GT50EEJ", False)

    # 23. Phase 3A biosecurity >=15-nt case-insensitive oligomer sequence leak regex
    from phase3_gates import RAW_OLIGO_SEQ_RE
    assert RAW_OLIGO_SEQ_RE.search("chr8:79616819-79616836(+) ENST00000392086.8") is None
    assert RAW_OLIGO_SEQ_RE.search("raw oligo " + ("acgt" * 4 + "ac") + " leak") is not None

    # 24. Phase 3B zero-overlap, atomic single-entity, and Epistemic Asymmetry gate
    if str(ROOT / "scripts") not in sys.path:
        sys.path.insert(0, str(ROOT / "scripts"))
    from phase3b_gates import verify_phase3b_gates
    from verify_carbon_als import load_csv
    p3b_ok = verify_phase3b_gates(ROOT, load_csv("candidate_intake_ledger.csv"), load_csv("subnode_dissection.csv"), load_csv("analysis_runs.csv"), load_csv, mode=eff_mode)
    assert p3b_ok == [], f"Unexpected Phase 3B gate errors: {p3b_ok}"
    bad_bundle = [dict(r) for r in load_csv("phase3b_denovo_candidates.csv")]
    bad_bundle[0]["gene_or_drug"] = "DPP6;DPP10"
    errs_b = verify_phase3b_gates(ROOT, load_csv("candidate_intake_ledger.csv"), load_csv("subnode_dissection.csv"), load_csv("analysis_runs.csv"), load_csv, cand_override=bad_bundle, mode=eff_mode)
    assert any("non-atomic gene_or_drug" in e for e in errs_b)

    # Test 25: Phase 4 dynamic cross-phase portfolio & cis-interval gate
    from phase4_gates import verify_phase4_gates
    errs_p4 = verify_phase4_gates(ROOT, load_csv("candidate_decisions.csv"), {r["analysis_run_id"] for r in load_csv("analysis_runs.csv")}, load_csv, mode=eff_mode)
    assert not errs_p4, f"Unexpected Phase 4 gate errors: {errs_p4}"
    p4_rows = load_csv("phase4_unified_portfolio.csv")
    cis4_rows = load_csv("phase4_unified_cis_intervals.csv")
    exp_p4 = len(load_csv("candidate_decisions.csv")) + len(load_csv("phase3b_denovo_candidates.csv")) + len(load_csv("living_evidence_candidates.csv"))
    min_cis4 = len(load_csv("phase3_sso_offtarget_audit.csv")) + len(load_csv("phase3b_denovo_sso_intervals.csv"))
    cis4_ords = [int(r["unified_interval_order"]) for r in cis4_rows]
    assert len(p4_rows) == exp_p4, f"Expected {exp_p4} portfolio rows, got {len(p4_rows)}"
    assert len(cis4_rows) >= min_cis4 and cis4_ords == list(range(1, len(cis4_rows) + 1)), (
        f"Expected >={min_cis4} contiguous cis rows, got {len(cis4_rows)} (ords={cis4_ords[:5]}..{cis4_ords[-3:]})"
    )

    # Test 26: Coupled zero-dead-zone +PI(3)P->LRRK2/CASM turnover ODE, finite-d_lock hetero-octamer & CD38 cADPR bound
    casm_q48 = sweep_coupled_pikfyve_casm_sensitivity([float(h) for h in range(0, 336, 48)], 336.0, 6.5, 4.5, 1.5)
    casm_q72 = sweep_coupled_pikfyve_casm_sensitivity([0.0, 72.0, 144.0, 216.0, 288.0], 336.0, 8.0, 4.5, 1.5)
    assert casm_q48["n_parameter_combinations"] == 81 and casm_q48["killgate_pass_rate"] == 0.0 and casm_q48["end_casm_min"] > 0.05
    assert casm_q72["n_parameter_combinations"] == 81 and casm_q72["killgate_pass_rate"] == 0.0 and casm_q72["end_casm_min"] > 0.05
    casm_decay = simulate_coupled_pikfyve_casm_pkpd([0.0], 168.0, 8.0, 4.5, 1.5, ec50_casm=0.22, tau_casm_repair_h=24.0)
    assert casm_decay["end_casm_stress_index"] < 0.02 * casm_decay["peak_casm_stress_index"]  # continuous repair never freezes
    het_rev = hetero_octamer_tlock_inhibition(100.0, gof_allele_fraction=0.5, d_lock=6.5)
    assert 0.30 <= het_rev["treated_fractional_activity"] <= 0.40  # ~34.8% residual NADase ceiling in ARM-broken GoF heterozygote
    cd38_b = compute_cd38_cadpr_dilution_and_audit_bound(0.10, 0.90, 0.50)
    assert cd38_b["selective_sarm1_fluid_cadpr_drop_pct"] == 9.0 and abs(cd38_b["min_offtarget_cd38_inhibition_pct_if_cell_free_plasma"] - 44.44) < 0.02

    # Test 27: ExploreALS EALS-001..EALS-055 accession bijection & collision-safe fuzzy resolver
    from carbon_als.accessions import (
        AMBIGUOUS_SHORT_BIO_TOKENS,
        accession_to_legacy,
        legacy_to_accession,
        resolve_candidate_query,
        translate_legacy_tokens_in_prose,
    )
    rk_map = {int(r["unified_rank"]): r["accession_id"] for r in p4_rows}
    sub_slug = {r["gene_symbol"].lower(): (legacy_to_accession(r["parent_carbon_id"]), legacy_to_accession(r["subnode_id"])) for r in load_csv("subnode_dissection.csv")}
    assert legacy_to_accession("C006") == "EALS-006" and accession_to_legacy("EALS-006") == "C006"
    assert legacy_to_accession("S06") == "EALS-030" and accession_to_legacy("EALS-030") == "S06"
    assert legacy_to_accession("DN-13") == "EALS-046" and accession_to_legacy("EALS-046") == "DN-13"
    assert legacy_to_accession("L01") == "EALS-053" and accession_to_legacy("EALS-053") == "L01"
    assert legacy_to_accession("L02") == "EALS-054" and accession_to_legacy("EALS-054") == "L02"
    assert legacy_to_accession("L03") == "EALS-055" and accession_to_legacy("EALS-055") == "L03"
    assert legacy_to_accession("C015-N1") == "EALS-015.1" and accession_to_legacy("EALS-015.1") == "C015-N1"
    for q_in, exp_pair in (
        ("c006", ("EALS-006", None)), ("c6", ("EALS-006", None)), ("eals6", ("EALS-006", None)), ("006", ("EALS-006", None)),
        ("#3", ("EALS-006", None)), ("#4", ("EALS-030", None)), ("kcnq2", ("EALS-006", None)), ("dn013", ("EALS-046", None)), ("dn-13", ("EALS-046", None)),
        ("d013", ("EALS-046", None)), ("maob", ("EALS-046", None)), ("s06", ("EALS-030", None)), ("sarm1", ("EALS-030", None)),
        ("l01", ("EALS-053", None)), ("cgas", ("EALS-053", None)), ("#25", ("EALS-053", None)),
        ("l02", ("EALS-054", None)), ("nadsyn1", ("EALS-054", None)), ("#16", ("EALS-054", None)),
        ("l03", ("EALS-055", None)), ("cyfip2", ("EALS-055", None)), ("#17", ("EALS-055", None)),
        ("scfd1", ("EALS-015", "EALS-015.1")), ("c015-n2", ("EALS-015", "EALS-015.2")), ("eals-015.2", ("EALS-015", "EALS-015.2")),
    ):
        assert resolve_candidate_query(q_in, rk_map, sub_slug) == exp_pair, f"Failed query {q_in}: {resolve_candidate_query(q_in, rk_map, sub_slug)}"
    assert resolve_candidate_query("sod1", rk_map, sub_slug) == (None, None)  # never hijacks S01
    assert "c3" in AMBIGUOUS_SHORT_BIO_TOKENS and "c9" in AMBIGUOUS_SHORT_BIO_TOKENS
    assert translate_legacy_tokens_in_prose("Pair S06 with C006, L01, L02, L03, and C015-N1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)") == (
        "Pair EALS-030 with EALS-006, EALS-053, EALS-054, EALS-055, and EALS-015.1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)"
    )
    assert translate_legacy_tokens_in_prose("LINKED_TO_C005_TMS; DN-10..12; C017-N1..N4; 01_c019_als_glia.py") == (
        "LINKED_TO_EALS-005_TMS; EALS-043–EALS-045; EALS-017.1–EALS-017.4; 01_c019_als_glia.py"
    )

    # Test 28: Flagship VerifiedCheck blocks mismatched assert_equal / assert_close and bans raw un-asserted tuples
    if str(ROOT / "pipelines" / "flagship") not in sys.path:
        sys.path.insert(0, str(ROOT / "pipelines" / "flagship"))
    from _flagship_common import assert_close, assert_equal, print_audit_report
    ok_chk = assert_equal("unit_eq", "PASS_CLEAN_GE2MM", "PASS_CLEAN_GE2MM")
    assert ok_chk.status == "PASS"
    for bad_fn in (
        lambda: assert_equal("corrupt_eq", "WARN", "PASS_CLEAN_GE2MM"),
        lambda: assert_close("corrupt_num", 0.51, 0.14, rtol=1e-4),
        lambda: print_audit_report("TEST", "raw_tuple", [("unasserted", "A", "B", "PASS")], "note"),  # type: ignore[list-item]
    ):
        try:
            bad_fn()
            raise AssertionError("Expected flagship guard to fail on corrupted or un-asserted check!")
        except AssertionError as exc:
            assert "[FAIL]" in str(exc)

    # Test 29: Unconditional synthetic minus-strand 5'->3' extraction & on-target 0-mm GGGenome self-hit guard
    from carbon_als.splice_design import assert_on_target_0mm_hit, extract_interval_sense_dna, genomic_to_premRNA
    _plus_seq = "AACGTTGGCCAATTGACC"  # 18 bp asymmetric sequence
    _prem_m, _coords_m = genomic_to_premRNA(_plus_seq, "chr9", 1001, "-")
    _p2b_m = dict(zip(_coords_m, _prem_m, strict=True))
    _sense_m = extract_interval_sense_dna(_p2b_m, 1001, 1018, "-")
    assert _sense_m == "GGTCAATTGGCCAACGTT", f"Minus-strand 5'->3' sense extraction wrong: got {_sense_m}"
    _prem_p, _coords_p = genomic_to_premRNA(_plus_seq, "chr2", 2001, "+")
    _p2b_p = dict(zip(_coords_p, _prem_p, strict=True))
    assert extract_interval_sense_dna(_p2b_p, 2001, 2018, "+") == _plus_seq
    _gg_ok = {"ungapped_hits": [{"chrom": "chr9", "grch38_start": 1001, "grch38_end": 1018, "strand": "-", "total_mismatches": 0}]}
    assert assert_on_target_0mm_hit(_gg_ok, "chr9", 1001, 1018, "-", "chr9:1001-1018(-)") == 1
    _gg_bad = {"ungapped_hits": [{"chrom": "chr2", "grch38_start": 5000, "grch38_end": 5017, "strand": "+", "total_mismatches": 2}]}
    try:
        assert_on_target_0mm_hit(_gg_bad, "chr9", 1001, 1018, "-", "chr9:1001-1018(-)")
        raise AssertionError("Expected ON_TARGET_SELF_HIT_MISSING when 0 on-target 0mm hits exist!")
    except AssertionError as exc:
        assert "ON_TARGET_SELF_HIT_MISSING" in str(exc)

    # Test 30: Unconditional AlphaGenome polarity module (dinucleotides, window sizing, disruption-first precedence, 3-allele concordance, strict JSON)
    from carbon_als.alphagenome_polarity import (
        assert_splice_dinucleotide,
        classify_variant_polarity,
        select_window_length,
        strict_json_dumps,
        summarize_position_concordance,
    )
    # Plus-strand GT/AG & minus-strand GT (+strand CA) / AG (+strand TC) checks
    _ref_m = {100: "T", 101: "G", 102: "A", 103: "C", 104: "T"}  # on '-' strand: 103..102 = GT, 104..103 = AG, 101..100 = CA (NOT GT!)
    assert assert_splice_dinucleotide(_ref_m, 103, "-", "5SS_GT_B1", "valid_minus_gt") == "GT"
    assert assert_splice_dinucleotide(_ref_m, 104, "-", "3SS_AG_B1", "valid_minus_ag") == "AG"
    for bad_call in (
        lambda: assert_splice_dinucleotide(_ref_m, 101, "-", "5SS_GT_B1", "prune2_ac_bug"),
        lambda: assert_splice_dinucleotide({207: "C", 208: "G"}, 207, "+", "3SS_AG_B1", "celf5_cg_bug"),
    ):
        try:
            bad_call()
            raise AssertionError("Expected SPLICE_DINUCLEOTIDE_MISMATCH on non-donor/non-acceptor coordinates!")
        except ValueError as exc:
            assert "SPLICE_DINUCLEOTIDE_MISMATCH" in str(exc)
    # Dynamic window sizing upgrades DLGAP1 146-kb intron to 524,288 bp
    _wlen, _ws, _we = select_window_length(4005202, 4151179)
    assert _wlen == 524_288 and _ws < 4005202 and _we > 4151179
    # Out-of-window canonical junction NEVER silently defaults to WT_CANONICAL_SAFE_NEUTRAL
    _p_oow = classify_variant_polarity(None, 0.0, 0.0, [], canonical_in_window=False)
    assert _p_oow["polarity"] == "CANONICAL_JUNCTION_UNMEASURED_OUT_OF_WINDOW"
    # Disruption-first precedence: canonical 5'SS knockout (-95%) + cryptic gain MUST be DISRUPTS (never GAINS_CRYPTIC!)
    _p_posctrl = classify_variant_polarity(-95.0, 0.45, -0.92, [{"delta": 0.65, "ref": 0.01}])
    assert _p_posctrl["polarity"] == "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING" and _p_posctrl["with_secondary_cryptic_activation"] is True
    # Protected physiological microexon disruption blocks false ENHANCES_CANONICAL_SPLICING
    _p_micro = classify_variant_polarity(+250.0, 0.01, -0.01, [], protected_pcts={"microexon_9bp": -32.0})
    assert _p_micro["polarity"] == "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING" and _p_micro["protected_junction_disrupted"] is True
    # 3-allele concordance flags 1-of-3 de novo GT/AG creation as SINGLE_ALLELE_DE_NOVO_SITE_ARTIFACT
    _c_art = summarize_position_concordance([
        {"polarity_mn": "WT_CANONICAL_SAFE_NEUTRAL"},
        {"polarity_mn": "WT_CANONICAL_SAFE_NEUTRAL"},
        {"polarity_mn": "GAINS_CRYPTIC_SPLICE_SITE_OR_JUNCTION"},
    ])
    assert _c_art["concordance_class"] == "SINGLE_ALLELE_DE_NOVO_SITE_ARTIFACT" and _c_art["valid_for_wt_sso_safety"] is False
    _c_ok = summarize_position_concordance([{"polarity_mn": "ENHANCES_CANONICAL_SPLICING"}] * 3)
    assert _c_ok["concordance_class"] == "CONCORDANT_3OF3_ENHANCES_WT" and _c_ok["valid_for_wt_sso_safety"] is True
    # Strict RFC-8259 JSON converts NaN->null and blocks >=15-nt raw sequences
    _j_clean = strict_json_dumps({"x": float("nan"), "y": 1.5})
    assert "null" in _j_clean and "NaN" not in _j_clean
    try:
        strict_json_dumps({"leak": "ACGTACGTACGTACGT"})
        raise AssertionError("Expected strict_json_dumps to block 16-nt raw sequence!")
    except AssertionError as exc:
        assert "BIOSECURITY_GUARD_TRIGGERED" in str(exc)

    # Test 31: Unconditional Pack C statistical guards (VIF blocking, missing-sex->NaN, 1-UMI cliff + specificity, BH-FDR p<=q, FDR-gated classify, Zhu SMR)
    import numpy as _np
    import pandas as _pd
    from carbon_als.loaders import expansion_loaders as _el
    _meta_sex = _pd.DataFrame({"sex": ["M", "Female", "Unknown", "", None, "Missing"]})
    _s_enc = _el._encode_covariate_matrix(_meta_sex)["sex_male"]
    assert _s_enc[0] == 1.0 and _s_enc[1] == 0.0 and bool(_np.all(_np.isnan(_s_enc[2:]))), f"Missing sex coerced incorrectly: {_s_enc}"
    # Collinear covariate (r=-0.995 -> VIF>50) MUST be dropped with NaN adjusted p (no Welch fallback!)
    _case_syn = _np.array([1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0], dtype=float)
    _col_cov = -_case_syn + _np.linspace(0.0, 0.05, 12)
    _ols_col = _el._covariate_adjusted_ols(_np.linspace(1.0, 4.0, 12), _case_syn, {"gc_z": _col_cov}, max_case_vif=5.0)
    assert len(_ols_col["collinear_covariates_dropped"]) == 1 and _np.isnan(_ols_col["covariate_adjusted_nominal_p"])
    # Small-N 1-UMI Poisson cliff caught (positive) AND clean separation passes (negative specificity!)
    _lev_1umi = _el.compute_small_n_dropout_leverage_flag(
        _np.array([4.9, 0.0, 0.0, 0.0]), _np.array([5.5, 5.6, 5.3, 4.7]), 0.0004, 0.043, 0.0545,
        raw_case_counts=_np.array([1, 0, 0, 0]), raw_ctrl_counts=_np.array([1, 4, 1, 1]),
    )
    assert _lev_1umi["sparse_1umi_cliff_flag"] is True and _lev_1umi["small_n_dropout_leverage_flag"] is True
    _lev_clean = _el.compute_small_n_dropout_leverage_flag(
        _np.array([8.1, 8.3, 7.9, 8.2]), _np.array([4.1, 4.0, 4.2, 3.9]), 0.0002, 0.0003, 0.0286,
        raw_case_counts=_np.array([120, 140, 110, 130]), raw_ctrl_counts=_np.array([15, 14, 16, 13]),
    )
    assert _lev_clean["small_n_dropout_leverage_flag"] is False
    # Exact BH-FDR provenance guard (no rounding q<p, rejects out-of-range p)
    _bh = _el.bh_fdr_with_provenance_guard({"a": 1e-12, "b": 0.04, "c": 0.995105044}, context="unit_bh")
    assert all(_bh[k]["fdr_bh"] >= _bh[k]["p_value"] for k in _bh) and _bh["a"]["fdr_bh"] > 0.0
    try:
        _el.bh_fdr_with_provenance_guard({"bad": 1.2}, context="unit_bh_bad")
        raise AssertionError("Expected ValueError on p > 1.0")
    except ValueError:
        pass
    # classify_pack_c_evidence MUST gate CORROBORATED_INDEPENDENT on FDR < 0.05
    _cl_nom = _el.classify_pack_c_evidence("takeuchi2025_lsc", True, True, 0.02, fdr=0.25)
    assert _cl_nom["stress_status"] == "NOMINAL_CONCORDANT_UNCORRECTED"
    _cl_fdr = _el.classify_pack_c_evidence("takeuchi2025_lsc", True, True, 0.001, fdr=0.01)
    assert _cl_fdr["stress_status"] == "CORROBORATED_INDEPENDENT"
    # Exact Zhu et al. (2016) T_SMR check
    _smr = _el.compute_smr_stats(gwas_beta=0.08, gwas_se=0.02, qtl_beta=0.30, qtl_se=0.05)  # z_g=4, z_q=6 -> T=(16*36)/(16+36)=11.0769
    assert abs(_smr["t_smr"] - (16.0 * 36.0 / 52.0)) < 1e-3

    # Test 32: Hardened Pack C staged-data integration checks (Keuss 4v5 + TDP43.20 drop, Takeuchi MNs 1-UMI cliff + Somatomotor leverage, Miedema non-p-peeking dedup, fail-fast lineage guard)
    pack_c_manifest = ROOT / "data" / "expansion_2026_11" / "EXPANSION_MANIFEST_2026_11.csv"
    if pack_c_manifest.is_file():
        keu_s = _el.load_keuss2025_soma_neurite("Soma", "TDP43-knockdown", "nontargeting-sgRNA", genes=["SYP", "STMN2", "UNC13A"])
        assert keu_s["n_case"] == 4 and keu_s["n_ctrl"] == 5, f"Expected 4v5 matched Soma after dropping TDP43.20, got {keu_s['n_case']}v{keu_s['n_ctrl']}"
        assert "TDP43.20" in keu_s["dropped_low_depth_libs"] and keu_s["dropped_low_depth_libs"]["TDP43.20"] < 1000
        assert keu_s["normalization_used"].startswith("deseq2_mor") and abs(keu_s["stats"]["SYP"]["diff"]) < 0.25
        keu_n = _el.load_keuss2025_soma_neurite("Neurite", "TDP43-knockdown", "nontargeting-sgRNA", genes=["SYP", "UNC13A"])
        assert keu_n["n_case"] == 5 and keu_n["n_ctrl"] == 5 and keu_n["stats"]["UNC13A"]["diff"] < -0.5
        tak_sm = _el.load_expansion_pseudobulk("takeuchi2025_lsc", "Somatomotor_Neuron", genes=["KCNQ2", "UNC13A"], min_cells=5)
        assert tak_sm["stats"]["KCNQ2"]["small_n_dropout_leverage_flag"] is True
        assert tak_sm["stats"]["UNC13A"]["small_n_dropout_leverage_flag"] is True
        tak_mn = _el.load_expansion_pseudobulk("takeuchi2025_lsc", "MNs", genes=["NPTX2", "STMN2"], min_cells=5)
        assert tak_mn["stats"]["NPTX2"]["sparse_1umi_cliff_flag"] is True and tak_mn["stats"]["NPTX2"]["small_n_dropout_leverage_flag"] is True
        mied_r = _el.load_miedema2025_ftld_tdp_c(genes=["STMN2"])
        assert mied_r["dedup_method"] == "max_completeness_stable_no_p_peeking"
        try:
            _el.compute_lineage_ambient_flags("zelic2025_cervical_sc", ("Astrocyte", "INVALID_STRATUM_XYZ"), genes=["STMN2"])
            raise AssertionError("Expected fail-fast ValueError on invalid lineage stratum!")
        except ValueError:
            pass

    # Test 33: PEP 562 lazy carbon_als.__init__ + check_work_outputs.py positive & negative unit tests
    import json as _json
    import os as _os
    import subprocess as _sp
    import tempfile as _tf
    from pathlib import Path as _P
    _lazy_proc = _sp.run(
        [sys.executable, "-c", "import sys; sys.path.insert(0, 'src'); from carbon_als.alphagenome_polarity import strict_json_dumps; assert 'carbon_als.loaders' not in sys.modules and 'statsmodels' not in sys.modules"],
        cwd=str(ROOT), capture_output=True, text=True, check=False,
    )
    assert _lazy_proc.returncode == 0, f"PEP 562 lazy import leaked loaders/statsmodels: {_lazy_proc.stderr}"

    sys.path.insert(0, str(ROOT / "scripts"))
    import check_work_outputs as _cwo  # noqa: E402

    with _tf.TemporaryDirectory() as _td:
        _tr = _P(_td)
        (_tr / "src" / "carbon_als").mkdir(parents=True)
        (_tr / "work" / "phase5_pack_c_expansion" / "scripts").mkdir(parents=True)
        (_tr / "work" / "phase5_pack_c_expansion" / "outputs").mkdir(parents=True)
        (_tr / "work" / "phase5_pack_c_expansion" / "cache").mkdir(parents=True)
        _dep_py = _tr / "src" / "carbon_als" / "dummy_mod.py"
        _dep_py.write_text("X = 1\n", encoding="utf-8")
        _scr_py = _tr / "work" / "phase5_pack_c_expansion" / "scripts" / "99_demo.py"
        _scr_py.write_text(
            "from carbon_als.dummy_mod import X\nOUT_FP = 'v15_followup_demo.json'\n",
            encoding="utf-8",
        )
        _out_fp = _tr / "work" / "phase5_pack_c_expansion" / "outputs" / "v15_followup_demo.json"
        _out_fp.write_text(_json.dumps({
            "summary_table": [{"role": "CANON_5SS_POSCTRL", "polarity_mn": "DISRUPTS_EXISTING_OR_CANONICAL_SPLICING", "mn_canon_pct": -95.0}],
            "intervals": [{"interval_id": "chr1:1-20(+)", "on_target_0mm_self_hits": 1, "premRNA_0mm": 0, "offtarget_safety_status": "PASS_CLEAN_GE2MM"}],
        }), encoding="utf-8")
        _os.utime(_dep_py, (1000, 1000))
        _os.utime(_scr_py, (1000, 1000))
        _os.utime(_out_fp, (2000, 2000))
        _ok_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=True)
        assert _ok_rep["passed"] and _ok_rep["n_outputs_checked"] == 1 and not _ok_rep["stale"], f"Clean synthetic check failed: {_ok_rep}"
        # Negative 1: Stale dependency under --strict-mtime
        _os.utime(_dep_py, (3000, 3000))
        _st_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=True)
        assert not _st_rep["passed"] and any("STALE_OUTPUT" in e for e in _st_rep["errors"]), f"Failed to catch stale dep: {_st_rep}"
        _os.utime(_dep_py, (1000, 1000))
        # Negative 2: Non-RFC8259 NaN
        _out_fp.write_text('{"x": NaN}', encoding="utf-8")
        _nan_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=False)
        assert not _nan_rep["passed"] and any("INVALID_RFC8259_JSON" in e for e in _nan_rep["errors"])
        # Negative 3: Biosecurity sequence leak
        _out_fp.write_text('{"leak": "ACGTACGTACGTACGT"}', encoding="utf-8")
        _bio_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=False)
        assert not _bio_rep["passed"] and any("BIOSECURITY_HIT" in e for e in _bio_rep["errors"])
        # Negative 4: Misclassified POSCTRL & self0=0 & masked 0mm off-target
        _out_fp.write_text(_json.dumps({
            "summary_table": [{"role": "CANON_5SS_POSCTRL", "polarity_mn": "GAINS_CRYPTIC_SPLICE_SITE_OR_JUNCTION", "mn_canon_pct": None}],
            "intervals": [{"interval_id": "chr1:1-20(-)", "on_target_0mm_self_hits": 0, "premRNA_0mm": 1, "offtarget_safety_status": "CAUTION"}],
        }), encoding="utf-8")
        _bad_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=False)
        assert not _bad_rep["passed"] and len(_bad_rep["errors"]) >= 4, f"Expected 4 contract errors, got: {_bad_rep}"
        # Negative 5: Swallowed {"error": "..."} payload & rounded BH-FDR (q < p) inversion
        _out_fp.write_text(_json.dumps({
            "stratum_a": {"error": "Stratum MotorNeurons not found"},
            "stats": {"GENE1": {"covariate_adjusted_nominal_p": 0.051, "q_bh_ws3": 0.049}},
        }), encoding="utf-8")
        _rec_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=False)
        assert not _rec_rep["passed"] and any("SWALLOWED_ERROR_KEY" in e for e in _rec_rep["errors"]) and any("BH_FDR_LESS_THAN_P" in e for e in _rec_rep["errors"]), f"Failed recursive error/BH check: {_rec_rep}"
        # Positive + Negative test of carbon_als.io_guards (require_hit + write_work_json)
        from carbon_als.io_guards import require_hit as _req_hit, write_work_json as _wwj
        assert _req_hit({"ok": 1}, "nonempty")["ok"] == 1
        for _empty in (None, {}, [], ""):
            try:
                _req_hit(_empty, "empty_case")
                raise AssertionError(f"Expected LookupError for {_empty!r}")
            except LookupError:
                pass
        _wwj(_out_fp, {"val": float("nan"), "ok": 42}, script="99_demo.py", controls_passed=True, controls_summary={"pos": "STMN2_down"})
        _loaded = _json.loads(_out_fp.read_text(encoding="utf-8"))
        assert _loaded["_meta"]["script"] == "99_demo.py" and _loaded["_meta"]["strict_rfc8259"] is True and _loaded["_meta"]["controls_summary"]["pos"] == "STMN2_down" and _loaded["val"] is None
        try:
            _wwj(_out_fp, {"ok": 1}, script="99_demo.py")  # type: ignore[call-arg]
            raise AssertionError("Expected TypeError when controls_passed is omitted!")
        except TypeError:
            pass
        _wwj(_out_fp, {"ok": 1}, script="99_demo.py", controls_passed=False)
        _ctrl_rep = _cwo.audit_work_outputs(_tr, scope="active", strict_mtime=False)
        assert not _ctrl_rep["passed"] and any("CONTROLS_FAILED" in e for e in _ctrl_rep["errors"]), f"Failed to catch controls_passed=False: {_ctrl_rep}"
        try:
            _wwj(_out_fp, {"leak": "ACGTACGTACGTACGT"}, script="99_demo.py", controls_passed=True)
            raise AssertionError("Expected biosecurity block in write_work_json!")
        except AssertionError as _exc:
            assert "BIOSECURITY_GUARD_TRIGGERED" in str(_exc)

    # Test 34: Permanent v2.0+ compile-time gates in phase4_gates.py (raw prose tokens, Tier 4/3 drift, \x08 escape, 0-row selHidden, HURDLE_TOK coverage, run chronology & manifest-spec parity)
    import phase4_gates as _p4g  # noqa: E402
    _good_html = (
        'const DATA_PORT = [{"id":"EALS-026","tier":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED"}];\n'
        'const DATA_SUM = {"EALS-026":{"verdict":"Parked on Tier 4 Watchlist.","edge_kind":"TIER4_PARKED_WATCHLIST"}};\n'
        'const DATA_MONOGRAPHS = {"EALS-001":{"ev_matrix":{"tracks":[{"tag":"MODEL_PRIOR","lbl":"clean"}]}}};\n'
        'const DATA_CONTRASTS = [{"finding":"Clean modeled estimate"}];\n'
        'const DATA_SUB = [{"id":"EALS-018.4","vbody":"not detected","drug":"clean","gnomad":"clean","vlbl":"Excluded"}];\n'
        'const DATA_UPDATES = [{"id":"UPD-TEST","post":"Tier 4 Parked Watchlist"}];\n'
        'const HURDLE_TOK = {TE:\'TE\', EC80:\'EC80\', DRG:\'DRG\', IPSC:\'iPSC\', PLI1:\'pLI=1.0\'};\n'
        'const selHidden = !rows.some(r=>r.id===selectedId);\n'
    )
    assert _p4g.check_rendered_prose_and_tier4_integrity(_good_html, "syn_ok") == []
    assert _p4g.check_hurdle_token_coverage(_good_html, [{"accession_id": "EALS-001", "unsolved_hurdles_structured": "IPSC_EC80_DRG_TE_CHECK;PLI1_CHECK"}], "syn_ok") == []
    # Negative prose/Tier4/control-char/selHidden checks
    _bad_html = (
        'const DATA_PORT = [{"id":"EALS-026","tier":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE","dec":"KEEP_EXPLORATORY_UNPROVEN","epi":"UNPROVEN_UNTESTED"}];\n'
        'const DATA_SUM = {"EALS-026":{"verdict":"Retained on Tier 3 watchlist (OG000, TRL 3).","edge_kind":"HIGH_HURDLE_WATCHLIST"}};\n'
        'const DATA_MONOGRAPHS = {"EALS-001":{"note":"[MODEL_PRIOR, murine]"}};\n'
        'const DATA_UPDATES = [{"id":"UPD-BAD","post":"TIER_4_PARKED_INSUFFICIENT_EVIDENCE KEEP_EXPLORATORY_UNPROVEN"}];\n'
        'const HURDLE_TOK = {IPSC:\'iPSC\'};\n'
        'const selHidden = rows.length > 0 && !rows.some(r=>r.id===selectedId);\n'
        'bad_backspace=\x08\n'
    )
    _bad_p_errs = _p4g.check_rendered_prose_and_tier4_integrity(_bad_html, "syn_bad")
    assert any("ASCII backspace" in e for e in _bad_p_errs)
    assert any("0-row inspector" in e for e in _bad_p_errs)
    assert any("DATA_SUM[EALS-026]" in e and "OG000" in e for e in _bad_p_errs)
    assert any("DATA_MONOGRAPHS[EALS-001]" in e and "MODEL_PRIOR" in e for e in _bad_p_errs)
    assert any("DATA_UPDATES[0]" in e and "TIER_4_PARKED_INSUFFICIENT_EVIDENCE" in e for e in _bad_p_errs)
    assert any("stale 'Tier 3'" in e for e in _bad_p_errs)
    assert any("edge_kind='HIGH_HURDLE_WATCHLIST'" in e for e in _bad_p_errs)
    # Negative HURDLE_TOK unmapped acronym check
    _bad_h_errs = _p4g.check_hurdle_token_coverage(_bad_html, [{"accession_id": "EALS-006", "unsolved_hurdles_structured": "EC80_DRG_MUNE_LC3YLATION_TE_TEST"}], "syn_bad")
    for _tok in ("EC80", "DRG", "MUNE", "LC3YLATION", "TE"):
        assert any(f"'{_tok}'" in e for e in _bad_h_errs), f"Failed to catch unmapped hurdle token {_tok}: {_bad_h_errs}"
    # Real repo chronology & manifest parity pass + synthetic failure check
    assert _p4g.check_manifest_and_run_chronology(ROOT, load_csv) == []
    def _bad_csv_loader(name: str):
        if name == "analysis_runs.csv":
            return [
                {"analysis_run_id": "RUN-P3A-003", "run_timestamp_utc": "2026-11-28T09:00:00Z"},
                {"analysis_run_id": "RUN-P4-001", "run_timestamp_utc": "2026-11-27T18:00:00Z"},
            ]
        return [{"dataset_id": "DS_UNREGISTERED_FAKE_999"}]
    _bad_c_errs = _p4g.check_manifest_and_run_chronology(ROOT, _bad_csv_loader)
    assert any("chronology inversion" in e for e in _bad_c_errs) and any("DS_UNREGISTERED_FAKE_999" in e for e in _bad_c_errs)

    # Test 35: Rule 10 mechanical code gates (verify_pmcid_metadata, build_adversarial_ledger, positional usecols AST lint, hardcoded True control lint, replacement biophysics parity, Wave 2+ mandatory adversarial ledger, and AG measured denominator check)
    from carbon_als.io_guards import (  # noqa: E402
        build_adversarial_ledger as _bal,
        verify_pmcid_metadata as _vpmc,
        write_work_json as _wwj35,
    )
    with tempfile.TemporaryDirectory() as _td35:
        _tr35 = Path(_td35)
        _p6_sc = _tr35 / "work" / "phase6_post_v20" / "scripts"
        _p6_out = _tr35 / "work" / "phase6_post_v20" / "outputs"
        _p6_sc.mkdir(parents=True)
        _p6_out.mkdir(parents=True)

        # 35a. verify_pmcid_metadata (mocked NCBI esummary + cache persistence + fail on missing authors)
        _fetch_calls = {"n": 0}
        def _mock_ncbi(url: str, timeout: int):
            _fetch_calls["n"] += 1
            if "id=13710691" in url:
                return {"result": {"13710691": {
                    "authors": [{"name": "Citrano KJ"}, {"name": "Petrucelli L"}],
                    "title": "Anti-HDGFL2 cryptic protein antibodies...",
                    "pubdate": "2026 Oct 20",
                    "fulljournalname": "Cell reports. Medicine",
                    "articleids": [{"idtype": "pmid", "value": "42854693"}, {"idtype": "doi", "value": "10.1016/j.xcrm.2026.103105"}],
                }}}
            return {"result": {"99999999": {"authors": [], "title": ""}}}

        _cc_fp = _tr35 / "ncbi_cache.json"
        _m1 = _vpmc("PMC13710691", cache_path=_cc_fp, _fetch_json=_mock_ncbi)
        assert _m1["first_author"] == "Citrano KJ" and _m1["senior_author"] == "Petrucelli L" and _m1["pmid"] == "42854693" and _fetch_calls["n"] == 1
        _m2 = _vpmc("PMC13710691", cache_path=_cc_fp, _fetch_json=_mock_ncbi)
        assert _m2 == _m1 and _fetch_calls["n"] == 1, "Expected verify_pmcid_metadata cache hit"
        try:
            _vpmc("PMC99999999", cache_path=_cc_fp, _fetch_json=_mock_ncbi)
            raise AssertionError("Expected LookupError on empty NCBI authors")
        except LookupError:
            pass

        # 35b. build_adversarial_ledger + write_work_json positive/negative
        try:
            _bal()
            raise AssertionError("Expected ValueError on empty adversarial ledger")
        except ValueError:
            pass
        _good_led = _bal(adjusted_nulls=["MND adj p=0.114"], unmeasured_denominators=["ELK1 #25/#26 gapmer"])
        _wwj35(_p6_out / "cp4_good.json", {"ok": True}, script="04_good.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        assert _json.loads((_p6_out / "cp4_good.json").read_text(encoding="utf-8"))["_meta"]["has_adversarial_ledger"] is True

        # 35c. check_work_outputs catches positional usecols, hardcoded True controls, missing replacement biophysics, missing Wave 2+ adversarial ledger, and AG denominator overclaim
        (_p6_sc / "04_bad.py").write_text(
            "import pandas as pd\ndf = pd.read_csv('x.tsv', usecols=[1, 2])\ncontrols = {'hardcoded_gate': True}\n",
            encoding="utf-8",
        )
        _wwj35(
            _p6_out / "cp4_bad.json",
            {
                "q8_surgical_replacement_candidates": [{"interval_id": "chr1:100-119(+)", "offtarget_status_v059": "PASS_CLEAN_GE2MM"}],
                "q8_tab3_active_25_parity": [{"alphagenome_wt_safety": {"ag_wt_safety_status": "GAPMER_MODALITY_NOT_SPLICE_APPLICABLE_UNMEASURED"}}],
            },
            script="04_bad.py",
            controls_passed=True,
            controls_summary={"tab3_alphagenome_measured_splicing_parity_count": 1},
        )
        _r35_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r35_bad["passed"]
        for _tag in ("POSITIONAL_USECOLS_INT", "HARDCODED_TRUE_CONTROL", "INTERVAL_MISSING_BIOPHYSICS", "UNMEASURED_PARITY_OVERCLAIM", "MISSING_ADVERSARIAL_LEDGER"):
            assert any(_tag in e for e in _r35_bad["errors"]), f"Missing expected Rule 10 gate {_tag} in {_r35_bad['errors']}"

        # 35d. Clean Wave 2 script + output passes cleanly
        (_p6_sc / "04_bad.py").write_text(
            "import pandas as pd\ndf = pd.read_csv('x.tsv', usecols=['Chr', 'Start'])\nok = len(df) > 0\ncontrols = {'computed_gate': ok}\n",
            encoding="utf-8",
        )
        (_p6_out / "cp4_bad.json").unlink()
        _r35_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r35_ok["passed"] and _r35_ok["contracts_checked"]["phase6_scripts_linted"] == 1 and _r35_ok["contracts_checked"]["adversarial_ledgers"] == 1, f"Clean Rule 10 check failed: {_r35_ok}"

        # 36. Wave 3+ (cp5_+) hybrid structural guards: fetch_study_design_context (cache + fail-soft),
        #     study_design_context + calibration_gate + status_digest enforcement, and --print-digest CLI
        from carbon_als.io_guards import (
            fetch_study_design_context as _fsdc,
            build_study_design_context as _bsdc,
            build_calibration_gate as _bcg,
        )
        import gzip as _gz36

        _f36 = {"n": 0}
        def _mock_bytes(url: str, timeout: int) -> bytes:
            _f36["n"] += 1
            if "efetch.fcgi" in url:
                return b"<article><abstract>Test ALS GWAS abstract.</abstract><sec><title>Cohort Methods</title></sec><table-wrap><caption>Table 1. Cohort demographics</caption></table-wrap></article>"
            if "GSE999999" in url:
                return _gz36.compress(b"!Series_title = Mock Series\n!Series_summary = Summary text\n!Series_overall_design = 50 ALS vs 50 CTL\n^SAMPLE = GSM1\n")
            raise OSError("offline")

        _sdc_cache = _tr35 / "sdc_cache.json"
        _s1 = _fsdc(pmcid="PMC1234567", geo_id="GSE999999", cache_path=_sdc_cache, _fetch_bytes=_mock_bytes)
        assert _s1["source_coverage"] == "PMC_XML_FULL_TEXT+GEO_SOFT_HEADER" and _f36["n"] == 2
        _s2 = _fsdc(pmcid="PMC1234567", geo_id="GSE999999", cache_path=_sdc_cache, _fetch_bytes=_mock_bytes)
        assert _s2 == _s1 and _f36["n"] == 2, "Expected fetch_study_design_context cache hit"
        _s_off = _fsdc(pmcid="PMC7654321", geo_id="GSE888888", _fetch_bytes=lambda u, t: (_ for _ in ()).throw(OSError("paywall")))
        assert _s_off["source_coverage"] == "UNAVAILABLE_MANUAL_VERIFICATION_REQUIRED"

        _wwj35(_p6_out / "cp5_bad.json", {"ok": True}, script="05_bad.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r36_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r36_bad["passed"]
        for _tag in ("MISSING_STUDY_DESIGN_CONTEXT", "MISSING_CALIBRATION_GATE", "MISSING_STATUS_DIGEST"):
            assert any(_tag in e for e in _r36_bad["errors"]), f"Missing Wave 3+ guard {_tag} in {_r36_bad['errors']}"

        (_p6_out / "cp5_bad.json").unlink()
        _wwj35(
            _p6_out / "cp5_good.json",
            {
                "study_design_context": _bsdc(
                    source_coverage=_s1["source_coverage"],
                    cohort_arm_reconciliation={"eur_n": 138086},
                    preanalytical_and_demographic_asymmetries=["EUR-only primary LD"],
                    published_benchmark_target="UNC13A PP.H4 > 0.80",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"known_h4": 0.99},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"unc13a_pph4": 0.96},
                ),
                "sanity_checks": {"strand_check": "PASS"},
                "status_digest": {"n_loci": 15, "n_h4_ge_08": 7, "shift_null_fpr": 0.002},
            },
            script="05_good.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r36_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r36_ok["passed"] and _r36_ok["contracts_checked"]["wave3_hybrids"] == 1, f"Wave 3+ clean check failed: {_r36_ok}"
        assert _cwo.main(["--root", str(_tr35), "--scope", "active", "--print-digest", "cp5"]) == 0

        # 37. Wave 4+ (06* / cp6_+) lightweight structural gates: positional .iloc[:, col] + silent except: pass AST lint,
        #     expanded rounded-to-0.0 LRT/Wald p-value underflow, numeric sentinel (99.0) leak, citations_verified IDs, & jargon-free status_digest
        (_p6_sc / "06_bad.py").write_text(
            "import pandas as pd\ndef f(df):\n    x = df.iloc[:, 1:4]\n    try:\n        return x\n    except Exception:\n        pass\n",
            encoding="utf-8",
        )
        _wwj35(
            _p6_out / "cp6_bad.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML_FULL_TEXT",
                    cohort_arm_reconciliation={"n": 20},
                    preanalytical_and_demographic_asymmetries=["bank confound"],
                    published_benchmark_target="HOX lumbar p<1e-4",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"fpr": 0.05},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"hox": 1e-7},
                ),
                "sanity_checks": {"loo": {"lrt_p": 0.0}, "apms": {"pd_log2_ratio": 99.0}},
                "status_digest": {"n_donors": 20, "note": "Rule 8 check passed", "hits": 1},
                "citations_verified": {"paper1": {"title": "Missing primary ID"}},
            },
            script="06_bad.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r37_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r37_bad["passed"]
        for _tag in (
            "POSITIONAL_ILOC_COL_INDEX",
            "SILENT_EXCEPT_PASS",
            "ROUNDED_P_ZERO_UNDERFLOW",
            "NUMERIC_SENTINEL_LEAK",
            "MISSING_VERIFIED_CITATIONS",
            "DIGEST_WORKFLOW_JARGON",
        ):
            assert any(_tag in e for e in _r37_bad["errors"]), f"Missing Wave 4+ gate {_tag} in {_r37_bad['errors']}"

        (_p6_sc / "06_bad.py").write_text(
            "def f(df):\n    row0 = df.iloc[0]\n    return df[['A', 'B']]\n",
            encoding="utf-8",
        )
        _wwj35(
            _p6_out / "cp6_bad.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML_FULL_TEXT",
                    cohort_arm_reconciliation={"n": 20},
                    preanalytical_and_demographic_asymmetries=["bank confound"],
                    published_benchmark_target="HOX lumbar p<1e-4",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"fpr": 0.05},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"hox": 1e-7},
                ),
                "sanity_checks": {"loo": {"lrt_p": 1.2e-7}, "apms": {"pd_log2_ratio": None, "igg_undetected": True}},
                "status_digest": {"n_donors": 20, "note": "Clean scientific summary", "hits": 1},
                "citations_verified": {"paper1": {"title": "Verified study", "pmid": "41171761"}},
            },
            script="06_bad.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r37_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r37_ok["passed"] and _r37_ok["contracts_checked"]["wave4_guards"] == 1, f"Wave 4+ clean check failed: {_r37_ok}"

        # 38. Hardened v0.6.0 carbon_als.offtarget_scanner: locus-dedup sub18, RNase H1 gapmer all-distance WARN, & header-resolved Kozareva CLIP
        from carbon_als.offtarget_scanner import (
            classify_oligo_offtarget_status as _cls_ot,
            deduplicate_sub18_0mm_hits as _dedup_s18,
            load_kozareva_clip_index as _load_clip,
            score_kozareva_clip as _score_clip,
        )
        # 38a. Sliding +/-1 nt sub18 deduplication collapses same-locus duplicates while preserving distinct loci
        _s18_raw = [
            {"gene_symbol": "KIF1A", "biotype": "protein_coding", "total_mismatches": 0, "hit_coord": "chr2:240750100-240750117(-)", "dist_to_splice_boundary_bp": 999, "sub18_interval": "chr20:63442599-63442616(-)"},
            {"gene_symbol": "KIF1A", "biotype": "protein_coding", "total_mismatches": 0, "hit_coord": "chr2:240750101-240750118(-)", "dist_to_splice_boundary_bp": 998, "sub18_interval": "chr20:63442598-63442615(-)"},
            {"gene_symbol": "LINC01173", "biotype": "lncRNA", "total_mismatches": 0, "hit_coord": "chr1:1000-1017(+)", "dist_to_splice_boundary_bp": 457, "sub18_interval": "chr20:63442599-63442616(-)"},
        ]
        _s18_ded = _dedup_s18(_s18_raw, merge_bp=25)
        assert len(_s18_ded) == 2 and _s18_ded[0]["gene_symbol"] == "KIF1A" and _s18_ded[0]["n_overlapping_sub18_windows"] == 2 and _s18_ded[0]["dist_bp"] == 998
        # 38b. Hard-fail protein-coding sub18 (extended vs 4-enum), lncRNA-only CAUTION, and RNase H1 gapmer all-distance 2-mm WARN
        _c_pc = _cls_ot(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=_s18_ded)
        assert _c_pc["offtarget_safety_status"] == "FAIL_SUB18_0MM_PC_CORE" and _c_pc["unrestricted_sub18_0mm_pc_count"] == 1
        _c_pc4 = _cls_ot(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=_s18_ded, collapse_sub18_to_4enum=True)
        assert _c_pc4["offtarget_safety_status"] == "FAIL_EXACT_0MM_OFFTARGET"
        _c_lnc = _cls_ot(spliced_hits={}, premRNA_hits={}, unrestricted_sub18_0mm=[_s18_ded[1]])
        assert _c_lnc["offtarget_safety_status"] == "CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED"
        _pm_gap = {"CTNNB1": {"gene_symbol": "CTNNB1", "biotype": "protein_coding", "total_mismatches": 2, "destabilizing_mismatches": 2, "dist_to_splice_boundary_bp": 158, "steric_active_region": False}}
        _cns_g = {"CTNNB1": {"max_cns_ctrl_log2cpm": 5.5}}
        _cst_g = {"CTNNB1": {"pLI": 1.0, "loeuf": 0.139}}
        assert _cls_ot(spliced_hits={}, premRNA_hits=_pm_gap, cns_expr_map=_cns_g, constraint_map=_cst_g, is_gapmer=False)["offtarget_safety_status"] == "PASS_CLEAN_GE2MM"
        _c_gap = _cls_ot(spliced_hits={}, premRNA_hits=_pm_gap, cns_expr_map=_cns_g, constraint_map=_cst_g, is_gapmer=True)
        assert _c_gap["offtarget_safety_status"] == "WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL" and any("CTNNB1" in h for h in _c_gap["flagged_constrained_neuronal_hits"])
        # 38c. Header-resolved 1-based closed Kozareva CLIP loader & core/flank/distal/clean classifier
        _clip_tsv = _tr35 / "mock_clip.txt"
        _clip_tsv.write_text(
            "PeakID\tChr\tStart\tEnd\tStrand\n"
            "p1\tchr2\t1000\t1020\t+\n"
            "p2\tchr2\t1015\t1035\t+\n"
            "p3\tchr2\t1000\t1020\t+\n",
            encoding="utf-8",
        )
        _cidx = _load_clip(_clip_tsv)
        assert len(_cidx[("chr2", "+")]["unique_entries"]) == 2 and _cidx[("chr2", "+")]["merged_footprints"] == [(1000, 1035, 2)]
        assert _score_clip(_cidx, "chr2", 1020, 1039, "+")["wt_tdp43_clip_flag"] == "CORE_TDP43_CLIP_OVERLAP_EVICTION_RISK"
        assert _score_clip(_cidx, "chr2", 1046, 1065, "+")["wt_tdp43_clip_flag"] == "FLANK_15BP_TDP43_CLIP_PROXIMITY_CAUTION"
        assert _score_clip(_cidx, "chr2", 1070, 1089, "+")["wt_tdp43_clip_flag"] == "DISTAL_16_100BP_CLIP_CLEAN_CORE"
        assert _score_clip(_cidx, "chr2", 1200, 1219, "+")["wt_tdp43_clip_flag"] == "CLIP_FREE_100BP"
        assert _score_clip(_cidx, "chr2", 1020, 1039, "-")["wt_tdp43_clip_flag"] == "CLIP_FREE_100BP"
        _bad_clip = _tr35 / "bad_clip.txt"
        _bad_clip.write_text("c1\tc2\nchr1\t100\n", encoding="utf-8")
        try:
            _load_clip(_bad_clip)
            raise AssertionError("Expected ValueError on missing CLIP headers")
        except ValueError:
            pass

        # 39. Phase 7 Wave 1B structural guards: inline write_work_json(controls_summary={k: True}) AST lint,
        #     canonical 5-key build_adversarial_ledger schema, and citations_verified HTML-entity / null-journal hygiene
        _p7_sc = _tr35 / "work" / "phase7_post_v21" / "scripts"
        _p7_out = _tr35 / "work" / "phase7_post_v21" / "outputs"
        _p7_sc.mkdir(parents=True, exist_ok=True)
        _p7_out.mkdir(parents=True, exist_ok=True)
        (_p7_sc / "02_bad_p7.py").write_text(
            "def f(w):\n    w(controls_summary={'ok': True})\n",
            encoding="utf-8",
        )
        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML",
                    cohort_arm_reconciliation={"n": 10},
                    preanalytical_and_demographic_asymmetries=["scale confound"],
                    published_benchmark_target="7ANW >= 250 A3",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": {
                    "c1": {"title": "NAD&lt;sup&gt;+&lt;/sup&gt; paper", "pmid": "33185189", "journal": None},
                },
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions={"bespoke_key": ["not canonical"]},
        )
        _r39_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r39_bad["passed"]
        for _tag in ("HARDCODED_TRUE_CONTROL", "NON_CANONICAL_ADVERSARIAL_LEDGER", "CITATION_HTML_ENTITY_LEAK", "CITATION_MISSING_JOURNAL"):
            assert any(_tag in e for e in _r39_bad["errors"]), f"Missing Phase 7 guard {_tag} in {_r39_bad['errors']}"

        # 40. Phase 7 v0.6.0 off-target interval biophysics + censored max_mm=0 premRNA_1mm_sense_genes=0 leak guard
        (_p7_sc / "02_bad_p7.py").write_text(
            "def f(w, x):\n    w(controls_summary={'ok': bool(x)})\n",
            encoding="utf-8",
        )
        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML",
                    cohort_arm_reconciliation={"n": 10},
                    preanalytical_and_demographic_asymmetries=["repeat cap"],
                    published_benchmark_target="pilot fail",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "NAD+ paper", "pmid": "33185189", "journal": "eLife"}},
                "audited_rows": [
                    {
                        "interval_id": "chr20:1-18(-)",
                        "offtarget_status_v060": "FAIL_EXACT_0MM_OFFTARGET",
                        "gggenome_max_mm_queried": 0,
                        "premRNA_1mm_sense_genes": 0,
                    }
                ],
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r40_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r40_bad["passed"]
        for _tag in ("INTERVAL_MISSING_BIOPHYSICS", "CENSORED_1MM_ZERO_LEAK"):
            assert any(_tag in e for e in _r40_bad["errors"]), f"Missing v0.6.0 guard {_tag} in {_r40_bad['errors']}"

        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML",
                    cohort_arm_reconciliation={"n": 10},
                    preanalytical_and_demographic_asymmetries=["repeat cap"],
                    published_benchmark_target="pilot fail",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "NAD+ paper", "pmid": "33185189", "journal": "eLife"}},
                "audited_rows": [
                    {
                        "interval_id": "chr20:1-18(-)",
                        "offtarget_status_v060": "FAIL_EXACT_0MM_OFFTARGET",
                        "gc_pct": 50.0,
                        "tm_phys_pops_c": 62.5,
                        "gggenome_max_mm_queried": 0,
                        "premRNA_1mm_sense_genes": None,
                        "premRNA_1mm_censored_repeat": True,
                    }
                ],
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r40_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r40_ok["passed"], f"Phase 7 clean guard check failed: {_r40_ok}"

        # 41. Phase 7 CP-4 Rule 10 guards: HTML_ENTITY_LEAK, VIF_GE_5_UNBLOCKED, SEPARATED_ZERO_VAR_PWELCH_ONE
        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML",
                    cohort_arm_reconciliation={"n": 12},
                    preanalytical_and_demographic_asymmetries=["small N"],
                    published_benchmark_target="pilot fail",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 12, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "Clean paper", "pmid": "33185189", "journal": "eLife"}},
                "leaked_title": "Role of &lt;i&gt;SLCO1A2&lt;/i&gt; in ALS",
                "bad_ols": {"status": "OK", "max_vif": 5.42, "beta": -1.2, "p_value": 0.04},
                "bad_welch": {"diff_mean": 2.5, "p_welch": 1.0},
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r41_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r41_bad["passed"]
        for _tag in ("HTML_ENTITY_LEAK", "VIF_GE_5_UNBLOCKED", "SEPARATED_ZERO_VAR_PWELCH_ONE"):
            assert any(_tag in e for e in _r41_bad["errors"]), f"Missing CP-4 guard {_tag} in {_r41_bad['errors']}"

        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="PMC_XML",
                    cohort_arm_reconciliation={"n": 12},
                    preanalytical_and_demographic_asymmetries=["small N"],
                    published_benchmark_target="pilot pass",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 12, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "Clean paper", "pmid": "33185189", "journal": "eLife"}},
                "clean_title": "Role of SLCO1A2 in ALS",
                "good_ols": {"status": "BLOCKED_HIGH_VIF", "max_vif": 5.42, "beta": None, "p_value": None},
                "good_welch": {"diff_mean": 2.5, "p_welch": None},
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r41_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r41_ok["passed"], f"Phase 7 CP-4 clean guard check failed: {_r41_ok}"

        # 42. Phase 7 CP-5 Rule 10 guards: RAW_PYTHON_REPR_LEAK (dict repr + U+2A09) and ALL_NULL_EMITTED_COLUMN
        _bad_genes_20 = {f"GENE{i}": {"score": float(i), "depmap_cns_median_gene_effect": None} for i in range(20)}
        _bad_rows_20 = [{"gene": f"GENE{i}", "ruf2026_exc_linc_diff": None} for i in range(20)]
        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="EPMC_SRC_PPR+OT_DEPMAP",
                    cohort_arm_reconciliation={"n": 20},
                    preanalytical_and_demographic_asymmetries=["preprint publisher dict"],
                    published_benchmark_target="pilot fail",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 20, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "Clean paper", "pmid": "33185189", "journal": "eLife"}},
                "bad_journal_repr": "{'publisher': 'medRxiv'}",
                "bad_word_times": "<2.0 \u2a09 10-16",
                "bad_gene_table": _bad_genes_20,
                "bad_row_list": _bad_rows_20,
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r42_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r42_bad["passed"]
        assert sum("RAW_PYTHON_REPR_LEAK" in e for e in _r42_bad["errors"]) == 2, f"Expected 2 RAW_PYTHON_REPR_LEAK in {_r42_bad['errors']}"
        assert sum("ALL_NULL_EMITTED_COLUMN" in e for e in _r42_bad["errors"]) == 2, f"Expected 2 ALL_NULL_EMITTED_COLUMN in {_r42_bad['errors']}"

        _good_genes_20 = {f"GENE{i}": {"score": float(i), "depmap_pns_median_gene_effect": -0.2 if i == 0 else None, "pmid": None} for i in range(20)}
        _good_rows_20 = [{"gene": f"GENE{i}", "ruf2026_exc_linc_diff": -0.15 if i == 0 else None, "note": None} for i in range(20)]
        _wwj35(
            _p7_out / "cp2_bad_p7.json",
            {
                "study_design_context": _bsdc(
                    source_coverage="EPMC_SRC_PPR+OT_DEPMAP",
                    cohort_arm_reconciliation={"n": 20},
                    preanalytical_and_demographic_asymmetries=["clean publisher + wired PNS"],
                    published_benchmark_target="pilot pass",
                ),
                "calibration_gate": _bcg(
                    synthetic_self_test_passed=True,
                    synthetic_self_test_summary={"ok": True},
                    published_benchmark_passed=True,
                    published_benchmark_summary={"ok": True},
                ),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 20, "a": 1, "b": 2},
                "citations_verified": {"c1": {"title": "Clean paper", "pmid": "33185189", "journal": "eLife"}},
                "clean_journal": "medRxiv",
                "clean_p_text": "<2.0e-16",
                "prose_with_inline_summary": "Summary map across structures ({'7CM5': 91.6, '33GI': 19.7}).",
                "good_gene_table": _good_genes_20,
                "good_row_list": _good_rows_20,
            },
            script="02_bad_p7.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r42_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r42_ok["passed"], f"Phase 7 CP-5 clean guard check failed: {_r42_ok}"

    print("PASS: All 42 v0.6.0 shared-loader, PEP 562 lazy-import, hardened offtarget_scanner/CLIP, check_work_outputs, Rule-10 & Wave-3/4+/Phase-7 structural guards, Phase 4 prose/Tier-4/hurdle/chronology/manifest gates, unconditional Pack C/AlphaGenome/minus-strand/VIF/1-UMI/BH-FDR/SMR, Keuss/Takeuchi integration, flagship-VerifiedCheck, EALS accession, directory-SHA256, mmCIF, splice-Tm/bystander, MWC/PKPD/CASM/CD38, Phase 3B/4, and biosecurity tests verified (0 errors).")


if __name__ == "__main__":
    main()
