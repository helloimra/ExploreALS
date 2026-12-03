"""Offline-first public biomedical REST API client (stdlib urllib.request, zero external CLI dependencies).

Defaults strictly to loading SHA-256-verified JSON snapshots from `cache/api_snapshots/` or canonical
`work/**/outputs/` artifacts; only contacts public HTTPS endpoints when `live_api=True` is explicitly passed,
writing live comparison responses to `work/.live_api_check/` without mutating frozen v1.2 snapshots.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def repo_root_from_here() -> Path:
    return Path(__file__).resolve().parents[2]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _http_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 25) -> Any:
    req_headers = {"Accept": "application/json", "User-Agent": "ExploreALS-Reproducibility/1.2"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_or_check_snapshot(
    snapshot_relpath: str | Path,
    live_url: str | None = None,
    *,
    live_api: bool = False,
    expected_sha256: str | None = None,
    requires_alphagenome_key: bool = False,
    root: Path | None = None,
) -> dict[str, Any]:
    base = root or repo_root_from_here()
    snap_path = base / snapshot_relpath
    if not live_api:
        if not snap_path.is_file():
            raise FileNotFoundError(f"Frozen API snapshot missing: {snap_path}")
        if expected_sha256:
            actual = sha256_file(snap_path)
            if actual != expected_sha256:
                raise ValueError(f"SHA-256 mismatch on {snapshot_relpath}: {actual} != {expected_sha256}")
        return json.loads(snap_path.read_text(encoding="utf-8"))

    if requires_alphagenome_key and not os.environ.get("ALPHAGENOME_API_KEY"):
        if snap_path.is_file():
            return json.loads(snap_path.read_text(encoding="utf-8"))
        raise EnvironmentError("ALPHAGENOME_API_KEY unset and frozen snapshot unavailable.")

    if not live_url:
        return json.loads(snap_path.read_text(encoding="utf-8"))

    headers: dict[str, str] = {}
    if requires_alphagenome_key:
        headers["Authorization"] = f"Bearer {os.environ['ALPHAGENOME_API_KEY']}"
    payload = _http_get_json(live_url, headers=headers)
    check_dir = base / "work" / ".live_api_check"
    check_dir.mkdir(parents=True, exist_ok=True)
    out_file = check_dir / Path(snapshot_relpath).name
    wrapped = {
        "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "canonical_url": live_url,
        "response": payload,
    }
    out_file.write_text(json.dumps(wrapped, indent=2, sort_keys=True), encoding="utf-8")
    return wrapped


def build_europepmc_url(pmids_or_dois: list[str]) -> str:
    clauses = []
    for tok in pmids_or_dois:
        clean = tok.strip()
        if clean.upper().startswith("PMID:"):
            clauses.append(f'EXT_ID:{clean.split(":", 1)[1]}')
        elif clean.upper().startswith("PMC"):
            clauses.append(f"PMCID:{clean}")
        elif clean.upper().startswith("DOI:"):
            clauses.append(f'DOI:"{clean.split(":", 1)[1]}"')
        else:
            clauses.append(f'"{clean}"')
    q = urllib.parse.quote(" OR ".join(clauses))
    return f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&resultType=core&format=json"


def build_ctgov_study_url(nct_id: str) -> str:
    return f"https://clinicaltrials.gov/api/v2/studies/{nct_id.strip().upper()}"


def build_chembl_molecule_url(chembl_id: str) -> str:
    return f"https://www.ebi.ac.uk/chembl/api/data/molecule/{chembl_id.strip().upper()}.json"


def normalize_scientific_punctuation(text: Any) -> str:
    """Normalize Lancet-style interpunct decimals (0·49 -> 0.49), Unicode minus (U+2212 -> '-'), and U+00A0 NBSP.

    Preserves non-decimal interpuncts (e.g., 'A · B') while preventing silent regex misses on British-journal abstracts.
    """
    import re as _re

    if text is None:
        return ""
    s = str(text).replace("\u2212", "-").replace("\u00a0", " ")
    return _re.sub(r"(?<=\d)\u00b7(?=\d)", ".", s)


def _clean_api_text(val: Any) -> str:
    import html as _html
    import re as _re

    if val is None:
        return ""
    s = _html.unescape(str(val))
    s = _re.sub(r"</?(?:i|b|sup|sub|em|strong|p|br)\b[^>]*>", "", s, flags=_re.I)
    s = s.replace("\\<", "<").replace("\\>", ">").replace("\\&", "&")
    return _re.sub(r"\s+", " ", s).strip()


def sanitize_ctgov_results(obj: Any) -> Any:
    """Recursively normalize CT.gov APIv2 resultsSection quirks ('==0.9203', 'p ==', '\\<', and inline HTML tags)."""
    import re as _re

    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k == "p_value_raw" and v is not None:
                cleaned = _re.sub(r"^=+\s*", "", _clean_api_text(v)).strip()
                out[k] = cleaned or None
            else:
                out[k] = sanitize_ctgov_results(v)
        return out
    if isinstance(obj, list):
        return [sanitize_ctgov_results(x) for x in obj]
    if isinstance(obj, str):
        s = _clean_api_text(obj)
        s = _re.sub(r"(?i)\b(p|q|fdr|padj|beta|or|hr|rr|rho|drr)\s*==\s*", r"\1=", s)
        return s
    return obj


def validate_europepmc_query(query: str) -> str:
    """Fail-loud guard rejecting PubMed bracket field syntax (e.g. [Title], [tiab], [PDAT]) in Europe PMC Lucene queries."""
    import re as _re

    q = str(query or "").strip()
    if not q:
        raise ValueError("EPMC_EMPTY_QUERY")
    bad = _re.findall(r"\[(?:Title(?:/Abstract)?|tiab|MeSH|PDAT|Author|Journal|All Fields)\]", q, flags=_re.I)
    if bad:
        raise ValueError(
            f"EPMC_PUBMED_BRACKET_SYNTAX: Europe PMC uses Lucene syntax (e.g. TITLE:\"...\"), not PubMed tags {bad}"
        )
    return q


def compute_search_title_precision(
    items: list[dict[str, Any]],
    pattern: str,
    *,
    top_k: int = 12,
    min_precision: float = 0.75,
    title_key: str = "title",
) -> dict[str, Any]:
    """Compute top-K title-match precision for a literature/registry sweep (replaces strawman hit_count > 0)."""
    import re as _re

    sample = list(items[:top_k])
    if not sample:
        return {"evaluated": 0, "matched": 0, "precision": 0.0, "min_precision": float(min_precision), "passed": False}
    rx = _re.compile(pattern, flags=_re.I)
    matched = sum(1 for it in sample if isinstance(it, dict) and rx.search(str(it.get(title_key) or "")))
    prec = round(matched / len(sample), 4)
    return {
        "evaluated": len(sample),
        "matched": matched,
        "precision": prec,
        "min_precision": float(min_precision),
        "passed": prec >= float(min_precision),
    }


def normalize_ctgov_study(raw_study: dict[str, Any], *, nct_id: str | None = None) -> dict[str, Any]:
    """Normalize a ClinicalTrials.gov APIv2 study JSON into one canonical schema + citation-lock entry.

    Guarantees both `status` and `overall_status` are always populated identically, extracts
    HTML-unescaped titles/sponsors/why_stopped/arm groups/interventions, and preserves exact
    enrollment/date/results flags without losing fields across wave scripts.
    """
    ps = raw_study.get("protocolSection") or {}
    ident = ps.get("identificationModule") or {}
    st = ps.get("statusModule") or {}
    des = ps.get("designModule") or {}
    arms_m = ps.get("armsInterventionsModule") or {}
    spons = (ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}

    resolved_nct = _clean_api_text(nct_id or ident.get("nctId")).upper()
    if not resolved_nct.startswith("NCT"):
        raise ValueError(f"INVALID_CTGOV_NCT_ID: got {resolved_nct!r}")
    overall_status = _clean_api_text(st.get("overallStatus")) or "UNKNOWN"
    brief_title = _clean_api_text(ident.get("briefTitle"))
    official_title = _clean_api_text(ident.get("officialTitle"))
    sponsor_name = _clean_api_text(spons.get("name"))
    why_stopped = _clean_api_text(st.get("whyStopped")) or None
    has_results = bool(raw_study.get("hasResults", False))
    enr = des.get("enrollmentInfo") or {}

    entry = {
        "nct_id": resolved_nct,
        "title": brief_title or official_title,
        "official_title": official_title or None,
        "sponsor": sponsor_name,
        "status": overall_status,
        "overall_status": overall_status,
        "why_stopped": why_stopped,
        "has_results": has_results,
        "enrollment": enr.get("count"),
        "enrollment_type": enr.get("type"),
        "phases": list(des.get("phases") or []),
        "start_date": (st.get("startDateStruct") or {}).get("date"),
        "primary_completion_date": (st.get("primaryCompletionDateStruct") or {}).get("date"),
        "completion_date": (st.get("completionDateStruct") or {}).get("date"),
        "last_update_post_date": (st.get("lastUpdatePostDateStruct") or {}).get("date"),
        "interventions": [_clean_api_text(iv.get("name")) for iv in (arms_m.get("interventions") or []) if iv.get("name")],
        "arm_groups": [
            {
                "label": _clean_api_text(ag.get("label")),
                "type": _clean_api_text(ag.get("type")) or None,
            }
            for ag in (arms_m.get("armGroups") or [])
            if ag.get("label")
        ],
        "url": f"https://clinicaltrials.gov/study/{resolved_nct}",
        "lock_entry": {
            "title": brief_title or official_title,
            "sponsor": sponsor_name,
            "status": overall_status,
            "overall_status": overall_status,
            "has_results": has_results,
        },
    }
    return entry


def build_primary_source_card(
    *,
    source_id: str,
    assay_compartment: str,
    denominators: dict[str, Any],
    model_system_and_age: str,
    flip_side_symmetry: dict[str, str],
) -> dict[str, Any]:
    """Fail-loud 4-field primary-source extraction card populated before writing any v1 verdict."""
    req_flip = ("protective_inhibited", "pathogenic_bypassed", "assay_ceiling_vs_falsification")
    if not str(source_id).strip():
        raise ValueError("PRIMARY_SOURCE_CARD_MISSING_SOURCE_ID")
    if not str(assay_compartment).strip():
        raise ValueError(f"PRIMARY_SOURCE_CARD_MISSING_COMPARTMENT: {source_id}")
    if not isinstance(denominators, dict) or not denominators:
        raise ValueError(f"PRIMARY_SOURCE_CARD_MISSING_DENOMINATORS: {source_id}")
    if not str(model_system_and_age).strip():
        raise ValueError(f"PRIMARY_SOURCE_CARD_MISSING_MODEL_SYSTEM: {source_id}")
    missing_f = [k for k in req_flip if not str(flip_side_symmetry.get(k) or "").strip()]
    if missing_f:
        raise ValueError(f"PRIMARY_SOURCE_CARD_INCOMPLETE_FLIP_SIDE ({source_id}): missing {missing_f}")
    return {
        "source_id": str(source_id).strip(),
        "assay_compartment": str(assay_compartment).strip(),
        "denominators": dict(denominators),
        "model_system_and_age": str(model_system_and_age).strip(),
        "flip_side_symmetry": {k: str(flip_side_symmetry[k]).strip() for k in req_flip},
    }


def assert_ctgov_program_concordance(
    program_label: str,
    expect_regex: str,
    normalized_study: dict[str, Any],
    *,
    fail_loud: bool = False,
) -> dict[str, Any]:
    """Verify a human drug/program label matches live CT.gov title + interventions (catches swapped NCT IDs)."""
    import re as _re

    nct_id = str(normalized_study.get("nct_id") or "").strip().upper()
    title = str(normalized_study.get("title") or "")
    ivs = [str(x) for x in (normalized_study.get("interventions") or []) if x]
    haystack = f"{title} {' '.join(ivs)}".strip()
    m = _re.search(expect_regex, haystack, flags=_re.I)
    ok = bool(m)
    res = {
        "nct_id": nct_id,
        "program": str(program_label),
        "expect_regex": str(expect_regex),
        "concordant": ok,
        "matched_token": m.group(0) if m else None,
        "title_excerpt": title[:120],
        "interventions_excerpt": ivs[:4],
    }
    if fail_loud and not ok:
        raise ValueError(
            f"CTGOV_PROGRAM_LABEL_MISMATCH: {nct_id} labeled {program_label!r} (expect /{expect_regex}/i) "
            f"did not match live CT.gov title={title!r} / interventions={ivs[:4]}"
        )
    return res


def compute_lock_delta_vs_baseline(
    current_lock: dict[str, Any],
    frozen_baseline_lock: dict[str, Any],
) -> dict[str, Any]:
    """Compute idempotent citation-lock deltas strictly against a frozen release baseline (never in-place mutated state)."""
    cur_pm = set((current_lock.get("pmids") or {}).keys())
    base_pm = set((frozen_baseline_lock.get("pmids") or {}).keys())
    cur_doi = {str(k).lower() for k in (current_lock.get("dois") or {}).keys()}
    base_doi = {str(k).lower() for k in (frozen_baseline_lock.get("dois") or {}).keys()}
    cur_nct = current_lock.get("ncts") or {}
    base_nct = frozen_baseline_lock.get("ncts") or {}
    cur_ban = set(current_lock.get("banned_mismatched_ids") or [])
    base_ban = set(frozen_baseline_lock.get("banned_mismatched_ids") or [])

    def _nct_gaps(nmap: dict[str, Any]) -> dict[str, int]:
        return {
            "n_ncts": len(nmap),
            "missing_title": sum(1 for v in nmap.values() if not isinstance(v, dict) or not v.get("title")),
            "missing_overall_status": sum(1 for v in nmap.values() if not isinstance(v, dict) or not v.get("overall_status")),
            "missing_has_results": sum(1 for v in nmap.values() if not isinstance(v, dict) or "has_results" not in v),
        }

    legacy_backfilled = sum(
        1
        for nid, old in base_nct.items()
        if not isinstance(old, dict) or not old.get("title") or not old.get("overall_status") or "has_results" not in old
    )
    return {
        "added_pmids": len(cur_pm - base_pm),
        "added_dois": len(cur_doi - base_doi),
        "added_ncts": len(set(cur_nct.keys()) - set(base_nct.keys())),
        "added_banned": len(cur_ban - base_ban),
        "legacy_ncts_backfilled": legacy_backfilled,
        "before_nct_gaps": _nct_gaps(base_nct),
        "after_nct_gaps": _nct_gaps(cur_nct),
        "totals": {
            "pmids": len(cur_pm),
            "dois": len(cur_doi),
            "ncts": len(cur_nct),
            "banned": len(cur_ban),
        },
    }
