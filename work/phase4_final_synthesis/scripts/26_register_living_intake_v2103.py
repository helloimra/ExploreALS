"""Idempotently register ExploreALS v2.10.3 Living Research Log update (UPD-2026-12-13-01) and RUN-P4-025.

Strictly preserves all 58 hypotheses (zero tier, rank, verdict, or hurdle changes) and all frozen
historical ledgers (evidence_ledger.csv, candidate_decisions.csv, candidate_intake_ledger.csv,
phase3b_denovo_*.csv, living_evidence_candidates.csv, living_evidence_candidate_evidence.csv,
statistical_models_and_contrasts.csv, and all 111 prior rows of living_evidence_updates.csv).
"""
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

from _living_v2103_updates_specs import RUN_P4_025_ROW, V2103_LIVING_UPDATES  # noqa: E402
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
    _assert_option_c_atomicity(V2103_LIVING_UPDATES)

    # 1. Verify citation lock >= 2.10.3 and all 16 net-new + 1 existing verified PMIDs
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 10, 3), f"Expected citation lock >= 2.10.3, got {cite_obj.get('schema_version')}"
    req_pmids = {
        "20007902", "23468993", "29460776", "29773756", "30320556", "30528255",
        "31080111", "31471201", "37200039", "38260655", "38661532", "38767908",
        "39863573", "41044342", "41831802", "42095090", "42434198",
    }
    missing_p = req_pmids - set(cite_obj.get("pmids", {}).keys())
    assert not missing_p, f"Missing locked v2.10.3 PMIDs: {sorted(missing_p)}"
    for pid in sorted(req_pmids):
        assert str(cite_obj["pmids"][pid].get("doi") or "").strip(), f"PMID:{pid} missing verified DOI in lock"

    # 2. Verify RUN-P4-025 output JSON
    r25_fp = OUT_DIR / "run_p4_025_v2103_motor_unit_resilience_eval.json"
    assert r25_fp.is_file(), f"Missing RUN-P4-025 JSON: {r25_fp}"
    r25_bytes = r25_fp.read_bytes()
    assert b"\r\n" not in r25_bytes, "RUN-P4-025 JSON must be LF-only"
    r25_obj = json.loads(r25_bytes.decode("utf-8"))
    assert r25_obj.get("controls_passed") is True and r25_obj.get("published_benchmark_passed") is True

    # 3. Upsert RUN-P4-025 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-025"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r25 = {col: deaudit_prose(RUN_P4_025_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-024"}]
    if p_ts:
        r25["run_timestamp_utc"] = max([r25["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r25)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 4. Upsert UPD-2026-12-13-01 cleanly in living_evidence_updates.csv (prior 111 rows zero-diff)
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2103_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V2103_LIVING_UPDATES):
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
        f"PASS 26_register_living_intake_v2103: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}"
    )


if __name__ == "__main__":
    main()
