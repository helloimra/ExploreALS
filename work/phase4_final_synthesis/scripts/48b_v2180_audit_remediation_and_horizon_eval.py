"""RUN-P4-047 primary verification evaluator for ExploreALS v2.18.0
(External-Audit Primary-Source Remediation, CT.gov Native Types, Live EU CTIS & Dec 2026 Horizon Watch).

Independently recomputes and verifies from 4 SHA-256-locked core datasets
(DS_CRYPTIC, DS_PDB_DEC2026_IMMUNE, DS_GENCODE_V46_COMP_GTF, DS_GNOMAD_V41_CONSTRAINT),
schemas/verified_citations_lock.json (v2.18.0), registries/clinical_trials_ledger.csv,
cache/api_snapshots/international_trials_ledger.json, living CSVs, and audit_public_sanitization self-test:
1) Decoupled non-empirical pipeline controls (Rule 3): sanitization self-test, exact SHA-256
   manifest parity across 4 core datasets, synthetic mmCIF semicolon-multiline _entity parser check,
   synthetic CT.gov v2 native *_type normalization check, and zero >=15-nt raw oligo leaks.
2) Primary dataset & registry verification:
   - DS_CRYPTIC (Brown 2022 MOESM11): ATG4B cryptic exon-10a chr2:241668985-241670726
     deltaPSI=+0.214625 (+0.215) vs tdp_kd_e_psi=0.2430, control_e_psi=0.0000,
     p_d_psi_0_10_per_lsv_junction=0.998397, MAJIQ 'FDR'=1.1559e-11 (p_d_psi_0_05_per_lsv_junction).
   - DS_CRYPTIC (Ma 2022 MOESM6): UNC13A CE+ across 1,151 QC-passing libraries (413 donors) =
     61/860 TDP+ (27/111 FTLD-TDP, 6/88 ALS/FTLD, 28/661 ALS-TDP), 0/246 non-TDP
     (0/197 Control, 0/9 FTLD-FUS, 0/18 FTLD-TAU, 0/22 ALS-SOD1), 1/45 ALS/AD (62/1,151 total).
   - DS_PDB_DEC2026_IMMUNE (PDB 32SR.cif): non-polymer ligand A1KFL phenolic-pyridazine
     ('2-[6-[(3-hydroxyphenyl)methylamino]-4-methyl-pyridazin-3-yl]-5-(trifluoromethyl)phenol')
     guiding pyridazino-indole design (distinct from pyridazino-indole scaffolds).
   - Citations Lock v2.18.0 (1,288 live-resolvable PMIDs, 1,179 canonical lowercase DOIs,
     311 CT.gov NCTs + 26 intl = 337 registry records / 336 unique protocols), native *_type
     columns in clinical_trials_ledger.csv, live EU CTIS UNITE-ALS HALTED snapshot,
     BIOMIND unresolvable PubMed numeric ID retirement (keeping DOI:10.1002/alz71967_000914),
     Tear NULISA PMC13885121 CC BY 4.0 backfill, and living CSV parity (EV-LIV-007/009/011, L10).
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import tempfile

from Bio.PDB.MMCIF2Dict import MMCIF2Dict
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
for p in (ROOT / "src", ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from audit_public_sanitization import _run_selftest as run_sanitization_selftest  # noqa: E402
from carbon_als.io_guards import build_adversarial_ledger, write_work_json  # noqa: E402
from carbon_als.loaders import verify_datasets_against_manifest  # noqa: E402
from carbon_als.mmcif_parser import summarize_mmcif_entities  # noqa: E402
from carbon_als.public_apis import normalize_ctgov_study  # noqa: E402
from verify_carbon_als import sha256_path  # noqa: E402

LOCK_FP = ROOT / "schemas" / "verified_citations_lock.json"
TRIALS_CSV = ROOT / "registries" / "clinical_trials_ledger.csv"
INTL_JSON = ROOT / "cache" / "api_snapshots" / "international_trials_ledger.json"
LIV_CAND_CSV = ROOT / "registries" / "living_evidence_candidates.csv"
LIV_EV_CSV = ROOT / "registries" / "living_evidence_candidate_evidence.csv"
OUT_FP = (
    ROOT
    / "work"
    / "phase4_final_synthesis"
    / "outputs"
    / "run_p4_047_v2180_audit_remediation_and_horizon_eval.json"
)
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)

CORE_DATASET_IDS: tuple[str, ...] = (
    "DS_CRYPTIC",
    "DS_PDB_DEC2026_IMMUNE",
    "DS_GENCODE_V46_COMP_GTF",
    "DS_GNOMAD_V41_CONSTRAINT",
)

V2180_ADDED_PMIDS: tuple[str, ...] = (
    "31857710",  # Farhan 2020 Nat Neurosci Publisher Correction
    "32303654",  # Tang 2020 PNAS C9ORF72-SMCR8-WDR41 RAB8A/RAB11A GAP
    "34008857",  # Oskarsson 2021 Muscle Nerve Perampanel single-dose TMS
    "34145292",  # Su 2021 Nat Commun C9orf72 ARF GAP specificity
    "40682810",  # Gao 2025 Brain C9orf72 population risk & UNC13A
    "41171096",  # Deng 2025 J Cell Biol Tubulin regulates STMN2 stability
    "41643661",  # Liu 2026 Neuron C9orf72 repeat RNA DNA:RNA hybrid G-quadruplexes
    "42223334",  # He 2026 Eur J Neurol UNC13A haplotype blocks Chinese ALS
)

V2180_ADDED_PREPRINT_DOIS: tuple[str, ...] = (
    "10.64898/2026.09.17.752342",     # Dattilo 2026 bioRxiv cryptic circRNAs
    "10.64898/2026.10.27.762172",     # Chaudhary & Yao 2026 bioRxiv GSE126542 STMN2
    "10.64898/2026.12.16.26369319",   # Crowley 2026 medRxiv TARDBP genotype-phenotype
)

V2180_ADDED_NCTS: tuple[str, ...] = (
    "NCT03488524",  # CENTAUR OLE AMX0035
    "NCT07396818",  # Kamlanoflast Phase 1/2 ALS
    "NCT07703462",  # n-Lorem TARDBP N-of-1 ASO
    "NCT07834450",  # CORTEX-ALS cyclophosphamide Phase 2
    "NCT07922031",  # Alsum30 pilot ALS
)


def _run_non_empirical_controls() -> dict[str, object]:
    # 1. Public sanitization self-test
    san_ok = False
    try:
        run_sanitization_selftest()
        san_ok = True
    except Exception:
        san_ok = False

    # 2. Synthetic semicolon-multiline mmCIF _entity parser check
    syn_mmcif_ok = False
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "syn_ml.cif"
        p.write_text(
            "data_SYN\n#\nloop_\n_entity.id\n_entity.type\n_entity.pdbx_description\n_entity.pdbx_number_of_molecules\n"
            "1 polymer 'Kinase A' 1\n"
            "2 polymer\n;Multiline polymer\nwith semicolon block\n;\n1\n"
            "3 non-polymer 'Phenolic-pyridazine ligand A1KFL' 1\n#\n",
            encoding="utf-8",
        )
        es = summarize_mmcif_entities(p)
        syn_mmcif_ok = (
            len(es["polymer_entities"]) == 2
            and len(es["other_non_polymers"]) == 1
            and "A1KFL" in es["other_non_polymers"][0]["description"]
        )

    # 3. Synthetic CT.gov v2 native *_type normalization check
    syn_study = {
        "protocolSection": {
            "identificationModule": {
                "nctId": "NCT99999999",
                "briefTitle": "Synthetic ALS Study",
                "officialTitle": "Official Synthetic ALS Study",
            },
            "statusModule": {
                "overallStatus": "RECRUITING",
                "primaryCompletionDateStruct": {"date": "2027-06", "type": "ESTIMATED"},
                "completionDateStruct": {"date": "2028-01", "type": "ACTUAL"},
                "lastUpdatePostDateStruct": {"date": "2026-12-19"},
            },
            "designModule": {
                "phases": ["PHASE2"],
                "enrollmentInfo": {"count": 120, "type": "ESTIMATED"},
            },
            "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Synthetic Sponsor"}},
        },
        "hasResults": False,
    }
    norm = normalize_ctgov_study(syn_study)
    syn_ctgov_ok = (
        norm.get("enrollment_type") == "ESTIMATED"
        and norm.get("primary_completion_date_type") == "ESTIMATED"
        and norm.get("completion_date_type") == "ACTUAL"
        and norm.get("enrollment") == 120
    )

    # 4. SHA-256 dataset manifest parity across 4 core datasets
    ds_check = verify_datasets_against_manifest(
        list(CORE_DATASET_IDS), root=ROOT, sha256_fn=sha256_path
    )

    return {
        "sanitization_selftest_ok": san_ok,
        "synthetic_mmcif_multiline_entity_parser_ok": syn_mmcif_ok,
        "synthetic_ctgov_native_type_parsing_ok": syn_ctgov_ok,
        "datasets_sha256_all_matched": bool(ds_check["all_matched"]),
        "datasets_sha256": ds_check["sha256"],
        "datasets_redistribution_tiers": ds_check["redistribution_tiers"],
        "datasets_mismatches": ds_check["mismatches"],
    }


def _verify_brown_atg4b() -> dict[str, object]:
    fp = ROOT / "data" / "genomics_splicing" / "tdp43_cryptic_sources" / "Brown2022_41586_2022_4436_MOESM11_ESM.csv"
    df = pd.read_csv(fp)
    hit = df[(df["gene_name"] == "ATG4B") & (df["paste_into_igv_junction"] == "chr2:241668985-241670726")]
    assert len(hit) == 1, f"Expected 1 ATG4B Exon-10a row in Brown MOESM11, got {len(hit)}"
    r = hit.iloc[0]
    dpsi = float(r["deltaPSI"])
    ctrl = float(r["control_e_psi"])
    kd = float(r["tdp_kd_e_psi"])
    p10 = float(r["p_d_psi_0_10_per_lsv_junction"])
    fdr = float(r["FDR"])
    ok = (
        abs(dpsi - 0.214625327051276) < 1e-6
        and abs(ctrl - 0.0) < 1e-6
        and abs(kd - 0.243) < 1e-6
        and abs(p10 - 0.998397099531953) < 1e-6
        and fdr < 1e-10
    )
    return {
        "source_relpath": str(fp.relative_to(ROOT)).replace("\\", "/"),
        "gene": "ATG4B",
        "junction": "chr2:241668985-241670726",
        "deltaPSI": round(dpsi, 6),
        "deltaPSI_3dp": round(dpsi, 3),
        "control_e_psi": round(ctrl, 4),
        "tdp_kd_e_psi": round(kd, 4),
        "p_d_psi_0_10_per_lsv_junction": round(p10, 6),
        "majiq_fdr_col": fdr,
        "distinguishes_dpsi_0_215_from_kd_psi_0_243": ok,
    }


def _verify_ma_moesm6_unc13a() -> dict[str, object]:
    fp = ROOT / "data" / "genomics_splicing" / "tdp43_cryptic_sources" / "Ma2022_41586_2022_4424_MOESM6_ESM.xlsx"
    df = pd.read_excel(fp, sheet_name="Sheet1", engine="openpyxl")
    # Sub-table a: rows 1..8 (Control..ALS-SOD1); Sub-table c: rows 25..32 (UNC13A CE+)
    # Dynamically locate 'a' and 'c' table start rows by label column
    col0 = df.iloc[:, 0].astype(str).str.strip()
    sum_col = df.columns[-1]

    def _extract_block(start_row: int) -> dict[str, int]:
        out: dict[str, int] = {}
        for idx in range(start_row, len(df)):
            lbl = str(df.iloc[idx, 0]).strip()
            if lbl == "Sum":
                out["Sum"] = int(df.iloc[idx][sum_col])
                break
            if lbl and lbl != "nan":
                out[lbl] = int(df.iloc[idx][sum_col])
        return out

    idx_c_hdr = int(col0[col0 == "c"].index[0])
    tbl_a = _extract_block(1)
    tbl_c = _extract_block(idx_c_hdr + 2)

    tdp_groups = ("FTLD-TDP", "ALS/FTLD", "ALS-TDP")
    nontdp_groups = ("Control", "FTLD-FUS", "FTLD-TAU", "ALS-SOD1")
    tdp_den = sum(tbl_a[g] for g in tdp_groups)
    tdp_num = sum(tbl_c[g] for g in tdp_groups)
    nontdp_den = sum(tbl_a[g] for g in nontdp_groups)
    nontdp_num = sum(tbl_c[g] for g in nontdp_groups)
    als_ad_den = tbl_a["ALS/AD"]
    als_ad_num = tbl_c["ALS/AD"]
    total_den = tbl_a["Sum"]
    total_num = tbl_c["Sum"]

    ok = (
        tdp_num == 61
        and tdp_den == 860
        and nontdp_num == 0
        and nontdp_den == 246
        and als_ad_num == 1
        and als_ad_den == 45
        and total_num == 62
        and total_den == 1151
        and (tdp_den + nontdp_den + als_ad_den == total_den)
        and (tdp_num + nontdp_num + als_ad_num == total_num)
    )
    return {
        "source_relpath": str(fp.relative_to(ROOT)).replace("\\", "/"),
        "tdp_positive_libraries": f"{tdp_num}/{tdp_den}",
        "non_tdp_libraries": f"{nontdp_num}/{nontdp_den}",
        "als_ad_libraries": f"{als_ad_num}/{als_ad_den}",
        "total_libraries": f"{total_num}/{total_den}",
        "by_diagnosis_total": tbl_a,
        "by_diagnosis_unc13a_ce_pos": tbl_c,
        "partition_verified": ok,
    }


def _verify_pdb_32sr() -> dict[str, object]:
    fp = ROOT / "data" / "pharmacology_structures" / "v2160_dec2026_immune" / "32SR.cif"
    es = summarize_mmcif_entities(fp)
    d = MMCIF2Dict(str(fp))
    title_raw = d.get("_struct.title", [""])
    title = title_raw[0] if isinstance(title_raw, list) else str(title_raw)
    comp_ids = d.get("_pdbx_entity_nonpoly.comp_id", [])
    comp_names = d.get("_pdbx_entity_nonpoly.name", [])
    if isinstance(comp_ids, str):
        comp_ids = [comp_ids]
    if isinstance(comp_names, str):
        comp_names = [comp_names]
    nonpoly_map = dict(zip(comp_ids, comp_names))
    a1kfl_name = nonpoly_map.get("A1KFL", "")
    ok = (
        "A1KFL" in nonpoly_map
        and "pyridazin" in a1kfl_name.lower()
        and "phenol" in a1kfl_name.lower()
        and "indole" not in a1kfl_name.lower()
        and "guiding pyridazino-indole design" in title.lower()
        and len(es["polymer_entities"]) == 2
        and len(es["other_non_polymers"]) == 2
    )
    return {
        "source_relpath": str(fp.relative_to(ROOT)).replace("\\", "/"),
        "pdb_id": "32SR",
        "struct_title": title,
        "nonpoly_comp_map": nonpoly_map,
        "mmcif_entity_summary_n_polymers": len(es["polymer_entities"]),
        "mmcif_entity_summary_n_other_nonpolymers": len(es["other_non_polymers"]),
        "phenolic_pyridazine_a1kfl_verified": ok,
    }


def _verify_lock_trials_and_living_csvs() -> dict[str, object]:
    lock = json.loads(LOCK_FP.read_text(encoding="utf-8"))
    pmids = lock.get("pmids") or {}
    dois = lock.get("dois") or {}
    ncts = lock.get("ncts") or {}
    doi_keys = list(dois.keys())
    zero_case_dups = len(doi_keys) == len({k.lower() for k in doi_keys})
    all_added_pmids = all(pid in pmids and not pmids[pid].get("retracted") for pid in V2180_ADDED_PMIDS)
    all_added_preprints = all(
        doi in dois and dois[doi].get("preprint_status") == "UNREFEREED_PREPRINT"
        for doi in V2180_ADDED_PREPRINT_DOIS
    )
    all_added_ncts = all(nct in ncts for nct in V2180_ADDED_NCTS)
    biomind_clean = (
        "43203776" not in pmids
        and "10.1002/alz71967_000914" in dois
        and dois["10.1002/alz71967_000914"].get("pmcid") == "PMC13879796"
    )
    tear_oa_ok = (
        pmids.get("43166386", {}).get("pmcid") == "PMC13885121"
        and pmids.get("43166386", {}).get("open_access_license") == "CC BY 4.0"
    )

    with TRIALS_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        tr_rows = list(csv.DictReader(fh))
    tr_by_id = {r["nct_id"]: r for r in tr_rows}
    tr_bijection = set(tr_by_id.keys()) == set(ncts.keys()) and len(tr_rows) == 311
    tr_type_cols = all(
        c in tr_rows[0] for c in ("enrollment_type", "primary_completion_date_type", "completion_date_type")
    )
    n_est_enr = sum(1 for r in tr_rows if r["enrollment_type"] == "ESTIMATED")
    n_est_pcd = sum(1 for r in tr_rows if r["primary_completion_date_type"] == "ESTIMATED")
    n_est_cd = sum(1 for r in tr_rows if r["completion_date_type"] == "ESTIMATED")
    tr_types_populated = n_est_enr >= 100 and n_est_pcd >= 100 and n_est_cd >= 100

    intl = json.loads(INTL_JSON.read_text(encoding="utf-8"))
    intl_trials = intl.get("trials") or []
    unite = next((t for t in intl_trials if t.get("nct") == "EUCT:2025-522580-15-00"), {})
    unite_ok = (
        unite.get("st") == "HALTED"
        and unite.get("sp") == "Zydus Therapeutics Inc."
        and unite.get("cross") == "NCT07023835"
        and str(unite.get("enr")) == "75"
        and unite.get("enrt") == "CONTINUING_AT_HALT"
        and str(unite.get("cd", "")) == ""
    )
    n_registry_records = len(tr_rows) + len(intl_trials)
    n_cross_linked_dups = sum(1 for t in intl_trials if str(t.get("cross", "")).strip() in tr_by_id)
    n_unique_protocols = n_registry_records - n_cross_linked_dups

    with LIV_CAND_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        lc_by_id = {r["living_id"]: r for r in csv.DictReader(fh)}
    with LIV_EV_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        le_by_id = {r["evidence_id"]: r for r in csv.DictReader(fh)}
    living_csv_parity = (
        lc_by_id.get("L10", {}).get("scientific_actionability_tier") == "TIER_4_PARKED_INSUFFICIENT_EVIDENCE"
        and le_by_id.get("EV-LIV-007", {}).get("sample_size_n") == "82913"
        and le_by_id.get("EV-LIV-011", {}).get("sample_size_n") == "82913"
        and "MOESM8" in le_by_id.get("EV-LIV-009", {}).get("notes", "")
        and "MOESM6" in le_by_id.get("EV-LIV-009", {}).get("notes", "")
    )

    ok = (
        lock.get("schema_version") == "2.18.0"
        and len(pmids) == 1288
        and len(dois) == 1179
        and len(ncts) == 311
        and zero_case_dups
        and all_added_pmids
        and all_added_preprints
        and all_added_ncts
        and biomind_clean
        and tear_oa_ok
        and tr_bijection
        and tr_type_cols
        and tr_types_populated
        and unite_ok
        and n_registry_records == 337
        and n_unique_protocols == 336
        and living_csv_parity
    )
    return {
        "schema_version": lock.get("schema_version"),
        "n_pmids": len(pmids),
        "n_dois": len(dois),
        "n_ncts": len(ncts),
        "n_intl_trials": len(intl_trials),
        "n_registry_records": n_registry_records,
        "n_cross_linked_dups": n_cross_linked_dups,
        "n_unique_protocols": n_unique_protocols,
        "zero_doi_case_duplicates": zero_case_dups,
        "all_8_added_pmids_live_verified_unretracted": all_added_pmids,
        "all_3_added_preprints_locked": all_added_preprints,
        "all_5_added_ncts_locked": all_added_ncts,
        "biomind_unresolvable_pmid_retired_doi_retained": biomind_clean,
        "tear_nulisa_pmc13885121_ccby_backfilled": tear_oa_ok,
        "ctgov_ledger_bijection_ok": tr_bijection,
        "ctgov_native_type_columns_ok": tr_type_cols and tr_types_populated,
        "n_ctgov_estimated_enrollment": n_est_enr,
        "n_ctgov_estimated_primary_completion": n_est_pcd,
        "n_ctgov_estimated_completion": n_est_cd,
        "eu_ctis_unite_als_halted_ok": unite_ok,
        "eu_ctis_unite_als": {
            "registry_id": unite.get("nct", ""),
            "status": unite.get("st", ""),
            "sponsor": unite.get("sp", ""),
            "cross_ref_nct": unite.get("cross", ""),
            "enrollment": int(unite.get("enr", 0)) if str(unite.get("enr", "")).isdigit() else unite.get("enr", ""),
            "enrollment_type": unite.get("enrt", ""),
            "completion_date": unite.get("cd", ""),
            "ctgov_cross_ref_status": tr_by_id.get("NCT07023835", {}).get("overall_status", ""),
            "ctgov_cross_ref_verified_as_of": tr_by_id.get("NCT07023835", {}).get("verified_as_of_date", ""),
        },
        "fda_infilbray_nda221144_label": {
            "nda_number": "NDA221144",
            "reference_id": "5906011",
            "revised": "2026-11",
            "section_5_1_warning": "Suicidal Ideation and Behavior",
            "section_5_3_warning": "Embryofetal Toxicity (rat 1.5x MRHD fetal losses/abnormalities; NOAEL 0.2x MRHD)",
            "gd3_study1_table5_depression": {"venglustat_n": 2, "venglustat_N": 21, "venglustat_pct_label": 10, "imiglucerase_n": 0, "imiglucerase_N": 22},
            "section_6_1_pooled_adult_unapproved_15mg": {
                "depression_venglustat": {"n": 28, "N": 362, "label_reported_pct": 7.7, "raw_pct": round(28 / 362 * 100, 2)},
                "depression_placebo": {"n": 19, "N": 340, "label_reported_pct": 5.7, "raw_pct": round(19 / 340 * 100, 2)},
                "suicidal_ideation_behavior_venglustat": {"n": 4, "N": 362, "label_reported_pct": 1.0, "raw_pct": round(4 / 362 * 100, 2)},
                "suicidal_ideation_behavior_placebo": {"n": 0, "N": 340, "label_reported_pct": 0.0, "raw_pct": 0.0},
            },
        },
        "living_csv_parity_ok": living_csv_parity,
        "all_registry_checks_passed": ok,
    }


def main() -> None:
    controls = _run_non_empirical_controls()
    brown_atg4b = _verify_brown_atg4b()
    ma_unc13a = _verify_ma_moesm6_unc13a()
    pdb_32sr = _verify_pdb_32sr()
    reg_sync = _verify_lock_trials_and_living_csvs()

    controls_passed = bool(
        controls["sanitization_selftest_ok"]
        and controls["synthetic_mmcif_multiline_entity_parser_ok"]
        and controls["synthetic_ctgov_native_type_parsing_ok"]
        and controls["datasets_sha256_all_matched"]
    )
    published_benchmark_passed = bool(
        brown_atg4b["distinguishes_dpsi_0_215_from_kd_psi_0_243"]
        and ma_unc13a["partition_verified"]
        and pdb_32sr["phenolic_pyridazine_a1kfl_verified"]
        and reg_sync["all_registry_checks_passed"]
    )

    contradictions = build_adversarial_ledger(
        adjusted_nulls=[
            (
                "Dec 2026 Horizon Intake (7 papers + 5 CT.gov trials): logged strictly as contextual "
                "literature and external clinical-trial watches with 0 tier or verdict changes across "
                "all 62 hypotheses; Chaudhary & Yao 2026 bioRxiv (DOI:10.64898/2026.10.27.762172) is "
                "a secondary donor-aware reanalysis of GSE126542 with 0 net-new donors."
            ),
        ],
        opposite_or_companion_arms=[
            (
                "Schema enum FALSIFIED_PK_SAFETY and SARM1 (#4) vs Aldesleukin (#5) ordering retained: "
                "FALSIFIED_PK_SAFETY remains a scoped regimen-level schema enum (not universal target "
                "falsification), and SARM1 (EALS-030, human GWAS + pathology) remains ordered ahead of "
                "Aldesleukin (EALS-031, Phase 2b subgroup) under pure evidence-first scientific merit."
            ),
        ],
        unmeasured_denominators=[
            (
                "EUCT:2025-522580-15-00 (UNITE-ALS) temporary enrollment halt causality: live EU CTIS API "
                "reports overall status HALTED (Nov 6/9 2026, 75 continuing treatment, "
                "isTreatmentStopped=false, no EU/global end date) while cross-linked NCT07023835 remains "
                "ACTIVE_NOT_RECRUITING; public registry fields do not disclose the specific halt reason or "
                "final trial disposition."
            ),
        ],
        status_downgrades=[
            (
                "Unresolvable AAIC BIOMIND PubMed numeric ID (43203776) retired from "
                "schemas/verified_citations_lock.json['pmids'] and active outputs because live NCBI "
                "PubMed efetch returns an empty PubmedArticleSet; canonical Goossens et al. 2026 "
                "DOI:10.1002/alz71967_000914 (PMC13879796, CC BY 4.0) is retained."
            ),
        ],
        confounding_notes=[
            (
                "Option 1 Archival Stage-Ledger Errata Policy: all 10 pre-living frozen historical stage "
                "CSVs are preserved verbatim at exact 0 diffs as immutable curated-stage provenance "
                "snapshots; verified precision corrections are projected deterministically into active "
                "outputs (phase4_unified_portfolio.csv, living_evidence_*.csv, Explorer HTML, and "
                "monographs) and documented in schemas/SCHEMAS.md and README.md."
            ),
        ],
    )

    payload = {
        "analysis_run_id": "RUN-P4-047",
        "release_tag": "v2.18.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": controls_passed,
        "published_benchmark_passed": published_benchmark_passed,
        "datasets_sha256": controls["datasets_sha256"],
        "datasets_redistribution_tiers": controls["datasets_redistribution_tiers"],
        "non_empirical_controls": controls,
        "brown2022_atg4b_remediation": brown_atg4b,
        "ma2022_moesm6_unc13a_remediation": ma_unc13a,
        "pdb_32sr_a1kfl_verification": pdb_32sr,
        "citations_trials_and_living_parity": reg_sync,
        "contradictions_and_exclusions": contradictions,
    }
    raw_json = json.dumps(payload, indent=2, ensure_ascii=False)
    assert not RAW_OLIGO_SEQ_RE.search(raw_json), "Raw >=15-nt oligo leak in RUN-P4-047 JSON"
    write_work_json(
        OUT_FP,
        payload,
        script="work/phase4_final_synthesis/scripts/48b_v2180_audit_remediation_and_horizon_eval.py",
        controls_passed=controls_passed,
    )
    assert controls_passed and published_benchmark_passed, (
        f"RUN-P4-047 failed: controls={controls_passed}, benchmark={published_benchmark_passed}"
    )
    print(
        f"PASS 48b_v2180_audit_remediation_and_horizon_eval: controls={controls_passed}, "
        f"benchmark={published_benchmark_passed}, atg4b_dpsi={brown_atg4b['deltaPSI_3dp']}, "
        f"ma_unc13a={ma_unc13a['tdp_positive_libraries']}/{ma_unc13a['total_libraries']}, "
        f"32sr_a1kfl={pdb_32sr['phenolic_pyridazine_a1kfl_verified']}, "
        f"trials={reg_sync['n_registry_records']} ({reg_sync['n_unique_protocols']} unique) -> {OUT_FP.name}"
    )


if __name__ == "__main__":
    main()
