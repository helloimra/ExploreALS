"""Idempotently register ExploreALS v2.12.10 Living Research Log entries (UPD-2026-12-16-03..07) and RUN-P4-039."""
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

from _living_v21210_updates_specs import RUN_P4_039_ROW, V21210_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import verify_analysis_run_datasets_fk, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(
    r"\b(?:Campaign\s+STOP[- ]ALS|Wave\s+(?:4[89]|5\d|6[0-2])|Cycle\s+(?:[6-9]|10)|LB-0(?:0[1-9]|1[0-6])|EXT-(?:1\d|2\d))\b",
    re.IGNORECASE,
)


def _read_csv(fp: Path) -> tuple[list[str], list[dict[str, str]]]:
    with fp.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def _write_csv(fp: Path, cols: list[str], rows: list[dict[str, str]]) -> None:
    with fp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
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
            s = str(v)
            assert not EMDASH_RE.search(s), f"{uid}.{k} contains disallowed em-dash"
            assert "/100" not in s, f"{uid}.{k} contains disallowed '/100' literal"
            assert "->" not in s, f"{uid}.{k} contains disallowed '->' literal"
            assert "21 CFR 300.50" not in s, f"{uid}.{k} contains disallowed '21 CFR 300.50'"
            assert not INTERNAL_LEAK_RE.search(s), f"{uid}.{k} contains internal leak token: {INTERNAL_LEAK_RE.findall(s)}"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def main() -> None:
    _assert_option_c_atomicity(V21210_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 12, 10), f"Expected citation lock >= 2.12.10, got {cite_obj.get('schema_version')}"
    for pid in (
        "24240615", "26370502", "26883171", "30728453", "31285604", "31636429",
        "31767681", "32203494", "33044808", "34115105", "36059459", "36163383",
        "36651622", "38429943", "38554107", "39389991", "40343270", "41225259",
        "41486180", "41559416", "41739645", "41787388", "42207242", "42709471",
        "42904859",
    ):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"
    for nct in ("NCT03491462", "NCT03666988", "NCT03945279", "NCT05111249"):
        assert nct in cite_obj.get("ncts", {}), f"Missing locked {nct}"

    r39_fp = OUT_DIR / "run_p4_039_v21210_paralog_trial_peptidomics_splicing_eval.json"
    assert r39_fp.is_file(), f"Missing RUN-P4-039 JSON: {r39_fp}"
    r39_bytes = r39_fp.read_bytes()
    assert b"\r\n" not in r39_bytes, "RUN-P4-039 JSON must be LF-only"
    r39_obj = json.loads(r39_bytes.decode("utf-8"))
    assert r39_obj.get("controls_passed") is True and r39_obj.get("published_benchmark_passed") is True

    _, dm_rows = _read_csv(REG_DIR / "datasets_manifest.csv")
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_039_ROW], {r["dataset_id"] for r in dm_rows})
    assert not ds_fk_errs, f"RUN-P4-039 failed datasets_used FK check: {ds_fk_errs}"

    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-039"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r39 = {col: deaudit_prose(RUN_P4_039_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-038"}]
    gen_ts = str(r39_obj.get("generated_utc", "")).strip()
    cands = [r39["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r39["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r39)
    _write_csv(ar_fp, ar_cols, ar_rows)

    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V21210_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed(V21210_LIVING_UPDATES):
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        for pk in prose_cols:
            u[pk] = sanitize_active_csv_prose(
                translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026"
            )
            for scar in ("aligns and", "with and", ",'s", " () "):
                assert scar not in u[pk], f"Grammar scar {scar!r} in {u['update_id']}.{pk}: {u[pk]!r}"
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    print(
        f"PASS 40_register_living_intake_v21210: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
