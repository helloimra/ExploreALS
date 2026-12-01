"""Lightweight stdlib-only fail-loud lookup, primary-API citation check, adversarial ledger,
and strict RFC-8259 work-JSON provenance helpers.

Zero third-party imports so any Python or external plugin `uv` environment can import cleanly via:
  from carbon_als.io_guards import (
      build_adversarial_ledger,
      require_hit,
      verify_pmcid_metadata,
      write_work_json,
  )
"""
from __future__ import annotations

from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import re
from typing import Any, Callable, TypeVar
import urllib.request
import xml.etree.ElementTree as ET

T = TypeVar("T")
SEQ_GUARD_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTUacgtu]{15,}(?![A-Za-z0-9_])")


def require_hit(value: T | None, label: str) -> T:
    """Fail loud on missing/empty/False targeted lookups or assertions instead of silently writing {} or None.

    Note: Checks ``value is False`` (not ``not value``) so valid numeric zeros (``0``, ``0.0``) pass cleanly.
    """
    if value is None:
        raise LookupError(f"REQUIRED_LOOKUP_EMPTY: {label} (got None)")
    if value is False:
        raise LookupError(f"REQUIRED_LOOKUP_FALSE: {label} (got False)")
    if isinstance(value, (str, bytes, list, tuple, dict, set)) and len(value) == 0:
        raise LookupError(f"REQUIRED_LOOKUP_EMPTY: {label} (got empty {type(value).__name__})")
    if hasattr(value, "empty") and bool(getattr(value, "empty")):
        raise LookupError(f"REQUIRED_LOOKUP_EMPTY: {label} (got empty DataFrame/Series)")
    return value


def _sanitize_strict(obj: Any) -> Any:
    if isinstance(obj, bool) or obj is None or isinstance(obj, (str, int)):
        return obj
    if isinstance(obj, float):
        if not math.isfinite(obj):
            return None
        return 0.0 if obj == 0.0 else obj
    if isinstance(obj, dict):
        return {str(k): _sanitize_strict(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_strict(v) for v in obj]
    if hasattr(obj, "item"):
        return _sanitize_strict(obj.item())
    if isinstance(obj, Path):
        return obj.as_posix()
    return str(obj)


def build_adversarial_ledger(
    *,
    adjusted_nulls: list[Any] | None = None,
    opposite_or_companion_arms: list[Any] | None = None,
    unmeasured_denominators: list[Any] | None = None,
    status_downgrades: list[Any] | None = None,
    confounding_notes: list[Any] | None = None,
) -> dict[str, list[Any]]:
    """Build a structured Rule-10 `contradictions_and_exclusions` block requiring at least one substantive entry."""
    ledger = {
        "adjusted_nulls": list(adjusted_nulls or []),
        "opposite_or_companion_arms": list(opposite_or_companion_arms or []),
        "unmeasured_denominators": list(unmeasured_denominators or []),
        "status_downgrades": list(status_downgrades or []),
        "confounding_notes": list(confounding_notes or []),
    }
    if not any(ledger.values()):
        raise ValueError(
            "EMPTY_ADVERSARIAL_LEDGER: contradictions_and_exclusions must record at least one explicit "
            "adjusted null, opposite/companion arm, unmeasured denominator, downgrade, or confounding/ceiling note."
        )
    return ledger


def _default_fetch_json(url: str, timeout: int) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "CarbonALS-IOGuards/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def verify_pmcid_metadata(
    identifier: str,
    *,
    cache_path: str | Path | None = None,
    timeout: int = 15,
    _fetch_json: Callable[[str, int], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Verify a PMCID or PMID against NCBI E-utilities esummary (with optional JSON cache) so local folder
    or manifest labels can never silently misattribute a staged supplement to the wrong authors/paper.
    """
    raw_id = str(identifier).strip().upper()
    if raw_id.startswith("PMC"):
        db = "pmc"
        num_id = re.sub(r"^PMC", "", raw_id)
        norm_key = f"PMC{num_id}"
    else:
        db = "pubmed"
        num_id = re.sub(r"^PMID[:\s]*", "", raw_id)
        norm_key = f"PMID:{num_id}"
    if not num_id.isdigit():
        raise ValueError(f"INVALID_NCBI_IDENTIFIER: {identifier!r} (expected PMC<digits> or PMID:<digits>)")

    cache_fp = Path(cache_path) if cache_path is not None else None
    cache: dict[str, Any] = {}
    if cache_fp is not None and cache_fp.is_file():
        cache = json.loads(cache_fp.read_text(encoding="utf-8"))
        if norm_key in cache and isinstance(cache[norm_key], dict) and cache[norm_key].get("title"):
            return cache[norm_key]

    fetcher = _fetch_json or _default_fetch_json
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db={db}&id={num_id}&retmode=json"
    js = fetcher(url, timeout)
    rec = require_hit(js.get("result", {}).get(num_id), f"NCBI_ESUMMARY_{norm_key}")
    authors = [str(a.get("name", "")).strip() for a in rec.get("authors", []) if str(a.get("name", "")).strip()]
    require_hit(authors, f"NCBI_AUTHORS_{norm_key}")
    title = require_hit(str(rec.get("title", "")).strip(), f"NCBI_TITLE_{norm_key}")
    art_ids = {str(x.get("idtype", "")).lower(): str(x.get("value", "")).strip() for x in rec.get("articleids", []) if isinstance(x, dict)}
    out: dict[str, Any] = {
        "query_id": norm_key,
        "pmid": art_ids.get("pmid") or (num_id if db == "pubmed" else None),
        "pmcid": art_ids.get("pmc") or art_ids.get("pmcid") or (norm_key if db == "pmc" else None),
        "doi": art_ids.get("doi"),
        "first_author": authors[0],
        "senior_author": authors[-1],
        "n_authors": len(authors),
        "pubdate": str(rec.get("pubdate", "")).strip(),
        "journal": str(rec.get("fulljournalname") or rec.get("source") or "").strip(),
        "title": title,
    }
    if cache_fp is not None:
        cache[norm_key] = out
        cache_fp.parent.mkdir(parents=True, exist_ok=True)
        cache_fp.write_text(json.dumps(_sanitize_strict(cache), indent=2, allow_nan=False), encoding="utf-8")
    return out


def _default_fetch_bytes(url: str, timeout: int) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "CarbonALS-IOGuards/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_study_design_context(
    *,
    pmcid: str | None = None,
    geo_id: str | None = None,
    cache_path: str | Path | None = None,
    timeout: int = 15,
    _fetch_bytes: Callable[[str, int], bytes] | None = None,
) -> dict[str, Any]:
    """Fail-soft, cached pre-coding study-design fetch from NCBI PMC XML (Methods/Table captions) and GEO SOFT headers.
    Always stamps explicit `source_coverage` so paywalled/non-OA papers never silently pretend full text was inspected.
    """
    key = f"{str(pmcid or '').strip().upper()}|{str(geo_id or '').strip().upper()}"
    cache_fp = Path(cache_path) if cache_path is not None else None
    cache: dict[str, Any] = {}
    if cache_fp is not None and cache_fp.is_file():
        cache = json.loads(cache_fp.read_text(encoding="utf-8"))
        if key in cache and isinstance(cache[key], dict) and cache[key].get("source_coverage"):
            return cache[key]

    fetcher = _fetch_bytes or _default_fetch_bytes
    sources_ok: list[str] = []
    notes: list[str] = []
    pmc_info: dict[str, Any] = {}
    geo_info: dict[str, Any] = {}

    if pmcid:
        num = re.sub(r"^PMC", "", str(pmcid).strip().upper())
        if num.isdigit():
            try:
                raw = fetcher(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={num}&retmode=xml", timeout)
                root = ET.fromstring(raw)
                titles = ["".join(t.itertext()).strip() for t in root.findall(".//sec/title")]
                meth = [t for t in titles if re.search(r"method|cohort|subject|patient|donor|statist|sample", t, re.I)][:12]
                tbls = [" ".join("".join(tw.itertext()).split())[:220] for tw in root.findall(".//table-wrap/caption")][:8]
                abs_txt = " ".join(" ".join("".join(a.itertext()).split()) for a in root.findall(".//abstract"))[:600]
                if titles or tbls or abs_txt:
                    pmc_info = {"pmcid": f"PMC{num}", "methods_headings": meth, "table_captions": tbls, "abstract_excerpt": abs_txt}
                    sources_ok.append("PMC_XML_FULL_TEXT")
                else:
                    notes.append(f"PMC{num}: XML returned no full-text sections (likely abstract-only/embargoed)")
            except Exception as exc:  # noqa: BLE001
                notes.append(f"PMC{num}: fetch unavailable ({type(exc).__name__})")

    if geo_id:
        gid = str(geo_id).strip().upper()
        if re.match(r"^GSE\d+$", gid):
            prefix = f"{gid[:-3]}nnn" if len(gid) > 6 else "GSEnnn"
            url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{gid}/soft/{gid}_family.soft.gz"
            try:
                raw = fetcher(url, timeout)
                text = gzip.GzipFile(fileobj=io.BytesIO(raw)).read(250_000).decode("utf-8", errors="ignore")
                fields: dict[str, list[str]] = {}
                for ln in text.splitlines():
                    if ln.startswith(("^PLATFORM", "^SAMPLE")):
                        break
                    if ln.startswith("!Series_") and "=" in ln:
                        k, v = ln.split("=", 1)
                        fields.setdefault(k.strip(), []).append(v.strip())
                if fields:
                    geo_info = {
                        "geo_id": gid,
                        "title": " ".join(fields.get("!Series_title", [])),
                        "summary": " ".join(fields.get("!Series_summary", []))[:600],
                        "overall_design": " ".join(fields.get("!Series_overall_design", []))[:600],
                    }
                    sources_ok.append("GEO_SOFT_HEADER")
            except Exception as exc:  # noqa: BLE001
                notes.append(f"{gid}: GEO SOFT unavailable ({type(exc).__name__})")

    out = {
        "source_coverage": "+".join(sources_ok) if sources_ok else "UNAVAILABLE_MANUAL_VERIFICATION_REQUIRED",
        "pmc": pmc_info,
        "geo": geo_info,
        "fetch_notes": notes,
    }
    if cache_fp is not None:
        cache[key] = out
        cache_fp.parent.mkdir(parents=True, exist_ok=True)
        cache_fp.write_text(json.dumps(_sanitize_strict(cache), indent=2, allow_nan=False), encoding="utf-8")
    return out


def load_locked_citations(
    entries: dict[str, dict[str, Any]],
    *,
    lock_path: str | Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Build a verbatim `citations_verified` dict directly from `schemas/verified_citations_lock.json`.

    Prevents paraphrased titles or missing journals by failing loud if any requested PMID, DOI,
    or NCT is absent from the live-verified lock file.
    """
    lfp = Path(lock_path) if lock_path is not None else (Path(__file__).resolve().parents[2] / "schemas" / "verified_citations_lock.json")
    lock = json.loads(lfp.read_text(encoding="utf-8"))
    pmids_map: dict[str, Any] = lock.get("pmids") or {}
    ncts_map: dict[str, Any] = lock.get("ncts") or {}
    dois_ci: dict[str, tuple[str, Any]] = {k.lower(): (k, v) for k, v in (lock.get("dois") or {}).items()}

    out: dict[str, dict[str, Any]] = {}
    for key, spec in entries.items():
        if not isinstance(spec, dict):
            raise TypeError(f"Expected dict spec for citation key {key!r}")
        extras = {k: v for k, v in spec.items() if k not in ("pmid", "doi", "nct_id", "title", "journal") and v is not None}
        if spec.get("pmid"):
            pid = re.sub(r"^PMID[:\s]*", "", str(spec["pmid"]).strip(), flags=re.I)
            if pid not in pmids_map:
                raise KeyError(f"UNLOCKED_PMID_IN_LOAD_LOCKED_CITATIONS: PMID:{pid} (key={key!r})")
            rec = pmids_map[pid]
            row: dict[str, Any] = {
                "pmid": pid,
                "first_author": rec.get("first_author"),
                "pubdate": rec.get("pubdate"),
                "journal": rec["journal"],
                "title": rec["title"],
                **extras,
            }
            if spec.get("doi"):
                row["doi"] = str(spec["doi"]).strip()
            out[key] = row
        elif spec.get("doi"):
            d_raw = str(spec["doi"]).strip()
            hit = dois_ci.get(d_raw.lower())
            if hit is None:
                raise KeyError(f"UNLOCKED_DOI_IN_LOAD_LOCKED_CITATIONS: {d_raw} (key={key!r})")
            canon_doi, rec = hit
            out[key] = {
                "doi": canon_doi,
                "first_author": rec.get("first_author"),
                "year": rec.get("year"),
                "journal": rec.get("journal"),
                "title": rec["title"],
                **extras,
            }
        elif spec.get("nct_id"):
            nid = str(spec["nct_id"]).strip().upper()
            if nid not in ncts_map:
                raise KeyError(f"UNLOCKED_NCT_IN_LOAD_LOCKED_CITATIONS: {nid} (key={key!r})")
            rec = ncts_map[nid]
            out[key] = {
                "nct_id": nid,
                "sponsor": rec.get("sponsor"),
                "status": rec.get("status"),
                "title": rec["title"],
                "url": f"https://clinicaltrials.gov/study/{nid}",
                **extras,
            }
        else:
            raise ValueError(f"Citation spec {key!r} must include one of 'pmid', 'doi', or 'nct_id'")
    return out


def build_study_design_context(
    *,
    source_coverage: str,
    cohort_arm_reconciliation: Any,
    preanalytical_and_demographic_asymmetries: Any,
    published_benchmark_target: Any,
) -> dict[str, Any]:
    """Build a Wave 3+ (cp5_+) `study_design_context` dict with all 4 required non-empty fields."""
    ctx = {
        "source_coverage": require_hit(str(source_coverage).strip(), "study_design_context.source_coverage"),
        "cohort_arm_reconciliation": require_hit(cohort_arm_reconciliation, "study_design_context.cohort_arm_reconciliation"),
        "preanalytical_and_demographic_asymmetries": require_hit(preanalytical_and_demographic_asymmetries, "study_design_context.preanalytical_and_demographic_asymmetries"),
        "published_benchmark_target": require_hit(published_benchmark_target, "study_design_context.published_benchmark_target"),
    }
    return ctx


def verify_xml_substrings(xml_path: str | Path, patterns: dict[str, str]) -> dict[str, Any]:
    """Programmatically open a staged PMC JATS XML and verify literal patterns/regex hit counts.

    Prevents prose-only `*_primary_xml` summaries that never actually open or inspect staged XML files.
    """
    xp = Path(xml_path)
    if not xp.is_file():
        raise FileNotFoundError(f"MISSING_STAGED_XML: {xp}")
    raw_bytes = xp.read_bytes()
    if len(raw_bytes) == 0:
        raise ValueError(f"EMPTY_STAGED_XML: {xp}")
    sha16 = hashlib.sha256(raw_bytes).hexdigest()[:16]
    import html as _html
    txt = _html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw_bytes.decode("utf-8", errors="replace"))))
    hits: dict[str, dict[str, Any]] = {}
    for key, pat in patterns.items():
        ms = re.findall(pat, txt, flags=re.IGNORECASE)
        hits[str(key)] = {
            "n_hits": len(ms),
            "sample_match": str(ms[0])[:160] if ms else None,
        }
    return {
        "file": xp.name,
        "bytes": len(raw_bytes),
        "sha256_prefix16": sha16,
        "checks": hits,
    }


def build_calibration_gate(
    *,
    synthetic_self_test_passed: bool,
    synthetic_self_test_summary: dict[str, Any],
    published_benchmark_passed: bool,
    published_benchmark_summary: dict[str, Any],
) -> dict[str, Any]:
    """Build a Wave 3+ (cp5_+) dual `calibration_gate` block (synthetic self-test + published benchmark).

    Rejects `synthetic*` / `self_test*` keys inside `published_benchmark_summary` so synthetic checks
    cannot leak into published benchmark summaries.
    """
    pub_sum = require_hit(published_benchmark_summary, "calibration_gate.published_benchmark_summary")
    if isinstance(pub_sum, dict):
        leaked = [str(k) for k in pub_sum if "synthetic" in str(k).lower() or "self_test" in str(k).lower()]
        if leaked:
            raise ValueError(
                f"SYNTHETIC_KEY_IN_PUBLISHED_BENCHMARK: published_benchmark_summary must exclude synthetic/self_test keys: {leaked}"
            )
    return {
        "synthetic_self_test_passed": bool(synthetic_self_test_passed),
        "synthetic_self_test_summary": require_hit(synthetic_self_test_summary, "calibration_gate.synthetic_self_test_summary"),
        "published_benchmark_passed": bool(published_benchmark_passed),
        "published_benchmark_summary": pub_sum,
    }


def write_work_json(
    path: str | Path,
    payload: dict[str, Any],
    *,
    script: str | Path,
    controls_passed: bool,
    controls_summary: dict[str, Any] | None = None,
    contradictions_and_exclusions: dict[str, Any] | None = None,
    extra_meta: dict[str, Any] | None = None,
    indent: int = 2,
) -> Path:
    """Stamp compact `_meta` (requiring explicit controls_passed), enforce strict RFC-8259 & biosecurity, and write UTF-8."""
    out_fp = Path(path)
    meta: dict[str, Any] = {
        "script": Path(script).name,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "controls_passed": bool(controls_passed),
        "strict_rfc8259": True,
    }
    if controls_summary is not None:
        meta["controls_summary"] = controls_summary
    if extra_meta:
        meta.update(extra_meta)
    wrapped: dict[str, Any] = {"_meta": meta, **{k: v for k, v in payload.items() if k != "_meta"}}
    if contradictions_and_exclusions is not None:
        require_hit(contradictions_and_exclusions, f"contradictions_and_exclusions({out_fp.name})")
        if not isinstance(contradictions_and_exclusions, dict) or not any(bool(v) for v in contradictions_and_exclusions.values()):
            raise ValueError(f"EMPTY_ADVERSARIAL_LEDGER: {out_fp.name} contradictions_and_exclusions has no populated entries")
        wrapped["contradictions_and_exclusions"] = contradictions_and_exclusions
        meta["has_adversarial_ledger"] = True
    txt = json.dumps(_sanitize_strict(wrapped), indent=indent, allow_nan=False)
    if SEQ_GUARD_RE.search(txt):
        raise AssertionError(f"BIOSECURITY_GUARD_TRIGGERED: raw >=15-nt sequence detected before writing {out_fp.name}!")
    out_fp.parent.mkdir(parents=True, exist_ok=True)
    out_fp.write_text(txt, encoding="utf-8")
    return out_fp
