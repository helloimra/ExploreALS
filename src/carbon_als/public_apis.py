"""Offline-first public biomedical REST API client (stdlib urllib.request, zero external CLI dependencies).

Defaults strictly to loading SHA-256-verified JSON snapshots from `cache/api_snapshots/` or canonical
`work/**/outputs/` artifacts; only contacts public HTTPS endpoints when `live_api=True` is explicitly passed,
writing live comparison responses to `work/.live_api_check/` without mutating frozen v1.2 snapshots.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence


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


_PREPRINT_DOI_RE = re.compile(
    r"^10\.(?:1101/(?:(?:19|20)\d{2}\.\d{2}\.\d{2}\.\d+|\d{5,8})(?:v\d+)?$|64898/|21203/rs\.3|31219/|26434/|31234/)",
    re.IGNORECASE,
)

_PREPRINT_SERVER_CANON: tuple[tuple[str, str], ...] = (
    ("medrxiv", "medRxiv"),
    ("biorxiv", "bioRxiv"),
    ("research square", "Research Square"),
    ("researchsquare", "Research Square"),
    ("chemrxiv", "ChemRxiv"),
    ("psyarxiv", "PsyArXiv"),
    ("osf preprints", "OSF Preprints"),
    ("osf.io", "OSF Preprints"),
    ("arxiv", "arXiv"),
    ("preprints.org", "Preprints.org"),
    ("ssrn", "SSRN"),
)


def resolve_preprint_server(
    crossref_msg: Mapping[str, Any] | None = None,
    *,
    doi: str | None = None,
    biorxiv_collection: Sequence[Mapping[str, Any]] | None = None,
) -> str | None:
    """Resolve canonical preprint server from Crossref `institution`/URLs, bioRxiv/medRxiv collection, and DOI prefix.

    Never guesses bioRxiv vs. medRxiv from shared CSHL/openRxiv prefixes (`10.1101/`, `10.64898/`) or `group-title`
    (which is a subject category like 'Neurology'), and returns `None` for non-preprint peer-reviewed journal articles.
    """
    cr = crossref_msg or {}

    def _match_token(raw: str | None) -> str | None:
        low = str(raw or "").strip().lower()
        if not low:
            return None
        for tok, canon in _PREPRINT_SERVER_CANON:
            if tok in low:
                return canon
        return None

    # 1. Crossref `institution` (may be a list[dict] or a single dict)
    inst_raw = cr.get("institution")
    inst_items = inst_raw if isinstance(inst_raw, list) else ([inst_raw] if isinstance(inst_raw, dict) else [])
    for it in inst_items:
        if isinstance(it, dict):
            hit = _match_token(it.get("name"))
            if hit:
                return hit

    # 2. bioRxiv/medRxiv API collection metadata
    coll = [x for x in (biorxiv_collection or []) if isinstance(x, Mapping)]
    if coll:
        hit = _match_token(coll[-1].get("server"))
        if hit:
            return hit

    # 3. Crossref URLs (`resource.primary.URL`, `URL`, `link[*].URL`)
    url_candidates: list[str] = []
    res_p = (cr.get("resource") or {}).get("primary") if isinstance(cr.get("resource"), Mapping) else None
    if isinstance(res_p, Mapping) and res_p.get("URL"):
        url_candidates.append(str(res_p["URL"]))
    if cr.get("URL"):
        url_candidates.append(str(cr["URL"]))
    for lk in cr.get("link") or []:
        if isinstance(lk, Mapping) and lk.get("URL"):
            url_candidates.append(str(lk["URL"]))
    for u in url_candidates:
        hit = _match_token(u)
        if hit:
            return hit

    # 4. Unambiguous non-CSHL preprint DOI prefixes
    norm = normalize_doi(doi or (cr.get("DOI") if isinstance(cr, Mapping) else None)).lower()
    if norm.startswith("10.21203/rs.3"):
        return "Research Square"
    if norm.startswith("10.26434/"):
        return "ChemRxiv"
    if norm.startswith("10.31234/"):
        return "PsyArXiv"
    if norm.startswith("10.31219/"):
        return "OSF Preprints"
    if norm.startswith("10.48550/"):
        return "arXiv"

    # 5. Crossref container-title / publisher if explicitly naming a single server (skip ambiguous CSHL)
    for raw_c in ((cr.get("container-title") or [""])[0], cr.get("publisher")):
        hit = _match_token(raw_c)
        if hit:
            return hit

    is_pp = is_preprint_doi(norm) or str(cr.get("type") or "").strip().lower() == "posted-content"
    return "Preprint" if is_pp else None


def normalize_doi(doi: str | None) -> str:
    """Normalize a DOI string by stripping whitespace and URL or `doi:` prefixes."""
    s = str(doi or "").strip()
    s = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", s, flags=re.IGNORECASE).strip()
    return s


def is_preprint_doi(doi: str | None) -> bool:
    """Return True iff `doi` matches a preprint server pattern (sparing CSHL Press journals & ISBN books)."""
    norm = normalize_doi(doi)
    return bool(norm and _PREPRINT_DOI_RE.match(norm))


def is_preprint_record(rec: Mapping[str, Any]) -> bool:
    """Recompute preprint status cleanly from DOI, pub_types, Crossref type, and journal without stale-flag ORs."""
    if is_preprint_doi(rec.get("doi")):
        return True
    pts = rec.get("pub_types") or rec.get("publication_types") or []
    if any(str(t).strip().lower() == "preprint" for t in pts):
        return True
    if str(rec.get("crossref_type") or rec.get("type") or "").strip().lower() == "posted-content":
        return True
    j_low = str(rec.get("journal") or "").strip().lower()
    if any(tok in j_low for tok in ("biorxiv", "medrxiv", "research square", "preprint")):
        return True
    return False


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
    conds_m = ps.get("conditionsModule") or {}
    arms_m = ps.get("armsInterventionsModule") or {}
    om = ps.get("outcomesModule") or {}
    spons = (ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}

    resolved_nct = _clean_api_text(nct_id or ident.get("nctId")).upper()
    if not resolved_nct.startswith("NCT"):
        raise ValueError(f"INVALID_CTGOV_NCT_ID: got {resolved_nct!r}")
    study_type = _clean_api_text(des.get("studyType")) or "UNKNOWN"
    patient_registry = bool(des.get("patientRegistry", False))
    overall_status = _clean_api_text(st.get("overallStatus")) or "UNKNOWN"
    brief_title = _clean_api_text(ident.get("briefTitle"))
    official_title = _clean_api_text(ident.get("officialTitle"))
    sponsor_name = _clean_api_text(spons.get("name"))
    why_stopped = _clean_api_text(st.get("whyStopped")) or None
    has_results = bool(raw_study.get("hasResults", False))
    enr = des.get("enrollmentInfo") or {}
    conditions = [_clean_api_text(c) for c in (conds_m.get("conditions") or []) if _clean_api_text(c)]
    secondary_ids = [
        _clean_api_text(x.get("id"))
        for x in (ident.get("secondaryIdInfos") or [])
        if isinstance(x, dict) and _clean_api_text(x.get("id"))
    ]
    primary_outcomes = [
        {"measure": _clean_api_text(po.get("measure")), "time_frame": _clean_api_text(po.get("timeFrame"))}
        for po in (om.get("primaryOutcomes") or [])
        if isinstance(po, dict) and (_clean_api_text(po.get("measure")) or _clean_api_text(po.get("timeFrame")))
    ]

    results_highlights: dict[str, Any] | None = None
    res_sec = raw_study.get("resultsSection")
    if has_results and isinstance(res_sec, dict):
        om_mod = res_sec.get("outcomeMeasuresModule") or {}
        ae_mod = res_sec.get("adverseEventsModule") or {}
        om_titles = [
            _clean_api_text(o.get("title"))
            for o in (om_mod.get("outcomeMeasures") or [])
            if isinstance(o, dict) and _clean_api_text(o.get("title"))
        ]
        outcome_measures = [
            {
                "type": _clean_api_text(o.get("type")) or None,
                "title": _clean_api_text(o.get("title")),
                "description": _clean_api_text(o.get("description")) or None,
                "time_frame": _clean_api_text(o.get("timeFrame")) or None,
            }
            for o in (om_mod.get("outcomeMeasures") or [])
            if isinstance(o, dict) and _clean_api_text(o.get("title"))
        ]
        ae_groups = [
            {
                "title": _clean_api_text(g.get("title")),
                "serious_affected": g.get("seriousNumAffected"),
                "serious_at_risk": g.get("seriousNumAtRisk"),
                "other_affected": g.get("otherNumAffected"),
            }
            for g in (ae_mod.get("eventGroups") or [])
            if isinstance(g, dict)
        ]
        tot_grp = next((g for g in ae_groups if str(g.get("title") or "").strip().lower() == "total"), None)
        if tot_grp is not None:
            tot_s_aff = tot_grp.get("serious_affected")
            tot_s_risk = tot_grp.get("serious_at_risk")
        else:
            s_aff_vals = [int(g["serious_affected"]) for g in ae_groups if isinstance(g.get("serious_affected"), int)]
            s_risk_vals = [int(g["serious_at_risk"]) for g in ae_groups if isinstance(g.get("serious_at_risk"), int)]
            tot_s_aff = sum(s_aff_vals) if s_aff_vals else None
            tot_s_risk = sum(s_risk_vals) if s_risk_vals else None
        top_serious = [
            {
                "term": _clean_api_text(ev.get("term")),
                "counts": [int(st_e.get("numAffected") or 0) for st_e in (ev.get("stats") or []) if isinstance(st_e, dict)],
            }
            for ev in (ae_mod.get("seriousEvents") or [])[:15]
            if isinstance(ev, dict) and _clean_api_text(ev.get("term"))
        ]
        results_highlights = {
            "n_outcome_measures": len(om_titles),
            "outcome_measure_titles": om_titles,
            "outcome_measures": outcome_measures,
            "ae_event_groups": ae_groups,
            "total_serious_affected": tot_s_aff,
            "total_serious_at_risk": tot_s_risk,
            "top_serious_events": top_serious,
        }

    entry = {
        "nct_id": resolved_nct,
        "study_type": study_type,
        "patient_registry": patient_registry,
        "title": brief_title or official_title,
        "official_title": official_title or None,
        "sponsor": sponsor_name,
        "status": overall_status,
        "overall_status": overall_status,
        "why_stopped": why_stopped,
        "has_results": has_results,
        "results_highlights": results_highlights,
        "enrollment": enr.get("count"),
        "enrollment_type": enr.get("type"),
        "phases": list(des.get("phases") or []),
        "conditions": conditions,
        "secondary_ids": secondary_ids,
        "n_primary_outcomes": len(primary_outcomes),
        "primary_outcomes": primary_outcomes,
        "start_date": (st.get("startDateStruct") or {}).get("date"),
        "primary_completion_date": (st.get("primaryCompletionDateStruct") or {}).get("date"),
        "primary_completion_date_type": (st.get("primaryCompletionDateStruct") or {}).get("type"),
        "completion_date": (st.get("completionDateStruct") or {}).get("date"),
        "completion_date_type": (st.get("completionDateStruct") or {}).get("type"),
        "last_update_post_date": (st.get("lastUpdatePostDateStruct") or {}).get("date"),
        "interventions": [_clean_api_text(iv.get("name")) for iv in (arms_m.get("interventions") or []) if iv.get("name")],
        "intervention_details": [
            {
                "name": _clean_api_text(iv.get("name")),
                "type": _clean_api_text(iv.get("type")) or None,
                "description": _clean_api_text(iv.get("description")) or None,
            }
            for iv in (arms_m.get("interventions") or [])
            if isinstance(iv, dict) and _clean_api_text(iv.get("name"))
        ],
        "intervention_count": len([iv for iv in (arms_m.get("interventions") or []) if isinstance(iv, dict) and _clean_api_text(iv.get("name"))]),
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


def should_surface_clinical_trial_benchmark(
    trial: dict[str, Any],
    *,
    cutoff_year: int = 2018,
    min_enrollment: int = 20,
) -> tuple[bool, str]:
    """Prevent hard start-date cutoffs from silently burying major multi-year ALS RCTs completing/terminating >= cutoff_year.

    Returns `(surface_bool, reason_code)`:
      - True when `start_year >= cutoff_year` (`MODERN_START_GE_CUTOFF`),
      - True when `completion_year >= cutoff_year` and `enrollment >= min_enrollment` on `COMPLETED`/`TERMINATED` trials
        (`MULTIYEAR_BENCHMARK_COMPLETED_OR_TERMINATED_GE_CUTOFF`, catching e.g. Corticotropin N=143 2017->2019 & Tocilizumab N=22 2015->2018),
      - True when `has_results is True` and `enrollment >= min_enrollment` and latest trial year `>= cutoff_year` (`HAS_POSTED_RESULTS_GE_CUTOFF`),
      - False otherwise (`BELOW_CUTOFF_OR_UNDERPOWERED_LEGACY`).
    """
    def _yr(val: Any) -> int | None:
        s = str(val or "").strip()[:4]
        return int(s) if s.isdigit() else None

    sy = _yr(trial.get("start_date"))
    cy = _yr(trial.get("completion_date")) or _yr(trial.get("primary_completion_date"))
    st = str(trial.get("overall_status") or trial.get("status") or "").strip().upper()
    enr_raw = trial.get("enrollment") if trial.get("enrollment") is not None else trial.get("enrollment_count")
    enr = int(enr_raw) if isinstance(enr_raw, (int, float)) and not isinstance(enr_raw, bool) else 0
    has_res = bool(trial.get("has_results"))

    if sy is not None and sy >= int(cutoff_year):
        return True, "MODERN_START_GE_CUTOFF"
    if cy is not None and cy >= int(cutoff_year) and enr >= int(min_enrollment) and st in ("COMPLETED", "TERMINATED", "ACTIVE_NOT_RECRUITING", "RECRUITING"):
        return True, "MULTIYEAR_BENCHMARK_COMPLETED_OR_TERMINATED_GE_CUTOFF"
    if has_res and enr >= int(min_enrollment) and cy is not None and cy >= int(cutoff_year):
        return True, "HAS_POSTED_RESULTS_GE_CUTOFF"
    return False, "BELOW_CUTOFF_OR_UNDERPOWERED_LEGACY"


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


def diff_ctgov_vs_locked_ledger(
    live_study: dict[str, Any],
    locked_row: dict[str, Any],
    *,
    fields: tuple[str, ...] = (
        "overall_status",
        "phases",
        "enrollment",
        "has_results",
        "primary_completion_date",
        "completion_date",
        "last_update_post_date",
    ),
) -> dict[str, dict[str, str]]:
    """Compute explicit field-level diffs between a live CT.gov study dict and a locked clinical_trials_ledger row.

    Separates substantive timeline/status/enrollment changes (e.g., NCT04562831 primary completion slip)
    from metadata-only timestamp refreshes (e.g., NCT07660614 last_update_post_date only).
    """
    diffs: dict[str, dict[str, str]] = {}
    for fld in fields:
        old_raw = locked_row.get(fld)
        new_raw = live_study.get(fld)
        if fld == "has_results":
            old_v = str(old_raw if old_raw is not None else "").strip().lower()
            new_v = str(new_raw if new_raw is not None else "").strip().lower()
        elif fld == "phases":
            old_v = str(old_raw if old_raw is not None else "").strip()
            if isinstance(new_raw, list):
                joined = ";".join(str(x).strip() for x in new_raw if str(x).strip())
                new_v = joined or ("NA" if old_v == "NA" else "")
            else:
                new_v = "" if new_raw is None else str(new_raw).strip()
        else:
            old_v = "" if old_raw is None else str(old_raw).strip()
            new_v = "" if new_raw is None else str(new_raw).strip()
        if old_v != new_v:
            diffs[fld] = {"locked_192_ledger": old_v, "live_ctgov": new_v}
    return diffs


def resolve_preprint_canonical_author(
    *,
    crossref_msg: dict[str, Any] | None = None,
    biorxiv_collection: list[dict[str, Any]] | None = None,
    epmc_rec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Deterministically resolve preprint canonical first author, latest vs v1 dates, and journal upgrade DOI.

    Always prioritizes Crossref `author[0]` over bioRxiv `authors[0]` because bioRxiv's REST API
    occasionally lists the corresponding senior author first (e.g., Polymenidou ahead of Zbinden on PPR1334382).
    Also reads `biorxiv_collection[-1]` for the latest revision while preserving `collection[0]` as `v1_date`.
    """
    cr = crossref_msg or {}
    coll = [x for x in (biorxiv_collection or []) if isinstance(x, dict)]
    ep = epmc_rec or {}

    def _norm_comma_author(raw: str) -> str:
        s = _clean_api_text(raw)
        if "," in s:
            sn, ini = [x.strip() for x in s.split(",", 1)]
            return f"{sn} {ini.replace('.', '').strip()[:1]}".strip() if ini else sn
        return s

    cr_first = ""
    if cr.get("author") and isinstance(cr["author"], list) and isinstance(cr["author"][0], dict):
        a0 = cr["author"][0]
        fam = _clean_api_text(a0.get("family"))
        giv = _clean_api_text(a0.get("given"))
        if fam:
            cr_first = _clean_api_text(f"{fam} {giv[:1]}")

    ep_first = ""
    if ep.get("authorString"):
        ep_first = _norm_comma_author(str(ep["authorString"]).split(",")[0])

    bx_first = ""
    latest = coll[-1] if coll else {}
    v1_rec = coll[0] if coll else {}
    if latest.get("authors"):
        bx_first = _norm_comma_author(str(latest["authors"]).split(";")[0])

    if cr_first:
        first_author = cr_first
        author_source = "Crossref_canonical_author0"
    elif ep_first:
        first_author = ep_first
        author_source = "EuropePMC_authorString"
    else:
        first_author = bx_first
        author_source = "bioRxiv_authors0_fallback" if bx_first else "UNRESOLVED"

    cr_surname = cr_first.split()[0].lower() if cr_first else ""
    bx_surname = bx_first.split()[0].lower() if bx_first else ""
    bx_diff = bool(cr_surname and bx_surname and cr_surname != bx_surname)

    rel = cr.get("relation") or {}
    cr_pub_doi = ""
    if isinstance(rel.get("is-preprint-of"), list) and rel["is-preprint-of"]:
        cr_pub_doi = _clean_api_text((rel["is-preprint-of"][0] or {}).get("id"))
    bx_pub_raw = _clean_api_text(latest.get("published"))
    bx_pub_doi = bx_pub_raw if bx_pub_raw and bx_pub_raw.upper() != "NA" else ""

    return {
        "first_author": first_author,
        "author_source": author_source,
        "biorxiv_author0_differs_from_crossref": bx_diff,
        "preprint_version": f"v{latest.get('version', len(coll))}" if coll else "v1",
        "latest_date": _clean_api_text(latest.get("date")),
        "v1_date": _clean_api_text(v1_rec.get("date")),
        "peer_reviewed_journal_doi": cr_pub_doi or bx_pub_doi,
    }


def extract_pubmed_article_ids(art: Any) -> dict[str, str]:
    """Extract an article's OWN PubMed IDs strictly from `./PubmedData/ArticleIdList/ArticleId`.

    Never uses `.//ArticleIdList/ArticleId` (which descends into `ReferenceList/Reference/ArticleIdList`
    and hijacks a cited paper's DOI or malformed numeric PMC ID onto the citing article) and validates
    that any returned `pmcid` matches `^PMC\\d+$`.
    """
    import re as _re

    pmid = ""
    doi = ""
    pmcid = ""
    for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
        id_type = str(aid.attrib.get("IdType") or "").strip().lower()
        val = str(aid.text or "").strip()
        if not val:
            continue
        if id_type == "pubmed" and not pmid and val.isdigit():
            pmid = val
        elif id_type == "doi" and not doi:
            doi = val
        elif id_type == "pmc" and not pmcid and _re.fullmatch(r"PMC\d+", val):
            pmcid = val
    return {"pmid": pmid, "doi": doi, "pmcid": pmcid}


def resolve_live_citations(
    keys: list[str],
    cache_path: str | Path | None = None,
    *,
    timeout: int = 25,
    _http_get_text: Any | None = None,
) -> dict[str, dict[str, Any]]:
    """Resolve PMID, Zenodo DOI, DataCite DOI, and Crossref/bioRxiv preprint citations live from primary APIs.

    Eliminates hand-typed bibliography dicts by fetching directly from:
      - NCBI PubMed `efetch` XML (including `PublicationTypeList` and `CommentsCorrectionsList`
        `RetractionIn`/`PartialRetractionIn`/`ErratumIn` notices, plus Crossref `is-preprint-of`
        for PubMed-indexed preprints),
      - Zenodo REST API (`DOI:10.5281/zenodo.<id>`),
      - DataCite REST API (`DOI:10.17632/<id>`),
      - Crossref + bioRxiv REST API (`DOI:<doi>` via `resolve_preprint_canonical_author`).
    Caches resolved entries with biosecurity screening via `write_safe_cache_json`.
    """
    import re as _re
    import xml.etree.ElementTree as _ET
    from carbon_als.io_guards import require_hit, write_safe_cache_json

    ua = {"User-Agent": "CarbonALS-PublicAPIs/2.6"}

    def _get_text(url: str) -> str:
        if _http_get_text is not None:
            return str(_http_get_text(url))
        req = urllib.request.Request(url, headers=ua)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")

    def _get_json(url: str) -> dict[str, Any]:
        return json.loads(_get_text(url))

    def _fetch_pmid(raw_id: str) -> dict[str, Any]:
        pid = _re.sub(r"^PMID[:\s]*", "", str(raw_id).strip(), flags=_re.I)
        xml_txt = _get_text(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pid}&retmode=xml")
        rt = _ET.fromstring(xml_txt)
        art = require_hit(rt.find(".//PubmedArticle"), f"PubMedArticle_{pid}")
        title_el = require_hit(art.find(".//ArticleTitle"), f"ArticleTitle_{pid}")
        title = _re.sub(r"\s+", " ", "".join(title_el.itertext())).strip()
        aus = [
            (
                f"{a.findtext('LastName') or ''} {a.findtext('Initials') or ''}".strip()
                or (a.findtext("CollectiveName") or "").strip()
            )
            for a in art.findall(".//AuthorList/Author")
            if a.findtext("LastName") or a.findtext("CollectiveName")
        ]
        journal = (art.findtext(".//Journal/ISOAbbreviation") or art.findtext(".//Journal/Title") or "").strip()
        y = (art.findtext(".//JournalIssue/PubDate/Year") or art.findtext(".//JournalIssue/PubDate/MedlineDate") or "").strip()
        m = (art.findtext(".//JournalIssue/PubDate/Month") or "").strip()
        d = (art.findtext(".//JournalIssue/PubDate/Day") or "").strip()
        pubdate = " ".join(x for x in (y, m, d) if x)
        pubtypes = [pt.text.strip() for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
        retraction_in = [
            val
            for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
            if cc.attrib.get("RefType") in ("RetractionIn", "PartialRetractionIn")
            for val in [(cc.findtext("PMID") or cc.findtext("RefSource") or "").strip()]
            if val
        ]
        erratum_in = [
            val
            for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
            if cc.attrib.get("RefType") == "ErratumIn"
            for val in [(cc.findtext("PMID") or cc.findtext("RefSource") or "").strip()]
            if val
        ]
        art_ids = extract_pubmed_article_ids(art)
        is_preprint = any(pt.lower() == "preprint" for pt in pubtypes) or "biorxiv" in journal.lower() or "medrxiv" in journal.lower()
        out_rec: dict[str, Any] = {
            "pmid": pid,
            "doi": art_ids["doi"],
            "pmcid": art_ids["pmcid"],
            "title": title,
            "first_author": require_hit(aus[0] if aus else "", f"first_author_{pid}"),
            "senior_author": aus[-1] if aus else "",
            "journal": journal,
            "pubdate": require_hit(pubdate, f"pubdate_{pid}"),
            "publication_types": pubtypes,
            "is_preprint": is_preprint,
            "has_retraction_notice": len(retraction_in) > 0,
            "retraction_in_pmids": retraction_in,
            "erratum_in_pmids": erratum_in,
            "source_api": "NCBI_PubMed_EUtils_efetch",
        }
        if is_preprint and out_rec["doi"]:
            try:
                cr = _get_json(f"https://api.crossref.org/works/{urllib.parse.quote(out_rec['doi'])}").get("message") or {}
                rel = cr.get("relation") or {}
                p_list = rel.get("is-preprint-of")
                out_rec["peer_reviewed_journal_doi"] = (
                    (p_list[0] or {}).get("id") if isinstance(p_list, list) and p_list else None
                )
                srv_p = resolve_preprint_server(cr, doi=out_rec["doi"])
                if srv_p:
                    out_rec["preprint_server"] = srv_p
            except Exception:
                out_rec["peer_reviewed_journal_doi"] = None
                if "medrxiv" in journal.lower():
                    out_rec["preprint_server"] = "medRxiv"
                elif "biorxiv" in journal.lower():
                    out_rec["preprint_server"] = "bioRxiv"
        return out_rec

    def _fetch_zenodo(rid: str) -> dict[str, Any]:
        js = _get_json(f"https://zenodo.org/api/records/{rid.strip()}")
        md = require_hit(js.get("metadata"), f"zenodo_metadata_{rid}")
        creators = [c.get("name", "").strip() for c in (md.get("creators") or []) if c.get("name")]
        pubdate = str(md.get("publication_date") or "").strip()
        return {
            "doi": str(js.get("doi") or f"10.5281/zenodo.{rid}"),
            "concept_doi": js.get("conceptdoi"),
            "title": require_hit(str(md.get("title") or "").strip(), f"zenodo_title_{rid}"),
            "first_author": require_hit(creators[0] if creators else "", f"zenodo_creator_{rid}"),
            "all_creators": creators,
            "journal": "Zenodo",
            "year": require_hit(pubdate[:4], f"zenodo_year_{rid}"),
            "pubdate": require_hit(pubdate, f"zenodo_pubdate_{rid}"),
            "version": md.get("version"),
            "license": (md.get("license") or {}).get("id") if isinstance(md.get("license"), dict) else md.get("license"),
            "n_files": len(js.get("files") or []),
            "source_api": "Zenodo_REST_API",
        }

    def _fetch_datacite(doi: str) -> dict[str, Any]:
        js = _get_json(f"https://api.datacite.org/dois/{urllib.parse.quote(doi)}")
        attr = require_hit(js.get("data", {}).get("attributes"), f"datacite_attr_{doi}")
        creators = [c.get("name", "").strip() for c in (attr.get("creators") or []) if c.get("name")]
        titles = [t.get("title", "").strip() for t in (attr.get("titles") or []) if t.get("title")]
        pub_year = str(attr.get("publicationYear") or "")
        issued = next(
            (d.get("date", "")[:10] for d in (attr.get("dates") or []) if d.get("dateType") == "Issued" and d.get("date")),
            pub_year,
        )
        return {
            "doi": doi,
            "title": require_hit(titles[0] if titles else "", f"datacite_title_{doi}"),
            "first_author": require_hit(creators[0] if creators else "", f"datacite_creator_{doi}"),
            "all_creators": creators,
            "journal": str(attr.get("publisher") or "Mendeley Data"),
            "year": require_hit(pub_year, f"datacite_year_{doi}"),
            "pubdate": require_hit(issued, f"datacite_pubdate_{doi}"),
            "source_api": "DataCite_REST_API",
        }

    def _fetch_doi_crossref(doi: str) -> dict[str, Any]:
        cr = _get_json(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}").get("message") or {}
        is_pp = is_preprint_doi(doi) or str(cr.get("type") or "").lower() == "posted-content"
        pre_srv = resolve_preprint_server(cr, doi=doi) if is_pp else None
        bx_coll: list[dict[str, Any]] = []
        if is_preprint_doi(doi) and normalize_doi(doi).lower().startswith(("10.1101/", "10.64898/")):
            probe_order = ("medrxiv", "biorxiv") if pre_srv == "medRxiv" else ("biorxiv", "medrxiv")
            for srv_slug in probe_order:
                try:
                    bx_js = _get_json(f"https://api.biorxiv.org/details/{srv_slug}/{urllib.parse.quote(doi)}")
                    cand_coll = bx_js.get("collection") or []
                    if cand_coll:
                        bx_coll = cand_coll
                        if not pre_srv or pre_srv == "Preprint":
                            pre_srv = "medRxiv" if srv_slug == "medrxiv" else "bioRxiv"
                        break
                except Exception:
                    continue
        if is_pp:
            pre_srv = resolve_preprint_server(cr, doi=doi, biorxiv_collection=bx_coll) or pre_srv or "Preprint"
        canon = resolve_preprint_canonical_author(crossref_msg=cr, biorxiv_collection=bx_coll)
        title = (cr.get("title") or [""])[0] or (bx_coll[-1].get("title") if bx_coll else "")
        date_parts = (cr.get("posted") or cr.get("published") or cr.get("created") or {}).get("date-parts", [[None]])[0]
        cr_date = "-".join(f"{int(x):02d}" if i > 0 else str(int(x)) for i, x in enumerate(date_parts) if x is not None)
        pubdate = canon.get("latest_date") or cr_date
        year = (pubdate or "")[:4]
        peer_doi = canon.get("peer_reviewed_journal_doi") or None
        if is_pp:
            journal_val = f"{pre_srv} (preprint)" if (pre_srv and pre_srv != "Preprint") else "Preprint"
        else:
            journal_val = str(((cr.get("container-title") or [""])[0]) or cr.get("publisher") or "Crossref")
        first_author = str(canon.get("first_author") or "").strip()
        author_source = canon.get("author_source")
        if not first_author and not is_pp and not (cr.get("author") or []):
            editors = cr.get("editor") or []
            if isinstance(editors, list) and editors:
                ed0 = editors[0] if isinstance(editors[0], dict) else {}
                ed_fam = str(ed0.get("family") or ed0.get("name") or "").strip()
                ed_giv = str(ed0.get("given") or "").strip()
                if ed_fam:
                    first_author = f"{ed_fam} {ed_giv[0]}".strip() if ed_giv else ed_fam
                    author_source = "crossref_editor"
            if not first_author and str(title).strip() and journal_val.strip() and journal_val.strip() != "Crossref":
                first_author = f"{journal_val.strip()} (Supplement)"
                author_source = "crossref_container_no_author"
        src_api = (
            f"Crossref_{pre_srv.replace(' ', '')}_REST"
            if (is_pp and pre_srv and pre_srv != "Preprint")
            else ("Crossref_Preprint_REST" if is_pp else "Crossref_REST_API")
        )
        return {
            "doi": doi,
            "title": require_hit(str(title).strip(), f"doi_title_{doi}"),
            "first_author": require_hit(first_author, f"doi_author_{doi}"),
            "author_source": author_source,
            "journal": journal_val,
            "year": require_hit(year, f"doi_year_{doi}"),
            "pubdate": require_hit(pubdate, f"doi_pubdate_{doi}"),
            "v1_date": canon.get("v1_date") if is_pp else None,
            "preprint_version": canon.get("preprint_version") if is_pp else None,
            "preprint_server": pre_srv if is_pp else None,
            "peer_reviewed_journal_doi": peer_doi,
            "is_preprint": bool(is_pp and not peer_doi),
            "source_api": src_api,
        }

    cache_fp = Path(cache_path) if cache_path is not None else None
    cache: dict[str, dict[str, Any]] = {}
    if cache_fp is not None and cache_fp.is_file():
        cache = json.loads(cache_fp.read_text(encoding="utf-8"))

    import html as _html

    def _clean_rec(r: dict[str, Any]) -> dict[str, Any]:
        cleaned = {}
        for rk, rv in r.items():
            cleaned[rk] = _html.unescape(rv) if isinstance(rv, str) else rv
        return cleaned

    dirty = False
    out: dict[str, dict[str, Any]] = {}
    for key in keys:
        rec_c = cache.get(key)
        is_pp_doi_key = key.startswith("DOI:") and is_preprint_doi(key.split(":", 1)[1])
        cache_ok = (
            isinstance(rec_c, dict)
            and bool(rec_c.get("title"))
            and bool(rec_c.get("pubdate"))
            and (not key.startswith("PMID:") or "has_retraction_notice" in rec_c)
            and (not is_pp_doi_key or bool(rec_c.get("preprint_server")))
        )
        if cache_ok:
            cleaned_c = _clean_rec(rec_c)
            if cleaned_c != rec_c:
                cache[key] = cleaned_c
                dirty = True
            out[key] = cleaned_c
            continue
        if key.startswith("PMID:"):
            rec = _fetch_pmid(key.split(":", 1)[1])
        elif key.startswith("DOI:10.5281/zenodo."):
            rec = _fetch_zenodo(key.split("zenodo.", 1)[1])
        elif key.startswith("DOI:10.17632/"):
            rec = _fetch_datacite(key.split(":", 1)[1])
        elif key.startswith("DOI:"):
            rec = _fetch_doi_crossref(key.split(":", 1)[1])
        else:
            raise ValueError(f"UNSUPPORTED_CITATION_KEY: {key!r} (expected PMID:<id> or DOI:<doi>)")
        rec = _clean_rec(rec)
        cache[key] = rec
        out[key] = rec
        dirty = True

    if dirty and cache_fp is not None:
        write_safe_cache_json(cache_fp, cache)
    return out


def upsert_verified_citations_lock(
    lock_path: str | Path,
    keys: list[str],
    *,
    verified_via: str = "ncbi_efetch_live",
    schema_version: str | None = None,
    cache_path: str | Path | None = None,
    allow_retracted: bool = False,
    timeout: int = 25,
    _http_get_text: Any | None = None,
) -> dict[str, Any]:
    """Resolve citations live via `resolve_live_citations` and upsert them into `verified_citations_lock.json`
    with uniform `pubdate`/`journal`/`year`/`doi`/`retracted` fields, lexicographically sorted `pmids` and `dois`,
    and LF-only UTF-8 serialization."""
    import re as _re

    lock_fp = Path(lock_path)
    lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
    pmids_map: dict[str, dict[str, Any]] = dict(lock_obj.get("pmids") or {})
    dois_map: dict[str, dict[str, Any]] = dict(lock_obj.get("dois") or {})
    existing_doi_lower = {k.lower(): k for k in dois_map}

    resolved = resolve_live_citations(
        keys,
        cache_path=cache_path,
        timeout=timeout,
        _http_get_text=_http_get_text,
    )

    added_pmids: list[str] = []
    updated_pmids: list[str] = []
    added_dois: list[str] = []
    erratum_detected: list[str] = []

    for key, rec in resolved.items():
        if key.startswith("PMID:"):
            pid = str(rec.get("pmid") or key.split(":", 1)[1]).strip()
            is_retr = bool(rec.get("has_retraction_notice", False))
            if is_retr and not allow_retracted:
                raise ValueError(
                    f"RETRACTED_CITATION_BLOCKED: PMID:{pid} carries RetractionIn={rec.get('retraction_in_pmids')}"
                )
            pubdate = str(rec.get("pubdate") or "").strip()
            m_yr = _re.search(r"\b(19|20)\d{2}\b", pubdate)
            yr_int = int(m_yr.group(0)) if m_yr else None
            doi_val = str(rec.get("doi") or "").strip() or None
            pmcid_val = str(rec.get("pmcid") or "").strip() or None
            entry = {
                "pmid": pid,
                "title": str(rec.get("title") or "").strip(),
                "first_author": str(rec.get("first_author") or "").strip(),
                "year": yr_int,
                "pubdate": pubdate,
                "journal": str(rec.get("journal") or "").strip(),
                "doi": doi_val,
                "pmcid": pmcid_val,
                "retracted": is_retr,
                "verified_via": verified_via,
            }
            if pid in pmids_map:
                updated_pmids.append(pid)
            else:
                added_pmids.append(pid)
            pmids_map[pid] = entry
            for ep in rec.get("erratum_in_pmids") or []:
                ep_s = str(ep).strip()
                if ep_s and ep_s not in pmids_map and ep_s not in erratum_detected:
                    erratum_detected.append(ep_s)
            if doi_val:
                doi_low = doi_val.lower()
                if doi_low not in existing_doi_lower:
                    dois_map[doi_val] = {
                        "doi": doi_val,
                        "pmid": pid,
                        "title": entry["title"],
                        "first_author": entry["first_author"],
                        "year": yr_int,
                        "verified_via": verified_via,
                    }
                    existing_doi_lower[doi_low] = doi_val
                    added_dois.append(doi_val)
                else:
                    ex_key = existing_doi_lower[doi_low]
                    ex_rec = dict(dois_map.get(ex_key) or {})
                    if not ex_rec.get("pmid"):
                        ex_rec["pmid"] = pid
                    if not ex_rec.get("doi"):
                        ex_rec["doi"] = ex_key
                    if not ex_rec.get("title") and entry["title"]:
                        ex_rec["title"] = entry["title"]
                    if not ex_rec.get("first_author") and entry["first_author"]:
                        ex_rec["first_author"] = entry["first_author"]
                    if not ex_rec.get("year") and yr_int is not None:
                        ex_rec["year"] = yr_int
                    dois_map[ex_key] = ex_rec
        elif key.startswith("DOI:"):
            doi_val = str(rec.get("doi") or key.split(":", 1)[1]).strip()
            pubdate = str(rec.get("pubdate") or "").strip()
            m_yr = _re.search(r"\b(19|20)\d{2}\b", pubdate or str(rec.get("year") or ""))
            yr_int = int(m_yr.group(0)) if m_yr else None
            if doi_val.lower() not in existing_doi_lower:
                added_dois.append(doi_val)
                existing_doi_lower[doi_val.lower()] = doi_val
            doi_lock_entry: dict[str, Any] = {
                "doi": doi_val,
                "title": str(rec.get("title") or "").strip(),
                "first_author": str(rec.get("first_author") or "").strip(),
                "journal": str(rec.get("journal") or "").strip(),
                "year": yr_int,
                "pubdate": pubdate,
                "verified_via": verified_via,
            }
            if rec.get("preprint_server"):
                doi_lock_entry["preprint_server"] = str(rec["preprint_server"]).strip()
            dois_map[doi_val] = doi_lock_entry

    lock_obj["pmids"] = dict(sorted(pmids_map.items()))
    lock_obj["dois"] = dict(sorted(dois_map.items()))
    if schema_version is not None:
        lock_obj["schema_version"] = str(schema_version)

    lock_fp.write_text(
        json.dumps(lock_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return {
        "schema_version": lock_obj.get("schema_version"),
        "added_pmids": added_pmids,
        "updated_pmids": updated_pmids,
        "added_dois": added_dois,
        "total_pmids": len(lock_obj["pmids"]),
        "total_dois": len(lock_obj["dois"]),
        "erratum_pmids_detected": erratum_detected,
    }


# ---------------------------------------------------------------------------
# AlphaFold Kinome (EMBL-EBI) offline-first client — strict CC BY-NC 4.0 guard
# ---------------------------------------------------------------------------
ALPHAFOLD_KINOME_BASE_URL = "https://alphafold.ebi.ac.uk/api"
ALPHAFOLD_KINOME_LICENSE_TAG = "CC BY-NC 4.0 (Non-Commercial Only — Excluded from TIER_A Redistribution)"
ALPHAFOLD_KINOME_CONFIDENCE_TIERS = frozenset({"very low", "low", "medium", "high", "very high"})
_UNIPROT_ACC_RE = re.compile(r"^(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})(?:-[1-9]\d*)?$")
_AF_KINOME_ALLOWED_CACHE_RE = re.compile(
    r"^work/(?:phase(?:[5-9]|\d{2,})[a-z0-9_]*_exploratory/cache/|\.private_cc_by_nc_cache/)",
)


def _validate_uniprot_accession(accession: str) -> str:
    clean = str(accession or "").strip().upper()
    if not _UNIPROT_ACC_RE.match(clean):
        raise ValueError(f"INVALID_UNIPROT_ACCESSION: {accession!r}")
    return clean


def _assert_alphafold_kinome_cache_path(cache_relpath: str | Path, *, root: Path | None = None) -> Path:
    """Enforce a strict allowlist so CC BY-NC 4.0 AF-Kinome files can NEVER enter TIER_A/public paths."""
    base = (root or repo_root_from_here()).resolve()
    p = Path(cache_relpath)
    full = p.resolve() if p.is_absolute() else (base / p).resolve()
    try:
        rel_posix = full.relative_to(base).as_posix()
    except ValueError as exc:
        raise ValueError(f"AF_KINOME_CC_BY_NC_PATH_OUTSIDE_ROOT: {cache_relpath!r}") from exc
    if not _AF_KINOME_ALLOWED_CACHE_RE.match(rel_posix):
        raise ValueError(
            f"AF_KINOME_CC_BY_NC_FORBIDDEN_CACHE_PATH: {rel_posix!r} is outside allowed non-exported "
            "cache roots (work/phase5+_exploratory/cache/ or work/.private_cc_by_nc_cache/)."
        )
    return full


def build_alphafold_kinome_annotations_url(
    substrate_accession: str,
    *,
    residue: int | None = None,
    confidence_threshold: str | None = None,
) -> str:
    acc = _validate_uniprot_accession(substrate_accession)
    params: dict[str, str] = {}
    if residue is not None:
        if isinstance(residue, bool) or not isinstance(residue, int) or residue < 1:
            raise ValueError(f"INVALID_RESIDUE_NUMBER: {residue!r}")
        params["residue"] = str(residue)
    if confidence_threshold is not None:
        ct = confidence_threshold.strip().lower()
        if ct not in ALPHAFOLD_KINOME_CONFIDENCE_TIERS:
            raise ValueError(f"INVALID_CONFIDENCE_THRESHOLD: {confidence_threshold!r}")
        params["confidence_threshold"] = ct
    qs = f"?{urllib.parse.urlencode(params)}" if params else ""
    return f"{ALPHAFOLD_KINOME_BASE_URL}/kinase-annotations/{acc}{qs}"


def build_alphafold_kinome_summary_url(kinase_accession: str) -> str:
    acc = _validate_uniprot_accession(kinase_accession)
    return f"{ALPHAFOLD_KINOME_BASE_URL}/kinase-summary/{acc}"


def build_alphafold_kinome_substrates_url(
    kinase_accession: str,
    *,
    limit: int = 100,
    offset: int = 0,
    kinase_score_rank: int | None = None,
    confidence_threshold: str | None = None,
) -> str:
    acc = _validate_uniprot_accession(kinase_accession)
    if isinstance(limit, bool) or not isinstance(limit, int) or not (1 <= limit <= 1000):
        raise ValueError(f"INVALID_LIMIT: {limit!r} (must be int 1..1000)")
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError(f"INVALID_OFFSET: {offset!r}")
    params: dict[str, str] = {"limit": str(limit), "offset": str(offset)}
    if kinase_score_rank is not None:
        if isinstance(kinase_score_rank, bool) or not isinstance(kinase_score_rank, int) or kinase_score_rank < 1:
            raise ValueError(f"INVALID_KINASE_SCORE_RANK: {kinase_score_rank!r}")
        params["kinase_score_rank"] = str(kinase_score_rank)
    if confidence_threshold is not None:
        ct = confidence_threshold.strip().lower()
        if ct not in ALPHAFOLD_KINOME_CONFIDENCE_TIERS:
            raise ValueError(f"INVALID_CONFIDENCE_THRESHOLD: {confidence_threshold!r}")
        params["confidence_threshold"] = ct
    return f"{ALPHAFOLD_KINOME_BASE_URL}/kinase-substrates/{acc}?{urllib.parse.urlencode(params)}"


def validate_alphafold_kinome_payload(
    payload: Any,
    *,
    endpoint_kind: str = "annotations",
    require_license_text: bool = False,
) -> dict[str, Any]:
    """Validate an EMBL-EBI AlphaFold Kinome JSON response and verify embedded non-commercial license metadata."""
    if not isinstance(payload, dict):
        raise ValueError(f"AF_KINOME_INVALID_PAYLOAD_TYPE: expected dict, got {type(payload).__name__}")
    if "detail" in payload and "results" not in payload and "kinase_accession" not in payload:
        raise ValueError(f"AF_KINOME_API_ERROR_DETAIL: {payload['detail']!r}")
    lic = payload.get("license")
    lic_text = str(lic.get("text", "") if isinstance(lic, dict) else (lic or ""))
    lic_low = lic_text.lower()
    has_nc_license = ("noncommercial" in lic_low) or ("non-commercial" in lic_low) or ("by-nc" in lic_low)
    if require_license_text and not has_nc_license:
        raise ValueError(f"AF_KINOME_MISSING_CC_BY_NC_LICENSE: license={lic!r}")
    if endpoint_kind in ("annotations", "substrates"):
        if not isinstance(payload.get("results"), list):
            raise ValueError(f"AF_KINOME_MISSING_RESULTS_LIST: keys={sorted(payload.keys())}")
    elif endpoint_kind == "summary":
        if not payload.get("kinase_accession"):
            raise ValueError(f"AF_KINOME_MISSING_KINASE_ACCESSION: keys={sorted(payload.keys())}")
    else:
        raise ValueError(f"AF_KINOME_UNKNOWN_ENDPOINT_KIND: {endpoint_kind!r}")
    return {
        "valid": True,
        "endpoint_kind": endpoint_kind,
        "license_tag": ALPHAFOLD_KINOME_LICENSE_TAG,
        "license_text_present": has_nc_license,
        "n_results": len(payload["results"]) if isinstance(payload.get("results"), list) else 1,
    }


def load_or_fetch_alphafold_kinome(
    cache_relpath: str | Path,
    url: str,
    *,
    endpoint_kind: str = "annotations",
    live_api: bool = False,
    polite_delay_s: float = 0.15,
    root: Path | None = None,
    _http_get_json_fn: Any = None,
) -> dict[str, Any]:
    """Offline-first AlphaFold Kinome fetcher locked to private non-exported CC BY-NC 4.0 cache roots."""
    import time as _time
    import urllib.error as _uerr

    cache_path = _assert_alphafold_kinome_cache_path(cache_relpath, root=root)
    if cache_path.is_file() and not live_api:
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if cached.get("http_status") == 200:
            validate_alphafold_kinome_payload(
                cached.get("response"), endpoint_kind=endpoint_kind, require_license_text=True
            )
        elif cached.get("http_status") != 404:
            raise ValueError(f"AF_KINOME_INVALID_CACHED_HTTP_STATUS: {cached.get('http_status')!r}")
        return cached
    if not live_api:
        raise FileNotFoundError(f"Offline AlphaFold Kinome cache missing: {cache_path}")
    parsed_url = urllib.parse.urlparse(url)
    if (
        not url.startswith(f"{ALPHAFOLD_KINOME_BASE_URL}/kinase-")
        or ".." in parsed_url.path.split("/")
        or "%2e%2e" in url.lower()
    ):
        raise ValueError(f"AF_KINOME_INVALID_ENDPOINT_URL: {url!r}")

    fetcher = _http_get_json_fn or _http_get_json
    if polite_delay_s > 0:
        _time.sleep(float(polite_delay_s))
    try:
        raw_payload = fetcher(url)
        val = validate_alphafold_kinome_payload(raw_payload, endpoint_kind=endpoint_kind, require_license_text=True)
        wrapped = {
            "alphafold_kinome_license": ALPHAFOLD_KINOME_LICENSE_TAG,
            "redistribution_tier": "NON_COMMERCIAL_PRIVATE_EXPLORATORY_ONLY",
            "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "canonical_url": url,
            "endpoint_kind": endpoint_kind,
            "http_status": 200,
            "validation": val,
            "response": raw_payload,
        }
    except _uerr.HTTPError as exc:
        if exc.code == 404:
            detail_body = exc.read().decode("utf-8", errors="replace")[:300]
            wrapped = {
                "alphafold_kinome_license": ALPHAFOLD_KINOME_LICENSE_TAG,
                "redistribution_tier": "NON_COMMERCIAL_PRIVATE_EXPLORATORY_ONLY",
                "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "canonical_url": url,
                "endpoint_kind": endpoint_kind,
                "http_status": 404,
                "detail": detail_body,
                "response": None,
            }
        else:
            raise

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(wrapped, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return wrapped


def assert_ncbi_esearch_translation_clean(
    payload: dict[str, Any],
    *,
    forbidden_fallback: str = "[All Fields]",
    allow_all_fields_terms: tuple[str, ...] = (),
    require_tags: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Fail-loud guard rejecting silent NCBI E-utilities esearch query degradation (e.g. [CLNSIG] -> [All Fields]).

    Prevents HTTP 200 silent fallback inflation (such as ClinVar rewriting an unsupported field tag into
    [All Fields] and inflating KCNMA1 single-gene P/LP counts from 44 to 206).
    """
    es = payload.get("esearchresult") if isinstance(payload, dict) else None
    if not isinstance(es, dict):
        raise ValueError("NCBI_ESEARCH_MISSING_RESULT: payload lacks 'esearchresult' dict")
    if es.get("ERROR"):
        raise ValueError(f"NCBI_ESEARCH_API_ERROR: {es.get('ERROR')!r}")
    qt = str(es.get("querytranslation") or "").strip()
    wl = es.get("warninglist") if isinstance(es.get("warninglist"), dict) else {}
    ignored = [str(x) for x in (wl.get("phrasesignored") or []) if str(x).strip()]
    not_found = [str(x) for x in (wl.get("quotedphrasesnotfound") or []) if str(x).strip()]
    if ignored or not_found:
        raise ValueError(
            f"NCBI_ESEARCH_QUERY_WARNINGS: phrasesignored={ignored!r}, quotedphrasesnotfound={not_found!r}, querytranslation={qt!r}"
        )
    qt_check = qt
    for term in allow_all_fields_terms:
        if term:
            qt_check = re.sub(
                rf'(?:"?{re.escape(term)}"?)\s*{re.escape(forbidden_fallback)}',
                "",
                qt_check,
                flags=re.I,
            )
    if forbidden_fallback and forbidden_fallback.lower() in qt_check.lower():
        raise ValueError(
            f"NCBI_ESEARCH_SILENT_ALL_FIELDS_FALLBACK: unintended {forbidden_fallback!r} in querytranslation={qt!r}"
        )
    missing_tags = [tag for tag in require_tags if tag.lower() not in qt.lower()]
    if missing_tags:
        raise ValueError(
            f"NCBI_ESEARCH_MISSING_REQUIRED_TAGS: missing={missing_tags!r} in querytranslation={qt!r}"
        )
    raw_cnt = es.get("count", 0)
    try:
        cnt = int(raw_cnt)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"NCBI_ESEARCH_INVALID_COUNT: {raw_cnt!r}") from exc
    return {
        "count": cnt,
        "querytranslation": qt,
        "warnings_clean": True,
    }


def split_clinvar_single_vs_multigene(
    esummary_payload: dict[str, Any] | list[dict[str, Any]],
    target_symbol: str,
) -> dict[str, Any]:
    """Partition ClinVar esummary variant records into single-gene target hits vs multi-gene CNVs vs off-target records.

    Prevents large multi-gene contiguous deletions/duplications (e.g. 17p13.1 CNVs overlapping GPS2 or
    10q22.3 CNVs overlapping KCNMA1) from inflating single-gene Mendelian constraint counts.
    """
    target_norm = str(target_symbol or "").strip().upper()
    if not target_norm:
        raise ValueError("CLINVAR_EMPTY_TARGET_SYMBOL")
    docs: list[tuple[str, dict[str, Any]]] = []
    if isinstance(esummary_payload, dict):
        res = esummary_payload.get("result") if isinstance(esummary_payload.get("result"), dict) else esummary_payload
        for k, v in res.items():
            if k == "uids" or not isinstance(v, dict):
                continue
            docs.append((str(v.get("uid") or k), v))
    elif isinstance(esummary_payload, list):
        for idx, v in enumerate(esummary_payload):
            if isinstance(v, dict):
                docs.append((str(v.get("uid") or idx), v))
    else:
        raise ValueError(f"CLINVAR_INVALID_ESUMMARY_TYPE: {type(esummary_payload).__name__}")

    single_ids: list[str] = []
    multi_ids: list[str] = []
    other_ids: list[str] = []
    for uid, doc in docs:
        raw_genes = doc.get("genes") or []
        syms: set[str] = set()
        for g in raw_genes:
            if isinstance(g, dict):
                sym = str(g.get("symbol") or "").strip().upper()
                if sym:
                    syms.add(sym)
            elif isinstance(g, str) and g.strip():
                syms.add(g.strip().upper())
        if syms == {target_norm}:
            single_ids.append(uid)
        elif target_norm in syms and len(syms) > 1:
            multi_ids.append(uid)
        else:
            other_ids.append(uid)
    n_target_total = len(single_ids) + len(multi_ids)
    return {
        "target_symbol": target_norm,
        "n_total_docs": len(docs),
        "n_single_gene": len(single_ids),
        "n_multigene_cnv": len(multi_ids),
        "n_other_or_unmapped": len(other_ids),
        "single_gene_fraction_of_target": round(len(single_ids) / float(n_target_total), 4) if n_target_total else 0.0,
        "single_gene_uids": single_ids,
        "multigene_cnv_uids": multi_ids,
        "other_or_unmapped_uids": other_ids,
    }


def resolve_canonical_uniprot_accession(
    gene_symbol: str,
    *,
    payload: dict[str, Any] | None = None,
    live_api: bool = False,
    timeout: int = 25,
) -> dict[str, Any]:
    """Resolve a human reviewed Swiss-Prot UniProt accession with strict primary_gene_symbol == gene_symbol parity.

    Prevents homonymous synonym collisions (e.g. RILP -> Q96MT3 PRICKLE1 whose synonym list contains 'RILP',
    instead of canonical Q96NA2 RILP_HUMAN) by rejecting entries where the requested symbol appears only in
    synonyms or non-reviewed TrEMBL records.
    """
    target = str(gene_symbol or "").strip().upper()
    if not target:
        raise ValueError("UNIPROT_EMPTY_GENE_SYMBOL")

    if payload is None:
        if not live_api:
            raise ValueError(
                f"UNIPROT_OFFLINE_NO_PAYLOAD: pass pre-fetched payload or live_api=True to resolve {target!r}"
            )
        q = urllib.parse.quote(f"gene_exact:{target} AND organism_id:9606 AND reviewed:true")
        url = f"https://rest.uniprot.org/uniprotkb/search?query={q}&format=json&size=10"
        payload = _http_get_json(url, timeout=timeout)

    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list):
        raise ValueError(f"UNIPROT_INVALID_PAYLOAD_RESULTS for {target!r}")

    synonym_only_hits: list[str] = []
    for item in results:
        if not isinstance(item, dict):
            continue
        etype = str(item.get("entryType") or "")
        if etype and ("unreviewed" in etype.lower() or not re.search(r"\breviewed\b", etype, re.I)):
            continue
        org_id = (item.get("organism") or {}).get("taxonId")
        if org_id is not None and int(org_id) != 9606:
            continue
        genes_block = item.get("genes") or []
        primary_names = [
            str((gn.get("geneName") or {}).get("value") or "").strip().upper()
            for gn in genes_block
            if isinstance(gn, dict) and (gn.get("geneName") or {}).get("value")
        ]
        if target in primary_names:
            acc = str(item.get("primaryAccession") or "").strip().upper()
            if not acc:
                continue
            prot_desc = item.get("proteinDescription") or {}
            rec_name = ((prot_desc.get("recommendedName") or {}).get("fullName") or {}).get("value")
            return {
                "gene_symbol": target,
                "accession": acc,
                "entry_name": str(item.get("uniProtkbId") or ""),
                "primary_gene_symbol": target,
                "reviewed_swissprot": True,
                "taxon_id": 9606,
                "protein_name": str(rec_name or ""),
            }
        syns = [
            str(s.get("value") or "").strip().upper()
            for gn in genes_block
            if isinstance(gn, dict)
            for s in (gn.get("synonyms") or [])
            if isinstance(s, dict) and s.get("value")
        ]
        if target in syns:
            synonym_only_hits.append(f"{item.get('primaryAccession')}({','.join(primary_names) or 'UNKNOWN'})")

    if synonym_only_hits:
        raise ValueError(
            f"UNIPROT_SYNONYM_COLLISION_REJECTED: {target!r} matched only as synonym on {synonym_only_hits}; "
            f"zero reviewed human Swiss-Prot entries carry primary_gene_symbol=={target!r}"
        )
    raise ValueError(f"UNIPROT_NO_CANONICAL_HUMAN_REVIEWED_MATCH: {target!r}")


def parse_pubmed_efetch_xml(
    raw_xml: bytes,
    *,
    verified_via: str = "ncbi_efetch",
    backfill_pmids: set[str] | tuple[str, ...] = (),
) -> dict[str, dict[str, Any]]:
    """Parse NCBI PubMed efetch XML into citation-lock records with automatic ErratumIn extraction and int years.

    Captures `<CommentsCorrections RefType="ErratumIn">` into `corrections_noted` (matching schemas/verified_citations_lock.json),
    guarantees `year` is `int | None`, canonicalizes DOIs to lowercase, and separates net-new vs backfill provenance tags.
    """
    import xml.etree.ElementTree as ET

    bf_set = {str(p).strip() for p in backfill_pmids}
    root = ET.fromstring(raw_xml)
    out: dict[str, dict[str, Any]] = {}
    for art in root.findall(".//PubmedArticle"):
        pmid = str(art.findtext(".//MedlineCitation/PMID") or "").strip()
        if not pmid:
            continue
        ti_el = art.find(".//Article/ArticleTitle")
        title = " ".join("".join(ti_el.itertext()).split()) if ti_el is not None else ""
        journal = str(
            art.findtext(".//Article/Journal/ISOAbbreviation")
            or art.findtext(".//Article/Journal/Title")
            or ""
        ).strip()
        yr_str = str(
            art.findtext(".//Article/Journal/JournalIssue/PubDate/Year")
            or art.findtext(".//Article/Journal/JournalIssue/PubDate/MedlineDate")
            or art.findtext(".//Article/ArticleDate/Year")
            or ""
        ).strip()
        yr_digits = "".join(ch for ch in yr_str[:4] if ch.isdigit())
        yr_int: int | None = int(yr_digits) if len(yr_digits) == 4 else None
        mo_str = str(art.findtext(".//Article/Journal/JournalIssue/PubDate/Month") or "").strip()
        pubdate = f"{yr_int} {mo_str}".strip() if yr_int else (yr_str or "Unknown")
        au_el = art.find(".//Article/AuthorList/Author[1]")
        first_author = ""
        if au_el is not None:
            ln = str(au_el.findtext("LastName") or au_el.findtext("CollectiveName") or "").strip()
            init = str(au_el.findtext("Initials") or "").strip()
            first_author = f"{ln} {init}".strip() if ln else ""
        doi = ""
        pmcid = ""
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            id_type = str(aid.attrib.get("IdType") or "").lower()
            val = str(aid.text or "").strip()
            if id_type == "doi" and val:
                doi = val.lower()
            elif id_type == "pmc" and val:
                pmcid = val
        pub_types = [
            str(pt.text or "").strip()
            for pt in art.findall(".//Article/PublicationTypeList/PublicationType")
            if str(pt.text or "").strip()
        ]
        cc_nodes = art.findall(".//CommentsCorrectionsList/CommentsCorrections")
        retracted = any(
            str(cc.attrib.get("RefType") or "") == "RetractionIn" for cc in cc_nodes
        ) or any("retracted publication" in pt.lower() for pt in pub_types)
        corrections_noted = []
        for cc in cc_nodes:
            rt = str(cc.attrib.get("RefType") or "").strip()
            if rt == "ErratumIn":
                c_pmid = str(cc.findtext("PMID") or "").strip()
                c_src = str(cc.findtext("RefSource") or "").strip()
                if c_pmid or c_src:
                    corrections_noted.append({"pmid": c_pmid, "ref_type": rt, "source": c_src})
        is_editorial_or_erratum = any(
            any(tok in pt.lower() for tok in ("published erratum", "erratum", "editorial"))
            for pt in pub_types
        )
        if not first_author and is_editorial_or_erratum:
            first_author = f"{journal} Editorial" if journal else "Published Erratum"
        via_tag = f"{verified_via}_backfill" if pmid in bf_set else verified_via
        rec: dict[str, Any] = {
            "pmid": pmid,
            "title": title,
            "first_author": first_author or "Unknown",
            "journal": journal or "Unknown",
            "year": yr_int,
            "pubdate": pubdate,
            "doi": doi or None,
            "pub_types": pub_types or ["Journal Article"],
            "retracted": retracted,
            "verified_via": via_tag,
        }
        if corrections_noted:
            rec["corrections_noted"] = corrections_noted
        if pmcid:
            rec["pmcid"] = pmcid
        out[pmid] = rec
    return out


def find_unlocked_erratum_pmids(
    records: dict[str, dict[str, Any]],
    locked_pmids: set[str] | dict[str, Any],
) -> list[str]:
    """Return sorted ErratumIn PMIDs referenced in corrections_noted that are absent from locked_pmids."""
    locked = set(locked_pmids.keys()) if isinstance(locked_pmids, dict) else set(locked_pmids)
    missing: set[str] = set()
    for rec in records.values():
        for corr in rec.get("corrections_noted") or []:
            if isinstance(corr, dict) and corr.get("ref_type") == "ErratumIn":
                ep = str(corr.get("pmid") or "").strip()
                if ep and ep not in locked:
                    missing.add(ep)
    return sorted(missing)


ENA_RNASEQ_DEFAULT_FIELDS: tuple[str, ...] = (
    "run_accession",
    "experiment_title",
    "library_name",
    "scientific_name",
    "tax_id",
    "library_strategy",
    "library_source",
    "library_selection",
    "library_layout",
    "instrument_platform",
    "instrument_model",
    "read_count",
    "fastq_bytes",
    "fastq_ftp",
    "submitted_ftp",
    "submitted_format",
)

_ENA_CROSSLINK_OR_ASSAY_RE = re.compile(
    r"\b(?:cross[\s_-]?link\w*|eclip|iclip|par[\s_-]?clip|hits[\s_-]?clip|clip[\s_-]?seq|"
    r"rip[\s_-]?seq|pro[\s_-]?seq|gro[\s_-]?seq|atac[\s_-]?seq|chip[\s_-]?seq)\b",
    re.IGNORECASE,
)
_ENA_RIBOSEQ_RE = re.compile(r"\bribo[\s_-]?seq\b", re.IGNORECASE)


def query_ena_runs(
    accession: str,
    *,
    fields: tuple[str, ...] = ENA_RNASEQ_DEFAULT_FIELDS,
    live_api: bool = False,
    payload: list[dict[str, Any]] | str | None = None,
    _http_get_text: Any | None = None,
    timeout: int = 25,
) -> list[dict[str, Any]]:
    """Query ENA Portal API `filereport` for read_run records (offline-first with dependency injection).

    Never uses `ftp://` or personal email User-Agents; returns a normalized list of dicts.
    """
    if payload is not None:
        raw_obj = json.loads(payload) if isinstance(payload, str) else payload
        if not isinstance(raw_obj, list):
            raise ValueError(f"ENA payload must be a JSON list, got {type(raw_obj).__name__}")
        return [dict(r) for r in raw_obj if isinstance(r, dict)]
    if not live_api and _http_get_text is None:
        raise ValueError("query_ena_runs requires payload=... or live_api=True (offline-first default)")
    url = "https://www.ebi.ac.uk/ena/portal/api/filereport?" + urllib.parse.urlencode(
        {
            "accession": str(accession).strip(),
            "result": "read_run",
            "fields": ",".join(fields),
            "format": "json",
        }
    )
    if _http_get_text is not None:
        raw_txt = str(_http_get_text(url))
        raw_obj = json.loads(raw_txt) if raw_txt.strip() else []
    else:
        raw_obj = _http_get_json(url, timeout=timeout)
    if not isinstance(raw_obj, list):
        raise ValueError(f"Unexpected ENA filereport response type for {accession}: {type(raw_obj).__name__}")
    return [dict(r) for r in raw_obj if isinstance(r, dict)]


def filter_ena_rnaseq_runs(
    runs: list[dict[str, Any]],
    *,
    allowed_strategies: tuple[str, ...] = ("RNA-Seq",),
    allowed_sources: tuple[str, ...] = ("TRANSCRIPTOMIC",),
    allow_single_cell: bool = False,
    allow_riboseq: bool = False,
    allow_atac: bool = False,
    forbid_crosslinked: bool = True,
    forbidden_selections: tuple[str, ...] = (
        "CHIP",
        "MNASE",
        "DNASE",
        "HYBRID SELECTION",
        "MDA",
    ),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Filter ENA read_run records strictly to target RNA-Seq (or opt-in Ribo-seq/ATAC-seq) modality.

    Separates genomic ATAC-seq/ChIP-seq, single-cell libraries (unless allow_single_cell=True),
    Ribo-seq (unless allow_riboseq=True), and crosslinked eCLIP/RIP runs (via word-boundary matching
    so words like 'transcript' or gene 'RIPK1' never false-trigger) into `(kept, excluded)`.
    """
    strat_set = {s.strip().upper() for s in allowed_strategies if s.strip()}
    src_set = {s.strip().upper() for s in allowed_sources if s.strip()}
    if allow_single_cell:
        src_set.add("TRANSCRIPTOMIC SINGLE CELL")
    if allow_riboseq:
        strat_set.update({"RNA-SEQ", "OTHER", "NCRNA-SEQ"})
    if allow_atac:
        strat_set.add("ATAC-SEQ")
        src_set.add("GENOMIC")
    bad_sel = {s.strip().upper() for s in forbidden_selections if s.strip()}

    kept: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for run in runs:
        acc = str(run.get("run_accession") or "").strip()
        strat = str(run.get("library_strategy") or "").strip()
        src = str(run.get("library_source") or "").strip()
        sel = str(run.get("library_selection") or "").strip()
        title = str(run.get("experiment_title") or "")
        lib_name = str(run.get("library_name") or "")

        reasons: list[str] = []
        if not strat or strat.upper() not in strat_set:
            reasons.append(f"library_strategy={strat or 'MISSING'}")
        if not src or src.upper() not in src_set:
            reasons.append(f"library_source={src or 'MISSING'}")
        if sel and sel.upper() in bad_sel:
            reasons.append(f"library_selection={sel}")
        if forbid_crosslinked:
            combined = f"{title} {lib_name}"
            m = _ENA_CROSSLINK_OR_ASSAY_RE.search(combined)
            if m is not None and not (allow_atac and "atac" in m.group(0).lower()):
                reasons.append(f"crosslink_or_nonbulk_token={m.group(0)}")
            if not allow_riboseq:
                mr = _ENA_RIBOSEQ_RE.search(combined)
                if mr is not None:
                    reasons.append(f"riboseq_token={mr.group(0)}")
        if reasons:
            excluded.append({
                "run_accession": acc,
                "reasons": reasons,
                "experiment_title": title[:160],
            })
        else:
            kept.append(dict(run))
    return kept, excluded


def pick_ena_fastq_url(
    fastq_ftp: str | None,
    library_layout: str = "PAIRED",
    *,
    read_mate: int = 1,
    select_largest_mate: bool = False,
    fastq_bytes: str | None = None,
    raise_on_missing: bool = False,
) -> dict[str, Any]:
    """Select an HTTPS FASTQ URL from ENA's semicolon-delimited `fastq_ftp` field safely.

    Avoids the ENA 3-file PAIRED orphan-singleton trap (`orphan.fastq.gz;..._1.fastq.gz;..._2.fastq.gz`),
    supports `read_mate in (1, 2, 3)` and `select_largest_mate=True` for 10x/Visium 2- or 3-file cDNA
    uploads (`I1/R1/R2`), never emits `ftp://`, and never crashes on empty FTPs.
    """
    if read_mate not in (1, 2, 3):
        raise ValueError(f"read_mate must be 1, 2, or 3, got {read_mate}")
    raw_ftps = [u.strip() for u in str(fastq_ftp or "").split(";") if u.strip()]
    raw_bytes: list[int | None] = []
    if fastq_bytes is not None:
        for btok in str(fastq_bytes).split(";"):
            btok = btok.strip()
            raw_bytes.append(int(btok) if btok.isdigit() else None)
    while len(raw_bytes) < len(raw_ftps):
        raw_bytes.append(None)

    def _to_https(u: str) -> str:
        low = u.lower()
        if low.startswith("https://"):
            return u
        if low.startswith("http://"):
            return "https://" + u[7:]
        if low.startswith("ftp://"):
            return "https://" + u[6:]
        return "https://" + u.lstrip("/")

    if not raw_ftps:
        if raise_on_missing:
            raise ValueError("ENA record has empty fastq_ftp field")
        return {
            "url": None,
            "bytes": None,
            "status": "MISSING_FASTQ_FTP",
            "mate_selected": None,
            "n_files_in_record": 0,
        }

    if select_largest_mate and any(b is not None for b in raw_bytes):
        best_idx = 0
        best_key: tuple[int, int] = (-1, -1)
        for idx, (u, bval) in enumerate(zip(raw_ftps, raw_bytes)):
            m_mate = re.search(r"_([123])\.fastq\.gz$", u)
            m_num = int(m_mate.group(1)) if m_mate else 0
            key = (bval if bval is not None else -1, m_num)
            if key > best_key:
                best_key = key
                best_idx = idx
        chosen_u = raw_ftps[best_idx]
        m_chosen = re.search(r"_([123])\.fastq\.gz$", chosen_u)
        mate_sel = int(m_chosen.group(1)) if m_chosen else 1
        return {
            "url": _to_https(chosen_u),
            "bytes": raw_bytes[best_idx],
            "status": f"MATCHED_LARGEST_MATE_R{mate_sel}" if m_chosen else "MATCHED_LARGEST_MATE",
            "mate_selected": mate_sel,
            "n_files_in_record": len(raw_ftps),
        }

    layout_up = str(library_layout or "").strip().upper()
    suffix = f"_{read_mate}.fastq.gz"
    if layout_up == "PAIRED":
        for idx, u in enumerate(raw_ftps):
            if u.endswith(suffix):
                return {
                    "url": _to_https(u),
                    "bytes": raw_bytes[idx],
                    "status": f"MATCHED_PAIRED_R{read_mate}",
                    "mate_selected": read_mate,
                    "n_files_in_record": len(raw_ftps),
                }
        if raise_on_missing:
            raise ValueError(f"PAIRED ENA record lacks *{suffix} entry: {raw_ftps}")
        return {
            "url": None,
            "bytes": None,
            "status": f"PAIRED_MISSING_R{read_mate}",
            "mate_selected": None,
            "n_files_in_record": len(raw_ftps),
        }

    # SINGLE or unspecified layout: pick the largest non-mate file (or sole file)
    if len(raw_ftps) == 1:
        return {
            "url": _to_https(raw_ftps[0]),
            "bytes": raw_bytes[0],
            "status": "MATCHED_SINGLE",
            "mate_selected": 1,
            "n_files_in_record": 1,
        }
    best_idx = 0
    best_b = raw_bytes[0] if raw_bytes[0] is not None else -1
    for idx, bval in enumerate(raw_bytes):
        if bval is not None and bval > best_b:
            best_b = bval
            best_idx = idx
    return {
        "url": _to_https(raw_ftps[best_idx]),
        "bytes": raw_bytes[best_idx],
        "status": "MATCHED_SINGLE_LARGEST",
        "mate_selected": 1,
        "n_files_in_record": len(raw_ftps),
    }


def _verify_fastq_gz_integrity(path: Path, *, require_eof: bool = False) -> tuple[bool, str]:
    """Verify gzip magic bytes, non-empty decompressed FASTQ `@` header, and optional clean multi-member EOF."""
    if not path.is_file() or path.stat().st_size < 18:
        return False, "FILE_MISSING_OR_TOO_SMALL"
    with path.open("rb") as fh:
        head = fh.read(2)
        if head != b"\x1f\x8b":
            return False, f"BAD_GZIP_MAGIC:{head!r}"
        fh.seek(0)
        dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
        saw_header = False
        first_byte: bytes | None = None
        last_member_eof = False
        while True:
            chunk = fh.read(262144)
            if not chunk:
                break
            pending = chunk
            while pending:
                last_member_eof = False
                try:
                    out = dec.decompress(pending)
                except zlib.error as exc:
                    if not require_eof and saw_header:
                        return True, "OK_TRUNCATED_SLICE"
                    return False, f"ZLIB_ERROR:{exc}"
                if out and first_byte is None:
                    stripped = out.lstrip(b"\r\n")
                    if stripped:
                        first_byte = stripped[:1]
                        if first_byte != b"@":
                            return False, f"NOT_FASTQ_HEADER:{first_byte!r}"
                        saw_header = True
                        if not require_eof:
                            return True, "OK_SLICE_HEADER"
                if dec.eof:
                    last_member_eof = True
                    tail = dec.unused_data
                    dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
                    pending = tail
                else:
                    pending = b""
        if not saw_header:
            return False, "EMPTY_DECOMPRESSED_STREAM"
        if require_eof and not last_member_eof:
            return False, "GZIP_PREMATURE_EOF"
    return True, "OK_FULL_EOF"


def _default_open_range_stream(
    url: str,
    start: int,
    end: int | None,
    timeout: int,
    extra_headers: Mapping[str, str] | None = None,
) -> tuple[int, dict[str, str], Any | None]:
    hdrs = {
        "User-Agent": "ExploreALS-Reproducibility/1.2",
        "Accept-Encoding": "identity",
        "Range": f"bytes={start}-{end}" if end is not None else f"bytes={start}-",
    }
    if extra_headers:
        hdrs.update(extra_headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        status = int(getattr(resp, "status", 200))
        resp_hdrs = {k.lower(): v for k, v in resp.headers.items()}
        return status, resp_hdrs, resp
    except urllib.error.HTTPError as err:
        resp_hdrs = {k.lower(): v for k, v in (err.headers.items() if err.headers else ())}
        if int(err.code) in (404, 416):
            return int(err.code), resp_hdrs, None
        raise


def _default_fetch_range(
    url: str,
    start: int,
    end: int | None,
    timeout: int,
    extra_headers: Mapping[str, str] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    status, resp_hdrs, resp = _default_open_range_stream(url, start, end, timeout, extra_headers=extra_headers)
    if resp is None:
        return status, resp_hdrs, b""
    max_read = (end - start + 1) if end is not None else None
    try:
        buf = bytearray()
        while True:
            want = 262144 if max_read is None else min(262144, max_read - len(buf))
            if want <= 0:
                break
            blk = resp.read(want)
            if not blk:
                break
            buf.extend(blk)
        return status, resp_hdrs, bytes(buf)
    finally:
        resp.close()


def download_ena_fastq_slice(
    url: str,
    dest_path: Path,
    *,
    target_mb: float | None = 58.0,
    full_file: bool = False,
    chunk_mb: float = 32.0,
    min_completeness: float = 0.85,
    disk_floor_gib: float = 50.0,
    expected_bytes: int | None = None,
    fallback_url: str | None = None,
    max_retries_per_chunk: int = 5,
    timeout: int = 60,
    live_api: bool = False,
    stream_single_range: bool | None = None,
    _fetch_range_fn: Callable[[str, int, int | None, int], tuple[int, dict[str, str], bytes]] | None = None,
    _open_stream_fn: Callable[[str, int, int | None, int], tuple[int, dict[str, str], Any | None]] | None = None,
    _disk_free_fn: Callable[[Path], int] | None = None,
    _sleep_fn: Callable[[float], None] | None = None,
) -> dict[str, Any]:
    """Download an HTTPS ENA `.fastq.gz` slice or full file using resumable HTTP Range chunks.

    Enforces HTTPS-only URLs (including optional `fallback_url`), strict HTTP 206 `Content-Range`
    offset/length matching (never appending a byte-0 HTTP 200 fallback onto a non-empty `.part` file),
    fail-fast HTTP 404 / `BAD_GZIP_MAGIC` handling, HTTP 416 EOF handling, gzip decompression
    validation (`@` FASTQ header + clean EOF for `full_file=True`), exact 100% completeness for
    `full_file=True` vs `min(target_bytes, remote_total)` completeness for slices, pre- and per-chunk
    disk-floor checks, and Windows-safe atomic `os.replace()` commit.

    Optional `fallback_url` (e.g., paired R2 mate when ENA serves a corrupt HTML directory index or 404
    at R1) triggers ONLY at byte offset 0 on `BAD_GZIP_MAGIC`, `HTTP_404_NOT_FOUND`, or `NOT_FASTQ_HEADER`
    — NEVER on `HTTP_200_ON_RANGE_RESUME`, disk-floor violations, or transient 5xx/timeouts. Callers
    performing strand-specific or barcode-mate (10x/UMI) analyses MUST inspect `used_fallback`.
    """
    url_s = str(url or "").strip()
    if not url_s.lower().startswith("https://"):
        raise ValueError(f"HTTPS_REQUIRED: refusing non-HTTPS FASTQ URL {url_s!r}")
    fb_s: str | None = None
    if fallback_url is not None and str(fallback_url).strip():
        fb_cand = str(fallback_url).strip()
        if not fb_cand.lower().startswith("https://"):
            raise ValueError(f"HTTPS_REQUIRED: refusing non-HTTPS fallback FASTQ URL {fb_cand!r}")
        if fb_cand != url_s:
            fb_s = fb_cand
    if isinstance(full_file, bool) is False:
        raise ValueError(f"full_file must be bool, got {full_file!r}")
    chunk_bytes = int(round(float(chunk_mb) * 1024 * 1024))
    if chunk_bytes < 1024:
        raise ValueError(f"chunk_mb too small ({chunk_mb!r})")
    if not (0.0 < float(min_completeness) <= 1.0):
        raise ValueError(f"min_completeness must be in (0, 1], got {min_completeness!r}")
    if float(disk_floor_gib) < 0.0:
        raise ValueError(f"disk_floor_gib must be >= 0, got {disk_floor_gib!r}")
    if expected_bytes is not None and (isinstance(expected_bytes, bool) or int(expected_bytes) <= 0):
        raise ValueError(f"expected_bytes must be positive int or None, got {expected_bytes!r}")

    target_bytes: int | None = None
    if not full_file:
        if target_mb is None or float(target_mb) <= 0.0:
            raise ValueError(f"target_mb must be > 0 when full_file=False, got {target_mb!r}")
        target_bytes = int(round(float(target_mb) * 1024 * 1024))

    dest = Path(dest_path)
    fb_meta_fp = dest.parent / f"{dest.name}.fallback.json"
    disk_floor_bytes = int(round(float(disk_floor_gib) * (1024 ** 3)))

    def _free_bytes_for(p: Path) -> int:
        if _disk_free_fn is not None:
            return int(_disk_free_fn(p))
        cur = p
        while not cur.exists() and cur != cur.parent:
            cur = cur.parent
        return int(shutil.disk_usage(cur).free)

    def _assert_disk_room(additional_needed: int) -> None:
        free_b = _free_bytes_for(dest.parent)
        projected = free_b - max(0, int(additional_needed))
        if projected < disk_floor_bytes:
            raise RuntimeError(
                f"DISK_BELOW_SAFETY_FLOOR: free={free_b / (1024 ** 3):.2f} GiB, "
                f"needed={max(0, additional_needed) / (1024 ** 3):.3f} GiB, floor={disk_floor_gib} GiB"
            )

    # 1. Re-validate existing cached destination (never fabricate primary provenance or loop on fallback size!)
    if dest.is_file():
        sz = dest.stat().st_size
        fb_meta: dict[str, Any] | None = None
        if fb_meta_fp.is_file():
            try:
                cand_meta = json.loads(fb_meta_fp.read_text(encoding="utf-8"))
                if isinstance(cand_meta, dict) and cand_meta.get("used_fallback") is True:
                    fb_meta = cand_meta
            except Exception:  # noqa: BLE001
                fb_meta = None

        eff_exp_bytes = (
            int(fb_meta["bytes_written"])
            if (fb_meta is not None and isinstance(fb_meta.get("bytes_written"), int) and fb_meta["bytes_written"] > 0)
            else expected_bytes
        )
        if full_file:
            ok_gz, _ = _verify_fastq_gz_integrity(dest, require_eof=True)
            size_ok = (eff_exp_bytes is None) or (sz == int(eff_exp_bytes))
            if ok_gz and size_ok:
                rec_c: dict[str, Any] = {
                    "path": str(dest),
                    "url": url_s,
                    "source_url_used": fb_meta.get("source_url_used") if fb_meta else (url_s if fb_s is None else None),
                    "used_fallback": True if fb_meta else (False if fb_s is None else None),
                    "status": "CACHED_VALID",
                    "full_file": True,
                    "bytes_written": sz,
                    "expected_bytes": eff_exp_bytes or sz,
                    "remote_total_bytes": fb_meta.get("remote_total_bytes") if fb_meta else expected_bytes,
                    "completeness_frac": 1.0,
                    "n_chunks": 0,
                    "resumed_from_bytes": 0,
                    "gzip_magic_ok": True,
                }
                if fb_meta is not None and fb_meta.get("primary_failure_reason"):
                    rec_c["primary_failure_reason"] = str(fb_meta["primary_failure_reason"])
                elif fb_meta is None and fb_s is not None:
                    rec_c["cache_provenance_unknown"] = True
                return rec_c
        else:
            assert target_bytes is not None
            slice_exp = min(target_bytes, int(eff_exp_bytes)) if eff_exp_bytes is not None else target_bytes
            if sz >= int(slice_exp * float(min_completeness)):
                ok_gz, _ = _verify_fastq_gz_integrity(dest, require_eof=False)
                if ok_gz:
                    rec_s: dict[str, Any] = {
                        "path": str(dest),
                        "url": url_s,
                        "source_url_used": fb_meta.get("source_url_used") if fb_meta else (url_s if fb_s is None else None),
                        "used_fallback": True if fb_meta else (False if fb_s is None else None),
                        "status": "CACHED_VALID",
                        "full_file": False,
                        "bytes_written": sz,
                        "expected_bytes": slice_exp,
                        "remote_total_bytes": fb_meta.get("remote_total_bytes") if fb_meta else expected_bytes,
                        "completeness_frac": round(min(1.0, sz / max(slice_exp, 1)), 4),
                        "n_chunks": 0,
                        "resumed_from_bytes": 0,
                        "gzip_magic_ok": True,
                    }
                    if fb_meta is not None and fb_meta.get("primary_failure_reason"):
                        rec_s["primary_failure_reason"] = str(fb_meta["primary_failure_reason"])
                    elif fb_meta is None and fb_s is not None:
                        rec_s["cache_provenance_unknown"] = True
                    return rec_s

    if _fetch_range_fn is None and _open_stream_fn is None and not live_api:
        raise RuntimeError(
            "OFFLINE_GUARD: download_ena_fastq_slice requires live_api=True (or _fetch_range_fn/_open_stream_fn for offline tests)"
        )

    use_stream = bool(stream_single_range) if stream_single_range is not None else (_fetch_range_fn is None)

    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.parent / f"{dest.name}.part"
    sleep_fn = _sleep_fn or time.sleep
    cr_re = re.compile(r"^bytes\s+(\d+)-(\d+)/(\d+|\*)$", re.IGNORECASE)
    cr416_re = re.compile(r"^bytes\s+\*/(\d+)$", re.IGNORECASE)

    def _download_once(active_url: str, active_expected_bytes: int | None, *, allow_resume: bool) -> dict[str, Any]:
        got = 0
        resumed_from = 0
        if allow_resume and part.is_file() and part.stat().st_size > 0:
            ok_part, _ = _verify_fastq_gz_integrity(part, require_eof=False)
            if ok_part:
                got = part.stat().st_size
                resumed_from = got
            else:
                part.unlink()
        elif part.is_file():
            part.unlink()

        remote_total: int | None = int(active_expected_bytes) if active_expected_bytes is not None else None
        server_total_seen = False
        first_etag: str | None = None
        n_chunks = 0

        # Pre-check disk floor BEFORE creating/opening `.part` so floor stops never leave 0-byte `.part` litter.
        if not full_file:
            assert target_bytes is not None
            pre_goal = min(target_bytes, remote_total) if remote_total is not None else target_bytes
            if got < pre_goal:
                _assert_disk_room(pre_goal - got)
        elif remote_total is None or got < remote_total:
            _assert_disk_room((remote_total - got) if remote_total is not None else chunk_bytes)

        with part.open("ab" if got > 0 else "wb") as out_fh:
            if use_stream:
                stalled_retries = 0
                total_resumes = 0
                max_resumes = max(25, int(max_retries_per_chunk) * 5)
                last_err = ""
                while True:
                    if not full_file:
                        assert target_bytes is not None
                        goal = min(target_bytes, remote_total) if remote_total is not None else target_bytes
                        if got >= goal:
                            break
                        req_end: int | None = goal - 1
                        _assert_disk_room(goal - got)
                    else:
                        if remote_total is not None and got >= remote_total:
                            break
                        req_end = (remote_total - 1) if remote_total is not None else None
                        rem_need = (remote_total - got) if remote_total is not None else chunk_bytes
                        _assert_disk_room(rem_need)

                    resp = None
                    read_this_stream = 0
                    stop_download = False
                    try:
                        if _open_stream_fn is not None:
                            status, hdrs, resp = _open_stream_fn(active_url, got, req_end, timeout)
                            hdrs = {str(k).lower(): str(v) for k, v in (hdrs or {}).items()}
                        else:
                            ex_h = {"If-Range": first_etag} if first_etag else None
                            status, hdrs, resp = _default_open_range_stream(active_url, got, req_end, timeout, extra_headers=ex_h)

                        if status == 404:
                            raise ValueError(f"HTTP_404_NOT_FOUND: {active_url}")

                        if status == 416:
                            m416 = cr416_re.match(hdrs.get("content-range", "").strip())
                            if m416 and got >= int(m416.group(1)) and got > 0:
                                remote_total = int(m416.group(1))
                                break
                            raise RuntimeError(f"HTTP_416_RANGE_UNSATISFIABLE at offset={got} ({hdrs.get('content-range')})")

                        want_total: int | None = None
                        if status == 206:
                            cr_raw = hdrs.get("content-range", "").strip()
                            mcr = cr_re.match(cr_raw)
                            if not mcr:
                                raise RuntimeError(f"MALFORMED_CONTENT_RANGE: {cr_raw!r}")
                            cr_s, cr_e, cr_tot_s = int(mcr.group(1)), int(mcr.group(2)), mcr.group(3)
                            if cr_s != got:
                                raise RuntimeError(f"RANGE_OFFSET_MISMATCH: expected start={got}, got {cr_s}")
                            want_total = cr_e - cr_s + 1
                            etag = hdrs.get("etag", "").strip()
                            if etag:
                                if first_etag is None:
                                    first_etag = etag
                                elif etag != first_etag:
                                    raise ValueError(f"ETAG_CHANGED_MID_DOWNLOAD: {first_etag!r} -> {etag!r}")
                            if cr_tot_s != "*":
                                cr_tot = int(cr_tot_s)
                                if server_total_seen and remote_total is not None and cr_tot != remote_total:
                                    raise ValueError(f"REMOTE_SIZE_CHANGED: {remote_total} -> {cr_tot}")
                                remote_total = cr_tot
                                server_total_seen = True
                        elif status == 200:
                            if got > 0:
                                raise ValueError(
                                    f"HTTP_200_ON_RANGE_RESUME: server ignored Range at offset={got} (refusing corruption)"
                                )
                            cl = hdrs.get("content-length", "").strip()
                            if cl.isdigit():
                                remote_total = int(cl)
                            if not full_file:
                                assert target_bytes is not None
                                want_total = min(target_bytes, remote_total) if remote_total is not None else target_bytes
                            else:
                                want_total = remote_total
                            stop_download = True
                        else:
                            raise IOError(f"UNEXPECTED_HTTP_STATUS: {status}")

                        if resp is None:
                            raise IOError(f"EMPTY_STREAM_RESPONSE: status={status}")

                        magic_buf = bytearray()
                        last_disk_chk = 0
                        while want_total is None or read_this_stream < want_total:
                            want_blk = 262144 if want_total is None else min(262144, want_total - read_this_stream)
                            blk = resp.read(want_blk)
                            if not blk:
                                break
                            if got == 0:
                                magic_buf.extend(blk)
                                if len(magic_buf) < 2:
                                    continue
                                if bytes(magic_buf[:2]) != b"\x1f\x8b":
                                    raise ValueError(f"BAD_GZIP_MAGIC: {bytes(magic_buf[:8])!r}")
                                blk = bytes(magic_buf)
                                magic_buf.clear()
                            out_fh.write(blk)
                            out_fh.flush()
                            got += len(blk)
                            read_this_stream += len(blk)
                            if read_this_stream - last_disk_chk >= 16_777_216:
                                _assert_disk_room(chunk_bytes)
                                last_disk_chk = read_this_stream

                        if got == 0 and magic_buf:
                            raise ValueError(f"BAD_GZIP_MAGIC: {bytes(magic_buf[:8])!r}")

                        if read_this_stream > 0:
                            n_chunks += 1
                            stalled_retries = 0
                        if stop_download:
                            if want_total is not None and read_this_stream < want_total:
                                last_err = f"SHORT_STREAM_READ: got {read_this_stream} < {want_total}"
                                stop_download = False
                            else:
                                break
                        if full_file and remote_total is not None and got >= remote_total:
                            break
                        if not full_file:
                            assert target_bytes is not None
                            goal_now = min(target_bytes, remote_total) if remote_total is not None else target_bytes
                            if got >= goal_now:
                                break
                        # Mid-stream server drop: keep all flushed bytes in .part and resume from exact `got`!
                        if read_this_stream == 0:
                            stalled_retries += 1
                            last_err = last_err or f"EMPTY_STREAM_DROP at offset={got}"
                        else:
                            total_resumes += 1
                            if total_resumes > max_resumes:
                                raise RuntimeError(f"MAX_STREAM_RESUMES_EXCEEDED ({max_resumes}) at offset={got}")
                            continue
                    except ValueError:
                        out_fh.close()
                        if part.is_file():
                            part.unlink()
                        raise
                    except RuntimeError as r_exc:
                        if "DISK_BELOW_SAFETY_FLOOR" in str(r_exc) or "MAX_STREAM_RESUMES_EXCEEDED" in str(r_exc):
                            raise
                        if read_this_stream > 0:
                            n_chunks += 1
                            stalled_retries = 0
                            total_resumes += 1
                            if total_resumes > max_resumes:
                                raise RuntimeError(f"MAX_STREAM_RESUMES_EXCEEDED ({max_resumes}) at offset={got}: {r_exc}") from r_exc
                            sleep_fn(0.5)
                            continue
                        stalled_retries += 1
                        last_err = f"{type(r_exc).__name__}: {r_exc}"
                    except Exception as exc:  # noqa: BLE001
                        if read_this_stream > 0:
                            n_chunks += 1
                            stalled_retries = 0
                            total_resumes += 1
                            if total_resumes > max_resumes:
                                raise RuntimeError(f"MAX_STREAM_RESUMES_EXCEEDED ({max_resumes}) at offset={got}: {exc}") from exc
                            sleep_fn(0.5)
                            continue
                        stalled_retries += 1
                        last_err = f"{type(exc).__name__}: {exc}"
                    finally:
                        if resp is not None:
                            try:
                                resp.close()
                            except Exception:  # noqa: BLE001
                                pass

                    if stalled_retries >= max(1, int(max_retries_per_chunk)):
                        raise RuntimeError(f"CHUNK_DOWNLOAD_FAILED at offset={got}: {last_err}")
                    sleep_fn(min(5.0, 0.5 * stalled_retries))
            else:
                while True:
                    if not full_file:
                        assert target_bytes is not None
                        goal = min(target_bytes, remote_total) if remote_total is not None else target_bytes
                        if got >= goal:
                            break
                        req_end = min(goal - 1, got + chunk_bytes - 1)
                        _assert_disk_room(goal - got)
                    else:
                        if remote_total is not None and got >= remote_total:
                            break
                        req_end = (
                            min(remote_total - 1, got + chunk_bytes - 1)
                            if remote_total is not None
                            else (got + chunk_bytes - 1)
                        )
                        rem_need = (remote_total - got) if remote_total is not None else chunk_bytes
                        _assert_disk_room(rem_need)

                    chunk_done = False
                    last_err = ""
                    stop_download = False
                    for att in range(max(1, int(max_retries_per_chunk))):
                        try:
                            if _fetch_range_fn is not None:
                                status, hdrs, data = _fetch_range_fn(active_url, got, req_end, timeout)
                                hdrs = {str(k).lower(): str(v) for k, v in (hdrs or {}).items()}
                            else:
                                ex_h = {"If-Range": first_etag} if first_etag else None
                                status, hdrs, data = _default_fetch_range(active_url, got, req_end, timeout, extra_headers=ex_h)

                            if status == 404:
                                raise ValueError(f"HTTP_404_NOT_FOUND: {active_url}")

                            if status == 416:
                                m416 = cr416_re.match(hdrs.get("content-range", "").strip())
                                if m416 and got >= int(m416.group(1)) and got > 0:
                                    remote_total = int(m416.group(1))
                                    chunk_done = True
                                    stop_download = True
                                    break
                                raise RuntimeError(f"HTTP_416_RANGE_UNSATISFIABLE at offset={got} ({hdrs.get('content-range')})")

                            if status == 206:
                                cr_raw = hdrs.get("content-range", "").strip()
                                mcr = cr_re.match(cr_raw)
                                if not mcr:
                                    raise RuntimeError(f"MALFORMED_CONTENT_RANGE: {cr_raw!r}")
                                cr_s, cr_e, cr_tot_s = int(mcr.group(1)), int(mcr.group(2)), mcr.group(3)
                                if cr_s != got:
                                    raise RuntimeError(f"RANGE_OFFSET_MISMATCH: expected start={got}, got {cr_s}")
                                exp_chunk_len = cr_e - cr_s + 1
                                if len(data) != exp_chunk_len:
                                    raise IOError(f"SHORT_CHUNK_READ: got {len(data)} != expected {exp_chunk_len}")
                                etag = hdrs.get("etag", "").strip()
                                if etag:
                                    if first_etag is None:
                                        first_etag = etag
                                    elif etag != first_etag:
                                        raise ValueError(f"ETAG_CHANGED_MID_DOWNLOAD: {first_etag!r} -> {etag!r}")
                                if cr_tot_s != "*":
                                    cr_tot = int(cr_tot_s)
                                    if server_total_seen and remote_total is not None and cr_tot != remote_total:
                                        raise ValueError(f"REMOTE_SIZE_CHANGED: {remote_total} -> {cr_tot}")
                                    remote_total = cr_tot
                                    server_total_seen = True
                                if got == 0 and data[:2] != b"\x1f\x8b":
                                    raise ValueError(f"BAD_GZIP_MAGIC: {data[:8]!r}")
                                out_fh.write(data)
                                out_fh.flush()
                                got += len(data)
                                n_chunks += 1
                                chunk_done = True
                                if remote_total is not None and got >= remote_total:
                                    stop_download = True
                                break

                            if status == 200:
                                if got > 0:
                                    raise ValueError(
                                        f"HTTP_200_ON_RANGE_RESUME: server ignored Range at offset={got} (refusing corruption)"
                                    )
                                cl = hdrs.get("content-length", "").strip()
                                if cl.isdigit():
                                    remote_total = int(cl)
                                if not full_file:
                                    assert target_bytes is not None
                                    data = data[:target_bytes]
                                if data[:2] != b"\x1f\x8b":
                                    raise ValueError(f"BAD_GZIP_MAGIC: {data[:8]!r}")
                                out_fh.write(data)
                                out_fh.flush()
                                got += len(data)
                                n_chunks += 1
                                chunk_done = True
                                stop_download = True
                                break

                            raise IOError(f"UNEXPECTED_HTTP_STATUS: {status}")
                        except ValueError:
                            out_fh.close()
                            if part.is_file():
                                part.unlink()
                            raise
                        except Exception as exc:  # noqa: BLE001
                            last_err = f"{type(exc).__name__}: {exc}"
                            if att + 1 < max(1, int(max_retries_per_chunk)):
                                sleep_fn(min(5.0, 0.5 * (att + 1)))

                    if not chunk_done:
                        raise RuntimeError(f"CHUNK_DOWNLOAD_FAILED at offset={got}: {last_err}")
                    if stop_download:
                        break

        # 2. Final completeness & gzip content verification before atomic commit
        if full_file:
            if remote_total is not None and got != remote_total:
                raise RuntimeError(f"FULL_FILE_TRUNCATED: got={got} != remote_total={remote_total}")
            ok_gz, gz_reason = _verify_fastq_gz_integrity(part, require_eof=True)
            if not ok_gz:
                if gz_reason.startswith(("BAD_GZIP_MAGIC", "NOT_FASTQ_HEADER", "ZLIB_ERROR")):
                    part.unlink()
                raise RuntimeError(f"FULL_FILE_GZIP_INVALID: {gz_reason}")
            exp_final = remote_total if remote_total is not None else got
            comp_frac = round(got / max(exp_final, 1), 4)
        else:
            assert target_bytes is not None
            exp_final = min(target_bytes, remote_total) if remote_total is not None else target_bytes
            min_req = int(exp_final * float(min_completeness))
            if got < min_req:
                raise RuntimeError(f"SLICE_INCOMPLETE: got={got} < min_required={min_req} (expected={exp_final})")
            ok_gz, gz_reason = _verify_fastq_gz_integrity(part, require_eof=False)
            if not ok_gz:
                part.unlink()
                raise ValueError(f"INVALID_FASTQ_GZIP_CONTENT: {gz_reason}")
            comp_frac = round(min(1.0, got / max(exp_final, 1)), 4)

        os.replace(part, dest)
        return {
            "path": str(dest),
            "url": url_s,
            "source_url_used": active_url,
            "used_fallback": False,
            "status": "DOWNLOADED_FULL" if full_file else "DOWNLOADED_SLICE",
            "full_file": full_file,
            "bytes_written": got,
            "expected_bytes": exp_final,
            "remote_total_bytes": remote_total,
            "completeness_frac": comp_frac,
            "n_chunks": n_chunks,
            "resumed_from_bytes": resumed_from,
            "gzip_magic_ok": True,
        }

    had_valid_primary_part = bool(
        part.is_file() and part.stat().st_size > 0 and _verify_fastq_gz_integrity(part, require_eof=False)[0]
    )
    try:
        res_primary = _download_once(url_s, expected_bytes, allow_resume=True)
        if fb_meta_fp.is_file():
            fb_meta_fp.unlink()
        return res_primary
    except (ValueError, RuntimeError) as exc:
        msg = str(exc)
        fallback_eligible = (
            fb_s is not None
            and not had_valid_primary_part
            and (
                "BAD_GZIP_MAGIC" in msg
                or "HTTP_404_NOT_FOUND" in msg
                or "NOT_FASTQ_HEADER" in msg
            )
        )
        if not fallback_eligible:
            raise
        if part.is_file():
            part.unlink()
        res_fb = _download_once(fb_s, None, allow_resume=False)
        res_fb["used_fallback"] = True
        res_fb["primary_failure_reason"] = msg
        fb_meta_fp.write_text(
            json.dumps(
                {
                    "used_fallback": True,
                    "primary_url": url_s,
                    "source_url_used": fb_s,
                    "bytes_written": res_fb["bytes_written"],
                    "remote_total_bytes": res_fb["remote_total_bytes"],
                    "primary_failure_reason": msg,
                },
                sort_keys=True,
            ) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        return res_fb


def audit_sra_native_filetypes(
    bioproject: str,
    *,
    live_api: bool = False,
    esearch_payload: dict[str, Any] | None = None,
    xml_payload: str | None = None,
    max_runs_inspect: int = 100,
    timeout: int = 30,
    _http_get_text: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    """Query native NCBI SRA XML (`supertype="Original"`) to verify submitted file formats (POD5/FAST5/MM-BAM/FASTQ).

    Bypasses blank ENA `submitted_format: []` fields on NCBI `PRJNA*` BioProjects, supports strict
    offline-first dependency injection (`live_api=False`, `xml_payload=...`, or `_http_get_text=...`),
    and reports exact `n_runs_total` vs `n_runs_inspected` without silent truncation.
    """
    bp = str(bioproject or "").strip().upper()
    if not re.match(r"^PRJ[EDN][A-Z]\d+$", bp):
        raise ValueError(f"INVALID_BIOPROJECT: {bioproject!r}")

    def _get(u: str) -> str:
        if _http_get_text is not None:
            return _http_get_text(u)
        if not live_api:
            raise ValueError(f"audit_sra_native_filetypes({bp!r}) requires xml_payload, _http_get_text, or live_api=True")
        req = urllib.request.Request(u, headers={"User-Agent": "CarbonALS-PublicAPIs/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="ignore")

    xml_chunks: list[str] = []
    n_sra_uids_total = 0
    n_sra_uids_inspected = 0
    if xml_payload is not None:
        xml_chunks.append(xml_payload)
    else:
        if esearch_payload is not None:
            es_js = esearch_payload
        else:
            u_es = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
                f"db=sra&term={urllib.parse.quote(bp + '[BioProject]')}&retmax={int(max_runs_inspect)}&retmode=json"
            )
            es_js = json.loads(_get(u_es))
            if live_api and _http_get_text is None:
                time.sleep(0.35)
        chk = assert_ncbi_esearch_translation_clean(es_js, require_tags=("[bioproject]",))
        n_sra_uids_total = chk["count"]
        ids = [str(x) for x in (es_js.get("esearchresult", {}).get("idlist") or []) if str(x).strip()]
        ids_use = ids[: int(max_runs_inspect)]
        n_sra_uids_inspected = len(ids_use)
        for i in range(0, len(ids_use), 100):
            batch = ids_use[i : i + 100]
            u_ef = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=sra&id={','.join(batch)}&retmode=xml"
            xml_chunks.append(_get(u_ef))
            if live_api and _http_get_text is None:
                time.sleep(0.35)

    orig_filetypes: set[str] = set()
    orig_semantics: set[str] = set()
    all_supertypes: set[str] = set()
    orig_filenames: list[str] = []
    n_runs_parsed = 0
    has_controlled = False

    for xtxt in xml_chunks:
        if not xtxt.strip():
            continue
        root = ET.fromstring(xtxt)
        for run_el in root.findall(".//RUN_SET/RUN"):
            n_runs_parsed += 1
            if str(run_el.attrib.get("access") or "").lower() == "controlled":
                has_controlled = True
            for sf in run_el.findall(".//SRAFiles/SRAFile"):
                st = str(sf.attrib.get("supertype") or "").strip()
                if st:
                    all_supertypes.add(st)
                if st and st.lower() != "original":
                    continue
                ft = str(sf.attrib.get("filetype") or "").strip()
                sem = str(sf.attrib.get("semantic_name") or "").strip()
                fn = str(sf.attrib.get("filename") or "").strip()
                if ft:
                    orig_filetypes.add(ft)
                if sem:
                    orig_semantics.add(sem)
                if fn and fn not in orig_filenames:
                    orig_filenames.append(fn)
                for alt in sf.findall(".//Alternatives"):
                    if str(alt.attrib.get("free_egress") or "").lower() == "false" or str(alt.attrib.get("access_type") or "").lower() == "controlled":
                        has_controlled = True

    sig_tokens = ("POD5", "FAST5", "BLOW5", "MODBAM", "DORADO_MM")
    has_signal = any(
        tok in s.upper()
        for s in (list(orig_filetypes) + list(orig_semantics) + orig_filenames)
        for tok in sig_tokens
    )
    return {
        "bioproject": bp,
        "n_sra_uids_total": n_sra_uids_total if xml_payload is None else n_runs_parsed,
        "n_sra_uids_inspected": n_sra_uids_inspected if xml_payload is None else n_runs_parsed,
        "n_runs_parsed": n_runs_parsed,
        "truncated": bool(xml_payload is None and n_sra_uids_total > n_sra_uids_inspected),
        "all_supertypes_seen": sorted(all_supertypes),
        "original_filetypes": sorted(orig_filetypes),
        "original_semantic_names": sorted(orig_semantics),
        "sample_original_filenames": orig_filenames[:12],
        "has_controlled_access": has_controlled,
        "has_signal_pod5_fast5_or_mm_bam": has_signal,
    }


def search_geo_gds(
    query: str,
    *,
    entry_type: str | None = "gse",
    retmax: int = 20,
    live_api: bool = False,
    payload: dict[str, Any] | None = None,
    strict_no_all_fields: bool = False,
    timeout: int = 25,
    _http_get_text: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    """Offline-first NCBI GEO GDS `esearch` defaulting to `"gse"[Entry Type]` with translation & truncation guards."""
    q_clean = str(query or "").strip()
    if not q_clean:
        raise ValueError("search_geo_gds requires a non-empty query")
    eff_q = q_clean
    if entry_type and "[entry type]" not in q_clean.lower():
        eff_q = f'({q_clean}) AND "{entry_type}"[Entry Type]'

    if payload is not None:
        js = payload
    else:
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
            f"db=gds&term={urllib.parse.quote(eff_q)}&retmax={int(retmax)}&retmode=json"
        )
        if _http_get_text is not None:
            js = json.loads(_http_get_text(url))
        elif live_api:
            req = urllib.request.Request(url, headers={"User-Agent": "CarbonALS-PublicAPIs/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                js = json.loads(resp.read().decode("utf-8"))
        else:
            raise ValueError("search_geo_gds requires payload, _http_get_text, or live_api=True")

    chk = assert_ncbi_esearch_translation_clean(
        js,
        forbidden_fallback="[All Fields]" if strict_no_all_fields else "",
        require_tags=("[entry type]",) if (entry_type and payload is None) else (),
    )
    idlist = [str(x) for x in (js.get("esearchresult", {}).get("idlist") or []) if str(x).strip()]
    total_cnt = chk["count"]
    return {
        "query_effective": eff_q,
        "querytranslation": chk["querytranslation"],
        "total_count": total_cnt,
        "returned_count": len(idlist),
        "truncated": total_cnt > len(idlist),
        "gds_ids": idlist,
    }


def format_external_live_citations(
    resolved_citations: dict[str, dict[str, Any]],
    key_to_cit_id: dict[str, str],
) -> dict[str, dict[str, Any]]:
    """Format live-API-resolved external methodological citations with int `year`/`pub_year`, `pub_types`, and erratum flag.

    Fails loud if any requested key is missing, maps `publication_types` -> `pub_types`, preserves
    `is_preprint`/`preprint_status`, and sets `live_api_erratum_notice_present` to `None` (not `False`)
    on non-PubMed entries where PubMed `CommentsCorrectionsList` was not queried.
    """
    out: dict[str, dict[str, Any]] = {}
    for alias, cid in key_to_cit_id.items():
        rec = resolved_citations.get(cid)
        if not isinstance(rec, dict):
            raise KeyError(f"MISSING_RESOLVED_CITATION: alias={alias!r}, cid={cid!r}")
        m_yr = re.search(r"\b((?:19|20)\d{2})\b", str(rec.get("pubdate") or rec.get("year") or ""))
        yr_int = int(m_yr.group(1)) if m_yr else None
        pts = list(rec.get("pub_types") or rec.get("publication_types") or [])
        doi = str(rec.get("doi") or "").strip() or None
        is_prep = is_preprint_record(rec)
        has_pmid = bool(str(rec.get("pmid") or "").strip())
        err_list: list[str] = []
        if has_pmid:
            raw_err = rec.get("erratum_in_pmids") or []
            if isinstance(raw_err, (list, tuple)):
                for item in raw_err:
                    s_item = str(item or "").strip()
                    if s_item and s_item not in err_list:
                        err_list.append(s_item)
            raw_corr = rec.get("corrections_noted") or []
            if isinstance(raw_corr, (list, tuple)):
                for item in raw_corr:
                    if isinstance(item, dict) and str(item.get("ref_type") or "").strip() == "ErratumIn":
                        s_item = str(item.get("pmid") or item.get("ref_source") or "").strip()
                        if s_item and s_item not in err_list:
                            err_list.append(s_item)
        err_flag: bool | None = bool(err_list) if has_pmid else None
        rec_out: dict[str, Any] = {
            "pmid": str(rec["pmid"]).strip() if has_pmid else None,
            "doi": doi,
            "pmcid": rec.get("pmcid"),
            "first_author": rec.get("first_author"),
            "senior_author": rec.get("senior_author"),
            "journal": rec.get("journal"),
            "pubdate": rec.get("pubdate"),
            "year": yr_int,
            "pub_year": yr_int,
            "pub_types": pts,
            "is_preprint": is_prep,
            "preprint_status": "UNREFEREED_PREPRINT" if is_prep else "PEER_REVIEWED_OR_OTHER",
            "title": rec.get("title"),
            "has_retraction_notice": bool(rec.get("has_retraction_notice", False)),
            "live_api_erratum_notice_present": err_flag,
            "source_api": rec.get("source_api"),
        }
        if has_pmid:
            rec_out["erratum_in_pmids"] = err_list
        if rec.get("preprint_server"):
            rec_out["preprint_server"] = str(rec["preprint_server"]).strip()
        out[alias] = rec_out
    return out
