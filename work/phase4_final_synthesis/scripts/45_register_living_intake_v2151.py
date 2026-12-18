"""Idempotently register ExploreALS v2.15.1 Living Research Log entries (UPD-2026-12-18-01..03),
targeted errata/upgrades on UPD-2026-12-14-13 and UPD-2026-12-04-03, and RUN-P4-044.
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

from _living_v2151_updates_specs import (  # noqa: E402
    RUN_P4_044_ROW,
    V2151_ERRATA_PATCHES,
    V2151_LIVING_UPDATES,
)
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import verify_analysis_run_datasets_fk, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(
    r"\b(?:Wave\s+[123]|Wave\s+2\.5|CP-[0-3]|Campaign\s+STOP[- ]ALS|STOP[- ]ALS|LB-\d+|W\d{2,3}|EXT-\d+|Serendipity|whitespace|EXP_0a|kill[- ]switch)\b",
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
            assert not INTERNAL_LEAK_RE.search(s), f"{uid}.{k} contains internal leak token: {INTERNAL_LEAK_RE.findall(s)}"
        gate_errs = verify_option_c_atomic_update(u)
        assert not gate_errs, f"{uid} failed verify_option_c_atomic_update: {gate_errs}"


def main() -> None:
    _assert_option_c_atomicity([*V2151_ERRATA_PATCHES, *V2151_LIVING_UPDATES])

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 15, 1), f"Expected citation lock >= 2.15.1, got {cite_obj.get('schema_version')}"
    for pid in ("23910461", "32821252", "38467937", "39862880", "40454347", "42649293", "43150395"):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"
    for nct in (
        "NCT02906020", "NCT03235752", "NCT03523728", "NCT04221451",
        "NCT04963270", "NCT05206773", "NCT05222906", "NCT06411912",
    ):
        assert nct in cite_obj.get("ncts", {}), f"Missing locked {nct}"

    r44_fp = OUT_DIR / "run_p4_044_v2151_csf_proteomics_survivorship_and_safety_eval.json"
    assert r44_fp.is_file(), f"Missing RUN-P4-044 JSON: {r44_fp}"
    r44_bytes = r44_fp.read_bytes()
    assert b"\r\n" not in r44_bytes, "RUN-P4-044 JSON must be LF-only"
    r44_obj = json.loads(r44_bytes.decode("utf-8"))
    assert r44_obj.get("controls_passed") is True and r44_obj.get("published_benchmark_passed") is True

    _, dm_rows = _read_csv(REG_DIR / "datasets_manifest.csv")
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_044_ROW], {r["dataset_id"] for r in dm_rows})
    assert not ds_fk_errs, f"RUN-P4-044 failed datasets_used FK check: {ds_fk_errs}"

    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-044"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r44 = {col: deaudit_prose(RUN_P4_044_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-043"}]
    gen_ts = str(r44_obj.get("generated_utc", "")).strip()
    cands = [r44["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r44["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r44)
    _write_csv(ar_fp, ar_cols, ar_rows)

    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    replace_uids = {u["update_id"] for u in (*V2151_ERRATA_PATCHES, *V2151_LIVING_UPDATES)}
    lu_rows = [r for r in lu_rows if r["update_id"] not in replace_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed([*V2151_ERRATA_PATCHES, *V2151_LIVING_UPDATES]):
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
        f"PASS 45_register_living_intake_v2151: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"errata={len(V2151_ERRATA_PATCHES)}, new_upds={len(V2151_LIVING_UPDATES)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
