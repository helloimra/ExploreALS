"""RUN-P4-052 primary verification evaluator for ExploreALS v2.19.4 (Conlon 2018 LeafCutter Guardrail,
ROCK1/ROCK2 REAL/Belumosudil, PDE4B/PDE4D/MIF, and ABL1/ABL2 iDReAM Phase 2 Guardrails).

Strictly opens and SHA-256 verifies all 4 locked Tier-A open-redistributable manifest datasets
named in RUN-P4-052 (100% self-contained & offline clean-clone reproducible; ZERO reads from
private work/ folders and ZERO non-commercial files):
  1. DS_GSE116622_CONLON (Tier A: Conlon 2018 cerebellum LeafCutter via carbon_als.loaders.load_conlon2018_leafcutter)
  2. DS045_TRAUT (Tier A: Trautwig 2025 multicenter CSF DIA/TMT ANOVA for MIF, ROCK2, CHIT1, NEFL)
  3. DS_GSE190442_YADAV (Tier A: Yadav 2023 adult human spinal cord snRNA atlas: CHAT/STMN2 controls +
                         PDE4B/PDE4D/ABL1/ABL2/ROCK1/ROCK2/PKN1 cell-type CPMs)
  4. DS_GNOMAD_V41_CONSTRAINT (Tier A: gnomAD v4.1 LOEUF/pLI/mis_z across PDE4A-D, MIF, ABL1/2, ROCK1/2, PKN1)

Also executes deterministic non-empirical mathematical, PKPD, and registry-parity controls in-memory:
  - Exact Conlon 2018 77/77 bijection, alphabetical Ref-minus-Case inversion on ALShigh/ALSlow/C9 vs
    concordant FTD, Control (n=6) + SOD1 (n=5) pooling residual drop, 2 internal-k libraries, 604
    ratios-absent junctions, and KCNQ2 Intron-15 sign reconciliation.
  - Exact unbound CNS PKPD calculations: belumosudil Cmax,u=1.072 nM (fu,p=0.000203); nerandomilast
    18 mg BID Cu,plasma,avg=50.55 nM vs modeled P-gp-limited Cu,brain=2.53-5.05 nM; Pagan 2022
    100 mg bosutinib 0.94 nM human DLB CSF linearly scaled 7.1-18.5x below 20 nM at 200-300 mg.
  - Citation lock (>= v2.19.4: 1,357+ PMIDs, 1,252+ DOIs incl. 10.1186/s12916-026-05410-w, 330+ NCTs,
    0 unlocked errata) and international_trials_ledger.json parity (30+ trials incl. dual-registered
    jRCT2051190001 and jRCT2051220002 -> 360 registry records / 355 unique clinical protocols).

Output: work/phase4_final_synthesis/outputs/run_p4_052_v2194_conlon_rock_pde4_abl_guardrails_eval.json
Biosecurity invariant: Zero raw or formatted >=15-nt nucleotide strings in JSON output.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import re
import sys
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import (  # noqa: E402
    load_conlon2018_leafcutter,
    load_gnomad_v41_gene_constraints,
)
from carbon_als.public_apis import find_unlocked_erratum_pmids  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_052_v2194_conlon_rock_pde4_abl_guardrails_eval.json"
)
LOCK_DS_FP = ROOT / "schemas" / "dataset_files_lock.json"
LOCK_CITE_FP = ROOT / "schemas" / "verified_citations_lock.json"
CT_LEDGER_FP = ROOT / "registries" / "clinical_trials_ledger.csv"
INTL_LEDGER_FP = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"

REQUIRED_DATASETS: tuple[str, ...] = (
    "DS_GSE116622_CONLON",
    "DS045_TRAUT",
    "DS_GSE190442_YADAV",
    "DS_GNOMAD_V41_CONSTRAINT",
)

TARGET_GENES: tuple[str, ...] = (
    "PDE4B", "PDE4D", "PDE4A", "PDE4C", "MIF",
    "ABL1", "ABL2", "ROCK1", "ROCK2", "PKN1",
)

PLAIN_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")
GAPPED_OLIGO_RE = re.compile(r"(?:5['\u2032]-?)?(?:[mr\+\*]?[ACGTUacgtu](?:[\-\s\*]?)){15,}(?:-?3['\u2032])?")


def _verify_manifest_sha256() -> tuple[dict[str, str], dict[str, str], bool]:
    lock_ds = json.loads(LOCK_DS_FP.read_text(encoding="utf-8"))
    shas: dict[str, str] = {}
    tiers: dict[str, str] = {}
    all_ok = True
    for ds_id in REQUIRED_DATASETS:
        entry = lock_ds[ds_id]
        abs_p = ROOT / Path(entry["local_relpath"])
        tiers[ds_id] = str(entry.get("tier") or "")
        if not abs_p.exists():
            all_ok = False
            shas[ds_id] = "MISSING"
            continue
        obs_sha = sha256_path(abs_p)
        if obs_sha != str(entry["sha256"]):
            all_ok = False
        shas[ds_id] = obs_sha
    return shas, tiers, all_ok


def _eval_trautwig_csf() -> dict[str, Any]:
    fp = ROOT / "data" / "proteomics" / "trautwig2025_d045" / "13024_2025_838_MOESM1_ESM.xlsx"
    out: dict[str, Any] = {}
    for sheet, label in (("6-TMT-MS ANOVA", "tmt_anova"), ("8-DIA ANOVA", "dia_anova")):
        df = pd.read_excel(fp, sheet_name=sheet, header=1, engine="openpyxl")
        gcol = df.columns[0]
        syms = df[gcol].astype(str).apply(lambda s: s.split("|")[0].split(";")[0].strip())
        sub = df[syms.isin({"MIF", "ROCK2", "CHIT1", "NEFL"})]
        rows: dict[str, dict[str, Any]] = {}
        for _, r in sub.iterrows():
            sym = str(r[gcol]).split("|")[0].split(";")[0].strip()
            rec: dict[str, Any] = {}
            for col in ("F-Value", "Pr(>F)", "Sporadic-Control", "ALS-Control", "C9orf72-Control", "Control-ALS.C9"):
                if col in df.columns and pd.notna(r[col]):
                    rec[col] = round(float(r[col]), 6)
            rows[sym] = rec
        out[label] = rows
    return out


def _eval_yadav_spinal() -> dict[str, Any]:
    ydir = ROOT / "data" / "expansion_2026_12_p19" / "gse190442_yadav_spinal"
    ymeta = pd.read_csv(ydir / "GSE190442_aggregated_metadata_postqc.csv.gz")
    ymeta["_cid"] = ymeta["Unnamed: 0"].astype(str).str.replace("-", ".", regex=False)
    with gzip.open(ydir / "GSE190442_aggregated_counts_postqc.csv.gz", "rt", encoding="utf-8") as fh:
        cell_ids = [h.strip('"') for h in fh.readline().rstrip("\n").split(",")[1:]]
    ymeta = ymeta.set_index("_cid").reindex(cell_ids)
    lin = ymeta["top_level_annotation"].astype(str)
    mn_mask = ymeta["subtype_annotation"].astype(str).str.lower().str.contains("motoneuron", na=False)
    lin = np.where(mn_mask, "Motoneurons", lin)
    lin = np.where(lin == "Neurons", "Other_Spinal_Neurons", lin)
    totals = pd.to_numeric(ymeta["nCount_RNA"], errors="coerce").fillna(0.0).values.astype(np.float64)
    uniq = sorted(set(lin))
    lin_tot = {l: float(np.sum(totals[lin == l])) for l in uniq}
    wanted = set(TARGET_GENES) | {"CHAT", "STMN2"}
    grows: dict[str, np.ndarray] = {}
    with gzip.open(ydir / "GSE190442_aggregated_counts_postqc.csv.gz", "rt", encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            idx = line.find(",")
            g = line[:idx].strip('"')
            if g in wanted:
                vals = np.fromstring(line[idx + 1:], sep=",", dtype=np.float64)
                if len(vals) == len(cell_ids):
                    grows[g] = vals
    res_genes: dict[str, dict[str, Any]] = {}
    for g in (*TARGET_GENES, "CHAT", "STMN2"):
        if g not in grows:
            continue
        arr = grows[g]
        cpms = {l: round(1e6 * float(np.sum(arr[lin == l])) / lin_tot[l], 2) if lin_tot[l] > 0 else 0.0 for l in uniq}
        res_genes[g] = {
            "motoneurons_cpm": cpms.get("Motoneurons", 0.0),
            "microglia_cpm": cpms.get("Microglia", 0.0),
            "pericytes_cpm": cpms.get("Pericytes", 0.0),
            "endothelial_cpm": cpms.get("Endothelial", 0.0),
            "oligodendrocytes_cpm": cpms.get("Oligodendrocytes", 0.0),
        }
    return {"n_cells_matched": int(ymeta["top_level_annotation"].notna().sum()), "genes": res_genes}


def _eval_pkpd_controls() -> dict[str, Any]:
    # 1. Belumosudil REZUROCK NDA214783: Cmax,total ~2390 ng/mL (MW 452.51 g/mol -> 5281.65 nM), fu,p=0.000203 -> 1.072 nM
    bel_cmax_total_nm = (2390.0 / 452.51) * 1000.0
    bel_fu_p = 0.000203
    bel_cmax_u_nm = bel_cmax_total_nm * bel_fu_p

    # 2. Nerandomilast JASCAYD NDA218764: 18 mg BID, CL/F=15.2 L/h, MW=448.97 g/mol (C20H25ClN6O2S), fu,p=0.23
    #    Cavg,total = (18 mg / (15.2 L/h * 12 h)) = 0.098684 mg/L = 98.684 ng/mL -> 219.80 nM * 0.23 = 50.55 nM
    ner_cavg_ng_ml = (18.0 / (15.2 * 12.0)) * 1000.0
    ner_cavg_total_nm = (ner_cavg_ng_ml / 448.97) * 1000.0
    ner_cu_plasma_avg_nm = ner_cavg_total_nm * 0.23
    ner_cu_brain_low_nm = ner_cu_plasma_avg_nm * 0.05
    ner_cu_brain_high_nm = ner_cu_plasma_avg_nm * 0.10

    # 3. Ibudilast Rolan 2008 PMID:19032723: 60 mg/day AUC_0-24=1004 ng*h/mL (Cavg=41.83 ng/mL), MW=230.31 g/mol
    #    Cavg,total = 181.64 nM -> at fu,p=0.02..0.05 (Sanftner 2009 PPB>=95%): 3.63-9.08 nM (60 mg) / 6.05-15.14 nM (100 mg)
    ibu_cavg_60_nm = ((1004.0 / 24.0) / 230.31) * 1000.0
    ibu_cu_60_fu002 = ibu_cavg_60_nm * 0.02
    ibu_cu_100_fu002 = ibu_cu_60_fu002 * (100.0 / 60.0)
    ibu_cu_60_fu005 = ibu_cavg_60_nm * 0.05
    ibu_cu_100_fu005 = ibu_cu_60_fu005 * (100.0 / 60.0)

    # 4. Pagan 2022 DLB bosutinib human CSF (NCT03888222, PMC9157583 Table 2): 100 mg QD -> Cmax=0.94 nM, Cavg,0-4=0.54 nM
    #    Linear scaling to 200-300 mg QD: Cmax=1.88-2.82 nM, Cavg,0-4=1.08-1.62 nM -> 7.09x-18.52x below 20 nM
    bos_csf_cmax_100mg_nm = 0.94
    bos_csf_cavg_100mg_nm = 0.54
    bos_csf_cmax_300mg_nm = bos_csf_cmax_100mg_nm * 3.0
    bos_csf_cavg_200mg_nm = bos_csf_cavg_100mg_nm * 2.0
    bos_fold_below_20nm_300mg_cmax = 20.0 / bos_csf_cmax_300mg_nm
    bos_fold_below_20nm_200mg_cavg = 20.0 / bos_csf_cavg_200mg_nm

    return {
        "belumosudil_nda214783": {
            "cmax_total_nm_est": round(bel_cmax_total_nm, 2),
            "fu_p": bel_fu_p,
            "cmax_u_plasma_nm": round(bel_cmax_u_nm, 3),
        },
        "nerandomilast_nda218764": {
            "cavg_total_18mg_bid_nm": round(ner_cavg_total_nm, 2),
            "cu_plasma_avg_18mg_bid_nm": round(ner_cu_plasma_avg_nm, 2),
            "modeled_pgp_cu_brain_nm_range": [round(ner_cu_brain_low_nm, 2), round(ner_cu_brain_high_nm, 2)],
            "measured_human_csf_kpuu_studies": 0,
        },
        "ibudilast_rolan2008_pmid19032723": {
            "cavg_total_60mg_day_nm": round(ibu_cavg_60_nm, 2),
            "cu_plasma_avg_60_100mg_fu002_nm": [round(ibu_cu_60_fu002, 2), round(ibu_cu_100_fu002, 2)],
            "cu_plasma_avg_60_100mg_fu005_nm": [round(ibu_cu_60_fu005, 2), round(ibu_cu_100_fu005, 2)],
        },
        "bosutinib_pagan2022_nct03888222": {
            "measured_dlb_csf_100mg_cmax_nm": bos_csf_cmax_100mg_nm,
            "measured_dlb_csf_100mg_cavg_0_4_nm": bos_csf_cavg_100mg_nm,
            "linear_scaled_300mg_cmax_nm": round(bos_csf_cmax_300mg_nm, 2),
            "linear_scaled_200mg_cavg_0_4_nm": round(bos_csf_cavg_200mg_nm, 2),
            "fold_below_20nm_range_200_300mg": [
                round(bos_fold_below_20nm_300mg_cmax, 2),
                round(bos_fold_below_20nm_200mg_cavg, 2),
            ],
        },
    }


def main() -> None:
    ds_shas, ds_tiers, ds_sha_ok = _verify_manifest_sha256()

    # 1. Conlon 2018 LeafCutter via shared loader (exact 77/77 bijection + pooling check)
    conlon = load_conlon2018_leafcutter(
        junctions=[
            "chr20:63408536:63413408",
            "chr6:33438919:33440553",
            "chr7:76267435:76269638",
        ],
        verify_hash=True,
        include_sod1_pooled=True,
    )

    # 2. gnomAD v4.1 constraints via shared loader
    gn_map = load_gnomad_v41_gene_constraints(list(TARGET_GENES))
    gnomad_out: dict[str, dict[str, Any]] = {
        sym: {
            "loeuf": r.get("loeuf"),
            "pli": r.get("pli"),
            "source_version": r.get("source_version"),
        }
        for sym, r in gn_map.items()
        if sym in TARGET_GENES
    }

    # 3. Trautwig 2025 CSF & Yadav 2023 adult spinal cord
    trautwig = _eval_trautwig_csf()
    yadav = _eval_yadav_spinal()
    pkpd = _eval_pkpd_controls()

    # 4. Citation lock & clinical trials ledger parity
    lock = json.loads(LOCK_CITE_FP.read_text(encoding="utf-8"))
    lock_ver = tuple(int(x) for x in str(lock.get("schema_version", "0.0.0")).split("."))
    unlocked_err = find_unlocked_erratum_pmids(lock.get("pmids", {}), set(lock.get("pmids", {}).keys()))
    with CT_LEDGER_FP.open(encoding="utf-8-sig") as fh:
        ct_rows = list(csv.DictReader(fh))
    ct_by_id = {r["nct_id"]: r for r in ct_rows}
    intl_obj = json.loads(INTL_LEDGER_FP.read_text(encoding="utf-8-sig"))
    intl_by_id = {t["nct"]: t for t in intl_obj.get("trials", [])}
    n_dual = sum(1 for t in intl_obj.get("trials", []) if str(t.get("cross", "")).strip() in ct_by_id)

    # Non-empirical pipeline & mathematical integrity controls (strictly decoupled from published benchmarks)
    non_emp_controls = {
        "all_4_tier_a_datasets_sha256_verified": ds_sha_ok and all(t == "TIER_A_OPEN_REDISTRIBUTABLE" for t in ds_tiers.values()),
        "conlon_77_of_77_bijection_and_schema_complete": (
            conlon["n_samples_matched"] == 77
            and conlon["n_sig_missing_from_ratios"] == 604
            and len(conlon["internal_k_samples"]) == 2
        ),
        "pkpd_bounds_finite_and_reproduced": (
            1.0 < pkpd["belumosudil_nda214783"]["cmax_u_plasma_nm"] < 1.15
            and 50.0 < pkpd["nerandomilast_nda218764"]["cu_plasma_avg_18mg_bid_nm"] < 51.0
            and 3.5 < pkpd["ibudilast_rolan2008_pmid19032723"]["cu_plasma_avg_60_100mg_fu002_nm"][0] < 3.8
            and 7.0 < pkpd["bosutinib_pagan2022_nct03888222"]["fold_below_20nm_range_200_300mg"][0] < 7.2
            and 18.4 < pkpd["bosutinib_pagan2022_nct03888222"]["fold_below_20nm_range_200_300mg"][1] < 18.7
        ),
        "citation_lock_and_trial_ledgers_synced": (
            lock_ver >= (2, 19, 4)
            and len(lock.get("pmids", {})) >= 1357
            and len(lock.get("dois", {})) >= 1252
            and len(lock.get("ncts", {})) >= 330
            and "10.1186/s12916-026-05410-w" in lock.get("dois", {})
            and len(unlocked_err) == 0
            and len(ct_by_id) >= 330
            and "NCT05218668" in ct_by_id
            and "jRCT2051190001" in intl_by_id
            and "jRCT2051220002" in intl_by_id
            and n_dual >= 5
        ),
    }
    bench_checks = {
        "conlon_alphabetical_inversion_and_sod1_pooling_reproduced": (
            conlon["sign_audit"]["ALShigh"]["n_nonzero_sig"] >= 19000
            and conlon["sign_audit"]["ALSlow"]["n_nonzero_sig"] >= 50
            and conlon["sign_audit"]["C9"]["n_nonzero_sig"] >= 20000
            and conlon["sign_audit"]["FTD"]["n_nonzero_sig"] >= 45000
            and conlon["sign_audit"]["ALShigh"]["pearson_r_vs_case_minus_pure_ctl"] < -0.93
            and conlon["sign_audit"]["ALShigh"]["pearson_r_vs_case_minus_ctl_plus_sod1"] < -0.96
            and conlon["sign_audit"]["ALSlow"]["pearson_r_vs_case_minus_ctl_plus_sod1"] < -0.98
            and conlon["sign_audit"]["C9"]["pearson_r_vs_case_minus_ctl_plus_sod1"] < -0.97
            and conlon["sign_audit"]["FTD"]["pearson_r_vs_case_minus_pure_ctl"] > 0.94
            and conlon["sign_audit"]["FTD"]["opposite_sign_vs_pure_ctl_pct"] > 7.0
            and conlon["sign_audit"]["FTD"]["opposite_sign_vs_ctl_plus_sod1_pct"] < 5.0
        ),
        "conlon_kcnq2_intron15_raw_sign_reconciled": (
            conlon["junctions"]["chr20:63408536:63413408"]["published_sig"]["ALShigh"] < 0.0
            and conlon["junctions"]["chr20:63408536:63413408"]["raw_groups"]["ALShigh"]["raw_dpsi_case_minus_pure_ctl"] > 0.0
        ),
        "yadav_canonical_mn_positive_controls_pass": (
            yadav["n_cells_matched"] == 55289
            and yadav["genes"]["STMN2"]["motoneurons_cpm"] > 2000.0
            and yadav["genes"]["CHAT"]["motoneurons_cpm"] > 5.0
        ),
        "trautwig_canonical_csf_controls_pass": (
            trautwig["dia_anova"]["CHIT1"]["Pr(>F)"] < 1e-4
            and trautwig["dia_anova"]["NEFL"]["Pr(>F)"] < 1e-3
            and trautwig["dia_anova"]["ROCK2"]["Pr(>F)"] > 0.50
        ),
    }
    controls_passed = all(non_emp_controls.values())
    bench_passed = all(bench_checks.values())
    controls_checks = {**non_emp_controls, **bench_checks}

    payload: dict[str, Any] = {
        "analysis_run_id": "RUN-P4-052",
        "release_tag": "v2.19.4",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_passed,
        "published_benchmark_passed": bench_passed,
        "non_empirical_controls": non_emp_controls,
        "published_benchmarks": bench_checks,
        "datasets_sha256": ds_shas,
        "datasets_tiers": ds_tiers,
        "conlon_2018_audit": {
            "n_samples_matched": conlon["n_samples_matched"],
            "group_counts": conlon["group_counts"],
            "internal_k_samples": conlon["internal_k_samples"],
            "n_ratio_junctions": conlon["n_ratio_junctions"],
            "n_sig_junctions_total": conlon["n_sig_junctions_total"],
            "n_sig_missing_from_ratios": conlon["n_sig_missing_from_ratios"],
            "sign_audit": conlon["sign_audit"],
            "kcnq2_intron15_reconciliation": conlon["junctions"]["chr20:63408536:63413408"],
        },
        "gnomad_v41_constraints": gnomad_out,
        "trautwig_2025_csf": trautwig,
        "yadav_2023_spinal": yadav,
        "pkpd_bounds": pkpd,
        "registry_parity": {
            "lock_schema_version": lock.get("schema_version"),
            "n_pmids": len(lock.get("pmids", {})),
            "n_dois": len(lock.get("dois", {})),
            "n_ncts": len(lock.get("ncts", {})),
            "n_ctgov_ledger_rows": len(ct_by_id),
            "n_intl_trials": len(intl_by_id),
            "n_dual_registered_pairs": n_dual,
            "n_total_registry_records": len(ct_by_id) + len(intl_by_id),
            "n_unique_clinical_protocols": len(ct_by_id) + len(intl_by_id) - n_dual,
        },
        "contradictions_and_exclusions": build_adversarial_ledger(
            adjusted_nulls=[
                "Zero standalone EALS-063+ admissions across ROCK1/ROCK2, PDE4B/PDE4D/MIF, ABL1/ABL2, and Conlon splicing (all fail genome-wide human ALS genetic causality in Hop 2026 and carry constraint, vascular/GI/neurodevelopmental safety, or unresolved polarity barriers).",
                "Trautwig 2025 multicenter DIA CSF ROCK2 is null (Pr(>F)=0.937) and MIF ALS-Control is null (p=0.309 vs TMT Sporadic-Control p=0.00061); Bye 2025 sALS iPSC-MN screen shows Fasudil null (#39/107, +0.368d, p=0.209), Ibudilast null (#58/107, +0.113d, p=0.683), and Bosutinib strongly toxic (#106/107, -4.632d, p=2.95e-8).",
                "Oral ROCK2 inhibitor belumosudil (REZUROCK NDA214783; P-gp efflux, clinical P-gp/BCRP/OATP1B1 DDI inhibition, equilibrium-dialysis fu,p=0.000203 yielding plasma Cmax,u=1.072 nM vs <=5.28 nM at label 99.9% HSA) fails unbound CNS target engagement (FALSIFIED_PK_SAFETY).",
            ],
            opposite_or_companion_arms=[
                "Conlon 2018 (DS_GSE116622_CONLON) published sig.junctions.padj01 inverts ALShigh, ALSlow, and C9 (Ref minus Case) against concordant FTD (FTD minus Ref) via LeafCutter alphabetical factor ordering, fabricating spurious ALS-vs-FTD polarity inversions unless re-oriented via load_conlon2018_leafcutter().",
                "ABL2 acute iNeuron CRISPRi survival rescue (Tian 2021 WTc11 P=0.0134 hc=1, weakening in NCRM5 P=0.0887 hc=0) opposes Hop 2026 singleton high-impact PTV burden (OR=2.85) and Koleske Arg-/- dendritic/synaptic maturation failure (PMID:27335408); Spillman 2026 C9FTD shows opposite-sign ABL1 homogenate (+0.828, q=0.0272) vs ABL2 synaptosome (-0.349, p=0.031) and PDE4B synaptosome (-0.453) vs homogenate (+0.359).",
                "Intracellular MIF acts as a protective SOD1-misfolding chaperone (PMID:38703766) opposing extracellular CD74/CXCR4 pro-inflammatory signaling (PDB 3IJG PMID:20534506).",
            ],
            unmeasured_denominators=[
                "Active pivotal COMBAT-ALS (NCT04057898, ibudilast) and GALNERAN-KI (NCT07321860, galunisertib plus nerandomilast; zero measured human CSF Kp,uu), randomized placebo-controlled ALS bosutinib (iDReAM NCT04744532 / jRCT2051220002 lacked internal placebo and ALS CSF PK), and CNS-penetrant non-P-gp ROCK2-selective inhibition remain strictly UNPROVEN_UNTESTED.",
            ],
            status_downgrades=[
                "All 62 portfolio hypotheses stay unchanged (0 admissions, 0 tier/rank/verdict shifts, 0 diffs on all 10 pre-living frozen historical CSVs); zero prior public ExploreALS updates (UPD-2026-12-12-05, UPD-2026-12-14-05, UPD-2026-12-19-09) were inverted by Conlon 2018.",
            ],
            confounding_notes=[
                "Conlon 2018 pooled Control (n=6) plus SOD1 (n=5) as its LeafCutter reference (raising |r| to 0.965-0.990 and dropping FTD opposite-sign residual from 7.80% to 4.58%), includes 2 internal-k reference libraries (EC22-internal-k, EC34-internal-k; n=77 vs PMC n=75), and has 604 sig.junctions rows absent from DS_leafcutter.ratios. REAL (NCT05218668) CT.gov status lags published n=62 (PMID:42372734), and GALNERAN-KI (NCT07321860) officialTitle states Double-Blind Phase 2a while structured CT.gov masking encodes SINGLE (PARTICIPANT) Phase 2/3. Zero third-party AlphaFold Kinome score files or derivative prediction payloads are redistributed in RUN-P4-052 or public ExploreALS artifacts.",
            ],
        ),
    }

    raw_txt = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False)
    assert not PLAIN_OLIGO_RE.search(raw_txt) and not GAPPED_OLIGO_RE.search(raw_txt), "Biosecurity sequence guard failed!"
    assert controls_passed, f"RUN-P4-052 controls failed: {controls_checks}"
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/53b_v2194_conlon_rock_pde4_abl_guardrails_eval.py",
        controls_passed=controls_passed,
        controls_summary=controls_checks,
    )
    print(
        f"PASS 53b_v2194_conlon_rock_pde4_abl_guardrails_eval: controls_passed={controls_passed}, "
        f"datasets={len(ds_shas)}/4 Tier-A, conlon_77={conlon['n_samples_matched']}, "
        f"trials={len(ct_by_id)}+{len(intl_by_id)}={len(ct_by_id)+len(intl_by_id)} "
        f"({len(ct_by_id)+len(intl_by_id)-n_dual} unique) -> {OUT_FP.name}"
    )


if __name__ == "__main__":
    main()
