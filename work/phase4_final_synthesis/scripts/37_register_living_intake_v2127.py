"""Idempotently register ExploreALS v2.12.7 Living Research Log entry (UPD-2026-12-15-05), RUN-P4-036, and statistical overlap alignment."""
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

from _living_v2127_updates_specs import RUN_P4_036_ROW, V2127_LIVING_UPDATES  # noqa: E402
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
    _assert_option_c_atomicity(V2127_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 12, 6), f"Expected citation lock >= 2.12.6, got {cite_obj.get('schema_version')}"
    assert "10.64898/2026.07.24.740361" in cite_obj.get("dois", {}), "Missing Barretto preprint DOI"
    for pid in ("42551425", "36482247"):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"

    r36_fp = OUT_DIR / "run_p4_036_v2127_barretto_visium_projection_audit.json"
    assert r36_fp.is_file(), f"Missing RUN-P4-036 JSON: {r36_fp}"
    r36_bytes = r36_fp.read_bytes()
    assert b"\r\n" not in r36_bytes, "RUN-P4-036 JSON must be LF-only"
    r36_obj = json.loads(r36_bytes.decode("utf-8"))
    assert r36_obj.get("controls_passed") is True and r36_obj.get("published_benchmark_passed") is True

    _, dm_rows = _read_csv(REG_DIR / "datasets_manifest.csv")
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_036_ROW], {r["dataset_id"] for r in dm_rows})
    assert not ds_fk_errs, f"RUN-P4-036 failed datasets_used FK check: {ds_fk_errs}"

    # 1. Idempotently align EV-LIV-005 and EV-LIV-008 in active statistical_models_and_contrasts.csv
    st_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    st_cols, st_rows = _read_csv(st_fp)
    aligned = 0
    for row in st_rows:
        eid = row.get("evidence_id", "")
        if eid == "EV-LIV-005":
            row["exact_contrast"] = row["exact_contrast"].replace(
                "NYGC GSE330224 lumbar spinal cord Visium ventral horn CYFIP2",
                "Barretto GSE330224 lumbar spinal cord Visium ventral horn CYFIP2",
            )
            row["overlap_group_id"] = "OVL_BARRETTO_LSC_MTC"
            aligned += 1
        elif eid == "EV-LIV-008":
            row["overlap_group_id"] = "OVL_BARRETTO_LSC_MTC"
            aligned += 1
    assert aligned == 2, f"Expected 2 Barretto Visium stat rows aligned (EV-LIV-005 & EV-LIV-008), got {aligned}"
    _write_csv(st_fp, st_cols, st_rows)

    # 2. Idempotently register RUN-P4-036 in analysis_runs.csv (strictly monotonic timestamp < RUN-P4-001)
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-036"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r36 = {col: deaudit_prose(RUN_P4_036_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-035"}]
    gen_ts = str(r36_obj.get("generated_utc", "")).strip()
    cands = [r36["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r36["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r36)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 3. Idempotently clean the 7 Barretto-as-NYGC echoes across 5 historical active rows and register UPD-2026-12-15-05
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2127_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    barretto_csv_swaps = (
        ("NYGC Visium lumbar ventral horn (-0.088, p=0.437)", "Barretto Visium lumbar ventral horn (GSE330224, -0.088, p=0.437)"),
        ("NYGC Visium lumbar ventral horn", "Barretto Visium lumbar ventral horn"),
        ("NYGC lumbar Visium ventral horn", "Barretto lumbar Visium ventral horn"),
        ("NYGC GSE330224 lumbar spinal cord Visium", "Barretto GSE330224 lumbar spinal cord Visium"),
        ("in non-overlapping NYGC Visium motor-cortex donors", "in non-overlapping Barretto GSE330224 Visium motor-cortex donors"),
        (
            "in NYGC lumbar spinal microglia (n=18 complete covariates / n=20 total)",
            "in Barretto lumbar spinal microglia (n=18 complete covariates / n=20 total)",
        ),
        ("Barretto 2026 NYGC lumbar motor neurons", "Barretto 2026 lumbar motor neurons"),
        ("Barretto 2026 NYGC lumbar pure microglia", "Barretto 2026 lumbar pure microglia"),
    )
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    hist_echoes_cleaned = 0
    for row in lu_rows:
        for pk in prose_cols:
            val = row.get(pk, "")
            for old_s, new_s in barretto_csv_swaps:
                if old_s in val:
                    hist_echoes_cleaned += val.count(old_s)
                    val = val.replace(old_s, new_s)
            row[pk] = val
    for raw_u in reversed(V2127_LIVING_UPDATES):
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
        f"PASS 37_register_living_intake_v2127: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"stat_aligned={aligned}, hist_echoes_cleaned={hist_echoes_cleaned}, lock_version={cite_obj['schema_version']}"
    )


if __name__ == "__main__":
    main()
