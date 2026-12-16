"""Idempotently register ExploreALS v2.13.0 Option-2 addition EALS-059 (L07, KCNMA1), DS_PDB_KCNMA1,
RUN-P4-041, and 2 atomic Living Research Log entries (UPD-2026-12-16-11 and UPD-2026-12-16-12)."""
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

from _living_v2130_post_v21211_specs import (  # noqa: E402
    LIVING_CANDIDATE_L07,
    LIVING_V2130_EVIDENCE_ROWS,
    LIVING_V2130_STAT_SPECS,
    RUN_P4_041_ROW,
)
from _living_v2130_updates_specs import V2130_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import (  # noqa: E402
    sha256_anchor,
    sha256_path,
    verify_analysis_run_datasets_fk,
    verify_option_c_atomic_update,
)

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(r"\b(?:Wave\s+[12]|CP-0|Campaign\s+STOP[- ]ALS|whitespace)\b", re.IGNORECASE)

LIVING_CAND_COLS = [
    "living_id", "origin_subcohort", "gene_or_drug", "candidate_type", "primary_modality_specific",
    "mechanism_summary", "causal_vs_reactive_assessment", "epistemic_state", "decision",
    "clinical_readiness_trl", "next_gate_experimental_class", "primary_evidence_basis",
    "model_prior_dependency", "unsolved_hurdle_count", "unsolved_hurdles_structured",
    "scientific_actionability_tier", "factual_justification", "discriminating_next_test",
    "supporting_living_evidence_ids", "analysis_run_id",
]
LIVING_EV_COLS = [
    "evidence_id", "carbon_id", "subnode_id", "analysis_run_id", "source_type", "source_id_or_locator",
    "cohort_and_stratum", "assay_and_contrast", "effect_direction", "effect_estimate",
    "p_value", "fdr_or_adjusted_p", "sample_size_n", "epistemic_weight", "notes",
]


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
    _assert_option_c_atomicity(V2130_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 13, 0), f"Expected citation lock >= 2.13.0, got {cite_obj.get('schema_version')}"
    for pid in (
        "12481191", "12814959", "15502007", "22560226", "23669350",
        "24951278", "28490573", "29618798", "32414179", "38194969",
        "39947888", "40601686", "41596266",
    ):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"
    assert "NCT01999803" in cite_obj.get("ncts", {}), "Missing locked NCT01999803"

    r41_fp = OUT_DIR / "run_p4_041_v2130_kcnma1_and_orbital_pillars_eval.json"
    assert r41_fp.is_file(), f"Missing RUN-P4-041 JSON: {r41_fp}"
    r41_bytes = r41_fp.read_bytes()
    assert b"\r\n" not in r41_bytes, "RUN-P4-041 JSON must be LF-only"
    r41_obj = json.loads(r41_bytes.decode("utf-8"))
    assert r41_obj.get("controls_passed") is True and r41_obj.get("published_benchmark_passed") is True

    # 1. Register DS_PDB_KCNMA1 in datasets_manifest.csv & schemas/dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] != "DS_PDB_KCNMA1"]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    dir_rel = "data/pharmacology_structures/v2130_kcnma1"
    dir_fp = ROOT / dir_rel
    if dir_fp.is_dir():
        files_list = [
            {
                "rel": sub.relative_to(dir_fp).as_posix(),
                "size_bytes": sub.stat().st_size,
                "sha256": sha256_path(sub),
            }
            for sub in sorted((x for x in dir_fp.rglob("*") if x.is_file()), key=lambda x: x.relative_to(dir_fp).as_posix())
        ]
        f_sz = sum(f["size_bytes"] for f in files_list)
        f_sha = sha256_path(dir_fp)
        lock_obj["DS_PDB_KCNMA1"] = {
            "local_relpath": dir_rel,
            "is_dir": True,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": files_list,
        }
    else:
        ex_lock = lock_obj["DS_PDB_KCNMA1"]
        f_sha = ex_lock["sha256"]
        f_sz = sum(int(f["size_bytes"]) for f in ex_lock["files"])
    # Ensure DS_BRYCE_APA, DS_GSE315972_ISOSEQ, and DS029_SPILL link L07 (EALS-059) cleanly
    for r in ds_rows:
        if r["dataset_id"] in {"DS_BRYCE_APA", "DS_GSE315972_ISOSEQ", "DS029_SPILL"}:
            toks = [t.strip() for t in r["relevant_candidates"].split(";") if t.strip()]
            if "L07" not in toks:
                toks.append("L07")
                r["relevant_candidates"] = ";".join(toks)
    ds_rows.append({
        "dataset_id": "DS_PDB_KCNMA1",
        "domain": "pharmacology_structures",
        "local_relpath": dir_rel,
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PDB:9JO3;UniProt:Q12791;PMID:39947888",
        "license_or_access": "CC0 1.0 Public Domain",
        "size_bytes": str(f_sz),
        "sha256": f_sha,
        "relevant_candidates": "L07",
        "description": (
            "Experimental cryo-EM structure of wild-type human BK channel KCNMA1 homotetramer bound to "
            "activator compound 10b A1L4E (PDB 9JO3, 2.80 Å, chains A-D, +65 offset from UniProt Q12791-1, "
            "Chain A SER259 3.33 Å steric and TRP203.NE1 3.52 Å borderline polar, 0 strong polar H-bonds "
            "<=3.5 Å, 53.0-59.3 Å to nearest tetramer PNKD3 GoF D434/N1053; PMID:39947888)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://files.rcsb.org/download/9JO3.cif",
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_041_ROW], {r["dataset_id"] for r in ds_rows})
    assert not ds_fk_errs, f"RUN-P4-041 failed datasets_used FK check: {ds_fk_errs}"

    # 2. Upsert L07 in living_evidence_candidates.csv
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    _, lc_rows = _read_csv(lc_fp) if lc_fp.exists() else (LIVING_CAND_COLS, [])
    lc_rows = [r for r in lc_rows if r["living_id"] != "L07"]
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L07.items()})
    _write_csv(lc_fp, LIVING_CAND_COLS, lc_rows)

    # 3. Upsert EV-LIV-013 & EV-LIV-014 in living_evidence_candidate_evidence.csv
    lev_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    _, lev_rows = _read_csv(lev_fp) if lev_fp.exists() else (LIVING_EV_COLS, [])
    lev_rows = [r for r in lev_rows if r["evidence_id"] not in {"EV-LIV-013", "EV-LIV-014"}]
    lev_rows.extend({k: deaudit_prose(v) for k, v in row.items()} for row in LIVING_V2130_EVIDENCE_ROWS)
    _write_csv(lev_fp, LIVING_EV_COLS, lev_rows)

    # 4. Upsert EV-LIV-013 & EV-LIV-014 in statistical_models_and_contrasts.csv
    sm_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    sm_cols, sm_rows = _read_csv(sm_fp)
    prev_sha = {r["evidence_id"]: r["sha64"] for r in sm_rows}
    sm_rows = [r for r in sm_rows if r["evidence_id"] not in {"EV-LIV-013", "EV-LIV-014"}]
    for sp in LIVING_V2130_STAT_SPECS:
        row = dict(sp)
        for sk in ("exact_contrast", "model_formula_or_test", "effect_metric", "effect_estimate", "missingness_or_exclusion_rule"):
            row[sk] = deaudit_prose(row[sk])
        ok, dig = sha256_anchor(ROOT / row["anchor_relpath"])
        row["sha64"] = dig if ok else prev_sha.get(row["evidence_id"], "")
        assert row["sha64"], f"Missing sha64 anchor for {row['evidence_id']}"
        sm_rows.append(row)
    _write_csv(sm_fp, sm_cols, sm_rows)

    # 5. Upsert RUN-P4-041 right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-041"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r41 = {col: deaudit_prose(RUN_P4_041_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-040"}]
    gen_ts = str(r41_obj.get("generated_utc", "")).strip()
    cands = [r41["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r41["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r41)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 6. Upsert UPD-2026-12-16-11..12 in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2130_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed(V2130_LIVING_UPDATES):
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
        f"PASS 42_register_living_intake_v2130: datasets={len(ds_rows)}, "
        f"living_candidates={len(lc_rows)}, living_evidence={len(lev_rows)}, "
        f"stat_contrasts={len(sm_rows)}, runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
