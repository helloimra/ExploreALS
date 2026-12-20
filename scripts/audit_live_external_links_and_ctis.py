"""Pre-release offline & opt-in live audit for orphan lock DOIs, patent HTTP resolution, ESTIMATED trial qualifiers, and dual-registered EU CTIS halts.

Usage:
    python scripts/audit_live_external_links_and_ctis.py --offline
    python scripts/audit_live_external_links_and_ctis.py --live --max-live-ctis 15
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

PATENT_RE = re.compile(r"\b(?:WO\d{10}[A-Z]\d|US\d{7,11}[A-Z]\d?|EP\d{6,8}[A-Z]\d?|CA\d{7}[A-Z]\d?)\b")
NCT_RE = re.compile(r"\bNCT\d{8}\b")
USER_AGENT = "ExploreALS-Audit/2.19.3 (mailto:ricardo.agoga@proton.me)"


def find_orphan_lock_dois(root: Path) -> list[str]:
    """Return locked DOIs in schemas/verified_citations_lock.json['dois'] with zero references across active repo files."""
    lock_fp = root / "schemas" / "verified_citations_lock.json"
    if not lock_fp.is_file():
        return []
    lock = json.loads(lock_fp.read_text(encoding="utf-8-sig"))
    pmid_linked_dois = {
        str((rec or {}).get("doi") or "").lower().strip()
        for rec in (lock.get("pmids") or {}).values()
        if str((rec or {}).get("doi") or "").strip()
    }
    dois = sorted(str(d) for d in (lock.get("dois") or {}).keys() if str(d).lower().strip() not in pmid_linked_dois)
    if not dois:
        return []
    corpus_parts: list[str] = []
    scan_dirs = [
        root / "registries",
        root / "scripts",
        root / "pipelines",
        root / "work" / "phase4_final_synthesis" / "scripts",
        root / "work" / "phase4_final_synthesis" / "outputs",
        root / "docs",
        root / "reports" / "github_pages" / "docs",
    ]
    seen_files: set[Path] = set()
    for d in scan_dirs:
        if not d.is_dir():
            continue
        for fp in d.rglob("*"):
            if fp.is_file() and fp.suffix.lower() in {".csv", ".py", ".json", ".html", ".md"} and fp not in seen_files:
                seen_files.add(fp)
                try:
                    corpus_parts.append(fp.read_text(encoding="utf-8", errors="ignore").lower())
                except OSError:
                    continue
    corpus = "\n".join(corpus_parts)
    return [d for d in dois if d.lower() not in corpus]


def collect_active_patents(root: Path) -> list[str]:
    """Extract sorted unique patent publication IDs cited across active registries and monograph specs."""
    found: set[str] = set()
    targets: list[Path] = [
        root / "registries" / "phase4_unified_portfolio.csv",
        root / "registries" / "living_evidence_updates.csv",
        root / "registries" / "statistical_models_and_contrasts.csv",
    ]
    spec_dir = root / "work" / "phase4_final_synthesis" / "scripts"
    if spec_dir.is_dir():
        targets.extend(sorted(spec_dir.glob("_monograph_specs_*.py")))
        targets.extend(sorted(spec_dir.glob("_triage_v2_*.py")))
    for fp in targets:
        if fp.is_file():
            found.update(PATENT_RE.findall(fp.read_text(encoding="utf-8", errors="ignore")))
    return sorted(found)


def collect_ctis_priority_queue(root: Path) -> tuple[list[dict[str, str]], list[str]]:
    """Return (active/suspended/terminated Phase 2/3 ALS CT.gov trials for EU CTIS cross-check, tracked EUCT IDs)."""
    ct_fp = root / "registries" / "clinical_trials_ledger.csv"
    priority: list[dict[str, str]] = []
    if ct_fp.is_file():
        with ct_fp.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                st = str(row.get("overall_status", "")).upper().strip()
                phase = str(row.get("phases", "")).upper()
                scope = str(row.get("indication_scope", "")).upper().strip()
                has_res = str(row.get("has_results", "")).lower().strip()
                if (
                    scope == "ALS_CLINICAL"
                    and st in {"ACTIVE_NOT_RECRUITING", "SUSPENDED", "TERMINATED"}
                    and has_res != "true"
                    and ("PHASE2" in phase or "PHASE3" in phase)
                ):
                    priority.append({
                        "nct_id": row.get("nct_id", ""),
                        "status": st,
                        "phases": phase,
                        "sponsor": row.get("sponsor", ""),
                        "last_update_post_date": row.get("last_update_post_date", ""),
                        "title": row.get("brief_title", ""),
                    })
    priority.sort(key=lambda r: (r["last_update_post_date"], r["nct_id"]), reverse=True)
    intl_fp = root / "cache" / "api_snapshots" / "international_trials_ledger.json"
    euct_ids: list[str] = []
    if intl_fp.is_file():
        intl = json.loads(intl_fp.read_text(encoding="utf-8-sig"))
        for tr in intl.get("trials") or []:
            tid = str(tr.get("nct") or "")
            if tid.upper().startswith("EUCT:"):
                euct_ids.append(tid.split(":", 1)[1].strip())
    return priority, sorted(set(euct_ids))


def audit_estimated_enrollment_qualifiers(root: Path, min_release: tuple[int, int, int] = (2, 10, 0)) -> list[dict[str, str]]:
    """Flag recent living_evidence_updates rows citing recruiting/not-yet-recruiting NCTs with bare N=<count> and no planned/estimated qualifier."""
    ct_fp = root / "registries" / "clinical_trials_ledger.csv"
    lu_fp = root / "registries" / "living_evidence_updates.csv"
    if not ct_fp.is_file() or not lu_fp.is_file():
        return []
    est_trials: dict[str, int] = {}
    with ct_fp.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            st = str(row.get("overall_status", "")).upper().strip()
            ecnt = str(row.get("enrollment", "")).strip()
            enrt = str(row.get("enrollment_type", "")).upper().strip()
            if (enrt == "ESTIMATED" or st in {"NOT_YET_RECRUITING", "RECRUITING", "ENROLLING_BY_INVITATION"}) and ecnt.isdigit() and int(ecnt) > 0:
                est_trials[row["nct_id"].strip().upper()] = int(ecnt)
    flags: list[dict[str, str]] = []
    qual_re = re.compile(
        r"\b(?:planned|estimated|target|enrolling|recruiting|up\s+to|projected|not\s+yet\s+recruiting|published\s+N\s*=\s*\d+\s+completed)\b",
        re.I,
    )
    with lu_fp.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            m_ver = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", str(row.get("release_tag", "")).strip())
            if not m_ver:
                continue
            vt = (int(m_ver.group(1)), int(m_ver.group(2)), int(m_ver.group(3)))
            if vt < min_release:
                continue
            txt = " ".join(str(row.get(k, "")) for k in ("headline", "new_evidence_or_revision", "portfolio_and_gate_consequence"))
            for m in NCT_RE.finditer(txt):
                nct = m.group(0).upper()
                if nct not in est_trials:
                    continue
                cnt = est_trials[nct]
                win = txt[max(0, m.start() - 45): min(len(txt), m.end() + 55)]
                if re.search(rf"\bN\s*=\s*{cnt}\b", win) and not qual_re.search(win):
                    flags.append({
                        "update_id": row.get("update_id", ""),
                        "nct_id": nct,
                        "estimated_count": str(cnt),
                        "snippet": win.strip(),
                    })
    return flags


def check_patent_http_live(patent_id: str, timeout: float = 12.0) -> dict[str, object]:
    """HTTP-check a patent ID against Google Patents to catch 404 kind-code mismatches (e.g., WO*A1 vs A2)."""
    url = f"https://patents.google.com/patent/{urllib.parse.quote(patent_id)}/en"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return {"patent_id": patent_id, "status": resp.status, "ok": 200 <= resp.status < 400, "url": url}
    except urllib.error.HTTPError as exc:
        if exc.code == 405:
            req_get = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req_get, timeout=timeout) as resp:
                    return {"patent_id": patent_id, "status": resp.status, "ok": 200 <= resp.status < 400, "url": url}
            except urllib.error.HTTPError as exc2:
                return {"patent_id": patent_id, "status": exc2.code, "ok": False, "url": url}
        return {"patent_id": patent_id, "status": exc.code, "ok": False, "url": url}
    except Exception as exc:  # noqa: BLE001
        return {"patent_id": patent_id, "status": None, "ok": False, "error": str(exc), "url": url}


def check_eu_ctis_live(ct_number: str, timeout: float = 15.0) -> dict[str, object]:
    """Retrieve public EU CTIS dossier metadata including events.temporaryHaltList and correctiveMeasures."""
    url = f"https://euclinicaltrials.eu/ctis-public-api/retrieve/{urllib.parse.quote(ct_number)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        return parse_eu_ctis_payload(ct_number, payload)
    except Exception as exc:  # noqa: BLE001
        return {"ct_number": ct_number, "ok": False, "error": str(exc)}


def parse_eu_ctis_payload(ct_number: str, payload: dict[str, object]) -> dict[str, object]:
    """Extract normalized temporary-halt and corrective-measure summaries from an EU CTIS /retrieve JSON."""
    events = payload.get("events") if isinstance(payload.get("events"), dict) else {}
    halts = events.get("temporaryHaltList") or payload.get("temporaryHaltList") or []
    measures = events.get("correctiveMeasures") or payload.get("correctiveMeasures") or []
    halt_countries = sorted(
        {
            str(m.get("mscCountryName"))
            for h in halts
            if isinstance(h, dict)
            for m in (h.get("mscList") or [])
            if isinstance(m, dict) and m.get("mscCountryName")
        }
    )
    return {
        "ct_number": ct_number,
        "ok": True,
        "ct_status": payload.get("ctStatus"),
        "n_temporary_halts": len(halts),
        "n_corrective_measures": len(measures),
        "halt_countries": halt_countries,
        "temporary_halts_summary": [
            {
                "halt_date": h.get("haltDate") or h.get("temporaryHaltDate"),
                "submission_date": h.get("submissionDate"),
                "benefit_risk_change": h.get("isBenefitRiskBalanceChange"),
                "treatment_stopped": h.get("isTreatmentStopped"),
                "msc_count": len(h.get("mscList") or []),
            }
            for h in halts[:12]
            if isinstance(h, dict)
        ],
    }


def audit_intl_eu_ctis_snapshot(root: Path) -> list[str]:
    """Verify dual-registered EU CTIS halt/suspension snapshot records (UNITE-ALS, AB23005, AB19001)."""
    intl_fp = root / "cache" / "api_snapshots" / "international_trials_ledger.json"
    if not intl_fp.is_file():
        return []
    intl = json.loads(intl_fp.read_text(encoding="utf-8-sig"))
    errs: list[str] = []
    by_id = {str(t.get("nct", "")).strip(): t for t in (intl.get("trials") or [])}
    unite = by_id.get("EUCT:2025-522580-15-00")
    if unite is None:
        errs.append("INTL_EUCT_MISSING: EUCT:2025-522580-15-00 absent from international_trials_ledger.json")
    else:
        if "NCT07023835" not in str(unite.get("cross", "")):
            errs.append("INTL_EUCT_CROSS: EUCT:2025-522580-15-00 must cross-link NCT07023835")
        if "zydus" not in str(unite.get("sp", "")).lower():
            errs.append(f"INTL_EUCT_SPONSOR: unexpected UNITE-ALS sponsor '{unite.get('sp')}'")
        if str(unite.get("st", "")).upper() == "TERMINATED" and not str(unite.get("cd", "")).strip():
            errs.append("INTL_EUCT_STATUS: EUCT:2025-522580-15-00 labeled TERMINATED without recorded end date")
    for euct_id, exp_nct, exp_st in (
        ("EUCT:2024-511244-12-01", "NCT07174492", "SUSPENDED"),
        ("EUCT:2024-516671-33-00", "NCT03127267", "HALTED"),
    ):
        rec = by_id.get(euct_id)
        if rec is None:
            errs.append(f"INTL_EUCT_MISSING: {euct_id} absent from international_trials_ledger.json")
            continue
        if exp_nct not in str(rec.get("cross", "")):
            errs.append(f"INTL_EUCT_CROSS: {euct_id} must cross-link {exp_nct}")
        if "ab science" not in str(rec.get("sp", "")).lower():
            errs.append(f"INTL_EUCT_SPONSOR: unexpected sponsor '{rec.get('sp')}' on {euct_id}")
        if str(rec.get("st", "")).upper() != exp_st:
            errs.append(f"INTL_EUCT_STATUS: {euct_id} expected {exp_st}, got {rec.get('st')}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description="ExploreALS offline & opt-in live audit for orphan DOIs, patents, ESTIMATED N, and EU CTIS halts.")
    ap.add_argument("--live", action="store_true", help="Perform live HTTP checks against Google Patents and EU CTIS public API.")
    ap.add_argument("--offline", action="store_true", help="Run fast deterministic offline checks only (default when --live is unset).")
    ap.add_argument("--strict-orphans", action="store_true", help="Exit non-zero if any zero-reference orphan DOI exists in verified_citations_lock.json.")
    ap.add_argument("--max-live-patents", type=int, default=60, help="Max patent IDs to HTTP-check in --live mode.")
    ap.add_argument("--extra-euct", action="append", default=[], help="Additional dual-registered EU CTIS IDs to verify in --live mode.")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON audit receipt (LF-only).")
    args = ap.parse_args()

    orphans = find_orphan_lock_dois(ROOT)
    patents = collect_active_patents(ROOT)
    ctis_queue, tracked_euct = collect_ctis_priority_queue(ROOT)
    est_flags = audit_estimated_enrollment_qualifiers(ROOT)
    intl_ctis_errs = audit_intl_eu_ctis_snapshot(ROOT)

    report: dict[str, object] = {
        "mode": "live" if args.live else "offline",
        "orphan_lock_dois_count": len(orphans),
        "orphan_lock_dois_sample": orphans[:25],
        "active_patents_count": len(patents),
        "active_patents": patents,
        "ctgov_dual_reg_ctis_priority_count": len(ctis_queue),
        "ctgov_dual_reg_ctis_priority_queue": ctis_queue[:25],
        "tracked_euct_ids": tracked_euct,
        "estimated_enrollment_unqualified_flags": est_flags,
        "intl_eu_ctis_snapshot_errors": intl_ctis_errs,
    }

    hard_failures: list[str] = list(intl_ctis_errs)
    if args.strict_orphans and orphans:
        hard_failures.append(f"ORPHAN_LOCK_DOIS: {len(orphans)} zero-reference DOIs (sample: {orphans[:5]})")

    if args.live:
        pat_res = [check_patent_http_live(pid) for pid in patents[: args.max_live_patents]]
        bad_pats = [r for r in pat_res if not r.get("ok")]
        all_euct = sorted(set(tracked_euct) | {str(x).strip() for x in (args.extra_euct or []) if str(x).strip()})
        euct_res = [check_eu_ctis_live(cid) for cid in all_euct]
        report["live_patent_checks"] = {"checked": len(pat_res), "failed_count": len(bad_pats), "failed": bad_pats}
        report["live_eu_ctis_tracked"] = euct_res
        for bp in bad_pats:
            hard_failures.append(f"PATENT_HTTP_FAIL[{bp['patent_id']}]: status={bp.get('status')} err={bp.get('error')}")

    report["hard_failures"] = hard_failures
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        f"EXTERNAL_AUDIT [{report['mode']}]: orphan_dois={len(orphans)}, active_patents={len(patents)}, "
        f"ctgov_ctis_priority={len(ctis_queue)}, tracked_euct={len(tracked_euct)}, "
        f"est_unqualified_flags={len(est_flags)}, hard_failures={len(hard_failures)}"
    )
    if est_flags:
        for fl in est_flags[:10]:
            print(f"  EST_FLAG: {fl['update_id']} {fl['nct_id']} (ESTIMATED N={fl['estimated_count']}): {fl['snippet']!r}")
    for hf in hard_failures:
        print(f"  FAIL: {hf}")
    return 1 if hard_failures else 0


if __name__ == "__main__":
    sys.exit(main())
