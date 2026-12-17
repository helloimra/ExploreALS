"""Idempotently register ExploreALS v2.14.0 Option-2 additions EALS-060 (L08, ACTL6B) and
EALS-061 (L09, INSR), DS_PDB_ACTL6B_BAF, DS_PDB_INSR_IRA, RUN-P4-042, and 4 atomic Living
Research Log entries (UPD-2026-12-17-01..04)."""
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

from _living_v2140_post_v2130_specs import (  # noqa: E402
    LIVING_CANDIDATE_L08,
    LIVING_CANDIDATE_L09,
    LIVING_V2140_EVIDENCE_ROWS,
    LIVING_V2140_STAT_SPECS,
    RUN_P4_042_ROW,
)
from _living_v2140_updates_specs import V2140_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402
from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from verify_carbon_als import (  # noqa: E402
    sha256_anchor,
    sha256_path,
    verify_analysis_run_datasets_fk,
    verify_option_c_atomic_update,
)

EMDASH_RE = re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;|\\u2014", re.IGNORECASE)
INTERNAL_LEAK_RE = re.compile(r"\b(?:Wave\s+[12]|CP-0|Campaign\s+STOP[- ]ALS|whitespace|EXP_0a)\b", re.IGNORECASE)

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


def _stage_dir_dataset(lock_obj: dict, ds_id: str, dir_rel: str) -> tuple[int, str]:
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
        lock_obj[ds_id] = {
            "local_relpath": dir_rel,
            "is_dir": True,
            "tier": "TIER_A_OPEN_REDISTRIBUTABLE",
            "sha256": f_sha,
            "files": files_list,
        }
        return f_sz, f_sha
    ex_lock = lock_obj[ds_id]
    return sum(int(f["size_bytes"]) for f in ex_lock["files"]), ex_lock["sha256"]


def main() -> None:
    _assert_option_c_atomicity(V2140_LIVING_UPDATES)

    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    assert ver_t >= (2, 14, 0), f"Expected citation lock >= 2.14.0, got {cite_obj.get('schema_version')}"
    for pid in (
        "16476929", "16677822", "17417650", "19906865", "22522930",
        "22715372", "24633809", "24918638", "24963029", "25773295",
        "26220792", "27180807", "27331657", "27379008", "27387371",
        "31031012", "31815672", "32820007", "32873593", "38514618",
        "38521788", "38782015", "39373311", "40619099", "40653481",
        "41657245",
    ):
        assert pid in cite_obj.get("pmids", {}), f"Missing locked PMID:{pid}"
    for nct in ("NCT00068913", "NCT00690118", "NCT00954642", "NCT04903509", "NCT05021991", "NCT05122650"):
        assert nct in cite_obj.get("ncts", {}), f"Missing locked {nct}"

    r42_fp = OUT_DIR / "run_p4_042_v2140_actl6b_insr_and_orbital_eval.json"
    assert r42_fp.is_file(), f"Missing RUN-P4-042 JSON: {r42_fp}"
    r42_bytes = r42_fp.read_bytes()
    assert b"\r\n" not in r42_bytes, "RUN-P4-042 JSON must be LF-only"
    r42_obj = json.loads(r42_bytes.decode("utf-8"))
    assert r42_obj.get("controls_passed") is True and r42_obj.get("published_benchmark_passed") is True

    # 1. Register DS_PDB_ACTL6B_BAF and DS_PDB_INSR_IRA in datasets_manifest.csv & dataset_files_lock.json
    ds_fp = REG_DIR / "datasets_manifest.csv"
    ds_cols, ds_rows = _read_csv(ds_fp)
    ds_rows = [r for r in ds_rows if r["dataset_id"] not in {"DS_PDB_ACTL6B_BAF", "DS_PDB_INSR_IRA"}]
    lock_fp = SCHEMA_DIR / "dataset_files_lock.json"
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))

    actl_sz, actl_sha = _stage_dir_dataset(lock_obj, "DS_PDB_ACTL6B_BAF", "data/pharmacology_structures/v2140_actl6b_baf")
    insr_sz, insr_sha = _stage_dir_dataset(lock_obj, "DS_PDB_INSR_IRA", "data/pharmacology_structures/v2140_insr_ira")

    # Link shared datasets cleanly to L08 (EALS-060) and L09 (EALS-061)
    for r in ds_rows:
        if r["dataset_id"] in {"DS_CRYPTIC", "DS029_SPILL", "DS_GSE296716_SLAMSEQ", "DS_GSE190442_YADAV"}:
            toks = [t.strip() for t in r["relevant_candidates"].split(";") if t.strip()]
            for lid in ("L08", "L09"):
                if lid not in toks:
                    toks.append(lid)
            r["relevant_candidates"] = ";".join(toks)
        elif r["dataset_id"] == "DS_PXD058981_SCIALO":
            toks = [t.strip() for t in r["relevant_candidates"].split(";") if t.strip()]
            if "L08" not in toks:
                toks.append("L08")
            r["relevant_candidates"] = ";".join(toks)

    ds_rows.append({
        "dataset_id": "DS_PDB_ACTL6B_BAF",
        "domain": "pharmacology_structures",
        "local_relpath": "data/pharmacology_structures/v2140_actl6b_baf",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "AlphaFold_DB:AF-O94805-F1;PDB:9UXC;UniProt:O94805;UniProt:O96019;PMID:41657245",
        "license_or_access": "CC BY 4.0 / CC0 1.0 Public Domain",
        "size_bytes": str(actl_sz),
        "sha256": actl_sha,
        "relevant_candidates": "L08",
        "description": (
            "AlphaFold DB v6 full-length human ACTL6B structure (AF-O94805-F1, UniProt O94805, 426 aa, "
            "mean pLDDT 91.01, Pro123/Trp124 pLDDT 96.38/95.88; 0 human ACTL6B PDB entries) paired with "
            "paralog ACTL6A 2.74 Å cryo-EM human SWI/SNF BCL7B-ARP module (PDB 9UXC, PMID:41657245, "
            "conserved Trp128 6.924 Å to ATP, 20 SMARCA4 / 23 ACTB / 18 ATP contacts <=4.0 Å)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": (
            "https://alphafold.ebi.ac.uk/files/AF-O94805-F1-model_v6.cif ; "
            "https://files.rcsb.org/download/9UXC.cif"
        ),
    })
    ds_rows.append({
        "dataset_id": "DS_PDB_INSR_IRA",
        "domain": "pharmacology_structures",
        "local_relpath": "data/pharmacology_structures/v2140_insr_ira",
        "upstream_explore_relpath": "NONE_PHASE4_LIVING_PRIMARY",
        "accession_or_doi": "PDB:8VJB;UniProt:P06213-2;UniProt:P01344;PMID:38521788",
        "license_or_access": "CC0 1.0 Public Domain",
        "size_bytes": str(insr_sz),
        "sha256": insr_sha,
        "relevant_candidates": "L09",
        "description": (
            "Experimental 3.60 Å cryo-EM structure of human short neuronal insulin receptor INSR-A "
            "(UniProt P06213-2, -Exon 11, chains A/B auth 1..907, 816 resolved CAs, +27 signal-peptide "
            "offset mapping preproreceptor Ser494 to auth SER467) symmetrically bound to four IGF-2 "
            "chains C/D/E/F (Site-1 chains D/F 10-13 contacts <=4.0 Å; PMID:38521788)"
        ),
        "redistribution_tier": "TIER_A_OPEN_REDISTRIBUTABLE",
        "canonical_fetch_url_or_instructions": "https://files.rcsb.org/download/8VJB.cif",
    })
    _write_csv(ds_fp, ds_cols, ds_rows)
    lock_fp.write_text(json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    ds_fk_errs = verify_analysis_run_datasets_fk([RUN_P4_042_ROW], {r["dataset_id"] for r in ds_rows})
    assert not ds_fk_errs, f"RUN-P4-042 failed datasets_used FK check: {ds_fk_errs}"

    # 2. Upsert L08 and L09 in living_evidence_candidates.csv
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    _, lc_rows = _read_csv(lc_fp) if lc_fp.exists() else (LIVING_CAND_COLS, [])
    lc_rows = [r for r in lc_rows if r["living_id"] not in {"L08", "L09"}]
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L08.items()})
    lc_rows.append({k: deaudit_prose(v) for k, v in LIVING_CANDIDATE_L09.items()})
    _write_csv(lc_fp, LIVING_CAND_COLS, lc_rows)

    # 3. Upsert EV-LIV-015..018 in living_evidence_candidate_evidence.csv
    lev_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    _, lev_rows = _read_csv(lev_fp) if lev_fp.exists() else (LIVING_EV_COLS, [])
    new_ev_ids = {"EV-LIV-015", "EV-LIV-016", "EV-LIV-017", "EV-LIV-018"}
    lev_rows = [r for r in lev_rows if r["evidence_id"] not in new_ev_ids]
    lev_rows.extend({k: deaudit_prose(v) for k, v in row.items()} for row in LIVING_V2140_EVIDENCE_ROWS)
    _write_csv(lev_fp, LIVING_EV_COLS, lev_rows)

    # 4. Upsert EV-LIV-015..018 in statistical_models_and_contrasts.csv
    sm_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    sm_cols, sm_rows = _read_csv(sm_fp)
    prev_sha = {r["evidence_id"]: r["sha64"] for r in sm_rows}
    sm_rows = [r for r in sm_rows if r["evidence_id"] not in new_ev_ids]
    for sp in LIVING_V2140_STAT_SPECS:
        row = dict(sp)
        for sk in ("exact_contrast", "model_formula_or_test", "effect_metric", "effect_estimate", "missingness_or_exclusion_rule"):
            row[sk] = deaudit_prose(row[sk])
        ok, dig = sha256_anchor(ROOT / row["anchor_relpath"])
        row["sha64"] = dig if ok else prev_sha.get(row["evidence_id"], "")
        assert row["sha64"], f"Missing sha64 anchor for {row['evidence_id']}"
        sm_rows.append(row)
    _write_csv(sm_fp, sm_cols, sm_rows)

    # 5. Upsert RUN-P4-042 right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-042"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r42 = {col: deaudit_prose(RUN_P4_042_ROW[col]) for col in ar_cols}
    p_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003", "RUN-P4-041"}]
    gen_ts = str(r42_obj.get("generated_utc", "")).strip()
    cands = [r42["run_timestamp_utc"], *p_ts]
    if gen_ts:
        cands.append(gen_ts)
    r42["run_timestamp_utc"] = max(cands)
    ar_rows.insert(idx_p4, r42)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 6. Upsert UPD-2026-12-17-01..04 in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V2140_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    prose_cols = (
        "decision_impact",
        "headline",
        "prior_state_or_assumption",
        "new_evidence_or_revision",
        "portfolio_and_gate_consequence",
    )
    for raw_u in reversed(V2140_LIVING_UPDATES):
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
        f"PASS 43_register_living_intake_v2140: datasets={len(ds_rows)}, "
        f"living_candidates={len(lc_rows)}, living_evidence={len(lev_rows)}, "
        f"stat_contrasts={len(sm_rows)}, runs={len(ar_rows)}, updates={len(lu_rows)}, "
        f"lock_version={cite_obj['schema_version']}, pmids={len(cite_obj.get('pmids', {}))}, "
        f"dois={len(cite_obj.get('dois', {}))}, ncts={len(cite_obj.get('ncts', {}))}"
    )


if __name__ == "__main__":
    main()
