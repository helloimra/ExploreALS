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

    # Test 27: ExploreALS EALS-001..EALS-056 accession bijection & collision-safe fuzzy resolver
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
    assert legacy_to_accession("L04") == "EALS-056" and accession_to_legacy("EALS-056") == "L04"
    assert legacy_to_accession("C015-N1") == "EALS-015.1" and accession_to_legacy("EALS-015.1") == "C015-N1"
    _inv_rk = {v: k for k, v in rk_map.items()}
    for q_in, exp_pair in (
        ("c006", ("EALS-006", None)), ("c6", ("EALS-006", None)), ("eals6", ("EALS-006", None)), ("006", ("EALS-006", None)),
        ("#3", ("EALS-006", None)), ("#4", ("EALS-030", None)), ("kcnq2", ("EALS-006", None)), ("dn013", ("EALS-046", None)), ("dn-13", ("EALS-046", None)),
        ("d013", ("EALS-046", None)), ("maob", ("EALS-046", None)), ("s06", ("EALS-030", None)), ("sarm1", ("EALS-030", None)),
        ("l01", ("EALS-053", None)), ("cgas", ("EALS-053", None)), (f"#{_inv_rk['EALS-053']}", ("EALS-053", None)),
        ("l02", ("EALS-054", None)), ("nadsyn1", ("EALS-054", None)), (f"#{_inv_rk['EALS-054']}", ("EALS-054", None)),
        ("l03", ("EALS-055", None)), ("cyfip2", ("EALS-055", None)), (f"#{_inv_rk['EALS-055']}", ("EALS-055", None)),
        ("l04", ("EALS-056", None)), ("dnajc7", ("EALS-056", None)), (f"#{_inv_rk['EALS-056']}", ("EALS-056", None)),
        ("scfd1", ("EALS-015", "EALS-015.1")), ("c015-n2", ("EALS-015", "EALS-015.2")), ("eals-015.2", ("EALS-015", "EALS-015.2")),
    ):
        assert resolve_candidate_query(q_in, rk_map, sub_slug) == exp_pair, f"Failed query {q_in}: {resolve_candidate_query(q_in, rk_map, sub_slug)}"
    assert resolve_candidate_query("sod1", rk_map, sub_slug) == (None, None)  # never hijacks S01
    assert "c3" in AMBIGUOUS_SHORT_BIO_TOKENS and "c9" in AMBIGUOUS_SHORT_BIO_TOKENS
    assert translate_legacy_tokens_in_prose("Pair S06 with C006, L01, L02, L03, L04, and C015-N1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)") == (
        "Pair EALS-030 with EALS-006, EALS-053, EALS-054, EALS-055, EALS-056, and EALS-015.1 (FLAGSHIP-S06, candidates/C006.md, C3-C5 cord, ALS17)"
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

        # 43. Phase 8 Code Gates #1 & #2: load_locked_citations, load_portfolio_gene_symbols, & CITATION_TITLE_LOCK_MISMATCH
        from carbon_als.io_guards import load_locked_citations as _llc
        from carbon_als.loaders import load_portfolio_gene_symbols as _lpgs

        _mock_lock_fp = _tr35 / "schemas" / "verified_citations_lock.json"
        _mock_lock_fp.parent.mkdir(parents=True, exist_ok=True)
        _mock_lock_fp.write_text(
            _json.dumps({
                "pmids": {"41593242": {"first_author": "Hobson BD", "pubdate": "2026 Feb", "journal": "Nat Immunol", "title": "Exact locked Hobson title."}},
                "dois": {"10.21203/rs.3.rs-8731842/v1": {"first_author": "Tzeplaeff L", "year": 2026, "journal": "Research Square", "title": "Exact locked Tzeplaeff title"}},
                "ncts": {"NCT04414345": {"sponsor": "Healey", "status": "COMPLETED", "title": "HEALEY Regimen C"}},
            }),
            encoding="utf-8",
        )
        _loaded_cits = _llc(
            {"h": {"pmid": "41593242", "pmcid": "PMC12864034"}, "t": {"doi": "10.21203/rs.3.rs-8731842/v1"}, "c": {"nct_id": "NCT04414345"}},
            lock_path=_mock_lock_fp,
        )
        assert _loaded_cits["h"]["title"] == "Exact locked Hobson title." and _loaded_cits["t"]["title"] == "Exact locked Tzeplaeff title"
        try:
            _llc({"bad": {"pmid": "999999999"}}, lock_path=_mock_lock_fp)
            raise AssertionError("Expected KeyError on unlocked PMID")
        except KeyError:
            pass

        _real_port_genes = _lpgs()
        assert len(_real_port_genes) >= 35 and {"UNC13A", "SCFD1", "IL1RL1", "CHIT1"}.issubset(_real_port_genes)
        _bad_port_csv = _tr35 / "bad_port.csv"
        _bad_port_csv.write_text("wrong_col\nUNC13A\n", encoding="utf-8")
        try:
            _lpgs(_bad_port_csv)
            raise AssertionError("Expected KeyError on missing gene_or_drug header")
        except KeyError:
            pass

        _p8_out = _tr35 / "work" / "phase8_post_v22" / "outputs"
        _p8_out.mkdir(parents=True, exist_ok=True)
        _wwj35(
            _p8_out / "wave0_bad_cit.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": {"h": {"pmid": "41593242", "journal": "Nat Immunol", "title": "Paraphrased wrong title."}},
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r43_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r43_bad["passed"] and any("CITATION_TITLE_LOCK_MISMATCH" in e for e in _r43_bad["errors"]), f"Missing CITATION_TITLE_LOCK_MISMATCH in {_r43_bad['errors']}"
        _wwj35(
            _p8_out / "wave0_bad_cit.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": _loaded_cits,
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r43_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r43_ok["passed"], f"Phase 8 verbatim citation-lock check failed: {_r43_ok}"

        # 44. Phase 8 Wave-1-derived 6 Code Gates:
        #     audit_external_table_integrity, flag_relative_depth_outliers,
        #     ALL_NULL_EMITTED_COLUMN (>=8 rows on phase8+), DRIFTED_STRATUM_IN_SUMMARY_BUCKET,
        #     UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT, and CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P
        import pandas as _pd
        from carbon_als.loaders import (
            audit_external_table_integrity as _aeti,
            flag_relative_depth_outliers as _frdo,
        )

        # 44a. audit_external_table_integrity catches Guise-style Col-A mismatch, BH-q 0.0 ties, & Hobson %-cols
        _df_good_ext = _pd.DataFrame({
            "Acc": ["P43490", "Q6SZW1", "P09874", "P42224"],
            "Gene": ["NAMPT", "SARM1", "PARP1", "STAT1"],
            "Desc": ["NAMPT GN=NAMPT", "SARM1 GN=SARM1", "PARP1 GN=PARP1", "STAT1 GN=STAT1"],
            "neg_log10_p": [3.2, 2.1, 1.4, 0.4],
            "CD8_T": [100, 120, 90, 80],
            "CD4_T": [50, 60, 45, 40],
        })
        _ext_ok = _aeti(
            _df_good_ext, "test_good",
            id_col="Acc", gene_col="Gene", desc_col="Desc",
            sentinels={"NAMPT": "P43490", "SARM1": "Q6SZW1"},
            p_col="neg_log10_p", is_neg_log10_p=True, strict_p_hygiene=True,
            count_cols=["CD8_T", "CD4_T"],
        )
        assert _ext_ok["sentinels_matched"] == 2 and not _ext_ok["p_col_audit"]["suspected_bh_q_mislabeled_as_p"]

        _df_bad_id = _df_good_ext.copy()
        _df_bad_id.loc[0, "Acc"] = "Q9UMX0"
        try:
            _aeti(_df_bad_id, "test_bad_id", id_col="Acc", gene_col="Gene", sentinels={"NAMPT": "P43490"})
            raise AssertionError("Expected EXTERNAL_TABLE_ID_MISALIGNMENT")
        except AssertionError as _exc:
            assert "EXTERNAL_TABLE_ID_MISALIGNMENT" in str(_exc)

        _df_bad_q = _df_good_ext.copy()
        _df_bad_q["neg_log10_p"] = [0.0, 0.0, 0.0, 0.05]
        _q_aud = _aeti(_df_bad_q, "test_bad_q", p_col="neg_log10_p", is_neg_log10_p=True)
        assert _q_aud["p_col_audit"]["suspected_bh_q_mislabeled_as_p"] is True

        try:
            _aeti(_df_good_ext, "test_bad_pct", count_cols=["CD8_T", "% CD8"])
            raise AssertionError("Expected NON_COUNT_SUMMARY_COLUMN_IN_SUM")
        except ValueError as _exc:
            assert "NON_COUNT_SUMMARY_COLUMN_IN_SUM" in str(_exc)

        # 44b. flag_relative_depth_outliers catches Takeuchi HC_2 (14,990 UMI, sf=0.0163)
        _dep_res = _frdo(
            [1_500_000, 2_100_000, 14_990, 1_800_000],
            size_factors=[1.05, 1.25, 0.0163, 1.12],
            donor_ids=["HC_1", "HC_3", "HC_2", "HC_4"],
        )
        assert _dep_res["has_outliers"] and _dep_res["outlier_donors"] == ["HC_2"] and bool(_dep_res["keep_mask"][2]) is False

        # 44c. 4 new Phase 8+ check_work_outputs JSON gates (bad fixture triggers all 4; clean fixture passes!)
        _wwj35(
            _p8_out / "cp1_bad_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["depth outlier"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {
                    "epistemic_decision": "KEEP_EXPLORATORY_UNPROVEN",
                    "verdict": "MONOTHERAPY_CONTRAINDICATED_TEST",
                    "n": 10,
                },
                "citations_verified": _loaded_cits,
                "panel_8rows": [{"gene": f"G{i}", "dead_col": None, "val": float(i)} for i in range(8)],
                "cohorts": {"strata": {"GABAergic_neuron": {"ok": True}, "GABAergic_neuron_excl_hc2": {"ok": True}}},
                "stage1_summary": {
                    "evidence": [{"stratum": "GABAergic_neuron", "genome_wide_drift_caution": True}],
                },
                "guise_bad": {
                    "G1": {"stages": {"MOD_vs_SEV": {"neg_log10_p": 0.0, "p_value": 1.0}}},
                    "G2": {"stages": {"MOD_vs_SEV": {"neg_log10_p": 0.0, "p_value": 1.0}}},
                },
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r44_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r44_bad["passed"]
        for _tag44 in (
            "ALL_NULL_EMITTED_COLUMN",
            "DRIFTED_STRATUM_IN_SUMMARY_BUCKET",
            "UNPROVEN_CONTRADICTS_FALSIFIED_VERDICT",
            "CENSORED_ZERO_NEG_LOG10_P_AS_RAW_P",
        ):
            assert any(_tag44 in e for e in _r44_bad["errors"]), f"Missing Phase 8 Wave-1 guard {_tag44} in {_r44_bad['errors']}"

        _wwj35(
            _p8_out / "cp1_bad_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["depth outlier"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {
                    "epistemic_decision": "KEEP_EXPLORATORY_UNPROVEN",
                    "verdict": "STAGE1_UNPROVEN_UNTESTED",
                    "n": 10,
                },
                "citations_verified": _loaded_cits,
                "panel_8rows": [{"gene": f"G{i}", "dead_col": 0.1 if i == 0 else None, "val": float(i)} for i in range(8)],
                "cohorts": {"strata": {"GABAergic_neuron": {"ok": True}, "GABAergic_neuron_excl_hc2": {"ok": True}}},
                "stage1_summary": {
                    "evidence": [{"stratum": "GABAergic_neuron_excl_hc2", "genome_wide_drift_caution": False}],
                },
                "guise_clean": {
                    "G1": {"stages": {"MOD_vs_SEV": {"neg_log10_bh_q_published_col": 0.0, "bh_adj_q_from_neg_log10": 1.0}}},
                    "G2": {"stages": {"MOD_vs_SEV": {"neg_log10_bh_q_published_col": 0.0, "bh_adj_q_from_neg_log10": 1.0}}},
                },
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r44_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r44_ok["passed"], f"Phase 8 Wave-1 clean guard check failed: {_r44_ok}"

        # Test 45: mmcif_parser hydrogen/deuterium exclusion, modified polymer MSE retention, and resolution parser
        from carbon_als.mmcif_parser import load_mmcif_structure as _lmc, parse_mmcif_resolution as _pmr
        _cif45 = _tr35 / "syn_h_mse.cif"
        _cif45.write_text(
            "data_SYN45\n"
            "_refine.ls_d_res_high 2.45\n"
            "loop_\n"
            "_atom_site.group_PDB\n"
            "_atom_site.type_symbol\n"
            "_atom_site.label_atom_id\n"
            "_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n"
            "_atom_site.label_seq_id\n"
            "_atom_site.auth_seq_id\n"
            "_atom_site.Cartn_x\n"
            "_atom_site.Cartn_y\n"
            "_atom_site.Cartn_z\n"
            "_atom_site.B_iso_or_equiv\n"
            "ATOM N N ALA A 1 10 0.0 0.0 0.0 20.0\n"
            "ATOM H H ALA A 1 10 0.9 0.0 0.0 20.0\n"
            "ATOM D D ALA A 1 10 0.0 0.9 0.0 20.0\n"
            "HETATM SE SE MSE A 2 11 3.5 0.0 0.0 25.0\n"
            "HETATM H HE1 MSE A 2 11 4.4 0.0 0.0 25.0\n"
            "HETATM C C1 LIG A . 501 8.0 0.0 0.0 30.0\n"
            "HETATM H H1 LIG A . 501 8.9 0.0 0.0 30.0\n"
            "#\n",
            encoding="utf-8",
        )
        assert _pmr(_cif45) == 2.45
        _st_heavy = _lmc(_cif45, exclude_hydrogens=True)
        assert len(_st_heavy.polymer_atoms) == 1 and _st_heavy.polymer_atoms[0].element == "N"
        assert len(_st_heavy.modified_polymer_atoms) == 1 and _st_heavy.modified_polymer_atoms[0].comp_id == "MSE"
        assert len(_st_heavy.ligand_atoms) == 1 and _st_heavy.ligand_atoms[0].atom_name == "C1"
        assert len(_st_heavy.residue_groups(chain_id="A", include_modified=True)) == 2
        _st_all = _lmc(_cif45, exclude_hydrogens=False)
        assert len(_st_all.polymer_atoms) == 3 and len(_st_all.modified_polymer_atoms) == 2 and len(_st_all.ligand_atoms) == 2

        # Test 46: Post-parse guards (assert_disjoint_group_match, assert_binary_covariate_encoded, assert_unique_id_column)
        from carbon_als.loaders import (
            assert_binary_covariate_encoded as _abce,
            assert_disjoint_group_match as _adgm,
            assert_unique_id_column as _auic,
        )
        # 46a. Disjoint group match blocks DS063-style substring collision ('1' matching '12')
        _raw_cols = ["PPset_Prot_1.raw", "PPset_Prot_2.raw", "PPset_Prot_12.raw"]
        try:
            _adgm(_raw_cols, {"armA": r"1", "armB": r"2"}, "test_substr_collision")
            raise AssertionError("Expected AMBIGUOUS_GROUP_MATCH")
        except AssertionError as _exc:
            assert "AMBIGUOUS_GROUP_MATCH" in str(_exc)
        _clean_grps = _adgm(
            _raw_cols,
            {"armA": r"PPset_Prot_(?:1|12)\.raw$", "armB": r"PPset_Prot_2\.raw$"},
            "test_clean_regex",
            expected_counts={"armA": 2, "armB": 1},
            require_all_matched=True,
        )
        assert len(_clean_grps["armA"]) == 2 and len(_clean_grps["armB"]) == 1

        # 46b. Binary covariate guard catches Trautwig-style 'MALE'/'FEMALE' unmapped label & constant collapse
        try:
            _abce(["MALE", "FEMALE", "MALE"], ["M"], ["F"], "test_unmapped_sex")
            raise AssertionError("Expected UNMAPPED_COVARIATE_VALUE")
        except AssertionError as _exc:
            assert "UNMAPPED_COVARIATE_VALUE" in str(_exc)
        try:
            _abce(["MALE", "MALE", "MALE"], ["M", "MALE"], ["F", "FEMALE"], "test_const_sex")
            raise AssertionError("Expected CONSTANT_COVARIATE_COLLAPSE")
        except AssertionError as _exc:
            assert "CONSTANT_COVARIATE_COLLAPSE" in str(_exc)
        _sex_vec = _abce(["MALE", "FEMALE", "Male"], ["M", "MALE"], ["F", "FEMALE"], "test_ok_sex")
        assert _sex_vec.tolist() == [1.0, 0.0, 1.0]

        # 46c. Unique ID guard catches multi-TSS duplicates & NTC control rows
        import pandas as _pd46
        _df_ntc = _pd46.DataFrame({"gene": ["CDK8", "NTC_001"], "score": [1.0, 0.1]})
        try:
            _auic(_df_ntc, "gene", "test_ntc")
            raise AssertionError("Expected CONTROL_TOKENS_PRESENT")
        except AssertionError as _exc:
            assert "CONTROL_TOKENS_PRESENT" in str(_exc)
        _df_dup = _pd46.DataFrame({"gene": ["CDK8", "CDK8"], "score": [1.0, 0.5]})
        try:
            _auic(_df_dup, "gene", "test_dup")
            raise AssertionError("Expected DUPLICATE_ID_VALUES")
        except AssertionError as _exc:
            assert "DUPLICATE_ID_VALUES" in str(_exc)
        _auic(_pd46.DataFrame({"gene": ["CDK8", "MAP2K6"], "score": [1.0, 0.5]}), "gene", "test_clean_id")

        # Test 47: Shared carbon_als.medchem RDKit Wager v1 & Rankovic CNS MPO.v2 + CalcNumLipinskiHBD + ampholyte logD7.4
        import importlib.util as _ilu47
        _has_rdkit = _ilu47.find_spec("rdkit") is not None
        if _has_rdkit:
            from carbon_als.medchem import compute_cns_mpo_profile as _ccmp
            _m102 = _ccmp(
                "M102_S_apomorphine",
                "CN1CCc2cccc3c2[C@@H]1Cc1ccc(O)c(O)c1-3",
                pka_base=7.20,
                pka_acid=8.92,
                pka_note="Macroscopic apomorphine pKa1=7.20, pKa2=8.92",
            )
            assert _m102["hbd_nh_oh"] == 2 and _m102["wager_2010_mpo_v1"] == 5.185 and _m102["rankovic_2017_cns_mpo_v2"] == 5.0
            assert "catechol_A(92)" in _m102["pains_alerts"]
            _cb5083 = _ccmp(
                "CB_5083",
                "Cc1cc2c(C(N)=O)cccc2n1-c1nc2c(c(NCc3ccccc3)n1)COCC2",
                pka_base=5.5,
                pka_acid=None,
            )
            assert _cb5083["hbd_nh_oh"] == 3 and _cb5083["hbd_donor_atoms_ref"] == 2
            assert _cb5083["wager_2010_mpo_v1"] == 3.606 and _cb5083["rankovic_2017_cns_mpo_v2"] == 3.526

        # Test 48: Shared public_apis.normalize_ctgov_study & build_primary_source_card
        from carbon_als.public_apis import (
            build_primary_source_card as _bpsc,
            normalize_ctgov_study as _ncs,
        )
        _ct_norm = _ncs(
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
        assert _ct_norm["status"] == "TERMINATED" and _ct_norm["overall_status"] == "TERMINATED"
        assert _ct_norm["lock_entry"]["status"] == "TERMINATED" and _ct_norm["lock_entry"]["overall_status"] == "TERMINATED"
        assert "&amp;" not in _ct_norm["title"] and "&lt;" not in (_ct_norm["why_stopped"] or "")
        try:
            _bpsc(
                source_id="PMC13710668",
                assay_compartment="plasma",
                denominators={"enrolled": 119},
                model_system_and_age="human FTD-GRN",
                flip_side_symmetry={"protective_inhibited": "", "pathogenic_bypassed": "x", "assay_ceiling_vs_falsification": "y"},
            )
            raise AssertionError("Expected PRIMARY_SOURCE_CARD_INCOMPLETE_FLIP_SIDE")
        except ValueError as _exc:
            assert "PRIMARY_SOURCE_CARD_INCOMPLETE_FLIP_SIDE" in str(_exc)
        _psc_ok = _bpsc(
            source_id="PMC13710668",
            assay_compartment="plasma (co-primary) vs exploratory CSF",
            denominators={"enrolled": 119, "safety": 118, "fas_symptomatic": 102},
            model_system_and_age="human FTD-GRN adults",
            flip_side_symmetry={
                "protective_inhibited": "Sortilin-mediated intracellular PGRN uptake",
                "pathogenic_bypassed": "Intralysosomal neuronal rescue",
                "assay_ceiling_vs_falsification": "FALSIFIED_SUBCLASS_ANTI_SORTILIN; AAV-GRN UNPROVEN_UNTESTED",
            },
        )
        assert _psc_ok["denominators"]["fas_symptomatic"] == 102

        # Test 49: Phase 8+ check_work_outputs DOUBLE_EQUALS_FORMAT_LEAK & TOP_K_SAFETY_FIELD_NULL guards
        _wwj35(
            _p8_out / "cp1_bad_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": _loaded_cits,
                "bad_fmt_note": "BIIB105 ALSFRS-R -0.2, p==0.9203 (valid code ref: hit_class == 0)",
                "top_12_strict_non_essential_suppressors": [
                    {"gene": "ADRA2B", "gnomad_loeuf_mane": 0.9, "gnomad_pLI_mane": 0.0, "depmap_pan_median": None, "ot_is_essential": False},
                ],
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r49_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r49_bad["passed"]
        for _tag49 in ("DOUBLE_EQUALS_FORMAT_LEAK", "TOP_K_SAFETY_FIELD_NULL"):
            assert any(_tag49 in e for e in _r49_bad["errors"]), f"Missing Phase 8 Wave-3 guard {_tag49} in {_r49_bad['errors']}"

        _wwj35(
            _p8_out / "cp1_bad_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": _loaded_cits,
                "clean_fmt_note": "BIIB105 ALSFRS-R -0.2, p=0.9203 (valid code ref: hit_class == 0)",
                "top_12_strict_non_essential_suppressors": [
                    {"gene": "ADRA2B", "gnomad_loeuf_mane": 0.9, "gnomad_pLI_mane": 0.0, "depmap_pan_median": -0.02, "ot_is_essential": False},
                ],
            },
            script="00_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r49_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r49_ok["passed"], f"Phase 8 Wave-3 clean guard check failed: {_r49_ok}"

        # Test 50: carbon_als.medchem zwitterion fail-loud guard (pKa_acid < pKa_base) & TPSA N+O vs S+P reporting
        from carbon_als.medchem import (
            compute_cns_mpo_profile as _cmp50,
            henderson_hasselbalch_logd as _hh50,
        )
        try:
            _hh50(1.58, pka_base=8.74, pka_acid=6.09)
            raise AssertionError("Expected ZWITTERION_LOGD_UNSUPPORTED for pka_acid < pka_base")
        except ValueError as _zexc:
            assert "ZWITTERION_LOGD_UNSUPPORTED" in str(_zexc)
        if _has_rdkit:
            _zw_noexp = _cmp50("cipro_noexp", "O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", pka_base=8.74, pka_acid=6.09)
            assert _zw_noexp["is_zwitterion_ph74"] is True and _zw_noexp["ionization_class"] == "ZWITTERION_PH74" and _zw_noexp["logd74_hh"] is None
            _zw_exp = _cmp50("cipro_exp", "O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", pka_base=8.74, pka_acid=6.09, experimental_logd74=-1.08)
            assert _zw_exp["experimental_logd74"] == -1.08 and _zw_exp["logd74_source_for_wager_v1"] == "EXPERIMENTAL_LOGD74_OVERRIDE"
            _thio = _cmp50("monepantel_thio", "C[C@](C#N)(COc1cc(C#N)ccc1C(F)(F)F)NC(=O)c1ccc(SC(F)(F)F)cc1")
            assert _thio["tpsa_convention"] == "ERTL_NO_ONLY_EXCLUDE_SP" and _thio["tpsa_with_sp_ref"] > _thio["tpsa"] + 20.0

        # Test 51: carbon_als.public_apis Wave-4 shared helpers (sanitize_ctgov_results, validate_europepmc_query, compute_search_title_precision)
        from carbon_als.public_apis import (
            compute_search_title_precision as _cstp51,
            sanitize_ctgov_results as _scr51,
            validate_europepmc_query as _veq51,
        )
        _san51 = _scr51({"p_value_raw": "==0.9203", "note": "DDR \\<1 in <i>SOD1</i> ALS; p == 0.05"})
        assert _san51["p_value_raw"] == "0.9203" and _san51["note"] == "DDR <1 in SOD1 ALS; p=0.05"
        assert "TITLE:" in _veq51('(TITLE:"ALS" OR TITLE:"amyotrophic lateral sclerosis")')
        try:
            _veq51('"amyotrophic lateral sclerosis"[Title/Abstract] AND "2026"[PDAT]')
            raise AssertionError("Expected EPMC_PUBMED_BRACKET_SYNTAX")
        except ValueError as _qexc:
            assert "EPMC_PUBMED_BRACKET_SYNTAX" in str(_qexc)
        _prec_ok = _cstp51(
            [{"title": "Phase 3 RCT in ALS"}, {"title": "Amyotrophic lateral sclerosis trial"}, {"title": "ALS biomarkers"}, {"title": "Unrelated review"}],
            r"\bals\b|amyotrophic lateral sclerosis",
            min_precision=0.75,
        )
        assert _prec_ok["passed"] is True and _prec_ok["precision"] == 0.75
        _prec_bad = _cstp51(
            [{"title": "Phase 3 RCT in ALS"}, {"title": "Cancer immunotherapy"}, {"title": "Diabetes trial"}, {"title": "Asthma study"}],
            r"\bals\b|amyotrophic lateral sclerosis",
            min_precision=0.75,
        )
        assert _prec_bad["passed"] is False and _prec_bad["precision"] == 0.25

        # Test 52: Phase 8+ check_work_outputs UNLOCKED_CITATION_IN_JSON, RAW_HTML_TAG_LEAK & ESCAPED_CTGOV_MARKDOWN_LEAK guards
        _wwj35(
            _p8_out / "cp4_bad_wave4_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": _loaded_cits,
                "bad_prose_cit": "Memory-typed stray PMID:40349717 and unlocked NCT98765432",
                "bad_html_title": "Trial in <i>SOD1</i> ALS",
                "bad_ctgov_esc": "DDR \\<1 implies slowing",
            },
            script="04_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r52_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r52_bad["passed"]
        for _tag52 in ("UNLOCKED_CITATION_IN_JSON", "RAW_HTML_TAG_LEAK", "ESCAPED_CTGOV_MARKDOWN_LEAK"):
            assert any(_tag52 in e for e in _r52_bad["errors"]), f"Missing Phase 8 Wave-4 guard {_tag52} in {_r52_bad['errors']}"

        _wwj35(
            _p8_out / "cp4_bad_wave4_gates.json",
            {
                "study_design_context": _bsdc(source_coverage="API", cohort_arm_reconciliation={"n": 10}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
                "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"ok": True}),
                "sanity_checks": {"ok": True},
                "status_digest": {"n": 10, "a": 1, "b": 2},
                "citations_verified": _loaded_cits,
                "clean_prose_cit": "Locked PMID:41593242 and locked NCT04414345",
                "clean_html_title": "Trial in SOD1 ALS",
                "clean_ctgov_esc": "DDR <1 implies slowing",
            },
            script="04_p8.py",
            controls_passed=True,
            contradictions_and_exclusions=_good_led,
        )
        _r52_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r52_ok["passed"], f"Phase 8 Wave-4 clean guard check failed: {_r52_ok}"

        # Test 53: src/carbon_als top-level dependency parity vs pyproject.toml (blocks undeclared optional deps like rdkit)
        from phase4_gates import (
            check_portfolio_override_dossier_parity as _cpodp54,
            check_rendered_prose_and_tier4_integrity as _crpti54,
            check_src_pyproject_dependency_parity as _cspdp53,
        )
        assert _cspdp53(ROOT) == [], f"Live src/carbon_als top-level dep parity failed: {_cspdp53(ROOT)}"
        _bad_pkg53 = _tr35 / "bad_pkg53"
        _bad_pkg53.mkdir(parents=True, exist_ok=True)
        (_bad_pkg53 / "bad_mod.py").write_text("import rdkit\nfrom scanpy import AnnData\n", encoding="utf-8")
        _e53_bad = _cspdp53(ROOT, src_override_dir=_bad_pkg53)
        assert _e53_bad and "UNDECLARED_TOP_LEVEL_IMPORT" in _e53_bad[0] and "rdkit" in _e53_bad[0] and "scanpy" in _e53_bad[0], _e53_bad
        _ok_pkg53 = _tr35 / "ok_pkg53"
        _ok_pkg53.mkdir(parents=True, exist_ok=True)
        (_ok_pkg53 / "ok_mod.py").write_text(
            "from __future__ import annotations\nfrom typing import TYPE_CHECKING\nimport numpy as np\n"
            "if TYPE_CHECKING:\n    import rdkit\n"
            "def lazy_fn():\n    from rdkit import Chem\n    return Chem\n",
            encoding="utf-8",
        )
        assert _cspdp53(ROOT, src_override_dir=_ok_pkg53) == []

        # Test 54: Portfolio-override <-> DATA_SUM citation parity & escaped-token / self-duplicated accession HTML gates
        _bad_html54 = (
            'const DATA_SUM = {"EALS-009": {"verdict": "Stale DNL343 p=0.03", "disproves": "Missing ERO sync"}, '
            '"EALS-033": {"disproves": "No GSE272624 yet"}};\n'
            'const DATA_MONOGRAPHS = {};\nconst DATA_CONTRASTS = [];\nconst DATA_SUB = [];\nconst DATA_PORT = [];\n'
            'const DATA_UPDATES = [{"note": "UNPROVEN_PANEL_ABSENT CTL_vs_NON TPR-like_helical_dom_sf h_66=0.99 [v2.2 erratum: x]"}];\n'
            'const DATA_RUNS = [{"summary": "DNAJC7 (EALS-056 / EALS-056, ENSG00000168259)"}];\n'
        )
        _ov54 = {
            "C009": {"key_quantitative_anchor_replacements": [("DNL343 (p=0.03)", "DNL343 (PMID:42771346, null ERO)")]},
            "S09": {"key_quantitative_anchor": "Old text PMID:39307154 plus new HML-2 cART PMID:43104703"},
        }
        _prior54 = {"S09": {"key_quantitative_anchor": "Old text PMID:39307154"}}
        _e54_par = _cpodp54(_bad_html54, _ov54, _prior54, {}, "test_bad54")
        assert len(_e54_par) == 2 and any("PMID:42771346" in e for e in _e54_par) and any("PMID:43104703" in e for e in _e54_par), _e54_par
        _e54_raw = _crpti54(_bad_html54, "test_bad54")
        for _tok54 in ("UNPROVEN_PANEL_ABSENT", "CTL_vs_NON", "TPR-like_helical_dom_sf", "h_66=", "[v2.2 erratum:", "EALS-056 / EALS-056"):
            assert any(_tok54 in e for e in _e54_raw), f"Missing Test 54 token catch {_tok54} in {_e54_raw}"
        _ok_html54 = (
            'const DATA_SUM = {"EALS-009": {"verdict": "Synced DNL343 PMID:42771346 null ERO"}, '
            '"EALS-033": {"disproves": "Synced HML-2 cART PMID:43104703"}};\n'
            'const DATA_MONOGRAPHS = {};\nconst DATA_CONTRASTS = [];\nconst DATA_SUB = [];\nconst DATA_PORT = [];\n'
            'const DATA_UPDATES = [{"note": "Clean prose [registry erratum: x]"}];\n'
            'const DATA_RUNS = [{"summary": "DNAJC7 (EALS-056, ENSG00000168259)"}];\n'
        )
        assert _cpodp54(_ok_html54, _ov54, _prior54, {}, "test_ok54") == []
        assert _crpti54(_ok_html54, "test_ok54") == []

        # Test 55: mmcif_parser single non-A alt_id ligand preservation (e.g. 8F7L XI3 alt='D') + highest-occupancy alt selection,
        #          and hardened load_portfolio_gene_symbols non-gene stripping + alias normalization (HSJ1->DNAJB2, IRP2->IREB2)
        from carbon_als.mmcif_parser import load_mmcif_structure as _lms55
        _cif55 = _tr35 / "alt_conformer_test.cif"
        _cif55.write_text(
            "data_TEST\nloop_\n"
            "_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
            "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.label_asym_id\n"
            "_atom_site.label_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n_atom_site.auth_seq_id\n_atom_site.auth_asym_id\n"
            "ATOM 1 C CA . ALA A 1 0.0 0.0 0.0 1.00 10.0 1 A\n"
            "ATOM 2 C CA A SER A 2 1.0 0.0 0.0 0.35 12.0 2 A\n"
            "ATOM 3 C CA B SER A 2 2.0 0.0 0.0 0.65 11.0 2 A\n"
            "ATOM 4 C CA A GLY A 3 3.0 0.0 0.0 0.50 10.0 3 A\n"
            "ATOM 5 C CA B GLY A 3 4.0 0.0 0.0 0.50 10.0 3 A\n"
            "HETATM 6 C C01 D XI3 E . 10.0 1.0 2.0 0.70 30.0 1003 A\n"
            "HETATM 7 N N02 D XI3 E . 11.0 1.0 2.0 0.70 31.0 1003 A\n",
            encoding="utf-8",
        )
        _p55 = _lms55(_cif55, exclude_hydrogens=True)
        _ca55 = _p55.chain_ca_map("A")
        assert abs(_ca55[2][0] - 2.0) < 1e-6, f"Expected higher-occupancy conformer B (x=2.0) for SER 2, got {_ca55[2]}"
        assert abs(_ca55[3][0] - 3.0) < 1e-6, f"Expected alphabetical tie-break conformer A (x=3.0) for GLY 3, got {_ca55[3]}"
        assert len(_p55.ligand_atoms) == 2 and {a.comp_id for a in _p55.ligand_atoms} == {"XI3"}, f"Single alt_id='D' ligand dropped: {_p55.ligand_atoms}"

        _pg55 = _lpgs()
        _bad_toks55 = {"GWAS", "HSJ1", "IRP2", "JH1", "MERIDIAN", "PMX", "Q10", "RT", "ATSM", "ESCRT", "SNARE", "TIR", "TPN", "IFB", "LINE"}
        assert _pg55.isdisjoint(_bad_toks55), f"Non-gene/alias leak in load_portfolio_gene_symbols: {_pg55 & _bad_toks55}"
        assert {"DNAJB2", "IREB2", "UNC13A", "SCFD1", "C3"}.issubset(_pg55), f"Missing normalized portfolio genes: {_pg55}"

        # Test 56: Wave 0 retrospective code gates — verify_mmcif_cocrystal_gate (incl. multiline ;...; _entity + ligand/polymer checks),
        #          sweep_cns_mpo_pka (proving both Wager v1 & Rankovic v2 basic-pKa sensitivity), and fail-loud iter_openpyxl_header_dicts
        from carbon_als.loaders import iter_openpyxl_header_dicts as _iohd56
        from carbon_als.medchem import sweep_cns_mpo_pka as _scmp56
        from carbon_als.mmcif_parser import parse_mmcif_entities as _pme56, verify_mmcif_cocrystal_gate as _vmcg56

        _cif56 = _tr35 / "cocrystal_entity_test.cif"
        _cif56.write_text(
            "data_TEST56\n"
            "_refine.ls_d_res_high 2.15\n"
            "_struct.title\n;Human NAMPT with activator ZN-29-S\n;\n"
            "loop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n_entity.pdbx_mutation\n"
            "1 polymer 'Nicotinamide phosphoribosyltransferase' ?\n"
            "2 non-polymer\n;N-[(3S)-activator-ZN-29-S]\n;\n?\n"
            "loop_\n"
            "_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
            "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.label_asym_id\n"
            "_atom_site.label_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n_atom_site.auth_seq_id\n_atom_site.auth_asym_id\n"
            "ATOM 1 C CA . ALA A 1 0.0 0.0 0.0 1.00 10.0 1 A\n"
            "HETATM 2 C C01 D XI3 E . 10.0 1.0 2.0 0.70 30.0 1003 A\n"
            "HETATM 3 N N02 D XI3 E . 11.0 1.0 2.0 0.70 31.0 1003 A\n"
            "HETATM 4 C C03 D XI3 E . 12.0 1.0 2.0 0.70 31.0 1003 A\n"
            "HETATM 5 O O04 D XI3 E . 13.0 1.0 2.0 0.70 31.0 1003 A\n"
            "HETATM 6 S S05 D XI3 E . 14.0 1.0 2.0 0.70 31.0 1003 A\n",
            encoding="utf-8",
        )
        _ent56 = _pme56(_cif56)
        assert "ZN-29-S" in _ent56["struct_title"] and any("phosphoribosyltransferase" in d for d in _ent56["polymer_descriptions"])
        assert any("ZN-29-S" in d for d in _ent56["non_polymer_descriptions"]), f"Multiline non-polymer missed: {_ent56}"
        _ok56 = _vmcg56(_cif56, expected_ligand="XI3", min_ligand_heavy_atoms=5, expected_polymer_substr="phosphoribosyltransferase")
        assert _ok56["passed"] and _ok56["pocket_eligible"] and _ok56["expected_ligand_heavy_atoms"] == 5, _ok56
        _bad_lig56 = _vmcg56(_cif56, expected_ligand="MISSING", min_ligand_heavy_atoms=5)
        assert not _bad_lig56["passed"] and not _bad_lig56["expected_ligand_verified"]
        _bad_poly56 = _vmcg56(_cif56, expected_ligand="XI3", expected_polymer_substr="DnaK")
        assert not _bad_poly56["passed"] and not _bad_poly56["expected_polymer_verified"]

        if _has_rdkit:
            _sw56 = _scmp56("XL20", "CN([C@@H]1[C@H](O)[C@@H](N2C=NC3=C(N)N=CN=C32)CCC1)CC4=CC=CC=C4", (7.5, 8.5, 9.5))
            assert _sw56["wager_v1_pka_sensitive"] is True and _sw56["rankovic_v2_pka_sensitive"] is True, _sw56
            assert len(_sw56["points"]) == 3 and _sw56["rankovic_v2_span"] > 0.5, _sw56

        class _MockWS56:
            def __init__(self, rows):
                self._rows = rows
            def iter_rows(self, values_only=True):
                return iter(self._rows)

        _ws_ok56 = _MockWS56([
            ("Supplementary Table 11 caption", None, None),
            (None, None, None),
            ("Trait", "Gene.name", "SMR.FDR.p"),
            ("ALS", "SCFD1", 5.7e-11),
            (None, None, None),
            ("ALS", "TBK1", 0.0012),
        ])
        _rows56 = _iohd56(_ws_ok56, ["Trait", "Gene.name", "SMR.FDR.p"], context="test_s11")
        assert len(_rows56) == 2 and _rows56[0]["Gene.name"] == "SCFD1" and _rows56[1]["SMR.FDR.p"] == 0.0012
        try:
            _iohd56(_ws_ok56, ["Trait", "NON_EXISTENT_COL"], context="test_s11_bad")
            raise AssertionError("Expected MISSING_EXCEL_HEADERS")
        except KeyError as _exc56:
            assert "MISSING_EXCEL_HEADERS" in str(_exc56)

        # Test 57: CP-1/CP-2 io_guards & medchem upgrades — -0.0 normalization, verify_xml_substrings,
        #          build_calibration_gate synthetic-key guard, and Rankovic 2017 retraction warning metadata
        from carbon_als.io_guards import verify_xml_substrings as _vxs57

        _neg0_fp = _tr35 / "neg_zero_check.json"
        _wwj35(_neg0_fp, {"z_yates": -0.0, "nested": [-0.0, 1.5]}, script="test57.py", controls_passed=True)
        assert "-0.0" not in _neg0_fp.read_text(encoding="utf-8"), "write_work_json failed to normalize -0.0 -> 0.0"

        _xml57 = _tr35 / "sample_pmc.xml"
        _xml57.write_text("<article><body><p>XL20 reached 1,613 ng g-1 and Trp334 bound.</p></body></article>", encoding="utf-8")
        _xv57 = _vxs57(_xml57, {"cmax": r"1,613\s*ng", "trp": r"Trp334", "absent": r"\bUNC13A\b"})
        assert _xv57["file"] == "sample_pmc.xml" and _xv57["bytes"] > 20 and len(_xv57["sha256_prefix16"]) == 16
        assert _xv57["checks"]["cmax"]["n_hits"] == 1 and _xv57["checks"]["absent"]["n_hits"] == 0
        try:
            _vxs57(_tr35 / "does_not_exist.xml", {"a": "a"})
            raise AssertionError("Expected FileNotFoundError on missing XML")
        except FileNotFoundError as _e57_xml:
            assert "MISSING_STAGED_XML" in str(_e57_xml)

        try:
            _bcg(
                synthetic_self_test_passed=True,
                synthetic_self_test_summary={"ok": True},
                published_benchmark_passed=True,
                published_benchmark_summary={"synthetic_self_test": True, "real_bench": True},
            )
            raise AssertionError("Expected SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK")
        except ValueError as _e57_cal:
            assert "SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK" in str(_e57_cal)

        if _has_rdkit:
            _m57 = _cmp50("XL20_57", "CN(Cc1ccccc1)[C@@H]1CCC[C@@H](n2cnc3c(N)ncnc32)[C@@H]1O", pka_base=8.9)
            assert _m57["primary_mpo_metric"] == "WAGER_2010_2016_V1" and _m57["rankovic_2017_retracted_warning"] is True and _m57["rankovic_2017_retraction_pmid"] == "30717590"
            _sw57 = _scmp56("XL20_57", "CN(Cc1ccccc1)[C@@H]1CCC[C@@H](n2cnc3c(N)ncnc32)[C@@H]1O", (7.5, 8.9, 9.5))
            assert _sw57["primary_mpo_metric"] == "WAGER_2010_2016_V1" and _sw57["rankovic_2017_retracted_warning"] is True

        # Test 58: Phase 9+ check_work_outputs CP-1/CP-2 code gates (SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK,
        #          widened VIF/PK NUMERIC_SENTINEL_LEAK, HARDCODED_PORTFOLIO_RANK_IN_WORK_JSON,
        #          RETRACTED_CITATION_UNFLAGGED, ALL_NULL_SMALL_REGRESSION_TABLE, UNVERIFIED_PRIMARY_XML_BLOCK)
        _p9_out = _tr35 / "work" / "phase9_post_v23" / "outputs"
        _p9_out.mkdir(parents=True, exist_ok=True)
        # Update test lock with retracted PMID 28388050 + notice 30717590
        _lock58_fp = _tr35 / "schemas" / "verified_citations_lock.json"
        _lock58 = _json.loads(_lock58_fp.read_text(encoding="utf-8"))
        _lock58["pmids"]["28388050"] = {
            "title": "CNS Physicochemical Property Space",
            "journal": "J Med Chem",
            "retracted": True,
            "retraction_notice_pmid": "30717590",
        }
        _lock58["pmids"]["30717590"] = {
            "title": "Retraction of CNS Physicochemical Property Space",
            "journal": "J Med Chem",
        }
        _lock58_fp.write_text(_json.dumps(_lock58, indent=2), encoding="utf-8")

        _bad_p9_payload = {
            "study_design_context": _bsdc(source_coverage="XML", cohort_arm_reconciliation={"n": 4}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"ok": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"synthetic_self_test": True, "real_ok": True},
            },
            "sanity_checks": {"ok": True},
            "status_digest": {"n": 4, "a": 1, "b": 2},
            "citations_verified": _loaded_cits,
            "bad_rank_note": "Linked to EALS-030 (SARM1 #4) directly",
            "bad_vif_sentinel": {"max_vif": 999.0},
            "bad_retracted_prose": "Gated on Rankovic 2017 PMID:28388050 without retraction notice",
            "bad_small_lumbar_tbl": {
                "SFPQ": {"beta_bal_7m": None, "p_bal_7m": None},
                "KIF5A": {"beta_bal_7m": None, "p_bal_7m": None},
                "NONO": {"beta_bal_7m": None, "p_bal_7m": None},
                "PSPC1": {"beta_bal_7m": None, "p_bal_7m": None},
            },
            "foo_primary_xml": {"citation": "Unopened XML prose summary"},
        }
        _wwj35(_p9_out / "cp2_p9_gates_test.json", _bad_p9_payload, script="02_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r58_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r58_bad["passed"]
        for _tag58 in (
            "SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK",
            "NUMERIC_SENTINEL_LEAK",
            "HARDCODED_PORTFOLIO_RANK_IN_WORK_JSON",
            "RETRACTED_CITATION_UNFLAGGED",
            "ALL_NULL_SMALL_REGRESSION_TABLE",
            "UNVERIFIED_PRIMARY_XML_BLOCK",
        ):
            assert any(_tag58 in e for e in _r58_bad["errors"]), f"Missing Phase 9+ gate {_tag58} in {_r58_bad['errors']}"

        _ok_p9_payload = {
            "study_design_context": _bsdc(source_coverage="XML", cohort_arm_reconciliation={"n": 4}, preanalytical_and_demographic_asymmetries=["none"], published_benchmark_target="exact"),
            "calibration_gate": _bcg(synthetic_self_test_passed=True, synthetic_self_test_summary={"ok": True}, published_benchmark_passed=True, published_benchmark_summary={"real_ok": True}),
            "sanity_checks": {"ok": True},
            "status_digest": {"n": 4, "a": 1, "b": 2},
            "citations_verified": _loaded_cits,
            "clean_rank_note": "Linked to EALS-030 (SARM1) dynamically",
            "clean_vif_block": {"max_vif": None, "nonfinite_vif_flag": True},
            "clean_retracted_prose": "Rankovic 2017 PMID:28388050 retracted in PMID:30717590 (ref only)",
            "clean_small_lumbar_tbl": {
                "SFPQ": {"status_bal_7m": "BLOCKED_HIGH_VIF", "beta_bal_7m": None, "beta_bal_5m": -0.005},
                "KIF5A": {"status_bal_7m": "BLOCKED_HIGH_VIF", "beta_bal_7m": None, "beta_bal_5m": 0.101},
                "NONO": {"status_bal_7m": "BLOCKED_HIGH_VIF", "beta_bal_7m": None, "beta_bal_5m": 0.056},
                "PSPC1": {"status_bal_7m": "BLOCKED_HIGH_VIF", "beta_bal_7m": None, "beta_bal_5m": 0.017},
            },
            "foo_primary_xml": {"citation": "Opened XML summary", "xml_verification": _xv57},
        }
        _wwj35(_p9_out / "cp2_p9_gates_test.json", _ok_p9_payload, script="02_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r58_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r58_ok["passed"], f"Phase 9+ clean gate fixture failed: {_r58_ok}"

        # Test 60: medchem RDKit SMARTS basic-nitrogen guard (catches neutral carbamate Mavoglurant pka_base misuse)
        if _has_rdkit:
            from carbon_als.medchem import has_basic_nitrogen_center as _hbnc60
            _mavo_smi = "COC(=O)N1CCC2C1CCCC2(O)C#Cc1cccc(C)c1"
            _prid_smi = "CCCN1CCC(c2cccc(S(C)(=O)=O)c2)CC1"
            assert _hbnc60(_mavo_smi) is False, "Mavoglurant neutral carbamate falsely flagged basic"
            assert _hbnc60(_prid_smi) is True, "Pridopidine aliphatic amine missed as basic"
            _m60_bad = _cmp50("Mavoglurant_bad", _mavo_smi, pka_base=8.5)
            assert _m60_bad["has_basic_nitrogen_center"] is False and _m60_bad["non_basic_pka_warning"] is not None
            try:
                _cmp50("Mavoglurant_strict", _mavo_smi, pka_base=8.5, strict_ionization=True)
                raise AssertionError("Expected NON_BASIC_MOLECULE_PKA_BASE_MISMATCH")
            except ValueError as _e60:
                assert "NON_BASIC_MOLECULE_PKA_BASE_MISMATCH" in str(_e60)
            _m60_ok = _cmp50("Mavoglurant_ok", _mavo_smi, pka_base=None)
            assert _m60_ok["wager_2010_mpo_v1"] == 5.474 and _m60_ok["non_basic_pka_warning"] is None

        # Test 61: mmcif_parser header-resolved _atom_site.occupancy & <2.2 A ASU steric-clash gate
        _cif61_clash = _tr35 / "clash_partial_occ_test.cif"
        _cif61_clash.write_text(
            "data_TEST61\n_refine.ls_d_res_high 2.10\n"
            "loop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n1 polymer 'Target protein'\n2 non-polymer 'Test ligand'\n"
            "loop_\n"
            "_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
            "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.label_asym_id\n"
            "_atom_site.label_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n_atom_site.auth_seq_id\n_atom_site.auth_asym_id\n"
            "ATOM 1 C CA . SER A 162 0.0 0.0 0.0 1.00 10.0 162 A\n"
            "HETATM 2 C C01 . DH2 B . 1.80 0.0 0.0 0.63 20.0 401 A\n"
            "HETATM 3 O O02 . DH2 B . 3.20 0.0 0.0 0.63 20.0 401 A\n"
            "HETATM 4 C C03 . DH2 B . 4.50 0.0 0.0 0.63 20.0 401 A\n"
            "HETATM 5 C C04 . DH2 B . 5.80 0.0 0.0 0.63 20.0 401 A\n"
            "HETATM 6 O O05 . DH2 B . 7.10 0.0 0.0 0.63 20.0 401 A\n",
            encoding="utf-8",
        )
        _r61_clash = _vmcg56(_cif61_clash, expected_ligand="DH2", min_ligand_heavy_atoms=5)
        assert _r61_clash["passed"] and _r61_clash["expected_ligand_occupancy_range"] == [0.63, 0.63]
        assert _r61_clash["partial_occupancy_ligand_flag"] is True and _r61_clash["asu_steric_clash_lt_2_2A"] is True
        assert abs(_r61_clash["asu_min_ligand_polymer_dist_A"] - 1.8) < 1e-3
        _cif61_clean = _tr35 / "clean_full_occ_test.cif"
        _cif61_clean.write_text(_cif61_clash.read_text(encoding="utf-8").replace(" 0.63 ", " 1.00 ").replace(" 1.80 ", " 3.50 "), encoding="utf-8")
        _r61_clean = _vmcg56(_cif61_clean, expected_ligand="DH2", min_ligand_heavy_atoms=5)
        assert _r61_clean["expected_ligand_occupancy_range"] == [1.0, 1.0]
        assert _r61_clean["partial_occupancy_ligand_flag"] is False and _r61_clean["asu_steric_clash_lt_2_2A"] is False

        # Test 62: Phase 9+ CP-3 check_work_outputs gates (NBSP_UNICODE_LEAK in keys & values, CONCORDANCE_GATE_POLARITY_BUG, NON_BASIC_PKA_BASE_MISMATCH)
        _bad_cp3_payload = dict(_ok_p9_payload)
        _bad_cp3_payload["nbsp_table"] = {"Triton\u00a0X-100": "value\u00a0with_nbsp"}
        _bad_cp3_payload["bad_concordance_block"] = {
            "ponpc_degs_spearman_r": 0.357,
            "ponpc_degs_spearman_p": 0.0864,
            "ponpc_degs_same_sign_pct": 29.17,
            "concordance_gate_passed": True,
        }
        _bad_cp3_payload["bad_medchem_block"] = {"non_basic_pka_warning": "NON_BASIC_MOLECULE_PKA_BASE_MISMATCH: Mavoglurant"}
        _wwj35(_p9_out / "cp3_p9_gates_test.json", _bad_cp3_payload, script="03_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r62_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r62_bad["passed"]
        assert sum(1 for e in _r62_bad["errors"] if "NBSP_UNICODE_LEAK" in e) >= 2, _r62_bad["errors"]
        assert any("CONCORDANCE_GATE_POLARITY_BUG" in e for e in _r62_bad["errors"]), _r62_bad["errors"]
        assert any("NON_BASIC_PKA_BASE_MISMATCH" in e for e in _r62_bad["errors"]), _r62_bad["errors"]

        _ok_cp3_payload = dict(_ok_p9_payload)
        _ok_cp3_payload["clean_table"] = {"Triton X-100": "clean value"}
        _ok_cp3_payload["clean_concordance_block"] = {
            "ponpc_degs_spearman_r": 0.357,
            "ponpc_degs_spearman_p": 0.0864,
            "ponpc_degs_same_sign_pct": 29.17,
            "concordance_gate_passed": False,
        }
        _ok_cp3_payload["clean_medchem_block"] = {"non_basic_pka_warning": None}
        _wwj35(_p9_out / "cp3_p9_gates_test.json", _ok_cp3_payload, script="03_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r62_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r62_ok["passed"], f"Phase 9+ CP-3 clean gate fixture failed: {_r62_ok}"

        # Test 63: CP-4 retrospective code gates — io_guards.require_hit(False) fail-loud (preserving numeric 0/0.0),
        #          public_apis.normalize_scientific_punctuation (Lancet interpunct 0·49 & U+2212 minus),
        #          and Phase 9+ check_work_outputs PROSE_NONE_INTERPOLATION_LEAK guard
        from carbon_als.io_guards import require_hit as _rh63
        from carbon_als.public_apis import normalize_scientific_punctuation as _nsp63

        try:
            _rh63(False, "cond_must_fail")
            raise AssertionError("Expected LookupError(REQUIRED_LOOKUP_FALSE) on require_hit(False)")
        except LookupError as _e63:
            assert "REQUIRED_LOOKUP_FALSE" in str(_e63)
        assert _rh63(0, "zero_int_ok") == 0 and _rh63(0.0, "zero_float_ok") == 0.0 and _rh63(True, "true_ok") is True

        assert _nsp63("ALSFRS-R \u221212\u00b76 vs \u221213\u00b74, p=0\u00b749\u00a0(A \u00b7 B)") == "ALSFRS-R -12.6 vs -13.4, p=0.49 (A \u00b7 B)"

        _bad_cp4_payload = dict(_ok_cp3_payload)
        _bad_cp4_payload["bad_none_prose"] = "Trial (PMID:41593242, p=None) & arm (DRR=None)"
        _wwj35(_p9_out / "cp4_p9_gates_test.json", _bad_cp4_payload, script="04_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r63_bad = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert not _r63_bad["passed"] and any("PROSE_NONE_INTERPOLATION_LEAK" in e for e in _r63_bad["errors"]), _r63_bad["errors"]

        _ok_cp4_payload = dict(_ok_cp3_payload)
        _ok_cp4_payload["clean_prose"] = "Trial (PMID:41593242, p=0.49) & arm (DRR=1.06)"
        _wwj35(_p9_out / "cp4_p9_gates_test.json", _ok_cp4_payload, script="04_p9.py", controls_passed=True, contradictions_and_exclusions=_good_led)
        _r63_ok = _cwo.audit_work_outputs(_tr35, scope="active", strict_mtime=False)
        assert _r63_ok["passed"], f"Phase 9+ CP-4 clean gate fixture failed: {_r63_ok}"

    # 59. Pineda 2024 DS003_PB global 20-level cell_type_index guard (Micro=12, Oligo=15, T_Cell=19; prevents per-file np.arange drift)
    if _has_ds("DS003_PB"):
        from carbon_als.loaders import load_pineda2024_pseudobulk as _lp_pb
        _pin_mic = _lp_pb("BA4", "Micro", ["P2RY12", "C1QA", "RBFOX3", "MBP"], min_nuclei=10)
        _pin_df = _pin_mic["donor_df"]
        assert len(_pin_df) >= 25, f"Expected >=25 BA4 Micro donors in DS003_PB, got {len(_pin_df)}"
        assert float(_pin_df["P2RY12"].mean()) > float(_pin_df["RBFOX3"].mean()) + 3.0, (
            f"BA4 Micro canonical marker check failed: P2RY12={_pin_df['P2RY12'].mean():.2f}, RBFOX3={_pin_df['RBFOX3'].mean():.2f}"
        )

    # 64. Promoted Cross-Surface Numeric-Drift Guard & Signed-Stat/Denom Concordance (scripts/phase4_gates.py)
    import csv as _csv64
    import phase4_gates as _p4g64

    _reg64 = ROOT / "registries"
    _load64 = lambda fn: list(_csv64.DictReader((_reg64 / fn).open("r", encoding="utf-8", newline="")))
    _port64 = _load64("phase4_unified_portfolio.csv")
    _cis64 = _load64("phase4_unified_cis_intervals.csv")
    _upd64 = _load64("living_evidence_updates.csv")
    _ds64 = _load64("datasets_manifest.csv")
    _run64 = _load64("analysis_runs.csv")
    _docs64 = (ROOT / "reports" / "github_pages" / "docs") if (ROOT / "reports" / "github_pages" / "docs" / "index.html").is_file() else (ROOT / "docs")
    _idx64 = (_docs64 / "index.html").read_text(encoding="utf-8")
    _monos64 = {p.stem: p.read_text(encoding="utf-8") for p in sorted((_docs64 / "monographs").glob("EALS-*.html"))}
    _synth64_fp = ROOT / "reports" / "CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md"
    _synth64 = _synth64_fp.read_text(encoding="utf-8") if _synth64_fp.is_file() else None
    _live64 = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64, cis_rows=_cis64, upd_rows=_upd64, ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_live", synth_text=_synth64,
    )
    assert not _live64, f"Test 64 live cross-surface numeric-drift guard failed: {_live64[:5]}"

    # Synthetic 7-check mutation stress test (rank, hurdle, stale denom, update count, monograph title rank, sign inversion, panel denom)
    _port64_rk = [dict(r, unified_rank="23") if r["accession_id"] == "EALS-056" else r for r in _port64]
    _e64_rk = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64_rk, cis_rows=_cis64, upd_rows=_upd64, ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_rk", synth_text=None,
    )
    assert any("NON_CONTIGUOUS_CSV_RANKS" in e for e in _e64_rk) and any("RANK_DRIFT[EALS-056]" in e for e in _e64_rk), _e64_rk

    _port64_h = [dict(r, unsolved_hurdle_count="99") if r["accession_id"] == "EALS-056" else r for r in _port64]
    _e64_h = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64_h, cis_rows=_cis64, upd_rows=_upd64, ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_h", synth_text=None,
    )
    assert any("HURDLE_DRIFT[EALS-056]" in e for e in _e64_h), _e64_h

    _e64_st = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64, cis_rows=_cis64, upd_rows=_upd64, ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_st",
        synth_text=(_synth64 or "") + "\nInjected stale rank #24/55.\n",
    )
    assert any("STALE_RANK_DENOM[SYNTHESIS_MD]" in e for e in _e64_st), _e64_st

    _e64_u = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64, cis_rows=_cis64, upd_rows=_upd64[:-1], ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_u", synth_text=None,
    )
    assert any("COUNT_DRIFT[updates_csv_vs_DATA_UPDATES]" in e for e in _e64_u), _e64_u

    _monos64_bad = dict(_monos64)
    _monos64_bad["EALS-001"] = _monos64_bad["EALS-001"].replace("<title>", "<title>BAD_RANK ", 1).replace("#1 ", "#99 ", 1)
    _e64_m = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64, cis_rows=_cis64, upd_rows=_upd64, ds_rows=_ds64, run_rows=_run64,
        idx_html=_idx64, monograph_htmls=_monos64_bad, lbl="test64_m", synth_text=None,
    )
    assert any("MONOGRAPH_RANK_MISMATCH[EALS-001]" in e for e in _e64_m), _e64_m

    _e64_sgn = _p4g64.check_signed_stat_and_denom_concordance(
        "MTC_L5 SCFD1 log2FC=-0.425; 0/55 genes passed; second log2FC=+0.425 and log2FC=-0.425.",
        [
            {"label": "SCFD1_sign", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": 0.425},
            {"label": "Visium_denom", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+genes\s+passed", "expected_num": 0, "expected_den": 70},
            {"label": "Bad_kind", "kind": "float_typo", "regex": r"(\d+)", "expected": 1},
            {"label": "NaN_spec", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": float("nan")},
        ],
    )
    assert any("SIGN_INVERSION[SCFD1_sign]" in e for e in _e64_sgn)
    assert any("DENOM_OR_COUNT_DRIFT[Visium_denom]" in e for e in _e64_sgn)
    assert any("UNKNOWN_KIND[Bad_kind]" in e for e in _e64_sgn)
    assert any("INVALID_ANCHOR_SPEC[NaN_spec]" in e for e in _e64_sgn)
    # Second-occurrence drift caught via finditer (even when 1st match is clean)
    _e64_dup_occ = _p4g64.check_signed_stat_and_denom_concordance(
        "first beta=+0.425 and second beta=-0.425",
        [{"label": "dup_beta", "kind": "signed_float", "regex": r"beta=([+-]?\d+\.\d+)", "expected": 0.425}],
    )
    assert any("SIGN_INVERSION[dup_beta]" in e for e in _e64_dup_occ), _e64_dup_occ
    # Unexpanded DS### token caught in rendered prose + ID-set drift & duplicate ID caught
    _idx64_ds = _idx64.replace("Barretto 2026", "NYGC DS051", 1) if "Barretto 2026" in _idx64 else _idx64
    if "NYGC DS051" in _idx64_ds:
        _e64_ds = _p4g64.check_rendered_prose_and_tier4_integrity(_idx64_ds, "test64_ds")
        assert any("DS051" in e for e in _e64_ds), _e64_ds
    _e64_idset = _p4g64.check_cross_surface_numeric_drift(
        port_rows=_port64, cis_rows=_cis64,
        upd_rows=[dict(r, update_id="UPD-FAKE-99") if i == 0 else r for i, r in enumerate(_upd64)],
        ds_rows=_ds64, run_rows=_run64, idx_html=_idx64, monograph_htmls=_monos64, lbl="test64_idset", synth_text=None,
    )
    assert any("ID_SET_DRIFT[DATA_UPDATES_ids]" in e for e in _e64_idset), _e64_idset
    # Unit-regex corruption guard (A3SS->Å³SS) + boundary-safe polish_evergreen_prose check
    import sys as _sys64
    _p4_scripts = str(ROOT / "work" / "phase4_final_synthesis" / "scripts")
    if _p4_scripts not in _sys64.path:
        _sys64.path.insert(0, _p4_scripts)
    from _public_taxonomy import polish_evergreen_prose as _pep64
    _pep_out = _pep64("Intron-26 cryptic A3SS extension; TDP-43 A315T; cavity 201.2 A3 and 170.9 A^3.")
    assert "A3SS" in _pep_out and "A315T" in _pep_out and "Å³SS" not in _pep_out and "Å³15T" not in _pep_out, _pep_out
    assert "201.2 Å³" in _pep_out and "170.9 Å³" in _pep_out, _pep_out
    _idx64_unit = _idx64.replace("Intron-26 cryptic A3SS", "Intron-26 cryptic \\u00c5\\u00b3SS", 1) if "Intron-26 cryptic A3SS" in _idx64 else _idx64.replace("Barretto 2026", "cryptic \\u00c5\\u00b3SS", 1)
    _e64_unit = _p4g64.check_rendered_prose_and_tier4_integrity(_idx64_unit, "test64_unit")
    assert any("corrupted unit-symbol" in e for e in _e64_unit), _e64_unit

    assert not _p4g64.check_signed_stat_and_denom_concordance(
        "MTC_L5 SCFD1 log2FC=+0.020; 0/70 genes passed; N=1,362 donors.",
        [
            {"label": "SCFD1_ok", "kind": "signed_float", "regex": r"log2FC=([+-]?\d+\.\d+)", "expected": 0.020},
            {"label": "Visium_ok", "kind": "fraction", "regex": r"(\d+)/(\d+)\s+genes\s+passed", "expected_num": 0, "expected_den": 70},
            {"label": "Comma_int_ok", "kind": "exact_int", "regex": r"N=([0-9,]+)\s+donors", "expected": 1362},
        ],
    )

    # 65. Wave 0 (CP-0) retrospective helpers & Phase 10+ check_work_outputs guards:
    #     assert_ctgov_program_concordance, compute_lock_delta_vs_baseline,
    #     PROGRAM_LABEL_MISMATCH_UNRESOLVED, and ERRATUM_PMID_UNLOCKED.
    import json as _json65
    import tempfile as _tf65
    from carbon_als.public_apis import assert_ctgov_program_concordance as _acpc65, compute_lock_delta_vs_baseline as _cldb65
    import scripts.check_work_outputs as _cwo65

    _norm65 = {
        "nct_id": "NCT05842941",
        "title": "HEALEY ALS Platform Trial - Regimen G DNL343",
        "interventions": ["DNL343", "Matching Placebo"],
    }
    _ok65 = _acpc65("DNL343 (HEALEY Reg G)", r"DNL343|Regimen\s+G", _norm65, fail_loud=True)
    assert _ok65["concordant"] is True and _ok65["matched_token"] is not None, _ok65
    _bad65 = _acpc65("SPG302", r"SPG302|Tazbentetol", _norm65, fail_loud=False)
    assert _bad65["concordant"] is False, _bad65
    try:
        _acpc65("SPG302", r"SPG302|Tazbentetol", _norm65, fail_loud=True)
        raise AssertionError("Expected CTGOV_PROGRAM_LABEL_MISMATCH ValueError")
    except ValueError as _exc65:
        assert "CTGOV_PROGRAM_LABEL_MISMATCH" in str(_exc65), _exc65

    _base_lk65 = {
        "pmids": {"11111111": {"title": "A", "journal": "J"}},
        "dois": {"10.1000/a": {"title": "A"}},
        "ncts": {"NCT00000001": {"title": "T1", "status": "COMPLETED"}},
        "banned_mismatched_ids": ["PMID:90000001"],
    }
    _cur_lk65 = {
        "pmids": {"11111111": {"title": "A", "journal": "J"}, "22222222": {"title": "Err", "journal": "J"}},
        "dois": {"10.1000/a": {"title": "A"}, "10.1000/b": {"title": "B"}},
        "ncts": {
            "NCT00000001": {"title": "T1", "status": "COMPLETED", "overall_status": "COMPLETED", "has_results": False},
            "NCT00000002": {"title": "T2", "status": "RECRUITING", "overall_status": "RECRUITING", "has_results": False},
        },
        "banned_mismatched_ids": ["PMID:90000001", "PMID:90000002"],
    }
    _dl65 = _cldb65(_cur_lk65, _base_lk65)
    assert _dl65["added_pmids"] == 1 and _dl65["added_dois"] == 1 and _dl65["added_ncts"] == 1 and _dl65["added_banned"] == 1, _dl65
    assert _dl65["legacy_ncts_backfilled"] == 1 and _dl65["before_nct_gaps"]["missing_overall_status"] == 1 and _dl65["after_nct_gaps"]["missing_overall_status"] == 0, _dl65

    with _tf65.TemporaryDirectory() as _td65:
        _r65 = Path(_td65)
        (_r65 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r65 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_cur_lk65), encoding="utf-8")
        _out65 = _r65 / "work" / "phase10_v25" / "outputs" / "t65_test.json"
        _out65.parent.mkdir(parents=True, exist_ok=True)
        _base_doc65 = {
            "_meta": {"script": "t65.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 1},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t65",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {"A": {"pmid": "11111111", "title": "A", "journal": "J"}},
            "status_digest": {"a": 1, "b": 2, "c": 3, "n_program_label_mismatches": 0},
            "sanity_checks": {"pmids_with_errata": {"11111111": ["22222222"]}},
            "catalyst_trial_queue": [{"nct_id": "NCT00000001", "program": "T1", "program_label_concordant": True}],
            "contradictions_and_exclusions": {
                "adjusted_nulls": [],
                "opposite_or_companion_arms": [],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo"],
                "confounding_notes": [],
            },
        }
        _out65.write_text(_json65.dumps(_base_doc65), encoding="utf-8")
        _rep65_ok = _cwo65.audit_work_outputs(_r65, scope="active")
        assert _rep65_ok["passed"], _rep65_ok["errors"]

        # Mutate to inject unresolved label mismatch + unlocked erratum PMID
        _bad_doc65 = _json65.loads(_json65.dumps(_base_doc65))
        _bad_doc65["status_digest"]["n_program_label_mismatches"] = 1
        _bad_doc65["catalyst_trial_queue"][0]["program_label_concordant"] = False
        _bad_doc65["sanity_checks"]["pmids_with_errata"]["11111111"] = ["33333333"]
        _out65.write_text(_json65.dumps(_bad_doc65), encoding="utf-8")
        _rep65_bad = _cwo65.audit_work_outputs(_r65, scope="active")
        assert not _rep65_bad["passed"], "Expected Phase 10+ guards to fail on bad fixture"
        assert any("PROGRAM_LABEL_MISMATCH_UNRESOLVED" in e for e in _rep65_bad["errors"]), _rep65_bad["errors"]
        assert any("ERRATUM_PMID_UNLOCKED" in e for e in _rep65_bad["errors"]), _rep65_bad["errors"]

    # 66. Wave 1 (CP-1) retrospective helpers & Phase 10+ check_work_outputs guards:
    #     verify_xml_substrings entity+tag whitespace collapse, rank_top_percentile, compute_mde_80,
    #     EMPTY_ADVERSARIAL_BUCKET, ALL_FALSE_BOOLEAN_JOIN_COL (+ *_expected_all_false exemption),
    #     EXACT_ZERO_PVAL_FIELD (bare correlation p=0.0 & p_kruskal=0.0), and LARGE_NUMERIC_VIF_SENTINEL.
    from carbon_als.io_guards import (
        compute_mde_80 as _mde66,
        rank_top_percentile as _rtp66,
        verify_xml_substrings as _vxs66,
    )

    assert _rtp66(1, 100) == 1.0 and _rtp66(4571, 16736) == 27.31, (_rtp66(1, 100), _rtp66(4571, 16736))
    try:
        _rtp66(0, 100)
        raise AssertionError("Expected INVALID_RANK_PERCENTILE_ARGS")
    except ValueError as _exc66a:
        assert "INVALID_RANK_PERCENTILE_ARGS" in str(_exc66a)
    assert _mde66(None) is None and abs((_mde66(1.0) or 0.0) - 2.8016) < 1e-4

    with _tf65.TemporaryDirectory() as _td66:
        _r66 = Path(_td66)
        _xml66 = _r66 / "sample.xml"
        _xml66.write_text(
            "<p>recalculated Mann-Whitney U-test&#160;<italic>P</italic>&#x2009;values by combining methylation levels</p>",
            encoding="utf-8",
        )
        _xv66 = _vxs66(_xml66, {"cpg_pool": r"recalculated Mann-Whitney U-test P values by combining"})
        assert _xv66["checks"]["cpg_pool"]["n_hits"] == 1, _xv66

        (_r66 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r66 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_cur_lk65), encoding="utf-8")
        _out66 = _r66 / "work" / "phase10_v25" / "outputs" / "cp1_test66.json"
        _out66.parent.mkdir(parents=True, exist_ok=True)
        _clean66 = {
            "_meta": {"script": "01_test66.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 10},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t66",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {"A": {"pmid": "11111111", "title": "A", "journal": "J"}},
            "status_digest": {"a": 1, "b": 2, "c": 3},
            "sanity_checks": {"ok": True},
            "panel_rows": [
                {"gene": f"G{i}", "muscle_detected": (i == 0), "neg_hit_expected_all_false": False}
                for i in range(5)
            ],
            "corr_check": {"rho": 0.42, "p": 0.012, "p_kruskal": 0.031},
            "vif_check": {"status": "BLOCKED_HIGH_VIF", "max_vif": None, "vif_infinite_flag": True, "beta": None, "p_value": None},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["null_a"],
                "opposite_or_companion_arms": ["arm_b"],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo_downgrade"],
                "confounding_notes": [],
            },
        }
        _out66.write_text(_json65.dumps(_clean66), encoding="utf-8")
        _rep66_ok = _cwo65.audit_work_outputs(_r66, scope="active")
        assert _rep66_ok["passed"], _rep66_ok["errors"]

        # Mutate to trigger all 4 new Phase 10+ Wave-1 guards
        _bad66 = _json65.loads(_json65.dumps(_clean66))
        _bad66["contradictions_and_exclusions"]["adjusted_nulls"] = []
        _bad66["contradictions_and_exclusions"]["opposite_or_companion_arms"] = []
        for _row66 in _bad66["panel_rows"]:
            _row66["muscle_detected"] = False
        _bad66["corr_check"] = {"rho": 1.0, "p": 0.0, "p_kruskal": 0.0}
        _bad66["vif_check"] = {"status": "BLOCKED_HIGH_VIF", "max_vif": 999999.0, "beta": None, "p_value": None}
        _out66.write_text(_json65.dumps(_bad66), encoding="utf-8")
        _rep66_bad = _cwo65.audit_work_outputs(_r66, scope="active")
        assert not _rep66_bad["passed"], "Expected Phase 10+ Wave-1 guards to fail"
        for _tag66 in ("EMPTY_ADVERSARIAL_BUCKET", "ALL_FALSE_BOOLEAN_JOIN_COL", "EXACT_ZERO_PVAL_FIELD", "LARGE_NUMERIC_VIF_SENTINEL"):
            assert any(_tag66 in e for e in _rep66_bad["errors"]), f"Missing {_tag66} in {_rep66_bad['errors']}"
        assert not any("neg_hit_expected_all_false" in e for e in _rep66_bad["errors"]), _rep66_bad["errors"]

    # 67. Wave 2 (CP-2) retrospective helpers & Phase 10+ check_work_outputs guards:
    #     cojo_condition_summary_stats (monotonic SE inflation + unit-diagonal partial LD),
    #     nyholt_meff_ddof1 (rho=1 -> 1.0, I_k -> k), verify_xml_substrings (file_bytes + xml_scope),
    #     COJO_CONDITIONAL_SE_SHRINKAGE, ALPHAGENOME_CLAMPED_ZERO_MISSING_SIGNED_RANGE,
    #     XML_ABSTRACT_STUB_CLAIMED_FULLTEXT, and STATUS_DIGEST_WORKFLOW_TOKEN_LEAK.
    from carbon_als.io_guards import (
        cojo_condition_summary_stats as _cojo67,
        nyholt_meff_ddof1 as _nyh67,
        verify_xml_substrings as _vxs67,
    )

    assert abs(_nyh67(np.ones((4, 4), dtype=np.float64)) - 1.0) < 1e-9
    assert abs(_nyh67(np.eye(4, dtype=np.float64)) - 4.0) < 1e-9
    _m_half = np.full((3, 3), 0.5, dtype=np.float64)
    np.fill_diagonal(_m_half, 1.0)
    assert 1.0 < _nyh67(_m_half) < 3.0

    _cojo_res67 = _cojo67(
        bx=[0.4, 0.3],
        by=[0.10, 0.08],
        sy=[0.02, 0.02],
        R_sub=[[1.0, 0.2], [0.2, 1.0]],
        R_ic=[[0.7], [0.1]],
        R_cc=[[1.0]],
        z_vec=[5.0],
    )
    assert _cojo_res67["se_fe"] > _cojo_res67["unconditioned_se_fe"], _cojo_res67
    assert _cojo_res67["max_se_inflation_factor"] > 1.3, _cojo_res67

    with _tf65.TemporaryDirectory() as _td67:
        _r67 = Path(_td67)
        _stub_xml67 = _r67 / "PMC_stub.xml"
        _stub_xml67.write_text("<article><abstract><p>scAAV TLR9 abstract only</p></abstract></article>", encoding="utf-8")
        _xv_stub67 = _vxs67(_stub_xml67, {"tlr9": r"TLR9"})
        assert _xv_stub67["xml_scope"] == "ABSTRACT_STUB_XML" and _xv_stub67["has_body_tag"] is False and _xv_stub67["file_bytes"] == _xv_stub67["bytes"], _xv_stub67

        _ft_xml67 = _r67 / "PMC_full.xml"
        _ft_xml67.write_text("<article><body><p>full text TLR9 " + ("word " * 3500) + "</p></body></article>", encoding="utf-8")
        _xv_ft67 = _vxs67(_ft_xml67, {"tlr9": r"TLR9"})
        assert _xv_ft67["xml_scope"] == "FULLTEXT_PMC_XML" and _xv_ft67["has_body_tag"] is True and _xv_ft67["file_bytes"] >= 15000, _xv_ft67

        (_r67 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r67 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_cur_lk65), encoding="utf-8")
        _out67 = _r67 / "work" / "phase10_v25" / "outputs" / "cp2_test67.json"
        _out67.parent.mkdir(parents=True, exist_ok=True)
        _clean67 = {
            "_meta": {"script": "02_test67.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 10},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t67",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {"A": {"pmid": "11111111", "title": "A", "journal": "J"}},
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "HEALEY Wave 2 clean biological digest with 1 full-text + 1 abstract-stub XML verified."},
            "sanity_checks": {"ok": True},
            "cojo_block": {
                "ld_adjusted_ivw_unconditioned": {"se_fe": 0.050},
                "ld_adjusted_ivw_cond_BAG6": {"se_fe": 0.068},
            },
            "ag_window": {
                "worst_canonical_rel_pct": 0.0,
                "tile_signed_rel_pct_range": [0.05, 1.02],
                "wt_safety_pass_lt_5pct": True,
            },
            "stub_xml": _xv_stub67,
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["null_a"],
                "opposite_or_companion_arms": ["arm_b"],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo_downgrade"],
                "confounding_notes": [],
            },
        }
        _out67.write_text(_json65.dumps(_clean67), encoding="utf-8")
        _rep67_ok = _cwo65.audit_work_outputs(_r67, scope="active")
        assert _rep67_ok["passed"], _rep67_ok["errors"]

        # Mutate to trigger all 4 new Phase 10+ Wave-2 guards
        _bad67 = _json65.loads(_json65.dumps(_clean67))
        _bad67["status_digest"]["summary"] = "CP-2 Wave 2 v2 remediation full-text verified after cold-audit."
        _bad67["cojo_block"]["ld_adjusted_ivw_cond_BAG6"]["se_fe"] = 0.032  # shrunk below unconditioned 0.050!
        del _bad67["ag_window"]["tile_signed_rel_pct_range"]
        _bad67["stub_xml"]["claimed_fulltext"] = True
        _out67.write_text(_json65.dumps(_bad67), encoding="utf-8")
        _rep67_bad = _cwo65.audit_work_outputs(_r67, scope="active")
        assert not _rep67_bad["passed"], "Expected Phase 10+ Wave-2 guards to fail"
        for _tag67 in (
            "COJO_CONDITIONAL_SE_SHRINKAGE",
            "ALPHAGENOME_CLAMPED_ZERO_MISSING_SIGNED_RANGE",
            "XML_ABSTRACT_STUB_CLAIMED_FULLTEXT",
            "STATUS_DIGEST_WORKFLOW_TOKEN_LEAK",
        ):
            assert any(_tag67 in e for e in _rep67_bad["errors"]), f"Missing {_tag67} in {_rep67_bad['errors']}"

    # 68. Wave 3A (CP-3A) retrospective helpers & Phase 10+ check_work_outputs guards:
    #     verify_xml_substrings conjunctive claim-parity groups, classify_mouse_lethality_tier
    #     (negation-safe \bcomplete penetrance\b vs "incomplete penetrance"), filter_adverse_safety_liabilities
    #     (ToxCast GO tag filter), score_gene_liability_5dim (human-only Dim 4 + GoF rubric_mode),
    #     parse_mmcif_organisms (loop_ + key-value, zero '_'-tag leaks), select_primary_ligand_instance
    #     (single-copy ASU selection + polar-vs-steric atom-pair chemistry), and Phase 10+ guards
    #     LITERAL_NAN_OR_NONE_STRING, HIGH_NULLNESS_SCORING_DIMENSION, and MMCIF_RAW_TAG_IN_ORGANISM.
    from carbon_als.io_guards import (
        classify_mouse_lethality_tier as _cmlt68,
        filter_adverse_safety_liabilities as _fasl68,
        score_gene_liability_5dim as _sgliab68,
        verify_xml_substrings as _vxs68,
    )
    from carbon_als.mmcif_parser import (
        AtomRecord as _AR68,
        ParsedMMCIF as _SD68,
        parse_mmcif_organisms as _pmo68,
        select_primary_ligand_instance as _spli68,
    )

    # (a) Negation-safe mammalian KO lethality tiering (prevents "complete penetrance" matching "incomplete penetrance")
    assert _cmlt68(12, ["preweaning lethality, incomplete penetrance"]) == (12, "INCOMPLETE_PENETRANCE_LETHAL")
    assert _cmlt68(12, ["embryonic lethality, complete penetrance"]) == (25, "COMPLETE_PENETRANCE_LETHAL")
    assert _cmlt68(12, ["abnormal motor neuron morphology"]) == (18, "SEVERE_ORGAN_OR_NEURO_KO")
    assert _cmlt68(12, []) == (0, "NO_CRITICAL_KO_PHENOTYPE")
    assert _cmlt68(0, []) == (None, "UNAVAILABLE")

    # (b) ToxCast generic GO-tag filter & modality-safe 5-dim gene-liability rubric
    _adv68, _nfilt68 = _fasl68([
        {"datasource": "ToxCast", "event": "regulation of catalytic activity"},
        {"datasource": "ClinPGx", "event": "hepatotoxicity"},
    ])
    assert _nfilt68 == 1 and len(_adv68) == 1 and _adv68[0]["event"] == "hepatotoxicity", (_adv68, _nfilt68)

    _gtex_high68 = {"brain_cortex_tpm": 80.0, "brain_spinal_cord_c1_tpm": 90.0, "liver_tpm": 60.0, "heart_left_ventricle_tpm": 55.0}
    _gtex_low68 = {"brain_cortex_tpm": 0.1, "brain_spinal_cord_c1_tpm": 0.1, "liver_tpm": 25.0, "heart_left_ventricle_tpm": 0.01}
    _rpl5_68 = _sgliab68(
        "RPL5",
        gnomad_rec={"pLI": 0.999, "LOEUF": 0.18, "mis_z": 4.2},
        gtex_rec=_gtex_high68,
        ot_rec={"ensembl_id": "ENSG00000122406", "n_mouse_phenotypes": 20, "key_mouse_phenotypes": ["embryonic lethality, complete penetrance"], "depmap_median_gene_effect": -1.4, "depmap_n_screens": 1000, "safety_liabilities": []},
        curated_human_on_target=(20, "T1", "Diamond-Blackfan anemia 6"),
    )
    _pcsk9_68 = _sgliab68(
        "PCSK9",
        gnomad_rec={"pLI": 0.0, "LOEUF": 1.15, "mis_z": 0.1},
        gtex_rec=_gtex_low68,
        ot_rec={"ensembl_id": "ENSG00000169174", "n_mouse_phenotypes": 15, "key_mouse_phenotypes": [], "depmap_median_gene_effect": 0.05, "depmap_n_screens": 1000, "safety_liabilities": []},
        curated_human_on_target=(0, "T1", "Human protective LoF"),
    )
    _gof68 = _sgliab68(
        "SYT13",
        gnomad_rec={"pLI": 0.1, "LOEUF": 0.72, "mis_z": 1.1},
        gtex_rec=_gtex_high68,
        ot_rec={"ensembl_id": "ENSG00000019505", "n_mouse_phenotypes": 5, "key_mouse_phenotypes": [], "depmap_median_gene_effect": 0.0, "depmap_n_screens": 1000, "safety_liabilities": [{"datasource": "ToxCast", "event": "regulation of catalytic activity"}]},
        modality="exogenous_gene_therapy_overexpression_GoF",
    )
    assert _rpl5_68["rubric_mode"] == "LOF_INHIBITION_RUBRIC" and (_rpl5_68["liability_score_0_100"] or 0.0) >= 90.0, _rpl5_68
    assert _pcsk9_68["rubric_mode"] == "LOF_INHIBITION_RUBRIC" and (_pcsk9_68["liability_score_0_100"] or 99.0) <= 10.0, _pcsk9_68
    assert _gof68["rubric_mode"] == "GOF_OR_REPLACEMENT_ASSESSMENT" and _gof68["liability_score_0_100"] is None, _gof68
    assert _gof68["dimensions"]["observed_on_target_effects"]["points"] is None and _gof68["dimensions"]["observed_on_target_effects"]["n_filtered_non_adverse_toxcast_go_tags"] == 1, _gof68

    # (c) Single-copy ASU primary ligand selection + polar H-bond vs non-polar steric clash chemistry
    _sd68 = _SD68(
        polymer_atoms=[
            _AR68("ATOM", "OH", "TYR", "A", 782, 0.0, 0.0, 0.0, 20.0, "O", 1.0),
            _AR68("ATOM", "CG", "PHE", "A", 620, 0.0, 3.6, 0.0, 20.0, "C", 1.0),
            _AR68("ATOM", "CA", "ALA", "B", 100, 50.0, 0.0, 0.0, 20.0, "C", 1.0),
        ],
        modified_polymer_atoms=[],
        ligand_atoms=[
            # Copy 1 on chain A: 2 polymer contacts <=4.5 A, closest polar O..O = 2.15 A
            _AR68("HETATM", "O2", "TSN", "A", 1201, 2.15, 0.0, 0.0, 18.0, "O", 1.0),
            _AR68("HETATM", "C1", "TSN", "A", 1201, 2.8, 0.8, 0.0, 18.0, "C", 1.0),
            # Copy 2 on chain B: 1 polymer contact <=4.5 A (should NOT be pooled with Copy 1)
            _AR68("HETATM", "O2", "TSN", "B", 1202, 53.0, 0.0, 0.0, 18.0, "O", 1.0),
            _AR68("HETATM", "C1", "TSN", "B", 1202, 54.0, 0.0, 0.0, 18.0, "C", 1.0),
        ],
    )
    _lig68 = _spli68(_sd68, "TSN", contact_cutoff_a=4.5, highlight_residues=[782])
    assert _lig68["primary_ligand_instance"] == "A:TSN1201" and _lig68["n_asu_ligand_copies"] == 2, _lig68
    assert _lig68["primary_copy_heavy_atoms"] == 2 and _lig68["asu_total_ligand_heavy_atoms"] == 4, _lig68
    assert _lig68["closest_atom_pair"]["is_polar_pair"] is True and "polar H-bond" in _lig68["closest_atom_pair"]["chemistry_note"], _lig68
    _sd68_clash = _SD68(
        polymer_atoms=[_AR68("ATOM", "CG", "PHE", "A", 620, 3.6, 0.0, 0.0, 20.0, "C", 1.0)],
        modified_polymer_atoms=[],
        ligand_atoms=[_AR68("HETATM", "C1", "TSN", "A", 1201, 2.2, 0.0, 0.0, 18.0, "C", 1.0)],
    )
    _lig68_clash = _spli68(_sd68_clash, "TSN", contact_cutoff_a=4.5)
    assert _lig68_clash["closest_atom_pair"]["is_polar_pair"] is False and "steric clash" in _lig68_clash["closest_atom_pair"]["chemistry_note"], _lig68_clash

    with _tf65.TemporaryDirectory() as _td68:
        _r68 = Path(_td68)
        # (d) loop_ mmCIF organism parser rejects '_'-prefixed column header tags
        _cif68 = _r68 / "chimera_loop.cif"
        _cif68.write_text(
            "data_TEST\nloop_\n"
            "_entity_src_gen.entity_id\n"
            "_entity_src_gen.pdbx_gene_src_scientific_name\n"
            "_entity_src_gen.pdbx_gene_src_ncbi_taxonomy_id\n"
            "1 'Escherichia coli' 562\n"
            "2 'Homo sapiens' 9606\n#\n",
            encoding="utf-8",
        )
        _orgs68 = _pmo68(_cif68)
        assert _orgs68 == ["Escherichia coli", "Homo sapiens"], _orgs68

        # (e) Conjunctive claim-parity XML verification catches swapped paper passing on a single leg
        _xml68 = _r68 / "swap.xml"
        _xml68.write_text("<article><body><p>Extracellular cyclophilin A MM218 in ALS mice " + ("txt " * 4000) + "</p></body></article>", encoding="utf-8")
        try:
            _vxs68(
                _xml68,
                {"mentions_BSG": r"\bBSG\b|\bCD147\b", "mentions_MCT1": r"\bMCT1\b", "mentions_cypa": r"cyclophilin A"},
                required_conjunctive_groups={"bsg_mct1_claim": ["mentions_BSG", "mentions_MCT1"]},
            )
            raise AssertionError("Expected XML_CONJUNCTIVE_CLAIM_PARITY_FAILED")
        except ValueError as _exc68:
            assert "XML_CONJUNCTIVE_CLAIM_PARITY_FAILED" in str(_exc68), _exc68
        _xv68_ok = _vxs68(
            _xml68,
            {"mentions_cypa": r"cyclophilin A", "mentions_mm218": r"\bMM218\b"},
            required_conjunctive_groups={"eppia_mm218_claim": ["mentions_cypa", "mentions_mm218"]},
        )
        assert _xv68_ok["conjunctive_claim_parity"]["eppia_mm218_claim"]["passed"] is True

        # (f) Phase 10+ Wave-3A check_work_outputs guards: clean pass vs mutated 3-tag fail
        (_r68 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r68 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_cur_lk65), encoding="utf-8")
        _out68 = _r68 / "work" / "phase10_v25" / "outputs" / "cp3a_test68.json"
        _out68.parent.mkdir(parents=True, exist_ok=True)
        _clean68 = {
            "_meta": {"script": "03_test68.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 10},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t68",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {"A": {"pmid": "11111111", "title": "A", "journal": "J"}},
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Clean biological digest."},
            "sanity_checks": {"ok": True},
            "pdb_audit": {"organisms_detected": ["Escherichia coli", "Homo sapiens"]},
            "gnomad_row": {"gene": "SBF1", "chromosome": "chr22"},
            "gene_liability_panel": [
                {"gene": f"G{i}", "dimensions": {"dim1": {"points": 15}, "dim3_gtex": {"points": 12}}}
                for i in range(5)
            ],
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["null_a"],
                "opposite_or_companion_arms": ["arm_b"],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo_downgrade"],
                "confounding_notes": [],
            },
        }
        _out68.write_text(_json65.dumps(_clean68), encoding="utf-8")
        _rep68_ok = _cwo65.audit_work_outputs(_r68, scope="active")
        assert _rep68_ok["passed"], _rep68_ok["errors"]

        _bad68 = _json65.loads(_json65.dumps(_clean68))
        _bad68["pdb_audit"]["organisms_detected"] = ["_entity_src_gen.pdbx_gene_src_ncbi_taxonomy_id"]
        _bad68["gnomad_row"]["chromosome"] = "nan"
        for _row68 in _bad68["gene_liability_panel"]:
            _row68["dimensions"]["dim3_gtex"]["points"] = None
        _out68.write_text(_json65.dumps(_bad68), encoding="utf-8")
        _rep68_bad = _cwo65.audit_work_outputs(_r68, scope="active")
        assert not _rep68_bad["passed"], "Expected Phase 10+ Wave-3A guards to fail"
        for _tag68 in (
            "LITERAL_NAN_OR_NONE_STRING",
            "HIGH_NULLNESS_SCORING_DIMENSION",
            "MMCIF_RAW_TAG_IN_ORGANISM",
        ):
            assert any(_tag68 in e for e in _rep68_bad["errors"]), f"Missing {_tag68} in {_rep68_bad['errors']}"

    # 69. Wave-3B (CP-3B) /learn helpers & Phase 10+/11+ guards: polarity-signed ballot evaluator,
    #     numeric concordance classifier, biosecurity cache writer, AST hardcoded ballot branch guard,
    #     exact-concordance drift mismatch, all-empty nested dict column, citation pubdate/DOI/orphan
    #     completeness, and widened identifier=None prose interpolation guard.
    from carbon_als.io_guards import (
        classify_numeric_concordance as _cnc69,
        evaluate_candidate_ballot_row as _ecbr69,
        write_safe_cache_json as _wscj69,
    )

    # (a) Symmetric, polarity-signed candidate ballot evaluator
    _bal_down_inh = _ecbr69(
        candidate="DEMO_INH",
        modality="small_molecule_inhibition",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.45,
        cns_p=1.0e-4,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_down_inh["gates"]["human_cns_pathology_consistent"] is False and _bal_down_inh["eligible"] is False, _bal_down_inh

    _bal_up_inh = _ecbr69(
        candidate="DEMO_INH_UP",
        modality="small_molecule_inhibition",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=0.45,
        cns_p=1.0e-4,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_up_inh["eligible"] is True and _bal_up_inh["rubric_mode"] == "LOF_INHIBITION_RUBRIC", _bal_up_inh

    _bal_rep_no_hurdle = _ecbr69(
        candidate="DEMO_REP",
        modality="gene_replacement_restoration",
        gwas_p=2.65e-11,
        urv_p=0.00169,
        urv_same_direction=True,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.32,
        cns_p=2.0e-5,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
        open_flip_side_hurdles=[],
    )
    assert _bal_rep_no_hurdle["eligible"] is False and "gof_or_replacement_missing_open_flip_side_hurdles" in _bal_rep_no_hurdle["failed_gates"], _bal_rep_no_hurdle

    _bal_rep_ok = _ecbr69(
        candidate="DEMO_REP",
        modality="gene_replacement_restoration",
        gwas_p=2.65e-11,
        urv_p=0.00169,
        urv_same_direction=True,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.32,
        cns_p=2.0e-5,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
        open_flip_side_hurdles=["AR_CILIOPATHY_DOSAGE_CEILING"],
    )
    assert _bal_rep_ok["eligible"] is True and _bal_rep_ok["rubric_mode"] == "GOF_OR_REPLACEMENT_ASSESSMENT", _bal_rep_ok

    # (b) Cross-release numeric concordance classifier
    assert _cnc69(1.91, 1.8982)["concordance_class"] == "EXACT_OR_WITHIN_5PCT"
    assert _cnc69(1.50, 1.36)["concordance_class"] == "MINOR_RELEASE_DRIFT"
    _c_shift = _cnc69(1.50, 1.0356)
    assert _c_shift["concordance_class"] == "MATERIAL_RELEASE_SHIFT" and _c_shift["rel_diff_pct"] == -30.96, _c_shift

    with _tf65.TemporaryDirectory() as _td69:
        _r69 = Path(_td69)
        # (c) Biosecurity-guarded cache JSON writer blocks >=15-nt oligos before disk flush
        _bad_cache69 = _r69 / "work" / "phase11_test69" / "cache" / "bad_cache.json"
        try:
            _wscj69(_bad_cache69, {"sgrna_row": "ACGTACGTACGTACGTACGT"})
            raise AssertionError("Expected BIOSECURITY_GUARD_CACHE_TRIGGERED")
        except AssertionError as _exc69:
            assert "BIOSECURITY_GUARD_CACHE_TRIGGERED" in str(_exc69), _exc69
        assert not _bad_cache69.exists(), "Biosecurity-blocked cache must not be written to disk"
        _ok_cache69 = _wscj69(_r69 / "work" / "phase11_test69" / "cache" / "ok_cache.json", {"headers": ["Gene", "log2FC"]})
        assert _ok_cache69.is_file()

        # (d) Phase 10+/11+ Wave-3B check_work_outputs guards: clean pass vs mutated 7-tag fail
        (_r69 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk69 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk69.setdefault("pmids", {})["22222222"] = {"title": "Ref2", "journal": "Nat Genet", "pubdate": "2026 Jan", "first_author": "Alpha A"}
        _lk69["pmids"]["99999999"] = {"title": "Orphan", "journal": "Cell", "pubdate": "2025 May", "first_author": "OrphanAuthor X"}
        _lk69.setdefault("dois", {})["10.1016/j.demo.2025.0001"] = {"title": "Abstract1", "first_author": "Fung I", "year": "2025", "journal": "Immunobiology"}
        (_r69 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk69), encoding="utf-8")

        _scr69 = _r69 / "work" / "phase11_test69" / "scripts" / "01_test69.py"
        _scr69.parent.mkdir(parents=True, exist_ok=True)
        _scr69.write_text(
            "def build_ballot_rows(rows):\n"
            "    return [r for r in rows if r.get('gwas_p', 1.0) <= 5e-8]\n",
            encoding="utf-8",
        )
        _out69 = _r69 / "work" / "phase11_test69" / "outputs" / "cp1_test69.json"
        _out69.parent.mkdir(parents=True, exist_ok=True)
        _clean69 = {
            "_meta": {"script": "01_test69.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 10},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t69",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:22222222": {"pmid": "22222222", "title": "Ref2", "journal": "Nat Genet", "pubdate": "2026 Jan", "first_author": "Alpha A"},
                "DOI:10.1016/j.demo.2025.0001": {"doi": "10.1016/j.demo.2025.0001", "title": "Abstract1", "first_author": "Fung I", "year": "2025", "journal": "Immunobiology"},
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Alpha et al. (PMID:22222222) and Fung (10.1016/j.demo.2025.0001) clean biological summary."},
            "sanity_checks": {"ok": True},
            "orphan_table": [
                {"gene": f"G{i}", "gtex_concordance_note": "MATERIAL_RELEASE_SHIFT (-31.0%)", "rel_diff_pct": -31.0, "snrna_summary": {"pineda": 1.2}}
                for i in range(4)
            ],
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["null_a"],
                "opposite_or_companion_arms": ["arm_b"],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo_downgrade"],
                "confounding_notes": [],
            },
        }
        _out69.write_text(_json65.dumps(_clean69), encoding="utf-8")
        _rep69_ok = _cwo65.audit_work_outputs(_r69, scope="active")
        assert _rep69_ok["passed"], _rep69_ok["errors"]

        # Mutate script + JSON to verify all 7 Wave-3B guard tags trigger deterministically
        _scr69.write_text(
            "def build_ballot_rows(rows):\n"
            "    return [r for r in rows if r['gene'] != 'EHMT2' and (lambda g: g == 'CFAP410')(r['gene'])]\n",
            encoding="utf-8",
        )
        _bad69 = _json65.loads(_json65.dumps(_clean69))
        _bad69["orphan_table"][0]["gtex_concordance_note"] = "EXACT (-31.0%)"
        _bad69["orphan_table"][1]["gtex_concordance_note"] = "CSV BA9=None vs v10=12.4"
        for _r_e in _bad69["orphan_table"]:
            _r_e["snrna_summary"] = {}
        _bad69["citations_verified"]["PMID:22222222"]["pubdate"] = None
        _bad69["citations_verified"]["DOI:10.1016/j.demo.2025.0001"]["first_author"] = None
        _bad69["citations_verified"]["PMID:99999999"] = {"pmid": "99999999", "title": "Orphan", "journal": "Cell", "pubdate": "2025 May", "first_author": "OrphanAuthor X"}
        _out69.write_text(_json65.dumps(_bad69), encoding="utf-8")
        _rep69_bad = _cwo65.audit_work_outputs(_r69, scope="active")
        assert not _rep69_bad["passed"], "Expected Phase 10+/11+ Wave-3B guards to fail"
        for _tag69 in (
            "HARDCODED_CANDIDATE_BALLOT_BRANCH",
            "CONCORDANCE_LABEL_DRIFT_MISMATCH",
            "ALL_EMPTY_NESTED_DICT_COLUMN",
            "CITATION_MISSING_PUBDATE",
            "CITATION_DOI_INCOMPLETE_METADATA",
            "UNCITED_ORPHAN_CITATION",
            "PROSE_NONE_INTERPOLATION_LEAK",
        ):
            assert any(_tag69 in e for e in _rep69_bad["errors"]), f"Missing {_tag69} in {_rep69_bad['errors']}"

    # 70. ExploreALS v2.5.0 governance gates: Option C atomic update validator (v2.5.0+ caps + jargon) &
    #     deterministic clinical_trials_ledger.csv 1-to-1 lock bijection.
    import sys as _sys70
    if str(Path(__file__).resolve().parent) not in _sys70.path:
        _sys70.path.insert(0, str(Path(__file__).resolve().parent))
    from verify_carbon_als import (
        verify_clinical_trials_ledger as _vctl70,
        verify_option_c_atomic_update as _voc70,
    )

    _u70_old = {
        "update_id": "UPD-2026-12-01-01",
        "release_tag": "v2.4.0",
        "headline": " ".join(["word"] * 25),
        "decision_impact": " ".join(["word"] * 60),
        "new_evidence_or_revision": "(1) A (2) B (3) C ShieldALS Wave 3B",
        "prior_state_or_assumption": "x",
        "portfolio_and_gate_consequence": "y",
    }
    assert _voc70(_u70_old) == [], "Option C must exempt frozen <v2.5.0 rows"
    _u70_good = {
        "update_id": "UPD-2026-12-03-01",
        "release_tag": "v2.5.0",
        "headline": "Concise Ten Word Headline Covering Single Scientific Decision cleanly",
        "decision_impact": "Short decision impact well under fifty words summarizing clinical and target consequences.",
        "new_evidence_or_revision": "(1) First atomic point. (2) Second atomic point.",
        "prior_state_or_assumption": "Prior assumption.",
        "portfolio_and_gate_consequence": "Consequence.",
    }
    assert _voc70(_u70_good) == [], _voc70(_u70_good)
    _u70_bad = {
        "update_id": "UPD-2026-12-03-99",
        "release_tag": "v2.5.0",
        "headline": " ".join(["w"] * 18),
        "decision_impact": " ".join(["w"] * 55),
        "new_evidence_or_revision": "(1) A (2) B (3) C ShieldALS " + " ".join(["w"] * 270),
        "prior_state_or_assumption": "ForgeALS",
        "portfolio_and_gate_consequence": "G1-Q1",
    }
    _e70_optc = _voc70(_u70_bad)
    assert any("headline must be 1..14 words" in e for e in _e70_optc), _e70_optc
    assert any("decision_impact must be 1..50 words" in e for e in _e70_optc), _e70_optc
    assert any("exceeds 260-word atomic cap" in e for e in _e70_optc), _e70_optc
    assert any("at most 2 sub-points" in e for e in _e70_optc), _e70_optc
    assert any("internal sibling/plan token" in e for e in _e70_optc), _e70_optc

    _lock70 = {
        "ncts": {
            "NCT00000001": {"title": "T1", "brief_title": "T1", "official_title": "Official T1", "overall_status": "RECRUITING", "has_results": False, "enrollment": 40},
            "NCT00000002": {"title": "T2", "brief_title": "T2", "official_title": "Official T2", "overall_status": "COMPLETED", "has_results": True, "enrollment": 200},
        }
    }
    _ok_tr70 = [
        {"nct_id": "NCT00000001", "brief_title": "T1", "official_title": "Official T1", "overall_status": "RECRUITING", "phases": "PHASE2", "enrollment": "40", "has_results": "false", "primary_completion_date": "2026-12", "completion_date": "2027-01", "last_update_post_date": "2026-11", "sponsor": "S1", "affected_eals_ids": "EALS-001", "trial_role": "ACTIVE_PORTFOLIO_READOUT", "indication_scope": "ALS_CLINICAL", "verified_as_of_date": "2026-12-03"},
        {"nct_id": "NCT00000002", "brief_title": "T2", "official_title": "Official T2", "overall_status": "COMPLETED", "phases": "PHASE3", "enrollment": "200", "has_results": "true", "primary_completion_date": "2025-12", "completion_date": "2026-01", "last_update_post_date": "2026-11", "sponsor": "S2", "affected_eals_ids": "EALS-057", "trial_role": "PORTFOLIO_BENCHMARK_OR_HISTORY", "indication_scope": "MIXED_NEURODEGENERATION_INCLUDES_ALS", "verified_as_of_date": "2026-12-03"},
    ]
    assert _vctl70(_ok_tr70, _lock70, {"EALS-001", "EALS-057"}) == [], _vctl70(_ok_tr70, _lock70, {"EALS-001", "EALS-057"})
    _bad_tr70 = [dict(_ok_tr70[0], affected_eals_ids="EALS-999")]
    _e70_tr = _vctl70(_bad_tr70, _lock70, {"EALS-001", "EALS-057"})
    assert any("NCT bijection failed" in e for e in _e70_tr) and any("invalid affected_eals_ids" in e for e in _e70_tr), _e70_tr

    # 71. Wave A (v2.6.0) /learn guardrails: intersect_paper_cohort_and_accession_overlaps helper
    #     + Phase 11+ check_work_outputs guards (NESTED_PHASE_OUTPUT_BYPASS, NESTED_PHASE_SCRIPT_BYPASS,
    #     PDB_POLARITY_UNVERIFIED_CITATION, and SHARED_COHORT_OVERLAP_UNLOGGED).
    from carbon_als.io_guards import intersect_paper_cohort_and_accession_overlaps as _ipcao71

    _ov71_disjoint = _ipcao71(
        {"PMC1": "Cohort A NCT00000001 GSE123456", "PMC2": "Cohort B NCT00000002 PXD000123"},
        extra_cohort_terms=("BioFINDER", "Nagoya"),
    )
    assert _ov71_disjoint["has_shared_clinical_overlap"] is False and _ov71_disjoint["shared_trial_ids"] == {}, _ov71_disjoint

    _ov71_shared = _ipcao71(
        {
            "PMC13734037": "Nagoya and Bologna ALS cohorts bridged with BioFINDER (NCT03174938).",
            "PMC13780967": "Nagoya ALS cohort bridged with BioFINDER (NCT03174938); code at 10.5281/zenodo.23238345.",
        },
        extra_cohort_terms=("BioFINDER", "Nagoya", "Bologna"),
    )
    assert _ov71_shared["has_shared_clinical_overlap"] is True, _ov71_shared
    assert _ov71_shared["shared_trial_ids"] == {"NCT03174938": ["PMC13734037", "PMC13780967"]}, _ov71_shared
    assert "BioFINDER" in _ov71_shared["shared_named_cohorts"] and "Nagoya" in _ov71_shared["shared_named_cohorts"], _ov71_shared
    assert _ov71_shared["discovered_zenodo_dois"] == ["10.5281/zenodo.23238345"], _ov71_shared

    with _tf65.TemporaryDirectory() as _td71:
        _r71 = Path(_td71)
        (_r71 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk71 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk71.setdefault("pmids", {})["42631357"] = {
            "title": "Molecular Basis for Activation to Inhibition Switching in Kv7.2 Channel Modulators.",
            "journal": "Angew Chem Int Ed Engl",
            "pubdate": "2026 Oct 12",
            "first_author": "Ciaglia T",
        }
        _lk71.setdefault("ncts", {})["NCT03174938"] = {"title": "BioFINDER"}
        (_r71 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk71), encoding="utf-8")

        _scr71 = _r71 / "work" / "phase11_test71" / "scripts" / "01_test71.py"
        _scr71.parent.mkdir(parents=True, exist_ok=True)
        _scr71.write_text("def ok():\n    return 1\n", encoding="utf-8")

        _out71 = _r71 / "work" / "phase11_test71" / "outputs" / "wave_a_test71.json"
        _out71.parent.mkdir(parents=True, exist_ok=True)
        _clean71 = {
            "_meta": {"script": "01_test71.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": "BioFINDER NCT03174938",
                "preanalytical_and_demographic_asymmetries": "Balanced cohorts",
                "published_benchmark_target": "t71",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:42631357": {
                    "pmid": "42631357",
                    "pmcid": "PMC13653627",
                    "doi": "10.1002/anie.7948330",
                    "title": "Molecular Basis for Activation to Inhibition Switching in Kv7.2 Channel Modulators.",
                    "first_author": "Ciaglia T",
                    "journal": "Angew Chem Int Ed Engl",
                    "pubdate": "2026 Oct 12",
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Ciaglia PMID:42631357 22SA activator vs 22SB blocker verified."},
            "sanity_checks": {"ok": True},
            "structures": {
                "22SA": {"pharmacology_verified": {"functional_polarity": "KV7_ACTIVATOR_OPENER", "primary_pmid": "42631357"}},
                "22SB": {"pharmacology_verified": {"functional_polarity": "KV7_BLOCKER_INHIBITOR", "primary_pmid": "42631357"}},
            },
            "pmc_fulltext_details": {
                "PMC13734037": {"accessions_in_xml": ["NCT03174938"]},
                "PMC13780967": {"accessions_in_xml": ["NCT03174938", "10.5281/zenodo.23238345"]},
            },
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["none"],
                "opposite_or_companion_arms": ["Shared BioFINDER NCT03174938 across PMC13734037 and PMC13780967."],
                "unmeasured_denominators": [],
                "status_downgrades": [],
                "confounding_notes": [],
            },
        }
        _out71.write_text(_json65.dumps(_clean71), encoding="utf-8")
        _rep71_ok = _cwo65.audit_work_outputs(_r71, scope="active")
        assert _rep71_ok["passed"], _rep71_ok["errors"]

        # Mutate to trigger all 4 new Wave A /learn Phase 11+ guard tags
        _nested_scr71 = _r71 / "work" / "phase11_test71" / "wave_a" / "nested_script.py"
        _nested_scr71.parent.mkdir(parents=True, exist_ok=True)
        _nested_scr71.write_text("x = 1\n", encoding="utf-8")
        _nested_out71 = _r71 / "work" / "phase11_test71" / "wave_a" / "outputs" / "nested_out.json"
        _nested_out71.parent.mkdir(parents=True, exist_ok=True)
        _nested_out71.write_text("{}", encoding="utf-8")

        _bad71 = _json65.loads(_json65.dumps(_clean71))
        _bad71["structures"]["22SB"]["pharmacology_verified"]["primary_pmid"] = ""
        _bad71["contradictions_and_exclusions"]["opposite_or_companion_arms"] = ["Unrelated arm note."]
        _out71.write_text(_json65.dumps(_bad71), encoding="utf-8")
        _rep71_bad = _cwo65.audit_work_outputs(_r71, scope="active")
        assert not _rep71_bad["passed"], "Expected Wave A Phase 11+ /learn guards to fail"
        for _tag71 in (
            "NESTED_PHASE_SCRIPT_BYPASS",
            "NESTED_PHASE_OUTPUT_BYPASS",
            "PDB_POLARITY_UNVERIFIED_CITATION",
            "SHARED_COHORT_OVERLAP_UNLOGGED",
        ):
            assert any(_tag71 in e for e in _rep71_bad["errors"]), f"Missing {_tag71} in {_rep71_bad['errors']}"

    # Test 72: Wave B (v2.6.0) retrospective hardening:
    # (a) public_apis.normalize_ctgov_study study_type/patient_registry/full primary_outcomes
    # (b) public_apis.diff_ctgov_vs_locked_ledger date-slip vs metadata-only diff
    # (c) public_apis.resolve_preprint_canonical_author Crossref-over-bioRxiv & v2 latest date
    # (d) Phase 11+ check_work_outputs PUBMED_PREPRINT_MISCLASSIFIED, OBSERVATIONAL_TRIAL_MISCLASSIFIED_INTERVENTIONAL, SAFETY_ARRAY_TRUNCATION_DETECTED
    from carbon_als.public_apis import (
        diff_ctgov_vs_locked_ledger as _dcl72,
        normalize_ctgov_study as _ncs72,
        resolve_preprint_canonical_author as _rpca72,
    )

    _ct72 = _ncs72(
        {
            "hasResults": False,
            "protocolSection": {
                "identificationModule": {
                    "nctId": "NCT07259980",
                    "briefTitle": "Tofersen Long-Term Safety Registry",
                    "secondaryIdInfos": [{"id": "233AS402"}],
                },
                "statusModule": {
                    "overallStatus": "RECRUITING",
                    "primaryCompletionDateStruct": {"date": "2031-05-31"},
                    "completionDateStruct": {"date": "2031-05-31"},
                    "lastUpdatePostDateStruct": {"date": "2026-11-12"},
                },
                "designModule": {
                    "studyType": "OBSERVATIONAL",
                    "patientRegistry": True,
                    "enrollmentInfo": {"count": 150, "type": "ESTIMATED"},
                },
                "conditionsModule": {"conditions": ["Amyotrophic Lateral Sclerosis"]},
                "outcomesModule": {
                    "primaryOutcomes": [
                        {"measure": f"Outcome {i}", "timeFrame": "5 years"} for i in range(16)
                    ]
                },
                "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Biogen"}},
                "armsInterventionsModule": {"interventions": [{"name": "Tofersen"}]},
            },
        }
    )
    assert _ct72["study_type"] == "OBSERVATIONAL" and _ct72["patient_registry"] is True
    assert _ct72["n_primary_outcomes"] == 16 and len(_ct72["primary_outcomes"]) == 16
    assert _ct72["conditions"] == ["Amyotrophic Lateral Sclerosis"] and _ct72["secondary_ids"] == ["233AS402"]

    _diff72 = _dcl72(
        {
            "overall_status": "RECRUITING",
            "phases": ["PHASE2"],
            "enrollment": 380,
            "has_results": False,
            "primary_completion_date": "2027-02-28",
            "completion_date": "2027-05-31",
            "last_update_post_date": "2026-12-03",
        },
        {
            "overall_status": "RECRUITING",
            "phases": "PHASE2",
            "enrollment": "380",
            "has_results": "false",
            "primary_completion_date": "2026-10-31",
            "completion_date": "2027-10-31",
            "last_update_post_date": "2026-10-05",
        },
    )
    assert set(_diff72.keys()) == {"primary_completion_date", "completion_date", "last_update_post_date"}, _diff72
    assert _diff72["primary_completion_date"]["live_ctgov"] == "2027-02-28"

    _pr72 = _rpca72(
        crossref_msg={
            "author": [{"family": "Zbinden", "given": "Aurélie"}, {"family": "Polymenidou", "given": "Magdalini"}],
            "relation": {},
        },
        biorxiv_collection=[
            {"version": "1", "date": "2026-06-02", "authors": "Polymenidou, M.; Zbinden, A.", "published": "NA"},
            {"version": "2", "date": "2026-11-05", "authors": "Polymenidou, M.; Zbinden, A.", "published": "NA"},
        ],
    )
    assert _pr72["first_author"] == "Zbinden A" and _pr72["author_source"] == "Crossref_canonical_author0", _pr72
    assert _pr72["biorxiv_author0_differs_from_crossref"] is True
    assert _pr72["preprint_version"] == "v2" and _pr72["latest_date"] == "2026-11-05" and _pr72["v1_date"] == "2026-06-02"

    with _tf65.TemporaryDirectory() as _td72:
        _r72 = Path(_td72)
        (_r72 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk72 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk72.setdefault("pmids", {})["39992655"] = {
            "title": "Tetramethylpyrazine Nitrone in Amyotrophic Lateral Sclerosis: A Randomized Clinical Trial.",
            "journal": "JAMA Netw Open",
            "pubdate": "2025 Feb",
            "first_author": "Liu X",
        }
        (_r72 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk72), encoding="utf-8")
        _scr72 = _r72 / "work" / "phase11_test72" / "scripts" / "02_test72.py"
        _scr72.parent.mkdir(parents=True, exist_ok=True)
        _scr72.write_text("def ok():\n    return 1\n", encoding="utf-8")
        _out72 = _r72 / "work" / "phase11_test72" / "outputs" / "wave_b_test72.json"
        _out72.parent.mkdir(parents=True, exist_ok=True)
        _clean72 = {
            "_meta": {"script": "02_test72.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": "Clean observational vs interventional split",
                "preanalytical_and_demographic_asymmetries": "Balanced cohorts",
                "published_benchmark_target": "t72",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:39992655": {
                    "pmid": "39992655",
                    "doi": "10.1001/jamanetworkopen.2024.61055",
                    "title": "Tetramethylpyrazine Nitrone in Amyotrophic Lateral Sclerosis: A Randomized Clinical Trial.",
                    "first_author": "Liu X",
                    "journal": "JAMA Netw Open",
                    "pubdate": "2025 Feb",
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Clean Wave B test fixture citing Liu PMID:39992655."},
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["none"],
                "opposite_or_companion_arms": [],
                "unmeasured_denominators": [],
                "status_downgrades": [],
                "confounding_notes": [],
            },
            "papers": [{"journal": "bioRxiv", "pub_types": ["Preprint"], "is_preprint": True}],
            "trials": [
                {
                    "modality_class": "OBSERVATIONAL_SAFETY_REGISTRY",
                    "ctgov_live": {"study_type": "OBSERVATIONAL", "n_primary_outcomes": 2, "primary_outcomes": [{}, {}]},
                    "eu_ctis_live": {"temporary_halt_count": 2, "temporary_halts": [{}, {}]},
                }
            ],
        }
        _out72.write_text(_json65.dumps(_clean72), encoding="utf-8")
        _rep72_ok = _cwo65.audit_work_outputs(_r72, scope="active")
        assert _rep72_ok["passed"], _rep72_ok["errors"]

        _bad72 = _json65.loads(_json65.dumps(_clean72))
        _bad72["papers"][0]["is_preprint"] = False
        _bad72["trials"][0]["modality_class"] = "THERAPEUTIC_DRUG_ALS"
        _bad72["trials"][0]["eu_ctis_live"]["temporary_halt_count"] = 9
        _out72.write_text(_json65.dumps(_bad72), encoding="utf-8")
        _rep72_bad = _cwo65.audit_work_outputs(_r72, scope="active")
        assert not _rep72_bad["passed"], "Expected Wave B Phase 11+ guards to fail"
        for _tag72 in (
            "PUBMED_PREPRINT_MISCLASSIFIED",
            "OBSERVATIONAL_TRIAL_MISCLASSIFIED_INTERVENTIONAL",
            "SAFETY_ARRAY_TRUNCATION_DETECTED",
        ):
            assert any(_tag72 in e for e in _rep72_bad["errors"]), f"Missing {_tag72} in {_rep72_bad['errors']}"

    # 73. Wave C Guard #1: resolve_live_citations (NCBI efetch RetractionIn/ErratumIn + Crossref + DataCite + Zenodo) & HARDCODED_CITATIONS_VERIFIED_DICT AST gate
    from carbon_als.public_apis import resolve_live_citations as _rlc73

    _fake_xml_73 = (
        "<PubmedArticleSet><PubmedArticle><MedlineCitation><Article>"
        "<Journal><ISOAbbreviation>Nat Genet</ISOAbbreviation>"
        "<JournalIssue><PubDate><Year>2021</Year><Month>Dec</Month></PubDate></JournalIssue></Journal>"
        "<ArticleTitle>Synthetic GWAS Title.</ArticleTitle>"
        "<AuthorList><Author><LastName>van Rheenen</LastName><Initials>W</Initials></Author>"
        "<Author><LastName>Veldink</LastName><Initials>JH</Initials></Author></AuthorList>"
        "<PublicationTypeList><PublicationType>Journal Article</PublicationType></PublicationTypeList>"
        "</Article><CommentsCorrectionsList>"
        "<CommentsCorrections RefType='ErratumIn'><PMID>35102318</PMID></CommentsCorrections>"
        "<CommentsCorrections RefType='RetractionIn'><PMID>99999999</PMID></CommentsCorrections>"
        "</CommentsCorrectionsList></MedlineCitation><PubmedData><ArticleIdList>"
        "<ArticleId IdType='doi'>10.1038/s41588-021-00973-1</ArticleId>"
        "<ArticleId IdType='pmc'>PMC8648564</ArticleId>"
        "</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"
    )
    _fake_zen_73 = _json65.dumps({
        "doi": "10.5281/zenodo.20596444",
        "conceptdoi": "10.5281/zenodo.20596443",
        "metadata": {
            "title": "NYGC ALS CNS eQTLs",
            "creators": [{"name": "Humphrey, Jack"}],
            "publication_date": "2026-06-08",
            "version": "1.0",
            "license": {"id": "cc-by-4.0"},
        },
        "files": [{"key": "a.tsv.gz"}],
    })
    _fake_dc_73 = _json65.dumps({
        "data": {
            "attributes": {
                "creators": [{"name": "Costa, Marcos"}],
                "titles": [{"title": "SGSeq Cryptic Variants"}],
                "publicationYear": 2026,
                "publisher": "Mendeley Data",
                "dates": [{"dateType": "Issued", "date": "2026-01-23T00:00:00Z"}],
            }
        }
    })
    _fake_cr_73 = _json65.dumps({
        "message": {
            "title": ["Preprint Splicing Benchmark"],
            "author": [{"family": "Talukder", "given": "A"}],
            "posted": {"date-parts": [[2026, 10, 1]]},
            "type": "posted-content",
            "relation": {},
        }
    })
    _fake_bx_73 = _json65.dumps({"collection": [{"version": "1", "date": "2026-10-01", "authors": "Senior, S.; Talukder, A.", "published": "NA"}]})

    def _mock_http_73(url: str) -> str:
        if "efetch.fcgi" in url:
            return _fake_xml_73
        if "zenodo.org" in url:
            return _fake_zen_73
        if "api.datacite.org" in url:
            return _fake_dc_73
        if "api.crossref.org" in url:
            return _fake_cr_73
        if "api.biorxiv.org" in url:
            return _fake_bx_73
        raise AssertionError(f"Unexpected mock URL: {url}")

    with _tf65.TemporaryDirectory() as _td73:
        _r73 = Path(_td73)
        _cfp73 = _r73 / "cache" / "cits73.json"
        _res73 = _rlc73(
            ["PMID:34873335", "DOI:10.5281/zenodo.20596444", "DOI:10.17632/rd8kt4brt5.2", "DOI:10.64898/2026.10.01.756029"],
            cache_path=_cfp73,
            _http_get_text=_mock_http_73,
        )
        assert _res73["PMID:34873335"]["has_retraction_notice"] is True
        assert _res73["PMID:34873335"]["erratum_in_pmids"] == ["35102318"]
        assert _res73["DOI:10.5281/zenodo.20596444"]["pubdate"] == "2026-06-08"
        assert _res73["DOI:10.17632/rd8kt4brt5.2"]["first_author"] == "Costa, Marcos"
        assert _res73["DOI:10.64898/2026.10.01.756029"]["first_author"] == "Talukder A"
        assert _res73["DOI:10.64898/2026.10.01.756029"]["peer_reviewed_journal_doi"] is None
        # Second call hits validated cache without invoking HTTP!
        _res73_cached = _rlc73(
            ["PMID:34873335", "DOI:10.5281/zenodo.20596444"],
            cache_path=_cfp73,
            _http_get_text=lambda u: (_ for _ in ()).throw(AssertionError(f"Should have hit cache: {u}")),
        )
        assert _res73_cached["PMID:34873335"]["title"] == "Synthetic GWAS Title."

        # AST gate HARDCODED_CITATIONS_VERIFIED_DICT on Phase 11+ scripts
        (_r73 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r73 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_cur_lk65), encoding="utf-8")
        _scr73 = _r73 / "work" / "phase11_test73" / "scripts" / "03_bad_cit.py"
        _scr73.parent.mkdir(parents=True, exist_ok=True)
        _scr73.write_text(
            'citations_verified = {"PMID:34873335": {"pmid": "34873335", "title": "Hardcoded title"}}\n',
            encoding="utf-8",
        )
        _rep73_bad = _cwo65.audit_work_outputs(_r73, scope="active")
        assert not _rep73_bad["passed"] and any("HARDCODED_CITATIONS_VERIFIED_DICT" in e for e in _rep73_bad["errors"]), _rep73_bad["errors"]
        _scr73.write_text(
            "from carbon_als.public_apis import resolve_live_citations\n"
            "citations_verified = resolve_live_citations(['PMID:34873335'])\n",
            encoding="utf-8",
        )
        _rep73_ok = _cwo65.audit_work_outputs(_r73, scope="active")
        assert _rep73_ok["passed"], _rep73_ok["errors"]

    # 74. Wave C Guard #2: exact_two_sided_perm_p (unbalanced 2v3), audit_table_parity_with_excel_date_check, & PERM_P_BELOW_MIN_FLOOR / LITERAL_ZERO_PVALUE_UNDERFLOW JSON gates
    from carbon_als.io_guards import (
        audit_table_parity_with_excel_date_check as _atp74,
        exact_two_sided_perm_p as _ep74,
    )

    assert _ep74([10.0, 11.0], [1.0, 2.0, 3.0]) == (0.2, 0.2), "Unbalanced 2v3 must return p=0.20==p_min, never 0.10!"
    assert _ep74([100.0, 101.0], [0.0, 0.1, 0.2]) == (0.2, 0.2)
    assert _ep74([0.9, 0.85, 0.88], [0.0, 0.01, 0.02]) == (0.1, 0.1)
    assert _ep74([10.0, 11.0], [1.0, 2.0]) == (0.3333, 0.3333)
    assert _ep74([0.5, 0.6, 0.7, 0.8], [0.0, 0.0, 0.01, 0.02]) == (0.0286, 0.0286)

    _par74 = _atp74(
        [["gene", "val"], ["STMN2", "1.500"], ["2025-03-09 00:00:00", "2.0"]],
        [["gene", "val"], ["STMN2", "1.5"], ["MARCH9", "2.00"]],
        sheet_name="S2",
    )
    assert _par74["header_sha16_match"] is True
    assert _par74["exact_cell_content_match"] is False
    assert _par74["exact_match_modulo_excel_date_mangling"] is True
    assert len(_par74["excel_date_mangling_diffs"]) == 1 and _par74["excel_date_mangling_diffs"][0]["row_1based"] == 3 and _par74["excel_date_mangling_diffs"][0]["clean_value"] == "MARCH9"
    _par74_bad_hdr = _atp74([["gene", "val"], ["STMN2", "1.5"]], [["gene", "val", "extra"], ["STMN2", "1.5", "x"]], sheet_name="S2")
    assert _par74_bad_hdr["header_sha16_match"] is False and _par74_bad_hdr["exact_match_modulo_excel_date_mangling"] is False

    with _tf65.TemporaryDirectory() as _td74:
        _r74 = Path(_td74)
        (_r74 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk74 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk74.setdefault("pmids", {})["34873335"] = {
            "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis identify 15 risk loci with distinct genetic architectures and neuron-specific biology.",
            "first_author": "van Rheenen W",
            "journal": "Nat Genet",
            "pubdate": "2021 Dec",
        }
        (_r74 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk74), encoding="utf-8")
        _p74_out = _r74 / "work" / "phase11_test74" / "outputs" / "wave_c_test74.json"
        _p74_out.parent.mkdir(parents=True, exist_ok=True)
        _base74 = {
            "_meta": {"script": "03_t74.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": "2v3 arm",
                "preanalytical_and_demographic_asymmetries": "none",
                "published_benchmark_target": "t74",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:34873335": {
                    "pmid": "34873335",
                    "title": _lk74["pmids"]["34873335"]["title"],
                    "first_author": _lk74["pmids"]["34873335"]["first_author"],
                    "journal": _lk74["pmids"]["34873335"]["journal"],
                    "pubdate": _lk74["pmids"]["34873335"]["pubdate"],
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Test74 PMID:34873335."},
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["none"],
                "opposite_or_companion_arms": [],
                "unmeasured_denominators": [],
                "status_downgrades": [],
                "confounding_notes": [],
            },
            "contrast_bad_perm": {
                "exact_permutation_min_p": 0.2,
                "genes": {"UNC13A": {"exact_perm_p": 0.1}},
            },
            "sgseq_bad_zero_p": {
                "exact_replicate_perm_p": 0.1,
                "exact_replicate_perm_min_p": 0.2,
                "descriptive_pooled_reads_fisher_p_ge_1e300": 0.0,
            },
        }
        _p74_out.write_text(_json65.dumps(_base74), encoding="utf-8")
        _rep74_bad = _cwo65.audit_work_outputs(_r74, scope="active")
        assert not _rep74_bad["passed"]
        assert sum("PERM_P_BELOW_MIN_FLOOR" in e for e in _rep74_bad["errors"]) == 2, _rep74_bad["errors"]
        assert any("LITERAL_ZERO_PVALUE_UNDERFLOW" in e for e in _rep74_bad["errors"]), _rep74_bad["errors"]

        _base74["contrast_bad_perm"]["genes"]["UNC13A"]["exact_perm_p"] = 0.2
        _base74["sgseq_bad_zero_p"]["exact_replicate_perm_p"] = 0.2
        _base74["sgseq_bad_zero_p"]["descriptive_pooled_reads_fisher_p_ge_1e300"] = 1e-300
        _base74["shift_null"] = {"empirical_fpr": 0.0}  # 0.0 empirical FPR is valid, must NOT false-trigger!
        _p74_out.write_text(_json65.dumps(_base74), encoding="utf-8")
        _rep74_ok = _cwo65.audit_work_outputs(_r74, scope="active")
        assert _rep74_ok["passed"], _rep74_ok["errors"]

    # 75. Wave C Guard #3: carbon_als.finemapping (estimate_s_rss, kriging_rss, finite_sample_z_adjust, off-window Wakefield coloc, two-part anti-cancellation SuSiE-RSS)
    import numpy as _np75
    from carbon_als.finemapping import (
        coloc_from_log_abfs as _cfla75,
        estimate_s_rss_null_mle as _esr75,
        finite_sample_z_adjust as _fsza75,
        kriging_rss_diagnostics as _krig75,
        susie_rss as _susie75,
        wakefield_log_abf as _wla75,
    )

    _rng75 = _np75.random.default_rng(75)
    _p75 = 60
    _idx75 = _np75.arange(_p75)
    _R75 = _np75.power(0.85, _np75.abs(_idx75[:, None] - _idx75[None, :]))
    _L75 = _np75.linalg.cholesky(_R75 + 1e-8 * _np75.eye(_p75))
    _b75 = _np75.zeros(_p75)
    _b75[20] = 7.5
    _z75_clean = _R75 @ _b75 + 0.4 * (_L75 @ _rng75.standard_normal(_p75))
    assert _esr75(_z75_clean, _R75) <= 0.05
    assert _krig75(_z75_clean, _R75, s_hat=0.01)["n_flip_outliers"] == 0
    _z75_flip = _z75_clean.copy()
    _z75_flip[1::2] *= -1.0
    assert _esr75(_z75_flip, _R75) >= 0.30
    assert _krig75(_z75_flip, _R75, s_hat=0.01)["n_flip_outliers"] >= 1
    assert float(_fsza75(_np75.array([6.0]), 100)[0]) < 6.0 and float(_fsza75(_np75.array([6.0]), None)[0]) == 6.0

    # (a) GPX3-style r=0.985 collinear LD mismatch blow-up MUST be blocked by anti-cancellation guard!
    _R_col75 = _np75.eye(20)
    _R_col75[5, 6] = _R_col75[6, 5] = 0.985
    _z_can75 = _np75.zeros(20)
    _z_can75[5] = 4.2
    _z_can75[6] = 0.2
    _su_can75 = _susie75(_z_can75, _R_col75, L=5, s_hat=0.01)
    assert len(_su_can75["credible_sets"]) == 0
    assert any(any("ld_cancellation" in rs for rs in r.get("rejection_reasons", [])) for r in _su_can75["rejected_credible_sets"])

    # (b) C9orf72-style genuine 2-signal multi-causal locus (|r| ~ 0.44 < 0.90) MUST preserve BOTH CSs!
    _b_two75 = _np75.zeros(_p75)
    _b_two75[15] = 10.0
    _b_two75[20] = 6.5  # R[15, 20] = 0.85^5 = 0.4437 < 0.90!
    _su_two75 = _susie75(_R75 @ _b_two75, _R75, L=5, s_hat=0.01)
    assert _su_two75["converged"] is True and len(_su_two75["credible_sets"]) == 2, _su_two75
    assert {cs["top_idx"] for cs in _su_two75["credible_sets"]} == {15, 20}, _su_two75["credible_sets"]

    # (c) Off-window distinct QTL peak passed via off_l1/off_l2 MUST drive PP.H3 > 0.80 (never false H4!)
    _se75 = _np75.full(_p75, 0.05)
    _off_l1_75 = _np75.zeros(50)
    _off_l2_75 = _np75.zeros(50)
    _off_l2_75[10] = 25.0
    _pp_off75 = _cfla75(
        _wla75((_R75[:, 20] * 6.0) * _se75, _se75, 0.04),
        _wla75((_R75[:, 20] * 2.5) * _se75, _se75, 0.0225),
        off_l1=_off_l1_75,
        off_l2=_off_l2_75,
    )
    assert _pp_off75["PP.H3"] > 0.80 and _pp_off75["PP.H4"] < 0.20, _pp_off75

    # 76. Wave D Guard #1: io_guards shared statistical & citation helpers (exact_spearman_two_sided_p, ols_hc3_and_homoscedastic, verify_citations_non_vacuous)
    from carbon_als.io_guards import (
        exact_spearman_two_sided_p as _espe76,
        ols_hc3_and_homoscedastic as _ohc3_76,
        verify_citations_non_vacuous as _vcnv76,
    )

    _r76_pos, _p76_pos, _pmin76 = _espe76([1, 2, 3, 4, 5, 6], [10, 20, 30, 40, 50, 60])
    _r76_neg, _p76_neg, _ = _espe76([1, 2, 3, 4, 5, 6], [60, 50, 40, 30, 20, 10])
    assert abs(_r76_pos - 1.0) < 1e-9 and abs(_r76_neg + 1.0) < 1e-9
    assert abs(_p76_pos - 2.0 / 720.0) < 1e-9 and abs(_p76_neg - 2.0 / 720.0) < 1e-9 and abs(_pmin76 - 2.0 / 720.0) < 1e-9
    assert _espe76([1, 1, 1, 1, 1, 1], [1, 2, 3, 4, 5, 6]) == (0.0, 1.0, 1.0)
    _r76_big, _p76_big, _ = _espe76(list(range(12)), list(range(12)))
    assert abs(_r76_big - 1.0) < 1e-9 and _p76_big >= 1e-300

    # Heteroscedastic unbalanced 6 vs 18 design: HC3 SE MUST strictly exceed homoscedastic SE & finite-df MDE80 > asymptotic 2.8016*SE
    _rng76 = _np75.random.default_rng(777)
    _y76_het = _np75.concatenate([_rng76.normal(1.2, 2.5, size=6), _rng76.normal(0.0, 0.2, size=18)])
    _X76 = _np75.column_stack([
        _np75.ones(24),
        _np75.array([1.0] * 6 + [0.0] * 18),
        _np75.array([0, 1, 0, 1, 0, 1] + [0] * 9 + [1] * 9, dtype=float),
    ])
    _ols76 = _ohc3_76(_y76_het, _X76, col_idx=1)
    assert _ols76["status"] == "OK" and _ols76["df"] == 21
    assert _ols76["se_hc3"] > _ols76["se_homoscedastic"] * 1.5, _ols76
    assert _ols76["mde80_hc3"] > 2.8016 * _ols76["se_hc3"], _ols76
    _X76_sing = _np75.column_stack([_np75.ones(10), _np75.ones(10)])
    assert _ohc3_76(_np75.arange(10, dtype=float), _X76_sing)["status"] == "BLOCKED_RANK_DEFICIENT"

    _ok76_good, _det76_good = _vcnv76(
        {"PMID:1": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "has_retraction_notice": False, "retraction_in_pmids": []}},
        ["PMID:1"],
    )
    assert _ok76_good is True and _det76_good["retracted"] == []
    _ok76_ret, _det76_ret = _vcnv76(
        {"PMID:1": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "has_retraction_notice": True}},
        ["PMID:1"],
    )
    assert _ok76_ret is False and _det76_ret["retracted"] == ["PMID:1"]
    _ok76_ret2, _det76_ret2 = _vcnv76(
        {"PMID:2": {"title": "T", "first_author": "A", "journal": "J", "pubdate": "2025", "retraction_in_pmids": ["999"]}},
        ["PMID:2"],
    )
    assert _ok76_ret2 is False and _det76_ret2["retracted"] == ["PMID:2"]
    _ok76_inc, _det76_inc = _vcnv76(
        {"PMID:3": {"title": "T", "first_author": "A", "journal": "J"}},
        ["PMID:3"],
    )
    assert _ok76_inc is False and _det76_inc["incomplete_metadata"] == ["PMID:3"]

    # 77. Wave D Guard #2: Phase 11+ check_work_outputs AST STALE_IS_RETRACTED_KEY & JSON ALL_NULL_NESTED_SUBFIELD
    with _tf65.TemporaryDirectory() as _td77:
        _r77 = Path(_td77)
        (_r77 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk77 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk77.setdefault("pmids", {})["34873335"] = {
            "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis identify 15 risk loci with distinct genetic architectures and neuron-specific biology.",
            "first_author": "van Rheenen W",
            "journal": "Nat Genet",
            "pubdate": "2021 Dec",
        }
        (_r77 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk77), encoding="utf-8")
        _scr77 = _r77 / "work" / "phase11_test77" / "scripts" / "04_test77.py"
        _scr77.parent.mkdir(parents=True, exist_ok=True)
        _scr77.write_text(
            "def f(cits):\n"
            "    a = all(not v.get('is_retracted') for v in cits.values())\n"
            "    b = any(v['is_retracted'] for v in cits.values())\n"
            "    return a and not b\n",
            encoding="utf-8",
        )
        _out77 = _r77 / "work" / "phase11_test77" / "outputs" / "wave_d_test77.json"
        _out77.parent.mkdir(parents=True, exist_ok=True)
        _base77 = {
            "_meta": {"script": "04_test77.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": "test",
                "preanalytical_and_demographic_asymmetries": "none",
                "published_benchmark_target": "t77",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:34873335": {
                    "pmid": "34873335",
                    "title": _lk77["pmids"]["34873335"]["title"],
                    "first_author": _lk77["pmids"]["34873335"]["first_author"],
                    "journal": _lk77["pmids"]["34873335"]["journal"],
                    "pubdate": _lk77["pmids"]["34873335"]["pubdate"],
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "Test77 PMID:34873335."},
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["none"],
                "opposite_or_companion_arms": [],
                "unmeasured_denominators": [],
                "status_downgrades": [],
                "confounding_notes": [],
            },
            "cross_wave_join": [
                {"gene": f"G{i}", "wave_c_summary": {"pure_iMN": True, "n_replicated_arms": None, "optional_note": None}}
                for i in range(5)
            ],
        }
        _out77.write_text(_json65.dumps(_base77), encoding="utf-8")
        _rep77_bad = _cwo65.audit_work_outputs(_r77, scope="active")
        assert not _rep77_bad["passed"]
        assert sum("STALE_IS_RETRACTED_KEY" in e for e in _rep77_bad["errors"]) == 2, _rep77_bad["errors"]
        assert sum("ALL_NULL_NESTED_SUBFIELD" in e for e in _rep77_bad["errors"]) == 1, _rep77_bad["errors"]
        assert not any("optional_note" in e for e in _rep77_bad["errors"]), _rep77_bad["errors"]

        # Clean script + populated nested sub-field MUST PASS!
        _scr77.write_text(
            "def f(cits):\n"
            "    return all(not v.get('has_retraction_notice') for v in cits.values())\n",
            encoding="utf-8",
        )
        for _row77 in _base77["cross_wave_join"]:
            _row77["wave_c_summary"]["n_replicated_arms"] = 3
        _out77.write_text(_json65.dumps(_base77), encoding="utf-8")
        _rep77_ok = _cwo65.audit_work_outputs(_r77, scope="active")
        assert _rep77_ok["passed"], _rep77_ok["errors"]

    # 78. Wave 1 v2.7 Guards: Phase 12+ STATUS_DIGEST_WORKFLOW_TOKEN_LEAK (Gate-0 / Gate C#) & CITATION_MISSING_DOI
    with _tf65.TemporaryDirectory() as _td78:
        _r78 = Path(_td78)
        (_r78 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk78 = _json65.loads(_json65.dumps(_cur_lk65))
        _lk78.setdefault("pmids", {})["34873335"] = {
            "title": "Common and rare variant association analyses in amyotrophic lateral sclerosis identify 15 risk loci with distinct genetic architectures and neuron-specific biology.",
            "first_author": "van Rheenen W",
            "journal": "Nat Genet",
            "pubdate": "2021 Dec",
        }
        (_r78 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk78), encoding="utf-8")
        _out78 = _r78 / "work" / "phase12_test78" / "outputs" / "wave1_test78.json"
        _out78.parent.mkdir(parents=True, exist_ok=True)
        _base78 = {
            "_meta": {"script": "01_test78.py", "controls_passed": True},
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": "test",
                "preanalytical_and_demographic_asymmetries": "none",
                "published_benchmark_target": "t78",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:34873335": {
                    "pmid": "34873335",
                    "title": _lk78["pmids"]["34873335"]["title"],
                    "first_author": _lk78["pmids"]["34873335"]["first_author"],
                    "journal": _lk78["pmids"]["34873335"]["journal"],
                    "pubdate": _lk78["pmids"]["34873335"]["pubdate"],
                    "year": 2021,
                    "doi": "",
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "PMID:34873335 fails Gate-0 FDR and Gate C2 symmetry."},
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["none"],
                "opposite_or_companion_arms": [],
                "unmeasured_denominators": [],
                "status_downgrades": [],
                "confounding_notes": [],
            },
        }
        _out78.write_text(_json65.dumps(_base78), encoding="utf-8")
        _rep78_bad = _cwo65.audit_work_outputs(_r78, scope="active")
        assert not _rep78_bad["passed"]
        assert any("CITATION_MISSING_DOI" in e for e in _rep78_bad["errors"]), _rep78_bad["errors"]
        assert any("STATUS_DIGEST_WORKFLOW_TOKEN_LEAK" in e and "Gate-0" in e for e in _rep78_bad["errors"]), _rep78_bad["errors"]

        # Fixing Gate-0 alone must still catch Gate C2!
        _base78["status_digest"]["summary"] = "PMID:34873335 passes cis-eQTL FDR under Gate C2 symmetry."
        _base78["citations_verified"]["PMID:34873335"]["doi"] = "10.1038/s41588-021-00973-1"
        _out78.write_text(_json65.dumps(_base78), encoding="utf-8")
        _rep78_gate2 = _cwo65.audit_work_outputs(_r78, scope="active")
        assert not _rep78_gate2["passed"]
        assert any("STATUS_DIGEST_WORKFLOW_TOKEN_LEAK" in e and "Gate C2" in e for e in _rep78_gate2["errors"]), _rep78_gate2["errors"]
        assert not any("CITATION_MISSING_DOI" in e for e in _rep78_gate2["errors"]), _rep78_gate2["errors"]

        # Clean summary + populated DOI MUST PASS!
        _base78["status_digest"]["summary"] = "PMID:34873335 passes cis-eQTL FDR with plain biological wording."
        _out78.write_text(_json65.dumps(_base78), encoding="utf-8")
        _rep78_ok = _cwo65.audit_work_outputs(_r78, scope="active")
        assert _rep78_ok["passed"], _rep78_ok["errors"]

    # 79. Rule-hygiene audit + finite-df exact non-central-t MDE80 + allosteric/toxic-GoF inhibitor ballot path
    from carbon_als.io_guards import (
        compute_mde_80 as _mde79,
        evaluate_candidate_ballot_row as _ecbr79,
    )

    _mde_asymp = _mde79(1.0)
    _mde_df8 = _mde79(1.0, df=8)
    _mde_df30 = _mde79(1.0, df=30)
    _mde_df100k = _mde79(1.0, df=100_000)
    assert _mde_asymp is not None and _mde_df8 is not None and _mde_df30 is not None and _mde_df100k is not None
    assert _mde_df8 > _mde_df30 > _mde_asymp, (_mde_df8, _mde_df30, _mde_asymp)
    assert 3.15 < _mde_df8 < 3.35, f"Unexpected df=8 exact non-central t MDE80: {_mde_df8}"
    assert abs(_mde_df100k - _mde_asymp) < 0.002, (_mde_df100k, _mde_asymp)
    # Extreme low-df / high-power quadrature fallback (must NEVER hit scipy.stats.nct NaN) + tiny SE non-zero preservation
    _mde_df1 = _mde79(1.0, df=1)
    _mde_df2_p99 = _mde79(1.0, df=2, power=0.99)
    _mde_tiny = _mde79(1e-5, df=8)
    assert _mde_df1 is not None and _mde_df1 > 10.0, _mde_df1
    assert _mde_df2_p99 is not None and _mde_df2_p99 > 8.0, _mde_df2_p99
    assert _mde_tiny is not None and 3.0e-5 < _mde_tiny < 3.5e-5, _mde_tiny
    assert _mde79(0.0, df=8) == 0.0
    for _bad_kw79 in (dict(se=1.0, df=0), dict(se=True, df=8), dict(se=1.0, df=True)):
        try:
            _mde79(**_bad_kw79)  # type: ignore[arg-type]
            raise AssertionError(f"Expected ValueError for {_bad_kw79}")
        except ValueError as _exc79a:
            assert "INVALID_" in str(_exc79a), _exc79a

    # Allosteric/toxic-GoF inhibitor (e.g., SARM1 with neuronal-loss bulk mRNA drop) passes ONLY when verified
    _bal_allo_unverified = _ecbr79(
        candidate="DEMO_ALLO",
        modality="small_molecule_inhibition",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.25,
        cns_p=0.01,
        functional_or_allosteric_activation_verified=False,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_allo_unverified["eligible"] is False and _bal_allo_unverified["gates"]["human_cns_pathology_consistent"] is False
    _bal_allo_verified = _ecbr79(
        candidate="DEMO_ALLO",
        modality="small_molecule_inhibition",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.25,
        cns_p=0.01,
        functional_or_allosteric_activation_verified=True,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_allo_verified["eligible"] is True and _bal_allo_verified["gates"]["human_cns_pathology_consistent"] is True

    # Modality rubric alignment: "toxic_gof_knockdown" -> LOF_INHIBITION_RUBRIC; "splice_restoration" -> SPLICE_BLOCK_OR_MODULATION_RUBRIC
    _bal_tgof_kd = _ecbr79(
        candidate="DEMO_TGOF_KD",
        modality="toxic_gof_knockdown",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        cns_beta=-0.10,
        cns_p=0.40,
        functional_or_allosteric_activation_verified=True,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_tgof_kd["rubric_mode"] == "LOF_INHIBITION_RUBRIC" and _bal_tgof_kd["eligible"] is True, _bal_tgof_kd
    _bal_spl_rest = _ecbr79(
        candidate="DEMO_SPLICE_REST",
        modality="splice_restoration",
        gwas_p=1.0e-10,
        replication_same_sign=True,
        ld_or_mhc_resolved=True,
        plof_polarity_concordant=True,
        splice_or_stoichiometry_consistent=True,
        safety_and_oe_controls_clear=True,
        primary_source_verified_open=True,
    )
    assert _bal_spl_rest["rubric_mode"] == "SPLICE_BLOCK_OR_MODULATION_RUBRIC" and _bal_spl_rest["eligible"] is True, _bal_spl_rest

    if (ROOT / "scripts" / "lint_markdown_doc.py").is_file():
        import importlib.util as _ilu79

        _spec79 = _ilu79.spec_from_file_location("lint_markdown_doc", ROOT / "scripts" / "lint_markdown_doc.py")
        assert _spec79 is not None and _spec79.loader is not None
        _lmd79 = _ilu79.module_from_spec(_spec79)
        _spec79.loader.exec_module(_lmd79)
        _live_rule_errs = _lmd79.audit_agent_rule_hygiene(ROOT)
        assert not _live_rule_errs, f"Live CarbonALS rule hygiene failed: {_live_rule_errs}"

        with _tf65.TemporaryDirectory() as _td79:
            _r79 = Path(_td79)
            (_r79 / ".agents" / "rules").mkdir(parents=True, exist_ok=True)
            # Clean fixture with ** inside code span (`L_eff**alpha`) must NOT false-positive
            (_r79 / ".agents" / "rules" / "clean.md").write_text(
                "---\ntrigger: always_on\n---\n\n# Clean\n- **Rule:** check `L_eff**alpha` math.\n",
                encoding="utf-8",
            )
            (_r79 / "AGENTS.md").write_text("# Charter\n- **Clean** charter.\n", encoding="utf-8")
            assert not _lmd79.audit_agent_rule_hygiene(_r79), "Clean rule fixture unexpectedly failed"

            # Oversized + long-line + unbalanced bold fixture MUST fail all 3 guards
            (_r79 / ".agents" / "rules" / "bloated.md").write_text(
                "---\ntrigger: always_on\n---\n\n# Bad\n- **Unclosed bold " + ("x" * 20_500) + "\n",
                encoding="utf-8",
            )
            _bad_rule_errs = _lmd79.audit_agent_rule_hygiene(_r79)
            for _tag79 in ("RULE_FILE_TOO_LARGE", "RULE_LINE_TOO_LONG", "RULE_UNBALANCED_BOLD"):
                assert any(_tag79 in e for e in _bad_rule_errs), f"Missing {_tag79} in {_bad_rule_errs}"

            # Mid-sized clean multi-line rule (~15 KB, between old 12 KB and new 20 KB cap) MUST pass
            _mid_lines = ["---\ntrigger: always_on\n---\n\n# Mid\n"] + [f"- Rule item {i:03d}: " + ("a" * 60) + "\n" for i in range(180)]
            (_r79 / ".agents" / "rules" / "bloated.md").unlink()
            (_r79 / ".agents" / "rules" / "midsized.md").write_text("".join(_mid_lines), encoding="utf-8")
            assert not _lmd79.audit_agent_rule_hygiene(_r79), "15 KB multi-line rule fixture unexpectedly failed under 20 KB cap"

    # 80. Phase 12+ Wave-2 retrospective check_work_outputs guards:
    #     NON_GENE_SENTINEL_IN_GENE_PANEL, SILENT_BLOCKED_PRIMARY_OLS, and TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL.
    with _tf65.TemporaryDirectory() as _td80:
        _r80 = Path(_td80)
        (_r80 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r80 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk78), encoding="utf-8")
        _out80 = _r80 / "work" / "phase12_v27_execution" / "outputs" / "wave2_test80.json"
        _out80.parent.mkdir(parents=True, exist_ok=True)
        _clean80 = {
            "_meta": {"script": "02_test80.py", "controls_passed": True},
            "controls_passed": True,
            "study_design_context": {
                "source_coverage": "SYNTH",
                "cohort_arm_reconciliation": {"n": 40},
                "preanalytical_and_demographic_asymmetries": ["none"],
                "published_benchmark_target": "t80",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"ok": True},
            },
            "citations_verified": {
                "PMID:34873335": {
                    "pmid": "34873335",
                    "title": _lk78["pmids"]["34873335"]["title"],
                    "first_author": _lk78["pmids"]["34873335"]["first_author"],
                    "journal": _lk78["pmids"]["34873335"]["journal"],
                    "pubdate": _lk78["pmids"]["34873335"]["pubdate"],
                    "year": 2021,
                    "doi": "10.1038/s41588-021-00973-1",
                }
            },
            "status_digest": {"a": 1, "b": 2, "c": 3, "summary": "PMID:34873335 clean proteomics and cross-cohort transfer fixture."},
            "sanity_checks": {"ok": True},
            "panel_results": {"STMN2": {"detected": True}, "UNC13A": {"detected": True}},
            "panel_matrix": [{"gene": "STMN2"}, {"gene": "UNC13A"}],
            "portfolio_genes_tested": ["STMN2", "UNC13A"],
            "cohort_primary": {
                "ols_hc3_bcsfb_effect": {"beta": 0.65, "se_hc3": 0.11, "p_hc3": 1e-5, "status": "OK"},
                "underpowered_sensitivity_ols_hc3": {"beta": None, "se_hc3": None, "p_hc3": None, "status": "BLOCKED_RANK_DEFICIENT"},
            },
            "cross_cohort_transfer_and_specificity": {
                "iid_gaussian_noise_negative_control_auc": 0.491,
                "transfer_to_cohort_b": {"auc_predicting_out_of_panel_bcsfb": 0.84},
            },
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["null_a"],
                "opposite_or_companion_arms": ["arm_b"],
                "unmeasured_denominators": [],
                "status_downgrades": ["demo"],
                "confounding_notes": [],
            },
        }
        _out80.write_text(_json65.dumps(_clean80), encoding="utf-8")
        _rep80_ok = _cwo65.audit_work_outputs(_r80, scope="active")
        assert _rep80_ok["passed"], _rep80_ok["errors"]

        # Mutate to trigger all 3 Wave-2 retrospective guards simultaneously
        _bad80 = _json65.loads(_json65.dumps(_clean80))
        _bad80["panel_results"]["NON_GENE_HYPOTHESIS"] = {"detected": False}
        _bad80["cohort_primary"]["ols_hc3_bcsfb_effect"]["status"] = "BLOCKED_RANK_DEFICIENT"
        _bad80["cross_cohort_transfer_and_specificity"]["iid_gaussian_noise_negative_control_auc"] = 0.9948
        _out80.write_text(_json65.dumps(_bad80), encoding="utf-8")
        _rep80_bad = _cwo65.audit_work_outputs(_r80, scope="active")
        assert not _rep80_bad["passed"], "Expected Phase 12+ Wave-2 retrospective guards to fail"
        for _tag80 in (
            "NON_GENE_SENTINEL_IN_GENE_PANEL",
            "SILENT_BLOCKED_PRIMARY_OLS",
            "TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL",
        ):
            assert any(_tag80 in e for e in _rep80_bad["errors"]), f"Missing {_tag80} in {_rep80_bad['errors']}"

        # Also verify omitting noise-null AUC entirely fails TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL
        _bad80b = _json65.loads(_json65.dumps(_clean80))
        del _bad80b["cross_cohort_transfer_and_specificity"]["iid_gaussian_noise_negative_control_auc"]
        _out80.write_text(_json65.dumps(_bad80b), encoding="utf-8")
        _rep80_miss = _cwo65.audit_work_outputs(_r80, scope="active")
        assert not _rep80_miss["passed"]
        assert any("TAUTOLOGICAL_TRANSFER_MISSING_NOISE_NULL" in e for e in _rep80_miss["errors"]), _rep80_miss["errors"]

    # 81. Phase 12+ Wave-3 retrospective hardening:
    #     (a) Unified GOF/restoration/splice_rescue modality vocabulary in score_gene_liability_5dim
    #     (b) normalize_hgnc_symbol_with_alias legacy CRISPR/proteomics alias resolution
    #     (c) check_work_outputs Phase 12+ INLINE_DOI_UNVERIFIED_OR_MISMATCH & SPLICE_RESCUE_MISSCORED_AS_LOF_LIABILITY
    from carbon_als.io_guards import (
        normalize_hgnc_symbol_with_alias as _norm_hgnc81,
        score_gene_liability_5dim as _sgl81,
    )

    assert _norm_hgnc81("MB21D1") == ("CGAS", "MB21D1")
    assert _norm_hgnc81("tmem173") == ("STING1", "TMEM173")
    assert _norm_hgnc81("AARS") == ("AARS1", "AARS")
    assert _norm_hgnc81("C21ORF2") == ("CFAP410", "C21ORF2")
    assert _norm_hgnc81("STMN2") == ("STMN2", None)
    assert _norm_hgnc81("OLDX", extra_aliases={"OLDX": "NEWX"}) == ("NEWX", "OLDX")

    _gn81 = {"pLI": 1.0, "LOEUF": 0.35, "mis_z": 2.5}
    _gt81 = {"brain_cortex_tpm": 25.0, "liver_tpm": 10.0}
    _ot81 = {"n_mouse_phenotypes": 5, "key_mouse_phenotypes": ["embryonic lethality, complete penetrance"], "depmap_median_gene_effect": -0.2, "depmap_n_screens": 1000, "safety_liabilities": []}
    _l_spl81 = _sgl81("SETD5", gnomad_rec=_gn81, gtex_rec=_gt81, ot_rec=_ot81, modality="steric_splice_rescue_sso")
    _l_rest81 = _sgl81("SETD5", gnomad_rec=_gn81, gtex_rec=_gt81, ot_rec=_ot81, modality="splice_restoration")
    _l_tgof81 = _sgl81("SPTLC1", gnomad_rec=_gn81, gtex_rec=_gt81, ot_rec=_ot81, modality="toxic_gof_knockdown")
    assert _l_spl81["rubric_mode"] == "GOF_OR_REPLACEMENT_ASSESSMENT" and _l_spl81["liability_score_0_100"] is None
    assert _l_rest81["rubric_mode"] == "GOF_OR_REPLACEMENT_ASSESSMENT" and _l_rest81["liability_score_0_100"] is None
    assert _l_tgof81["rubric_mode"] == "LOF_INHIBITION_RUBRIC" and _l_tgof81["liability_score_0_100"] is not None

    with _tf65.TemporaryDirectory() as _td81:
        _r81 = Path(_td81)
        (_r81 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r81 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk78), encoding="utf-8")
        _out81 = _r81 / "work" / "phase12_v27_execution" / "outputs" / "wave3_test81.json"
        _out81.parent.mkdir(parents=True, exist_ok=True)
        _clean81 = _json65.loads(_json65.dumps(_clean80))
        _clean81["status_digest"]["summary"] = "Verified DOI:10.1038/s41588-021-00973-1 and PMID:34873335."
        _clean81["gene_liability_5dim"] = _l_spl81
        _out81.write_text(_json65.dumps(_clean81), encoding="utf-8")
        _rep81_ok = _cwo65.audit_work_outputs(_r81, scope="active")
        assert _rep81_ok["passed"], _rep81_ok["errors"]

        _bad81 = _json65.loads(_json65.dumps(_clean81))
        _bad81["status_digest"]["summary"] = "Hallucinated DOI:10.1093/brain/awag062 and PMID:34873335."
        _bad81["gene_liability_5dim"]["rubric_mode"] = "LOF_INHIBITION_RUBRIC"
        _out81.write_text(_json65.dumps(_bad81), encoding="utf-8")
        _rep81_bad = _cwo65.audit_work_outputs(_r81, scope="active")
        assert not _rep81_bad["passed"], "Expected Phase 12+ Wave-3 retrospective guards to fail"
        for _tag81 in (
            "INLINE_DOI_UNVERIFIED_OR_MISMATCH",
            "SPLICE_RESCUE_MISSCORED_AS_LOF_LIABILITY",
        ):
            assert any(_tag81 in e for e in _rep81_bad["errors"]), f"Missing {_tag81} in {_rep81_bad['errors']}"

    # 82. Phase 12+ Wave-4A retrospective hardening:
    #     (a) io_guards.extract_work_citations canonical multi-schema union + DOI backfill deduplication + PMC->PMID mapping
    #     (b) public_apis.normalize_ctgov_study resultsSection auto-extraction + should_surface_clinical_trial_benchmark
    #     (c) check_work_outputs DOUBLE_NEGATIVE_DETECTION_PHRASE, NON_PREPRINT_JOURNAL_CITATION_MISSING_PMID,
    #         and AST HARDCODED_STAT_IN_SYNTHESIS_SCRIPT
    from carbon_als.io_guards import extract_work_citations as _ewc82
    from carbon_als.public_apis import (
        normalize_ctgov_study as _ncs82,
        should_surface_clinical_trial_benchmark as _ssb82,
    )

    _lk82_mock = {
        "pmids": {"37646115": {"title": "Vu 2023", "journal": "Ann Clin Transl Neurol", "pubdate": "2023"}},
        "dois": {},
    }
    _up82 = {
        "00a": {
            "citations_verified": {
                "DOI:10.1002/acn3.51890": {"doi": "10.1002/acn3.51890", "title": "Vu 2023", "pubdate": "2023"},
            }
        },
        "00b": {
            "citations_verified": {
                "PMID:37646115": {"pmid": "37646115", "doi": "10.1002/acn3.51890", "title": "Vu 2023", "pubdate": "2023"},
            }
        },
        "01c": {
            "citations_verified": {
                "PMC11850491": {"pmcid": "PMC11850491", "doi": "10.1007/s40263-024-01155-3", "title": "Perucca", "pubdate": "2025"},
                "PMC13190256": {"pmcid": "PMC13190256", "doi": "10.1038/s41591-026-04415-5", "title": "Finkel Correction", "pubdate": "2026"},
                "JRN_UNMAPPED": {"doi": "10.1093/brain/demo999", "title": "Unmapped Journal", "pubdate": "2026"},
            }
        },
        "04a": {
            "citations_verified": {
                "K1": {"pubmed_id_pending_cp4a_lock": "42937037", "doi": "10.1002/ana.78394", "title": "Calvo", "pubdate": "2026"},
                "PP1": {"doi": "10.64898/2026.10.15.759291", "title": "Preprint", "pubdate": "2026"},
                "RET1": {"pmid_live_verified": "99990001", "doi": "10.1000/ret.1", "title": "Retracted", "pubdate": "2020", "has_retraction_notice": True},
            }
        },
    }
    _res82 = _ewc82(
        _up82,
        _lk82_mock,
        pmc_to_pmid_map={
            "PMC11850491": {"pmid": "39853501"},
            "PMC13190256": {"pmid": "42026265"},
        },
        substantive_erratum_pmids={"42026265"},
    )
    assert set(_res82["net_new_research_pmids"].keys()) == {"39853501", "42937037", "99990001"}, _res82
    assert set(_res82["net_new_erratum_pmids"].keys()) == {"42026265"}, _res82
    assert "10.1002/acn3.51890" in _res82["doi_backfills_for_locked_pmids"]
    assert "10.1002/acn3.51890" not in _res82["net_new_dois_unlocked_papers"]
    assert _res82["net_new_dois_unlocked_papers"]["10.1038/s41591-026-04415-5"]["pubmed_id_numeric"] == "42026265"
    assert [x["doi"] for x in _res82["non_preprint_dois_missing_pmid"]] == ["10.1093/brain/demo999"], _res82["non_preprint_dois_missing_pmid"]
    assert _res82["retracted_seen"] == ["04a:RET1"], _res82["retracted_seen"]

    _ct82_res = _ncs82(
        {
            "hasResults": True,
            "protocolSection": {
                "identificationModule": {"nctId": "NCT04066244", "briefTitle": "BLZ945 ALS"},
                "statusModule": {"overallStatus": "TERMINATED", "startDateStruct": {"date": "2019-12-30"}, "completionDateStruct": {"date": "2024-02-01"}},
                "designModule": {"studyType": "INTERVENTIONAL", "enrollmentInfo": {"count": 28}},
            },
            "resultsSection": {
                "outcomeMeasuresModule": {"outcomeMeasures": [{"title": "Cohort 5: Cardiac Valve Thickness"}]},
                "adverseEventsModule": {
                    "eventGroups": [
                        {"title": "Arm 1", "seriousNumAffected": 1, "seriousNumAtRisk": 22, "otherNumAffected": 18},
                        {"title": "Arm 2", "seriousNumAffected": 4, "seriousNumAtRisk": 6, "otherNumAffected": 6},
                        {"title": "Total", "seriousNumAffected": 5, "seriousNumAtRisk": 28, "otherNumAffected": 24},
                    ],
                    "seriousEvents": [{"term": "Transaminases increased", "stats": [{"numAffected": 0}, {"numAffected": 1}, {"numAffected": 1}]}],
                },
            },
        }
    )
    assert _ct82_res["results_highlights"] is not None
    assert _ct82_res["results_highlights"]["total_serious_affected"] == 5 and _ct82_res["results_highlights"]["total_serious_at_risk"] == 28
    assert _ct82_res["results_highlights"]["n_outcome_measures"] == 1
    assert _ct82_res["results_highlights"]["top_serious_events"][0]["term"] == "Transaminases increased"

    _ct82_nores = _ncs82({"hasResults": False, "protocolSection": {"identificationModule": {"nctId": "NCT07855211", "briefTitle": "BIIB147"}}})
    assert _ct82_nores["results_highlights"] is None

    assert _ssb82({"start_date": "2017-06-22", "completion_date": "2019-11-25", "overall_status": "TERMINATED", "enrollment": 143, "has_results": True}) == (True, "MULTIYEAR_BENCHMARK_COMPLETED_OR_TERMINATED_GE_CUTOFF")
    assert _ssb82({"start_date": "2020-02-10", "completion_date": "2021-03-10", "overall_status": "COMPLETED", "enrollment": 25}) == (True, "MODERN_START_GE_CUTOFF")
    assert _ssb82({"start_date": "2010-01-01", "completion_date": "2012-06-01", "overall_status": "COMPLETED", "enrollment": 120}) == (False, "BELOW_CUTOFF_OR_UNDERPOWERED_LEGACY")
    assert _ssb82({"start_date": "2017-07-13", "completion_date": "2020-05-31", "overall_status": "COMPLETED", "enrollment": 7}) == (False, "BELOW_CUTOFF_OR_UNDERPOWERED_LEGACY")

    with _tf65.TemporaryDirectory() as _td82:
        _r82 = Path(_td82)
        (_r82 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r82 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps(_lk78), encoding="utf-8")
        _scr82 = _r82 / "work" / "phase12_v27_execution" / "scripts" / "04b_ballot_test82.py"
        _scr82.parent.mkdir(parents=True, exist_ok=True)
        _scr82.write_text(
            '"""Docstring mentioning H4=0.876 is allowed in docstrings."""\n'
            "def run_synthetic_test():\n"
            "    return 'all 5 genes p=1.26e-7'\n"
            "def main(n_genes, h4_val):\n"
            "    return f'among {n_genes} genes, H4={h4_val}'\n",
            encoding="utf-8",
        )
        _out82 = _r82 / "work" / "phase12_v27_execution" / "outputs" / "wave4a_test82.json"
        _out82.parent.mkdir(parents=True, exist_ok=True)
        _clean82 = _json65.loads(_json65.dumps(_clean80))
        _clean82["status_digest"]["summary"] = "G2E3 detected in 0/6 cohorts; PMID:34873335 verified."
        _clean82["citations_verified"]["DOI:10.64898/2026.11.14.766688"] = {
            "doi": "10.64898/2026.11.14.766688",
            "title": "Preprint Watch",
            "first_author": "Author A",
            "journal": "bioRxiv",
            "pubdate": "2026-11-14",
            "year": 2026,
        }
        _clean82["status_digest"]["summary"] += " Author A preprint 10.64898/2026.11.14.766688."
        _out82.write_text(_json65.dumps(_clean82), encoding="utf-8")
        _rep82_ok = _cwo65.audit_work_outputs(_r82, scope="active")
        assert _rep82_ok["passed"], _rep82_ok["errors"]

        # Mutate script & JSON to trigger all 3 Wave-4A retrospective guards
        _scr82.write_text(
            "def main():\n"
            "    s1 = 'all 5 FDR-passing chr17q11.2 genes are spinal H3-distinct'\n"
            "    s2 = 'SCFD1 iMGL H4=0.876 and rs873786 p=1.26e-7'\n"
            "    return s1 + s2\n",
            encoding="utf-8",
        )
        _bad82 = _json65.loads(_json65.dumps(_clean82))
        _bad82["status_digest"]["summary"] = "G2E3 was undetected in 0/6 cohorts; PMID:34873335 and Author A 10.64898/2026.11.14.766688 and Perucca 10.1007/s40263-024-01155-3."
        _bad82["citations_verified"]["PMC11850491"] = {
            "pmcid": "PMC11850491",
            "doi": "10.1007/s40263-024-01155-3",
            "title": "Targeting Kv7 Potassium Channels for Epilepsy.",
            "first_author": "Perucca E",
            "journal": "CNS Drugs",
            "pubdate": "2025 Mar",
            "year": 2025,
        }
        _out82.write_text(_json65.dumps(_bad82), encoding="utf-8")
        _rep82_bad = _cwo65.audit_work_outputs(_r82, scope="active")
        assert not _rep82_bad["passed"], "Expected Phase 12+ Wave-4A retrospective guards to fail"
        for _tag82 in (
            "DOUBLE_NEGATIVE_DETECTION_PHRASE",
            "NON_PREPRINT_JOURNAL_CITATION_MISSING_PMID",
            "HARDCODED_STAT_IN_SYNTHESIS_SCRIPT",
        ):
            assert any(_tag82 in e for e in _rep82_bad["errors"]), f"Missing {_tag82} in {_rep82_bad['errors']}"

    # 83. Wave-4B release-hygiene gates:
    #     (a) verify_carbon_als.validate_dataset_files_lock_schema (single-file rel=='.', safe dir rels, 64-hex sha)
    #     (b) phase4_gates.check_public_doc_release_parity + check_explorer_js_update_citation_conservation
    #     (c) build_explorer.py --help exits 0 without touching workspace files
    #     (d) audit_site_readability duplicate adjacent words, unbalanced parens, and RELEASE_META badge length (workspace)
    import shutil as _sh83
    import subprocess as _sp83
    from verify_carbon_als import validate_dataset_files_lock_schema as _vdfl83
    from phase4_gates import (
        check_explorer_js_update_citation_conservation as _cejc83,
        check_public_doc_release_parity as _cpdp83,
    )

    _sha_ok83 = "a" * 64
    assert _vdfl83(
        {
            "DS_SINGLE": {"is_dir": False, "files": [{"rel": ".", "size_bytes": 123, "sha256": _sha_ok83}]},
            "DS_DIR": {"is_dir": True, "files": [{"rel": "sub/a.csv", "size_bytes": 45, "sha256": _sha_ok83}]},
        },
        {"DS_SINGLE", "DS_DIR"},
    ) == []
    _bad_dfl83 = _vdfl83(
        {
            "DS_SINGLE": {"is_dir": False, "files": [{"rel": "table.xlsx", "size_bytes": 123, "sha256": _sha_ok83}]},
            "DS_DIR": {"is_dir": True, "files": [{"rel": "../escape.csv", "size_bytes": -1, "sha256": "bad"}]},
        },
        {"DS_SINGLE", "DS_DIR"},
    )
    for _tok83 in ("DATASET_FILES_LOCK_SINGLE_FILE_REL", "DATASET_FILES_LOCK_DIR_REL", "DATASET_FILES_LOCK_SHA", "DATASET_FILES_LOCK_SIZE"):
        assert any(_tok83 in e for e in _bad_dfl83), f"Missing {_tok83} in {_bad_dfl83}"

    with _tf65.TemporaryDirectory() as _td83:
        _p83 = Path(_td83)
        (_p83 / "CITATION.cff").write_text('version: "2.7.0"\n', encoding="utf-8")
        (_p83 / "README.md").write_text(
            "# ExploreALS v2.7: Title\n`ExploreALS v2.7`\n**57 ALS therapeutic**\n**35 1-based GRCh38**\n"
            "**226 verified ClinicalTrials.gov**\n`55` SHA-256-locked core (`53` external accessions)\n"
            "`66`-entry Living Research Log **`16` participant-overlap**\n",
            encoding="utf-8",
        )
        (_p83 / "LICENSE-DATA.md").write_text("## 2. (`53` External Datasets)\n55 SHA-256-locked\n", encoding="utf-8")
        assert _cpdp83(_p83, expected_version="2.7.0", n_port=57, n_cis=35, n_ds=55, n_ovl=16, n_upd=66, n_trials=226) == []
        (_p83 / "CITATION.cff").write_text('version: "2.6.0"\n', encoding="utf-8")
        (_p83 / "README.md").write_text("# ExploreALS v2.6: Stale\n", encoding="utf-8")
        (_p83 / "LICENSE-DATA.md").write_text("## 2. (`45` External Datasets)\n47 SHA-256-locked\n", encoding="utf-8")
        _bad_doc83 = _cpdp83(_p83, expected_version="2.7.0", n_port=57, n_cis=35, n_ds=55, n_ovl=16, n_upd=66, n_trials=226)
        assert any("CITATION.cff" in e for e in _bad_doc83) and any("README.md" in e for e in _bad_doc83) and any("LICENSE-DATA.md" in e for e in _bad_doc83), _bad_doc83

        if _sh83.which("node"):
            _ok_html83 = _p83 / "ok.html"
            _ok_html83.write_text(
                "<script>/*noop*/</script><script>"
                'const DATA_PORT = [{"id":"EALS-001"}]; const DATA_SUM = {}; const DATA_RELEASE_META = []; const DATA_MONOGRAPHS = {};'
                'const DATA_UPDATES = [{"id":"UPD-1","post":"(1) Verified PMID:34873335 and NCT07855211."}];'
                "function splitLongClauseAtPivots(s){ return [s]; }"
                "</script>",
                encoding="utf-8",
            )
            assert _cejc83(_ok_html83) == []
            _bad_html83 = _p83 / "bad.html"
            _bad_html83.write_text(
                "<script>/*noop*/</script><script>"
                'const DATA_PORT = [{"id":"EALS-001","txt":"bad undefined value"}]; const DATA_SUM = {}; const DATA_RELEASE_META = []; const DATA_MONOGRAPHS = {};'
                'const DATA_UPDATES = [{"id":"UPD-1","post":"(1) Verified PMID:34873335 (unbalanced"}];'
                "function splitLongClauseAtPivots(s){ return [s.replace('PMID:34873335', '')]; }"
                "</script>",
                encoding="utf-8",
            )
            _bad_js83 = _cejc83(_bad_html83)
            for _jtag83 in ("JS_SPLIT_DROPPED_ACCESSION", "JS_SPLIT_UNBALANCED_PAREN", "JS_PAYLOAD_LITERAL_CORRUPTION"):
                assert any(_jtag83 in e for e in _bad_js83), f"Missing {_jtag83} in {_bad_js83}"

    _help83 = _sp83.run([sys.executable, str(ROOT / "scripts" / "build_explorer.py"), "--help"], capture_output=True, text=True, timeout=15)
    assert _help83.returncode == 0 and "--public-docs-only" in _help83.stdout, (_help83.returncode, _help83.stdout, _help83.stderr)

    if (ROOT / "scripts" / "audit_site_readability.py").is_file():
        import audit_site_readability as _asr83

        assert any("DUPLICATE_ADJACENT_WORD" in h["hit"] for h in _asr83.check_text_integrity_regressions("T", {"a": "strict subunit subunit split"}))
        assert any("UNBALANCED_BRACKETS" in h["hit"] for h in _asr83.check_text_integrity_regressions("T", {"a": "broken [bracket"}))
        assert _asr83.check_release_meta_badges([{"tag": "v2.7.0", "badge": "226 Trials · 55 Datasets · 0 Tier Changes"}])
        assert not _asr83.check_release_meta_badges([{"tag": "v2.7.0", "badge": "226 Trials · 55 Datasets"}])

    # Test 84: Governance Rulings 1-3 (DEPRIORITIZED_TESTED_REGIMEN, CANDIDATE_BIOMARKER vs ESTABLISHED_BENCHMARK, zero editorial sort overrides)
    _p4_84 = load_csv("phase4_unified_portfolio.csv")
    _by_acc84 = {r["accession_id"]: r for r in _p4_84}
    assert {r["accession_id"] for r in _p4_84 if r["epistemic_state"] == "DEPRIORITIZED_TESTED_REGIMEN"} == {"EALS-010", "EALS-048", "EALS-049", "EALS-051"}
    assert all(_by_acc84[a]["decision"] == "DROP" for a in ("EALS-010", "EALS-048", "EALS-049", "EALS-051"))
    assert {r["accession_id"] for r in _p4_84 if r["epistemic_state"] == "ESTABLISHED_BENCHMARK"} == {"EALS-003", "EALS-013", "EALS-032"}
    assert {r["accession_id"] for r in _p4_84 if r["epistemic_state"] == "CANDIDATE_BIOMARKER"} == {"EALS-017", "EALS-043", "EALS-044", "EALS-045"}
    assert all(_by_acc84[a]["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER" for a in ("EALS-003", "EALS-013", "EALS-032", "EALS-017", "EALS-043", "EALS-044", "EALS-045"))
    _p4s_dir84 = str(ROOT / "work" / "phase4_final_synthesis" / "scripts")
    if _p4s_dir84 not in sys.path:
        sys.path.insert(0, _p4s_dir84)
    import _phase4_helpers as _p4h84
    assert not hasattr(_p4h84, "BIO_EVIDENCE_PRIORITY"), "Retired editorial BIO_EVIDENCE_PRIORITY list must not exist!"
    _resorted84 = [r["accession_id"] for r in sorted(_p4_84, key=_p4h84.portfolio_sort_key)]
    assert _resorted84 == [r["accession_id"] for r in _p4_84], "phase4_unified_portfolio.csv out of sync with pure deterministic portfolio_sort_key!"
    assert _resorted84[:6] == ["EALS-001", "EALS-002", "EALS-006", "EALS-030", "EALS-031", "EALS-034"]

    # Test 85: Code hardenings — AST zero-editorial-ID sort guard, README governance/Tier-3 parity, standalone monograph Node VM runtime, & canonical label single-source
    import tempfile as _tf85
    import shutil as _sh85
    from phase4_gates import (
        check_deterministic_sort_no_id_overrides as _cdso85,
        check_public_doc_release_parity as _cpdp85,
        check_standalone_monograph_js_runtime as _csmr85,
    )
    _helpers85 = ROOT / "work" / "phase4_final_synthesis" / "scripts" / "_phase4_helpers.py"
    assert _cdso85(_helpers85) == [], _cdso85(_helpers85)
    with _tf85.TemporaryDirectory() as _td85:
        _p85 = Path(_td85)
        _bad_h85 = _p85 / "bad_helpers.py"
        _bad_h85.write_text(
            'BIO_EVIDENCE_PRIORITY = ["C001"]\n'
            'def portfolio_sort_key(row, p3a_rank_map=None, dn_idx_map=None):\n'
            '    return (0 if row["portfolio_id"] == "L05" else 1, p3a_rank_map.get(row["portfolio_id"], 9))\n',
            encoding="utf-8",
        )
        _errs_h85 = _cdso85(_bad_h85)
        assert any("BIO_EVIDENCE_PRIORITY" in e for e in _errs_h85)
        assert any("hardcoded candidate ID literal 'L05'" in e for e in _errs_h85)
        assert any("legacy rank map" in e for e in _errs_h85)

        (_p85 / "CITATION.cff").write_text('version: "2.7.0"\n', encoding="utf-8")
        (_p85 / "LICENSE-DATA.md").write_text("## 2. (`53` External Datasets)\n55 SHA-256-locked\n", encoding="utf-8")
        (_p85 / "README.md").write_text(
            "# ExploreALS v2.7: Test\n`ExploreALS v2.7`\n**57 ALS therapeutic**\n**35 1-based GRCh38**\n"
            "`55` SHA-256-locked core\n`53` external accessions\n`66`-entry Living Research Log\n"
            "**`16` participant-overlap**\n**226 verified ClinicalTrials.gov**\n"
            "- **Portfolio Partition (`57` Hypotheses):** `7` Benchmarks/Biomarkers · `16` Excluded Regimens\n"
            "- **Tier 3 Deep-Dive Monographs (`2`):** [#16 CELF5 · EALS-037](https://example.org)\n",
            encoding="utf-8",
        )
        _errs_r85 = _cpdp85(_p85, expected_version="2.7.0", n_port=57, n_cis=35, n_ds=55, n_ovl=16, n_upd=66, n_trials=226, port_rows=_p4_84)
        assert any("Established Benchmarks" in e for e in _errs_r85), _errs_r85
        assert any("Deprioritized Tested Regimens" in e for e in _errs_r85), _errs_r85
        assert any("Tier 3 monograph link contains ordinal rank prefix" in e for e in _errs_r85), _errs_r85

        if _sh85.which("node"):
            _pub_monos85 = sorted((ROOT / "reports" / "github_pages" / "docs" / "monographs").glob("EALS-*.html"))
            if not _pub_monos85:
                _pub_monos85 = sorted((ROOT / "docs" / "monographs").glob("EALS-*.html"))
            assert len(_pub_monos85) == 8 and _csmr85(_pub_monos85) == [], _csmr85(_pub_monos85)
            _bad_m85 = _p85 / "EALS-999.html"
            _bad_m85.write_text(
                "<script>const DATA_PORT = []; function renderDossierMain(){ return missingHelperFn(); } renderDossierMain();</script>",
                encoding="utf-8",
            )
            _errs_m85 = _csmr85([_bad_m85])
            assert any("STANDALONE_MONOGRAPH_JS_RUNTIME_ERR[EALS-999]" in e and "ReferenceError" in e for e in _errs_m85), _errs_m85

    import _public_taxonomy as _pt85
    assert _pt85.sanitize_public_modality("Dropped_Deprioritized_Tested_Regimen_Ropinirole") == "Deprioritized tested regimen: Ropinirole"
    assert _pt85.MONOGRAPH_SHORT_LABELS["EALS-007"] == "IL1RL1 / sST2"

    # 86. Phase 13+ Wave-0 retrospective check_work_outputs guards:
    #     DETECTED_TRUE_ALL_NULL_STATS, JSON_MOJIBAKE_OR_NAN_KEY, and CITATION_ALIAS_SURNAME_MISMATCH
    with _tf85.TemporaryDirectory() as _td86:
        _r86 = Path(_td86)
        (_r86 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r86 / "schemas" / "verified_citations_lock.json").write_text(
            _json65.dumps(
                {
                    "pmids": {
                        "40826370": {
                            "title": "TDP-43 pathology is associated with divergent protein profiles in ALS brain and spinal cord.",
                            "first_author": "Feneberg E",
                            "journal": "Acta Neuropathol Commun",
                            "pubdate": "2025 Aug 18",
                            "year": 2025,
                        },
                        "40044663": {
                            "title": "Phosphorylated tau 181 and 217 are elevated in serum and muscle of patients with amyotrophic lateral sclerosis.",
                            "first_author": "Abu-Rumeileh S",
                            "journal": "Nat Commun",
                            "pubdate": "2025 Mar 5",
                            "year": 2025,
                        },
                    },
                    "dois": {},
                    "ncts": {},
                }
            ),
            encoding="utf-8",
        )
        _out86 = _r86 / "work" / "phase13_pre_dec15" / "outputs" / "wave0_test86.json"
        _out86.parent.mkdir(parents=True, exist_ok=True)
        _clean86 = {
            "_meta": {
                "script": "00_test86.py",
                "generated_utc": "2026-12-06T00:00:00Z",
                "controls_passed": True,
                "controls_summary": {"synthetic_self_test": True},
                "strict_rfc8259": True,
                "has_adversarial_ledger": True,
            },
            "controls_passed": True,
            "controls": {"synthetic_self_test": True},
            "study_design_context": {
                "source_coverage": "Test coverage",
                "cohort_arm_reconciliation": "Test reconciliation",
                "preanalytical_and_demographic_asymmetries": "Balanced cohorts",
                "published_benchmark_target": "Test benchmark",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"r": 1.0},
            },
            "status_digest": {"n_genes": 3, "n_detected": 2, "n_citations": 2, "summary": "Verified clean Phase 13 fixture."},
            "sanity_checks": {"clean_fixture_ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["Test null"],
                "opposite_or_companion_arms": ["Test companion"],
                "unmeasured_denominators": ["Test unmeasured"],
                "status_downgrades": [],
                "confounding_notes": [],
            },
            "genes": {
                "CYFIP2": {"detected": True, "als_vs_ctrl_l2fc": -0.304, "als_vs_ctrl_p": 0.0037},
                "NEK1": {"detected": False, "als_vs_ctrl_l2fc": None, "als_vs_ctrl_p": None},
                "WT_ONLY": {"detected": True, "source": "RAW_PXD054548_DIRECT_PRESENCE_ONLY"},
            },
            "citations_verified": {
                "feneberg2025": {
                    "pmid": "40826370",
                    "doi": "10.1186/s40478-025-02084-y",
                    "first_author": "Feneberg E",
                    "journal": "Acta Neuropathol Commun",
                    "pubdate": "2025 Aug 18",
                    "year": 2025,
                    "title": "TDP-43 pathology is associated with divergent protein profiles in ALS brain and spinal cord.",
                },
                "seniorlab2025": {
                    "pmid": "40044663",
                    "doi": "10.1038/s41467-025-57144-7",
                    "first_author": "Abu-Rumeileh S",
                    "journal": "Nat Commun",
                    "pubdate": "2025 Mar 5",
                    "year": 2025,
                    "title": "Phosphorylated tau 181 and 217 are elevated in serum and muscle of patients with amyotrophic lateral sclerosis.",
                    "alias_is_senior_or_consortium": True,
                },
            },
        }
        _out86.write_text(_json65.dumps(_clean86), encoding="utf-8")
        _rep86_ok = _cwo65.audit_work_outputs(_r86, scope="active")
        assert _rep86_ok["passed"], _rep86_ok["errors"]

        # Mutate to trigger all 3 Phase 13+ Wave-0 retrospective guards
        _bad86 = _json65.loads(_json65.dumps(_clean86))
        _bad86["genes"]["BAD_NULL"] = {"detected": True, "als_vs_ctrl_l2fc": None, "als_vs_ctrl_p": None}
        _bad86["wingo_row"] = {"Trait": "Amyotrophic Lateral Sclerosis\u00ac\u2020", "nan": None}
        _bad86["citations_verified"]["feneberg2025"] = {
            "pmid": "40044663",
            "doi": "10.1038/s41467-025-57144-7",
            "first_author": "Abu-Rumeileh S",
            "journal": "Nat Commun",
            "pubdate": "2025 Mar 5",
            "year": 2025,
            "title": "Phosphorylated tau 181 and 217 are elevated in serum and muscle of patients with amyotrophic lateral sclerosis.",
        }
        _out86.write_text(_json65.dumps(_bad86), encoding="utf-8")
        _rep86_bad = _cwo65.audit_work_outputs(_r86, scope="active")
        assert not _rep86_bad["passed"], "Expected Phase 13+ Wave-0 retrospective guards to fail"
        for _tag86 in (
            "DETECTED_TRUE_ALL_NULL_STATS",
            "JSON_MOJIBAKE_OR_NAN_KEY",
            "CITATION_ALIAS_SURNAME_MISMATCH",
        ):
            assert any(_tag86 in e for e in _rep86_bad["errors"]), f"Missing {_tag86} in {_rep86_bad['errors']}"

    # 87. Phase 13+ Wave-1 retrospective code gates:
    #     (1) io_guards.load_locked_citations strict DOI parity & auto-backfill
    #     (2) check_work_outputs NON_OK_MODEL_NUMERIC_STAT_LEAK
    #     (3) check_work_outputs HARDCODED_STAT_IN_DIGEST_OR_SPEC (AST f-string-aware)
    with _tf85.TemporaryDirectory() as _td87:
        _r87 = Path(_td87)
        (_r87 / "schemas").mkdir(parents=True, exist_ok=True)
        _lock87_fp = _r87 / "schemas" / "verified_citations_lock.json"
        _lock87_fp.write_text(
            _json65.dumps(
                {
                    "pmids": {
                        "39548852": {
                            "title": "Longitudinal Cerebrospinal Fluid Proteomics in Amyotrophic Lateral Sclerosis.",
                            "first_author": "Dellar ER",
                            "journal": "Ann Neurol",
                            "pubdate": "2025 Feb",
                            "doi": "10.1002/ana.27133",
                        },
                        "41803120": {
                            "title": "Nuclear TDP-43 depletion drives selective vulnerability in human motor cortex.",
                            "first_author": "Ruf WP",
                            "journal": "Nat Commun",
                            "pubdate": "2026 Mar",
                        },
                        "33226425": {
                            "title": "Effect of Ezogabine on Cortical and Spinal Motor Neuron Excitability in ALS.",
                            "first_author": "Wainger BJ",
                            "journal": "JAMA Neurol",
                            "pubdate": "2021 Feb",
                        },
                    },
                    "dois": {
                        "10.1038/s41467-026-69944-6": {
                            "title": "Nuclear TDP-43 depletion drives selective vulnerability in human motor cortex.",
                            "first_author": "Ruf WP",
                            "journal": "Nat Commun",
                            "year": 2026,
                        },
                        "10.1038/s41593-025-02096-w": {
                            "title": "TDP-43 loss induces KCNQ2 exon 5 skipping and neuronal hyperexcitability.",
                            "first_author": "Joseph BJ",
                            "journal": "Nat Neurosci",
                            "year": 2025,
                        },
                    },
                    "ncts": {},
                }
            ),
            encoding="utf-8",
        )
        # Gate 1 positive: auto-backfill from pmids.doi and uniquely title-matched dois + explicit doi_live_verified
        _ok87_cits = _llc(
            {
                "dellar2025": {"pmid": "39548852"},
                "ruf2026": {"pmid": "41803120"},
                "wainger2021": {"pmid": "33226425", "doi": "10.1001/jamaneurol.2020.4300", "doi_live_verified": True},
            },
            lock_path=_lock87_fp,
        )
        assert _ok87_cits["dellar2025"]["doi"] == "10.1002/ana.27133", _ok87_cits["dellar2025"]
        assert _ok87_cits["ruf2026"]["doi"] == "10.1038/s41467-026-69944-6", _ok87_cits["ruf2026"]
        assert _ok87_cits["wainger2021"]["doi"] == "10.1001/jamaneurol.2020.4300", _ok87_cits["wainger2021"]

        # Gate 1 negative A: caller DOI disagrees with locked PMID doi
        try:
            _llc({"dellar2025": {"pmid": "39548852", "doi": "10.1002/acn3.52302"}}, lock_path=_lock87_fp)
            raise AssertionError("Expected ValueError on CALLER_DOI_MISMATCH_VS_LOCKED_PMID")
        except ValueError as _e87a:
            assert "CALLER_DOI_MISMATCH_VS_LOCKED_PMID" in str(_e87a), _e87a

        # Gate 1 negative B: caller passes a sibling paper's locked DOI on a PMID
        try:
            _llc({"ruf2026": {"pmid": "41803120", "doi": "10.1038/s41593-025-02096-w"}}, lock_path=_lock87_fp)
            raise AssertionError("Expected ValueError on CALLER_DOI_CROSS_PAPER_MISMATCH")
        except ValueError as _e87b:
            assert "CALLER_DOI_CROSS_PAPER_MISMATCH" in str(_e87b), _e87b

        # Gate 1 negative C: caller passes a memory-typed unlocked DOI without doi_live_verified=True
        try:
            _llc({"ruf2026": {"pmid": "41803120", "doi": "10.1038/s41467-026-70546-3"}}, lock_path=_lock87_fp)
            raise AssertionError("Expected KeyError on UNLOCKED_CALLER_DOI_ON_PMID")
        except KeyError as _e87c:
            assert "UNLOCKED_CALLER_DOI_ON_PMID" in str(_e87c), _e87c

        # Gates 2 & 3 positive: clean Phase 13 output + clean analytical script
        _p13_out87 = _r87 / "work" / "phase13_pre_dec15" / "outputs" / "wave1_test87.json"
        _p13_scr87 = _r87 / "work" / "phase13_pre_dec15" / "scripts" / "01_wave1_test87.py"
        _p13_out87.parent.mkdir(parents=True, exist_ok=True)
        _p13_scr87.parent.mkdir(parents=True, exist_ok=True)
        _p13_scr87.write_text(
            "def main():\n"
            "    p_val, mde = 0.032, 1.079\n"
            "    study_design_context = {'published_benchmark_target': 'Published benchmark p=0.0012'}\n"
            "    prm_spec = {\n"
            "        'rationale': f'Observed p={p_val:.3g}, MDE80={mde:.3f}; target MDE80 <= 0.25.',\n"
            "    }\n"
            "    status_digest = {'summary': f'Clean dynamic p={p_val:.3g}'}\n"
            "    return study_design_context, prm_spec, status_digest\n",
            encoding="utf-8",
        )
        _clean87 = {
            "_meta": {
                "script": "01_wave1_test87.py",
                "generated_utc": "2026-12-06T00:00:00Z",
                "controls_passed": True,
                "controls_summary": {"synthetic_self_test": True},
                "strict_rfc8259": True,
                "has_adversarial_ledger": True,
            },
            "controls_passed": True,
            "controls": {"synthetic_self_test": True},
            "study_design_context": {
                "source_coverage": "Test",
                "cohort_arm_reconciliation": "Test",
                "preanalytical_and_demographic_asymmetries": "Balanced",
                "published_benchmark_target": "Published benchmark p=0.0012",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True,
                "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True,
                "published_benchmark_summary": {"r": 1.0},
            },
            "status_digest": {"n_genes": 2, "n_citations": 1, "summary": "Clean dynamic Dellar 2025 fixture."},
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["Null arm"],
                "opposite_or_companion_arms": ["Companion arm"],
                "unmeasured_denominators": ["Unmeasured arm"],
                "status_downgrades": [],
                "confounding_notes": [],
            },
            "models": {
                "SNAP25": {"status": "BLOCKED_RANK_DEFICIENT", "beta_case": None, "p_hc3": None},
            },
            "citations_verified": {
                "dellar2025": _ok87_cits["dellar2025"],
            },
        }
        _p13_out87.write_text(_json65.dumps(_clean87), encoding="utf-8")
        _rep87_ok = _cwo65.audit_work_outputs(_r87, scope="active")
        assert _rep87_ok["passed"], _rep87_ok["errors"]

        # Gates 2 & 3 negative: blocked model leaking p_hc3=1.0 + hardcoded stats inside rationale/status_digest
        _bad87 = _json65.loads(_json65.dumps(_clean87))
        _bad87["models"]["SNAP25"] = {"status": "BLOCKED_RANK_DEFICIENT", "beta_case": 0.0, "p_hc3": 1.0}
        _p13_out87.write_text(_json65.dumps(_bad87), encoding="utf-8")
        _p13_scr87.write_text(
            "def main():\n"
            "    n_obs = 50\n"
            "    prm_spec = {'rationale': f'Observed n={n_obs} with MDE80 ~ 1.0 and r > 0.98'}\n"
            "    status_digest = {'summary': 'Hardcoded p=0.032 across all 5 cohorts'}\n"
            "    return prm_spec, status_digest\n",
            encoding="utf-8",
        )
        _rep87_bad = _cwo65.audit_work_outputs(_r87, scope="active")
        assert not _rep87_bad["passed"], "Expected Wave-1 retrospective guards to fail"
        assert any("NON_OK_MODEL_NUMERIC_STAT_LEAK" in e for e in _rep87_bad["errors"]), _rep87_bad["errors"]
        _hs87 = [e for e in _rep87_bad["errors"] if "HARDCODED_STAT_IN_DIGEST_OR_SPEC" in e]
        assert len(_hs87) >= 2, _rep87_bad["errors"]

    # 88. Phase 13 Wave-2 Retrospective Code Gates:
    #     (1) mmcif_parser CRYSTALLIZATION_BUFFERS (CIT/ACT/MES/TRS/EPE/MPD excluded from ligand_atoms)
    #         + parse_xray_unit_cell_and_symmetry (None on cryo-EM 1x1x1) + compute_oligomeric_highlight_distances
    #           (X-ray P 21 21 2 (0,0,-1) symmetry mate + interior oligomeric triad copy over retracted outlier copy)
    #     (2) check_work_outputs UNCORRECTED_MULTI_TARGET_PVAL_PANEL (Phase 13 Wave 2+ & Phase 14+)
    #     (3) check_work_outputs PROSE_VS_FIELD_ALERT_CONTRADICTION (Brenk/PAINS NONE vs positive alert + covalent vs H-bond)
    from carbon_als.mmcif_parser import (
        CRYSTALLIZATION_BUFFERS as _cb88,
        SOLVENT_AND_IONS as _si88,
        compute_oligomeric_highlight_distances as _cohd88,
        load_mmcif_structure as _lms88,
        parse_xray_unit_cell_and_symmetry as _pxym88,
    )

    assert {"CIT", "ACT", "MES", "TRS", "EPE", "MPD"}.issubset(_cb88) and _cb88.issubset(_si88)
    with _tf85.TemporaryDirectory() as _td88:
        _r88 = Path(_td88)
        # Gate 1A: Cryo-EM 1x1x1 dummy cell returns None & excludes CIT buffer while keeping real drug AEV
        _em_cif88 = _r88 / "syn_em.cif"
        _em_cif88.write_text(
            "data_SYNEM\n"
            "_cell.length_a 1.00\n_cell.length_b 1.00\n_cell.length_c 1.00\n"
            "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n"
            "_symmetry.space_group_name_H-M 'P 1'\n"
            "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n"
            "_atom_site.label_atom_id\n_atom_site.label_alt_id\n_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n_atom_site.label_seq_id\n_atom_site.auth_seq_id\n"
            "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n"
            "ATOM 1 N N . ARG A 1 570 0.0 0.0 0.0 1.0 20.0\n"
            "HETATM 2 C C1 . CIT A . 901 1.0 1.0 1.0 1.0 20.0\n"
            "HETATM 3 C C2 . AEV A . 902 2.0 0.0 0.0 1.0 20.0\n",
            encoding="utf-8",
        )
        assert _pxym88(_em_cif88) is None
        _st_em88 = _lms88(_em_cif88)
        assert {a.comp_id for a in _st_em88.ligand_atoms} == {"AEV"}, _st_em88.ligand_atoms

        # Gate 1B: X-ray P 21 21 2 crystal (c=33.0 A) where Trp662 at z=30.0 contacts ligand at z=0.3 via (0,0,-1) mate (3.3 A!),
        # AND interior copy B:801 (Glu642=2.8 A) is selected over retracted copy A:801 (Glu642=6.5 A)!
        _xr_cif88 = _r88 / "syn_xray.cif"
        _xr_cif88.write_text(
            "data_SYNXR\n"
            "_cell.length_a 87.0\n_cell.length_b 117.0\n_cell.length_c 33.0\n"
            "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n"
            "_symmetry.space_group_name_H-M 'P 21 21 2'\n"
            "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n"
            "_atom_site.label_atom_id\n_atom_site.label_alt_id\n_atom_site.label_comp_id\n"
            "_atom_site.auth_asym_id\n_atom_site.label_seq_id\n_atom_site.auth_seq_id\n"
            "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
            "_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n"
            "ATOM 1 N NH1 . ARG A 1 570 10.0 10.0 3.0 1.0 20.0\n"
            "ATOM 2 O OE1 . GLU A 2 642 16.5 10.0 0.3 1.0 20.0\n"
            "ATOM 3 C CH2 . TRP A 3 662 10.0 10.0 30.0 1.0 20.0\n"
            "ATOM 4 N NH1 . ARG B 1 570 40.0 40.0 3.0 1.0 20.0\n"
            "ATOM 5 O OE1 . GLU B 2 642 42.8 40.0 0.3 1.0 20.0\n"
            "ATOM 6 C CH2 . TRP B 3 662 40.0 40.0 30.0 1.0 20.0\n"
            "HETATM 7 O O1 . Q1F A . 801 10.0 10.0 0.3 1.0 20.0\n"
            "HETATM 8 O O1 . Q1F B . 801 40.0 40.0 0.3 1.0 20.0\n",
            encoding="utf-8",
        )
        _sym88 = _pxym88(_xr_cif88)
        assert _sym88 is not None and _sym88["space_group"] == "P 21 21 2" and len(_sym88["sg_ops"]) == 4
        _st_xr88 = _lms88(_xr_cif88)
        _oh88 = _cohd88(
            _st_xr88, "Q1F", [570, 642, 662],
            cif_path=_xr_cif88, exptl_method="X-RAY DIFFRACTION", triad_residues=(570, 642, 662),
        )
        assert _oh88["ligand_instance"] == "B:Q1F801", _oh88
        assert _oh88["n_ligand_instances_evaluated"] == 2 and _oh88["n_interior_triad_sites_lt_4_5A"] == 1, _oh88
        assert abs(_oh88["642"]["min_heavy_dist_A"] - 2.8) < 1e-3, _oh88
        assert abs(_oh88["662"]["min_heavy_dist_A"] - 3.3) < 1e-3, _oh88
        assert "CRYSTAL_SYMM_MATE" in _oh88["662"]["contact_source"] and _oh88["662"]["is_trans_chain"] is True, _oh88

        # Gates 2 & 3: UNCORRECTED_MULTI_TARGET_PVAL_PANEL + PROSE_VS_FIELD_ALERT_CONTRADICTION
        (_r88 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk88_fp = _r88 / "schemas" / "verified_citations_lock.json"
        _lk88_fp.write_text(
            _json65.dumps({
                "pmids": {
                    "39548852": {
                        "title": "Longitudinal Cerebrospinal Fluid Proteomics in Amyotrophic Lateral Sclerosis.",
                        "first_author": "Dellar ER", "journal": "Ann Neurol", "pubdate": "2025 Feb", "doi": "10.1002/ana.27133",
                    },
                },
                "dois": {}, "ncts": {},
            }),
            encoding="utf-8",
        )
        _cits88 = _llc({"dellar2025": {"pmid": "39548852"}}, lock_path=_lk88_fp)
        _out88 = _r88 / "work" / "phase13_pre_dec15" / "outputs" / "wave2_test88.json"
        _out88.parent.mkdir(parents=True, exist_ok=True)
        _clean88 = {
            "_meta": {
                "script": "02_wave2_test88.py", "generated_utc": "2026-12-06T00:00:00Z",
                "controls_passed": True, "controls_summary": {"ok": True},
                "strict_rfc8259": True, "has_adversarial_ledger": True,
            },
            "controls_passed": True, "controls": {"ok": True},
            "study_design_context": {
                "source_coverage": "Test", "cohort_arm_reconciliation": "Test",
                "preanalytical_and_demographic_asymmetries": "Balanced", "published_benchmark_target": "Dellar 2025",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True},
            },
            "status_digest": {
                "n_genes": 6, "n_citations": 1,
                "summary": "dHNN shows RDKit Brenk=NONE (catalog misses aryl c-N=O); Dellar 2025 clean.",
            },
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["Null arm"], "opposite_or_companion_arms": ["Companion arm"],
                "unmeasured_denominators": ["Unmeasured arm"], "status_downgrades": [], "confounding_notes": [],
            },
            "citations_verified": {"dellar2025": _cits88["dellar2025"]},
            "parent_panel": [
                {
                    "name": "dHNN_7DJT", "brenk_alerts_count": 0, "brenk_alerts_summary": "NONE",
                    "pains_alerts_count": 0, "pains_alerts_summary": "NONE",
                    "mechanistic_safety_override": "Electrophilic aryl nitroso; RDKit Brenk misses aryl c-N=O.",
                },
            ],
            "structures": {
                "7DJT": {
                    "target_family": "SARM1_ARM_COVALENT",
                    "primary_ligand_selection": {
                        "closest_atom_pair": {"chemistry_note": "Covalent S-N linkage (NOT a non-covalent H-bond)"},
                    },
                },
            },
            "myeloid_panel": {
                g: {"within_patient_longitudinal": {"exact_signflip_p": 0.05, "signflip_bh_fdr": 0.15}}
                for g in ("CHIT1", "CHI3L1", "GPNMB", "CD163", "NPTX2", "VGF")
            },
            "loo_sensitivity": {
                g: {"p_hc3": 0.01} for g in ("CHIT1", "CHI3L1", "GPNMB", "CD163", "NPTX2")
            },
        }
        _out88.write_text(_json65.dumps(_clean88), encoding="utf-8")
        _rep88_ok = _cwo65.audit_work_outputs(_r88, scope="active")
        assert _rep88_ok["passed"], _rep88_ok["errors"]

        # Negative: strip BH-FDR from myeloid_panel + inject Brenk alert contradiction (row & digest) + covalent H-bond
        _bad88 = _json65.loads(_json65.dumps(_clean88))
        for _g88 in _bad88["myeloid_panel"].values():
            del _g88["within_patient_longitudinal"]["signflip_bh_fdr"]
        _bad88["parent_panel"][0]["mechanistic_safety_override"] = "Electrophilic warhead (Brenk nitroso alert)."
        _bad88["status_digest"]["summary"] = "Administered dHNN (Brenk nitroso alert) verified."
        _bad88["structures"]["7DJT"]["primary_ligand_selection"]["closest_atom_pair"]["chemistry_note"] = (
            "Canonical polar H-bond / catalytic polar contact"
        )
        _out88.write_text(_json65.dumps(_bad88), encoding="utf-8")
        _rep88_bad = _cwo65.audit_work_outputs(_r88, scope="active")
        assert not _rep88_bad["passed"], "Expected Wave-2 retrospective guards to fail"
        assert any("UNCORRECTED_MULTI_TARGET_PVAL_PANEL" in e for e in _rep88_bad["errors"]), _rep88_bad["errors"]
        assert any("PROSE_VS_FIELD_ALERT_CONTRADICTION" in e and "total=3" in e for e in _rep88_bad["errors"]), _rep88_bad["errors"]

    # 89. Phase 13 Wave-3 Retrospective Code Gates:
    #     (1) extract_work_citations lock-aware retraction separation + atomic excluded-notice scrubbing across all 4 buckets;
    #     (2) widened DOUBLE_NEGATIVE_DETECTION_PHRASE ('fails 0/5' / 'misses across 0/4' inverted double negatives);
    #     (3) EMPIRICAL_OUTCOME_IN_BALLOT_CONTROL AST guard on Phase 13+ synthesis/ballot scripts.
    from carbon_als.io_guards import extract_work_citations as _ewc89
    _lk89 = {
        "pmids": {
            "28388050": {"doi": "10.1021/retracted.known", "retracted": True, "retraction_notice_pmid": "30717590"},
            "99998888": {"doi": "10.1000/retracted.unexpected", "retracted": True, "retraction_notice_pmid": "99998889"},
            "42906629": {"title": "Crosslink Bug Locked Edge Case"},
            "36754049": {"title": "Locked Without DOI"},
        },
        "dois": {},
        "ncts": {},
    }
    _up89 = {
        "W0": {
            "citations_verified": {
                "bug": {"pmid": "42906629", "doi": "10.1016/bug.crosslink", "title": "Crosslink Bug"},
                "bug_orphan_doi": {"doi": "10.1016/bug.crosslink", "title": "Same Bug DOI Without PMID"},
                "admin": {"pmid_live_verified": "40791023", "doi": "10.1002/admin.typo", "title": "Admin Typo"},
                "err": {"pmid_live_verified": "41581503", "doi": "10.1016/j.cell.err", "title": "Substantive Erratum"},
                "backfill": {"pmid": "36754049", "doi": "10.1016/j.cell.parent", "title": "Locked Without DOI"},
            }
        },
        "W2": {
            "citations_verified": {
                "good_new": {"pmid_live_verified": "35750034", "doi": "10.1016/j.cell.tmem", "title": "Hu 2022"},
                "known_ret": {"pmid": "28388050", "doi": "10.1021/retracted.known", "title": "Rankovic"},
                "unexp_ret": {"pmid": "99998888", "doi": "10.1000/retracted.unexpected", "title": "Unexpected Retracted"},
            }
        },
    }
    _cd89 = _ewc89(
        _up89,
        _lk89,
        substantive_erratum_pmids={"41581503"},
        excluded_notice_pmids={"42906629", "40791023"},
        known_non_gating_retracted_pmids={"28388050"},
    )
    assert set(_cd89["net_new_research_pmids"].keys()) == {"35750034"}, _cd89["net_new_research_pmids"]
    assert set(_cd89["net_new_erratum_pmids"].keys()) == {"41581503"}, _cd89["net_new_erratum_pmids"]
    assert set(_cd89["doi_backfills_for_locked_pmids"].keys()) == {"10.1016/j.cell.parent"}, _cd89["doi_backfills_for_locked_pmids"]
    assert "10.1016/bug.crosslink" not in _cd89["net_new_dois_unlocked_papers"], _cd89["net_new_dois_unlocked_papers"]
    assert "10.1002/admin.typo" not in _cd89["net_new_dois_unlocked_papers"], _cd89["net_new_dois_unlocked_papers"]
    assert len(_cd89["non_preprint_dois_missing_pmid"]) == 0, _cd89["non_preprint_dois_missing_pmid"]
    assert _cd89["known_retracted_non_gating_seen"] == ["W2:known_ret (PMID:28388050)"], _cd89["known_retracted_non_gating_seen"]
    assert _cd89["retracted_primary_seen"] == ["W2:unexp_ret"], _cd89["retracted_primary_seen"]
    assert set(_cd89["retracted_seen"]) == {"W2:known_ret", "W2:unexp_ret"}, _cd89["retracted_seen"]

    with tempfile.TemporaryDirectory() as _td89:
        _r89 = Path(_td89)
        (_r89 / "schemas").mkdir(parents=True, exist_ok=True)
        _lk89_fp = _r89 / "schemas" / "verified_citations_lock.json"
        _lk89_fp.write_text(
            _json65.dumps({
                "pmids": {
                    "39548852": {
                        "title": "Longitudinal Cerebrospinal Fluid Proteomics in Amyotrophic Lateral Sclerosis.",
                        "first_author": "Dellar ER", "journal": "Ann Neurol", "pubdate": "2025 Feb", "doi": "10.1002/ana.27133",
                    },
                },
                "dois": {}, "ncts": {},
            }),
            encoding="utf-8",
        )
        _cits89 = _llc({"dellar2025": {"pmid": "39548852"}}, lock_path=_lk89_fp)
        _out89 = _r89 / "work" / "phase13_pre_dec15" / "outputs" / "wave3_test89_ballot.json"
        _sc89 = _r89 / "work" / "phase13_pre_dec15" / "scripts" / "03a_wave3_test89_ballot.py"
        _out89.parent.mkdir(parents=True, exist_ok=True)
        _sc89.parent.mkdir(parents=True, exist_ok=True)
        _clean_j89 = {
            "_meta": {
                "script": "03a_wave3_test89_ballot.py", "generated_utc": "2026-12-06T00:00:00Z",
                "controls_passed": True, "controls_summary": {"ok": True},
                "strict_rfc8259": True, "has_adversarial_ledger": True,
            },
            "controls_passed": True, "controls": {"ok": True},
            "study_design_context": {
                "source_coverage": "Test", "cohort_arm_reconciliation": "Test",
                "preanalytical_and_demographic_asymmetries": "Balanced", "published_benchmark_target": "Dellar 2025",
            },
            "calibration_gate": {
                "synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True},
                "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True},
            },
            "status_digest": {
                "n_controls": 5, "n_citations": 1,
                "summary": "Munich BA6 passes 0/5 canonical neurodegeneration positive controls (0/5 failed check OK); Dellar 2025 clean.",
            },
            "sanity_checks": {"ok": True},
            "contradictions_and_exclusions": {
                "adjusted_nulls": ["Null arm"], "opposite_or_companion_arms": ["Companion arm"],
                "unmeasured_denominators": ["Unmeasured arm"], "status_downgrades": [], "confounding_notes": [],
            },
            "citations_verified": {"dellar2025": _cits89["dellar2025"]},
        }
        _clean_s89 = (
            "def run_synthetic_self_test(r):\n"
            "    assert r['eligible'] is False\n"
            "    return True\n\n"
            "def main(tmem_res, upstream_is_promote, urgent_req, n_t12_direct, n_verdict_chg):\n"
            "    controls = {\n"
            "        'ballot_conc': tmem_res['eligible'] == upstream_is_promote,\n"
            "        'urgent_conc': urgent_req == (n_t12_direct > 0 or n_verdict_chg > 0),\n"
            "    }\n"
            "    return controls\n"
        )
        _out89.write_text(_json65.dumps(_clean_j89), encoding="utf-8")
        _sc89.write_text(_clean_s89, encoding="utf-8")
        _rep89_ok = _cwo65.audit_work_outputs(_r89, scope="active")
        assert _rep89_ok["passed"], _rep89_ok["errors"]

        # Negative: inverted double-negative 'fails 0/5' + empirical outcome assert & control hardcheck
        _bad_j89 = _json65.loads(_json65.dumps(_clean_j89))
        _bad_j89["status_digest"]["summary"] = "Munich BA6 fails 0/5 canonical neurodegeneration controls; Dellar 2025."
        _bad_s89 = (
            "def main(tmem_res, urgent_erratum_required, n_t12_direct):\n"
            "    assert tmem_res['eligible'] is False\n"
            "    controls = {\n"
            "        'urgent_bad': urgent_erratum_required is False and n_t12_direct == 0,\n"
            "    }\n"
            "    return controls\n"
        )
        _out89.write_text(_json65.dumps(_bad_j89), encoding="utf-8")
        _sc89.write_text(_bad_s89, encoding="utf-8")
        _rep89_bad = _cwo65.audit_work_outputs(_r89, scope="active")
        assert not _rep89_bad["passed"], "Expected Wave-3 retrospective guards to fail"
        assert any("DOUBLE_NEGATIVE_DETECTION_PHRASE" in e and "fails 0/5" in e for e in _rep89_bad["errors"]), _rep89_bad["errors"]
        _emp_errs89 = [e for e in _rep89_bad["errors"] if "EMPIRICAL_OUTCOME_IN_BALLOT_CONTROL" in e]
        assert len(_emp_errs89) >= 3, _rep89_bad["errors"]

    # 90. Phase 13 Wave-4 Retrospective Shared Fine-Mapping & QTL-Sign Hardening:
    #     (1) carbon_als.finemapping.harmonize_beta_strict (strict palindrome EAF & strand-flip guard);
    #     (2) carbon_als.finemapping.cojo_conditional_one (exact unequal-MAF OLS parity + hard VIF>=5.0 refusal);
    #     (3) carbon_als.finemapping.check_smr_gwas_lower_bound (Zhu 2016 T_SMR < Z_g^2 algebraic proof);
    #     (4) carbon_als.finemapping.resolve_cp5_qtl_sign_key (Bryois->bry_sign, MiGA/Humphrey->hum_sign, unknown raises)
    #         + compute_dprime_bound + Phase 13+ MIGA_WRONG_BRY_SIGN_KEY AST gate.
    from carbon_als.finemapping import (
        check_smr_gwas_lower_bound as _smr_lb90,
        cojo_conditional_one as _cojo90,
        compute_dprime_bound as _dp90,
        harmonize_beta_strict as _harm90,
        resolve_cp5_qtl_sign_key as _qsign90,
    )

    assert _harm90("A", "G", "A", "G", 0.25) == 0.25
    assert _harm90("A", "G", "G", "A", 0.25) == -0.25
    assert _harm90("A", "G", "T", "C", 0.25) == 0.25
    assert _harm90("A", "G", "C", "T", 0.25) == -0.25
    assert _harm90("A", "T", "A", "T", 0.25, f_ref=0.20, f_src=0.22) == 0.25
    assert _harm90("A", "T", "T", "A", 0.25, f_ref=0.20, f_src=0.79) == -0.25
    assert _harm90("A", "T", "A", "T", 0.25, f_ref=0.49, f_src=0.49) is None  # ambiguous EAF
    assert _harm90("A", "T", "A", "T", 0.25, f_ref=None, f_src=0.20) is None  # missing EAF
    assert _harm90("A", "T", "A", "T", 0.25, f_ref=0.20, f_src=0.80) is None  # strand flip on identical letters

    # COJO collinearity refusal on SARM1-like nested L1-L2 haplotype + exact 2-SNP well-conditioned match
    _R90_nested = np.array([
        [1.0, 0.5438, -0.5200],
        [0.5438, 1.0, 0.4400],
        [-0.5200, 0.4400, 1.0],
    ])
    _c90_hi = _cojo90(0, [1, 2], np.array([0.08, 0.04, -0.01]), np.array([0.015, 0.014, 0.016]), np.array([60000.0, 60000.0, 60000.0]), _R90_nested)
    assert _c90_hi["status"] == "BLOCKED_HIGH_VIF_GE_5" and _c90_hi["vif"] >= 5.0 and _c90_hi["beta_cond"] is None, _c90_hi
    _c90_ok = _cojo90(0, [1], np.array([0.08, 0.04, -0.01]), np.array([0.015, 0.014, 0.016]), np.array([60000.0, 60000.0, 60000.0]), _R90_nested)
    assert _c90_ok["status"] == "OK" and _c90_ok["vif"] < 2.0 and _c90_ok["p_cond"] is not None, _c90_ok
    assert _cojo90(1, [1], np.array([0.08, 0.04]), np.array([0.015, 0.014]), np.array([60000.0, 60000.0]), np.eye(2))["status"] == "IS_CONDITIONING_SNP"

    # SMR algebraic lower bound: SARM1 Wingo Table S11 SMR p=1.930153e-7 requires |Z_GWAS| > 5.2059
    _lb90 = _smr_lb90(1.930153e-7, {"L1_rs2239910": 2.93, "L2_rs9910163": 0.60, "L3_rs241775": 3.55, "rs739439": 5.35})
    assert 5.20 < _lb90["strict_min_abs_z_gwas"] < 5.21, _lb90
    assert _lb90["candidates"]["L1_rs2239910"]["can_drive_smr_alone"] is False
    assert _lb90["candidates"]["rs739439"]["can_drive_smr_alone"] is True

    # Canonical cp5_q1 QTL sign key + |D'| bound + MIGA_WRONG_BRY_SIGN_KEY AST gate
    assert _qsign90("Bryois_Microglia") == "bry_sign"
    assert _qsign90("MiGA_THA") == "hum_sign"
    assert _qsign90("Humphrey_Lumbar_splicing") == "hum_sign"
    _qsign90_raised = False
    try:
        _qsign90("UnknownResource")
    except ValueError:
        _qsign90_raised = True
    assert _qsign90_raised, "Expected ValueError on unknown QTL resource"
    assert 0.90 < (_dp90(0.5438, 0.1978, 0.4304) or 0.0) <= 1.0

    with tempfile.TemporaryDirectory() as _td90:
        _r90 = Path(_td90)
        (_r90 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r90 / "schemas" / "verified_citations_lock.json").write_text(_json65.dumps({"pmids": {}, "dois": {}, "ncts": {}}), encoding="utf-8")
        _sc90 = _r90 / "work" / "phase13_pre_dec15" / "scripts" / "04b_test90_miga.py"
        _sc90.parent.mkdir(parents=True, exist_ok=True)
        _sc90.write_text(
            "def f(cp5_cache, gwas):\n"
            "    for reg, rmap in cp5_cache['miga_data'].items():\n"
            "        s = gwas.get('hum_sign', 0)\n"
            "    return s\n",
            encoding="utf-8",
        )
        _rep90_ok = _cwo65.audit_work_outputs(_r90, scope="active")
        assert not any("MIGA_WRONG_BRY_SIGN_KEY" in e for e in _rep90_ok["errors"]), _rep90_ok["errors"]
        _sc90.write_text(
            "def f(cp5_cache, gwas):\n"
            "    for reg, rmap in cp5_cache['miga_data'].items():\n"
            "        s = gwas.get('bry_sign', 0)\n"
            "    return s\n",
            encoding="utf-8",
        )
        _rep90_bad = _cwo65.audit_work_outputs(_r90, scope="active")
        assert any("MIGA_WRONG_BRY_SIGN_KEY" in e for e in _rep90_bad["errors"]), _rep90_bad["errors"]

    # 91. Phase 13 Wave-4E/4F Retrospective Release Guards & Phase 13+ check_work_outputs Gates:
    #     (1) carbon_als.release_guards.audit_target_matrix_blast_radius (bi-directional closure);
    #     (2) carbon_als.release_guards.audit_watch_card_abstract_caveats (LOQ/exploratory/preclinical/pipe);
    #     (3) carbon_als.release_guards.check_multitissue_threshold_scope (MN vs SpC1 disclosure);
    #     (4) carbon_als.release_guards.parse_negation_safe_boolean (rejects '0 ALS/FTD GWAS');
    #     (5) carbon_als.release_guards.check_paginated_api_completeness (lossless + stride mismatch);
    #     (6) Phase 13+ check_work_outputs gates: FIXED_CURSOR_STRIDE_IN_PAGINATION,
    #         TIMESTAMP_ONLY_BALLOT_VERIFIER, BLUEPRINT_MATRIX_MISSING_DISK_FILE,
    #         BLUEPRINT_MATRIX_DUPLICATE_PATH, UNESCAPED_PIPE_IN_TABLE_CELL_STRING, and
    #         MULTITISSUE_UNQUALIFIED_THRESHOLD_CLAIM.
    from carbon_als.release_guards import (
        audit_target_matrix_blast_radius as _br91,
        audit_watch_card_abstract_caveats as _wc91,
        check_multitissue_threshold_scope as _mt91,
        check_paginated_api_completeness as _pg91,
        parse_negation_safe_boolean as _nb91,
    )

    # (a) Negation-safe boolean text parser
    _nb_neg = _nb91("0 ALS/FTD GWAS credible sets; 0 Mendelian motor-neuropathy OMIM entries", [r"\bGWAS\b", r"\bMendelian\b", r"\bOMIM\b"])
    assert _nb_neg["matched"] is False and len(_nb_neg["negated_matches"]) == 3, _nb_neg
    _nb_pos = _nb91("0 ALS GWAS; Autosomal recessive Mendelian DSMA5 (OMIM #614881)", [r"\bGWAS\b", r"\bMendelian\b", r"\bOMIM\b"])
    assert _nb_pos["matched"] is True and len(_nb_pos["affirmed_matches"]) == 2 and len(_nb_pos["negated_matches"]) == 1, _nb_pos

    # (b) Multi-tissue threshold scoping (MN passes <5%, SpC1 breaches at -5.13%)
    _mt_rows = [
        {"interval_id": "w1", "mn_med": -2.87, "sp_med": -3.58},
        {"interval_id": "w2", "mn_med": -3.11, "sp_med": -5.13},
    ]
    _mt_all = _mt91(_mt_rows, metric_cols=("mn_med", "sp_med"), threshold=5.0, claimed_scope="all_tissues")
    assert _mt_all["passed"] is False and len(_mt_all["breaches_by_col"]["sp_med"]) == 1, _mt_all
    _mt_mn = _mt91(_mt_rows, metric_cols=("mn_med", "sp_med"), threshold=5.0, claimed_scope="single_tissue", single_tissue_col="mn_med")
    assert _mt_mn["passed"] is True and _mt_mn["requires_secondary_tissue_disclosure"] is True, _mt_mn

    # (c) Watch-card raw abstract caveat conservation + pipe leak detection
    _abs91 = {
        "P1": "CSF kappa-FLC concentrations were below the assay detection limit in most patients, so prognostic findings rely on imputation and should be regarded as exploratory and hypothesis-generating.",
        "P2": "In TDP-43 mouse models, elevated skeletal-muscle autophagic flux covaries with early weight loss.",
    }
    _wc_bad = _wc91(
        [
            {"record_id": "P1", "verified_finding": "Higher K-index associates with shorter survival (|chi| effect)."},
            {"record_id": "P2", "verified_finding": "Elevated skeletal-muscle autophagic flux covaries with weight loss."},
        ],
        _abs91,
    )
    assert _wc_bad["passed"] is False and "P1" in _wc_bad["unescaped_pipe_ids"], _wc_bad
    _cav_types = {(c["record_id"], c["caveat_type"]) for c in _wc_bad["omitted_caveats"]}
    assert ("P1", "loq_or_imputation") in _cav_types and ("P1", "exploratory_or_external_validation") in _cav_types and ("P2", "preclinical_model_scope") in _cav_types, _wc_bad
    _wc_ok = _wc91(
        [
            {"record_id": "P1", "verified_finding": "Higher K-index associates with shorter survival, but CSF kappa-FLC fell below detection limit so imputation-based findings are exploratory."},
            {"record_id": "P2", "verified_finding": "In TDP-43 mouse model, elevated skeletal-muscle autophagic flux covaries with weight loss."},
        ],
        _abs91,
    )
    assert _wc_ok["passed"] is True, _wc_ok

    # (d) Paginated API completeness + fixed-stride page-size mismatch
    _pg_bad = _pg91(570, 1851, page_sizes=[30, 30, 30, 12], assumed_fixed_step=100)
    assert _pg_bad["passed"] is False and _pg_bad["fixed_step_mismatch_detected"] is True and _pg_bad["shortfall"] == 1281, _pg_bad
    _pg_ok = _pg91(1856, 1856, page_sizes=[30] * 61 + [26])
    assert _pg_ok["passed"] is True and _pg_ok["exact_complete"] is True and _pg_ok["shortfall"] == 0, _pg_ok

    # (e) Bi-directional blast-radius closure + Phase 13+ check_work_outputs AST/JSON gates
    with tempfile.TemporaryDirectory() as _td91:
        _r91 = Path(_td91)
        (_r91 / "scripts").mkdir(parents=True, exist_ok=True)
        (_r91 / "schemas").mkdir(parents=True, exist_ok=True)
        (_r91 / "scripts" / "a.py").write_text("ENUM = 'RETIRED_BASIS_X'\n", encoding="utf-8")
        (_r91 / "scripts" / "b.py").write_text("ENUM = 'RETIRED_BASIS_X'\n", encoding="utf-8")
        _br_fail = _br91(_r91, ["scripts/a.py", "scripts/a.py", "scripts/missing.py"], {"RETIRED": r"RETIRED_BASIS_X"}, scan_dirs=("scripts",), include_files=())
        assert _br_fail["passed"] is False and "scripts/a.py" in _br_fail["duplicate_relpaths"] and "scripts/missing.py" in _br_fail["missing_declared"] and "scripts/b.py" in _br_fail["outside_matrix_leaks"]["RETIRED"], _br_fail
        _br_ok = _br91(_r91, ["scripts/a.py", "scripts/b.py"], {"RETIRED": r"RETIRED_BASIS_X"}, scan_dirs=("scripts",), include_files=())
        assert _br_ok["passed"] is True and _br_ok["total_leaks"] == 0, _br_ok

        # Phase 13+ check_work_outputs clean vs mutated failure checks
        (_r91 / "schemas" / "verified_citations_lock.json").write_text(
            _json65.dumps({
                "pmids": {
                    "99999991": {
                        "title": "Clean Ref",
                        "first_author": "Test A",
                        "journal": "J",
                        "pubdate": "2026 Dec",
                        "doi": "10.1000/test91",
                    }
                },
                "dois": {},
                "ncts": {},
            }),
            encoding="utf-8",
        )
        _p13_sc = _r91 / "work" / "phase13_pre_dec15" / "scripts" / "04f_test91_radar.py"
        _p13_out = _r91 / "work" / "phase13_pre_dec15" / "outputs" / "wave4_test91.json"
        _p13_sc.parent.mkdir(parents=True, exist_ok=True)
        _p13_out.parent.mkdir(parents=True, exist_ok=True)
        _p13_sc.write_text(
            "def fetch_pages(api_fn):\n"
            "    cursor = 0\n"
            "    while cursor < 200:\n"
            "        batch = api_fn(cursor)\n"
            "        cursor += len(batch)\n"
            "def verify_ballot_receipt(txt):\n"
            "    return ('2026-12-07T05:13Z' in txt) and ('APPROVE' in txt)\n",
            encoding="utf-8",
        )
        _clean91 = {
            "_meta": {"script": "04f_test91_radar.py", "controls_passed": True},
            "controls_passed": True,
            "study_design_context": {"source_coverage": "ok", "cohort_arm_reconciliation": "ok", "preanalytical_and_demographic_asymmetries": "ok", "published_benchmark_target": "ok"},
            "calibration_gate": {"synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True}, "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True}},
            "status_digest": {"n_a": 1, "n_b": 2, "summary": "Downstream flanks show motor-neuron median |delta|<5% (SpC1 reaches -5.13%)."},
            "sanity_checks": {"ok": True},
            "citations_verified": {"ref1": {"pmid": "99999991", "title": "Clean Ref", "first_author": "Test A", "pubdate": "2026 Dec", "doi": "10.1000/test91", "journal": "J"}},
            "contradictions_and_exclusions": {"adjusted_nulls": ["n1"], "opposite_or_companion_arms": ["a1"], "unmeasured_denominators": [], "status_downgrades": [], "confounding_notes": []},
            "target_file_change_matrix": [{"relpath": "scripts/a.py", "expected_kind": "EXISTING", "exists_on_disk": True, "existence_status": "VERIFIED_ON_DISK"}],
            "curated_watch_items": [{"record_id": "PubMed 99999991", "verified_finding": "Reduced diamagnetic myelin (absolute chi_dia) in right CST."}],
            "survivor_window_wt_audits_v2": [{"interval_id": "w2", "passes_3allele_unanimous_clean_screen": True, "mn_median_microexon_9bp_rel_pct": -3.11, "sp_median_microexon_9bp_rel_pct": -5.13}],
        }
        _p13_out.write_text(_json65.dumps(_clean91), encoding="utf-8")
        _rep91_ok = _cwo65.audit_work_outputs(_r91, scope="active")
        assert _rep91_ok["passed"], _rep91_ok["errors"]

        # Mutate script & JSON to fire all 6 new Wave-4E/4F gate tags
        _p13_sc.write_text(
            "def fetch_pages(api_fn):\n"
            "    cursor = 0\n"
            "    while cursor < 200:\n"
            "        batch = api_fn(cursor)\n"
            "        cursor += 100\n"
            "def verify_ballot_receipt(txt):\n"
            "    return '2026-12-07T05:13Z' in txt\n",
            encoding="utf-8",
        )
        _bad91 = _json65.loads(_json65.dumps(_clean91))
        _bad91["status_digest"]["summary"] = "Downstream flanks show 0 unanimous hazards, median |delta|<5%, and 0 shunting."
        _bad91["target_file_change_matrix"].append({"relpath": "scripts/a.py", "expected_kind": "EXISTING", "exists_on_disk": False, "existence_status": "MISSING_ERROR"})
        _bad91["curated_watch_items"][0]["verified_finding"] = "Reduced diamagnetic myelin (|chi_dia|) in right CST."
        _p13_out.write_text(_json65.dumps(_bad91), encoding="utf-8")
        _rep91_bad = _cwo65.audit_work_outputs(_r91, scope="active")
        assert not _rep91_bad["passed"], "Expected Wave-4E/4F guards to fail"
        for _tag91 in (
            "FIXED_CURSOR_STRIDE_IN_PAGINATION",
            "TIMESTAMP_ONLY_BALLOT_VERIFIER",
            "BLUEPRINT_MATRIX_MISSING_DISK_FILE",
            "BLUEPRINT_MATRIX_DUPLICATE_PATH",
            "UNESCAPED_PIPE_IN_TABLE_CELL_STRING",
            "MULTITISSUE_UNQUALIFIED_THRESHOLD_CLAIM",
        ):
            assert any(_tag91 in e for e in _rep91_bad["errors"]), f"Missing {_tag91} in {_rep91_bad['errors']}"

    # 92. ExploreALS v2.7.1 Schema Enum & 10-Step Monotonic EVIDENCE_BASIS_ORDER Governance Parity:
    #     Verifies retired sole-user `MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING` is removed from
    #     ALLOWED_P3B_BASIS & EVIDENCE_BASIS_ORDER, all 4 new reusable enums (`B8`, `B12`, `B13`, `B14`)
    #     exist in ALLOWED_EVIDENCE_BASIS & ALLOWED_P3B_BASIS, and strict monotonicity holds across all 13 enums.
    from phase3_gates import ALLOWED_EVIDENCE_BASIS as _AEB92
    from phase3b_gates import ALLOWED_P3B_BASIS as _APB92
    sys.path.insert(0, str(ROOT / "work" / "phase4_final_synthesis" / "scripts"))
    from _phase4_helpers import EVIDENCE_BASIS_ORDER as _EBO92

    assert "MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING" not in _AEB92
    assert "MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING" not in _APB92
    assert "MEASURED_HUMAN_CNS_PROTEOMICS_AND_SPLICING" not in _EBO92
    for _new_eb in (
        "MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL",
        "MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN",
        "MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE",
        "MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING",
    ):
        assert _new_eb in _AEB92 and _new_eb in _APB92 and _new_eb in _EBO92, f"Missing v2.7.1 enum {_new_eb}"
    assert set(_EBO92.keys()) == set(_APB92), (set(_EBO92.keys()) ^ set(_APB92))
    assert len(_APB92) == 13, len(_APB92)
    assert _EBO92["MEASURED_HUMAN_GENETICS_AND_PATHOLOGY"] < _EBO92["MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL"] < _EBO92["MEASURED_HUMAN_TDP43_PATHOLOGY_AND_RESCUE"] < _EBO92["MEASURED_HUMAN_RCT_SUBGROUP"]
    assert _EBO92["MEASURED_HUMAN_SPATIAL_OR_SNRNA"] < _EBO92["MEASURED_HUMAN_CSF_PROTEOMICS"] < _EBO92["MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN"] < _EBO92["MEASURED_HUMAN_PK_AND_IPSC_SCREEN"] < _EBO92["MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE"] < _EBO92["PROTOCOL_STAGE_GATING_ONLY"]

    # 93. Wave-5 Retrospective Code Gates:
    #     (a) Quarantined-dataset co-occurrence guard (audit_quarantined_dataset_cooccurrence),
    #     (b) Inline fold-change vs percent-increase arithmetic parity (check_fold_vs_pct_arithmetic + check_work_outputs Phase 14+),
    #     (c) Prose-compression hygiene (space-before-extension collapse + total-vs-subset area conflation),
    #     (d) Public-repo LF-only export gate (audit_public_sanitization [CRLF_EOL_DRIFT]), and
    #     (e) DATA_EV basis-priority provenance classifier regression fixtures (EV-LIV-007/009/010).
    from audit_public_sanitization import audit_directory as _aud_pub93
    from carbon_als.release_guards import (
        audit_quarantined_dataset_cooccurrence as _aqdc93,
        check_area_subset_conflation as _casc93,
        check_fold_vs_pct_arithmetic as _cfpa93,
        check_prose_compression_and_ext_hygiene as _cpce93,
    )
    from _dossier_provenance_resolver import classify_basis_and_tier as _cbat93

    assert _aqdc93("Spiteri 2025 motor cortex TMTpro -0.304 (p=0.048)", "test93_bad"), "Missed unquarantined Spiteri"
    assert not _aqdc93("Spiteri 2025 PXD062542 quarantined raw-only with 0 processed human TMT tables", "test93_ok")
    assert _cfpa93("4-to-5x shunting (+237% to +418%) into donor", "test93_bad"), "Missed 4-to-5x vs +237%..+418%"
    assert not _cfpa93("3.4-to-5.2x shunting (+237% to +418%) into donor", "test93_ok")
    assert _cpce93("PRIDE PXD062542 deposits 50 human.raw files", "test93_bad"), "Missed space-before-extension collapse"
    assert not _cpce93("PRIDE PXD062542 deposits 50 human raw-MS files", "test93_ok")
    assert _casc93(
        "WT 2CY7 + H280A 2Z0D (+1,281–1,316 Å² apolar core exposure)",
        "Val319 truncation exposes 1,280.88 Å² (2CY7, 70.4% apolar) to 1,316.37 Å² (2Z0D, 72.6% apolar)",
        "test93_bad",
    ), "Missed total-vs-subset SASA conflation"
    assert not _casc93(
        "WT 2CY7 + H280A 2Z0D (+1,281–1,316 Å² core exposure, 70–73% apolar)",
        "Val319 truncation exposes 1,280.88 Å² (2CY7, 70.4% apolar) to 1,316.37 Å² (2Z0D, 72.6% apolar)",
        "test93_ok",
    )

    _b007, _t007, _ = _cbat93({"evidence_id": "EV-LIV-007", "source_type": "RARE_VARIANT_GENETICS_AND_STRUCTURAL", "source_id_or_locator": "PMID:41917433;DS_AF_Q99615", "cohort_and_stratum": "Project MinE", "epistemic_weight": "HIGH"})
    _b009, _t009, _ = _cbat93({"evidence_id": "EV-LIV-009", "source_type": "GENETIC_BURDEN_AND_STRUCTURAL_CONSERVATION", "source_id_or_locator": "PMID:41917433;DS_PDB_CFAP410", "cohort_and_stratum": "Project MinE", "epistemic_weight": "HIGH"})
    _b010, _t010, _ = _cbat93({"evidence_id": "EV-LIV-010", "source_type": "CNS_PATHOLOGY_AND_SPLICING_CHECK", "source_id_or_locator": "DS001_COUNTS;GSE310723_iPSC", "cohort_and_stratum": "NYGC", "epistemic_weight": "MODERATE"})
    assert _b007 == "Human Genetics / QTL" and _t007 == "Human RCT / Genetics", (_b007, _t007)
    assert _b009 == "Human Genetics / QTL" and _t009 == "Human RCT / Genetics", (_b009, _t009)
    assert _b010 == "Human RNA / Splicing Recompute" and "iPSC" not in _b010, (_b010, _t010)

    with tempfile.TemporaryDirectory() as _td93:
        _r93 = Path(_td93)
        (_r93 / "registries").mkdir(parents=True)
        (_r93 / "work" / "phase3a_execution_safety" / "outputs").mkdir(parents=True)
        (_r93 / "registries" / "clean.csv").write_bytes(b"a,b\n1,2\n")
        assert _aud_pub93(_r93) == []
        (_r93 / "work" / "phase3a_execution_safety" / "outputs" / "run_p3a_003_execution_readiness_summary.json").write_bytes(b'{"ok": true}\r\n')
        _crlf_errs93 = _aud_pub93(_r93)
        assert any("CRLF_EOL_DRIFT" in e for e in _crlf_errs93), _crlf_errs93

        # Phase 14+ check_work_outputs FOLD_PCT_ARITHMETIC_MISMATCH gate
        (_r93 / "schemas").mkdir(parents=True)
        (_r93 / "schemas" / "verified_citations_lock.json").write_text(
            _json65.dumps({"pmids": {"99999993": {"title": "Ref93", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test93"}}, "dois": {}, "ncts": {}}),
            encoding="utf-8",
        )
        _p14_sc = _r93 / "work" / "phase14_post_v271" / "scripts" / "01_test93.py"
        _p14_out = _r93 / "work" / "phase14_post_v271" / "outputs" / "wave1_test93.json"
        _p14_sc.parent.mkdir(parents=True)
        _p14_out.parent.mkdir(parents=True)
        _p14_sc.write_text("x = 1\n", encoding="utf-8")
        _j93 = {
            "_meta": {"script": "01_test93.py", "controls_passed": True},
            "controls_passed": True,
            "study_design_context": {"source_coverage": "ok", "cohort_arm_reconciliation": "ok", "preanalytical_and_demographic_asymmetries": "ok", "published_benchmark_target": "ok"},
            "calibration_gate": {"synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True}, "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True}},
            "status_digest": {"n_a": 1, "n_b": 2, "summary": "Trigger 4-to-5x shunting (+237% to +418%) on cryptic donor."},
            "sanity_checks": {"ok": True},
            "citations_verified": {"ref1": {"pmid": "99999993", "title": "Ref93", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test93", "journal": "J"}},
            "contradictions_and_exclusions": {"adjusted_nulls": ["n1"], "opposite_or_companion_arms": ["a1"], "unmeasured_denominators": [], "status_downgrades": [], "confounding_notes": []},
        }
        _p14_out.write_text(_json65.dumps(_j93), encoding="utf-8")
        _rep93_bad = _cwo65.audit_work_outputs(_r93, scope="active")
        assert any("FOLD_PCT_ARITHMETIC_MISMATCH" in e for e in _rep93_bad["errors"]), _rep93_bad["errors"]
        _j93["status_digest"]["summary"] = "Trigger 3.4-to-5.2x shunting (+237% to +418%) on cryptic donor."
        _p14_out.write_text(_json65.dumps(_j93), encoding="utf-8")
        _rep93_ok = _cwo65.audit_work_outputs(_r93, scope="active")
        assert _rep93_ok["passed"], _rep93_ok["errors"]

    # 94. Phase 14 Track-1 Retrospective Code Gates:
    #     (a) truncate_excel_header_at_blank (blocks author-pasted duplicate tables like MOESM14 Klim),
    #     (b) assert_cross_file_id_join_parity (blocks cross-run BambuTx parent-gene collisions),
    #     (c) assert_per_file_parse_yield (blocks silent quote/delimiter dropouts like DLPFC.OLIG),
    #     (d) check_prose_notes_cohort_concordance (blocks unsupported non-negated cohort claims like PFKP/ABAT '+ Liu FACS'),
    #     (e) Phase 14+ check_work_outputs ACCESSION_GENE_MISMATCH_IN_WORK_JSON & AMBIGUOUS_OR_PRECEDENCE_IN_CONTROL_GATE.
    from carbon_als.io_guards import check_prose_notes_cohort_concordance as _cpncc94
    from carbon_als.loaders import (
        assert_cross_file_id_join_parity as _acfjp94,
        assert_per_file_parse_yield as _apfpy94,
        truncate_excel_header_at_blank as _tehb94,
    )

    assert _tehb94(["Gene", "SCR1", "SCR2", "KD1", "KD2", None, None, "SCR1", "KD1"]) == ["Gene", "SCR1", "SCR2", "KD1", "KD2"]
    assert _tehb94(["Gene", "A", "B", "", "A"]) == ["Gene", "A", "B"]

    _jp94_ok = _acfjp94({"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, {"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, context="test94_ok")
    assert _jp94_ok == {"n_shared": 2, "n_matched": 2, "n_mismatches": 0}
    try:
        _acfjp94({"BambuTx1": "ENSG1", "BambuTx2": "ENSG2"}, {"BambuTx1": "ENSG999", "BambuTx2": "ENSG2"}, context="test94_bad")
        raise AssertionError("Expected CROSS_FILE_ID_PARENT_COLLISION")
    except AssertionError as _exc94a:
        assert "CROSS_FILE_ID_PARENT_COLLISION" in str(_exc94a)

    _py94_ok = _apfpy94("DLPFC.OLIG", 30427, 30427, positive_control_counts={"MBP": 48, "MOBP": 6})
    assert _py94_ok["parse_yield"] == 1.0
    try:
        _apfpy94("DLPFC.OLIG", 30427, 0, positive_control_counts={"MBP": 0})
        raise AssertionError("Expected PER_FILE_PARSE_YIELD_DROP")
    except AssertionError as _exc94b:
        assert "PER_FILE_PARSE_YIELD_DROP" in str(_exc94b)
    try:
        _apfpy94("DLPFC.OLIG", 30427, 30427, positive_control_counts={"MBP": 0})
        raise AssertionError("Expected PER_FILE_POSITIVE_CONTROL_DROPOUT")
    except AssertionError as _exc94c:
        assert "PER_FILE_POSITIVE_CONTROL_DROPOUT" in str(_exc94c)

    _ev94 = {"PFKP": {"moesm14_arms": ["inhouse"], "liu_padj": 0.798}, "MNAT1": {"moesm14_arms": ["inhouse", "liu"], "liu_padj": 6e-6}}
    _preds94 = {"Liu": lambda e: "liu" in e["moesm14_arms"] or (e["liu_padj"] is not None and e["liu_padj"] < 0.05)}
    _e94_bad_prose = _cpncc94({"PFKP_EALS039": "L3 MOESM13 + Liu FACS confirm acute repression."}, _ev94, _preds94, context="test94")
    assert len(_e94_bad_prose) == 1 and "PROSE_COHORT_UNSUPPORTED_BY_LEAF" in _e94_bad_prose[0], _e94_bad_prose
    _e94_ok_prose = _cpncc94(
        {
            "PFKP_EALS039": "L3 MOESM13 confirms in-house repression (absent from MOESM14 Liu tab; Liu gene DE null padj=0.798).",
            "MNAT1": "Strongest L3 event with Liu FACS paired shift.",
        },
        _ev94,
        _preds94,
        context="test94",
    )
    assert _e94_ok_prose == [], _e94_ok_prose

    with tempfile.TemporaryDirectory() as _td94:
        _r94 = Path(_td94)
        (_r94 / "registries").mkdir(parents=True)
        (_r94 / "schemas").mkdir(parents=True)
        (_r94 / "registries" / "phase4_unified_portfolio.csv").write_text(
            "accession_id,portfolio_id,gene_or_drug\nEALS-007,C007,IL1RL1 / sST2 Decoy Suppression\nEALS-012,C012,Perampanel\n",
            encoding="utf-8",
        )
        (_r94 / "schemas" / "verified_citations_lock.json").write_text(
            _json65.dumps({"pmids": {"99999994": {"title": "Ref94", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test94"}}, "dois": {}, "ncts": {}}),
            encoding="utf-8",
        )
        _p14_sc94 = _r94 / "work" / "phase14_test94" / "scripts" / "01_test94.py"
        _p14_out94 = _r94 / "work" / "phase14_test94" / "outputs" / "wave1_test94.json"
        _p14_sc94.parent.mkdir(parents=True)
        _p14_out94.parent.mkdir(parents=True)
        _p14_sc94.write_text("per_track_ok = a > 0 and b > 0 and c > 0 or d > 0\n", encoding="utf-8")
        _j94 = {
            "_meta": {"script": "01_test94.py", "controls_passed": True},
            "controls_passed": True,
            "study_design_context": {"source_coverage": "ok", "cohort_arm_reconciliation": "ok", "preanalytical_and_demographic_asymmetries": "ok", "published_benchmark_target": "ok"},
            "calibration_gate": {"synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True}, "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True}},
            "status_digest": {"n_a": 1, "n_b": 2, "summary": "Excluded IL1RL1 (EALS-012; 0 endothelial nuclei)."},
            "sanity_checks": {"ok": True},
            "citations_verified": {"ref1": {"pmid": "99999994", "title": "Ref94", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test94", "journal": "J"}},
            "contradictions_and_exclusions": {"adjusted_nulls": ["n1"], "opposite_or_companion_arms": ["a1"], "unmeasured_denominators": [], "status_downgrades": [], "confounding_notes": []},
        }
        _p14_out94.write_text(_json65.dumps(_j94), encoding="utf-8")
        _rep94_bad = _cwo65.audit_work_outputs(_r94, scope="active")
        assert any("AMBIGUOUS_OR_PRECEDENCE_IN_CONTROL_GATE" in e for e in _rep94_bad["errors"]), _rep94_bad["errors"]
        assert any("ACCESSION_GENE_MISMATCH_IN_WORK_JSON" in e for e in _rep94_bad["errors"]), _rep94_bad["errors"]
        _p14_sc94.write_text("per_track_ok = a > 0 and b > 0 and (c > 0 or d > 0)\n", encoding="utf-8")
        _j94["status_digest"]["summary"] = "Excluded IL1RL1 (EALS-007; 0 endothelial nuclei)."
        _p14_out94.write_text(_json65.dumps(_j94), encoding="utf-8")
        _rep94_ok = _cwo65.audit_work_outputs(_r94, scope="active")
        assert _rep94_ok["passed"], _rep94_ok["errors"]

    # 95. Phase 14 Track-2 Retrospective Code Hardenings:
    #     (a) bh_fdr_strict (zero 1-ULP q < p underflow),
    #     (b) ols_simple_with_influence (Cook's D + LOLO single-outlier mirage detection + Spearman),
    #     (c) select_unambiguous_protein_group_rows (drops 0-det phantoms, prioritizes single-gene over multi-gene paralogs, handles same-gene synonyms),
    #     (d) assert_non_circular_panel (blocks queried target inside confounder/control panel),
    #     (e) Phase 14+ check_work_outputs GENERIC_BH_FDR_MONOTONICITY_VIOLATION & SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR.
    from carbon_als.io_guards import (
        bh_fdr_strict as _bh95,
        ols_simple_with_influence as _ols95,
    )
    from carbon_als.loaders import (
        assert_non_circular_panel as _ancp95,
        select_unambiguous_protein_group_rows as _supgr95,
    )

    assert _bh95([]) == []
    _p95 = [0.001, 0.04, 0.9954120297680473]
    _q95 = _bh95(_p95)
    assert all(q >= p for q, p in zip(_q95, _p95)), (_p95, _q95)

    _x_clean = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    _y_clean = [2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.9, 16.0, 18.1, 19.9]
    _r95_clean = _ols95(_x_clean, _y_clean)
    assert _r95_clean["status"] == "OK" and _r95_clean["single_outlier_driven"] is False and _r95_clean["lolo_worst_p_ols"] < 1e-4, _r95_clean

    _x_out = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 79]
    _y_out = [0.40, 0.35, 0.45, 0.38, 0.42, 0.39, 0.41, 0.37, 0.44, 0.36, 0.43, 1.35]
    _r95_out = _ols95(_x_out, _y_out)
    assert _r95_out["status"] == "OK" and _r95_out["p_ols"] < 0.001 and _r95_out["max_cooks_d"] > 3.0 and _r95_out["lolo_worst_p_ols"] > 0.30 and _r95_out["single_outlier_driven"] is True and _r95_out["lolo_dropped_orig_idx"] == 11, _r95_out

    _pg_rows95 = [
        {"symbol": "DPP6", "grouped_symbols": ["DPP10", "DPP6"], "n_det": 57},
        {"symbol": "DPP6", "grouped_symbols": ["DPP6"], "n_det": 54},
        {"symbol": "AARS1", "grouped_symbols": ["AARS1"], "n_det": 0},
        {"symbol": "IGHM", "grouped_symbols": ["IGHM", "IGHM"], "n_det": 63},
        {"symbol": "CFL1", "grouped_symbols": ["CFL1", "CFL2"], "n_det": 63},
    ]
    _sel95 = _supgr95(_pg_rows95)
    assert _sel95["DPP6"] == (1, True), _sel95
    assert "AARS1" not in _sel95, _sel95
    assert _sel95["IGHM"] == (3, True), _sel95
    assert _sel95["CFL1"] == (4, False), _sel95

    assert _ancp95(["CFL1", "DPP6"], ["ENO1", "LDHA", "PPIA"], "test95_ok") == ["ENO1", "LDHA", "PPIA"]
    try:
        _ancp95(["CFL1", "DPP6"], ["ENO1", "CFL1", "PPIA"], "test95_bad")
        raise AssertionError("Expected CIRCULAR_PANEL_OVERLAP")
    except AssertionError as _exc95:
        assert "CIRCULAR_PANEL_OVERLAP" in str(_exc95) and "CFL1" in str(_exc95)

    with tempfile.TemporaryDirectory() as _td95:
        _r95 = Path(_td95)
        (_r95 / "schemas").mkdir(parents=True)
        (_r95 / "schemas" / "verified_citations_lock.json").write_text(
            _json65.dumps({"pmids": {"99999995": {"title": "Ref95", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test95"}}, "dois": {}, "ncts": {}}),
            encoding="utf-8",
        )
        _p14_sc95 = _r95 / "work" / "phase14_test95" / "scripts" / "02_test95.py"
        _p14_out95 = _r95 / "work" / "phase14_test95" / "outputs" / "wave2_test95.json"
        _p14_sc95.parent.mkdir(parents=True)
        _p14_out95.parent.mkdir(parents=True)
        _p14_sc95.write_text("ok = True\n", encoding="utf-8")
        _j95 = {
            "_meta": {"script": "02_test95.py", "controls_passed": True},
            "controls_passed": True,
            "study_design_context": {"source_coverage": "ok", "cohort_arm_reconciliation": "ok", "preanalytical_and_demographic_asymmetries": "ok", "published_benchmark_target": "ok"},
            "calibration_gate": {"synthetic_self_test_passed": True, "synthetic_self_test_summary": {"passed": True}, "published_benchmark_passed": True, "published_benchmark_summary": {"ok": True}},
            "status_digest": {"n_a": 1, "n_b": 2, "summary": "Test 95 gate check."},
            "sanity_checks": {"ok": True},
            "citations_verified": {"ref1": {"pmid": "99999995", "title": "Ref95", "first_author": "Test", "pubdate": "2026 Dec", "doi": "10.1000/test95", "journal": "J"}},
            "contradictions_and_exclusions": {"adjusted_nulls": ["n1"], "opposite_or_companion_arms": ["a1"], "unmeasured_denominators": [], "status_downgrades": [], "confounding_notes": []},
            "bad_bh_row": {"welch_p": 0.995412, "panel_bh_fdr": 0.995410},
            "bad_fam_bh_row": {"welch_p": 0.12, "p_hc3": 0.02, "hc3_bh_fdr": 0.015},
            "ok_mixed_fam_bh_row": {"welch_p": 0.12, "p_hc3": 0.02, "hc3_bh_fdr": 0.06},
            "bad_small_sp": {"n_proteins": 3, "spearman_rho": -1.0, "spearman_p": 1e-300},
            "bad_small_sp2": {"n": 4, "spearman_rho": 1.0, "p_spearman": 1e-300},
        }
        _p14_out95.write_text(_json65.dumps(_j95), encoding="utf-8")
        _rep95_bad = _cwo65.audit_work_outputs(_r95, scope="active")
        assert sum("GENERIC_BH_FDR_MONOTONICITY_VIOLATION" in e for e in _rep95_bad["errors"]) == 2, _rep95_bad["errors"]
        assert not any("ok_mixed_fam_bh_row" in e for e in _rep95_bad["errors"]), _rep95_bad["errors"]
        assert sum("SMALL_N_SPEARMAN_BELOW_EXACT_FLOOR" in e for e in _rep95_bad["errors"]) == 2, _rep95_bad["errors"]
        _j95["bad_bh_row"] = {"welch_p": 0.995412, "panel_bh_fdr": 0.995412}
        _j95["bad_fam_bh_row"] = {"welch_p": 0.12, "p_hc3": 0.02, "hc3_bh_fdr": 0.06}
        _j95["bad_small_sp"] = {"n_proteins": 3, "spearman_rho": -1.0, "spearman_p": 1.0 / 3.0}
        _j95["bad_small_sp2"] = {"n": 4, "spearman_rho": 1.0, "p_spearman": 2.0 / 24.0}
        _p14_out95.write_text(_json65.dumps(_j95), encoding="utf-8")
        _rep95_ok = _cwo65.audit_work_outputs(_r95, scope="active")
        assert _rep95_ok["passed"], _rep95_ok["errors"]

    # Test 96: ExploreALS v2.7.2 Retrospective Release Hardenings
    #   (a) check_glossary_tooltip_collisions (UKB-PPP->PPP, Flecainide FANS->FANS, uppercase compound prefix)
    #   (b) check_cross_surface_governance_sync (conditional stop-rule watch & COUNTER_SCREEN hurdle across verdict+edge_text)
    #   (c) check_python_syntax_warnings (catches invalid JS-template regex escapes in .py modules)
    #   (d) audit_site_readability pipeline shorthand / raw cohort-code / raw overlap-ID leak guards
    from phase4_gates import (
        check_cross_surface_governance_sync as _ccsg96,
        check_glossary_tooltip_collisions as _cgtc96,
        check_python_syntax_warnings as _cpsw96,
    )

    _bad_gl_html = """<script>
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
    _gl_errs = _cgtc96(_bad_gl_html, "test96_bad.html")
    assert any("GLOSSARY_COLLISION_UKB_PPP" in e for e in _gl_errs), _gl_errs
    assert any("GLOSSARY_COLLISION_FLECAINIDE_FANS" in e for e in _gl_errs), _gl_errs
    assert any("GLOSSARY_COMPOUND_COLLISION" in e and "AA-XYZ" in e for e in _gl_errs), _gl_errs

    _good_gl_html = """<script>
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
    assert _cgtc96(_good_gl_html, "test96_ok.html") == [], _cgtc96(_good_gl_html, "test96_ok.html")

    _port96 = [
        {"accession_id": "EALS-040", "unsolved_hurdles_structured": "ASTROCYTE_BYSTANDER_COUNTER_SCREEN", "discriminating_next_test": "Test Window #3."},
        {"accession_id": "EALS-044", "unsolved_hurdles_structured": "PRM_GATE", "discriminating_next_test": "Co-quantify under a conditional stop-rule watch matching DPP6."},
    ]
    _bad_sync_html = 'const DATA_SUM = {"EALS-040":{"verdict":"Tier 3 target.","edge_text":"Astrocyte counter-screen required."},"EALS-044":{"verdict":"Candidate marker.","edge_text":"Ranked third."}};\n'
    _sync_errs = _ccsg96(_port96, _bad_sync_html, "test96_bad.html")
    assert len(_sync_errs) == 3, _sync_errs
    _ok_sync_html = 'const DATA_SUM = {"EALS-040":{"verdict":"Tier 3 with astrocyte counter-screen.","edge_text":"Astrocyte counter-screening required."},"EALS-044":{"verdict":"Under a conditional stop-rule watch.","edge_text":"Conditional stop-rule watch matching DPP6."}};\n'
    assert _ccsg96(_port96, _ok_sync_html, "test96_ok.html") == []

    with tempfile.TemporaryDirectory() as _td96:
        _r96 = Path(_td96)
        (_r96 / "scripts").mkdir(parents=True)
        (_r96 / "scripts" / "bad_esc.py").write_text('x = "\\("\n', encoding="utf-8")
        _sw_bad = _cpsw96(_r96)
        assert len(_sw_bad) == 1 and "PYTHON_SYNTAX_WARNING" in _sw_bad[0], _sw_bad
        (_r96 / "scripts" / "bad_esc.py").write_text('x = "\\\\("\n', encoding="utf-8")
        assert _cpsw96(_r96) == []

    if (ROOT / "scripts" / "audit_site_readability.py").is_file():
        import audit_site_readability as _asr96
        _asr96.run_self_test()

    print("PASS: All 96 v0.6.37 shared-loader, v2.7.2-glossary-collision/cross-surface-gov-sync/py-SyntaxWarning/pipeline-shorthand-leak, Phase14-Track2-bh-fdr-strict/ols-influence-LOLO/unambig-protein-group/non-circular-panel/generic-BH-monotonicity/small-n-Spearman-floor, Phase14-Track1-excel-blank-trunc/cross-file-id-parity/per-file-parse-yield/prose-cohort-concordance/accession-gene-mismatch/control-gate-or-precedence-AST, Wave5-quarantine/fold-pct/SASA-conflation/CRLF-export/57-dossier-VM/DATA_EV-resolver, v2.7.1-enum+10step-monotonic-basis, Phase13-Wave4EF-release-guards-blast-radius/watch-abstract-caveats/multitissue-threshold/negation-safe-bool/pagination-stride-AST/ballot-vote-AST/blueprint-matrix/pipe-leak, Phase13-Wave4-finemapping-palindrome/COJO-VIF/SMR-bound/MiGA-hum-sign-AST, Phase13-Wave3-lock-aware-retraction-atomic-notice-filter/widened-double-negative/empirical-ballot-control-AST, Phase13-Wave2-crystallization-buffers/xray-symmetry-mates/oligomeric-triad/uncorrected-pval-panel/prose-vs-field-alert-contradiction, Phase13-Wave1-strict-DOI-parity/non-OK-model-stat-leak/hardcoded-digest-spec-AST, Phase13-Wave0-detected-null/mojibake-nan/citation-surname-alias, governance-enum/deterministic-sort/AST-override+README-parity+standalone-monograph-VM, Pineda global cell_type_index, PEP 562 lazy-import, pyproject top-level dependency parity, hardened offtarget_scanner/CLIP, check_work_outputs, Rule-10 & Wave-3/4+/Phase-7/8/9/10+/11+/12+/13+/14+ structural/citation/retraction/erratum-lock/program-label-concordance/XML-whitespace+scope+conjunctive-parity/COJO-SE-inflation/Nyholt-ddof1/AlphaGenome-signed-range/digest-workflow-token+Gate-0+Gate-C/citation-missing-DOI/literal-nan-string/high-nullness-dimension/mmCIF-raw-organism-tag/modality-safe-liability+negation-safe-lethality/single-copy-ligand+polar-chemistry/polarity-signed-ballot+allosteric-inhibitor+hardcoded-ballot-AST/concordance-drift/all-empty-nested-dict/citation-pubdate+DOI+orphan/biosecurity-cache/small-table/rank-percentile/finite-df-MDE80/VIF-sentinel/all-False-join/empty-adversarial-bucket/exact-zero-p/HTML/NBSP/widened-prose-None/concordance-polarity/non-basic-pKa/CT.gov-escape/require_hit(False)/OptionC-atomic-update/clinical-trials-bijection/nested-phase-bypass+PDB-polarity-citation+shared-cohort-overlap+WaveB-preprint-observational-truncation+WaveC-live-citation-AST-perm-floor-zero-p-finemapping+WaveD-exact-spearman-HC3-OLS-nonvacuous-citation-stale-retraction-AST-all-null-nested-subfield+Phase12-Wave2-nongene-sentinel+silent-blocked-OLS+anti-tautology-transfer-noise-null+Wave3-unified-splice-rescue-modality+hgnc-alias-normalizer+inline-DOI-verification+Wave4A-extract-citations+ctgov-resultsSection+benchmark-cutoff+double-negative+nonpreprint-pmid+synth-hardstat-AST+Wave4B-release-lock-doc-parity-js-conservation-readability+agent-rule-hygiene guards, post-parse disjoint/covariate/ID/openpyxl-header guards, shared medchem (incl. RDKit basic-N SMARTS, zwitterion, TPSA S/P, pKa sweep & Rankovic retraction flag)/CT.gov+ledger-diff+preprint-author+resolve_live_citations/EPMC-query/precision/idempotent-lock-delta/scientific-punctuation/primary-source/exact-perm+excel-date-parity/finemapping/WaveD-stats helpers, Phase 4 prose/override-dossier-parity/Tier-4/hurdle/chronology/manifest/cross-surface-numeric-drift gates, unconditional Pack C/AlphaGenome/minus-strand/VIF/1-UMI/BH-FDR/SMR, Keuss/Takeuchi integration, flagship-VerifiedCheck, EALS accession, directory-SHA256, mmCIF-heavy-atom/alt-conformer-occupancy/cocrystal-occupancy-clash-gate/MSE/resolution, splice-Tm/bystander, MWC/PKPD/CASM/CD38, Phase 3B/4, and biosecurity tests verified (0 errors).")


if __name__ == "__main__":
    main()
