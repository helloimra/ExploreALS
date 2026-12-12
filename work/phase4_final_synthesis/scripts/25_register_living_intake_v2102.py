"""Idempotently register ExploreALS v2.10.2 Living Research Log update (UPD-2026-12-12-09),
RUN-P4-024, refreshed active EALS-054/055 (L02/L03) Dargan GSE299341 records, and updated
RUN-P4-006 SHA-256 anchors on EV-LIV-004/005/006.

Strictly preserves all 58 hypotheses (zero tier, rank, verdict, or hurdle changes) and all frozen
historical ledgers (evidence_ledger.csv, candidate_decisions.csv, candidate_intake_ledger.csv,
phase3b_denovo_*.csv, living_evidence_candidate_evidence.csv, and prior rows of living_evidence_updates.csv).
"""
from __future__ import annotations

import csv
import hashlib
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

from _living_intake_v15_specs import LIVING_CANDIDATE_L02, LIVING_CANDIDATE_L03  # noqa: E402
from _living_v2102_updates_specs import RUN_P4_024_ROW, V2102_LIVING_UPDATES  # noqa: E402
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
    _assert_option_c_atomicity(V2102_LIVING_UPDATES)

    # 1. Verify citation lock >= 2.10.2 and all 3 net-new + 3 legacy DOI-backfilled PMIDs
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 10, 2), f"Expected citation lock >= 2.10.2, got {cite_obj.get('schema_version')}"
    req_pmids = {"22900096", "35197628", "37646115", "40737092", "41398473", "41996350"}
    missing_p = req_pmids - set(cite_obj.get("pmids", {}).keys())
    assert not missing_p, f"Missing locked v2.10.2 PMIDs: {sorted(missing_p)}"
    for pid in sorted(req_pmids):
        assert str(cite_obj["pmids"][pid].get("doi") or "").strip(), f"PMID:{pid} missing verified DOI in lock"

    # 2. Verify RUN-P4-024 and refreshed hardened RUN-P4-006 outputs
    r24_fp = OUT_DIR / "run_p4_024_v2102_dargan_compartment_and_offportfolio_eval.json"
    assert r24_fp.is_file(), f"Missing RUN-P4-024 JSON: {r24_fp}"
    r24_obj = json.loads(r24_fp.read_text(encoding="utf-8"))
    assert r24_obj.get("controls_passed") is True and r24_obj.get("published_benchmark_passed") is True

    r06_fp = OUT_DIR / "run_p4_006_living_nadsyn1_cyfip2_eval.json"
    assert r06_fp.is_file(), f"Missing RUN-P4-006 JSON: {r06_fp}"
    r06_bytes = r06_fp.read_bytes()
    assert b"\r\n" not in r06_bytes, "RUN-P4-006 JSON must be LF-only"
    r06_obj = json.loads(r06_bytes.decode("utf-8"))
    pc = r06_obj["pack_c_multi_cohort_replication_and_crosslinks"]
    assert pc["dargan_keuss2025_neurite"]["NADSYN1"]["n_ctrl"] == 5, "RUN-P4-006 Dargan neurite not hardened (n_ctrl != 5)"
    assert pc["dargan_keuss2025_soma"]["NADSYN1"]["n_case"] == 4, "RUN-P4-006 Dargan soma not hardened (n_case != 4)"
    assert pc["dargan_keuss2025_soma"]["NADSYN1"]["diff"] > 0.45, "RUN-P4-006 NADSYN1 soma diff expected > +0.45"
    r06_sha = hashlib.sha256(r06_bytes).hexdigest()

    # 3. Sync EV-LIV-004, EV-LIV-005, EV-LIV-006 sha64 in registries/statistical_models_and_contrasts.csv
    smc_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    smc_cols, smc_rows = _read_csv(smc_fp)
    sha_updated = 0
    for r in smc_rows:
        if r["evidence_id"] in {"EV-LIV-004", "EV-LIV-005", "EV-LIV-006"}:
            assert r["anchor_relpath"] == "work/phase4_final_synthesis/outputs/run_p4_006_living_nadsyn1_cyfip2_eval.json"
            r["sha64"] = r06_sha
            sha_updated += 1
    assert sha_updated == 3, f"Expected 3 EV-LIV contrast SHA-256 updates, got {sha_updated}"
    _write_csv(smc_fp, smc_cols, smc_rows)

    # 4. Sync active L02 (NADSYN1) & L03 (CYFIP2) Dargan fields in registries/living_evidence_candidates.csv
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    lc_cols, lc_rows = _read_csv(lc_fp)
    spec_map = {"L02": LIVING_CANDIDATE_L02, "L03": LIVING_CANDIDATE_L03}
    lc_updated = 0
    for r in lc_rows:
        lid = r["living_id"]
        if lid in spec_map:
            r["factual_justification"] = spec_map[lid]["factual_justification"]
            r["discriminating_next_test"] = spec_map[lid]["discriminating_next_test"]
            lc_updated += 1
    assert lc_updated == 2, f"Expected 2 living candidate updates (L02/L03), got {lc_updated}"
    _write_csv(lc_fp, lc_cols, lc_rows)

    # 5. Upsert RUN-P4-024 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-024"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r24 = {col: deaudit_prose(RUN_P4_024_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-023"}]
    if p_ts:
        r24["run_timestamp_utc"] = max([r24["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r24)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 6. Upsert UPD-2026-12-12-09 cleanly in living_evidence_updates.csv (prior 110 rows zero-diff)
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2102_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V2102_LIVING_UPDATES):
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

    print(
        f"PASS 25_register_living_intake_v2102: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"sha_updated={sha_updated} ({r06_sha[:12]}), lc_updated={lc_updated}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}"
    )


if __name__ == "__main__":
    main()
