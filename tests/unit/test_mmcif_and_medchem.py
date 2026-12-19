"""Unit tests for carbon_als.mmcif_parser and carbon_als.medchem."""

from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

from tests._bootstrap import HAS_RDKIT, ensure_paths, skip_unless_tag

ensure_paths()


class TestMMCIFParserAndGeometry(unittest.TestCase):
    def test_quoted_atom_name_and_hydrogen_mse_resolution_parsing(self) -> None:
        from carbon_als.mmcif_parser import load_mmcif_structure, parse_mmcif_resolution

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cif_q = root / "quoted.cif"
            cif_q.write_text(
                "data_test\nloop_\n_atom_site.group_PDB\n_atom_site.label_atom_id\n_atom_site.label_comp_id\n"
                "_atom_site.auth_asym_id\n_atom_site.label_seq_id\n_atom_site.auth_seq_id\n"
                "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
                "HETATM \"O4'\" 1AD A . 901 1.0 2.0 3.0\n",
                encoding="utf-8",
            )
            sq = load_mmcif_structure(cif_q)
            self.assertEqual(len(sq.ligand_atoms), 1)
            self.assertEqual(sq.ligand_atoms[0].atom_name, "O4'")

            cif_h = root / "syn_h_mse.cif"
            cif_h.write_text(
                "data_SYN45\n_refine.ls_d_res_high 2.45\nloop_\n"
                "_atom_site.group_PDB\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
                "_atom_site.label_comp_id\n_atom_site.auth_asym_id\n_atom_site.label_seq_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.B_iso_or_equiv\n"
                "ATOM N N ALA A 1 10 0.0 0.0 0.0 20.0\n"
                "ATOM H H ALA A 1 10 0.9 0.0 0.0 20.0\n"
                "ATOM D D ALA A 1 10 0.0 0.9 0.0 20.0\n"
                "HETATM SE SE MSE A 2 11 3.5 0.0 0.0 25.0\n"
                "HETATM H HE1 MSE A 2 11 4.4 0.0 0.0 25.0\n"
                "HETATM C C1 LIG A . 501 8.0 0.0 0.0 30.0\n"
                "HETATM H H1 LIG A . 501 8.9 0.0 0.0 30.0\n#\n",
                encoding="utf-8",
            )
            self.assertEqual(parse_mmcif_resolution(cif_h), 2.45)
            st_heavy = load_mmcif_structure(cif_h, exclude_hydrogens=True)
            self.assertEqual(len(st_heavy.polymer_atoms), 1)
            self.assertEqual(st_heavy.polymer_atoms[0].element, "N")
            self.assertEqual(len(st_heavy.modified_polymer_atoms), 1)
            self.assertEqual(st_heavy.modified_polymer_atoms[0].comp_id, "MSE")
            self.assertEqual(len(st_heavy.ligand_atoms), 1)
            self.assertEqual(len(st_heavy.residue_groups(chain_id="A", include_modified=False)), 1)
            self.assertEqual(len(st_heavy.residue_groups(chain_id="A", include_modified=True)), 2)

            st_all = load_mmcif_structure(cif_h, exclude_hydrogens=False)
            self.assertEqual((len(st_all.polymer_atoms), len(st_all.modified_polymer_atoms), len(st_all.ligand_atoms)), (3, 2, 2))

    def test_kabsch_rmsd_rotation_translation_chirality_and_pocket_scorer(self) -> None:
        from carbon_als.mmcif_parser import ca_rmsd_kabsch, score_pocket_steric_complementarity

        # Asymmetric chiral 3D point cloud (non-planar, distinct edge lengths)
        pts = np.array([[0.0, 0.0, 0.0], [8.5, 0.0, 0.0], [0.0, 9.2, 0.0], [0.0, 0.0, 7.8]])
        tiny_pts = np.array([[0.0, 0.0, 0.0], [4.5, 0.0, 0.0], [0.0, 4.5, 0.0], [0.0, 0.0, 4.5]])

        # Pure translation
        self.assertLess(ca_rmsd_kabsch(pts, pts + np.array([2.5, -1.3, 4.1])), 1e-9)

        # Proper 3D rotation R (det = +1) + translation must give RMSD ~ 0
        theta, phi = math.radians(37.0), math.radians(61.0)
        rz = np.array([[math.cos(theta), -math.sin(theta), 0.0], [math.sin(theta), math.cos(theta), 0.0], [0.0, 0.0, 1.0]])
        rx = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(phi), -math.sin(phi)], [0.0, math.sin(phi), math.cos(phi)]])
        rot = rx @ rz
        self.assertAlmostEqual(float(np.linalg.det(rot)), 1.0, places=9)
        rotated = pts @ rot.T + np.array([12.0, -5.0, 3.0])
        self.assertLess(ca_rmsd_kabsch(pts, rotated), 1e-9)

        # Improper reflection (det = -1) on a chiral tetrahedron MUST NOT superpose to 0 RMSD
        reflected = pts.copy()
        reflected[:, 2] *= -1.0
        self.assertGreater(ca_rmsd_kabsch(pts, reflected), 1.0)

        # Pocket cloud with clear ~10 A minor axis so PCA clearance fits a 230 Da ligand (est_vol=211.6 A^3)
        pocket_box = np.array([
            [0.0, 0.0, 0.0], [11.0, 0.0, 0.0], [0.0, 11.0, 0.0], [11.0, 11.0, 0.0],
            [0.0, 0.0, 10.0], [11.0, 0.0, 10.0], [0.0, 11.0, 10.0], [11.0, 11.0, 10.0],
        ])
        rot_box = pocket_box @ rot.T + np.array([7.0, -3.0, 4.0])
        clean_sc = score_pocket_steric_complementarity(pocket_box, 230.0, 260.0, min_offtarget_ic50_nm=5000.0)
        rot_sc = score_pocket_steric_complementarity(rot_box, 230.0, 260.0, min_offtarget_ic50_nm=5000.0)
        promisc_sc = score_pocket_steric_complementarity(pocket_box, 230.0, 260.0, min_offtarget_ic50_nm=15.0)
        clash_sc = score_pocket_steric_complementarity(tiny_pts, 230.0, 260.0, min_offtarget_ic50_nm=5000.0)
        self.assertEqual(clean_sc, rot_sc)
        self.assertTrue(clean_sc["offtarget_clean_ge_1uM"])
        self.assertFalse(clean_sc["steric_clash_flag"])
        self.assertGreater(clean_sc["pocket_selectivity_score"], promisc_sc["pocket_selectivity_score"])
        self.assertGreater(promisc_sc["pocket_selectivity_score"], 0.0)
        self.assertTrue(clash_sc["steric_clash_flag"])
        self.assertEqual(clash_sc["pocket_selectivity_score"], 0.0)
        with self.assertRaises(ValueError):
            score_pocket_steric_complementarity(pocket_box, 230.0, -85.1)
        with self.assertRaises(ValueError):
            score_pocket_steric_complementarity(pocket_box, 230.0, 0.0)

    def test_alt_conformer_cocrystal_occupancy_and_clash_gate(self) -> None:
        from carbon_als.mmcif_parser import load_mmcif_structure, parse_mmcif_entities, verify_mmcif_cocrystal_gate

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cif_alt = root / "alt_conformer.cif"
            cif_alt.write_text(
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
            p_alt = load_mmcif_structure(cif_alt, exclude_hydrogens=True)
            ca = p_alt.chain_ca_map("A")
            self.assertAlmostEqual(ca[2][0], 2.0, places=6)
            self.assertAlmostEqual(ca[3][0], 3.0, places=6)
            self.assertEqual({a.comp_id for a in p_alt.ligand_atoms}, {"XI3"})

            cif_co = root / "cocrystal.cif"
            cif_co.write_text(
                "data_TEST56\n_refine.ls_d_res_high 2.15\n_struct.title\n;Human NAMPT with activator ZN-29-S\n;\n"
                "loop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n_entity.pdbx_mutation\n"
                "1 polymer 'Nicotinamide phosphoribosyltransferase' ?\n2 non-polymer\n;N-[(3S)-activator-ZN-29-S]\n;\n?\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
                "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.label_asym_id\n_atom_site.label_seq_id\n"
                "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.occupancy\n"
                "_atom_site.B_iso_or_equiv\n_atom_site.auth_seq_id\n_atom_site.auth_asym_id\n"
                "ATOM 1 C CA . ALA A 1 0.0 0.0 0.0 1.00 10.0 1 A\n"
                "HETATM 2 C C01 D XI3 E . 10.0 1.0 2.0 0.70 30.0 1003 A\n"
                "HETATM 3 N N02 D XI3 E . 11.0 1.0 2.0 0.70 31.0 1003 A\n"
                "HETATM 4 C C03 D XI3 E . 12.0 1.0 2.0 0.70 31.0 1003 A\n"
                "HETATM 5 O O04 D XI3 E . 13.0 1.0 2.0 0.70 31.0 1003 A\n"
                "HETATM 6 S S05 D XI3 E . 14.0 1.0 2.0 0.70 31.0 1003 A\n",
                encoding="utf-8",
            )
            ent = parse_mmcif_entities(cif_co)
            self.assertIn("ZN-29-S", ent["struct_title"])
            self.assertTrue(any("ZN-29-S" in d for d in ent["non_polymer_descriptions"]))
            ok_co = verify_mmcif_cocrystal_gate(cif_co, expected_ligand="XI3", min_ligand_heavy_atoms=5, expected_polymer_substr="phosphoribosyltransferase")
            self.assertTrue(ok_co["passed"] and ok_co["pocket_eligible"])
            self.assertFalse(verify_mmcif_cocrystal_gate(cif_co, expected_ligand="MISSING", min_ligand_heavy_atoms=5)["passed"])
            self.assertFalse(verify_mmcif_cocrystal_gate(cif_co, expected_ligand="XI3", expected_polymer_substr="DnaK")["passed"])

            cif_clash = root / "clash.cif"
            cif_clash.write_text(
                "data_TEST61\n_refine.ls_d_res_high 2.10\n"
                "loop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n1 polymer 'Target protein'\n2 non-polymer 'Test ligand'\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
                "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.label_asym_id\n_atom_site.label_seq_id\n"
                "_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.occupancy\n"
                "_atom_site.B_iso_or_equiv\n_atom_site.auth_seq_id\n_atom_site.auth_asym_id\n"
                "ATOM 1 C CA . SER A 162 0.0 0.0 0.0 1.00 10.0 162 A\n"
                "HETATM 2 C C01 . DH2 B . 1.80 0.0 0.0 0.63 20.0 401 A\n"
                "HETATM 3 O O02 . DH2 B . 3.20 0.0 0.0 0.63 20.0 401 A\n"
                "HETATM 4 C C03 . DH2 B . 4.50 0.0 0.0 0.63 20.0 401 A\n"
                "HETATM 5 C C04 . DH2 B . 5.80 0.0 0.0 0.63 20.0 401 A\n"
                "HETATM 6 O O05 . DH2 B . 7.10 0.0 0.0 0.63 20.0 401 A\n",
                encoding="utf-8",
            )
            r_cl = verify_mmcif_cocrystal_gate(cif_clash, expected_ligand="DH2", min_ligand_heavy_atoms=5)
            self.assertTrue(r_cl["partial_occupancy_ligand_flag"] and r_cl["asu_steric_clash_lt_2_2A"])
            self.assertAlmostEqual(r_cl["asu_min_ligand_polymer_dist_A"], 1.8, places=3)

            cif_clean = root / "clean.cif"
            cif_clean.write_text(cif_clash.read_text(encoding="utf-8").replace(" 0.63 ", " 1.00 ").replace(" 1.80 ", " 3.50 "), encoding="utf-8")
            r_ok = verify_mmcif_cocrystal_gate(cif_clean, expected_ligand="DH2", min_ligand_heavy_atoms=5)
            self.assertFalse(r_ok["partial_occupancy_ligand_flag"] or r_ok["asu_steric_clash_lt_2_2A"])

    def test_primary_ligand_organisms_buffers_and_symmetry_mates(self) -> None:
        from carbon_als.mmcif_parser import (
            CRYSTALLIZATION_BUFFERS,
            SOLVENT_AND_IONS,
            AtomRecord,
            ParsedMMCIF,
            compute_oligomeric_highlight_distances,
            load_mmcif_structure,
            parse_mmcif_organisms,
            parse_xray_unit_cell_and_symmetry,
            select_primary_ligand_instance,
        )

        self.assertTrue({"CIT", "ACT", "MES", "TRS", "EPE", "MPD"}.issubset(CRYSTALLIZATION_BUFFERS))
        self.assertTrue(CRYSTALLIZATION_BUFFERS.issubset(SOLVENT_AND_IONS))

        sd = ParsedMMCIF(
            polymer_atoms=[
                AtomRecord("ATOM", "OH", "TYR", "A", 782, 0.0, 0.0, 0.0, 20.0, "O", 1.0),
                AtomRecord("ATOM", "CG", "PHE", "A", 620, 0.0, 3.6, 0.0, 20.0, "C", 1.0),
                AtomRecord("ATOM", "CA", "ALA", "B", 100, 50.0, 0.0, 0.0, 20.0, "C", 1.0),
            ],
            modified_polymer_atoms=[],
            ligand_atoms=[
                AtomRecord("HETATM", "O2", "TSN", "A", 1201, 2.15, 0.0, 0.0, 18.0, "O", 1.0),
                AtomRecord("HETATM", "C1", "TSN", "A", 1201, 2.8, 0.8, 0.0, 18.0, "C", 1.0),
                AtomRecord("HETATM", "O2", "TSN", "B", 1202, 53.0, 0.0, 0.0, 18.0, "O", 1.0),
                AtomRecord("HETATM", "C1", "TSN", "B", 1202, 54.0, 0.0, 0.0, 18.0, "C", 1.0),
            ],
        )
        lig = select_primary_ligand_instance(sd, "TSN", contact_cutoff_a=4.5, highlight_residues=[782])
        self.assertEqual(lig["primary_ligand_instance"], "A:TSN1201")
        self.assertEqual((lig["n_asu_ligand_copies"], lig["primary_copy_heavy_atoms"], lig["asu_total_ligand_heavy_atoms"]), (2, 2, 4))
        self.assertTrue(lig["closest_atom_pair"]["is_polar_pair"])

        sd_cl = ParsedMMCIF(
            polymer_atoms=[AtomRecord("ATOM", "CG", "PHE", "A", 620, 3.6, 0.0, 0.0, 20.0, "C", 1.0)],
            modified_polymer_atoms=[],
            ligand_atoms=[AtomRecord("HETATM", "C1", "TSN", "A", 1201, 2.2, 0.0, 0.0, 18.0, "C", 1.0)],
        )
        lig_cl = select_primary_ligand_instance(sd_cl, "TSN", contact_cutoff_a=4.5)
        self.assertFalse(lig_cl["closest_atom_pair"]["is_polar_pair"])
        self.assertIn("steric clash", lig_cl["closest_atom_pair"]["chemistry_note"])

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cif_org = root / "org.cif"
            cif_org.write_text(
                "data_TEST\nloop_\n_entity_src_gen.entity_id\n_entity_src_gen.pdbx_gene_src_scientific_name\n"
                "_entity_src_gen.pdbx_gene_src_ncbi_taxonomy_id\n1 'Escherichia coli' 562\n2 'Homo sapiens' 9606\n#\n",
                encoding="utf-8",
            )
            self.assertEqual(parse_mmcif_organisms(cif_org), ["Escherichia coli", "Homo sapiens"])

            em_cif = root / "em.cif"
            em_cif.write_text(
                "data_SYNEM\n_cell.length_a 1.00\n_cell.length_b 1.00\n_cell.length_c 1.00\n"
                "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n_symmetry.space_group_name_H-M 'P 1'\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
                "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.auth_asym_id\n_atom_site.label_seq_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n"
                "ATOM 1 N N . ARG A 1 570 0.0 0.0 0.0 1.0 20.0\n"
                "HETATM 2 C C1 . CIT A . 901 1.0 1.0 1.0 1.0 20.0\n"
                "HETATM 3 C C2 . AEV A . 902 2.0 0.0 0.0 1.0 20.0\n",
                encoding="utf-8",
            )
            self.assertIsNone(parse_xray_unit_cell_and_symmetry(em_cif))
            self.assertEqual({a.comp_id for a in load_mmcif_structure(em_cif).ligand_atoms}, {"AEV"})

            xr_cif = root / "xr.cif"
            xr_cif.write_text(
                "data_SYNXR\n_cell.length_a 87.0\n_cell.length_b 117.0\n_cell.length_c 33.0\n"
                "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n_symmetry.space_group_name_H-M 'P 21 21 2'\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.id\n_atom_site.type_symbol\n_atom_site.label_atom_id\n"
                "_atom_site.label_alt_id\n_atom_site.label_comp_id\n_atom_site.auth_asym_id\n_atom_site.label_seq_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.occupancy\n_atom_site.B_iso_or_equiv\n"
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
            sym = parse_xray_unit_cell_and_symmetry(xr_cif)
            assert sym is not None
            self.assertEqual((sym["space_group"], len(sym["sg_ops"])), ("P 21 21 2", 4))
            oh = compute_oligomeric_highlight_distances(load_mmcif_structure(xr_cif), "Q1F", [570, 642, 662], cif_path=xr_cif, exptl_method="X-RAY DIFFRACTION", triad_residues=(570, 642, 662))
            self.assertEqual(oh["ligand_instance"], "B:Q1F801")
            self.assertAlmostEqual(oh["642"]["min_heavy_dist_A"], 2.8, places=3)
            self.assertAlmostEqual(oh["662"]["min_heavy_dist_A"], 3.3, places=3)
            self.assertIn("CRYSTAL_SYMM_MATE", oh["662"]["contact_source"])

    def test_space_group_closure_hexagonal_metric_polar_contacts_and_uniprot_map(self) -> None:
        from carbon_als.mmcif_parser import (
            CHIRAL_SPACE_GROUP_AFFINE_OPS,
            AtomRecord,
            ParsedMMCIF,
            analyze_ligand_polar_and_water_contacts,
            compute_oligomeric_highlight_distances,
            map_chain_auth_to_uniprot,
            parse_mmcif_exptl_method,
            parse_mmcif_struct_conn,
            parse_mmcif_waters,
            parse_xray_unit_cell_and_symmetry,
        )

        # True algebraic group closure (identity + closure under composition mod 1) & chiral det=+1 across all 21 space groups
        self.assertGreaterEqual(len(CHIRAL_SPACE_GROUP_AFFINE_OPS), 21)

        def _canon_op(m: np.ndarray, t: np.ndarray) -> tuple[tuple[int, ...], tuple[int, ...]]:
            m_int = tuple(int(round(x)) for x in m.flatten())
            t_mod = tuple(int(round(((float(x) % 1.0) + 1.0) % 1.0 * 12)) % 12 for x in t.flatten())
            return m_int, t_mod

        ident_key = _canon_op(np.eye(3), np.zeros(3))
        for sg_name, ops in CHIRAL_SPACE_GROUP_AFFINE_OPS.items():
            mats = [(np.array(m, dtype=float), np.array(t, dtype=float)) for m, t in ops]
            op_set = {_canon_op(m, t) for m, t in mats}
            self.assertEqual(len(op_set), len(mats), f"Duplicate symmetry op in {sg_name}")
            self.assertIn(ident_key, op_set, f"Missing identity in {sg_name}")
            for m1, t1 in mats:
                self.assertEqual(round(float(np.linalg.det(m1))), 1, f"Non-chiral det in {sg_name}")
                for m2, t2 in mats:
                    comp = _canon_op(m1 @ m2, m1 @ t2 + t1)
                    self.assertIn(comp, op_set, f"Group closure violated in {sg_name}")

        # All-pair polar H-bond, dipolar C-F, borderline 3.54 A, bridging HOH
        sd = ParsedMMCIF(
            polymer_atoms=[
                AtomRecord("ATOM", "CB", "TYR", "A", 258, 2.60, 0.0, 0.0, 20.0, "C", 1.0),
                AtomRecord("ATOM", "O", "TYR", "A", 258, 2.85, 0.0, 0.0, 20.0, "O", 1.0),
                AtomRecord("ATOM", "N", "TYR", "A", 258, 3.00, 0.0, 0.0, 20.0, "N", 1.0),
                AtomRecord("ATOM", "CD1", "LEU", "A", 466, 0.0, 8.30, 0.0, 20.0, "C", 1.0),
                AtomRecord("ATOM", "N", "LEU", "A", 466, 0.0, 8.437, 0.0, 20.0, "N", 1.0),
                AtomRecord("ATOM", "OH", "TYR", "A", 436, 0.0, 0.0, 3.54, 20.0, "O", 1.0),
                AtomRecord("ATOM", "N", "PHE", "A", 379, -5.0, 0.0, 0.0, 20.0, "N", 1.0),
            ],
            modified_polymer_atoms=[],
            ligand_atoms=[],
        )
        lig = [
            AtomRecord("HETATM", "N05", "LIG", "A", 901, 0.0, 0.0, 0.0, 18.0, "N", 1.0),
            AtomRecord("HETATM", "F1", "LIG", "A", 901, 0.0, 5.0, 0.0, 18.0, "F", 1.0),
        ]
        waters = [AtomRecord("HETATM", "O", "HOH", "A", 717, -2.5, 0.0, 0.0, 22.0, "O", 1.0)]
        pol = analyze_ligand_polar_and_water_contacts(sd, lig, waters=waters, contact_cutoff_a=4.0, polar_cutoff_a=3.5, borderline_cutoff_a=3.6)
        self.assertEqual((pol["n_polar_nos_residues"], pol["n_polar_nos_atom_pairs"], pol["n_polar_mainchain_only"], pol["n_polar_sidechain"]), (1, 2, 1, 0))
        self.assertEqual(pol["polar_nos_residues"][0]["polar_min_dist_A"], 2.85)
        self.assertEqual(pol["dipolar_cf_contacts"][0]["dipolar_cf_min_dist_A"], 3.437)
        self.assertEqual(pol["borderline_polar_nos"][0]["polar_min_dist_A"], 3.54)
        self.assertEqual(pol["bridging_waters"][0]["water"], "A:HOH717")

        # Segment-aware auth_seq_id -> UniProt mapping
        u_seq = "ACDEFGHIKLMNPQRSTVWY"
        aa3 = {"A": "ALA", "C": "CYS", "D": "ASP", "E": "GLU", "F": "PHE", "G": "GLY", "H": "HIS", "I": "ILE", "K": "LYS", "L": "LEU", "M": "MET", "N": "ASN", "P": "PRO", "Q": "GLN", "R": "ARG", "S": "SER", "T": "THR", "V": "VAL", "W": "TRP", "Y": "TYR"}
        seg_atoms = [AtomRecord("ATOM", "CA", aa3["E" if i == 9 else u_seq[i - 1]], "D", i - 1, float(i), 0.0, 0.0, 20.0, "C", 1.0) for i in range(1, 11)] + [
            AtomRecord("ATOM", "CA", aa3[u_seq[i - 1]], "D", i + 600, float(i), 0.0, 0.0, 20.0, "C", 1.0) for i in range(13, 21)
        ]
        umap = map_chain_auth_to_uniprot(ParsedMMCIF(polymer_atoms=seg_atoms), "D", u_seq)
        self.assertEqual((umap["coverage_pct"], umap["auth_to_uniprot"][0], umap["auth_to_uniprot"][613]), (100.0, 1, 13))
        self.assertEqual(umap["mutation_mismatches"][0]["label"], "K9E")
        self.assertEqual(umap["terminal_overhang_unmapped"], [])

        # N-terminal cloning scars (auth_seq_id <= 0, e.g. 3KYQ Leu0 / 6RSU Ala-1,Met0), C-terminal His-tag overhang,
        # point-mutation vs overhang tie-break, gap inside overhang, and <4-aa orphan overhang
        scar_atoms = [
            AtomRecord("ATOM", "CA", "ALA", "A", -1, -1.0, 0.0, 0.0, 20.0, "C", 1.0),
            AtomRecord("ATOM", "CA", "MET", "A", 0, 0.0, 0.0, 0.0, 20.0, "C", 1.0),
        ] + [
            # Position 1 mutated A->G (like 6RSU M1G) plus positions 2..20 exact, plus C-term His2 overhang (21, 22)
            AtomRecord("ATOM", "CA", aa3["G" if i == 1 else u_seq[i - 1]], "A", i, float(i), 0.0, 0.0, 20.0, "C", 1.0)
            for i in range(1, 21)
        ] + [
            AtomRecord("ATOM", "CA", "HIS", "A", 21, 21.0, 0.0, 0.0, 20.0, "C", 1.0),
            AtomRecord("ATOM", "CA", "HIS", "A", 22, 22.0, 0.0, 0.0, 20.0, "C", 1.0),
        ]
        umap_scar = map_chain_auth_to_uniprot(ParsedMMCIF(polymer_atoms=scar_atoms), "A", u_seq)
        self.assertEqual(umap_scar["n_mapped"], 20)
        self.assertEqual(umap_scar["n_unmapped"], 4)
        self.assertEqual(umap_scar["auth_to_uniprot"][1], 1)
        self.assertEqual(umap_scar["auth_to_uniprot"][20], 20)
        self.assertNotIn(-1, umap_scar["auth_to_uniprot"])
        self.assertNotIn(0, umap_scar["auth_to_uniprot"])
        self.assertNotIn(21, umap_scar["auth_to_uniprot"])
        self.assertEqual([m["label"] for m in umap_scar["mutation_mismatches"]], ["A1G"])
        self.assertEqual(
            [(o["auth_seq_id"], o["side"]) for o in umap_scar["terminal_overhang_unmapped"]],
            [(-1, "N_TERMINAL"), (0, "N_TERMINAL"), (21, "C_TERMINAL"), (22, "C_TERMINAL")],
        )

        # Gap inside C-terminal overhang + <4-aa orphan fragment with 1-aa N-terminal overhang
        u_seq40 = u_seq + u_seq
        orphan_gap_atoms = [
            AtomRecord("ATOM", "CA", "GLY", "B", 0, 0.0, 0.0, 0.0, 20.0, "C", 1.0),
            AtomRecord("ATOM", "CA", aa3[u_seq40[0]], "B", 1, 1.0, 0.0, 0.0, 20.0, "C", 1.0),
            AtomRecord("ATOM", "CA", aa3[u_seq40[1]], "B", 2, 2.0, 0.0, 0.0, 20.0, "C", 1.0),
        ] + [
            AtomRecord("ATOM", "CA", aa3[u_seq40[i - 1]], "B", i, float(i), 0.0, 0.0, 20.0, "C", 1.0)
            for i in range(21, 41)
        ] + [
            AtomRecord("ATOM", "CA", "HIS", "B", 45, 45.0, 0.0, 0.0, 20.0, "C", 1.0),
        ]
        umap_og = map_chain_auth_to_uniprot(ParsedMMCIF(polymer_atoms=orphan_gap_atoms), "B", u_seq40)
        self.assertEqual(umap_og["n_mapped"], 22)
        self.assertEqual(umap_og["auth_to_uniprot"][1], 1)
        self.assertEqual(umap_og["auth_to_uniprot"][40], 40)
        self.assertEqual(
            sorted((o["auth_seq_id"], o["side"]) for o in umap_og["terminal_overhang_unmapped"]),
            [(0, "N_TERMINAL"), (45, "C_TERMINAL")],
        )
        # Collision guard: uniprot_to_auth preserves first auth_seq_id deterministically if two segments ever project to same upos
        dup_atoms = [
            AtomRecord("ATOM", "CA", aa3[u_seq[i - 1]], "C", i, float(i), 0.0, 0.0, 20.0, "C", 1.0) for i in range(1, 11)
        ] + [
            AtomRecord("ATOM", "CA", aa3[u_seq[i - 1]], "C", i + 50, float(i), 0.0, 0.0, 20.0, "C", 1.0) for i in range(1, 11)
        ]
        umap_dup = map_chain_auth_to_uniprot(ParsedMMCIF(polymer_atoms=dup_atoms), "C", u_seq)
        self.assertEqual(umap_dup["uniprot_to_auth"][1], 1)

        # exptl_method, struct_conn, waters, strict_space_group, centered shift, AND hexagonal gamma=120 deg metric check
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cif_hex = root / "mini_hex.cif"
            cif_hex.write_text(
                "data_MINI\n_exptl.method 'X-RAY DIFFRACTION'\n"
                "_cell.length_a 50.0\n_cell.length_b 50.0\n_cell.length_c 50.0\n"
                "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 120.0\n"
                "_symmetry.space_group_name_H-M 'P 64'\n"
                "loop_\n_struct_conn.id\n_struct_conn.conn_type_id\n_struct_conn.ptnr1_auth_asym_id\n_struct_conn.ptnr1_auth_comp_id\n"
                "_struct_conn.ptnr1_auth_seq_id\n_struct_conn.ptnr1_label_atom_id\n_struct_conn.ptnr2_auth_asym_id\n"
                "_struct_conn.ptnr2_auth_comp_id\n_struct_conn.ptnr2_auth_seq_id\n_struct_conn.ptnr2_label_atom_id\n_struct_conn.pdbx_dist_value\n"
                "covale1 covale A CYS 463 SG A A1CZP 1102 C2 1.818\n#\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.label_atom_id\n_atom_site.label_comp_id\n_atom_site.auth_asym_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n_atom_site.type_symbol\n_atom_site.occupancy\n"
                "HETATM O HOH A 717 1.0 2.0 3.0 O 1.0\n#\n",
                encoding="utf-8",
            )
            em = parse_mmcif_exptl_method(cif_hex)
            self.assertTrue(em["is_xray"] and not em["is_cryo_em"])
            self.assertEqual(parse_mmcif_struct_conn(cif_hex, conn_type_ids={"covale"})[0]["dist_A"], 1.818)
            self.assertEqual(parse_mmcif_waters(cif_hex)[0].seq_id, 717)
            sym_hex = parse_xray_unit_cell_and_symmetry(cif_hex, strict_space_group=True)
            assert sym_hex is not None
            self.assertEqual(len(sym_hex["sg_ops"]), 6)

            # Hexagonal gamma=120 deg orthogonalization check: b-vector is (-25, 25*sqrt(3), 0), so shift +(0,1,0) moves polymer at (0,0,0) -> (-25, 43.3013, 0)
            b_vec_x, b_vec_y = -25.0, 25.0 * math.sqrt(3.0)
            sd_hex = ParsedMMCIF(
                polymer_atoms=[AtomRecord("ATOM", "CA", "ALA", "A", 10, 0.0, 0.0, 0.0, 20.0, "C", 1.0)],
                ligand_atoms=[AtomRecord("HETATM", "C1", "LIG", "A", 99, b_vec_x + 2.5, b_vec_y, 0.0, 20.0, "C", 1.0)],
            )
            hd_hex = compute_oligomeric_highlight_distances(sd_hex, "LIG", [10], cif_path=cif_hex, exptl_method="X-RAY DIFFRACTION")
            self.assertAlmostEqual(hd_hex["10"]["min_heavy_dist_A"], 2.5, places=3)

            cif_unk = root / "unk_sg.cif"
            cif_unk.write_text(
                "data_UNK\n_cell.length_a 50.0\n_cell.length_b 50.0\n_cell.length_c 50.0\n"
                "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n_symmetry.space_group_name_H-M 'F 41 3 2'\n",
                encoding="utf-8",
            )
            self.assertFalse(parse_xray_unit_cell_and_symmetry(cif_unk)["space_group_supported"])
            with self.assertRaises(ValueError) as ctx_sg:
                parse_xray_unit_cell_and_symmetry(cif_unk, strict_space_group=True)
            self.assertIn("UNSUPPORTED_SPACE_GROUP", str(ctx_sg.exception))

            cif_p1 = root / "p1.cif"
            cif_p1.write_text(
                "data_P1\n_cell.length_a 50.0\n_cell.length_b 50.0\n_cell.length_c 50.0\n"
                "_cell.angle_alpha 90.0\n_cell.angle_beta 90.0\n_cell.angle_gamma 90.0\n_symmetry.space_group_name_H-M 'P 1'\n",
                encoding="utf-8",
            )
            sd_sh = ParsedMMCIF(
                polymer_atoms=[AtomRecord("ATOM", "CA", "ALA", "A", 10, 10.0, 0.0, 0.0, 20.0, "C", 1.0)],
                ligand_atoms=[AtomRecord("HETATM", "C1", "LIG", "A", 99, 162.0, 0.0, 0.0, 20.0, "C", 1.0)],
            )
            hd_sh = compute_oligomeric_highlight_distances(sd_sh, "LIG", [10], cif_path=cif_p1, exptl_method="X-RAY DIFFRACTION")
            self.assertEqual(hd_sh["10"]["min_heavy_dist_A"], 2.0)
            self.assertIn("+(3,0,0)", hd_sh["10"]["contact_source"])

    def test_resolved_residue_spans_unmodeled_domain_and_uniprot_isoform_length_guard(self) -> None:
        from carbon_als.mmcif_parser import AtomRecord, ParsedMMCIF, check_uniprot_isoform_length_parity

        # Mimic PDB 7S0Q INSR chain A where L1-CR (aa 28-334) is unmodeled and density begins at aa 335 with an internal loop gap
        atoms = [
            AtomRecord("ATOM", "CA", "ALA", "A", seq, float(seq), 0.0, 0.0, 40.0, "C", 1.0)
            for seq in [*range(335, 360), *range(370, 400)]
        ]
        struct = ParsedMMCIF(polymer_atoms=atoms)
        sp = struct.resolved_residue_spans("A")
        self.assertEqual(sp["n_resolved"], 55)
        self.assertEqual(sp["min_seq_id"], 335)
        self.assertEqual(sp["max_seq_id"], 399)
        self.assertEqual(sp["resolved_spans"], [(335, 359), (370, 399)])
        self.assertEqual(sp["internal_gaps"], [(360, 369, 10)])
        self.assertEqual(struct.resolved_residue_spans("Z")["n_resolved"], 0)

        # Unmodeled L1-CR domain (aa 28-334 -> 0% resolved) MUST flag is_unmodeled_gap=True and raise when strict=True
        cov_l1 = struct.check_domain_resolved_coverage("A", 28, 334)
        self.assertTrue(cov_l1["is_unmodeled_gap"])
        self.assertEqual(cov_l1["resolved_in_domain"], 0)
        self.assertEqual(cov_l1["missing_spans_in_domain"], [(28, 334)])
        with self.assertRaises(ValueError) as ctx_gap:
            struct.check_domain_resolved_coverage("A", 28, 334, strict=True)
        self.assertIn("MMCIF_UNMODELED_DOMAIN_GAP", str(ctx_gap.exception))

        # Modeled FnIII-1 domain (aa 340-390 -> 41/51 = 80.4% resolved) passes
        cov_fn = struct.check_domain_resolved_coverage("A", 340, 390, strict=True)
        self.assertFalse(cov_fn["is_unmodeled_gap"])
        self.assertEqual(cov_fn["resolved_in_domain"], 41)
        self.assertEqual(cov_fn["missing_spans_in_domain"], [(360, 369)])

        # UniProt canonical vs alternate isoform length guard (Q12791 +65 aa shift)
        ok_iso = check_uniprot_isoform_length_parity("Q12791", 1236, 1236, strict=True)
        self.assertTrue(ok_iso["canonical_length_matched"])
        self.assertEqual(ok_iso["length_delta_aa"], 0)
        bad_iso = check_uniprot_isoform_length_parity("Q12791-2", 1171, 1236)
        self.assertFalse(bad_iso["canonical_length_matched"])
        self.assertEqual(bad_iso["length_delta_aa"], -65)
        with self.assertRaises(ValueError) as ctx_iso:
            check_uniprot_isoform_length_parity("Q12791-2", 1171, 1236, strict=True)
        self.assertIn("UNIPROT_ISOFORM_LENGTH_OFFSET", str(ctx_iso.exception))


class TestMedchemAndCNSMPO(unittest.TestCase):
    def test_henderson_hasselbalch_zwitterion_guard_without_rdkit(self) -> None:
        from carbon_als.medchem import henderson_hasselbalch_logd

        with self.assertRaises(ValueError) as ctx:
            henderson_hasselbalch_logd(1.58, pka_base=8.74, pka_acid=6.09)
        self.assertIn("ZWITTERION_LOGD_UNSUPPORTED", str(ctx.exception))

    @skip_unless_tag(HAS_RDKIT, "rdkit", "Optional rdkit package not installed in clean-clone environment")
    def test_wager_cns_mpo_zwitterion_pka_sweep_and_applicability_domain(self) -> None:
        from carbon_als.medchem import compute_cns_mpo_profile, has_basic_nitrogen_center, sweep_cns_mpo_pka

        m102 = compute_cns_mpo_profile("M102_S_apomorphine", "CN1CCc2cccc3c2[C@@H]1Cc1ccc(O)c(O)c1-3", pka_base=7.20, pka_acid=8.92)
        self.assertEqual((m102["hbd_nh_oh"], m102["wager_2010_mpo_v1"], m102["rankovic_2017_cns_mpo_v2"]), (2, 5.185, 5.0))
        self.assertIn("catechol_A(92)", m102["pains_alerts"])

        cb5083 = compute_cns_mpo_profile("CB_5083", "Cc1cc2c(C(N)=O)cccc2n1-c1nc2c(c(NCc3ccccc3)n1)COCC2", pka_base=5.5, pka_acid=None)
        self.assertEqual((cb5083["hbd_nh_oh"], cb5083["hbd_donor_atoms_ref"]), (3, 2))
        self.assertEqual((cb5083["wager_2010_mpo_v1"], cb5083["rankovic_2017_cns_mpo_v2"]), (3.606, 3.526))

        zw_noexp = compute_cns_mpo_profile("cipro_noexp", "O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", pka_base=8.74, pka_acid=6.09)
        self.assertTrue(zw_noexp["is_zwitterion_ph74"])
        self.assertIsNone(zw_noexp["logd74_hh"])
        zr = zw_noexp["wager_mpo_v1_zwitterion_sensitivity_range"]
        assert zr is not None
        self.assertAlmostEqual(zr[1] - zr[0], 1.0, places=6)
        self.assertIn("OPTIMISTIC CEILING", zw_noexp["zwitterion_logd_assumption_note"] or "")

        zw_exp = compute_cns_mpo_profile("cipro_exp", "O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", pka_base=8.74, pka_acid=6.09, experimental_logd74=-1.08)
        self.assertEqual(zw_exp["logd74_source_for_wager_v1"], "EXPERIMENTAL_LOGD74_OVERRIDE")

        thio = compute_cns_mpo_profile("monepantel_thio", "C[C@](C#N)(COc1cc(C#N)ccc1C(F)(F)F)NC(=O)c1ccc(SC(F)(F)F)cc1")
        self.assertEqual(thio["tpsa_convention"], "ERTL_NO_ONLY_EXCLUDE_SP")
        self.assertGreater(thio["tpsa_with_sp_ref"], thio["tpsa"] + 20.0)

        xl20_smi = "CN(Cc1ccccc1)[C@@H]1CCC[C@@H](n2cnc3c(N)ncnc32)[C@@H]1O"
        m_xl = compute_cns_mpo_profile("XL20", xl20_smi, pka_base=8.9)
        self.assertEqual(m_xl["primary_mpo_metric"], "WAGER_2010_2016_V1")
        self.assertTrue(m_xl["rankovic_2017_retracted_warning"])
        self.assertEqual(m_xl["rankovic_2017_retraction_pmid"], "30717590")
        sw = sweep_cns_mpo_pka("XL20", xl20_smi, (7.5, 8.5, 9.5))
        self.assertTrue(sw["wager_v1_pka_sensitive"] and sw["rankovic_v2_pka_sensitive"])
        self.assertGreater(sw["rankovic_v2_span"], 0.5)

        self.assertTrue(sweep_cns_mpo_pka("acid_cross", "O=C(O)c1ccccc1N", pka_grid=(4.5, 5.5), pka_acid=5.0)["any_point_flipped_zwitterion"])
        with self.assertRaises(ValueError) as ctx_zfl:
            sweep_cns_mpo_pka("acid_cross", "O=C(O)c1ccccc1N", pka_grid=(4.5, 5.5), pka_acid=5.0, forbid_zwitterion_flip=True)
        self.assertIn("PKA_SWEEP_ZWITTERION_FLIP", str(ctx_zfl.exception))

        mavo_smi = "COC(=O)N1CCC2C1CCCC2(O)C#Cc1cccc(C)c1"
        prid_smi = "CCCN1CCC(c2cccc(S(C)(=O)=O)c2)CC1"
        self.assertFalse(has_basic_nitrogen_center(mavo_smi))
        self.assertTrue(has_basic_nitrogen_center(prid_smi))
        # Basic aromatic sp2 centers (pyridine, imidazole, aminoquinazoline) vs non-basic anilines & weak diazines/azoles
        for basic_smi in ("c1ccncc1", "c1c[nH]cn1", "c1ccc2[nH]cnc2c1", "NCc1ccccc1"):
            self.assertTrue(has_basic_nitrogen_center(basic_smi), basic_smi)
        for nonbasic_smi in (
            "Nc1ccccc1",
            "CCOC(=O)Nc1ccc(NCc2ccc(F)cc2)cc1N",
            "NC1=NC2=C(S1)C=C(C=C2)OC(F)(F)F",
            "c1cncnc1",
            "c1cnccn1",
            "c1cocn1",
            "c1cscn1",
            "c1cc[nH]n1",
        ):
            self.assertFalse(has_basic_nitrogen_center(nonbasic_smi), nonbasic_smi)
        self.assertIsNotNone(compute_cns_mpo_profile("Mavo_bad", mavo_smi, pka_base=8.5)["non_basic_pka_warning"])
        with self.assertRaises(ValueError) as ctx_nb:
            compute_cns_mpo_profile("Mavo_strict", mavo_smi, pka_base=8.5, strict_ionization=True)
        self.assertIn("NON_BASIC_MOLECULE_PKA_BASE_MISMATCH", str(ctx_nb.exception))
        self.assertEqual(compute_cns_mpo_profile("Mavo_ok", mavo_smi, pka_base=None)["wager_2010_mpo_v1"], 5.474)

        mpa = compute_cns_mpo_profile("MPA", "CC1=C(C(=C(C2=C1COC2=O)O)CC=C(C)CCC(=O)O)OC", pka_acid=4.5)
        self.assertIn("ANIONIC_CARBOXYLIC_ACID_PH74_WAGER_V1_UNPENALIZED_EFFLUX_BLINDSPOT", mpa["wager_v1_applicability_domain_flags"])
        dolu = compute_cns_mpo_profile("Dolu", "C[C@@H]1CCO[C@@H]2N1C(=O)C3=C(C(=O)C(=CN3C2)C(=O)NCC4=C(C=C(C=C4)F)F)O", pka_acid=8.2)
        self.assertEqual(dolu["ionization_class"], "WEAKLY_ACIDIC_PREDOMINANTLY_NEUTRAL_PH74")
        self.assertEqual(dolu["wager_v1_applicability_domain_flags"], [])
        rilu = compute_cns_mpo_profile("Rilu", "NC1=NC2=C(S1)C=C(C=C2)OC(F)(F)F", pka_base=3.8)
        self.assertEqual(rilu["ionization_class"], "NEUTRAL_PH74")
        dig = compute_cns_mpo_profile("Dig", "C[C@H]1O[C@@H](O[C@H]2[C@@H](O)C[C@H](O[C@H]3[C@@H](O)C[C@H](O[C@H]4CC[C@@]5(C)[C@H](CC[C@@H]6[C@@H]5C[C@@H](O)[C@]7(C)[C@H](CC[C@]67O)C8=CC(=O)OC8)C4)O[C@@H]3C)O[C@@H]2C)C[C@H](O)[C@@H]1O")
        self.assertIn("OUT_OF_WAGER_V1_DOMAIN_MW_GT_500_OR_TPSA_GT_140", dig["wager_v1_applicability_domain_flags"])

    @skip_unless_tag(HAS_RDKIT, "rdkit", "Optional rdkit package not installed in clean-clone environment")
    def test_sulfonylurea_zwitterion_electrophile_smarts_and_smiles_parity(self) -> None:
        from carbon_als.medchem import (
            compute_cns_mpo_profile,
            screen_reactive_electrophile_smarts,
            verify_canonical_smiles_parity,
        )

        # Canonical MCC950 (CHEMBL3183703 / CID 9910393): acidic sulfonylurea with ZERO -COOH
        mcc_chembl = "CC(C)(O)c1coc(S(=O)(=O)NC(=O)Nc2c3c(cc4c2CCC4)CCC3)c1"
        mcc_pubchem = "CC(C)(C1=COC(=C1)S(=O)(=O)NC(=O)NC2=C3CCCC3=CC4=C2CCC4)O"
        deoxy_4288808 = "CC(C)(C)c1coc(S(=O)(=O)NC(=O)Nc2c3c(cc4c2CCC4)CCC3)c1"
        usnoflast = "CN1CCC[C@]1(C)/C=C/S(=O)(=O)NC(=O)Nc1c2c(cc3c1CCC3)CCC2"

        mcc_prof = compute_cns_mpo_profile("MCC950", mcc_chembl, pka_acid=5.2)
        self.assertIn("ANIONIC_SULFONYLUREA_OR_ACYLSULFONAMIDE_PH74_EFFLUX_WATCH", mcc_prof["wager_v1_applicability_domain_flags"])
        self.assertNotIn("ANIONIC_CARBOXYLIC_ACID_PH74_WAGER_V1_UNPENALIZED_EFFLUX_BLINDSPOT", mcc_prof["wager_v1_applicability_domain_flags"])
        self.assertEqual(mcc_prof["reactive_electrophile_smarts_alerts"], [])

        usno_prof = compute_cns_mpo_profile("Usnoflast", usnoflast, pka_base=9.2, pka_acid=5.2)
        self.assertIn("ZWITTERION_PH74_EFFLUX_AND_PERMEABILITY_WATCH", usno_prof["wager_v1_applicability_domain_flags"])
        self.assertIn("vinyl_sulfonylurea_or_vinylsulfonamide_michael_acceptor", usno_prof["reactive_electrophile_smarts_alerts"])
        self.assertEqual(screen_reactive_electrophile_smarts("NC1=NC2=C(S1)C=C(C=C2)OC(F)(F)F"), [])

        self.assertTrue(verify_canonical_smiles_parity(mcc_chembl, mcc_pubchem)["matched"])
        self.assertFalse(verify_canonical_smiles_parity(mcc_chembl, deoxy_4288808)["matched"])

    def test_mmcif_caveats_cofactor_ions_and_acceptor_acceptor_oo_proximity(self) -> None:
        from carbon_als.mmcif_parser import (
            AtomRecord,
            ParsedMMCIF,
            analyze_ligand_polar_and_water_contacts,
            parse_mmcif_cofactor_ions,
            parse_mmcif_pdb_caveats,
        )

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cif_cav = root / "32sr_like.cif"
            cif_cav.write_text(
                "data_32SR\n"
                "_database_PDB_caveat.id 1\n"
                "_database_PDB_caveat.text\n"
                ";DENSITY FOR SOME SIDECHAINS; OF LIGAND NOT OVERALL RESOLVED;\n"
                ";\n#\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.label_comp_id\n_atom_site.auth_asym_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
                "_atom_site.occupancy\n"
                "HETATM ADP A 1101 1.0 2.0 3.0 1.0\n"
                "HETATM MG A 1102 4.0 5.0 6.0 1.0\n#\n",
                encoding="utf-8",
            )
            cav = parse_mmcif_pdb_caveats(cif_cav)
            self.assertTrue(cav["has_caveat"])
            self.assertEqual(cav["n_caveats"], 1)
            self.assertIn("NOT OVERALL RESOLVED", cav["caveat_text"] or "")

            ions = parse_mmcif_cofactor_ions(cif_cav)
            self.assertTrue(ions["has_mg2"] and not ions["has_mn2"] and not ions["has_zn2"])
            self.assertEqual(ions["counts_by_ion"], {"MG": 1})

            cif_clean = root / "7alv_like.cif"
            cif_clean.write_text(
                "data_7ALV\n"
                "loop_\n_atom_site.group_PDB\n_atom_site.label_comp_id\n_atom_site.auth_asym_id\n"
                "_atom_site.auth_seq_id\n_atom_site.Cartn_x\n_atom_site.Cartn_y\n_atom_site.Cartn_z\n"
                "_atom_site.occupancy\n"
                "HETATM ADP A 1101 1.0 2.0 3.0 1.0\n#\n",
                encoding="utf-8",
            )
            self.assertFalse(parse_mmcif_pdb_caveats(cif_clean)["has_caveat"])
            self.assertFalse(parse_mmcif_cofactor_ions(cif_clean)["has_mg2"])

        # Non-OH ligand O1 near VAL113 backbone O (3.167 A) vs ASN111.ND2 (2.613 A)
        struct = ParsedMMCIF(
            polymer_atoms=[
                AtomRecord("ATOM", "O", "VAL", "A", 113, 3.167, 0.0, 0.0, 40.0, "O", 1.0),
                AtomRecord("ATOM", "ND2", "ASN", "A", 111, 0.0, 2.613, 0.0, 40.0, "N", 1.0),
            ],
            ligand_atoms=[
                AtomRecord("HETATM", "O1", "A1E5W", "A", 401, 0.0, 0.0, 0.0, 40.0, "O", 1.0),
            ],
        )
        res_no_oh = analyze_ligand_polar_and_water_contacts(struct, struct.ligand_atoms, ligand_has_oh=False)
        self.assertEqual(res_no_oh["n_polar_nos_residues"], 1)
        self.assertEqual(res_no_oh["polar_nos_residues"][0]["resname"], "ASN")
        self.assertEqual(res_no_oh["n_acceptor_acceptor_oo_proximity"], 1)
        self.assertEqual(res_no_oh["acceptor_acceptor_oo_proximity"][0]["interaction_class"], "ACCEPTOR_ACCEPTOR_OO_PROXIMITY_NOT_HBOND")
        self.assertEqual(res_no_oh["acceptor_acceptor_oo_proximity"][0]["oo_min_dist_A"], 3.167)

        # Default ligand_has_oh=True preserves classical H-bond counting for -OH donors (e.g. A1KFL phenol -> ALA228.O)
        res_oh = analyze_ligand_polar_and_water_contacts(struct, struct.ligand_atoms, ligand_has_oh=True)
        self.assertEqual(res_oh["n_polar_nos_residues"], 2)
        self.assertEqual(res_oh["n_acceptor_acceptor_oo_proximity"], 0)

    @skip_unless_tag(HAS_RDKIT, "rdkit", "Optional rdkit package not installed in clean-clone environment")
    def test_cyp_bioactivation_acylsulfamide_and_pka_sweep_guards(self) -> None:
        from carbon_als.medchem import (
            compute_cns_mpo_profile,
            screen_cyp_bioactivation_watches,
            sweep_cns_mpo_pka,
        )

        # 8WSM XE3 oxazole acylsulfamide: typed distinctly from sulfonylurea/acylsulfonamide & negative for 2-furan CYP watch
        xe3_smi = "Cc1ccc(cc1Nc2nc(co2)C(=O)NS(=O)(=O)N3CCCOCC3)C(F)(F)F"
        xe3_prof = compute_cns_mpo_profile("XE3", xe3_smi, pka_acid=4.8, experimental_logd74=2.4)
        self.assertIn("ANIONIC_ACYLSULFAMIDE_PH74_EFFLUX_WATCH", xe3_prof["wager_v1_applicability_domain_flags"])
        self.assertNotIn("ANIONIC_SULFONYLUREA_OR_ACYLSULFONAMIDE_PH74_EFFLUX_WATCH", xe3_prof["wager_v1_applicability_domain_flags"])
        self.assertEqual(xe3_prof["cyp_bioactivation_watch_alerts"], [])

        # MCC950 2-substituted furan -> CYP cis-enedial DILI watch; 32SR A1KFL -> 3-hydroxybenzylamine QM watch
        mcc_smi = "CC(C)(O)c1coc(S(=O)(=O)NC(=O)Nc2c3c(cc4c2CCC4)CCC3)c1"
        a1kfl_smi = "Cc1cc(nnc1c2ccc(cc2O)C(F)(F)F)NCc3cccc(c3)O"
        a1e5w_smi = "C[C@H]1c2ccc(cc2N(C(=O)N1C)Cc3c(cccc3Cl)F)C(=O)NCc4c(cc(cc4F)F)F"
        self.assertIn("2_substituted_furan_cyp_cis_enedial_dili_watch", screen_cyp_bioactivation_watches(mcc_smi))
        self.assertIn("hydroxybenzylamine_or_aminophenol_cyp_quinone_methide_watch", screen_cyp_bioactivation_watches(a1kfl_smi))
        self.assertEqual(screen_cyp_bioactivation_watches(a1e5w_smi), [])
        self.assertEqual(screen_cyp_bioactivation_watches("NC1=NC2=C(S1)C=C(C=C2)OC(F)(F)F"), [])

        # Non-basic A1E5W warns/blocks basic-pKa sweeps; auto_prune_above_pka_acid avoids silent zwitterion flip
        with self.assertRaises(ValueError) as ctx_nb:
            sweep_cns_mpo_pka("A1E5W", a1e5w_smi, pka_grid=(4.0, 6.0, 8.0), require_basic_center=True)
        self.assertIn("NON_BASIC_SWEEP_DISALLOWED", str(ctx_nb.exception))

        pruned = sweep_cns_mpo_pka(
            "Pyridine_phenol",
            "Oc1ccccc1c2ccncc2",
            pka_grid=(4.0, 6.0, 7.5, 8.5, 9.5),
            pka_acid=8.2,
            forbid_zwitterion_flip=True,
            auto_prune_above_pka_acid=True,
            require_basic_center=True,
        )
        self.assertEqual(pruned["pka_grid"], [4.0, 6.0, 7.5])
        self.assertEqual(pruned["pruned_points_above_pka_acid"], [8.5, 9.5])
        self.assertFalse(pruned["any_point_flipped_zwitterion"])


if __name__ == "__main__":
    unittest.main()
