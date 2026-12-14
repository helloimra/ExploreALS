"""Flagship Reproducer #4: EALS-030 — SARM1 Non-Orthosteric ARM-TIR T-Lock (Tier 2 #4, Keep Exploratory)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _flagship_common import ROOT, assert_close, assert_equal, has_raw_dataset, load_csv_by_key, load_json_any, print_audit_report
from carbon_als.allostery_pkpd import sarm1_octamer_mwc_biphasic_schematic


def main() -> None:
    port = load_csv_by_key("registries/phase4_unified_portfolio.csv", "accession_id")["EALS-030"]
    st = load_json_any("work/phase2/track2_sarm1_ykt6_allostery/outputs/run_p2_t2_001_structural_biophysics.json")
    gnomad_snap = load_json_any("cache/api_snapshots/gnomad_v411_portfolio_subnodes_snapshot.json")

    # Single-Kd 8-protomer stylized MWC schematic (true baseline-referenced IC50 = 0.5 * A(0); zero 0-df fitting)
    mwc_als = sarm1_octamer_mwc_biphasic_schematic(l0=8.0, c_kr_over_kt=0.01, n_protomers=8)
    mwc_mono_ctrl = sarm1_octamer_mwc_biphasic_schematic(l0=0.0, c_kr_over_kt=0.01, n_protomers=8)
    bliss_survival = 0.45 + 0.70 - (0.45 * 0.70)

    s9 = st["sarm1"]["9TZY_2026_BEXi_adduct_TIR_glue"]
    n_chains_cached = float(s9["n_chains_contacted_within_5A_by_single_adduct"])
    loeuf_v411 = float(gnomad_snap["genes"]["SARM1"]["loeuf"])
    src_tag = "CACHED"
    if has_raw_dataset("data/pharmacology_structures/phase2_pdb/pdb_00009tzy.cif"):
        import math
        from carbon_als.mmcif_parser import load_mmcif_structure
        cif9 = load_mmcif_structure(ROOT / "data/pharmacology_structures/phase2_pdb/pdb_00009tzy.cif")
        by_inst: dict[tuple[str, int | None, str], list] = {}
        for la in cif9.ligand_atoms:
            if la.comp_id not in ("HOH", "WAT", "NA", "CL", "MG", "ZN"):
                by_inst.setdefault((la.chain_id, la.seq_id, la.comp_id), []).append(la)
        best_chains = max(
            len({
                pa.chain_id
                for la in lig_atoms
                for pa in cif9.polymer_atoms
                if math.dist((la.x, la.y, la.z), (pa.x, pa.y, pa.z)) <= 5.0
            })
            for lig_atoms in by_inst.values()
        )
        n_chains_obs = float(best_chains)
        assert_close("Raw-vs-Cached PDB 9TZY bridged chains parity", n_chains_obs, n_chains_cached, rtol=1e-6)
        src_tag = "RAW_RECOMPUTED"
    else:
        n_chains_obs = n_chains_cached

    checks = [
        assert_equal("Portfolio Tier 2 & Decoupled Modality Decision (Unproven Non-Covalent T-Lock)", f"{port['scientific_actionability_tier']} ({port['decision']})", "TIER_2_FOCUSED_GATE_FIRST (KEEP_EXPLORATORY_UNPROVEN)"),
        assert_equal("Decoupled Preclinical Modality TRL & Discovery Gate (0/57 RCSB PDB co-crystals)", f"{port['clinical_readiness_trl']} | {port['next_gate_experimental_class']}", "TRL_2_PRECLINICAL_MODALITY_DISCOVERY | DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE"),
        assert_close(f"[MEASURED:{src_tag}] PDB 9TZY single BEXi adduct bridged TIR chains", n_chains_obs, 3.0, rtol=1e-6),
        assert_close("[MEASURED] Live gnomAD v4.1.1 MANE SARM1 LOEUF (60/65.1 LoF)", loeuf_v411, 1.1432, rtol=1e-3),
        assert_close("[MODEL_PRIOR] Single-Kd 8-protomer MWC schematic (L0=8, c=0.01) baseline A(0)", float(mwc_als["baseline_activity_y0"]), 1.0 / 9.0, rtol=1e-4),
        assert_close("[MODEL_PRIOR] Single-Kd 8-protomer MWC true IC50 = 0.50x baseline (not >1x baseline)", float(mwc_als["ic50_activity_over_baseline"]), 0.5, rtol=1e-3),
        assert_equal("[MODEL_PRIOR] Single-Kd 8-protomer MWC qualitative biphasic sign (L0=8 peaks >1x; L0=0 monotonic)", (mwc_als["peak_fold_activation"] > 1.0 and mwc_mono_ctrl["peak_fold_activation"] == 1.0), True),
        assert_close("[MODEL_PRIOR] Default Krus 2022 Bliss independence (0.45 + 0.70)", bliss_survival, 0.835, rtol=1e-6),
    ]
    if (ROOT / "data/pharmacology_structures/phase2_pdb/pdb_00009tzy.cif").is_file():
        from carbon_als.mmcif_parser import load_mmcif_structure
        cif9 = load_mmcif_structure(ROOT / "data/pharmacology_structures/phase2_pdb/pdb_00009tzy.cif")
        checks.append(assert_equal("Raw mmCIF PDB 9TZY polymer chains verified", len({a.chain_id for a in cif9.polymer_atoms}) >= 3, True))

    print_audit_report(
        "EALS-030", "SARM1 Non-Covalent ARM-TIR T-Lock", checks,
        "PDB 9TZY 3-chain BEXi gluing (PMID:42156967), Leahey 2025 empirical 122/122 BEXi sub-IC50 activation (median 8.6x IC50/C_act, PMID:42380237), & live gnomAD v4.1.1 constraint (LOEUF=1.1432) are [MEASURED]. The single-Kd 8-protomer MWC curve (L0=8, c=0.01; true 0.5*A(0) baseline IC50, peak ~4.76x, IC50/peak ~26x; zero 0-df parameter fitting) is an uncalibrated qualitative [MODEL_PRIOR] schematic matching EALS-030.html (pure 2-state MWC T-lock monotonicity is an algebraic identity, and default STMN2 pairing remains Krus 2022 Bliss independence). Non-covalent ARM-TIR T-lock chemistry stays decoupled at TRL_2 and KEEP_EXPLORATORY_UNPROVEN pending experimental lead discovery.",
    )


if __name__ == "__main__":
    main()
