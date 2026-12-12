"""Idempotently register ExploreALS v2.10.1 Living Research Log update (UPD-2026-12-12-08),
RUN-P4-023, MIROCALS overlap wiring (EV-B6-046/047 -> OVL_MIROCALS_N220), and exact primary-data
se_or_ci95 uncertainty backfill (78 rows -> 100/214 populated; 83/113 primary frequentist; EV-B3-020 normalized).

Strictly preserves all 58 hypotheses (zero tier, rank, verdict, or hurdle changes) and all frozen
historical ledgers (evidence_ledger.csv, candidate_decisions.csv, candidate_intake_ledger.csv,
phase3b_denovo_*.csv) with zero frozen-ledger diffs."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
REG_DIR = ROOT / "registries"
SCHEMA_DIR = ROOT / "schemas"
SCRIPTS_DIR = ROOT / "scripts"
OUT_DIR = ROOT / "work" / "phase4_final_synthesis" / "outputs"
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (SCRIPT_DIR, SCRIPTS_DIR, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _living_v2101_updates_specs import RUN_P4_023_ROW, V2101_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)


def _read_csv(fp: Path) -> tuple[list[str], list[dict[str, str]]]:
    with fp.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def _write_csv(fp: Path, cols: list[str], rows: list[dict[str, str]]) -> None:
    with fp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)


def _assert_option_c_atomicity(updates: list[dict[str, str]]) -> None:
    for u in updates:
        uid = u["update_id"]
        h_words = len(u["headline"].split())
        d_words = len(u["decision_impact"].split())
        e_words = len(u["new_evidence_or_revision"].split())
        assert 1 <= h_words <= 14, f"{uid} headline word count {h_words} > 14"
        assert 1 <= d_words <= 50, f"{uid} decision_impact word count {d_words} > 50"
        assert e_words <= 260, f"{uid} new_evidence_or_revision word count {e_words} > 260"
        assert "(3)" not in u["new_evidence_or_revision"], f"{uid} exceeds 2 sub-points"
        for k, v in u.items():
            assert not EMDASH_RE.search(str(v)), f"{uid}.{k} contains disallowed em-dash"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def main() -> None:
    _assert_option_c_atomicity(V2101_LIVING_UPDATES)

    # 1. Verify citation lock >= 2.10.1 and all 17 net-new PMIDs locked
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 10, 1), f"Expected citation lock >= 2.10.1, got {cite_obj.get('schema_version')}"
    req_pmids = {
        "8105377", "20926649", "33628204", "34092791", "34543184", "36989373",
        "37488208", "37698628", "38355792", "38868956", "40210837", "40707625",
        "40753166", "41044342", "41807755", "42343570", "42404435",
    }
    missing_p = req_pmids - set(cite_obj.get("pmids", {}).keys())
    assert not missing_p, f"Missing locked v2.10.1 PMIDs: {sorted(missing_p)}"

    # 2. Verify exported 53-row calibration benchmark exists in public outputs
    cal_fp = OUT_DIR / "phase3_calibration_53_benchmark.csv"
    assert cal_fp.is_file(), f"Missing public calibration benchmark: {cal_fp}"

    # 3. Apply AUD-B2 (MIROCALS overlap foreign key) & AUD-B4 (exact primary SE/95% CI rows + EV-B3-020 normalization)
    #    idempotently to registries/statistical_models_and_contrasts.csv
    bf_fp = OUT_DIR / "v2101_verified_se_ci_backfill.json"
    assert bf_fp.is_file(), f"Missing se_or_ci95 backfill manifest: {bf_fp}"
    bf_obj = json.loads(bf_fp.read_text(encoding="utf-8"))
    bf_map = bf_obj.get("backfill_by_evidence_id", {})
    norm_map = bf_obj.get("normalized_existing_se_or_ci95", {})

    smc_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    smc_cols, smc_rows = _read_csv(smc_fp)
    miro_fixed = 0
    ci_filled = 0
    ci_normed = 0
    for r in smc_rows:
        eid = r["evidence_id"]
        if eid == "EV-B1-002":
            r["anchor_type"] = "STAGED_DATASET"
            r["anchor_relpath"] = "data/genomics_splicing/tdp43_cryptic_sources/Brown2022_41586_2022_4436_MOESM6_ESM.xls"
            r["sha64"] = "818ca84266f79c3204a436cc2c0bcf00ef99b762593a008bee25943d37cb5446"
        if eid in {"EV-B6-046", "EV-B6-047"}:
            r["overlap_group_id"] = "OVL_MIROCALS_N220"
            miro_fixed += 1
        if eid in norm_map and norm_map[eid].get("se_or_ci95"):
            r["se_or_ci95"] = str(norm_map[eid]["se_or_ci95"])
            ci_normed += 1
        if eid in bf_map and bf_map[eid].get("se_or_ci95"):
            r["se_or_ci95"] = str(bf_map[eid]["se_or_ci95"])
            ci_filled += 1
    assert miro_fixed == 2, f"Expected 2 MIROCALS contrast rows updated, got {miro_fixed}"
    assert ci_normed == len(norm_map), f"Expected {len(norm_map)} normalized existing rows, got {ci_normed}"
    _write_csv(smc_fp, smc_cols, smc_rows)

    # 4. Upsert RUN-P4-023 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-023"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r23 = {col: deaudit_prose(RUN_P4_023_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-022"}]
    if p_ts:
        r23["run_timestamp_utc"] = max([r23["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r23)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 5. Upsert UPD-2026-12-12-08 cleanly in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2101_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V2101_LIVING_UPDATES):
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        for pk in (
            "decision_impact",
            "headline",
            "prior_state_or_assumption",
            "new_evidence_or_revision",
            "portfolio_and_gate_consequence",
        ):
            u[pk] = sanitize_active_csv_prose(
                translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026"
            )
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    n_ci_tot = sum(bool(r["se_or_ci95"].strip()) for r in smc_rows)
    n_ci_prim = sum(
        r["inference_class"] == "PRIMARY_FREQUENTIST_RECOMPUTE" and bool(r["se_or_ci95"].strip())
        for r in smc_rows
    )
    print(
        f"PASS 24_register_living_intake_v2101: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"mirocals_ovl_fixed={miro_fixed}, ci_backfilled={ci_filled} (total={n_ci_tot}/{len(smc_rows)}, "
        f"primary_freq={n_ci_prim}), lock_version={cite_obj['schema_version']}, "
        f"pmids={len(cite_obj.get('pmids', {}))}, dois={len(cite_obj.get('dois', {}))}"
    )


if __name__ == "__main__":
    main()
