"""Idempotently register ExploreALS v2.12.4 Living Research Log updates (UPD-2026-12-14-10..13) and RUN-P4-033."""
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

from _living_v2124_updates_specs import RUN_P4_033_ROW, V2124_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import verify_analysis_run_datasets_fk, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)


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
            assert not EMDASH_RE.search(str(v)), f"{uid}.{k} contains disallowed em-dash"
            assert "/100" not in str(v), f"{uid}.{k} contains disallowed '/100' literal"
            assert "->" not in str(v), f"{uid}.{k} contains disallowed '->' literal"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def main() -> None:
    _assert_option_c_atomicity(V2124_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 12, 4), f"Expected citation lock >= 2.12.4, got {cite_obj.get('schema_version')}"
    for pid in (
        "16307917", "16928866", "25799991", "26679998", "30166313", "32710818", "33082318",
        "33872507", "37532939", "39747662", "39806097", "40147578", "41364765", "42665659",
    ):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"
    for nct in ("NCT04562831", "NCT04722991", "NCT06402123", "NCT06961344", "NCT07364513"):
        assert nct in cite_obj.get("ncts", {}), f"Missing locked {nct}"

    r33_fp = OUT_DIR / "run_p4_033_v2124_primary_hygiene_and_crosstalk_eval.json"
    assert r33_fp.is_file(), f"Missing RUN-P4-033 JSON: {r33_fp}"
    r33_bytes = r33_fp.read_bytes()
    assert b"\r\n" not in r33_bytes, "RUN-P4-033 JSON must be LF-only"
    r33_obj = json.loads(r33_bytes.decode("utf-8"))
    assert r33_obj.get("controls_passed") is True and r33_obj.get("published_benchmark_passed") is True

    _, dm_rows = _read_csv(REG_DIR / "datasets_manifest.csv")
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_033_ROW], {r["dataset_id"] for r in dm_rows})
    assert not ds_fk_errs, f"RUN-P4-033 failed datasets_used FK check: {ds_fk_errs}"

    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-033"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r33 = {col: deaudit_prose(RUN_P4_033_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-032"}]
    gen_ts = str(r33_obj.get("generated_utc", "")).strip()
    cands = [r33["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r33["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r33)
    _write_csv(ar_fp, ar_cols, ar_rows)

    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2124_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in reversed(V2124_LIVING_UPDATES):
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
        f"PASS 34_register_living_intake_v2124: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
