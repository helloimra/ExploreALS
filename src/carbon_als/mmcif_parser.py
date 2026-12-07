"""Quote-safe mmCIF coordinate parser, Kabsch superposition, and 3D pocket steric scorer."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import math
import re
from typing import Any

import numpy as np

CIF_TOKEN_RE = re.compile(r"'[^']*'|\"[^\"]*\"|\S+")
CRYSTALLIZATION_BUFFERS = {
    "CIT", "ACT", "MES", "TRS", "EPE", "MPD", "PGE", "FMT", "TLA", "TAR", "ACY", "BME", "DTT", "IMD",
}
SOLVENT_AND_IONS = {
    "HOH", "WAT", "DOD", "NA", "CL", "MG", "ZN", "CA", "K", "SO4", "PO4", "GOL", "EDO", "PEG", "DMS",
} | CRYSTALLIZATION_BUFFERS


@dataclass
class AtomRecord:
    group_pdb: str
    atom_name: str
    comp_id: str
    chain_id: str
    seq_id: int | None
    x: float
    y: float
    z: float
    b_iso_or_plddt: float
    element: str = ""
    occupancy: float = 1.0

    @property
    def coord(self) -> np.ndarray:
        return np.array([self.x, self.y, self.z], dtype=float)

    @property
    def is_hydrogen(self) -> bool:
        el = self.element.strip().upper()
        if el:
            return el in {"H", "D"}
        an = self.atom_name.strip().upper()
        return an.startswith("H") or (len(an) >= 2 and an[0].isdigit() and an[1] == "H")


@dataclass
class ParsedMMCIF:
    polymer_atoms: list[AtomRecord] = field(default_factory=list)
    modified_polymer_atoms: list[AtomRecord] = field(default_factory=list)
    ligand_atoms: list[AtomRecord] = field(default_factory=list)

    def chain_ca_map(self, chain_id: str, include_modified: bool = True) -> dict[int, np.ndarray]:
        pool = self.polymer_atoms + (self.modified_polymer_atoms if include_modified else [])
        out: dict[int, np.ndarray] = {}
        for a in pool:
            if a.chain_id == chain_id and a.atom_name == "CA" and a.seq_id is not None and a.seq_id not in out:
                out[a.seq_id] = a.coord
        return out

    def residue_groups(
        self,
        chain_id: str | None = None,
        include_modified: bool = False,
    ) -> dict[tuple[str, int, str], list[AtomRecord]]:
        """Group polymer (and optionally modified polymer) atoms by (chain_id, auth_seq_id, comp_id)."""
        pool = self.polymer_atoms + (self.modified_polymer_atoms if include_modified else [])
        groups: dict[tuple[str, int, str], list[AtomRecord]] = {}
        for a in pool:
            if a.seq_id is None:
                continue
            if chain_id is not None and a.chain_id != chain_id:
                continue
            groups.setdefault((a.chain_id, a.seq_id, a.comp_id), []).append(a)
        return groups


def _unquote(tok: str) -> str:
    if len(tok) >= 2 and ((tok[0] == "'" and tok[-1] == "'") or (tok[0] == '"' and tok[-1] == '"')):
        return tok[1:-1]
    return tok


def parse_mmcif_resolution(cif_path: Path) -> float | None:
    """Extract experimental resolution (Angstroms) from _refine.ls_d_res_high or _em_3d_reconstruction.resolution."""
    keys = (
        "_refine.ls_d_res_high",
        "_em_3d_reconstruction.resolution",
        "_reflns.d_resolution_high",
    )
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    for line in lines:
        s = line.strip()
        for k in keys:
            if s.startswith(k):
                toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(s)]
                if len(toks) >= 2 and toks[0] == k:
                    try:
                        return float(toks[1])
                    except ValueError:
                        pass
    return None


def load_mmcif_structure(cif_path: Path, exclude_hydrogens: bool = True) -> ParsedMMCIF:
    """Parse mmCIF _atom_site safely, preserving quoted atom names, covalent HETATM polymer residues, and heavy-atom hygiene."""
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    parsed = ParsedMMCIF()
    i, n = 0, len(lines)
    while i < n:
        if lines[i].strip() == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if cols and cols[0].startswith("_atom_site."):
                col_idx = {c.split(".", 1)[1]: idx for idx, c in enumerate(cols)}
                g_i = col_idx["group_PDB"]
                atom_i = col_idx.get("label_atom_id", col_idx.get("auth_atom_id", 0))
                comp_i = col_idx.get("label_comp_id", col_idx.get("auth_comp_id", 0))
                asym_i = col_idx.get("auth_asym_id", col_idx.get("label_asym_id", 0))
                lasym_i = col_idx.get("label_asym_id")
                lseq_i = col_idx.get("label_seq_id")
                aseq_i = col_idx.get("auth_seq_id")
                alt_i = col_idx.get("label_alt_id")
                occ_i = col_idx.get("occupancy")
                model_i = col_idx.get("pdbx_PDB_model_num")
                elem_i = col_idx.get("type_symbol")
                x_i, y_i, z_i = col_idx["Cartn_x"], col_idx["Cartn_y"], col_idx["Cartn_z"]
                b_i = col_idx.get("B_iso_or_equiv")

                alt_buckets: dict[
                    tuple[str, str, str, int | None, str],
                    dict[str, list[tuple[float, str, AtomRecord]]],
                ] = {}

                while j < n:
                    raw = lines[j].strip()
                    if not raw or raw.startswith("#") or raw == "loop_" or raw.startswith("_") or raw.startswith("data_"):
                        break
                    toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(raw)]
                    j += 1
                    if len(toks) < len(cols):
                        continue
                    if model_i is not None and toks[model_i] not in {"1", ".", "?"}:
                        continue
                    alt_val = toks[alt_i] if alt_i is not None else "."
                    grp = toks[g_i]
                    if grp not in {"ATOM", "HETATM"}:
                        continue
                    comp = toks[comp_i].upper()
                    elem = toks[elem_i].strip().upper() if (elem_i is not None and toks[elem_i] not in {".", "?"}) else ""
                    lseq_raw = toks[lseq_i] if lseq_i is not None else "."
                    aseq_raw = toks[aseq_i] if aseq_i is not None else "."
                    is_polymer_seq = lseq_raw not in {".", "?"}
                    seq_val: int | None = None
                    if aseq_raw not in {".", "?"}:
                        try:
                            seq_val = int(aseq_raw)
                        except ValueError:
                            seq_val = None
                    if seq_val is None and is_polymer_seq:
                        try:
                            seq_val = int(lseq_raw)
                        except ValueError:
                            seq_val = None
                    occ_val = 1.0
                    if occ_i is not None and toks[occ_i] not in {".", "?"}:
                        try:
                            occ_val = float(toks[occ_i])
                        except ValueError:
                            occ_val = 1.0
                    rec = AtomRecord(
                        group_pdb=grp,
                        atom_name=toks[atom_i],
                        comp_id=comp,
                        chain_id=toks[asym_i],
                        seq_id=seq_val,
                        x=float(toks[x_i]),
                        y=float(toks[y_i]),
                        z=float(toks[z_i]),
                        b_iso_or_plddt=float(toks[b_i]) if (b_i is not None and toks[b_i] not in {".", "?"}) else 0.0,
                        element=elem,
                        occupancy=occ_val,
                    )
                    if exclude_hydrogens and rec.is_hydrogen:
                        continue
                    if grp == "ATOM":
                        bucket_name = "polymer"
                    elif is_polymer_seq:
                        bucket_name = "modified"
                    elif comp not in SOLVENT_AND_IONS:
                        bucket_name = "ligand"
                    else:
                        continue

                    if alt_val in {".", "?"}:
                        if bucket_name == "polymer":
                            parsed.polymer_atoms.append(rec)
                        elif bucket_name == "modified":
                            parsed.modified_polymer_atoms.append(rec)
                        else:
                            parsed.ligand_atoms.append(rec)
                    else:
                        lasym_val = toks[lasym_i] if lasym_i is not None else rec.chain_id
                        rkey = (grp, rec.chain_id, lasym_val, seq_val, comp)
                        alt_buckets.setdefault(rkey, {}).setdefault(alt_val, []).append((occ_val, bucket_name, rec))

                # Resolve alternate conformers per residue/ligand instance: highest mean occupancy, alphabetical tie-break
                for alt_map in alt_buckets.values():
                    best_alt = min(
                        alt_map.keys(),
                        key=lambda a: (-round(sum(x[0] for x in alt_map[a]) / max(1, len(alt_map[a])), 6), a),
                    )
                    for _, bucket_name, rec in alt_map[best_alt]:
                        if bucket_name == "polymer":
                            parsed.polymer_atoms.append(rec)
                        elif bucket_name == "modified":
                            parsed.modified_polymer_atoms.append(rec)
                        else:
                            parsed.ligand_atoms.append(rec)
                i = j
                continue
        i += 1
    return parsed


def ca_rmsd_kabsch(coords_p: np.ndarray, coords_q: np.ndarray) -> float:
    """Optimal rigid-body C-alpha RMSD (in Angstroms) via Kabsch SVD."""
    if coords_p.shape != coords_q.shape or coords_p.ndim != 2 or coords_p.shape[1] != 3 or len(coords_p) < 3:
        raise ValueError(f"Invalid coordinate arrays for Kabsch RMSD: {coords_p.shape} vs {coords_q.shape}")
    p_c = coords_p - coords_p.mean(axis=0)
    q_c = coords_q - coords_q.mean(axis=0)
    cov = p_c.T @ q_c
    v, s, wt = np.linalg.svd(cov)
    d = np.sign(np.linalg.det(v @ wt))
    rot = v @ np.diag([1.0, 1.0, d]) @ wt
    diff = (p_c @ rot) - q_c
    return float(np.sqrt(np.mean(np.sum(diff * diff, axis=1))))


def score_pocket_steric_complementarity(
    pocket_coords: np.ndarray,
    mol_mw_da: float,
    target_cavity_a3: float,
    min_offtarget_ic50_nm: float | None = None,
) -> dict[str, float | bool]:
    """Score 3D cavity volume occupancy (~1.22 A3/Da) + spherical pocket clearance + off-target selectivity."""
    span = np.ptp(pocket_coords, axis=0)
    eff_radius_a = float(np.min(span) * 0.5)
    est_mol_vol_a3 = mol_mw_da * 0.92
    fill_ratio = est_mol_vol_a3 / max(abs(target_cavity_a3), 1.0)
    steric_clash = est_mol_vol_a3 > (4.0 / 3.0) * np.pi * (max(eff_radius_a, 1.5) ** 3)
    offtarget_clean = True if min_offtarget_ic50_nm is None else (min_offtarget_ic50_nm >= 1000.0)
    score = max(0.0, 100.0 - 25.0 * abs(np.log2(max(fill_ratio, 0.1)))) * (0.0 if steric_clash else 1.0)
    if not offtarget_clean:
        score *= 0.25
    return {
        "est_mol_vol_a3": round(est_mol_vol_a3, 2),
        "cavity_fill_ratio": round(fill_ratio, 3),
        "steric_clash_flag": bool(steric_clash),
        "offtarget_clean_ge_1uM": bool(offtarget_clean),
        "pocket_selectivity_score": round(float(score), 2),
    }


def _tokenize_cif_block(lines: list[str], start: int, end: int) -> list[str]:
    """Tokenize an mmCIF slice, handling single/double quotes and column-0 semicolon multiline blocks."""
    tokens: list[str] = []
    idx = start
    while idx < end:
        raw = lines[idx]
        if raw.startswith(";"):
            buf = [raw[1:]]
            idx += 1
            while idx < end and not lines[idx].startswith(";"):
                buf.append(lines[idx])
                idx += 1
            if idx < end and lines[idx].startswith(";"):
                idx += 1
            tokens.append(" ".join(s.strip() for s in buf if s.strip()))
            continue
        s = raw.strip()
        idx += 1
        if not s or s.startswith("#"):
            continue
        # Strip inline # comments outside quotes
        for tok in CIF_TOKEN_RE.findall(s):
            if tok.startswith("#"):
                break
            tokens.append(_unquote(tok))
    return tokens


def parse_mmcif_entities(cif_path: Path) -> dict[str, Any]:
    """Extract `_struct.title` and all `_entity` polymer/non-polymer descriptions from an mmCIF file."""
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    struct_title = ""
    entities: list[dict[str, str]] = []

    i = 0
    while i < n:
        s = lines[i].strip()
        if s.startswith("_struct.title"):
            toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(s)]
            if len(toks) >= 2 and toks[0] == "_struct.title":
                struct_title = toks[1].strip()
                i += 1
            elif i + 1 < n and lines[i + 1].startswith(";"):
                buf = [lines[i + 1][1:]]
                j = i + 2
                while j < n and not lines[j].startswith(";"):
                    buf.append(lines[j])
                    j += 1
                struct_title = " ".join(x.strip() for x in buf if x.strip())
                i = j + 1
            elif i + 1 < n:
                struct_title = _unquote(lines[i + 1].strip())
                i += 2
            else:
                i += 1
            continue

        if s == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if cols and all(c.startswith("_entity.") for c in cols):
                k = j
                while k < n:
                    st = lines[k].strip()
                    if lines[k].startswith(";"):
                        k += 1
                        while k < n and not lines[k].startswith(";"):
                            k += 1
                        k += 1
                        continue
                    if st.startswith("#") or st == "loop_" or st.startswith("_") or st.startswith("data_"):
                        break
                    k += 1
                toks = _tokenize_cif_block(lines, j, k)
                col_names = [c.split(".", 1)[1] for c in cols]
                width = len(col_names)
                for off in range(0, len(toks) - (len(toks) % width), width):
                    rec = dict(zip(col_names, toks[off : off + width]))
                    entities.append(
                        {
                            "id": rec.get("id", ""),
                            "type": rec.get("type", ""),
                            "description": rec.get("pdbx_description", ""),
                            "mutation": rec.get("pdbx_mutation", ""),
                        }
                    )
                i = k
                continue
        i += 1

    # Single-entity key-value fallback (non-loop _entity.*)
    if not entities:
        kv: dict[str, str] = {}
        for idx, raw in enumerate(lines):
            st = raw.strip()
            if st.startswith("_entity."):
                toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(st)]
                key = toks[0].split(".", 1)[1]
                if len(toks) >= 2:
                    kv[key] = toks[1]
                elif idx + 1 < n and lines[idx + 1].startswith(";"):
                    buf = [lines[idx + 1][1:]]
                    m = idx + 2
                    while m < n and not lines[m].startswith(";"):
                        buf.append(lines[m])
                        m += 1
                    kv[key] = " ".join(x.strip() for x in buf if x.strip())
        if kv:
            entities.append(
                {
                    "id": kv.get("id", "1"),
                    "type": kv.get("type", ""),
                    "description": kv.get("pdbx_description", ""),
                    "mutation": kv.get("pdbx_mutation", ""),
                }
            )

    return {
        "struct_title": struct_title,
        "entities": entities,
        "polymer_descriptions": [e["description"] for e in entities if e.get("type") == "polymer" and e.get("description")],
        "non_polymer_descriptions": [e["description"] for e in entities if e.get("type") == "non-polymer" and e.get("description")],
    }


def verify_mmcif_cocrystal_gate(
    cif_path: Path,
    *,
    max_resolution_a: float = 3.2,
    expected_ligand: str | None = None,
    min_ligand_heavy_atoms: int = 5,
    expected_polymer_substr: str | None = None,
) -> dict[str, Any]:
    """Verify co-crystal resolution, polymer entity identity, and expected bound ligand heavy-atom recovery.

    Prevents resolution-only structural gates from silently passing when a co-crystal ligand is
    dropped (e.g., single non-'A' alt_id conformers like 8F7L XI3) or mismatched in identity.
    """
    res = parse_mmcif_resolution(cif_path)
    ent = parse_mmcif_entities(cif_path)
    struct = load_mmcif_structure(cif_path, exclude_hydrogens=True)
    chains = sorted({a.chain_id for a in struct.polymer_atoms})
    lig_counts: dict[str, int] = {}
    lig_chains: dict[str, set[str]] = {}
    for a in struct.ligand_atoms:
        lig_counts[a.comp_id] = lig_counts.get(a.comp_id, 0) + 1
        lig_chains.setdefault(a.comp_id, set()).add(a.chain_id)

    pocket_eligible = bool(res is not None and res <= max_resolution_a)
    exp_lig_key = expected_ligand.upper() if expected_ligand else None
    exp_lig_atoms = lig_counts.get(exp_lig_key, 0) if exp_lig_key else 0
    exp_lig_ok = True if exp_lig_key is None else (exp_lig_atoms >= min_ligand_heavy_atoms)

    poly_ok = True
    if expected_polymer_substr:
        needle = expected_polymer_substr.lower()
        poly_ok = any(needle in d.lower() for d in ent["polymer_descriptions"])

    exp_lig_occ_range: list[float] | None = None
    partial_occ_flag = False
    asu_min_dist_a: float | None = None
    asu_clash_flag = False
    if exp_lig_key and exp_lig_atoms > 0:
        exp_atoms = [a for a in struct.ligand_atoms if a.comp_id == exp_lig_key]
        occs = [float(a.occupancy) for a in exp_atoms]
        if occs:
            exp_lig_occ_range = [round(min(occs), 3), round(max(occs), 3)]
            partial_occ_flag = bool(min(occs) < 0.99)
        if struct.polymer_atoms:
            lig_xyz = np.array([a.coord for a in exp_atoms], dtype=np.float64)
            poly_xyz = np.array([a.coord for a in struct.polymer_atoms], dtype=np.float64)
            # Bounding-box prefilter within 5.0 A before exact pairwise distances (fast even for large complexes)
            lo = lig_xyz.min(axis=0) - 5.0
            hi = lig_xyz.max(axis=0) + 5.0
            mask = np.all((poly_xyz >= lo) & (poly_xyz <= hi), axis=1)
            if np.any(mask):
                sub_poly = poly_xyz[mask]
                dmat = np.linalg.norm(lig_xyz[:, None, :] - sub_poly[None, :, :], axis=2)
                asu_min_dist_a = round(float(dmat.min()), 3)
                asu_clash_flag = bool(asu_min_dist_a < 2.2)

    return {
        "pdb_file": cif_path.name,
        "struct_title": ent["struct_title"],
        "resolution_A": round(float(res), 3) if res is not None else None,
        "pocket_eligible": pocket_eligible,
        "polymer_chains": chains,
        "n_heavy_polymer_atoms": len(struct.polymer_atoms),
        "polymer_descriptions": ent["polymer_descriptions"],
        "non_polymer_descriptions": ent["non_polymer_descriptions"],
        "ligand_heavy_atom_counts": dict(sorted(lig_counts.items())),
        "ligand_chains": {k: sorted(v) for k, v in sorted(lig_chains.items())},
        "expected_ligand": exp_lig_key,
        "expected_ligand_heavy_atoms": exp_lig_atoms if exp_lig_key else None,
        "expected_ligand_occupancy_range": exp_lig_occ_range,
        "partial_occupancy_ligand_flag": partial_occ_flag,
        "asu_min_ligand_polymer_dist_A": asu_min_dist_a,
        "asu_steric_clash_lt_2_2A": asu_clash_flag,
        "expected_ligand_verified": exp_lig_ok,
        "expected_polymer_verified": poly_ok,
        "passed": bool(exp_lig_ok and poly_ok and len(struct.polymer_atoms) > 0),
    }


def parse_mmcif_organisms(cif_path: Path) -> list[str]:
    """Parse organism scientific names from both `loop_` and key-value `_entity_src_gen` / `_entity_src_nat` blocks.

    Rejects missing tokens (`?`, `.`) and any `_`-prefixed mmCIF header tag so multi-column `loop_`
    headers can never leak column names into `organisms_detected`.
    """
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    organisms: set[str] = set()
    target_tags = {
        "_entity_src_gen.pdbx_gene_src_scientific_name",
        "_entity_src_nat.pdbx_organism_scientific",
    }

    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            t_idxs = [idx for idx, c in enumerate(cols) if c in target_tags]
            if cols and t_idxs:
                k = j
                while k < n:
                    st = lines[k].strip()
                    if lines[k].startswith(";"):
                        k += 1
                        while k < n and not lines[k].startswith(";"):
                            k += 1
                        k += 1
                        continue
                    if st.startswith("#") or st == "loop_" or st.startswith("_") or st.startswith("data_"):
                        break
                    k += 1
                toks = _tokenize_cif_block(lines, j, k)
                width = len(cols)
                for off in range(0, len(toks) - (len(toks) % width), width):
                    row = toks[off : off + width]
                    for ti in t_idxs:
                        val = row[ti].strip()
                        if val and val not in ("?", ".") and not val.startswith("_"):
                            organisms.add(val)
                i = k
                continue
        elif any(s.startswith(tag) for tag in target_tags):
            toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(s)]
            if len(toks) >= 2 and toks[0] in target_tags:
                val = toks[1].strip()
                if val and val not in ("?", ".") and not val.startswith("_"):
                    organisms.add(val)
            elif i + 1 < n and lines[i + 1].startswith(";"):
                buf = [lines[i + 1][1:]]
                m = i + 2
                while m < n and not lines[m].startswith(";"):
                    buf.append(lines[m])
                    m += 1
                val = " ".join(x.strip() for x in buf if x.strip())
                if val and val not in ("?", ".") and not val.startswith("_"):
                    organisms.add(val)
                i = m + 1
                continue
        i += 1
    return sorted(organisms)


def select_primary_ligand_instance(
    struct: ParsedMMCIF,
    ligand_comp_id: str,
    *,
    contact_cutoff_a: float = 4.5,
    highlight_residues: list[int] | None = None,
) -> dict[str, Any]:
    """Select a single primary ASU ligand instance by maximum heavy-atom polymer contact count.

    Prevents pooling multi-copy ASU instances across chains and annotates closest heavy-atom pair
    chemistry (distinguishing polar H-bonds from close hydrophobic or steric contacts).
    """
    lig_key = ligand_comp_id.upper()
    all_lig = [a for a in struct.ligand_atoms if a.comp_id == lig_key]
    asu_total = len(all_lig)
    if not all_lig or not struct.polymer_atoms:
        return {
            "primary_ligand_inspected": lig_key,
            "primary_ligand_instance": None,
            "n_asu_ligand_copies": 0,
            "primary_copy_heavy_atoms": 0,
            "asu_total_ligand_heavy_atoms": asu_total,
            "closest_atom_pair": None,
            "n_contact_residues": 0,
            "top_contact_residues": [],
            "highlight_residue_distances": {},
        }

    by_inst: dict[tuple[str, int], list[AtomRecord]] = {}
    for a in all_lig:
        by_inst.setdefault((a.chain_id, a.seq_id), []).append(a)

    poly_xyz = np.array([a.coord for a in struct.polymer_atoms], dtype=np.float64)
    best_key: tuple[str, int] | None = None
    best_cnt = -1
    for (lch, lseq), latoms in sorted(by_inst.items()):
        lxyz = np.array([a.coord for a in latoms], dtype=np.float64)
        n_cnt = int(np.sum(np.linalg.norm(lxyz[:, None, :] - poly_xyz[None, :, :], axis=2) <= contact_cutoff_a))
        if n_cnt > best_cnt:
            best_cnt = n_cnt
            best_key = (lch, lseq)
    assert best_key is not None

    lig_atoms = by_inst[best_key]
    lig_xyz = np.array([a.coord for a in lig_atoms], dtype=np.float64)
    rgroups = struct.residue_groups(include_modified=True)
    contact_residues: list[dict[str, Any]] = []
    highlight_dists: dict[str, dict[str, Any]] = {}
    closest_pair: dict[str, Any] | None = None
    best_d = 999.0

    for (ch, seq, rcomp), ratoms in rgroups.items():
        rxyz = np.array([a.coord for a in ratoms], dtype=np.float64)
        dmat = np.linalg.norm(lig_xyz[:, None, :] - rxyz[None, :, :], axis=2)
        dmin = float(dmat.min())
        n_cnt = int(np.sum(dmat <= contact_cutoff_a))
        if dmin < best_d:
            best_d = dmin
            li_i, ri_i = np.unravel_index(int(np.argmin(dmat)), dmat.shape)
            la, ra = lig_atoms[li_i], ratoms[ri_i]
            polar = la.element in ("O", "N", "S") and ra.element in ("O", "N", "S")
            if polar and 2.0 <= dmin <= 3.5:
                chem_note = "Canonical polar H-bond / catalytic polar contact (not a carbon-carbon steric clash)"
            elif dmin < 2.2 and not polar:
                chem_note = "Potential non-polar steric clash (<2.2 A)"
            else:
                chem_note = "Close hydrophobic/van der Waals contact"
            closest_pair = {
                "ligand_atom": f"{la.chain_id}:{la.comp_id}.{la.atom_name}({la.element})",
                "protein_atom": f"{ra.chain_id}:{ra.comp_id}{ra.seq_id}.{ra.atom_name}({ra.element})",
                "distance_A": round(dmin, 3),
                "is_polar_pair": bool(polar),
                "chemistry_note": chem_note,
            }
        if dmin <= contact_cutoff_a:
            contact_residues.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "min_heavy_dist_A": round(dmin, 3),
                "n_contacts_le_cutoff": n_cnt,
            })
        if highlight_residues and seq in highlight_residues and ch == best_key[0]:
            highlight_dists[f"{ch}:{rcomp}{seq}"] = {"min_heavy_dist_A": round(dmin, 3), "n_contacts_le_cutoff": n_cnt}

    contact_residues.sort(key=lambda r: (-r["n_contacts_le_cutoff"], r["min_heavy_dist_A"]))
    if highlight_residues and not highlight_dists and contact_residues:
        primary_poly_ch = contact_residues[0]["chain"]
        for (ch, seq, rcomp), ratoms in rgroups.items():
            if seq in highlight_residues and ch == primary_poly_ch:
                rxyz = np.array([a.coord for a in ratoms], dtype=np.float64)
                dmat = np.linalg.norm(lig_xyz[:, None, :] - rxyz[None, :, :], axis=2)
                highlight_dists[f"{ch}:{rcomp}{seq}"] = {
                    "min_heavy_dist_A": round(float(dmat.min()), 3),
                    "n_contacts_le_cutoff": int(np.sum(dmat <= contact_cutoff_a)),
                }

    return {
        "primary_ligand_inspected": lig_key,
        "primary_ligand_instance": f"{best_key[0]}:{lig_key}{best_key[1]}",
        "n_asu_ligand_copies": len(by_inst),
        "primary_copy_heavy_atoms": len(lig_atoms),
        "asu_total_ligand_heavy_atoms": asu_total,
        "closest_atom_pair": closest_pair,
        "n_contact_residues": len(contact_residues),
        "top_contact_residues": contact_residues[:18],
        "highlight_residue_distances": highlight_dists,
    }


def parse_xray_unit_cell_and_symmetry(cif_path: Path) -> dict[str, Any] | None:
    """Parse X-ray crystallographic unit cell orthogonalization matrices & space-group ops from an mmCIF.

    Returns ``None`` for cryo-EM structures (dummy 1x1x1 cells <= 5.0 A) or missing cell records so
    crystal lattice translations are NEVER applied to cryo-EM maps.
    """
    cell: dict[str, str] = {}
    keys = (
        "_cell.length_a", "_cell.length_b", "_cell.length_c",
        "_cell.angle_alpha", "_cell.angle_beta", "_cell.angle_gamma",
        "_symmetry.space_group_name_H-M",
    )
    for ln in cif_path.read_text(encoding="utf-8", errors="replace").splitlines():
        for k in keys:
            if ln.startswith(k + " ") or ln.startswith(k + "\t"):
                cell[k] = _unquote(ln[len(k):].strip())
                break
        if len(cell) == len(keys):
            break
    try:
        a = float(cell["_cell.length_a"])
        b = float(cell["_cell.length_b"])
        c = float(cell["_cell.length_c"])
        al = math.radians(float(cell["_cell.angle_alpha"]))
        be = math.radians(float(cell["_cell.angle_beta"]))
        ga = math.radians(float(cell["_cell.angle_gamma"]))
    except (KeyError, ValueError):
        return None
    if a <= 5.0 or b <= 5.0 or c <= 5.0:
        return None
    ca, cb, cg, sg_ang = math.cos(al), math.cos(be), math.cos(ga), math.sin(ga)
    vol = a * b * c * math.sqrt(max(1e-12, 1.0 - ca * ca - cb * cb - cg * cg + 2.0 * ca * cb * cg))
    m_f2c = np.array([
        [a, b * cg, c * cb],
        [0.0, b * sg_ang, c * (ca - cb * cg) / sg_ang],
        [0.0, 0.0, vol / (a * b * sg_ang)],
    ], dtype=float)
    m_c2f = np.linalg.inv(m_f2c)
    sg_name = cell.get("_symmetry.space_group_name_H-M", "P 1")
    sg_ops = [lambda x, y, z: (x, y, z)]
    if sg_name == "P 21 21 2":
        sg_ops = [
            lambda x, y, z: (x, y, z),
            lambda x, y, z: (-x, -y, z),
            lambda x, y, z: (-x + 0.5, y + 0.5, -z),
            lambda x, y, z: (x + 0.5, -y + 0.5, -z),
        ]
    elif sg_name == "P 21 21 21":
        sg_ops = [
            lambda x, y, z: (x, y, z),
            lambda x, y, z: (-x + 0.5, -y, z + 0.5),
            lambda x, y, z: (-x, y + 0.5, -z + 0.5),
            lambda x, y, z: (x + 0.5, -y + 0.5, -z),
        ]
    elif sg_name == "P 1 21 1":
        sg_ops = [
            lambda x, y, z: (x, y, z),
            lambda x, y, z: (-x, y + 0.5, -z),
        ]
    elif sg_name == "C 1 2 1":
        sg_ops = [
            lambda x, y, z: (x, y, z),
            lambda x, y, z: (-x, y, -z),
            lambda x, y, z: (x + 0.5, y + 0.5, z),
            lambda x, y, z: (-x + 0.5, y + 0.5, -z),
        ]
    elif sg_name == "C 2 2 21":
        sg_ops = [
            lambda x, y, z: (x, y, z),
            lambda x, y, z: (-x, -y, z + 0.5),
            lambda x, y, z: (-x, y, -z + 0.5),
            lambda x, y, z: (x, -y, -z),
            lambda x, y, z: (x + 0.5, y + 0.5, z),
            lambda x, y, z: (-x + 0.5, -y + 0.5, z + 0.5),
            lambda x, y, z: (-x + 0.5, y + 0.5, -z + 0.5),
            lambda x, y, z: (x + 0.5, -y + 0.5, -z),
        ]
    return {"m_f2c": m_f2c, "m_c2f": m_c2f, "sg_ops": sg_ops, "space_group": sg_name}


def compute_oligomeric_highlight_distances(
    struct: ParsedMMCIF,
    ccd: str,
    highlight_residues: list[int],
    *,
    cif_path: Path | None = None,
    exptl_method: str = "",
    triad_residues: tuple[int, ...] = (),
) -> dict[str, Any]:
    """Compute exact minimum heavy-atom distances across ALL ligand copies and ALL polymer chains
    (plus X-ray crystal symmetry mates when ``cif_path`` is an X-ray crystal structure).

    When ``triad_residues`` are all present in the construct (e.g. ``(570, 642, 662)`` for SARM1 TIR),
    selects the canonical interior oligomeric active site minimizing the worst-case triad distance
    instead of arbitrarily grabbing the first ligand copy (which may be a filament-end or retracted copy).
    """
    lig_key = ccd.strip().upper()
    lig_atoms = [a for a in struct.ligand_atoms if a.comp_id.upper() == lig_key and not a.is_hydrogen]
    poly_atoms = [a for a in struct.polymer_atoms if not a.is_hydrogen]
    by_inst: dict[tuple[str, int | None], list[AtomRecord]] = {}
    for a in lig_atoms:
        by_inst.setdefault((a.chain_id, a.seq_id), []).append(a)
    if not by_inst:
        return {}

    xray_sym = (
        parse_xray_unit_cell_and_symmetry(cif_path)
        if (cif_path is not None and "X-RAY" in exptl_method.upper())
        else None
    )

    by_rn_ch: dict[int, dict[tuple[str, str], np.ndarray]] = {}
    for rn in highlight_residues:
        ch_map: dict[tuple[str, str], list[list[float]]] = {}
        for a in poly_atoms:
            if a.seq_id == rn:
                ch_map.setdefault((a.chain_id, a.comp_id), []).append([a.x, a.y, a.z])
        by_rn_ch[rn] = {k: np.array(v, dtype=float) for k, v in ch_map.items()}

    def _eval_inst(inst_key: tuple[str, int | None], inst_atoms: list[AtomRecord]) -> dict[str, Any]:
        lcoords = np.array([[a.x, a.y, a.z] for a in inst_atoms], dtype=float)
        res_out: dict[str, Any] = {}
        for rn in highlight_residues:
            ch_map = by_rn_ch[rn]
            if not ch_map:
                res_out[str(rn)] = {"present_in_construct": False, "closest_residue": None, "min_heavy_dist_A": None}
                continue
            best_d = 9999.0
            best_lbl: str | None = None
            best_src = "ASU"
            best_is_trans = False
            for (ch, comp), c_arr in ch_map.items():
                d_asu = float(np.min(np.linalg.norm(lcoords[:, None, :] - c_arr[None, :, :], axis=-1)))
                if d_asu < best_d:
                    best_d = d_asu
                    best_lbl = f"{ch}:{comp}{rn}"
                    best_src = "ASU"
                    best_is_trans = bool(ch != inst_key[0])
                if xray_sym is not None:
                    m_f2c = xray_sym["m_f2c"]
                    m_c2f = xray_sym["m_c2f"]
                    sg_name = xray_sym["space_group"]
                    c_frac = (m_c2f @ c_arr.T).T
                    for op_i, fn in enumerate(xray_sym["sg_ops"]):
                        fx, fy, fz = fn(c_frac[:, 0], c_frac[:, 1], c_frac[:, 2])
                        bf = np.stack([fx, fy, fz], axis=1)
                        for dx in (-1, 0, 1):
                            for dy in (-1, 0, 1):
                                for dz in (-1, 0, 1):
                                    if op_i == 0 and dx == 0 and dy == 0 and dz == 0:
                                        continue
                                    sc = (m_f2c @ (bf + np.array([dx, dy, dz], dtype=float)).T).T
                                    d_sym = float(np.min(np.linalg.norm(lcoords[:, None, :] - sc[None, :, :], axis=-1)))
                                    if d_sym < best_d:
                                        best_d = d_sym
                                        best_lbl = f"{ch}:{comp}{rn}"
                                        best_src = f"CRYSTAL_SYMM_MATE[{sg_name}:op{op_i}+({dx},{dy},{dz})]"
                                        best_is_trans = True
            res_out[str(rn)] = {
                "present_in_construct": True,
                "closest_residue": best_lbl,
                "min_heavy_dist_A": round(best_d, 3),
                "is_trans_chain": best_is_trans,
                "contact_source": best_src,
            }
        return res_out

    inst_evals = {k: _eval_inst(k, v) for k, v in sorted(by_inst.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0))}
    t_keys = tuple(str(r) for r in triad_residues)
    first_ev = next(iter(inst_evals.values()))
    has_triad = bool(t_keys) and all(tk in first_ev and first_ev[tk].get("present_in_construct") for tk in t_keys)
    if has_triad:
        best_key = min(
            inst_evals.keys(),
            key=lambda k: (
                max(inst_evals[k][tk]["min_heavy_dist_A"] for tk in t_keys),
                sum(inst_evals[k][tk]["min_heavy_dist_A"] for tk in t_keys) / float(len(t_keys)),
                -len(by_inst[k]),
            ),
        )
        n_interior: int | None = sum(
            1 for ev in inst_evals.values()
            if all(ev[tk]["min_heavy_dist_A"] < 4.5 for tk in t_keys)
        )
    else:
        best_key = max(by_inst.keys(), key=lambda k: len(by_inst[k]))
        n_interior = None

    out: dict[str, Any] = {
        "ligand_instance": f"{best_key[0]}:{lig_key}{best_key[1]}",
        "n_ligand_instances_evaluated": len(inst_evals),
    }
    if n_interior is not None:
        out["n_interior_triad_sites_lt_4_5A"] = n_interior
    out.update(inst_evals[best_key])
    return out
