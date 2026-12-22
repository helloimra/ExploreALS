"""Shared schema-enforcing upsert and bidirectional integrity helpers for `schemas/verified_citations_lock.json`.

Centralizes living-intake citation lock maintenance so release scripts (`*a_refresh_citations_lock_v*.py`)
cannot clobber existing `DOI -> PMID` / `PMCID` reverse links or emit malformed CT.gov NCT records.
"""
from __future__ import annotations

import re
from typing import Any

PMID_DIGITS_RE = re.compile(r"^\d{6,9}$")
NCT_ID_RE = re.compile(r"^NCT\d{8}$")
DOI_CLEAN_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def normalize_doi_key(doi: str) -> str:
    """Return canonical lowercase DOI stripped of prefix (`DOI:` / `https://doi.org/`) and trailing punctuation."""
    raw = str(doi or "").strip()
    raw = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", raw, flags=re.IGNORECASE)
    return raw.rstrip(".,;").lower()


def _normalize_has_results(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    s = str(val if val is not None else "false").strip().lower()
    if s in ("true", "1", "yes"):
        return True
    if s in ("false", "0", "no", ""):
        return False
    raise ValueError(f"Invalid CT.gov has_results value: {val!r} (expected bool or 'true'/'false')")


def _is_editorial_or_erratum(rec: dict[str, Any]) -> bool:
    raw_pts = rec.get("pub_types") or rec.get("publication_types") or []
    if isinstance(raw_pts, str):
        raw_pts = [raw_pts]
    return any(
        any(tok in str(pt).lower() for tok in ("published erratum", "erratum", "editorial"))
        for pt in raw_pts
    )


def upsert_pmid(lock: dict[str, Any], pmid: str | int, record: dict[str, Any]) -> dict[str, Any]:
    """Upsert a PMID record in `lock['pmids']` and sync matching `lock['dois'][doi]['pmid']` reverse links.

    Preserves populated metadata on partial updates, auto-populates editorial `first_author` for
    authorless Published Erratum / Editorial records, and rejects explicitly blank primary-article authors.
    """
    pid = re.sub(r"^PMID:\s*", "", str(pmid).strip(), flags=re.IGNORECASE)
    if not PMID_DIGITS_RE.match(pid):
        raise ValueError(f"Invalid PMID format: {pmid!r}")
    pmids = lock.setdefault("pmids", {})
    dois = lock.setdefault("dois", {})

    existing = pmids.get(pid) if isinstance(pmids.get(pid), dict) else {}
    merged = {**existing, **record}
    for protected_key in ("title", "first_author", "journal", "doi", "pmcid"):
        prev_val = str(existing.get(protected_key) or "").strip()
        inc_val = str(record.get(protected_key) or "").strip() if protected_key in record else ""
        if prev_val and not inc_val:
            merged[protected_key] = existing[protected_key]

    cur_fa = str(merged.get("first_author") or "").strip()
    if not cur_fa:
        if _is_editorial_or_erratum(merged):
            jnl = str(merged.get("journal") or "").strip()
            merged["first_author"] = f"{jnl} Editorial" if jnl and jnl.lower() != "unknown" else "Published Erratum"
        elif "first_author" in record:
            raise ValueError(
                f"Primary article PMID:{pid} requires non-empty 'first_author' (got blank on non-erratum record)"
            )

    merged["pmid"] = pid
    pmids[pid] = merged

    doi_raw = str(merged.get("doi") or "").strip()
    if doi_raw:
        doi_key = normalize_doi_key(doi_raw)
        if doi_key in dois and isinstance(dois[doi_key], dict):
            prev_p = str(dois[doi_key].get("pmid") or "").strip()
            if prev_p and prev_p != pid:
                raise ValueError(
                    f"Conflicting reverse PMID on DOI {doi_key!r}: existing={prev_p!r} vs incoming={pid!r}"
                )
            dois[doi_key]["pmid"] = pid
            if merged.get("pmcid") and not dois[doi_key].get("pmcid"):
                dois[doi_key]["pmcid"] = merged["pmcid"]
    return merged


def upsert_doi(lock: dict[str, Any], doi: str, record: dict[str, Any]) -> dict[str, Any]:
    """Upsert a lowercase DOI record in `lock['dois']` while preserving existing `pmid`/`pmcid` reverse links."""
    doi_key = normalize_doi_key(doi)
    if not DOI_CLEAN_RE.match(doi_key):
        raise ValueError(f"Invalid DOI format: {doi!r}")
    dois = lock.setdefault("dois", {})
    pmids = lock.setdefault("pmids", {})

    existing = dois.get(doi_key) if isinstance(dois.get(doi_key), dict) else {}
    prev_pmid = str(existing.get("pmid") or "").strip()
    prev_pmcid = str(existing.get("pmcid") or "").strip()
    inc_pmid = str(record.get("pmid") or "").strip()
    inc_pmcid = str(record.get("pmcid") or "").strip()

    if prev_pmid and inc_pmid and prev_pmid != inc_pmid:
        raise ValueError(
            f"Refusing to overwrite DOI {doi_key!r} reverse PMID {prev_pmid!r} with conflicting {inc_pmid!r}"
        )

    merged = {**existing, **record}
    merged["doi"] = doi_key
    resolved_pmid = inc_pmid or prev_pmid
    if not resolved_pmid:
        # Auto-recover reverse PMID link if lock['pmids'] already holds this DOI
        for p_k, p_rec in pmids.items():
            if isinstance(p_rec, dict) and normalize_doi_key(str(p_rec.get("doi") or "")) == doi_key:
                resolved_pmid = str(p_k)
                break
    if resolved_pmid:
        merged["pmid"] = resolved_pmid
    if inc_pmcid or prev_pmcid:
        merged["pmcid"] = inc_pmcid or prev_pmcid

    dois[doi_key] = merged
    return merged


def upsert_nct(lock: dict[str, Any], nct_id: str, record: dict[str, Any]) -> dict[str, Any]:
    """Upsert a CT.gov NCT record in `lock['ncts']` enforcing canonical lowercase schema keys."""
    nid = str(nct_id or "").strip().upper()
    if not NCT_ID_RE.match(nid):
        raise ValueError(f"Invalid NCT ID format: {nct_id!r}")
    ncts = lock.setdefault("ncts", {})
    existing = ncts.get(nid) if isinstance(ncts.get(nid), dict) else {}
    merged = {**existing, **record}
    merged["nct_id"] = nid

    title = str(merged.get("title") or merged.get("brief_title") or "").strip()
    official_title = str(merged.get("official_title") or title).strip()
    status = str(merged.get("status") or merged.get("overall_status") or "").strip()
    if not title:
        raise ValueError(f"NCT record {nid} requires a non-empty 'title'")
    if not status:
        raise ValueError(f"NCT record {nid} requires a non-empty 'status'")

    merged["title"] = title
    merged["official_title"] = official_title
    merged["status"] = status
    merged["has_results"] = _normalize_has_results(merged.get("has_results", False))
    ncts[nid] = merged
    return merged


def validate_citation_lock_integrity(lock: dict[str, Any]) -> list[str]:
    """Check bidirectional `PMID <-> DOI` consistency, non-dangling reverse links, and canonical NCT schema."""
    errs: list[str] = []
    pmids = lock.get("pmids") or {}
    dois = lock.get("dois") or {}
    ncts = lock.get("ncts") or {}

    dois_low = {str(k).lower(): (str(k), v) for k, v in dois.items() if isinstance(v, dict)}

    # 1. Bidirectional consistency: pmids[p].doi <-> dois[doi].pmid (zero conflicts)
    for pid, prec in pmids.items():
        if not isinstance(prec, dict):
            continue
        d_raw = str(prec.get("doi") or "").strip()
        if not d_raw:
            continue
        d_key = normalize_doi_key(d_raw)
        if d_key in dois_low:
            raw_dk, drec = dois_low[d_key]
            d_pmid = str(drec.get("pmid") or "").strip()
            if d_pmid and d_pmid != str(pid):
                errs.append(
                    f"CITATION_LOCK_BIDIR_CONFLICT: PMID:{pid} -> DOI {raw_dk!r} has conflicting reverse pmid={d_pmid!r}"
                )

    # 2. Zero dangling DOI -> PMID reverse references absent from lock['pmids']
    pmid_keys = {str(k) for k in pmids}
    for dk, drec in dois.items():
        if not isinstance(drec, dict):
            continue
        d_pmid = str(drec.get("pmid") or "").strip()
        if d_pmid and d_pmid not in pmid_keys:
            errs.append(
                f"CITATION_LOCK_DANGLING_DOI_PMID: DOI {dk!r} references pmid={d_pmid!r} absent from lock['pmids']"
            )

    # 3. Canonical CT.gov NCT record fields
    for nid, nrec in ncts.items():
        if not isinstance(nrec, dict):
            errs.append(f"CITATION_LOCK_NCT_INVALID_TYPE: {nid} record is not a JSON object")
            continue
        if not str(nrec.get("title") or "").strip():
            errs.append(f"CITATION_LOCK_NCT_MISSING_TITLE: {nid} missing non-empty 'title'")
        if not str(nrec.get("status") or "").strip():
            errs.append(f"CITATION_LOCK_NCT_MISSING_STATUS: {nid} missing non-empty 'status'")
        if "has_results" in nrec:
            hr_val = nrec.get("has_results")
            if not isinstance(hr_val, bool):
                errs.append(
                    f"CITATION_LOCK_NCT_BAD_HAS_RESULTS: {nid} has_results={hr_val!r} (expected JSON boolean true/false)"
                )

    return errs
