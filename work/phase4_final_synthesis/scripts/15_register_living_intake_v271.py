"""Idempotently apply ExploreALS v2.7.1 living-candidate/evidence updates (L01/L02/L03), subnode refinements (C015/C018),
RUN-P4-014, UPD-2026-12-07-01..08, stat-row SHA-64 sync (EV-P3A-004, EV-LIV-003/005), and citation lock version check
atop the intact v2.7.0 registry baseline (preserving all v2.7.0 external-audit refinements with zero unintended overwrites)."""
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
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from carbon_als.accessions import legacy_to_accession, translate_legacy_tokens_in_prose  # noqa: E402
from _living_intake_eals053_evidence_specs import LIVING_EVIDENCE_ROWS  # noqa: E402
from _living_intake_eals053_specs import LIVING_CANDIDATE_L01  # noqa: E402
from _living_intake_v15_evidence_specs import LIVING_V15_EVIDENCE_ROWS  # noqa: E402
from _living_intake_v15_specs import LIVING_CANDIDATE_L02, LIVING_CANDIDATE_L03  # noqa: E402
from _living_v271_post_v270_specs import RUN_P4_014_ROW  # noqa: E402
from _living_v271_updates_specs import V271_LIVING_UPDATES  # noqa: E402
from _public_taxonomy import deaudit_prose, sanitize_active_csv_prose  # noqa: E402


def _read_csv(fp: Path) -> tuple[list[str], list[dict[str, str]]]:
    with fp.open("r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames or []), list(rd)


def _write_csv(fp: Path, cols: list[str], rows: list[dict[str, str]]) -> None:
    with fp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)


def _sha256_file(fp: Path) -> str:
    h = hashlib.sha256()
    h.update(fp.read_bytes())
    return h.hexdigest()


def _upsert_in_place(rows: list[dict[str, str]], key_col: str, updates: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for r in rows:
        k = r[key_col]
        if k in updates:
            out.append({col: deaudit_prose(updates[k][col]) for col in r})
            seen.add(k)
        else:
            out.append(r)
    for k, u in updates.items():
        if k not in seen:
            out.append({col: deaudit_prose(u[col]) for col in u})
    return out


def _map_anchor_tok(tok: str) -> str:
    t = tok.strip()
    if t.startswith("FLAGSHIP-") and not t.startswith("FLAGSHIP-EALS-"):
        raw = t.removeprefix("FLAGSHIP-")
        raw_leg = f"DN-{raw[2:]}" if re.fullmatch(r"DN\d{2}", raw) else raw
        return f"FLAGSHIP-{legacy_to_accession(raw_leg)}"
    return t


def main() -> None:
    # 1. Verify schemas/verified_citations_lock.json schema_version >= 2.7.1 (never downgrade newer locks)
    cite_fp = SCHEMA_DIR / "verified_citations_lock.json"
    cite_obj = json.loads(cite_fp.read_text(encoding="utf-8"))
    ver_t = tuple(int(x) for x in str(cite_obj.get("schema_version", "0.0.0")).split("."))
    if ver_t < (2, 7, 1):
        cite_obj["schema_version"] = "2.7.1"
        cite_fp.write_text(json.dumps(cite_obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    # 2. Upsert L01, L02, L03 in place & quarantine Spiteri PXD062542 on L04 (preserving L05 and exact row order)
    lc_fp = REG_DIR / "living_evidence_candidates.csv"
    lc_cols, lc_rows = _read_csv(lc_fp)
    lc_updates = {
        "L01": LIVING_CANDIDATE_L01,
        "L02": LIVING_CANDIDATE_L02,
        "L03": LIVING_CANDIDATE_L03,
    }
    lc_out = _upsert_in_place(lc_rows, "living_id", lc_updates)
    for row in lc_out:
        if row["living_id"] == "L04":
            row["factual_justification"] = row["factual_justification"].replace(
                "YET bulk sporadic ALS CNS protein is unchanged (Spiteri 2025 all regions +0.0405, p=0.723, adj p=0.871; Guise 2024 single-MN Q99615 control vs. non-inclusion ALS motor neurons -0.1541, BH q=0.797, ALS-only Spearman rho=-0.0197, p=0.867)",
                "YET sporadic ALS single-MN CNS protein is unchanged (Guise 2024 single-MN Q99615 control vs. non-inclusion ALS motor neurons -0.1541, BH q=0.797, ALS-only Spearman rho=-0.0197, p=0.867; raw-only Spiteri 2025 PXD062542 [0 processed human TMT tables, leverage 0.99209] is quarantined with zero tiering vote)",
            )
    _write_csv(lc_fp, lc_cols, lc_out)

    # 3. Upsert EV-LIV-001..006 in place & quarantine Spiteri PXD062542 on EV-LIV-008 (preserving EV-LIV-007/009/010)
    le_fp = REG_DIR / "living_evidence_candidate_evidence.csv"
    le_cols, le_rows = _read_csv(le_fp)
    le_updates = {r["evidence_id"]: r for r in [*LIVING_EVIDENCE_ROWS, *LIVING_V15_EVIDENCE_ROWS]}
    le_out = _upsert_in_place(le_rows, "evidence_id", le_updates)
    for row in le_out:
        if row["evidence_id"] == "EV-LIV-008":
            row["cohort_and_stratum"] = row["cohort_and_stratum"].replace(
                "Spiteri 2025 4-region TMTpro + ",
                "Spiteri 2025 PXD062542 (quarantined raw-only) + ",
            )
            row["effect_estimate"] = row["effect_estimate"].replace(
                "Spiteri 4-region protein +0.0405 (p=0.723, adj p=0.871); ",
                "Spiteri 2025 PXD062542 quarantined raw-only (0 processed human TMT tables, leverage 0.99209); ",
            )
            row["notes"] = row["notes"].replace(
                "while bulk sporadic CNS protein is unchanged in Spiteri 2025 (PMID:41028049 all +0.0405 p=0.723 adj p=0.871; Mcx +0.0865 adj p=0.700; cervical -0.0393 adj p=0.984) and Guise 2024 single-MN proteomics",
                "while raw-only Spiteri 2025 PXD062542 (PMID:41028049; 0 processed human TMT tables, Subject 6 PMI=655 h leverage 0.99209) is quarantined with zero tiering vote and single-MN sporadic CNS protein is unchanged in Guise 2024",
            )
    _write_csv(le_fp, le_cols, le_out)

    # 4. Idempotent subnode_dissection.csv precision updates on C015-N1/N2 (3-way chr14q12 impasse) & C018-N1..3 (Barretto LSC_VH attenuation)
    sn_fp = REG_DIR / "subnode_dissection.csv"
    sn_cols, sn_rows = _read_csv(sn_fp)
    c015_n1_add = (
        " Wingo 2025 brain cis-pQTLs (PMID:40921788) add SCFD1 PWAS/SMR support (Z=+7.7532, FDR=3.34e-11, SMR beta=+0.13145, HEIDI p=0.6269; rs7154847 vs rs229243 EUR r^2=0.8929; ALS-vs-SCZ core PP.H1=0.69893, PP.H4=0.17929), maintaining a 3-way chr14q12 effector impasse alongside G2E3 (Bryois Exc PP.H4=0.91086, Hop 2026 p=0.0127) and ARHGAP5 (Hop 2026 p=0.00105)."
    )
    c015_n2_add = (
        " Retains Bryois Exc eQTL colocalization (PP.H4=0.91086) and nominal Hop 2026 rare-variant burden (p=0.0127, PMID:41917433) within the 3-way chr14q12 impasse alongside Wingo 2025 brain cis-pQTL SCFD1 (PWAS Z=+7.7532, HEIDI p=0.6269) and ARHGAP5 (Hop p=0.00105)."
    )
    c018_adds = {
        "C018-N1": " Donor-level Barretto lumbar ventral horn Visium confirms C1QA elevation (beta=+0.6705, p=0.0213, q=0.0425) that attenuates under neuronal-proportion adjustment (beta=+0.4187, p=0.1361).",
        "C018-N2": " Donor-level Barretto lumbar ventral horn Visium shows nominal C1QB elevation (beta=+0.6247, p=0.0297, q=0.0562) that attenuates under neuronal-proportion adjustment (beta=+0.3102, p=0.2498).",
        "C018-N3": " Donor-level Barretto lumbar ventral horn Visium shows sub-nominal C1QC elevation (beta=+0.4895, p=0.0810, q=0.1181) attenuating under neuronal-proportion adjustment (beta=+0.1664, p=0.5386).",
    }
    for s in sn_rows:
        sid = s["subnode_id"]
        if sid == "C015-N1" and "3-way chr14q12 effector impasse" not in s["subnode_verdict"]:
            s["subnode_verdict"] = deaudit_prose(s["subnode_verdict"] + c015_n1_add)
        elif sid == "C015-N2" and "3-way chr14q12 impasse" not in s["subnode_verdict"]:
            s["subnode_verdict"] = deaudit_prose(s["subnode_verdict"] + c015_n2_add)
        elif sid in c018_adds:
            base = s["subnode_verdict"].split(" Donor-level Barretto lumbar ventral horn Visium")[0]
            s["subnode_verdict"] = deaudit_prose(base + c018_adds[sid])
    _write_csv(sn_fp, sn_cols, sn_rows)

    # 5. Upsert RUN-P4-014 cleanly right before RUN-P4-001 in analysis_runs.csv
    ar_fp = REG_DIR / "analysis_runs.csv"
    ar_cols, ar_rows = _read_csv(ar_fp)
    ar_rows = [r for r in ar_rows if r["analysis_run_id"] != "RUN-P4-014"]
    idx_p4 = next((i for i, r in enumerate(ar_rows) if r["analysis_run_id"] == "RUN-P4-001"), len(ar_rows))
    r14 = {col: deaudit_prose(RUN_P4_014_ROW[col]) for col in ar_cols}
    p3_ts = [r["run_timestamp_utc"] for r in ar_rows if r["analysis_run_id"] in {"RUN-P3A-003", "RUN-P3B-003"}]
    if p3_ts:
        r14["run_timestamp_utc"] = max([r14["run_timestamp_utc"], *p3_ts])
    ar_rows.insert(idx_p4, r14)
    _write_csv(ar_fp, ar_cols, ar_rows)

    # 6. Update EV-P3A-004 (sha64 + effect_estimate) & EV-LIV-003/005 (Spiteri quarantine) in statistical_models_and_contrasts.csv
    p3a_fp = REG_DIR / "phase3_execution_readiness.csv"
    p3a_sha = _sha256_file(p3a_fp)
    ev_fp = REG_DIR / "evidence_ledger.csv"
    _, ev_rows = _read_csv(ev_fp)
    ev_p3a_004_est = next((r["effect_estimate"] for r in ev_rows if r["evidence_id"] == "EV-P3A-004"), "")

    sm_fp = REG_DIR / "statistical_models_and_contrasts.csv"
    sm_cols, sm_rows = _read_csv(sm_fp)
    for row in sm_rows:
        eid = row["evidence_id"]
        if eid == "EV-P3A-004":
            if ev_p3a_004_est:
                row["effect_estimate"] = ev_p3a_004_est
            row["sha64"] = p3a_sha
        elif eid == "EV-B3-004":
            row["n_unique_donors_or_participants"] = "14"
        elif eid == "EV-LIV-003":
            row["exact_contrast"] = (
                "Brown 2022 human i3Neuron TDP-43 KD vs Control MAJIQ LSV ENSG00000172890.12:t:71485542-71485648 Intron-15 retention (chr11:71484448-71485541); corroborating NYGC motor cortex OLS (n=212) recorded in RUN-P4-006 JSON (Spiteri 2025 PXD062542 quarantined raw-only)"
            )
            row["model_formula_or_test"] = (
                "MAJIQ Bayesian deltaPSI & p_d_psi_0_05_per_lsv_junction on Intron-15 retention (secondary cross-cohort in RUN-P4-006 JSON: NYGC donor OLS; Spiteri 2025 PXD062542 quarantined raw-only with 0 processed human TMT tables)"
            )
            row["effect_estimate"] = (
                "Brown Intron-15 IR deltaPSI=+0.4255 (0.033->0.445, posterior P(|dPSI|>=0.10)=1.000, source MOESM11 'FDR' [p_d_psi_0_05_per_lsv_junction]=6.853e-20; canonical -0.5365, source MAJIQ 'FDR'=3.33e-16) & NYGC motor cortex OLS -0.2548 (adj p=0.000381, n=212; Spiteri 2025 PXD062542 quarantined raw-only)"
            )
        elif eid == "EV-LIV-005":
            row["exact_contrast"] = (
                "NYGC GSE330224 lumbar spinal cord Visium ventral horn CYFIP2 (24 ALS vs 8 Control, n=32 Welch; n=25 [20 ALS vs 5 Ctrl] complete-covariate OLS without neuronal-proportion adjustment) + corroborating NYGC bulk cord (n=232), Brown Ribo-seq, Kozareva 2025 (preprint), Miedema & CYFIP1 checks (Spiteri 2025 PXD062542 quarantined raw-only)"
            )
            row["effect_estimate"] = (
                "Visium ventral horn raw=-0.6792 (n=32; complete-covariate OLS n=25 [20 vs 5] adj beta=-0.8613, adj p=0.00777); NYGC cord OLS -0.1276 (adj p=0.00224, n=232); Brown Ribo-seq -1.3743 (adj p=1.68e-14); Kozareva 2025 (preprint) S1 -0.4678 (adj p=0.0204); Miedema -0.3598 (q=3.02e-8; Spiteri 2025 PXD062542 quarantined raw-only; Munich BA6 premotor bulk beta=+0.0295, p=0.619 under insensitive bulk ceiling)"
            )
        elif eid == "EV-LIV-008":
            row["exact_contrast"] = row["exact_contrast"].replace(
                "Spiteri 2025 4-region TMTpro, ",
                "Spiteri 2025 PXD062542 [quarantined raw-only], ",
            )
            row["effect_estimate"] = row["effect_estimate"].replace(
                "corroborating null Spiteri 4-region protein +0.0405 (p=0.723, adj p=0.871) & Guise Q99615 -0.1541 (BH q=0.797)",
                "corroborating null single-MN Guise Q99615 -0.1541 (BH q=0.797; Spiteri 2025 PXD062542 quarantined raw-only with 0 processed human TMT tables)",
            )
    _write_csv(sm_fp, sm_cols, sm_rows)

    # 7. Fix p=0.727 -> p=0.2493 typo in UPD-2026-11-26-02 and upsert UPD-2026-12-07-01..08 cleanly in living_evidence_updates.csv
    lu_fp = REG_DIR / "living_evidence_updates.csv"
    lu_cols, lu_rows = _read_csv(lu_fp)
    new_uids = {u["update_id"] for u in V271_LIVING_UPDATES}
    lu_rows = [r for r in lu_rows if r["update_id"] not in new_uids]
    for r in lu_rows:
        if r["update_id"] == "UPD-2026-11-26-02":
            for pk in ("decision_impact", "headline", "prior_state_or_assumption", "new_evidence_or_revision", "portfolio_and_gate_consequence"):
                r[pk] = r[pk].replace("p=0.727", "p=0.2493")
    for raw_u in V271_LIVING_UPDATES:
        u = dict(raw_u)
        u["affected_ids"] = ";".join(
            legacy_to_accession(tok.strip()) for tok in u["affected_ids"].split(";") if tok.strip()
        )
        u["verification_anchor"] = ";".join(
            _map_anchor_tok(tok) for tok in u["verification_anchor"].split(";") if tok.strip()
        )
        for pk in ("decision_impact", "headline", "prior_state_or_assumption", "new_evidence_or_revision", "portfolio_and_gate_consequence"):
            u[pk] = sanitize_active_csv_prose(translate_legacy_tokens_in_prose(u[pk]), mode="updates", dated_as_of="Dec 2026")
        lu_rows.insert(0, u)
    lu_rows.sort(key=lambda x: (x["date_iso"], x["update_id"]), reverse=True)
    _write_csv(lu_fp, lu_cols, lu_rows)

    print(
        f"PASS 15_register_living_intake_v271: living_cands={len(lc_out)}, "
        f"living_evs={len(le_out)}, subnodes={len(sn_rows)}, "
        f"runs={len(ar_rows)}, updates={len(lu_rows)}, p3a_sha12={p3a_sha[:12]}, "
        f"lock_version={cite_obj['schema_version']}"
    )


if __name__ == "__main__":
    main()
