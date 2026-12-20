"""Idempotently register ExploreALS v2.19.2:
  - RUN-P4-050 in registries/analysis_runs.csv (referencing 7 SHA-256-verified datasets).
  - 4 atomic Living Research Log entries (UPD-2026-12-20-06..09; 177 -> 181 total) in
    registries/living_evidence_updates.csv.
  - Net-new clinical trial NCT00136110 (Piepers 2009 Ann Neurol failed VPA Phase 3 RCT) in
    registries/clinical_trials_ledger.csv (313 -> 314 NCTs; 339 -> 340 registry records).
  - Net-new overlap group OVL_UNC_DUKE_CYTOF_PBMC (22 -> 23 clusters) plus deduplication
    extensions on OVL_OXFORD_AMBROSIA_UK_CSF, OVL_ANSWERALS_IPSC, OVL_NYGC_POSTMORTEM, and
    OVL_MIT_PINEDA_CORTEX in registries/cohort_overlap_map.csv.
  - Strictly preserves zero diffs on all 10 pre-living frozen historical stage CSVs and leaves
    v2.19.0 (RUN-P4-048, UPD-2026-12-20-01..03) and v2.19.1 (RUN-P4-049, UPD-2026-12-20-04..05) intact.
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

from _living_v2192_post_v2191_specs import (  # noqa: E402
    RUN_P4_050_ROW,
    V2192_EXPECTED_ACCESSION_MAP,
    V2192_NEW_OVERLAP_ROW,
    V2192_NEW_TRIAL_ROW,
    V2192_PORTFOLIO_CELL_OVERRIDES,
)
from _living_v2192_updates_specs import V2192_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import verify_analysis_run_datasets_fk, verify_option_c_atomic_update  # noqa: E402

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(
    r"\b(?:Wave\s+[0-5]|CP-[0-5]|Campaign\s+STOP[- ]ALS|STOP[- ]ALS|LB-\d+|EXT-\d+|"
    r"Serendipity|whitespace|EXP_0a|kill[- ]switch|Phase\s+2[5-9]|Bucket\s+1[AB]|Flip[- ]Side|NMD-dark)\b",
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


def _append_once(base: str, marker: str, addition: str) -> str:
    if marker in base:
        return base
    return (base.rstrip() + " " + addition.lstrip()).strip()


def _append_semicolon_once(base: str, token: str) -> str:
    parts = [p.strip() for p in base.split(";") if p.strip()]
    if token not in parts:
        parts.append(token)
    return ";".join(parts)


def main() -> None:
    _assert_option_c_atomicity(V2192_LIVING_UPDATES)
    # Fail-closed accession bijection check for V2192_PORTFOLIO_CELL_OVERRIDES
    assert set(V2192_PORTFOLIO_CELL_OVERRIDES.keys()) == set(V2192_EXPECTED_ACCESSION_MAP.keys()), (
        "V2192_PORTFOLIO_CELL_OVERRIDES keys diverged from V2192_EXPECTED_ACCESSION_MAP"
    )
    for lid, exp_acc in V2192_EXPECTED_ACCESSION_MAP.items():
        got_acc = legacy_to_accession(lid)
        assert got_acc == exp_acc, f"Legacy ID routing mismatch: {lid} -> {got_acc} (expected {exp_acc})"

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 19, 2), f"Expected citation lock >= 2.19.2, got {cite_obj.get('schema_version')}"
    assert "19743466" in cite_obj.get("pmids", {}), "Missing locked PMID:19743466 (Piepers 2009 VPA RCT)"
    assert "NCT00136110" in cite_obj.get("ncts", {}), "Missing locked NCT00136110"
    assert "10.6084/m9.figshare.29628653.v1" in cite_obj.get("dois", {}), "Missing locked Figshare 29628653 DOI"

    ds_fp = REG_DIR / "datasets_manifest.csv"
    _, ds_rows = _read_csv(ds_fp)
    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_050_ROW], {r["dataset_id"] for r in ds_rows})
    assert not ds_fk_errs, f"RUN-P4-050 failed datasets_used FK check: {ds_fk_errs}"

    r50_fp = OUT_DIR / "run_p4_050_v2192_bucket1b_noncommercial_eval.json"
    assert r50_fp.is_file(), f"Missing RUN-P4-050 JSON: {r50_fp}"
    r50_bytes = r50_fp.read_bytes()
    assert b"\r\n" not in r50_bytes, "RUN-P4-050 JSON must be LF-only"
    r50_obj = json.loads(r50_bytes.decode("utf-8"))
    assert r50_obj.get("controls_passed") is True and r50_obj.get("published_benchmark_passed") is True

    # 1. Upsert RUN-P4-050 right before RUN-P4-001 in analysis_runs.csv (strictly monotonic timestamp)
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-050"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r50 = {col: deaudit_prose(RUN_P4_050_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-048", "RUN-P4-049"}]
    gen_ts = str(r50_obj.get("generated_utc", "")).strip()
    cands = [r50["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r50["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r50)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 2. Upsert NCT00136110 in clinical_trials_ledger.csv
    ct_fp = REG_DIR / "clinical_trials_ledger.csv"
    ct_cols, ct_rows = _read_csv(ct_fp)
    ct_rows = [r for r in ct_rows if r["nct_id"] != "NCT00136110"]
    ct_rows.append({col: V2192_NEW_TRIAL_ROW[col] for col in ct_cols})
    ct_rows.sort(key=lambda r: r["nct_id"])
    _write_csv(ct_fp, ct_cols, ct_rows)

    # 3. Upsert OVL_UNC_DUKE_CYTOF_PBMC & extend existing overlap clusters idempotently
    ov_fp = REG_DIR / "cohort_overlap_map.csv"
    ov_cols, ov_rows = _read_csv(ov_fp)
    ov_rows = [r for r in ov_rows if r["overlap_group_id"] != "OVL_UNC_DUKE_CYTOF_PBMC"]
    for r in ov_rows:
        oid = r["overlap_group_id"]
        if oid == "OVL_OXFORD_AMBROSIA_UK_CSF":
            r["datasets_involved"] = _append_semicolon_once(r["datasets_involved"], "EXT:Strange2026_Sheffield_Oxford_OlinkHT")
            r["donor_accounting_and_anti_pseudoreplication_rule"] = r["donor_accounting_and_anti_pseudoreplication_rule"].replace(
                "-> 0 independent survival credit", "yielding 0 independent survival credit"
            )
            r["donor_accounting_and_anti_pseudoreplication_rule"] = _append_once(
                r["donor_accounting_and_anti_pseudoreplication_rule"],
                "Strange 2026 Sheffield AMBRoSIA",
                "Strange 2026 Sheffield AMBRoSIA Olink HT (DOI:10.64898/2026.11.18.26368465, n=94 ALS) and Oxford Olink HT (n=381, including 106 Oxford-site AMBRoSIA; duplicating Klimovski 2026 n=380 Oxford and Tel Aviv n=349/350, yielding 0 independent survival credit) belong to this same UK AMBRoSIA/Oxford biofluid network.",
            )
        elif oid == "OVL_ANSWERALS_IPSC":
            r["datasets_involved"] = _append_semicolon_once(r["datasets_involved"], "EXT:Strange2026_AnswerALS_SomaScan")
            r["donor_accounting_and_anti_pseudoreplication_rule"] = _append_once(
                r["donor_accounting_and_anti_pseudoreplication_rule"],
                "Strange 2026 AnswerALS SomaScan",
                "Strange 2026 AnswerALS SomaScan plasma subcohort (n=129 deceased / 431 draws) also draws from Answer ALS participants.",
            )
        elif oid == "OVL_NYGC_POSTMORTEM":
            r["donor_accounting_and_anti_pseudoreplication_rule"] = _append_once(
                r["donor_accounting_and_anti_pseudoreplication_rule"],
                "Dattilo 2026",
                "Secondary NYGC reanalyses in Dattilo 2026 (1,863 samples), Talukder & Kaplan 2026 (1,254 cervical sQTLs), Saravanan 2026 (468 donors), and Zhao & Belzil 2026 (2,235 samples / 609 donors) contribute zero independent human postmortem donors beyond NYGC.",
            )
        elif oid == "OVL_MIT_PINEDA_CORTEX":
            _vd_new = (
                "van Dijk & Kenna 2026 (DOI:10.64898/2026.08.07.743523, preprint) also reanalyzes "
                "syn51105515 alongside Li, Gittings, and Bonsall (PRJNA1468995) and receives zero "
                "independent donor credit for MIT/Pineda cortex."
            )
            _base_rule = re.sub(
                r"\s*van Dijk & Kenna 2026 \(DOI:10\.64898/2026\.08\.07\.743523(?:, preprint)?\) also reanalyzes "
                r"syn51105515 alongside Li, Gittings, and Bonsall \(PRJNA1468995\) and receives zero "
                r"independent donor credit for MIT/Pineda cortex\.",
                "",
                r["donor_accounting_and_anti_pseudoreplication_rule"],
            ).rstrip()
            r["donor_accounting_and_anti_pseudoreplication_rule"] = f"{_base_rule} {_vd_new}".strip()
    ov_rows.append({col: V2192_NEW_OVERLAP_ROW[col] for col in ov_cols})
    _write_csv(ov_fp, ov_cols, ov_rows)

    # 4. Upsert 4 new v2.19.2 entries + apply inline Erratum (RUN-P4-050) on UPD-2026-12-19-05
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    for row_prev in lu_rows:
        if row_prev["update_id"] == "UPD-2026-12-19-05":
            rev = row_prev["new_evidence_or_revision"]
            rev = rev.replace("1.90 A ", "1.90 \u00c5 ").replace("0.806 A,", "0.806 \u00c5,").replace("92.67 A^2", "92.67 \u00c5\u00b2")
            rev = rev.replace(
                "(2) TIA1 Translational Derepression vs Protective ER-Phagy:",
                "(2) TIA1 Translational Derepression vs. PFN1-Regulated ER-Phagy & Mitophagy:",
            )
            rev = rev.replace(
                "balanced against PFN1-regulated protective cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009 (preprint))",
                "balanced against PFN1-regulated cGAS-STING ER-phagy (DOI:10.64898/2026.12.10.773009, preprint; Erratum RUN-P4-050 / UPD-2026-12-20-06: protective viability polarity revised to unproven because SN-011 viability was never tested in PFN1 KO or human neurons)",
            )
            rev = rev.replace("(DOI:10.64898/2026.12.11.773339 (preprint))", "(DOI:10.64898/2026.12.11.773339, preprint)")
            row_prev["new_evidence_or_revision"] = rev
            row_prev["verification_anchor"] = _append_semicolon_once(row_prev["verification_anchor"], "RUN-P4-050")
            assert not verify_option_c_atomic_update(row_prev), (
                f"UPD-2026-12-19-05 failed Option C after inline erratum: {verify_option_c_atomic_update(row_prev)}"
            )
    replace_uids = {u["update_id"] for u in V2192_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in replace_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed(V2192_LIVING_UPDATES):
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
        f"PASS 51_register_living_intake_v2192: runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"trials={len(ct_rows)}, overlaps={len(ov_rows)}, "
        f"new_upds={len(V2192_LIVING_UPDATES)}, lock_version={cite_obj['schema_version']}, "
        f"pmids={len(cite_obj.get('pmids', {}))}, dois={len(cite_obj.get('dois', {}))}, "
        f"ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
