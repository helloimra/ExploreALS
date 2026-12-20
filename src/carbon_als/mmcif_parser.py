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

    def resolved_residue_spans(
        self,
        chain_id: str,
        *,
        include_modified: bool = True,
    ) -> dict[str, Any]:
        """Return contiguous modeled residue spans and internal unmodeled gaps in _atom_site for a chain."""
        pool = self.polymer_atoms + (self.modified_polymer_atoms if include_modified else [])
        seq_ids = sorted({a.seq_id for a in pool if a.chain_id == chain_id and a.seq_id is not None})
        if not seq_ids:
            return {
                "chain_id": chain_id,
                "n_resolved": 0,
                "min_seq_id": None,
                "max_seq_id": None,
                "resolved_spans": [],
                "internal_gaps": [],
            }
        spans: list[tuple[int, int]] = []
        gaps: list[tuple[int, int, int]] = []
        run_lo = run_hi = seq_ids[0]
        for s in seq_ids[1:]:
            if s == run_hi + 1:
                run_hi = s
            else:
                spans.append((run_lo, run_hi))
                gaps.append((run_hi + 1, s - 1, s - run_hi - 1))
                run_lo = run_hi = s
        spans.append((run_lo, run_hi))
        return {
            "chain_id": chain_id,
            "n_resolved": len(seq_ids),
            "min_seq_id": seq_ids[0],
            "max_seq_id": seq_ids[-1],
            "resolved_spans": spans,
            "internal_gaps": gaps,
        }

    def check_domain_resolved_coverage(
        self,
        chain_id: str,
        domain_start: int,
        domain_end: int,
        *,
        min_resolved_frac: float = 0.5,
        include_modified: bool = True,
        strict: bool = False,
    ) -> dict[str, Any]:
        """Audit actual _atom_site residue coverage over [domain_start, domain_end] to block unmodeled-density attributions."""
        lo, hi = int(domain_start), int(domain_end)
        if hi < lo:
            raise ValueError(f"INVALID_DOMAIN_SPAN: domain_end ({hi}) < domain_start ({lo})")
        pool = self.polymer_atoms + (self.modified_polymer_atoms if include_modified else [])
        resolved_set = {a.seq_id for a in pool if a.chain_id == chain_id and a.seq_id is not None and lo <= a.seq_id <= hi}
        expected_len = hi - lo + 1
        n_res = len(resolved_set)
        n_miss = expected_len - n_res
        frac = round(n_res / float(expected_len), 4) if expected_len else 0.0

        def _collapse(nums: list[int]) -> list[tuple[int, int]]:
            if not nums:
                return []
            out: list[tuple[int, int]] = []
            a = b = nums[0]
            for x in nums[1:]:
                if x == b + 1:
                    b = x
                else:
                    out.append((a, b))
                    a = b = x
            out.append((a, b))
            return out

        res_sorted = sorted(resolved_set)
        miss_sorted = [pos for pos in range(lo, hi + 1) if pos not in resolved_set]
        is_gap = frac < float(min_resolved_frac)
        if strict and is_gap:
            raise ValueError(
                f"MMCIF_UNMODELED_DOMAIN_GAP[{chain_id}:{lo}-{hi}]: only {n_res}/{expected_len} ({frac:.1%}) "
                f"residues modeled (< {min_resolved_frac:.1%} threshold); missing={_collapse(miss_sorted)}"
            )
        return {
            "chain_id": chain_id,
            "domain_start": lo,
            "domain_end": hi,
            "expected_len": expected_len,
            "resolved_in_domain": n_res,
            "missing_in_domain": n_miss,
            "resolved_frac": frac,
            "min_resolved_frac": float(min_resolved_frac),
            "is_unmodeled_gap": is_gap,
            "resolved_spans_in_domain": _collapse(res_sorted),
            "missing_spans_in_domain": _collapse(miss_sorted),
        }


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
    """Score 3D cavity volume occupancy (~0.92 A3/Da small-molecule vdW) + rotation-invariant PCA pocket clearance + off-target selectivity."""
    coords = np.asarray(pocket_coords, dtype=np.float64)
    if coords.ndim != 2 or coords.shape[1] != 3 or len(coords) < 3 or not np.all(np.isfinite(coords)):
        raise ValueError(f"INVALID_POCKET_COORDS: expected finite (N>=3, 3) array, got shape={coords.shape}")
    if not np.isfinite(mol_mw_da) or float(mol_mw_da) <= 0.0:
        raise ValueError(f"INVALID_MOL_MW_DA: expected positive molecular weight, got {mol_mw_da!r}")
    if not np.isfinite(target_cavity_a3) or float(target_cavity_a3) <= 0.0:
        raise ValueError(f"INVALID_TARGET_CAVITY_A3: expected positive cavity volume (A^3), got {target_cavity_a3!r}")
    centered = coords - coords.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    span = np.ptp(centered @ vt.T, axis=0)
    eff_radius_a = float(np.min(span) * 0.5)
    est_mol_vol_a3 = float(mol_mw_da) * 0.92
    fill_ratio = est_mol_vol_a3 / max(float(target_cavity_a3), 1.0)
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


# Exact International Tables for Crystallography (ITA) standard-origin chiral space-group affine operators (M @ f + t)
# Verified for group closure, chiral det=+1, and zero CA-CA clashes across real staged X-ray PDBs.
CHIRAL_SPACE_GROUP_AFFINE_OPS: dict[str, list[tuple[tuple[tuple[int, int, int], ...], tuple[float, float, float]]]] = {
    "P 1": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
    ],
    "P 1 21 1": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.5, 0.0)),
    ],
    "C 1 2 1": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.5, 0.0)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.0)),
    ],
    "P 21 21 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.0)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.0)),
    ],
    "P 21 21 21": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.5, 0.0, 0.5)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.5, 0.5)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.0)),
    ],
    "C 2 2 21": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.5)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.5, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.5, 0.5, 0.5)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.5)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.0)),
    ],
    "I 2 2 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.5, 0.5, 0.5)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.5, 0.5, 0.5)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.5)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.5)),
    ],
    "P 41": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((0, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.25)),
        (((0, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.75)),
    ],
    "P 43": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((0, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.75)),
        (((0, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.25)),
    ],
    "P 41 21 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((0, -1, 0), (1, 0, 0), (0, 0, 1)), (0.5, 0.5, 0.25)),
        (((0, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.5, 0.5, 0.75)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.25)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.75)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((0, -1, 0), (-1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.5)),
    ],
    "P 43 21 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((0, -1, 0), (1, 0, 0), (0, 0, 1)), (0.5, 0.5, 0.75)),
        (((0, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.5, 0.5, 0.25)),
        (((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (0.5, 0.5, 0.75)),
        (((1, 0, 0), (0, -1, 0), (0, 0, -1)), (0.5, 0.5, 0.25)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((0, -1, 0), (-1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.5)),
    ],
    "P 31 2 1": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 0, 0), (-1, 1, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 3.0)),
    ],
    "P 32 2 1": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 0, 0), (-1, 1, 0), (0, 0, -1)), (0.0, 0.0, 2.0 / 3.0)),
    ],
    "H 3 2": [
        (m, ((t[0] + c[0]) % 1.0, (t[1] + c[1]) % 1.0, (t[2] + c[2]) % 1.0))
        for c in ((0.0, 0.0, 0.0), (2.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0), (1.0 / 3.0, 2.0 / 3.0, 2.0 / 3.0))
        for m, t in (
            (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
            (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
            (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
            (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
            (((1, -1, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
            (((-1, 0, 0), (-1, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        )
    ],
    "P 61": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 6.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 5.0 / 6.0)),
    ],
    "P 65": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 5.0 / 6.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 6.0)),
    ],
    "P 62": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
    ],
    "P 64": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
    ],
    "P 63": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
    ],
    "P 61 2 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 6.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 5.0 / 6.0)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 3.0)),
        (((-1, 1, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.5)),
        (((-1, 0, 0), (-1, 1, 0), (0, 0, -1)), (0.0, 0.0, 2.0 / 3.0)),
        (((0, -1, 0), (-1, 0, 0), (0, 0, -1)), (0.0, 0.0, 5.0 / 6.0)),
        (((1, -1, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (1, -1, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 6.0)),
    ],
    "P 65 2 2": [
        (((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)),
        (((1, -1, 0), (1, 0, 0), (0, 0, 1)), (0.0, 0.0, 5.0 / 6.0)),
        (((0, -1, 0), (1, -1, 0), (0, 0, 1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), (0.0, 0.0, 0.5)),
        (((-1, 1, 0), (-1, 0, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, 1, 0), (-1, 1, 0), (0, 0, 1)), (0.0, 0.0, 1.0 / 6.0)),
        (((0, 1, 0), (1, 0, 0), (0, 0, -1)), (0.0, 0.0, 2.0 / 3.0)),
        (((-1, 1, 0), (0, 1, 0), (0, 0, -1)), (0.0, 0.0, 0.5)),
        (((-1, 0, 0), (-1, 1, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 3.0)),
        (((0, -1, 0), (-1, 0, 0), (0, 0, -1)), (0.0, 0.0, 1.0 / 6.0)),
        (((1, -1, 0), (0, -1, 0), (0, 0, -1)), (0.0, 0.0, 0.0)),
        (((1, 0, 0), (1, -1, 0), (0, 0, -1)), (0.0, 0.0, 5.0 / 6.0)),
    ],
}


def _make_affine_op(mat: tuple[tuple[int, int, int], ...], tr: tuple[float, float, float]):
    r0, r1, r2 = mat
    t0, t1, t2 = tr
    return lambda x, y, z: (
        r0[0] * x + r0[1] * y + r0[2] * z + t0,
        r1[0] * x + r1[1] * y + r1[2] * z + t1,
        r2[0] * x + r2[1] * y + r2[2] * z + t2,
    )


def parse_xray_unit_cell_and_symmetry(
    cif_path: Path,
    *,
    strict_space_group: bool = False,
) -> dict[str, Any] | None:
    """Parse X-ray crystallographic unit cell orthogonalization matrices & ITA space-group ops from an mmCIF.

    Returns ``None`` for cryo-EM structures (dummy 1x1x1 cells <= 5.0 A) or missing cell records so
    crystal lattice translations are NEVER applied to cryo-EM maps. Supports 21 standard chiral protein
    space groups, emits ``space_group_supported`` explicitly, and raises ``UNSUPPORTED_SPACE_GROUP``
    when ``strict_space_group=True`` on an unrecognized space group.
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
    sg_name = " ".join(cell.get("_symmetry.space_group_name_H-M", "P 1").split())
    if sg_name in CHIRAL_SPACE_GROUP_AFFINE_OPS:
        sg_ops = [_make_affine_op(m, t) for m, t in CHIRAL_SPACE_GROUP_AFFINE_OPS[sg_name]]
        sg_supported = True
    else:
        if strict_space_group:
            raise ValueError(f"UNSUPPORTED_SPACE_GROUP: {sg_name!r} in {cif_path.name}")
        sg_ops = [lambda x, y, z: (x, y, z)]
        sg_supported = False
    return {
        "m_f2c": m_f2c,
        "m_c2f": m_c2f,
        "sg_ops": sg_ops,
        "space_group": sg_name,
        "space_group_supported": sg_supported,
    }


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
                    lig_cent_f = (m_c2f @ lcoords.mean(axis=0))
                    c_frac = (m_c2f @ c_arr.T).T
                    for op_i, fn in enumerate(xray_sym["sg_ops"]):
                        fx, fy, fz = fn(c_frac[:, 0], c_frac[:, 1], c_frac[:, 2])
                        bf = np.stack([fx, fy, fz], axis=1)
                        base_shift = np.round(lig_cent_f - bf.mean(axis=0)).astype(int)
                        for dx in (-1, 0, 1):
                            for dy in (-1, 0, 1):
                                for dz in (-1, 0, 1):
                                    sx, sy, sz = int(base_shift[0]) + dx, int(base_shift[1]) + dy, int(base_shift[2]) + dz
                                    if op_i == 0 and sx == 0 and sy == 0 and sz == 0:
                                        continue
                                    sc = (m_f2c @ (bf + np.array([sx, sy, sz], dtype=float)).T).T
                                    d_sym = float(np.min(np.linalg.norm(lcoords[:, None, :] - sc[None, :, :], axis=-1)))
                                    if d_sym < best_d:
                                        best_d = d_sym
                                        best_lbl = f"{ch}:{comp}{rn}"
                                        best_src = f"CRYSTAL_SYMM_MATE[{sg_name}:op{op_i}+({sx},{sy},{sz})]"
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


MAINCHAIN_HEAVY_ATOMS = frozenset({"N", "O", "OXT", "CA", "C"})
AA3_TO_1 = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
    "MSE": "M", "SEP": "S", "TPO": "T", "PTR": "Y", "CSO": "C",
}


def parse_mmcif_exptl_method(cif_path: Path) -> dict[str, Any]:
    """Parse experimental structure determination method(s) from `_exptl.method` (key-value or `loop_`).

    Eliminates manual prose guesses (e.g. mislabeling an X-ray comparator such as 7ALV as cryo-EM).
    """
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    methods: list[str] = []
    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if "_exptl.method" in cols:
                m_idx = cols.index("_exptl.method")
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
                    val = toks[off + m_idx].strip()
                    if val and val not in ("?", ".") and val not in methods:
                        methods.append(val)
                i = k
                continue
        elif s.startswith("_exptl.method"):
            toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(s)]
            if len(toks) >= 2 and toks[0] == "_exptl.method":
                val = toks[1].strip()
                if val and val not in ("?", ".") and val not in methods:
                    methods.append(val)
            elif i + 1 < n and lines[i + 1].startswith(";"):
                buf = [lines[i + 1][1:]]
                m = i + 2
                while m < n and not lines[m].startswith(";"):
                    buf.append(lines[m])
                    m += 1
                val = " ".join(x.strip() for x in buf if x.strip())
                if val and val not in ("?", ".") and val not in methods:
                    methods.append(val)
                i = m + 1
                continue
        i += 1
    primary = methods[0] if methods else None
    upper_all = " ".join(methods).upper()
    return {
        "primary_method": primary,
        "methods": methods,
        "is_xray": "X-RAY" in upper_all,
        "is_cryo_em": ("ELECTRON MICROSCOPY" in upper_all) or ("CRYO" in upper_all),
    }


def parse_mmcif_struct_conn(
    cif_path: Path,
    *,
    conn_type_ids: set[str] | tuple[str, ...] | None = None,
) -> list[dict[str, Any]]:
    """Quote-safe, multiline-safe parser for mmCIF `_struct_conn` covalent/metal/disulfide records."""
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    wanted = {c.lower() for c in conn_type_ids} if conn_type_ids is not None else None
    out: list[dict[str, Any]] = []
    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if cols and all(c.startswith("_struct_conn.") for c in cols):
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
                cnames = [c.split(".", 1)[1] for c in cols]
                width = len(cnames)
                for off in range(0, len(toks) - (len(toks) % width), width):
                    rec = dict(zip(cnames, toks[off : off + width]))
                    ctype = rec.get("conn_type_id", "").strip()
                    if wanted is not None and ctype.lower() not in wanted:
                        continue
                    dist_raw = rec.get("pdbx_dist_value", "")
                    try:
                        dist_f: float | None = round(float(dist_raw), 4)
                    except ValueError:
                        dist_f = None
                    out.append({
                        "id": rec.get("id", ""),
                        "conn_type_id": ctype,
                        "ptnr1_chain": rec.get("ptnr1_auth_asym_id", rec.get("ptnr1_label_asym_id", "")),
                        "ptnr1_comp": rec.get("ptnr1_auth_comp_id", rec.get("ptnr1_label_comp_id", "")),
                        "ptnr1_seq": rec.get("ptnr1_auth_seq_id", rec.get("ptnr1_label_seq_id", "")),
                        "ptnr1_atom": rec.get("ptnr1_label_atom_id", ""),
                        "ptnr2_chain": rec.get("ptnr2_auth_asym_id", rec.get("ptnr2_label_asym_id", "")),
                        "ptnr2_comp": rec.get("ptnr2_auth_comp_id", rec.get("ptnr2_label_comp_id", "")),
                        "ptnr2_seq": rec.get("ptnr2_auth_seq_id", rec.get("ptnr2_label_seq_id", "")),
                        "ptnr2_atom": rec.get("ptnr2_label_atom_id", ""),
                        "dist_A": dist_f,
                    })
                i = k
                continue
        i += 1
    return out


def parse_mmcif_pdb_caveats(cif_path: Path) -> dict[str, Any]:
    """Parse depositor quality warnings from `_database_PDB_caveat.text` (key-value, multiline `;...;`, or `loop_`).

    Prevents silently reporting exact atomic distances on structures carrying an explicit PDB caveat
    (e.g., PDB 32SR: 'DENSITY FOR SOME SIDECHAINS; OF LIGAND NOT OVERALL RESOLVED;').
    """
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    caveats: list[str] = []
    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if "_database_PDB_caveat.text" in cols:
                t_idx = cols.index("_database_PDB_caveat.text")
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
                    val = " ".join(toks[off + t_idx].split())
                    if val and val not in ("?", ".") and val not in caveats:
                        caveats.append(val)
                i = k
                continue
        elif s.startswith("_database_PDB_caveat.text"):
            toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(s)]
            if len(toks) >= 2 and toks[0] == "_database_PDB_caveat.text":
                val = " ".join(toks[1].split())
                if val and val not in ("?", ".") and val not in caveats:
                    caveats.append(val)
            elif i + 1 < n and lines[i + 1].startswith(";"):
                buf = [lines[i + 1][1:]]
                m = i + 2
                while m < n and not lines[m].startswith(";"):
                    buf.append(lines[m])
                    m += 1
                val = " ".join(x.strip() for x in buf if x.strip())
                if val and val not in ("?", ".") and val not in caveats:
                    caveats.append(val)
                i = m + 1
                continue
        i += 1
    return {
        "has_caveat": bool(caveats),
        "n_caveats": len(caveats),
        "caveats": caveats,
        "caveat_text": " | ".join(caveats) if caveats else None,
    }


DEFAULT_COFACTOR_IONS = frozenset({"MG", "MN", "ZN", "CA", "FE", "FE2", "CU", "CO", "NI", "K", "NA"})


def parse_mmcif_cofactor_ions(
    cif_path: Path,
    *,
    target_ions: set[str] | tuple[str, ...] | frozenset[str] | None = None,
) -> dict[str, Any]:
    """Parse actual modeled metal/cofactor ions from `_atom_site` (model 1) directly from coordinates.

    Prevents echoing literature prose about coordinated divalent ions (e.g., claiming Mg2+ is modeled
    in NLRP3 7ALV when only 8WSM actually contains MG atoms in `_atom_site`).
    """
    wanted = {x.upper() for x in target_ions} if target_ions is not None else set(DEFAULT_COFACTOR_IONS)
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    records: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    i = 0
    while i < n:
        if lines[i].strip() == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if cols and cols[0].startswith("_atom_site."):
                cidx = {c.split(".", 1)[1]: idx for idx, c in enumerate(cols)}
                g_i = cidx["group_PDB"]
                comp_i = cidx.get("label_comp_id", cidx.get("auth_comp_id", 0))
                asym_i = cidx.get("auth_asym_id", cidx.get("label_asym_id", 0))
                aseq_i = cidx.get("auth_seq_id", cidx.get("label_seq_id"))
                alt_i = cidx.get("label_alt_id")
                occ_i = cidx.get("occupancy")
                model_i = cidx.get("pdbx_PDB_model_num")
                x_i, y_i, z_i = cidx["Cartn_x"], cidx["Cartn_y"], cidx["Cartn_z"]
                while j < n:
                    raw = lines[j].strip()
                    if not raw or raw.startswith("#") or raw == "loop_" or raw.startswith("_") or raw.startswith("data_"):
                        break
                    toks = [_unquote(t) for t in CIF_TOKEN_RE.findall(raw)]
                    j += 1
                    if len(toks) < len(cols):
                        continue
                    if toks[g_i] != "HETATM":
                        continue
                    if model_i is not None and toks[model_i] not in {"1", ".", "?"}:
                        continue
                    if alt_i is not None and toks[alt_i] not in {".", "?", "A"}:
                        continue
                    comp = toks[comp_i].upper()
                    if comp not in wanted:
                        continue
                    seq_val: int | None = None
                    if aseq_i is not None and toks[aseq_i] not in {".", "?"}:
                        try:
                            seq_val = int(toks[aseq_i])
                        except ValueError:
                            seq_val = None
                    occ_val = 1.0
                    if occ_i is not None and toks[occ_i] not in {".", "?"}:
                        try:
                            occ_val = float(toks[occ_i])
                        except ValueError:
                            occ_val = 1.0
                    counts[comp] = counts.get(comp, 0) + 1
                    records.append({
                        "comp_id": comp,
                        "chain_id": toks[asym_i],
                        "seq_id": seq_val,
                        "occupancy": occ_val,
                        "coord": [round(float(toks[x_i]), 3), round(float(toks[y_i]), 3), round(float(toks[z_i]), 3)],
                    })
                i = j
                continue
        i += 1
    ions_present = sorted(counts.keys())
    return {
        "ions_present": ions_present,
        "counts_by_ion": dict(sorted(counts.items())),
        "has_mg2": "MG" in counts,
        "has_mn2": "MN" in counts,
        "has_zn2": "ZN" in counts,
        "records": records,
    }


def parse_mmcif_waters(cif_path: Path) -> list[AtomRecord]:
    """Extract crystallographic heavy water oxygen records (`HOH`/`WAT`/`DOD`, model 1) from `_atom_site`."""
    lines = cif_path.read_text(encoding="utf-8", errors="replace").splitlines()
    n = len(lines)
    waters: list[AtomRecord] = []
    i = 0
    while i < n:
        if lines[i].strip() == "loop_":
            cols: list[str] = []
            j = i + 1
            while j < n and lines[j].strip().startswith("_"):
                cols.append(lines[j].strip())
                j += 1
            if cols and cols[0].startswith("_atom_site."):
                cidx = {c.split(".", 1)[1]: idx for idx, c in enumerate(cols)}
                g_i = cidx["group_PDB"]
                atom_i = cidx.get("label_atom_id", cidx.get("auth_atom_id", 0))
                comp_i = cidx.get("label_comp_id", cidx.get("auth_comp_id", 0))
                asym_i = cidx.get("auth_asym_id", cidx.get("label_asym_id", 0))
                aseq_i = cidx.get("auth_seq_id", cidx.get("label_seq_id"))
                alt_i = cidx.get("label_alt_id")
                occ_i = cidx.get("occupancy")
                model_i = cidx.get("pdbx_PDB_model_num")
                elem_i = cidx.get("type_symbol")
                x_i, y_i, z_i = cidx["Cartn_x"], cidx["Cartn_y"], cidx["Cartn_z"]
                b_i = cidx.get("B_iso_or_equiv")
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
                    comp = toks[comp_i].upper()
                    if comp not in {"HOH", "WAT", "DOD"}:
                        continue
                    if alt_i is not None and toks[alt_i] not in {".", "?", "A"}:
                        continue
                    elem = toks[elem_i].strip().upper() if (elem_i is not None and toks[elem_i] not in {".", "?"}) else "O"
                    if elem in {"H", "D"}:
                        continue
                    seq_val: int | None = None
                    if aseq_i is not None and toks[aseq_i] not in {".", "?"}:
                        try:
                            seq_val = int(toks[aseq_i])
                        except ValueError:
                            seq_val = None
                    waters.append(AtomRecord(
                        group_pdb=toks[g_i],
                        atom_name=toks[atom_i],
                        comp_id=comp,
                        chain_id=toks[asym_i],
                        seq_id=seq_val,
                        x=float(toks[x_i]),
                        y=float(toks[y_i]),
                        z=float(toks[z_i]),
                        b_iso_or_plddt=float(toks[b_i]) if (b_i is not None and toks[b_i] not in {".", "?"}) else 0.0,
                        element=elem,
                        occupancy=float(toks[occ_i]) if (occ_i is not None and toks[occ_i] not in {".", "?"}) else 1.0,
                    ))
                i = j
                continue
        i += 1
    return waters


def analyze_ligand_polar_and_water_contacts(
    struct: ParsedMMCIF,
    lig_atoms: list[AtomRecord],
    *,
    waters: list[AtomRecord] | None = None,
    contact_cutoff_a: float = 4.0,
    polar_cutoff_a: float = 3.5,
    borderline_cutoff_a: float = 3.6,
    water_cutoff_a: float = 3.5,
    include_modified: bool = True,
    ligand_has_oh: bool = True,
) -> dict[str, Any]:
    """All-pair heavy-atom ligand contact chemistry analyzer (eliminates argmin polar-contact blind spots).

    Separates:
      1. Classical N/O/S polar H-bonds (<= polar_cutoff_a), split into MAINCHAIN vs SIDECHAIN,
         tracking BOTH distinct residue count (`n_polar_nos_residues`) AND polar atom-pair count
         (`n_polar_nos_atom_pairs`) plus per-residue exact polar minimum distance (never carbon distance).
      2. Acceptor-acceptor backbone-carbonyl O ... ligand O proximity (`acceptor_acceptor_oo_proximity`)
         when `ligand_has_oh=False` (non-OH ligands such as 23QZ A1E5W whose oxygens are pure acceptors,
         preventing mislabeling backbone carbonyl O ... ligand carbonyl O as a classical H-bond).
      3. Dipolar C-F (ligand F <-> protein N/O/S or ligand N/O/S <-> protein F) contacts with exact
         `dipolar_cf_min_dist_A` (never closest overall carbon atom distance).
      4. Borderline N/O/S polar contacts in (polar_cutoff_a, borderline_cutoff_a] (exposing 3.50 A cutoff cliffs).
      5. Crystallographic bridging HOH/WAT waters within `water_cutoff_a` of both ligand and protein polar atoms.
    """
    if not lig_atoms:
        return {
            "n_contact_residues": 0,
            "n_polar_nos_residues": 0,
            "n_polar_nos_atom_pairs": 0,
            "n_polar_mainchain_only": 0,
            "n_polar_sidechain": 0,
            "n_acceptor_acceptor_oo_proximity": 0,
            "polar_nos_residues": [],
            "acceptor_acceptor_oo_proximity": [],
            "dipolar_cf_contacts": [],
            "borderline_polar_nos": [],
            "bridging_waters": [],
            "contacts": [],
        }

    lig_xyz = np.array([a.coord for a in lig_atoms], dtype=np.float64)
    lig_elems = [(a.element.upper() or a.atom_name[:1].upper()) for a in lig_atoms]
    rgroups = struct.residue_groups(include_modified=include_modified)

    contacts: list[dict[str, Any]] = []
    polar_nos_residues: list[dict[str, Any]] = []
    acceptor_acceptor_oo: list[dict[str, Any]] = []
    dipolar_cf_contacts: list[dict[str, Any]] = []
    borderline_polar_nos: list[dict[str, Any]] = []
    total_polar_pairs = 0
    n_mc_only = 0
    n_sc = 0

    for (ch, seq, rcomp), ratoms in sorted(rgroups.items()):
        rxyz = np.array([a.coord for a in ratoms], dtype=np.float64)
        dmat = np.linalg.norm(lig_xyz[:, None, :] - rxyz[None, :, :], axis=2)
        dmin = float(dmat.min())
        if dmin > max(contact_cutoff_a, borderline_cutoff_a):
            continue

        rel_elems = [(a.element.upper() or a.atom_name[:1].upper()) for a in ratoms]
        nos_pairs: list[tuple[float, str, str, bool]] = []
        oo_pairs: list[tuple[float, str, str]] = []
        cf_pairs: list[tuple[float, str, str]] = []
        border_pairs: list[tuple[float, str, str]] = []

        for li, le in enumerate(lig_elems):
            for ri, re_el in enumerate(rel_elems):
                d_ij = float(dmat[li, ri])
                if le in ("N", "O", "S") and re_el in ("N", "O", "S"):
                    if d_ij <= polar_cutoff_a:
                        aname = ratoms[ri].atom_name
                        if (not ligand_has_oh) and le == "O" and re_el == "O" and aname in ("O", "OXT"):
                            oo_pairs.append((d_ij, lig_atoms[li].atom_name, aname))
                        else:
                            is_mc = aname in MAINCHAIN_HEAVY_ATOMS
                            nos_pairs.append((d_ij, lig_atoms[li].atom_name, aname, is_mc))
                    elif d_ij <= borderline_cutoff_a:
                        border_pairs.append((d_ij, lig_atoms[li].atom_name, ratoms[ri].atom_name))
                elif (le == "F" and re_el in ("N", "O", "S")) or (re_el == "F" and le in ("N", "O", "S")):
                    if d_ij <= polar_cutoff_a:
                        cf_pairs.append((d_ij, lig_atoms[li].atom_name, ratoms[ri].atom_name))

        if dmin <= contact_cutoff_a:
            contacts.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "min_heavy_dist_A": round(dmin, 3),
                "n_polar_nos_pairs": len(nos_pairs),
            })

        if oo_pairs:
            oo_pairs.sort(key=lambda t: t[0])
            acceptor_acceptor_oo.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "oo_min_dist_A": round(oo_pairs[0][0], 3),
                "n_oo_pairs": len(oo_pairs),
                "interaction_class": "ACCEPTOR_ACCEPTOR_OO_PROXIMITY_NOT_HBOND",
                "closest_pair": f"{ch}:{rcomp}{seq}.{oo_pairs[0][2]}-{lig_atoms[0].comp_id}.{oo_pairs[0][1]}",
            })

        if nos_pairs:
            nos_pairs.sort(key=lambda t: t[0])
            total_polar_pairs += len(nos_pairs)
            has_sc = any(not t[3] for t in nos_pairs)
            if has_sc:
                n_sc += 1
            else:
                n_mc_only += 1
            polar_nos_residues.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "polar_min_dist_A": round(nos_pairs[0][0], 3),
                "min_heavy_dist_A": round(dmin, 3),
                "n_polar_nos_pairs": len(nos_pairs),
                "hbond_scope": "SIDECHAIN" if has_sc else "MAINCHAIN",
                "closest_pair": f"{ch}:{rcomp}{seq}.{nos_pairs[0][2]}-{lig_atoms[0].comp_id}.{nos_pairs[0][1]}",
            })
        elif border_pairs and not oo_pairs:
            border_pairs.sort(key=lambda t: t[0])
            borderline_polar_nos.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "polar_min_dist_A": round(border_pairs[0][0], 3),
                "protein_atom": f"{ch}:{rcomp}{seq}.{border_pairs[0][2]}",
                "ligand_atom": border_pairs[0][1],
            })

        if cf_pairs:
            cf_pairs.sort(key=lambda t: t[0])
            dipolar_cf_contacts.append({
                "chain": ch,
                "seq_id": seq,
                "resname": rcomp,
                "dipolar_cf_min_dist_A": round(cf_pairs[0][0], 3),
                "min_heavy_dist_A": round(dmin, 3),
                "closest_pair": f"{ch}:{rcomp}{seq}.{cf_pairs[0][2]}-{lig_atoms[0].comp_id}.{cf_pairs[0][1]}",
            })

    bridging_waters: list[dict[str, Any]] = []
    if waters:
        lig_polar_idx = [i for i, el in enumerate(lig_elems) if el in ("N", "O", "S")]
        poly_polar = [
            a for a in (struct.polymer_atoms + (struct.modified_polymer_atoms if include_modified else []))
            if (a.element.upper() or a.atom_name[:1].upper()) in ("N", "O", "S")
        ]
        if lig_polar_idx and poly_polar:
            lp_xyz = lig_xyz[lig_polar_idx]
            pp_xyz = np.array([a.coord for a in poly_polar], dtype=np.float64)
            for w in waters:
                wxyz = w.coord
                ld = np.linalg.norm(lp_xyz - wxyz[None, :], axis=1)
                if float(ld.min()) > water_cutoff_a:
                    continue
                pd_arr = np.linalg.norm(pp_xyz - wxyz[None, :], axis=1)
                p_hits = np.where(pd_arr <= water_cutoff_a)[0]
                if len(p_hits) == 0:
                    continue
                li_best = lig_polar_idx[int(np.argmin(ld))]
                p_list = sorted(
                    (float(pd_arr[pi]), poly_polar[pi]) for pi in p_hits
                )
                bridging_waters.append({
                    "water": f"{w.chain_id}:{w.comp_id}{w.seq_id}",
                    "ligand_atom": lig_atoms[li_best].atom_name,
                    "water_to_ligand_A": round(float(ld.min()), 3),
                    "protein_contacts": [
                        f"{pa.chain_id}:{pa.comp_id}{pa.seq_id}.{pa.atom_name}({round(d_p, 3)}A)"
                        for d_p, pa in p_list[:4]
                    ],
                })

    contacts.sort(key=lambda r: r["min_heavy_dist_A"])
    polar_nos_residues.sort(key=lambda r: r["polar_min_dist_A"])
    acceptor_acceptor_oo.sort(key=lambda r: r["oo_min_dist_A"])
    dipolar_cf_contacts.sort(key=lambda r: r["dipolar_cf_min_dist_A"])
    borderline_polar_nos.sort(key=lambda r: r["polar_min_dist_A"])
    return {
        "n_contact_residues": len(contacts),
        "n_polar_nos_residues": len(polar_nos_residues),
        "n_polar_nos_atom_pairs": total_polar_pairs,
        "n_polar_mainchain_only": n_mc_only,
        "n_polar_sidechain": n_sc,
        "n_acceptor_acceptor_oo_proximity": len(acceptor_acceptor_oo),
        "polar_nos_residues": polar_nos_residues,
        "acceptor_acceptor_oo_proximity": acceptor_acceptor_oo,
        "dipolar_cf_contacts": dipolar_cf_contacts,
        "borderline_polar_nos": borderline_polar_nos,
        "bridging_waters": bridging_waters,
        "contacts": contacts,
    }


def map_chain_auth_to_uniprot(
    struct: ParsedMMCIF,
    chain_id: str,
    uniprot_seq: str,
    *,
    include_modified: bool = True,
    min_segment_identity: float = 0.70,
) -> dict[str, Any]:
    """Segment-aware alignment mapping PDB `auth_seq_id` -> 1-based canonical UniProt residue position.

    Handles uniform depositor numbering offsets (e.g. -1 on KCNQ2 24VI/24VJ/24VK), mid-chain numbering
    jumps (e.g. +600 S6 jump on 24VJ chain D auth 902-927 = O43526 302-327), N/C-terminal cloning-scar
    or His-tag overhangs (`auth_seq_id <= 0` as on 3KYQ `Leu0` / 6RSU `Ala-1,Met0`, or `>u_len`), and
    surface crystallization point mutations (e.g. 6MJW K427E/K428E) while reporting exact coverage,
    out-of-bounds terminal overhangs, and mutation mismatches.
    """
    u_seq = uniprot_seq.strip().upper()
    u_len = len(u_seq)
    rgroups = struct.residue_groups(chain_id=chain_id, include_modified=include_modified)
    res_list: list[tuple[int, str]] = []
    seen_seq: set[int] = set()
    for (_, seq_id, comp), _atoms in sorted(rgroups.items(), key=lambda kv: kv[0][1]):
        if seq_id in seen_seq:
            continue
        aa1 = AA3_TO_1.get(comp.upper())
        if aa1 is not None:
            seen_seq.add(seq_id)
            res_list.append((seq_id, aa1))

    if not res_list or u_len == 0:
        return {
            "chain_id": chain_id,
            "n_chain_residues": len(res_list),
            "n_mapped": 0,
            "n_unmapped": len(res_list),
            "coverage_pct": 0.0,
            "offset_segments": [],
            "mutation_mismatches": [],
            "terminal_overhang_unmapped": [],
            "auth_to_uniprot": {},
            "uniprot_to_auth": {},
        }

    # Split into contiguous auth_seq_id segments (break on jumps > 15 so mid-chain depositor jumps isolate cleanly)
    segments: list[list[tuple[int, str]]] = [[res_list[0]]]
    for item in res_list[1:]:
        if item[0] - segments[-1][-1][0] > 15:
            segments.append([item])
        else:
            segments[-1].append(item)

    auth_to_uni: dict[int, int] = {}
    offset_segments: list[dict[str, Any]] = []
    terminal_overhang_unmapped: list[dict[str, Any]] = []
    dominant_delta: int | None = None
    best_seg_valid = -1

    for seg in segments:
        if len(seg) < 4:
            continue
        s0 = seg[0][0]
        min_valid = max(4, math.ceil(0.75 * len(seg)))
        best_rank: tuple[int, int, int] | None = None
        best_delta: int | None = None
        best_hits = 0
        best_valid = 0
        lo_u = 1 - (seg[len(seg) - min_valid][0] - s0)
        hi_u = u_len - (seg[min_valid - 1][0] - s0) + 1
        for u_start in range(lo_u, hi_u):
            delta = u_start - s0
            hits = 0
            valid = 0
            for a_id, aa1 in seg:
                upos = a_id + delta
                if 1 <= upos <= u_len:
                    valid += 1
                    if u_seq[upos - 1] == aa1:
                        hits += 1
            if valid >= min_valid and (hits / float(valid)) >= min_segment_identity:
                rank = (hits, -(valid - hits), -abs(delta))
                if best_rank is None or rank > best_rank:
                    best_rank = rank
                    best_delta = delta
                    best_hits = hits
                    best_valid = valid
        if best_delta is not None:
            mapped_seg: list[tuple[int, int]] = []
            for a_id, aa1 in seg:
                upos = a_id + best_delta
                if 1 <= upos <= u_len:
                    auth_to_uni[a_id] = upos
                    mapped_seg.append((a_id, upos))
                else:
                    terminal_overhang_unmapped.append({
                        "auth_seq_id": a_id,
                        "pdb_aa": aa1,
                        "projected_uniprot_pos": upos,
                        "side": "N_TERMINAL" if upos < 1 else "C_TERMINAL",
                    })
            if mapped_seg:
                offset_segments.append({
                    "auth_range": [mapped_seg[0][0], mapped_seg[-1][0]],
                    "uniprot_range": [mapped_seg[0][1], mapped_seg[-1][1]],
                    "offset_uniprot_minus_auth": best_delta,
                    "n_residues": len(mapped_seg),
                    "identity_pct": round(100.0 * best_hits / float(best_valid), 1),
                })
                if best_valid > best_seg_valid:
                    best_seg_valid = best_valid
                    dominant_delta = best_delta

    # Try dominant offset on any short (<4-residue) orphaned fragments, filtering terminal overhangs safely
    if dominant_delta is not None:
        for seg in segments:
            if len(seg) >= 4 or any(a_id in auth_to_uni for a_id, _ in seg):
                continue
            in_bounds = [
                (a_id, aa1) for a_id, aa1 in seg
                if 1 <= (a_id + dominant_delta) <= u_len
            ]
            if not in_bounds:
                for a_id, aa1 in seg:
                    upos = a_id + dominant_delta
                    terminal_overhang_unmapped.append({
                        "auth_seq_id": a_id,
                        "pdb_aa": aa1,
                        "projected_uniprot_pos": upos,
                        "side": "N_TERMINAL" if upos < 1 else "C_TERMINAL",
                    })
                continue
            hits = sum(1 for a_id, aa1 in in_bounds if u_seq[a_id + dominant_delta - 1] == aa1)
            if (hits / float(len(in_bounds))) >= 0.75:
                for a_id, aa1 in seg:
                    upos = a_id + dominant_delta
                    if 1 <= upos <= u_len:
                        auth_to_uni[a_id] = upos
                    else:
                        terminal_overhang_unmapped.append({
                            "auth_seq_id": a_id,
                            "pdb_aa": aa1,
                            "projected_uniprot_pos": upos,
                            "side": "N_TERMINAL" if upos < 1 else "C_TERMINAL",
                        })

    mismatches: list[dict[str, Any]] = []
    uniprot_to_auth: dict[int, int] = {}
    for a_id, aa1 in res_list:
        upos = auth_to_uni.get(a_id)
        if upos is not None and 1 <= upos <= u_len:
            if upos not in uniprot_to_auth:
                uniprot_to_auth[upos] = a_id
            u_aa = u_seq[upos - 1]
            if u_aa != aa1:
                mismatches.append({
                    "auth_seq_id": a_id,
                    "uniprot_pos": upos,
                    "pdb_aa": aa1,
                    "uniprot_aa": u_aa,
                    "label": f"{u_aa}{upos}{aa1}",
                })

    n_total = len(res_list)
    n_mapped = len(auth_to_uni)
    return {
        "chain_id": chain_id,
        "n_chain_residues": n_total,
        "n_mapped": n_mapped,
        "n_unmapped": n_total - n_mapped,
        "coverage_pct": round(100.0 * n_mapped / float(n_total), 2) if n_total else 0.0,
        "offset_segments": offset_segments,
        "mutation_mismatches": mismatches,
        "terminal_overhang_unmapped": terminal_overhang_unmapped,
        "auth_to_uniprot": auth_to_uni,
        "uniprot_to_auth": uniprot_to_auth,
    }


def classify_docking_mode(
    mmcif_path: Path | str,
    docked_ccd_id: str,
    *,
    ignore_solvent_ions: frozenset[str] | set[str] | None = None,
) -> dict[str, Any]:
    """Classify whether a docked ligand is a native co-crystal redock or cross-docked into a heterologous/apo structure.

    Prevents mislabeling a cross-docked reference inhibitor (e.g. G150/JUJ from PDB 6MJW) as the native
    co-crystal ligand of a target receptor structure (e.g. human cGAS PDB 9MDC co-crystallized with A1BJA).
    """
    docked_norm = str(docked_ccd_id or "").strip().upper()
    if not docked_norm:
        raise ValueError("docked_ccd_id must be a non-empty CCD identifier")
    ign = set(SOLVENT_AND_IONS) | {"MN", "FE", "CU"} if ignore_solvent_ions is None else {c.upper() for c in ignore_solvent_ions}
    parsed = load_mmcif_structure(Path(mmcif_path))
    all_hetatms = sorted({a.comp_id.upper() for a in parsed.ligand_atoms})
    native_ligands = sorted({cid for cid in all_hetatms if cid not in ign})
    is_native = docked_norm in native_ligands
    if is_native:
        mode = "REDOCKED_NATIVE_COCRYSTAL"
        prose_guard = f"re-docked native co-crystal ligand {docked_norm}"
    elif not native_ligands:
        mode = "APO_STRUCTURE_DOCKING"
        prose_guard = f"docked {docked_norm} into ligand-free (apo) structure"
    else:
        mode = "CROSS_DOCKED_NON_NATIVE"
        prose_guard = f"cross-docked {docked_norm} into structure co-crystallized with {native_ligands}"
    return {
        "mmcif_path": str(mmcif_path),
        "docked_ccd_id": docked_norm,
        "docking_mode": mode,
        "is_native_cocrystal": is_native,
        "native_cocrystal_ligands": native_ligands,
        "all_hetatm_comp_ids": all_hetatms,
        "prose_label_guard": prose_guard,
    }


def check_uniprot_isoform_length_parity(
    accession: str,
    observed_seq_len: int,
    canonical_seq_len: int,
    *,
    strict: bool = False,
) -> dict[str, Any]:
    """Flag canonical vs alternate-isoform sequence-length offsets (e.g. Q12791 +65 aa shift) before mapping domain coordinates."""
    obs = int(observed_seq_len)
    can = int(canonical_seq_len)
    if obs <= 0 or can <= 0:
        raise ValueError(f"INVALID_UNIPROT_LENGTHS[{accession}]: observed={obs}, canonical={can}")
    delta = obs - can
    matched = delta == 0
    if strict and not matched:
        raise ValueError(
            f"UNIPROT_ISOFORM_LENGTH_OFFSET[{accession}]: observed={obs} aa vs canonical={can} aa (delta={delta:+d} aa)"
        )
    return {
        "accession": str(accession),
        "observed_seq_len": obs,
        "canonical_seq_len": can,
        "length_delta_aa": delta,
        "canonical_length_matched": matched,
    }


def _parse_mmcif_entity_rows(mmcif_path: Path | str) -> list[dict[str, Any]]:
    """Parse _entity records (loop_ or key-value) directly from an mmCIF structure file.

    Enables dynamic verification of polymer entities (e.g., confirming zero LAMP-1/2 co-complex chains)
    and bound non-polymer ions (e.g., 8 K+ in PDB 7UNL, 5 K+ in PDB 7UNM) without hardcoded booleans.
    """
    import shlex

    lines = Path(mmcif_path).read_text(encoding="utf-8").splitlines()
    entities: list[dict[str, Any]] = []
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if s == "loop_" and i + 1 < n and lines[i + 1].strip().startswith("_entity."):
            cols: list[str] = []
            i += 1
            while i < n and lines[i].strip().startswith("_entity."):
                cols.append(lines[i].strip().split()[0])
                i += 1
            tok_buf: list[str] = []
            while i < n:
                raw_line = lines[i]
                row_s = raw_line.strip()
                if not row_s or row_s.startswith("#") or row_s.startswith("_") or row_s == "loop_":
                    break
                if raw_line.startswith(";"):
                    ml_parts = [raw_line[1:]]
                    i += 1
                    while i < n and not lines[i].startswith(";"):
                        ml_parts.append(lines[i])
                        i += 1
                    tok_buf.append("\n".join(ml_parts).strip())
                    i += 1
                else:
                    tok_buf.extend(_unquote(t) for t in CIF_TOKEN_RE.findall(row_s))
                    i += 1
                while len(tok_buf) >= len(cols):
                    rec = dict(zip(cols, tok_buf[: len(cols)]))
                    tok_buf = tok_buf[len(cols) :]
                    nm = rec.get("_entity.pdbx_number_of_molecules", "0")
                    entities.append({
                        "entity_id": rec.get("_entity.id", ""),
                        "type": rec.get("_entity.type", ""),
                        "description": rec.get("_entity.pdbx_description", ""),
                        "num_molecules": int(nm) if str(nm).isdigit() else 0,
                    })
            break
        if s.startswith("_entity."):
            kv: dict[str, str] = {}
            while i < n and lines[i].strip().startswith("_entity."):
                toks = shlex.split(lines[i].strip(), posix=True)
                if len(toks) >= 2:
                    kv[toks[0]] = toks[1]
                i += 1
            if kv:
                nm = kv.get("_entity.pdbx_number_of_molecules", "0")
                entities.append({
                    "entity_id": kv.get("_entity.id", ""),
                    "type": kv.get("_entity.type", ""),
                    "description": kv.get("_entity.pdbx_description", ""),
                    "num_molecules": int(nm) if str(nm).isdigit() else 0,
                })
            break
        i += 1
    return entities


_ION_DESC_TO_SYMBOL = {
    "POTASSIUM ION": "K",
    "SODIUM ION": "NA",
    "CALCIUM ION": "CA",
    "MAGNESIUM ION": "MG",
    "ZINC ION": "ZN",
    "MANGANESE (II) ION": "MN",
    "CHLORIDE ION": "CL",
    "COPPER (II) ION": "CU",
    "IRON (III) ION": "FE",
}


def summarize_mmcif_entities(mmcif_path: Path | str) -> dict[str, Any]:
    """Summarize polymer descriptions, bound non-polymer ions, other non-polymers, and waters from _entity."""
    entities = _parse_mmcif_entity_rows(mmcif_path)
    polymers = [str(e["description"]) for e in entities if e.get("type") == "polymer"]
    non_polymer_ions: dict[str, int] = {}
    other_non_polymers: list[dict[str, Any]] = []
    water_count = 0
    for e in entities:
        et = str(e.get("type", "")).lower()
        desc = str(e.get("description", ""))
        cnt = int(e.get("num_molecules", 0))
        if et == "water":
            water_count += cnt
        elif et == "non-polymer":
            up = desc.upper()
            if "ION" in up:
                sym = _ION_DESC_TO_SYMBOL.get(up, desc)
                non_polymer_ions[sym] = non_polymer_ions.get(sym, 0) + cnt
            else:
                other_non_polymers.append({"description": desc, "num_molecules": cnt})
    return {
        "entities": entities,
        "polymer_entities": polymers,
        "non_polymer_ions": non_polymer_ions,
        "other_non_polymers": other_non_polymers,
        "water_count": water_count,
    }
