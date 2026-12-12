"""Idempotently apply ExploreALS v2.9.1 Living Research Log updates: RUN-P4-020 and
UPD-2026-12-11-08 through UPD-2026-12-11-10 atop intact v2.9.0 registries with zero mutations to
frozen historical ledgers or the 58-hypothesis portfolio."""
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
SCRIPT_DIR = Path(__file__).resolve().parent
for p in (SCRIPT_DIR, SCRIPTS_DIR, ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _living_v291_updates_specs import RUN_P4_020_ROW, V291_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402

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


def main() -> None:
    _assert_option_c_atomicity(V291_LIVING_UPDATES)

    # 1. Verify schemas/verified_citations_lock.json schema_version >= 2.9.1 and all required PMIDs
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 9, 1), f"Expected citation lock >= 2.9.1, got {cite_obj.get('schema_version')}"
    req_pmids = {
        "43106601", "39964720", "33944777", "36564647", "36814037", "42380237",
        "24744698", "39489288", "32268088", "35974060", "15254019", "26036940",
        "17015445", "28596366", "30237167", "33571455", "2185543", "35197628",
        "38890465", "40067829", "39862884", "40414239", "40414240", "40849137",
        "36129998", "40921788",
    }
    missing = req_pmids - set(cite_obj.get("pmids", {}).keys())
    assert not missing, f"Missing locked PMIDs: {sorted(missing)}"
    req_dois = {"10.1080/21678421.2026.2732361", "10.1016/S1474-4422(24)00517-9"}
    missing_dois = req_dois - set(cite_obj.get("dois", {}).keys())
    assert not missing_dois, f"Missing locked DOIs: {sorted(missing_dois)}"

    # 2. Upsert RUN-P4-020 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-020"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r20 = {col: deaudit_prose(RUN_P4_020_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-019"}]
    if p_ts:
        r20["run_timestamp_utc"] = max([r20["run_timestamp_utc"], *p_ts])
    ar_rows.insert(idx_p4, r20)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 3. Upsert UPD-2026-12-11-08 & UPD-2026-12-11-09 cleanly in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V291_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for raw_u in V291_LIVING_UPDATES:
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        for pk in ("decision_impact", "headline", "prior_state_or_assumption", "new_evidence_or_revision", "portfolio_and_gate_consequence"):
            u[pk] = sanitize_active_csv_prose(translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026")
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    print(
        f"PASS 21_register_living_intake_v291: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, ncts={len(cite_obj.get('ncts', {}))}, "
        f"pmids={len(cite_obj.get('pmids', {}))}, dois={len(cite_obj.get('dois', {}))}"
    )


if __name__ == "__main__":
    main()
