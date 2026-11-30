"""Shared verified RDKit medicinal-chemistry descriptor, CNS MPO (v1 & v2), and structural-alert helpers.

Eliminates per-wave reimplementation drift by standardizing:
  - Exact Lipinski NH+OH proton count (`CalcNumLipinskiHBD`) alongside donor heavy-atom reference (`CalcNumHBD`).
  - Exact additive Henderson-Hasselbalch ampholyte `logD(pH)`:
        logD(pH) = cLogP - log10(1 + 10^(pKa_base - pH) + 10^(pH - pKa_acid))
  - Both Wager 2010/2016 Pfizer CNS MPO v1 (6 equal-weight terms; PMID:22778837, PMID:26991242)
    AND Rankovic 2017 CNS MPO.v2 (5 terms with 2x HBD weight, dropping cLogD7.4; PMID:28388050).
  - Standard RDKit PAINS and BRENK FilterCatalog alert detection.
"""
from __future__ import annotations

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


def compute_cns_mpo_profile(
    name: str,
    smiles: str,
    *,
    pka_base: float | None = None,
    pka_acid: float | None = None,
    pka_note: str = "",
    ph: float = 7.4,
    experimental_logd74: float | None = None,
) -> dict[str, Any]:
    """Compute standardized RDKit descriptors, Wager v1 & Rankovic v2 CNS MPO, and PAINS/Brenk alerts.

    Uses Ertl/Wager N+O-only TPSA (`CalcTPSA(mol, includeSandP=False)`) as primary and emits
    `tpsa_with_sp_ref` (`includeSandP=True`) alongside for sulfur/phosphorus transparency.
    Detects zwitterions (`pka_acid < pka_base`) instead of silently applying the non-zwitterionic
    Henderson-Hasselbalch ampholyte formula.
    """
    from rdkit import Chem
    from rdkit.Chem import Descriptors, FilterCatalog, rdMolDescriptors

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"INVALID_SMILES for {name!r}: {smiles!r}")

    mw = float(Descriptors.MolWt(mol))
    clogp = float(Descriptors.MolLogP(mol))
    tpsa = float(rdMolDescriptors.CalcTPSA(mol, includeSandP=False))
    tpsa_sp = float(rdMolDescriptors.CalcTPSA(mol, includeSandP=True))
    hbd_lipinski = int(rdMolDescriptors.CalcNumLipinskiHBD(mol))
    hbd_atoms = int(rdMolDescriptors.CalcNumHBD(mol))
    hba = int(rdMolDescriptors.CalcNumLipinskiHBA(mol))
    rotb = int(rdMolDescriptors.CalcNumRotatableBonds(mol))

    is_zwitterion = (pka_base is not None and pka_acid is not None and float(pka_acid) < float(pka_base))
    if is_zwitterion:
        ionization_class = "ZWITTERION_PH74"
        logd74_hh: float | None = None
        if experimental_logd74 is not None:
            logd74_for_mpo = float(experimental_logd74)
            logd_source = "EXPERIMENTAL_LOGD74_OVERRIDE"
        else:
            # Conservative upper bound: zwitterions typically partition >=1.5-2.5 log units below cLogP
            logd74_for_mpo = min(clogp - 1.5, 2.0)
            logd_source = "ZWITTERION_UPPER_BOUND_ESTIMATE_NO_EXP_LOGD"
    else:
        if pka_base is not None and pka_acid is not None:
            ionization_class = "AMPHOLYTE_NON_ZWITTERIONIC"
        elif pka_base is not None and float(pka_base) >= ph - 1.0:
            ionization_class = "BASIC_PH74"
        elif pka_acid is not None and float(pka_acid) <= ph + 1.0:
            ionization_class = "ACIDIC_PH74"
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

    return {
        "name": name,
        "canonical_smiles": Chem.MolToSmiles(mol, isomericSmiles=True),
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "mw": round(mw, 2),
        "clogp": round(clogp, 3),
        "ionization_class": ionization_class,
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
        "wager_2010_mpo_v1": round(mpo_v1, 3),
        "wager_2010_mpo_v1_terms": v1_terms,
        "rankovic_2017_cns_mpo_v2": round(mpo_v2, 3),
        "rankovic_2017_cns_mpo_v2_terms": v2_terms,
        "pains_alerts": pains_hits,
        "brenk_alerts": brenk_hits,
    }


__all__ = [
    "compute_cns_mpo_profile",
    "henderson_hasselbalch_logd",
    "linear_desirability",
    "tpsa_desirability",
]
