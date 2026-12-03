"""Deterministically compile registries/clinical_trials_ledger.csv from schemas/verified_citations_lock.json.

Single source of truth (V25-C2): every NCT title, overall_status, phase, enrollment, has_results,
completion dates, and sponsor is read verbatim from schemas/verified_citations_lock.json["ncts"],
cross-indexed against active ExploreALS registries for affected_eals_ids and trial_role.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from carbon_als.accessions import legacy_to_accession  # noqa: E402

LOCK_PATH = ROOT / "schemas" / "verified_citations_lock.json"
REG_DIR = ROOT / "registries"
OUT_CSV = REG_DIR / "clinical_trials_ledger.csv"

NCT_RE = re.compile(r"\b(NCT\d{8})\b")
LEDGER_COLS = [
    "nct_id",
    "official_title",
    "overall_status",
    "phases",
    "enrollment",
    "has_results",
    "primary_completion_date",
    "completion_date",
    "last_update_post_date",
    "sponsor",
    "affected_eals_ids",
    "trial_role",
    "lock_schema_version",
]

# Authoritative atomic role & accession overrides (never polluted by multi-topic update joins)
TRIAL_ROLE_OVERRIDES: dict[str, tuple[str, str]] = {
    "NCT05633459": ("EALS-002", "PORTFOLIO_CATALYST"),
    "NCT06395077": ("EALS-002", "PORTFOLIO_CATALYST"),
    "NCT07855211": ("EALS-002", "PORTFOLIO_CATALYST"),
    "NCT05667779": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06532396": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06681441": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06714396": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06877624": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07421778": ("EALS-003;EALS-005;EALS-006", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07161999": ("EALS-031", "PORTFOLIO_CATALYST"),
    "NCT03039673": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT02059759": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04952155": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06307301": ("EALS-031", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07883590": ("EALS-030", "PORTFOLIO_CATALYST"),
    "NCT07369076": ("EALS-030", "PORTFOLIO_CATALYST"),
    "NCT07765446": ("EALS-030", "PORTFOLIO_CATALYST"),
    "NCT05492201": ("EALS-030", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07442149": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06976268": ("EALS-019", "PORTFOLIO_CATALYST"),
    "NCT05189106": ("EALS-019", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT07260877": ("EALS-053", "PORTFOLIO_CATALYST"),
    "NCT05163886": ("EALS-020", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT06215755": ("EALS-020", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06286475": ("EALS-020", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04082832": ("EALS-026", "PORTFOLIO_CATALYST"),
    "NCT04993755": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04993768": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05613868": ("EALS-033", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT05193994": ("EALS-033;EALS-049", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT02437110": ("EALS-033", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04569435": ("EALS-018", "PORTFOLIO_BENCHMARK_OR_HISTORY"),
    "NCT04514367": ("EALS-018", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT06510816": ("EALS-018", "PORTFOLIO_CATALYST"),
    "NCT04436497": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04248465": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04579666": ("EALS-024;EALS-047", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT07414212": ("EALS-050;EALS-054", "PORTFOLIO_CATALYST"),
    "NCT05740813": ("EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05842941": ("EALS-009", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05237284": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05021536": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05178810": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04615923": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05136885": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04297683": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT04834778": ("EXTERNAL_WATCH", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT05397665": ("EXTERNAL_WATCH", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07191912": ("EXTERNAL_WATCH", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT06365216": ("EXTERNAL_WATCH", "HISTORICAL_OR_COMPARATOR_REFERENCE"),
    "NCT07321860": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07023835": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07875972": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT06665165": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07906665": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07660614": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT04768972": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT05357950": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT04302870": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT05407324": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT05279755": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07050316": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT07322003": ("EXTERNAL_WATCH", "EXTERNAL_WATCHLIST"),
    "NCT05039268": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT04944784": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
    "NCT03282916": ("EXTERNAL_WATCH", "SAFETY_OR_FUTILITY_BENCHMARK"),
}

ACTIVE_STATUSES = {
    "RECRUITING",
    "NOT_YET_RECRUITING",
    "ACTIVE_NOT_RECRUITING",
    "ENROLLING_BY_INVITATION",
    "AVAILABLE",
}


def _clean_text(val: object) -> str:
    if val is None:
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def _index_ncts_from_registries() -> dict[str, set[str]]:
    nct_to_eals: dict[str, set[str]] = {}

    def _add(nct: str, eid: str) -> None:
        if not eid or eid in {"NONE", "PORTFOLIO_WIDE"}:
            return
        nct_to_eals.setdefault(nct, set()).add(eid)

    port_fp = REG_DIR / "phase4_unified_portfolio.csv"
    if port_fp.is_file():
        with port_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                aid = r.get("accession_id", "").strip()
                for nct in NCT_RE.findall(" ".join(r.values())):
                    _add(nct, aid)

    dec_fp = REG_DIR / "candidate_decisions.csv"
    if dec_fp.is_file():
        with dec_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                cid = r.get("carbon_id", "").strip()
                try:
                    aid = legacy_to_accession(cid)
                except ValueError:
                    continue
                for nct in NCT_RE.findall(" ".join(r.values())):
                    _add(nct, aid)

    upd_fp = REG_DIR / "living_evidence_updates.csv"
    if upd_fp.is_file():
        with upd_fp.open(encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                aff = [x.strip() for x in r.get("affected_ids", "").split(";") if x.strip() and x.strip().startswith("EALS-")]
                # Strictly single-candidate updates only: never Cartesian-join multi-topic update rows onto unrelated NCTs
                if len(aff) == 1:
                    for nct in NCT_RE.findall(" ".join(r.values())):
                        _add(nct, aff[0])
    return nct_to_eals


def build_ledger() -> list[dict[str, str]]:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    ver = _clean_text(lock.get("schema_version", "2.5.0"))
    ncts_dict: dict[str, dict] = lock.get("ncts", {})
    reg_index = _index_ncts_from_registries()

    rows: list[dict[str, str]] = []
    for nct_id in sorted(ncts_dict):
        rec = ncts_dict[nct_id]
        status = _clean_text(rec.get("overall_status") or rec.get("status"))
        phases_raw = rec.get("phases") or []
        phases = ";".join(_clean_text(p) for p in phases_raw if _clean_text(p)) if isinstance(phases_raw, list) else _clean_text(phases_raw)
        enrollment = "" if rec.get("enrollment") is None else str(rec["enrollment"])
        has_results = "true" if rec.get("has_results") is True else ("false" if rec.get("has_results") is False else "")

        if nct_id in TRIAL_ROLE_OVERRIDES:
            ov_eals, role = TRIAL_ROLE_OVERRIDES[nct_id]
            eals_str = "EXTERNAL_WATCH" if ov_eals == "EXTERNAL_WATCH" else ";".join(sorted(set(ov_eals.split(";"))))
        else:
            linked = sorted(reg_index.get(nct_id, set()))
            if linked:
                eals_str = ";".join(linked)
                role = "PORTFOLIO_CATALYST" if status in ACTIVE_STATUSES else "PORTFOLIO_BENCHMARK_OR_HISTORY"
            else:
                eals_str = "EXTERNAL_WATCH"
                role = "EXTERNAL_WATCHLIST" if status in ACTIVE_STATUSES else "HISTORICAL_OR_COMPARATOR_REFERENCE"

        rows.append({
            "nct_id": nct_id,
            "official_title": _clean_text(rec.get("title")),
            "overall_status": status,
            "phases": phases or "NA",
            "enrollment": enrollment,
            "has_results": has_results,
            "primary_completion_date": _clean_text(rec.get("primary_completion_date")),
            "completion_date": _clean_text(rec.get("completion_date")),
            "last_update_post_date": _clean_text(rec.get("last_update_post_date")),
            "sponsor": _clean_text(rec.get("sponsor")),
            "affected_eals_ids": eals_str,
            "trial_role": role,
            "lock_schema_version": ver,
        })

    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def main() -> None:
    rows = build_ledger()
    n_active = sum(1 for r in rows if r["overall_status"] in ACTIVE_STATUSES)
    n_res = sum(1 for r in rows if r["has_results"] == "true")
    print(f"PASS build_clinical_trials_ledger: {len(rows)} NCTs ({n_active} active/recruiting, {n_res} has_results=true) -> {OUT_CSV.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
