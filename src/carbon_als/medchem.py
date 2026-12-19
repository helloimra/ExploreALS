"""Shared verified RDKit medicinal-chemistry descriptor, CNS MPO (v1 & v2), and structural-alert helpers.

Eliminates per-wave reimplementation drift by standardizing:
  - Exact Lipinski NH+OH proton count (`CalcNumLipinskiHBD`) alongside donor heavy-atom reference (`CalcNumHBD`).
  - Exact additive Henderson-Hasselbalch ampholyte `logD(pH)`:
        logD(pH) = cLogP - log10(1 + 10^(pKa_base - pH) + 10^(pH - pKa_acid))
  - Both Wager 2010/2016 Pfizer CNS MPO v1 (6 equal-weight terms; PMID:22778837, PMID:26991242)
    AND Rankovic 2017 CNS MPO.v2 (5 terms with 2x HBD weight, dropping cLogD7.4; PMID:28388050 —
    NOTE: Rankovic 2017 was retracted in J Med Chem 2019, PMID:30717590; treat `cns_mpo_v2_2016`
    strictly as a historical/sensitivity reference and gate primary triage on Wager v1).
  - Standard RDKit PAINS and BRENK FilterCatalog alert detection.
"""
from __future__ import annotations

from collections.abc import Sequence
import math
from typing import Any


def linear_desirability(val: float, low: float, high: float, *, lower_is_better: bool = True) -> float:
    """Piecewise-linear [0, 1] desirability ramp used by Wager CNS MPO v1 and Rankovic CNS MPO.v2."""
    if high <= low:
        raise ValueError(f"Expected high > low, got low={low}, high={high}")
    if lower_is_better:
        if val <= low:
            return 1.0
        if val >= high:
            return 0.0
        return (high - val) / (high - low)
    if val >= high:
        return 1.0
    if val <= low:
        return 0.0
    return (val - low) / (high - low)


def tpsa_desirability(tpsa: float) -> float:
    """Hump-shaped CNS MPO TPSA desirability: 0 at <=20 or >=120 A^2, 1.0 across [40, 90] A^2."""
    if tpsa <= 20.0:
        return 0.0
    if tpsa < 40.0:
        return (tpsa - 20.0) / 20.0
    if tpsa <= 90.0:
        return 1.0
    if tpsa < 120.0:
        return (120.0 - tpsa) / 30.0
    return 0.0


def henderson_hasselbalch_logd(
    clogp: float,
    *,
    pka_base: float | None = None,
    pka_acid: float | None = None,
    ph: float = 7.4,
) -> float:
    """Additive Henderson-Hasselbalch logD(pH) for neutral, basic, acidic, and ordinary ampholytes (pKa_base <= pKa_acid).

    Raises ValueError for zwitterions (pKa_acid < pKa_base), where the dominant microspecies at pH 7.4
    is the electrically neutral zwitterion (H+A-) and the simple non-zwitterionic equation is invalid.
    """
    if pka_base is not None and pka_acid is not None and float(pka_acid) < float(pka_base):
        raise ValueError(
            f"ZWITTERION_LOGD_UNSUPPORTED: pka_acid ({pka_acid}) < pka_base ({pka_base}); "
            "pass experimental_logd74 or inspect zwitterion_flag in compute_cns_mpo_profile"
        )
    ion_factor = 1.0
    if pka_base is not None:
        ion_factor += 10.0 ** (float(pka_base) - ph)
    if pka_acid is not None:
        ion_factor += 10.0 ** (ph - float(pka_acid))
    return float(clogp) - math.log10(ion_factor)


def has_basic_nitrogen_center(smiles: str) -> bool:
    """Return True iff the molecule contains a plausibly basic nitrogen center (pKa >= ~5).

    Matches aliphatic amines (excluding aryl-conjugated anilines, amides, carbamates, ureas,
    sulfonamides), imines/amidines/guanidines, and basic aromatic sp2 heterocycles (pyridine/quinoline,
    imidazole/benzimidazole, and 2-/4-aminopyrimidine/aminoquinazoline amidine-like motifs).
    Returns False for neutral/weakly basic groups (anilines, carbamates like Mavoglurant, amides,
    sulfonamides, nitriles, and weakly basic diazines/azoles such as pyrimidine, pyrazine, oxazole,
    thiazole, pyrazole, or 2-aminobenzothiazole/riluzole).
    """
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"INVALID_SMILES: {smiles!r}")
    pat_aliph = Chem.MolFromSmarts("[NX3;H2,H1,H0;!$(NC=[O,S,N]);!$(NS(=O)=O);!$(N[N,O]);!$(N=*);!$(Nc);!a]")
    pat_imine = Chem.MolFromSmarts("[NX2;H1,H0;!$(N=O);!$(N=N);!$(N#*);!a]")
    pat_pyridine = Chem.MolFromSmarts("[nX2;H0;+0]1:c:c:c:c:c:1")
    pat_imidazole = Chem.MolFromSmarts("[nX2;H0;+0]1:c:[nX3]:c:c:1")
    pat_4aminopyrim = Chem.MolFromSmarts("[nX2;H0;+0]1:c([NX3;H2,H1,H0;!$(NC=O)]):c:c:n:c:1")
    pat_2aminopyrim = Chem.MolFromSmarts("[nX2;H0;+0]1:c([NX3;H2,H1,H0;!$(NC=O)]):n:c:c:c:1")
    return bool(
        mol.HasSubstructMatch(pat_aliph)
        or mol.HasSubstructMatch(pat_imine)
        or mol.HasSubstructMatch(pat_pyridine)
        or mol.HasSubstructMatch(pat_imidazole)
        or mol.HasSubstructMatch(pat_4aminopyrim)
        or mol.HasSubstructMatch(pat_2aminopyrim)
    )


def screen_reactive_electrophile_smarts(smiles: str) -> list[str]:
    """Screen targeted electrophilic/reactive SMARTS missed by default RDKit PAINS/BRENK catalogs.

    Specifically catches alpha,beta-unsaturated vinylsulfonylureas / vinylsulfonamides (e.g., Usnoflast),
    vinyl sulfones, acrylamides/enones, aryloxyacetonitriles, and alpha-halo carbonyls.
    """
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"INVALID_SMILES: {smiles!r}")
    patterns = (
        ("vinyl_sulfonylurea_or_vinylsulfonamide_michael_acceptor", "[CX3;H2,H1]=[CX3]S(=O)(=O)[NX3]"),
        ("vinyl_sulfone_michael_acceptor", "[CX3;H2,H1]=[CX3]S(=O)(=O)[#6]"),
        ("acrylamide_or_enone_michael_acceptor", "[CX3;H2,H1]=[CX3]C(=O)[NX3,OX2,CX4]"),
        ("aryloxyacetonitrile_toxicophore", "cO[CH2]C#N"),
        ("alpha_halo_carbonyl_electrophile", "[F,Cl,Br,I][CH2]C(=O)[#6,NX3,OX2]"),
    )
    hits: list[str] = []
    for label, smarts in patterns:
        pat = Chem.MolFromSmarts(smarts)
        if pat is not None and mol.HasSubstructMatch(pat):
            hits.append(label)
    return hits


def screen_cyp_bioactivation_watches(smiles: str) -> list[str]:
    """Screen classic CYP metabolic-bioactivation structural watches missed by direct-electrophile SMARTS.

    Kept strictly separate from `screen_reactive_electrophile_smarts` (direct covalent Michael acceptors):
      - 2-substituted furan -> CYP epoxidation / cis-enedial DILI risk (e.g., MCC950, RM5; negative on oxazole XE3)
      - catechol / hydroquinone -> CYP ortho-/para-quinone reactive-metabolite watch
      - hydroxybenzylamine / aminophenol -> CYP quinone-methide / quinone-imine watch (e.g., 32SR A1KFL)
    """
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"INVALID_SMILES: {smiles!r}")
    groups = (
        ("2_substituted_furan_cyp_cis_enedial_dili_watch", ("o1c([!#1])ccc1",)),
        (
            "catechol_or_hydroquinone_cyp_quinone_watch",
            ("c1([OH])c([OH])cccc1", "c1([OH])ccc([OH])cc1"),
        ),
        (
            "hydroxybenzylamine_or_aminophenol_cyp_quinone_methide_watch",
            (
                "[OH]c1ccccc1[CH2][NX3]",
                "[OH]c1cccc([CH2][NX3])c1",
                "[OH]c1ccc([CH2][NX3])cc1",
                "[OH]c1ccccc1[NX3;H2,H1]",
                "[OH]c1ccc([NX3;H2,H1])cc1",
            ),
        ),
    )
    hits: list[str] = []
    for label, smarts_tuple in groups:
        for sm in smarts_tuple:
            pat = Chem.MolFromSmarts(sm)
            if pat is not None and mol.HasSubstructMatch(pat):
                hits.append(label)
                break
    return hits


def verify_canonical_smiles_parity(
    smiles_a: str,
    smiles_b: str,
    *,
    check_stereochemistry: bool = False,
) -> dict[str, Any]:
    """Verify structural identity between two SMILES (e.g., ChEMBL ID vs PubChem/PDB CCD ligand).

    Prevents silent analog ID swaps such as deoxy tert-butyl CHEMBL4288808 vs canonical MCC950 CHEMBL3183703.
    """
    from rdkit import Chem
    from rdkit.Chem import inchi, rdMolDescriptors

    mol_a = Chem.MolFromSmiles(smiles_a)
    mol_b = Chem.MolFromSmiles(smiles_b)
    if mol_a is None or mol_b is None:
        raise ValueError(f"INVALID_SMILES_FOR_PARITY: a_ok={mol_a is not None}, b_ok={mol_b is not None}")
    can_a = Chem.MolToSmiles(mol_a, isomericSmiles=check_stereochemistry)
    can_b = Chem.MolToSmiles(mol_b, isomericSmiles=check_stereochemistry)
    ik_a = inchi.MolToInchiKey(mol_a)
    ik_b = inchi.MolToInchiKey(mol_b)
    same_conn = (ik_a.split("-")[0] == ik_b.split("-")[0])
    matched = (can_a == can_b) if check_stereochemistry else (can_a == can_b and same_conn)
    return {
        "matched": bool(matched),
        "same_connectivity_block": bool(same_conn),
        "formula_a": rdMolDescriptors.CalcMolFormula(mol_a),
        "formula_b": rdMolDescriptors.CalcMolFormula(mol_b),
        "canonical_smiles_a": can_a,
        "canonical_smiles_b": can_b,
        "inchikey_a": ik_a,
        "inchikey_b": ik_b,
    }


def compute_cns_mpo_profile(
    name: str,
    smiles: str,
    *,
    pka_base: float | None = None,
    pka_acid: float | None = None,
    pka_note: str = "",
    ph: float = 7.4,
    experimental_logd74: float | None = None,
    strict_ionization: bool = False,
) -> dict[str, Any]:
    """Compute standardized RDKit descriptors, Wager v1 & Rankovic v2 CNS MPO, and PAINS/Brenk alerts.

    Uses Ertl/Wager N+O-only TPSA (`CalcTPSA(mol, includeSandP=False)`) as primary and emits
    `tpsa_with_sp_ref` (`includeSandP=True`) alongside for sulfur/phosphorus transparency.
    Detects zwitterions (`pka_acid < pka_base`) and flags non-basic molecules (e.g. neutral carbamates)
    passed a basic `pka_base >= 5.0` via RDKit SMARTS verification.
    """
    from rdkit import Chem
    from rdkit.Chem import Descriptors, FilterCatalog, rdMolDescriptors

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"INVALID_SMILES for {name!r}: {smiles!r}")

    has_basic_n = has_basic_nitrogen_center(smiles)
    non_basic_pka_warning: str | None = None
    if pka_base is not None and float(pka_base) >= 5.0 and not has_basic_n:
        non_basic_pka_warning = (
            f"NON_BASIC_MOLECULE_PKA_BASE_MISMATCH: {name!r} has no RDKit-detected basic nitrogen center "
            f"(amide/carbamate/urea/sulfonamide/nitrogen-free), yet pka_base={pka_base} was passed."
        )
        if strict_ionization:
            raise ValueError(non_basic_pka_warning)

    mw = float(Descriptors.MolWt(mol))
    clogp = float(Descriptors.MolLogP(mol))
    tpsa = float(rdMolDescriptors.CalcTPSA(mol, includeSandP=False))
    tpsa_sp = float(rdMolDescriptors.CalcTPSA(mol, includeSandP=True))
    hbd_lipinski = int(rdMolDescriptors.CalcNumLipinskiHBD(mol))
    hbd_atoms = int(rdMolDescriptors.CalcNumHBD(mol))
    hba = int(rdMolDescriptors.CalcNumLipinskiHBA(mol))
    rotb = int(rdMolDescriptors.CalcNumRotatableBonds(mol))

    is_zwitterion = (pka_base is not None and pka_acid is not None and float(pka_acid) < float(pka_base))
    zwitterion_logd_assumption_note: str | None = None
    if is_zwitterion:
        ionization_class = "ZWITTERION_PH74"
        logd74_hh: float | None = None
        if experimental_logd74 is not None:
            logd74_for_mpo = float(experimental_logd74)
            logd_source = "EXPERIMENTAL_LOGD74_OVERRIDE"
        else:
            # NOTE: In Wager CNS MPO v1, logD7.4 has lower_is_better=True (desirability=1.0 for logD <= 2.0).
            # Setting logD7.4 <= 2.0 therefore grants FULL 1.0 logD credit (an OPTIMISTIC CEILING, NOT a
            # conservative lower bound). Always inspect `wager_mpo_v1_zwitterion_sensitivity_range` ([floor, ceiling]).
            logd74_for_mpo = min(clogp - 1.5, 2.0)
            logd_source = "ZWITTERION_OPTIMISTIC_LOGD_CEILING_NO_EXP_LOGD"
            zwitterion_logd_assumption_note = (
                "No experimental logD7.4 supplied for pH 7.4 zwitterion: logd74_for_mpo<=2.0 awards full 1.0 "
                "Wager v1 logD desirability (OPTIMISTIC CEILING, not conservative); see "
                "wager_mpo_v1_zwitterion_sensitivity_range for exact [logD_credit=0.0 floor, logD_credit=1.0 ceiling]."
            )
    else:
        if pka_base is not None and pka_acid is not None:
            ionization_class = "AMPHOLYTE_NON_ZWITTERIONIC"
        elif pka_base is not None and float(pka_base) >= ph - 1.0:
            ionization_class = "BASIC_PH74"
        elif pka_acid is not None and float(pka_acid) <= ph:
            ionization_class = "ACIDIC_PH74"
        elif pka_acid is not None and float(pka_acid) <= ph + 1.0:
            ionization_class = "WEAKLY_ACIDIC_PREDOMINANTLY_NEUTRAL_PH74"
        else:
            ionization_class = "NEUTRAL_PH74"
        logd74_hh = henderson_hasselbalch_logd(clogp, pka_base=pka_base, pka_acid=pka_acid, ph=ph)
        logd74_for_mpo = float(experimental_logd74) if experimental_logd74 is not None else logd74_hh
        logd_source = "EXPERIMENTAL_LOGD74_OVERRIDE" if experimental_logd74 is not None else "HENDERSON_HASSELBALCH"

    pka_eff = float(pka_base) if pka_base is not None else 4.0

    # Wager 2010/2016 Pfizer CNS MPO v1 (6 equal-weight terms, max 6.0; PMID:22778837, PMID:26991242)
    v1_terms = {
        "clogp": round(linear_desirability(clogp, 3.0, 5.0), 4),
        "logd74": round(linear_desirability(logd74_for_mpo, 2.0, 4.0), 4),
        "mw": round(linear_desirability(mw, 360.0, 500.0), 4),
        "tpsa": round(tpsa_desirability(tpsa), 4),
        "hbd": round(linear_desirability(float(hbd_lipinski), 0.5, 3.5), 4),
        "pka": round(linear_desirability(pka_eff, 8.0, 10.0), 4),
    }
    mpo_v1 = sum(v1_terms.values())
    zwit_mpo_range: list[float] | None = None
    if is_zwitterion and experimental_logd74 is None:
        mpo_v1_no_logd = mpo_v1 - v1_terms["logd74"]
        zwit_mpo_range = [round(mpo_v1_no_logd, 3), round(mpo_v1_no_logd + 1.0, 3)]

    # Rankovic 2017 CNS MPO.v2 (5 terms with 2x HBD weight, drops cLogD7.4, max 6.0; PMID:28388050)
    v2_terms = {
        "clogp": round(linear_desirability(clogp, 3.0, 5.0), 4),
        "mw": round(linear_desirability(mw, 360.0, 500.0), 4),
        "tpsa": round(tpsa_desirability(tpsa), 4),
        "hbd_2x": round(2.0 * linear_desirability(float(hbd_lipinski), 0.5, 3.5), 4),
        "pka": round(linear_desirability(pka_eff, 8.0, 10.0), 4),
    }
    mpo_v2 = sum(v2_terms.values())

    pains_params = FilterCatalog.FilterCatalogParams()
    pains_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS)
    pains_hits = [m.GetDescription() for m in FilterCatalog.FilterCatalog(pains_params).GetMatches(mol)]

    brenk_params = FilterCatalog.FilterCatalogParams()
    brenk_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.BRENK)
    brenk_hits = [m.GetDescription() for m in FilterCatalog.FilterCatalog(brenk_params).GetMatches(mol)]
    electrophile_smarts_hits = screen_reactive_electrophile_smarts(smiles)
    cyp_bioactivation_hits = screen_cyp_bioactivation_watches(smiles)

    has_cooh = bool(mol.HasSubstructMatch(Chem.MolFromSmarts("C(=O)[OH,O-]")))
    has_acylsulfamide = bool(
        mol.HasSubstructMatch(Chem.MolFromSmarts("[NX3]S(=O)(=O)[NX3;H1,H0]C(=O)[#6]"))
    )
    has_sulfonylurea_or_acylsulfon = bool(
        mol.HasSubstructMatch(Chem.MolFromSmarts("S(=O)(=O)[NX3;H1,H0]C(=O)"))
    )
    wager_v1_domain_flags: list[str] = []
    if mw > 500.0 or tpsa > 140.0:
        wager_v1_domain_flags.append("OUT_OF_WAGER_V1_DOMAIN_MW_GT_500_OR_TPSA_GT_140")
    if is_zwitterion:
        wager_v1_domain_flags.append("ZWITTERION_PH74_EFFLUX_AND_PERMEABILITY_WATCH")
    elif pka_acid is not None and float(pka_acid) <= 5.5:
        if has_cooh:
            wager_v1_domain_flags.append("ANIONIC_CARBOXYLIC_ACID_PH74_WAGER_V1_UNPENALIZED_EFFLUX_BLINDSPOT")
        elif has_acylsulfamide:
            wager_v1_domain_flags.append("ANIONIC_ACYLSULFAMIDE_PH74_EFFLUX_WATCH")
        elif has_sulfonylurea_or_acylsulfon:
            wager_v1_domain_flags.append("ANIONIC_SULFONYLUREA_OR_ACYLSULFONAMIDE_PH74_EFFLUX_WATCH")
        else:
            wager_v1_domain_flags.append("ANIONIC_NON_CARBOXYLIC_ACID_PH74_EFFLUX_WATCH")

    return {
        "name": name,
        "canonical_smiles": Chem.MolToSmiles(mol, isomericSmiles=True),
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "mw": round(mw, 2),
        "clogp": round(clogp, 3),
        "ionization_class": ionization_class,
        "has_basic_nitrogen_center": has_basic_n,
        "non_basic_pka_warning": non_basic_pka_warning,
        "is_zwitterion_ph74": is_zwitterion,
        "logd74_hh": round(logd74_hh, 3) if logd74_hh is not None else None,
        "experimental_logd74": round(float(experimental_logd74), 3) if experimental_logd74 is not None else None,
        "logd74_source_for_wager_v1": logd_source,
        "tpsa": round(tpsa, 2),
        "tpsa_convention": "ERTL_NO_ONLY_EXCLUDE_SP",
        "tpsa_with_sp_ref": round(tpsa_sp, 2),
        "hbd_nh_oh": hbd_lipinski,
        "hbd_donor_atoms_ref": hbd_atoms,
        "hba": hba,
        "rot_bonds": rotb,
        "pka_basic_est": pka_base,
        "pka_acidic_est": pka_acid,
        "pka_note": pka_note,
        "primary_mpo_metric": "WAGER_2010_2016_V1",
        "wager_2010_mpo_v1": round(mpo_v1, 3),
        "wager_2010_mpo_v1_terms": v1_terms,
        "wager_v1_applicability_domain_flags": wager_v1_domain_flags,
        "wager_mpo_v1_zwitterion_sensitivity_range": zwit_mpo_range,
        "zwitterion_logd_assumption_note": zwitterion_logd_assumption_note,
        "rankovic_2017_cns_mpo_v2": round(mpo_v2, 3),
        "rankovic_2017_cns_mpo_v2_terms": v2_terms,
        "rankovic_2017_retracted_warning": True,
        "rankovic_2017_retraction_pmid": "30717590",
        "pains_alerts": pains_hits,
        "brenk_alerts": brenk_hits,
        "reactive_electrophile_smarts_alerts": electrophile_smarts_hits,
        "cyp_bioactivation_watch_alerts": cyp_bioactivation_hits,
    }


def sweep_cns_mpo_pka(
    name: str,
    smiles: str,
    pka_grid: Sequence[float] = (7.5, 8.0, 8.5, 9.0, 9.5),
    *,
    pka_acid: float | None = None,
    ph: float = 7.4,
    experimental_logd74: float | None = None,
    forbid_zwitterion_flip: bool = False,
    auto_prune_above_pka_acid: bool = False,
    require_basic_center: bool = False,
) -> dict[str, Any]:
    """Sweep basic pKa across a grid and quantify Wager v1 & Rankovic v2 sensitivity programmatically.

    Prevents prose claims of pKa-invariance without an explicit computed sweep (both Wager v1
    and Rankovic v2 contain a pKa desirability term and therefore vary across basic pKa > 8.0).
    Tracks whether any grid point crosses `pka_acid` into zwitterion mode (`any_point_flipped_zwitterion`),
    optionally auto-prunes grid points `> pka_acid - 0.5` (`auto_prune_above_pka_acid=True`),
    raises `PKA_SWEEP_ZWITTERION_FLIP` when `forbid_zwitterion_flip=True`, and flags/blocks basic-pKa
    sweeps on non-basic molecules (`require_basic_center=True`).
    """
    has_basic_n = has_basic_nitrogen_center(smiles)
    non_basic_sweep_warning: str | None = None
    if not has_basic_n:
        non_basic_sweep_warning = (
            f"NON_BASIC_SWEEP_WARNING: {name!r} has no RDKit-detected basic nitrogen center; "
            "skip basic-pKa sweep on neutral ureas/amides/carbamates/sulfonamides."
        )
        if require_basic_center:
            raise ValueError(f"NON_BASIC_SWEEP_DISALLOWED: {non_basic_sweep_warning}")

    raw_grid = [float(x) for x in pka_grid]
    pruned_pts: list[float] = []
    if auto_prune_above_pka_acid and pka_acid is not None:
        cutoff = float(pka_acid) - 0.5
        grid = [x for x in raw_grid if x <= cutoff + 1e-9]
        pruned_pts = [x for x in raw_grid if x > cutoff + 1e-9]
    else:
        grid = raw_grid
    if len(grid) < 2:
        raise ValueError(f"PKA_SWEEP_TOO_SHORT: need >=2 grid points, got {grid}")
    points: list[dict[str, Any]] = []
    any_zwit_flip = False
    for pk in grid:
        prof = compute_cns_mpo_profile(
            name,
            smiles,
            pka_base=pk,
            pka_acid=pka_acid,
            pka_note="pka_sensitivity_sweep",
            ph=ph,
            experimental_logd74=experimental_logd74,
        )
        if prof["is_zwitterion_ph74"]:
            any_zwit_flip = True
            if forbid_zwitterion_flip:
                raise ValueError(
                    f"PKA_SWEEP_ZWITTERION_FLIP: {name!r} grid point pka_base={pk} exceeded pka_acid={pka_acid}, "
                    "silently triggering zwitterion logd74_hh=None mode"
                )
        points.append(
            {
                "pka_base": round(pk, 3),
                "is_zwitterion_ph74": bool(prof["is_zwitterion_ph74"]),
                "logd74_hh": prof["logd74_hh"],
                "wager_2010_mpo_v1": prof["wager_2010_mpo_v1"],
                "rankovic_2017_cns_mpo_v2": prof["rankovic_2017_cns_mpo_v2"],
            }
        )
    v1_vals = [float(pt["wager_2010_mpo_v1"]) for pt in points]
    v2_vals = [float(pt["rankovic_2017_cns_mpo_v2"]) for pt in points]
    v1_span = round(max(v1_vals) - min(v1_vals), 4)
    v2_span = round(max(v2_vals) - min(v2_vals), 4)
    return {
        "name": name,
        "primary_mpo_metric": "WAGER_2010_2016_V1",
        "has_basic_nitrogen_center": has_basic_n,
        "non_basic_sweep_warning": non_basic_sweep_warning,
        "pka_grid": grid,
        "pruned_points_above_pka_acid": pruned_pts,
        "points": points,
        "any_point_flipped_zwitterion": any_zwit_flip,
        "wager_v1_range": [min(v1_vals), max(v1_vals)],
        "wager_v1_span": v1_span,
        "wager_v1_pka_sensitive": bool(v1_span > 1e-6),
        "rankovic_v2_range": [min(v2_vals), max(v2_vals)],
        "rankovic_v2_span": v2_span,
        "rankovic_v2_pka_sensitive": bool(v2_span > 1e-6),
        "rankovic_2017_retracted_warning": True,
        "rankovic_2017_retraction_pmid": "30717590",
    }


__all__ = [
    "compute_cns_mpo_profile",
    "has_basic_nitrogen_center",
    "henderson_hasselbalch_logd",
    "linear_desirability",
    "screen_cyp_bioactivation_watches",
    "screen_reactive_electrophile_smarts",
    "sweep_cns_mpo_pka",
    "tpsa_desirability",
    "verify_canonical_smiles_parity",
]
