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
from typing import Any, Callable, Sequence, TypeVar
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


def _norm_title_tokens(title: Any) -> tuple[str, set[str]]:
    s = re.sub(r"[^a-z0-9]+", " ", str(title or "").lower()).strip()
    return s, {w for w in s.split() if len(w) >= 4}


def _titles_compatible(t1: Any, t2: Any) -> bool:
    n1, w1 = _norm_title_tokens(t1)
    n2, w2 = _norm_title_tokens(t2)
    if not n1 or not n2:
        return True
    if n1 == n2 or n1 in n2 or n2 in n1:
        return True
    if not w1 or not w2:
        return True
    return (len(w1 & w2) / min(len(w1), len(w2))) >= 0.6


def load_locked_citations(
    entries: dict[str, dict[str, Any]],
    *,
    lock_path: str | Path | None = None,
    strict_doi: bool = True,
) -> dict[str, dict[str, Any]]:
    """Build a verbatim `citations_verified` dict directly from `schemas/verified_citations_lock.json`.

    Prevents paraphrased titles, missing journals, or memory-typed wrong DOIs by failing loud if any
    requested PMID, DOI, or NCT is absent from the live-verified lock file, or if a caller-supplied DOI
    on a PMID entry conflicts with or is absent from the lock (unless explicitly live-API verified via
    `doi_live_verified=True`). When `doi` is omitted on a PMID entry, auto-backfills canonical DOI from
    the lock's `pmids` or uniquely title-matched `dois` entries.
    """
    lfp = Path(lock_path) if lock_path is not None else (Path(__file__).resolve().parents[2] / "schemas" / "verified_citations_lock.json")
    lock = json.loads(lfp.read_text(encoding="utf-8"))
    pmids_map: dict[str, Any] = lock.get("pmids") or {}
    ncts_map: dict[str, Any] = lock.get("ncts") or {}
    dois_ci: dict[str, tuple[str, Any]] = {k.lower(): (k, v) for k, v in (lock.get("dois") or {}).items()}
    dois_by_pmid: dict[str, str] = {}
    dois_by_norm_title: dict[str, list[str]] = {}
    for canon_d, drec in (lock.get("dois") or {}).items():
        if not isinstance(drec, dict):
            continue
        dp = re.sub(r"^PMID[:\s]*", "", str(drec.get("pmid") or "").strip(), flags=re.I)
        if dp and dp not in dois_by_pmid:
            dois_by_pmid[dp] = canon_d
        nt, _ = _norm_title_tokens(drec.get("title"))
        if len(nt) >= 25:
            dois_by_norm_title.setdefault(nt, []).append(canon_d)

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
            yr_val = rec.get("year")
            if yr_val is None:
                pd_head = str(rec.get("pubdate") or "")[:4]
                yr_val = int(pd_head) if pd_head.isdigit() else None
            row: dict[str, Any] = {
                "pmid": pid,
                "first_author": rec.get("first_author"),
                "year": yr_val,
                "pubdate": rec.get("pubdate"),
                "journal": rec["journal"],
                "title": rec["title"],
                **extras,
            }
            rec_doi = str(rec.get("doi") or "").strip()
            if spec.get("doi"):
                d_raw = str(spec["doi"]).strip()
                if rec_doi:
                    if d_raw.lower() != rec_doi.lower():
                        raise ValueError(
                            f"CALLER_DOI_MISMATCH_VS_LOCKED_PMID: PMID:{pid} caller doi={d_raw!r} "
                            f"!= locked doi={rec_doi!r} (key={key!r})"
                        )
                    row["doi"] = rec_doi
                else:
                    hit = dois_ci.get(d_raw.lower())
                    if hit is not None:
                        canon_doi, doi_rec = hit
                        if isinstance(doi_rec, dict):
                            doi_pid = re.sub(r"^PMID[:\s]*", "", str(doi_rec.get("pmid") or "").strip(), flags=re.I)
                            if doi_pid and doi_pid != pid:
                                raise ValueError(
                                    f"CALLER_DOI_CROSS_PAPER_MISMATCH: PMID:{pid} caller doi={d_raw!r} "
                                    f"is locked to PMID:{doi_pid} (key={key!r})"
                                )
                            if not _titles_compatible(rec.get("title"), doi_rec.get("title")):
                                raise ValueError(
                                    f"CALLER_DOI_CROSS_PAPER_MISMATCH: PMID:{pid} caller doi={d_raw!r} "
                                    f"maps to a different locked title (key={key!r})"
                                )
                        row["doi"] = canon_doi
                    elif strict_doi and spec.get("doi_live_verified") is not True:
                        raise KeyError(
                            f"UNLOCKED_CALLER_DOI_ON_PMID: PMID:{pid} caller doi={d_raw!r} is absent from "
                            f"verified_citations_lock.json (key={key!r}; resolve via resolve_live_citations "
                            f"or lock DOI first, or set doi_live_verified=True only from live-API verification)"
                        )
                    else:
                        row["doi"] = d_raw
            else:
                if rec_doi:
                    row["doi"] = rec_doi
                elif pid in dois_by_pmid:
                    row["doi"] = dois_by_pmid[pid]
                else:
                    rec_nt, _ = _norm_title_tokens(rec.get("title"))
                    if len(rec_nt) >= 25 and len(dois_by_norm_title.get(rec_nt, [])) == 1:
                        row["doi"] = dois_by_norm_title[rec_nt][0]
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


def verify_xml_substrings(
    xml_path: str | Path,
    patterns: dict[str, str],
    *,
    required_conjunctive_groups: dict[str, list[str]] | None = None,
    fail_on_conjunctive_miss: bool = True,
) -> dict[str, Any]:
    """Programmatically open a staged PMC JATS XML and verify literal patterns/regex hit counts.

    Prevents prose-only `*_primary_xml` summaries that never actually open or inspect staged XML files,
    classifies `xml_scope` as `FULLTEXT_PMC_XML` (has `<body>` and >= 15 KB) vs `ABSTRACT_STUB_XML`,
    and optionally enforces conjunctive (AND) claim-parity groups so swapped citations cannot pass on
    a single broad OR-synonym hit alone.
    """
    xp = Path(xml_path)
    if not xp.is_file():
        raise FileNotFoundError(f"MISSING_STAGED_XML: {xp}")
    raw_bytes = xp.read_bytes()
    n_bytes = len(raw_bytes)
    if n_bytes == 0:
        raise ValueError(f"EMPTY_STAGED_XML: {xp}")
    sha16 = hashlib.sha256(raw_bytes).hexdigest()[:16]
    raw_decoded = raw_bytes.decode("utf-8", errors="replace")
    has_body = bool(re.search(r"<body\b", raw_decoded, flags=re.IGNORECASE))
    xml_scope = "FULLTEXT_PMC_XML" if (has_body and n_bytes >= 15_000) else "ABSTRACT_STUB_XML"
    import html as _html
    txt = re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", raw_decoded))).strip()
    hits: dict[str, dict[str, Any]] = {}
    for key, pat in patterns.items():
        ms = re.findall(pat, txt, flags=re.IGNORECASE)
        hits[str(key)] = {
            "n_hits": len(ms),
            "sample_match": str(ms[0])[:160] if ms else None,
        }
    out: dict[str, Any] = {
        "file": xp.name,
        "bytes": n_bytes,
        "file_bytes": n_bytes,
        "has_body_tag": has_body,
        "xml_scope": xml_scope,
        "sha256_prefix16": sha16,
        "checks": hits,
    }
    if required_conjunctive_groups:
        grp_res: dict[str, dict[str, Any]] = {}
        failed_grps: list[str] = []
        for gname, req_keys in required_conjunctive_groups.items():
            missing = [rk for rk in req_keys if rk not in hits or hits[rk]["n_hits"] <= 0]
            passed_g = len(missing) == 0
            grp_res[str(gname)] = {"required_keys": list(req_keys), "missing_keys": missing, "passed": passed_g}
            if not passed_g:
                failed_grps.append(f"{gname}(missing={missing})")
        out["conjunctive_claim_parity"] = grp_res
        if fail_on_conjunctive_miss and failed_grps:
            raise ValueError(f"XML_CONJUNCTIVE_CLAIM_PARITY_FAILED[{xp.name}]: {', '.join(failed_grps)}")
    return out


_TOXCAST_NON_ADVERSE_GO_EVENTS = frozenset({
    "regulation of catalytic activity",
    "catalytic activity",
    "molecular function",
})

CRITICAL_ORGAN_GTEX_KEYS = (
    "brain_cortex_tpm",
    "brain_frontal_ba9_tpm",
    "brain_spinal_cord_c1_tpm",
    "pituitary_tpm",
    "whole_blood_tpm",
    "muscle_skeletal_tpm",
    "liver_tpm",
    "heart_left_ventricle_tpm",
    "kidney_cortex_tpm",
    "lung_tpm",
    "nerve_tibial_tpm",
)

# Canonical GTEx v10 `tissueSiteDetailId` strings for raw/list-of-dicts GTEx API caches
CRITICAL_ORGAN_GTEX_SITE_IDS = (
    "Heart_Left_Ventricle",
    "Heart_Atrial_Appendage",
    "Liver",
    "Kidney_Cortex",
    "Lung",
    "Brain_Cortex",
    "Brain_Frontal_Cortex_BA9",
    "Brain_Spinal_cord_cervical_c-1",
    "Artery_Aorta",
    "Muscle_Skeletal",
    "Whole_Blood",
    "Pituitary",
    "Nerve_Tibial",
)

_MGI_HET_ALLELE_RE = re.compile(r"/\s*(?:[A-Za-z0-9_-]+<\+>|\+)(?:\b|$)")
_MGI_EM_ALLELE_RE = re.compile(r"<em\d+[A-Za-z0-9_-]*>", re.I)

# Shared modality vocabularies so `score_gene_liability_5dim` and `evaluate_candidate_ballot_row` never drift
GOF_OR_RESTORATION_MODALITY_TOKENS = (
    "gof",
    "overexpression",
    "replacement",
    "restoration",
    "augmentation",
    "splice_rescue",
)
INHIBITION_MODALITY_TOKENS = (
    "inhib",
    "knockdown",
    "kd",
    "antag",
    "degrad",
    "silenc",
)

# Legacy CRISPR/Brunello/UniProt/MaxQuant gene-symbol aliases -> canonical HGNC symbols
LEGACY_HGNC_ALIAS_MAP: dict[str, str] = {
    "MB21D1": "CGAS",
    "TMEM173": "STING1",
    "AARS": "AARS1",
    "C21ORF2": "CFAP410",
    "FAM129A": "NIBAN1",
    "H2AFX": "H2AX",
    "HDGFRP2": "HDGFL2",
    "KIAA1826": "MSANTD4",
    "TARS": "TARS1",
    "SARS": "SARS1",
    "GARS": "GARS1",
    "MARS": "MARS1",
    "KARS": "KARS1",
    "QARS": "QARS1",
    "YARS": "YARS1",
    "WARS": "WARS1",
    "NARS": "NARS1",
    "DARS": "DARS1",
    "EPRS": "EPRS1",
    "HARS": "HARS1",
    "IARS": "IARS1",
    "LARS": "LARS1",
    "RARS": "RARS1",
    "VARS": "VARS1",
    "CARS": "CARS1",
}


def normalize_hgnc_symbol_with_alias(
    symbol: str,
    *,
    extra_aliases: dict[str, str] | None = None,
) -> tuple[str, str | None]:
    """Normalize a raw gene symbol against legacy CRISPR/proteomics aliases, returning `(canonical, source_alias_or_None)`."""
    raw_u = str(symbol or "").strip().upper()
    if not raw_u:
        return "", None
    alias_map = LEGACY_HGNC_ALIAS_MAP if not extra_aliases else {**LEGACY_HGNC_ALIAS_MAP, **{k.upper(): v.upper() for k, v in extra_aliases.items()}}
    canon = alias_map.get(raw_u)
    if canon and canon != raw_u:
        return canon, raw_u
    return raw_u, None


def normalize_gtex_tissue_map(raw_gt: Any) -> dict[str, float]:
    """Normalize heterogeneous GTEx v10 tissue-TPM cache shapes into a flat `{tissue_id: median_tpm}` map.

    Handles flat dicts, nested `critical_organs_tpm` / `median_tpm` / `tissues` / `data` containers, and
    direct or nested lists of dicts (`tissue`/`tissueSiteDetailId`/`tissue_id` x `median_tpm`/`median`/`tpm`/`value`).
    """
    def _sf(v: Any) -> float | None:
        if v is None or isinstance(v, bool):
            return None
        try:
            fv = float(v)
            return fv if math.isfinite(fv) else None
        except (TypeError, ValueError):
            return None

    out: dict[str, float] = {}
    if raw_gt is None:
        return out
    if isinstance(raw_gt, list):
        for item in raw_gt:
            if not isinstance(item, dict):
                continue
            tname = (
                item.get("tissue")
                or item.get("tissueSiteDetailId")
                or item.get("tissue_id")
                or item.get("tissue_name")
            )
            tval = (
                item.get("median_tpm")
                if item.get("median_tpm") is not None
                else item.get("median")
                if item.get("median") is not None
                else item.get("tpm")
                if item.get("tpm") is not None
                else item.get("value")
            )
            fv = _sf(tval)
            if tname and fv is not None:
                out[str(tname)] = fv
        return out
    if isinstance(raw_gt, dict):
        for nest_k in ("critical_organs_tpm", "median_tpm", "tissues", "data"):
            sub = raw_gt.get(nest_k)
            if isinstance(sub, (dict, list)) and sub:
                parsed = normalize_gtex_tissue_map(sub)
                if parsed:
                    return parsed
        for k, v in raw_gt.items():
            if isinstance(v, (dict, list)):
                continue
            fv = _sf(v)
            if fv is not None:
                out[str(k)] = fv
    return out


def audit_mgi_alleles_for_lof_rubric(
    mouse_phenotypes: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    """Audit OpenTargets/MGI `mousePhenotypes` alleles before LoF Dim-2 lethality scoring.

    Separates heterozygous-only lethal rows (e.g., dominant GoF knock-ins like
    `Nlrp3<tm3.1Hhf>/Nlrp3<+>`) from biallelic/null KO phenotypes so GoF knock-in lethality
    is flagged (`HET_ONLY_LETHAL_VERIFY_LOF_VS_GOF_KNOCKIN`) instead of silently inflating
    LoF inhibition liability, and flags homozygous `em*` CRISPR lethal alleles for null-vs-knockin check.
    """
    rows = [m for m in (mouse_phenotypes or []) if isinstance(m, dict)]
    filtered_lof_labels: list[str] = []
    het_only_lethal_rows: list[dict[str, Any]] = []
    homozygous_em_lethal_rows: list[dict[str, Any]] = []

    for row in rows:
        label = str(row.get("modelPhenotypeLabel") or "").strip()
        if not label:
            continue
        low = label.lower()
        is_lethal = "lethal" in low or "mortality" in low or "survival" in low
        models = [bm for bm in (row.get("biologicalModels") or []) if isinstance(bm, dict)]
        comps = [str(bm.get("allelicComposition") or "").strip() for bm in models if bm.get("allelicComposition")]

        if is_lethal and comps:
            if all(bool(_MGI_HET_ALLELE_RE.search(c)) for c in comps):
                het_only_lethal_rows.append(
                    {
                        "modelPhenotypeLabel": label,
                        "allelicCompositions": comps,
                        "model_ids": [str(bm.get("id") or "") for bm in models if bm.get("id")],
                        "flag": "HET_ONLY_LETHAL_VERIFY_LOF_VS_GOF_KNOCKIN",
                    }
                )
                continue
            if all(bool(_MGI_EM_ALLELE_RE.search(c)) for c in comps):
                homozygous_em_lethal_rows.append(
                    {
                        "modelPhenotypeLabel": label,
                        "allelicCompositions": comps,
                        "model_ids": [str(bm.get("id") or "") for bm in models if bm.get("id")],
                        "flag": "HOMOZYGOUS_EM_LETHAL_VERIFY_NULL_VS_GOF_KNOCKIN",
                    }
                )
        filtered_lof_labels.append(label)

    return {
        "n_input_rows": len(rows),
        "filtered_lof_labels": filtered_lof_labels,
        "het_only_lethal_rows": het_only_lethal_rows,
        "has_het_only_lethal_flag": bool(het_only_lethal_rows),
        "homozygous_em_lethal_rows": homozygous_em_lethal_rows,
        "has_homozygous_em_lethal_flag": bool(homozygous_em_lethal_rows),
    }


def extract_verified_pmid(rec: Any) -> str | None:
    """Extract a normalized numeric PubMed ID string from heterogeneous citation dicts (`pmid` or `pmid_live_verified`)."""
    if not isinstance(rec, dict):
        return None
    for key in ("pmid", "pmid_live_verified"):
        raw = rec.get(key)
        if raw is None or isinstance(raw, bool):
            continue
        s = str(raw).strip()
        if s.upper().startswith("PMID:"):
            s = s[5:].strip()
        if s.isdigit():
            return s
    return None


def classify_mouse_lethality_tier(
    n_mouse_phenotypes: int,
    key_mouse_phenotypes: list[str] | None = None,
) -> tuple[int | None, str]:
    """Negation-safe mammalian KO severity tiering (0-25 scale).

    Uses word-boundary matching (`\\bcomplete penetrance\\b` excluding `'incomplete'`) so
    `'preweaning lethality, incomplete penetrance'` never triggers complete-penetrance lethality (25).
    """
    if n_mouse_phenotypes <= 0:
        return None, "UNAVAILABLE"
    key_mps = [str(m).lower() for m in (key_mouse_phenotypes or [])]
    has_complete_lethal = any(
        (bool(re.search(r"\bcomplete penetrance\b", m)) and "incomplete" not in m)
        or (any(w in m for w in ("embryonic lethal", "perinatal lethal", "postnatal lethal")) and "incomplete" not in m)
        for m in key_mps
    )
    has_incomplete_lethal = any("incomplete" in m and "lethal" in m for m in key_mps)
    severe_kws = (
        "myopath", "neuro", "axon", "motor", "seizure", "ataxia",
        "aging", "proger", "mortality", "survival", "heart", "liver", "kidney", "retinal", "brain",
    )
    non_lethal_severe = [m for m in key_mps if "incomplete" not in m and any(w in m for w in severe_kws)]
    if has_complete_lethal:
        return 25, "COMPLETE_PENETRANCE_LETHAL"
    if non_lethal_severe:
        return 18, "SEVERE_ORGAN_OR_NEURO_KO"
    if has_incomplete_lethal:
        return 12, "INCOMPLETE_PENETRANCE_LETHAL"
    if key_mps:
        return 6, "MILD_KEY_PHENOTYPE"
    return 0, "NO_CRITICAL_KO_PHENOTYPE"


def filter_adverse_safety_liabilities(
    raw_liabilities: list[dict[str, Any]] | None,
) -> tuple[list[dict[str, Any]], int]:
    """Filter generic non-adverse ToxCast GO biological-process tags from OpenTargets safetyLiabilities."""
    raw = list(raw_liabilities or [])
    adverse = [
        s for s in raw
        if not (
            str(s.get("datasource", "")).strip().lower() == "toxcast"
            and str(s.get("event", "")).strip().lower() in _TOXCAST_NON_ADVERSE_GO_EVENTS
        )
    ]
    return adverse, len(raw) - len(adverse)


def score_gene_liability_5dim(
    sym: str,
    *,
    gnomad_rec: dict[str, Any] | None,
    gtex_rec: dict[str, Any] | list[dict[str, Any]] | None,
    ot_rec: dict[str, Any] | None,
    curated_human_on_target: tuple[int, str, str] | None = None,
    curated_mammalian_ko_override: tuple[int, str, str] | None = None,
    gof_hazard_assessment: dict[str, Any] | None = None,
    modality: str = "systemic_inhibition_or_degradation",
) -> dict[str, Any]:
    """Modality-safe 5-dimension gene-liability scorer (human-only Dim 4, negation-safe Dim 2, schema-agnostic GTEx/gnomAD, categorical rubric_mode)."""
    def _sfloat(v: Any) -> float | None:
        if v is None or isinstance(v, bool):
            return None
        try:
            fv = float(v)
            return fv if math.isfinite(fv) else None
        except (TypeError, ValueError):
            return None

    dims: dict[str, dict[str, Any]] = {}
    pts_earned = 0
    avail_wt = 0

    # Dim 1: Human genetic constraint (25) — unwrap nested gnomad_constraint/constraint and lowercase keys
    gn_inner: dict[str, Any] = {}
    if isinstance(gnomad_rec, dict):
        for nk in ("gnomad_constraint", "constraint"):
            sub_gn = gnomad_rec.get(nk)
            if isinstance(sub_gn, dict) and sub_gn:
                gn_inner = sub_gn
                break
        else:
            gn_inner = gnomad_rec
    pli = _sfloat(gn_inner["pLI"] if gn_inner.get("pLI") is not None else gn_inner.get("pli"))
    loeuf_raw = (
        gn_inner["LOEUF"]
        if gn_inner.get("LOEUF") is not None
        else gn_inner["oe_lof_upper"]
        if gn_inner.get("oe_lof_upper") is not None
        else gn_inner.get("loeuf")
    )
    loeuf = _sfloat(loeuf_raw)
    mis_z = gn_inner["mis_z"] if gn_inner.get("mis_z") is not None else gn_inner.get("misZ")
    if gn_inner and (loeuf is not None or pli is not None):
        if (pli is not None and pli >= 0.90) and (loeuf is not None and loeuf <= 0.35):
            p1 = 25
        elif (pli is not None and pli >= 0.90) or (loeuf is not None and loeuf <= 0.50):
            p1 = 15
        elif loeuf is not None and loeuf <= 0.70:
            p1 = 5
        else:
            p1 = 0
        dims["human_genetic_constraint"] = {
            "points": p1, "max_weight": 25, "tier": "T1",
            "evidence": f"gnomAD v4.1 pLI={pli}, LOEUF={loeuf}, mis_z={mis_z}",
        }
        pts_earned += p1
        avail_wt += 25
    else:
        dims["human_genetic_constraint"] = {"points": None, "max_weight": 25, "tier": "UNAVAILABLE", "evidence": "Not retrieved"}

    # Dim 2: Mammalian knockout phenotype (25)
    mgi_audit: dict[str, Any] | None = None
    if isinstance(ot_rec, dict) and isinstance(ot_rec.get("mouse_phenotypes"), list):
        mgi_audit = audit_mgi_alleles_for_lof_rubric(ot_rec["mouse_phenotypes"])
    if curated_mammalian_ko_override is not None:
        p2, tier2, ev2 = curated_mammalian_ko_override
        dims["mammalian_knockout_phenotype"] = {"points": p2, "max_weight": 25, "tier": tier2, "evidence": ev2}
        if mgi_audit is not None:
            dims["mammalian_knockout_phenotype"]["mgi_allele_audit"] = mgi_audit
        pts_earned += p2
        avail_wt += 25
    elif ot_rec is not None:
        raw_mp_labels = ot_rec.get("key_mouse_phenotypes")
        if raw_mp_labels is None and mgi_audit is not None:
            raw_mp_labels = mgi_audit["filtered_lof_labels"]
        n_mp = int(ot_rec.get("n_mouse_phenotypes") or (mgi_audit["n_input_rows"] if mgi_audit is not None else 0))
        p2_val, ko_cls = classify_mouse_lethality_tier(n_mp, raw_mp_labels)
        if p2_val is not None:
            d2: dict[str, Any] = {
                "points": p2_val, "max_weight": 25, "tier": "T2", "severity_class": ko_cls,
                "evidence": f"OpenTargets/MGI n_phenotypes={n_mp}; key={(raw_mp_labels or [])[:4]}",
            }
            if mgi_audit is not None:
                d2["mgi_allele_audit"] = mgi_audit
            dims["mammalian_knockout_phenotype"] = d2
            pts_earned += p2_val
            avail_wt += 25
        else:
            dims["mammalian_knockout_phenotype"] = {"points": None, "max_weight": 25, "tier": "UNAVAILABLE", "evidence": "No MGI knockout records"}
    else:
        dims["mammalian_knockout_phenotype"] = {"points": None, "max_weight": 25, "tier": "UNAVAILABLE", "evidence": "No OpenTargets record"}

    # Dim 3: Critical-organ GTEx v10 expression (20) — handles critical_organs_tpm, flat keys, and list-of-dicts caches
    crit_map: dict[str, float] = {}
    explicit_empty_crit = (
        isinstance(gtex_rec, dict)
        and "critical_organs_tpm" in gtex_rec
        and isinstance(gtex_rec["critical_organs_tpm"], dict)
        and len(gtex_rec["critical_organs_tpm"]) == 0
    )
    if isinstance(gtex_rec, dict) and isinstance(gtex_rec.get("critical_organs_tpm"), dict) and gtex_rec["critical_organs_tpm"]:
        for k, v in gtex_rec["critical_organs_tpm"].items():
            fv = _sfloat(v)
            if fv is not None:
                crit_map[str(k)] = fv
    elif gtex_rec is not None and not explicit_empty_crit:
        norm_gt = normalize_gtex_tissue_map(gtex_rec)
        for k in CRITICAL_ORGAN_GTEX_KEYS:
            if k in norm_gt:
                crit_map[k] = norm_gt[k]
        if not crit_map and norm_gt:
            low_idx = {k.lower(): (k, v) for k, v in norm_gt.items()}
            for site_id in CRITICAL_ORGAN_GTEX_SITE_IDS:
                hit = low_idx.get(site_id.lower())
                if hit is not None:
                    crit_map[hit[0]] = hit[1]
    if crit_map:
        vals = list(crit_map.values())
        high_n = sum(1 for v in vals if v >= 30.0)
        mod_n = sum(1 for v in vals if v >= 10.0)
        p3 = 20 if high_n >= 4 else (12 if (high_n >= 1 or mod_n >= 4) else (6 if mod_n >= 1 else 0))
        dims["critical_organ_expression"] = {
            "points": p3, "max_weight": 20, "tier": "T3", "n_critical_organs_checked": len(crit_map),
            "evidence": f"GTEx v10 ({len(crit_map)} critical organs): ge30_tpm={high_n}, ge10_tpm={mod_n}, max_crit_tpm={round(max(vals), 2)}",
        }
        pts_earned += p3
        avail_wt += 20
    else:
        dims["critical_organ_expression"] = {"points": None, "max_weight": 20, "tier": "UNAVAILABLE", "evidence": "No critical-organ GTEx TPM values"}

    # Dim 4: Human-only clinical/Mendelian on-target effects (20)
    adverse_sl, n_filtered_go = filter_adverse_safety_liabilities((ot_rec or {}).get("safety_liabilities"))
    if curated_human_on_target is not None:
        p4, tier4, ev4 = curated_human_on_target
        dims["observed_on_target_effects"] = {
            "points": p4, "max_weight": 20, "tier": tier4,
            "n_filtered_non_adverse_toxcast_go_tags": n_filtered_go,
            "evidence": ev4,
        }
        pts_earned += p4
        avail_wt += 20
    elif adverse_sl:
        evts = [f"{s.get('datasource')}:{s.get('event')}" for s in adverse_sl[:4]]
        dims["observed_on_target_effects"] = {
            "points": 10, "max_weight": 20, "tier": "T2",
            "n_filtered_non_adverse_toxcast_go_tags": n_filtered_go,
            "evidence": f"OpenTargets filtered safetyLiabilities n={len(adverse_sl)} ({evts}); excluded {n_filtered_go} generic ToxCast GO tags",
        }
        pts_earned += 10
        avail_wt += 20
    else:
        dims["observed_on_target_effects"] = {
            "points": None, "max_weight": 20, "tier": "UNAVAILABLE",
            "n_filtered_non_adverse_toxcast_go_tags": n_filtered_go,
            "evidence": f"No human clinical/Mendelian on-target inhibition events (excluded {n_filtered_go} generic ToxCast GO tags; mouse KO scored strictly in Dim 2)",
        }

    # Dim 5: DepMap cellular essentiality (10)
    dm = _sfloat((ot_rec or {}).get("depmap_median_gene_effect"))
    if dm is not None:
        p5 = 10 if dm <= -0.80 else (5 if dm <= -0.35 else 0)
        dims["cellular_essentiality_depmap"] = {
            "points": p5, "max_weight": 10, "tier": "T3",
            "evidence": f"DepMap median geneEffect={dm} across n={(ot_rec or {}).get('depmap_n_screens')} cancer lines",
        }
        pts_earned += p5
        avail_wt += 10
    else:
        dims["cellular_essentiality_depmap"] = {"points": None, "max_weight": 10, "tier": "UNAVAILABLE", "evidence": "No DepMap score"}

    coverage_pct = float(avail_wt)
    if coverage_pct >= 60.0:
        lof_score: float | None = round(100.0 * float(pts_earned) / float(avail_wt), 1)
        lof_band = "VERY_HIGH" if lof_score >= 75.0 else "HIGH" if lof_score >= 50.0 else "MODERATE" if lof_score >= 25.0 else "LOW"
    else:
        lof_score = None
        lof_band = "INSUFFICIENT_EVIDENCE"

    mod_low = str(modality or "").strip().lower()
    is_inhib_mod = any(tok in mod_low for tok in INHIBITION_MODALITY_TOKENS)
    is_gof_or_rep = any(tok in mod_low for tok in GOF_OR_RESTORATION_MODALITY_TOKENS) and not is_inhib_mod
    res: dict[str, Any] = {
        "gene": sym,
        "ensembl_id": (ot_rec or {}).get("ensembl_id") or (gtex_rec.get("ensembl_id") if isinstance(gtex_rec, dict) else None),
        "modality_assumed": modality,
        "rubric_mode": "GOF_OR_REPLACEMENT_ASSESSMENT" if is_gof_or_rep else "LOF_INHIBITION_RUBRIC",
        "liability_score_0_100": None if is_gof_or_rep else lof_score,
        "liability_band": "MODALITY_GOF_OR_REPLACEMENT_SEE_GOF_ASSESSMENT" if is_gof_or_rep else lof_band,
        "lof_inhibition_reference_score_0_100": lof_score,
        "lof_inhibition_reference_band": lof_band,
        "evidence_coverage_pct": coverage_pct,
        "points_earned": pts_earned,
        "available_weight": avail_wt,
        "dimensions": dims,
        "disclaimer": "This is a research risk assessment, not a clinical safety determination.",
    }
    if is_gof_or_rep:
        res["gof_or_stoichiometry_hazard_assessment"] = gof_hazard_assessment or {
            "note": "LoF-inhibition rubric does not score exogenous overexpression/replacement hazards; evaluate stoichiometry and ectopic-tissue containment directly."
        }
    return res


def nyholt_meff_ddof1(corr: Any) -> float:
    """Exact Nyholt (2004, Eq. 2) effective number of independent tests using sample variance (ddof=1).

    Mathematical boundary invariants:
      - Perfectly correlated matrix (all ones, rho=1) -> M_eff == 1.0
      - Identity matrix I_k (rho=0) -> M_eff == float(k)
    """
    import numpy as np

    mat = np.asarray(corr, dtype=np.float64)
    if mat.ndim != 2 or mat.shape[0] != mat.shape[1] or mat.shape[0] == 0:
        raise ValueError(f"INVALID_CORR_MATRIX_FOR_NYHOLT: shape={mat.shape}")
    k = int(mat.shape[0])
    if k == 1:
        return 1.0
    eigvals = np.maximum(np.linalg.eigvalsh(0.5 * (mat + mat.T)), 0.0)
    var_eig = float(np.var(eigvals, ddof=1))
    return float(1.0 + (k - 1.0) * (1.0 - var_eig / float(k)))


def cojo_condition_summary_stats(
    bx: Any,
    by: Any,
    sy: Any,
    R_sub: Any,
    R_ic: Any,
    R_cc: Any,
    z_vec: Any,
    *,
    reg_eps: float = 0.01,
) -> dict[str, Any]:
    """Fixed-sigma_y^2 mtCOJO/COJO conditional rescaling + correlated Burgess LD-IVW (FE & MRE) with monotonic SE inflation.

    Applies to the polygenic GWAS regime (where conditioning variants explain R_C^2 << 0.01 so residual
    phenotype variance sigma_y^2 is effectively unchanged; note that for strong cis-eQTL/cis-pQTL
    loci with large R_C^2, exact residual-variance reduction can legitimately shrink SE_{y|C,i} for
    orthogonal secondary variants).

    Rescales each instrument i with squared multiple correlation h_i^2 = R_{i,C} R_{CC}^{-1} R_{C,i}:
      - beta_{y|C,i} = (b_{y,i} - (R_{i,C} R_{CC}^{-1} z_C)_i * s_{y,i}) / (1 - h_i^2)
      - SE_{y|C,i}   = s_{y,i} / sqrt(1 - h_i^2)   [strictly inflates SE when h_i^2 > 0]
      - P_{ij|C}     = (R_{sub,ij} - (R_{i,C} R_{CC}^{-1} R_{C,j})) / sqrt((1 - h_i^2)(1 - h_j^2)) [unit diagonal]
    """
    import numpy as np
    from scipy import stats

    bx_a = np.asarray(bx, dtype=np.float64)
    by_a = np.asarray(by, dtype=np.float64)
    sy_a = np.asarray(sy, dtype=np.float64)
    R_s = np.asarray(R_sub, dtype=np.float64)
    R_i = np.asarray(R_ic, dtype=np.float64)
    R_c = np.asarray(R_cc, dtype=np.float64)
    z_a = np.asarray(z_vec, dtype=np.float64)

    def _burgess(b_x: Any, b_y: Any, s_y: Any, R_m: Any) -> dict[str, Any]:
        k = int(len(b_x))
        R_reg = (1.0 - reg_eps) * R_m + reg_eps * np.eye(k)
        Omega = np.outer(s_y, s_y) * R_reg
        Omega_inv = np.linalg.inv(Omega)
        denom = float(b_x @ Omega_inv @ b_x)
        beta = float((b_x @ Omega_inv @ b_y) / denom)
        resid = b_y - beta * b_x
        q_stat = float(resid @ Omega_inv @ resid)
        df = max(k - 1, 1)
        p_q = float(stats.chi2.sf(q_stat, df)) if k > 1 else None
        phi_mre = max(1.0, q_stat / df) if k > 1 else 1.0
        se_fe = float(math.sqrt(1.0 / denom))
        se_mre = float(math.sqrt(phi_mre / denom))
        return {
            "n_snps": k,
            "beta": round(beta, 5),
            "se_fe": round(se_fe, 5),
            "p_fe": float(2.0 * stats.norm.sf(abs(beta / se_fe))),
            "cochran_q": round(q_stat, 3),
            "cochran_df": df,
            "cochran_q_p": p_q,
            "phi_mre": round(phi_mre, 3),
            "se_mre": round(se_mre, 5),
            "p_mre": float(2.0 * stats.norm.sf(abs(beta / se_mre))),
        }

    uncond = _burgess(bx_a, by_a, sy_a, R_s)
    R_cc_inv_R_ci = np.linalg.solve(R_c, R_i.T)
    R_resid = R_s - R_i @ R_cc_inv_R_ci
    h2 = np.clip(np.diag(R_i @ R_cc_inv_R_ci), 0.0, 0.999)
    one_minus_h2 = 1.0 - h2
    sqrt_omh2 = np.sqrt(one_minus_h2)
    by_cond = (by_a - (R_i @ np.linalg.solve(R_c, z_a)) * sy_a) / one_minus_h2
    sy_cond = sy_a / sqrt_omh2
    P_cond = R_resid / np.outer(sqrt_omh2, sqrt_omh2)
    np.fill_diagonal(P_cond, 1.0)
    cond = _burgess(bx_a, by_cond, sy_cond, P_cond)
    if cond["se_fe"] < uncond["se_fe"] - 1e-5:
        raise AssertionError(
            f"COJO_VARIANCE_SHRINKAGE_VIOLATION: cond se_fe={cond['se_fe']} < uncond se_fe={uncond['se_fe']}"
        )
    cond["max_anchor_r2_h2"] = round(float(np.max(h2)), 4)
    cond["min_se_inflation_factor"] = round(float(np.min(1.0 / sqrt_omh2)), 4)
    cond["max_se_inflation_factor"] = round(float(np.max(1.0 / sqrt_omh2)), 4)
    cond["unconditioned_se_fe"] = uncond["se_fe"]
    return cond


def rank_top_percentile(rank_1based: int, n_total: int) -> float:
    """Return top-percentage position (1-based rank / n_total * 100): rank 1 of 100 -> top 1.0% (never inverted 99.0%)."""
    if n_total <= 0 or rank_1based < 1 or rank_1based > n_total:
        raise ValueError(f"INVALID_RANK_PERCENTILE_ARGS: rank_1based={rank_1based}, n_total={n_total}")
    return round(100.0 * float(rank_1based) / float(n_total), 2)


def compute_mde_80(
    se: float | None,
    z_sum: float = 2.801585,
    *,
    df: float | int | None = None,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float | None:
    """Return two-sided Minimum Detectable Effect at given alpha and power (default alpha=0.05, power=0.80).

    - When ``df is None`` (default, stdlib-only): uses the asymptotic normal multiplier ``z_sum * SE``
      (``z_0.975 + z_0.80 = 2.801585``).
    - When ``df`` is provided (finite degrees of freedom, e.g. small-N OLS/t contrasts): solves the
      exact two-sided non-central t power equation ``P(|T_{df, nc}| >= t_{1-alpha/2, df}) == power``
      via ``scipy.optimize.brentq`` so small-N MDE80 is never understated by the asymptotic normal floor.
    """
    if se is None:
        return None
    if isinstance(se, bool):
        raise ValueError(f"INVALID_SE_FOR_MDE80: se={se!r} (bool not allowed)")
    fse = float(se)
    if not math.isfinite(fse) or fse < 0.0:
        raise ValueError(f"INVALID_SE_FOR_MDE80: se={se}")
    if df is None:
        val = z_sum * fse
        if val == 0.0:
            return 0.0
        return round(val, 4) if val >= 0.01 else float(f"{val:.6g}")
    if isinstance(df, bool):
        raise ValueError(f"INVALID_DF_FOR_MDE80: df={df!r} (bool not allowed)")
    fdf = float(df)
    falpha = float(alpha)
    fpower = float(power)
    if not math.isfinite(fdf) or fdf <= 0.0:
        raise ValueError(f"INVALID_DF_FOR_MDE80: df={df}")
    if not (0.0 < falpha < 1.0) or not (0.0 < fpower < 1.0):
        raise ValueError(f"INVALID_ALPHA_OR_POWER_FOR_MDE80: alpha={alpha}, power={power}")
    if fse == 0.0 or fpower <= falpha:
        return 0.0

    from scipy import integrate, optimize, special, stats

    if fdf >= 1.0e5:
        z_crit = float(stats.norm.ppf(1.0 - falpha / 2.0))

        def _pow_norm(nc: float) -> float:
            return float(stats.norm.sf(z_crit - nc) + stats.norm.cdf(-z_crit - nc)) - fpower

        hi = max(z_crit + float(stats.norm.ppf(fpower)) + 2.0, 4.0)
        while _pow_norm(hi) < 0.0:
            hi *= 2.0
        nc_star = float(optimize.brentq(_pow_norm, 0.0, hi, xtol=1e-10, rtol=1e-10))
        val = nc_star * fse
        return round(val, 4) if val >= 0.01 else float(f"{val:.6g}")

    t_crit = float(stats.t.ppf(1.0 - falpha / 2.0, fdf))

    def _pow_nct_quad(nc: float) -> float:
        def _integrand(u: float) -> float:
            s = math.sqrt(float(stats.chi2.ppf(u, fdf)) / fdf)
            return float(special.ndtr(nc - t_crit * s) + special.ndtr(-nc - t_crit * s))

        val_q, _ = integrate.quad(_integrand, 1e-12, 1.0 - 1e-12, epsabs=1e-10, epsrel=1e-9, limit=100)
        return float(val_q) - fpower

    def _pow_nct(nc: float) -> float:
        p_hi = float(stats.nct.sf(t_crit, fdf, nc))
        p_lo = float(stats.nct.cdf(-t_crit, fdf, nc))
        if math.isfinite(p_hi) and math.isfinite(p_lo):
            return (p_hi + p_lo) - fpower
        return _pow_nct_quad(nc)

    hi = max(t_crit + max(float(stats.t.ppf(fpower, fdf)), 0.0) + 2.0, 4.0)
    while _pow_nct(hi) < 0.0:
        hi *= 2.0
    nc_star = float(optimize.brentq(_pow_nct, 0.0, hi, xtol=1e-9, rtol=1e-9))
    val = nc_star * fse
    return round(val, 4) if val >= 0.01 else float(f"{val:.6g}")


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


def classify_numeric_concordance(
    anchor_val: float | None,
    observed_val: float | None,
    *,
    exact_tol_pct: float = 5.0,
    minor_tol_pct: float = 15.0,
) -> dict[str, Any]:
    """Quantitatively classify cross-release numeric concordance without over-claiming 'EXACT' on >5% drift.

    Returns a structured dict with `anchor_value`, `observed_value`, `abs_diff`, `rel_diff_pct`,
    and `concordance_class` in:
      - `MISSING_ANCHOR_OR_OBSERVATION`
      - `EXACT_OR_WITHIN_5PCT` (when |rel_diff_pct| <= exact_tol_pct)
      - `MINOR_RELEASE_DRIFT` (when exact_tol_pct < |rel_diff_pct| <= minor_tol_pct)
      - `MATERIAL_RELEASE_SHIFT` (when |rel_diff_pct| > minor_tol_pct)
    """
    if anchor_val is None or observed_val is None:
        return {
            "anchor_value": anchor_val,
            "observed_value": observed_val,
            "abs_diff": None,
            "rel_diff_pct": None,
            "concordance_class": "MISSING_ANCHOR_OR_OBSERVATION",
        }
    anc = float(anchor_val)
    obs = float(observed_val)
    abs_diff = round(obs - anc, 6)
    if anc == 0.0:
        rel_pct = 0.0 if obs == 0.0 else None
        cls = "EXACT_OR_WITHIN_5PCT" if obs == 0.0 else "MATERIAL_RELEASE_SHIFT"
    else:
        rel_pct = round(100.0 * (obs - anc) / abs(anc), 2)
        if abs(rel_pct) <= float(exact_tol_pct):
            cls = "EXACT_OR_WITHIN_5PCT"
        elif abs(rel_pct) <= float(minor_tol_pct):
            cls = "MINOR_RELEASE_DRIFT"
        else:
            cls = "MATERIAL_RELEASE_SHIFT"
    return {
        "anchor_value": round(anc, 6),
        "observed_value": round(obs, 6),
        "abs_diff": abs_diff,
        "rel_diff_pct": rel_pct,
        "concordance_class": cls,
    }


def evaluate_candidate_ballot_row(
    *,
    candidate: str,
    modality: str,
    gwas_p: float | None = None,
    urv_p: float | None = None,
    urv_same_direction: bool = False,
    replication_same_sign: bool,
    ld_or_mhc_resolved: bool,
    plof_polarity_concordant: bool,
    cns_beta: float | None = None,
    cns_p: float | None = None,
    splice_or_stoichiometry_consistent: bool | None = None,
    functional_or_allosteric_activation_verified: bool = False,
    safety_and_oe_controls_clear: bool,
    primary_source_verified_open: bool,
    open_flip_side_hurdles: list[str] | None = None,
    gwas_alpha: float = 5e-8,
    urv_alpha: float = 0.005,
    cns_alpha: float = 0.05,
) -> dict[str, Any]:
    """Symmetric, polarity-signed, modality-aware Option 2 expansion-ballot gate with zero gene-name hardcoding.

    Enforces:
      - Symmetric primary genetic threshold (`gwas_p <= 5e-8` OR concordant rare-variant burden `urv_p <= 0.005`).
      - Modality-signed CNS pathology matching:
          * inhibition/knockdown/antagonist -> requires upregulated ALS CNS expression (`cns_beta > 0`, `cns_p < 0.05`)
            OR explicit `functional_or_allosteric_activation_verified=True` (for post-translationally/allosterically
            activated enzymes such as SARM1 or toxic-GoF knockdown targets whose bulk CNS mRNA is flat or
            neuronal-loss-depressed). Opposite-sign downregulation (`cns_beta < 0`) with
            `functional_or_allosteric_activation_verified=False` FAILS the inhibition pathology gate.
          * restoration/replacement/gof/augmentation -> requires downregulated ALS CNS expression
            (`cns_beta < 0`, `cns_p < 0.05`) OR explicit `splice_or_stoichiometry_consistent=True`.
          * splice_rescue -> requires `splice_or_stoichiometry_consistent=True`.
      - Mandatory `open_flip_side_hurdles` (>=1) on any surviving `GOF_OR_REPLACEMENT_ASSESSMENT` candidate.
    """
    sym = str(candidate or "").strip()
    if not sym:
        raise ValueError("INVALID_BALLOT_CANDIDATE: candidate symbol must be non-empty")
    mod_low = str(modality or "").strip().lower()
    is_gof_or_rep = any(tok in mod_low for tok in GOF_OR_RESTORATION_MODALITY_TOKENS)
    is_splice = "splice" in mod_low
    is_inhib = any(tok in mod_low for tok in INHIBITION_MODALITY_TOKENS)
    if is_splice:
        rubric_mode = "SPLICE_BLOCK_OR_MODULATION_RUBRIC"
    elif is_gof_or_rep and not is_inhib:
        rubric_mode = "GOF_OR_REPLACEMENT_ASSESSMENT"
    else:
        rubric_mode = "LOF_INHIBITION_RUBRIC"

    gwas_pass = gwas_p is not None and math.isfinite(float(gwas_p)) and float(gwas_p) <= float(gwas_alpha)
    urv_pass = (
        bool(urv_same_direction)
        and urv_p is not None
        and math.isfinite(float(urv_p))
        and float(urv_p) <= float(urv_alpha)
    )
    genetics_pass = bool(gwas_pass or urv_pass)

    cns_sig = (
        cns_beta is not None
        and cns_p is not None
        and math.isfinite(float(cns_beta))
        and math.isfinite(float(cns_p))
        and float(cns_p) < float(cns_alpha)
    )
    if is_splice:
        cns_pathology_consistent = bool(splice_or_stoichiometry_consistent)
    elif is_gof_or_rep and not is_inhib:
        cns_pathology_consistent = bool((cns_sig and float(cns_beta) < 0.0) or splice_or_stoichiometry_consistent is True)
    else:
        # Inhibition / knockdown / antagonist requires upregulated CNS disease signal OR explicitly
        # verified post-translational/allosteric activation or toxic-GoF knockdown mechanism.
        cns_pathology_consistent = bool(
            (cns_sig and float(cns_beta) > 0.0) or functional_or_allosteric_activation_verified is True
        )

    gates: dict[str, bool] = {
        "genetics_or_pathology_primary_verified": genetics_pass,
        "independent_replication_same_sign": bool(replication_same_sign),
        "ld_and_mhc_confounding_resolved": bool(ld_or_mhc_resolved),
        "plof_polarity_concordant": bool(plof_polarity_concordant),
        "human_cns_pathology_consistent": cns_pathology_consistent,
        "safety_and_overexpression_controls_clear": bool(safety_and_oe_controls_clear),
        "primary_source_verified_open": bool(primary_source_verified_open),
    }
    hurdles = [str(h).strip() for h in (open_flip_side_hurdles or []) if str(h).strip()]
    failed_gates = [gk for gk, gv in gates.items() if not gv]
    if not failed_gates and rubric_mode == "GOF_OR_REPLACEMENT_ASSESSMENT" and not hurdles:
        failed_gates.append("gof_or_replacement_missing_open_flip_side_hurdles")

    return {
        "candidate": sym,
        "modality": modality,
        "rubric_mode": rubric_mode,
        "gates": gates,
        "failed_gates": failed_gates,
        "eligible": len(failed_gates) == 0,
        "open_flip_side_hurdles": hurdles,
    }


def write_safe_cache_json(
    path: str | Path,
    payload: Any,
    *,
    indent: int = 2,
) -> Path:
    """Write a cache JSON with strict RFC-8259 sanitization and pre-flush SEQ_GUARD_RE biosecurity enforcement.

    Prevents published >=15-nt CRISPR sgRNA / primer sequences from ever entering `work/*/cache/*.json`.
    """
    out_fp = Path(path)
    txt = json.dumps(_sanitize_strict(payload), indent=indent, allow_nan=False)
    if SEQ_GUARD_RE.search(txt):
        raise AssertionError(
            f"BIOSECURITY_GUARD_CACHE_TRIGGERED: raw >=15-nt nucleotide sequence detected before writing cache {out_fp.name}!"
        )
    out_fp.parent.mkdir(parents=True, exist_ok=True)
    out_fp.write_text(txt + "\n", encoding="utf-8", newline="\n")
    return out_fp


def intersect_paper_cohort_and_accession_overlaps(
    records: dict[str, str],
    *,
    extra_cohort_terms: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Programmatically intersect trial IDs, repository accessions, and named clinical cohorts across multiple papers.

    Prevents silent double-counting of sibling papers analyzing overlapping clinical cohorts
    (e.g., shared Nagoya/Bologna/BioFINDER NCT03174938 cohorts) and surfaces embedded Zenodo
    archives for downstream dataset triage.
    """
    trial_re = re.compile(
        r"\b(?:NCT\d{8}|ISRCTN\d{8}|ACTRN\d{14}|EUCT[:\s-]?\d{4}-\d{6}-\d{2}-\d{2})\b",
        re.IGNORECASE,
    )
    repo_re = re.compile(
        r"\b(?:GSE\d{5,}|PXD\d{6}|PRJNA\d+|PRJEB\d+|E-MTAB-\d+|10\.5281/zenodo\.\d+)\b",
        re.IGNORECASE,
    )
    zenodo_re = re.compile(r"\b10\.5281/zenodo\.\d+\b", re.IGNORECASE)

    trial_map: dict[str, list[str]] = {}
    repo_map: dict[str, list[str]] = {}
    cohort_map: dict[str, list[str]] = {}
    all_zenodo: set[str] = set()
    per_paper: dict[str, dict[str, list[str]]] = {}

    for paper_id, raw_text in sorted(records.items()):
        txt = str(raw_text or "")
        t_hits = sorted({m.upper() for m in trial_re.findall(txt)})
        r_hits = sorted({m if m.lower().startswith("10.5281/") else m.upper() for m in repo_re.findall(txt)})
        z_hits = sorted({m.lower() for m in zenodo_re.findall(txt)})
        all_zenodo.update(z_hits)
        for tid in t_hits:
            trial_map.setdefault(tid, []).append(paper_id)
        for rid in r_hits:
            repo_map.setdefault(rid, []).append(paper_id)
        c_hits: list[str] = []
        for term in extra_cohort_terms:
            t_clean = str(term or "").strip()
            if t_clean and re.search(r"\b" + re.escape(t_clean) + r"\b", txt, re.IGNORECASE):
                c_hits.append(t_clean)
                cohort_map.setdefault(t_clean, []).append(paper_id)
        per_paper[paper_id] = {
            "trial_ids": t_hits,
            "repo_accessions": r_hits,
            "zenodo_dois": z_hits,
            "named_cohorts": sorted(set(c_hits)),
        }

    shared_trials = {k: sorted(set(v)) for k, v in trial_map.items() if len(set(v)) >= 2}
    shared_repos = {k: sorted(set(v)) for k, v in repo_map.items() if len(set(v)) >= 2}
    shared_cohorts = {k: sorted(set(v)) for k, v in cohort_map.items() if len(set(v)) >= 2}
    return {
        "n_papers_scanned": len(records),
        "shared_trial_ids": shared_trials,
        "shared_repo_accessions": shared_repos,
        "shared_named_cohorts": shared_cohorts,
        "discovered_zenodo_dois": sorted(all_zenodo),
        "has_shared_clinical_overlap": bool(shared_trials or shared_cohorts),
        "per_paper_ids": per_paper,
    }


def exact_two_sided_perm_p(
    xs: list[float] | tuple[float, ...],
    ys: list[float] | tuple[float, ...],
) -> tuple[float | None, float | None]:
    """Exact symmetric doubled-one-sided difference-in-means permutation p-value & exact minimum floor.

    Uses `p = min(1.0, 2 * min(p_ge, p_le))` rather than naive `|diff| >= |obs|` so unbalanced arms
    (e.g., 2v3 where `p_min = 2 / C(5,2) = 0.20`) never produce invalid `p = 0.10 < p_min` inversions.
    """
    import itertools as _it

    x_list = [float(v) for v in xs]
    y_list = [float(v) for v in ys]
    na, nb = len(x_list), len(y_list)
    if na < 2 or nb < 2:
        return None, None
    n_comb = math.comb(na + nb, na)
    p_min_raw = min(1.0, 2.0 / float(n_comb))
    vals = x_list + y_list
    obs = (sum(x_list) / na) - (sum(y_list) / nb)
    n_tot = na + nb
    total_sum = sum(vals)
    ge, le = 0, 0
    for comb in _it.combinations(range(n_tot), na):
        sa = sum(vals[i] for i in comb)
        diff = (sa / na) - ((total_sum - sa) / nb)
        if diff >= obs - 1e-12:
            ge += 1
        if diff <= obs + 1e-12:
            le += 1
    p_two = min(1.0, 2.0 * min(ge, le) / float(n_comb))
    assert p_two >= p_min_raw - 1e-12, f"PERM_P_BELOW_MIN_FLOOR: p={p_two} < p_min={p_min_raw}"
    return round(p_two, 4), round(p_min_raw, 4)


def canonical_table_sha256(rows: list[list[Any]]) -> str:
    """Canonicalize table header/cell values (normalizing numeric formatting & NA sentinels) into a 16-char SHA-256 digest."""
    num_re = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
    norm_rows: list[str] = []
    for r in rows:
        cells: list[str] = []
        for c in r:
            if c is None:
                s = ""
            elif isinstance(c, float):
                s = "" if not math.isfinite(c) else f"{c:.6g}"
            else:
                s = str(c).strip()
                if s.lower() in ("na", "nan", "none"):
                    s = ""
                elif num_re.match(s):
                    fv = float(s)
                    if math.isfinite(fv):
                        s = f"{fv:.6g}"
            cells.append(s)
        if any(cells):
            norm_rows.append("\t".join(cells))
    return hashlib.sha256("\n".join(norm_rows).encode("utf-8")).hexdigest()[:16]


def audit_table_parity_with_excel_date_check(
    xlsx_rows: list[list[Any]],
    csv_rows: list[list[Any]],
    *,
    sheet_name: str = "",
) -> dict[str, Any]:
    """Compare two tabular snapshots (e.g., publisher Excel supplement vs Zenodo CSV) by header+cell SHA-256.

    Verifies non-empty header column-width equality, hashes headers and data rows separately, and isolates
    Excel auto-date gene-symbol mangling (e.g. `MARCH9 -> 2025-03-09`) with exact 1-based Excel and data row indices.
    """
    xl_clean = [list(r) for r in xlsx_rows if any(x is not None and str(x).strip() != "" for x in r)]
    csv_clean = [list(r) for r in csv_rows if any(x is not None and str(x).strip() != "" for x in r)]
    w_csv = len([c for c in csv_clean[0] if c is not None and str(c).strip() != ""]) if csv_clean else 0
    w_xl = len([c for c in xl_clean[0] if c is not None and str(c).strip() != ""]) if xl_clean else 0
    width_match = w_xl == w_csv
    w = max(w_xl, w_csv)
    xl_trim = [r[:w] + [""] * max(0, w - len(r)) for r in xl_clean]
    csv_trim = [r[:w] + [""] * max(0, w - len(r)) for r in csv_clean]

    h_hdr_xl = canonical_table_sha256([xl_trim[0]]) if xl_trim else ""
    h_hdr_csv = canonical_table_sha256([csv_trim[0]]) if csv_trim else ""
    hdr_match = width_match and (h_hdr_xl == h_hdr_csv)
    h_xl = canonical_table_sha256(xl_trim[1:]) if len(xl_trim) > 1 else ""
    h_csv = canonical_table_sha256(csv_trim[1:]) if len(csv_trim) > 1 else ""
    exact = hdr_match and (len(xl_trim) == len(csv_trim)) and (h_xl == h_csv)

    excel_date_diffs: list[dict[str, Any]] = []
    n_non_date_diffs = 0
    if not exact and hdr_match and len(xl_trim) == len(csv_trim):
        date_re = re.compile(r"^\d{4}-\d{2}-\d{2}")
        gene_re = re.compile(r"^(?:MARCH|SEPT|DEC|OCT)\d+$", re.IGNORECASE)
        for r_i in range(1, len(xl_trim)):
            for c_i in range(w):
                if canonical_table_sha256([[xl_trim[r_i][c_i]]]) != canonical_table_sha256([[csv_trim[r_i][c_i]]]):
                    xv, cv = str(xl_trim[r_i][c_i]), str(csv_trim[r_i][c_i])
                    if date_re.match(xv) and gene_re.match(cv):
                        excel_date_diffs.append({
                            "sheet": sheet_name,
                            "row_1based": r_i + 1,
                            "data_row_1based": r_i,
                            "col": c_i,
                            "xlsx_value": xv,
                            "clean_value": cv,
                        })
                    else:
                        n_non_date_diffs += 1
    exact_modulo_date = exact or (hdr_match and len(xl_trim) == len(csv_trim) and n_non_date_diffs == 0)
    return {
        "sheet": sheet_name,
        "xlsx_rows": max(0, len(xl_trim) - 1),
        "csv_rows": max(0, len(csv_trim) - 1),
        "n_cols_xlsx": w_xl,
        "n_cols_csv": w_csv,
        "header_sha16_match": hdr_match,
        "xlsx_content_sha16": h_xl,
        "csv_content_sha16": h_csv,
        "exact_cell_content_match": exact,
        "exact_match_modulo_excel_date_mangling": exact_modulo_date,
        "excel_date_mangling_diffs": excel_date_diffs,
        "n_non_date_diffs": n_non_date_diffs,
    }


def exact_spearman_two_sided_p(
    xs: Any,
    ys: Any,
    *,
    exact_max_n: int = 8,
    p_floor: float = 1e-300,
) -> tuple[float, float, float]:
    """Exact n! permutation two-sided p-value for Spearman rho when n <= exact_max_n (default 8).

    Eliminates scipy's asymptotic p = 0.0 / 1e-300 underflow artifact on small-N monotonic series
    (e.g., n=6 perfect correlation has exact p_min = 2 / 720 = 0.002778). Returns `(rho, p, p_min)`.
    """
    import itertools as _it
    import numpy as _np
    from scipy import stats as _stats

    xv = _np.asarray(xs, dtype=_np.float64)
    yv = _np.asarray(ys, dtype=_np.float64)
    mask = _np.isfinite(xv) & _np.isfinite(yv)
    xv, yv = xv[mask], yv[mask]
    n = int(len(xv))
    if n < 3 or float(_np.std(xv)) == 0.0 or float(_np.std(yv)) == 0.0:
        return 0.0, 1.0, 1.0
    rx = _stats.rankdata(xv)
    ry = _stats.rankdata(yv)
    rx_c = rx - _np.mean(rx)
    ry_c = ry - _np.mean(ry)
    denom = float(_np.sqrt(_np.sum(rx_c * rx_c) * _np.sum(ry_c * ry_c)))
    obs = float(_np.sum(rx_c * ry_c) / denom) if denom > 0.0 else 0.0
    if n <= int(exact_max_n):
        total = math.factorial(n)
        obs_abs = abs(obs) - 1e-12
        ge = 0
        for perm in _it.permutations(ry_c):
            r_p = float(_np.dot(rx_c, perm) / denom)
            if abs(r_p) >= obs_abs:
                ge += 1
        p_exact = min(1.0, ge / float(total))
        p_min = min(1.0, 2.0 / float(total))
        assert p_exact >= p_min - 1e-12, f"SPEARMAN_EXACT_P_BELOW_FLOOR: p={p_exact} < p_min={p_min}"
        return obs, p_exact, p_min
    rho_res = _stats.spearmanr(xv, yv)
    p_asymp = float(rho_res.pvalue)
    p_clamped = max(float(p_floor), p_asymp) if math.isfinite(p_asymp) else 1.0
    return float(rho_res.statistic), p_clamped, 0.0


def ols_hc3_and_homoscedastic(
    y: Any,
    X: Any,
    *,
    col_idx: int = 1,
    p_floor: float = 1e-300,
) -> dict[str, Any]:
    """OLS returning BOTH classical homoscedastic AND MacKinnon-White HC3 sandwich SE/t/p plus finite-df MDE80.

    Prevents asymptotic Z=2.8016 MDE80 underestimation and unguarded homoscedastic SE anti-conservatism
    on unbalanced or heteroscedastic small-N designs (e.g., bimodal tissue exposure across n=6 vs n=18).
    """
    import numpy as _np
    from scipy import stats as _stats

    yv_raw = _np.asarray(y, dtype=_np.float64)
    Xm_raw = _np.asarray(X, dtype=_np.float64)
    if Xm_raw.ndim == 1:
        Xm_raw = Xm_raw[:, None]
    mask = _np.isfinite(yv_raw) & _np.all(_np.isfinite(Xm_raw), axis=1)
    yv = yv_raw[mask]
    Xm = Xm_raw[mask]
    n, k = int(Xm.shape[0]), int(Xm.shape[1])
    df = n - k
    if col_idx < 0 or col_idx >= k:
        raise ValueError(f"INVALID_COL_IDX: col_idx={col_idx} for design width k={k}")
    if df < 2 or int(_np.linalg.matrix_rank(Xm)) < k:
        return {
            "status": "BLOCKED_RANK_DEFICIENT",
            "n": n,
            "df": int(df),
            "beta": None,
            "se_homoscedastic": None,
            "t_homoscedastic": None,
            "p_homoscedastic": None,
            "se_hc3": None,
            "t_hc3": None,
            "p_hc3": None,
            "mde80_homoscedastic": None,
            "mde80_hc3": None,
        }
    xtx_inv = _np.linalg.pinv(Xm.T @ Xm)
    coef = xtx_inv @ (Xm.T @ yv)
    resid = yv - Xm @ coef
    beta = float(coef[col_idx])

    s2 = float(_np.sum(resid * resid) / df)
    se_hom = math.sqrt(max(float(s2 * xtx_inv[col_idx, col_idx]), 0.0))
    t_hom = (beta / se_hom) if se_hom > 0.0 else 0.0
    p_hom = max(float(p_floor), float(2.0 * _stats.t.sf(abs(t_hom), df=df))) if se_hom > 0.0 else 1.0

    h_diag = _np.einsum("ij,jk,ik->i", Xm, xtx_inv, Xm)
    denom_hc3 = _np.maximum(1.0 - h_diag, 1e-6)
    w_hc3 = (resid / denom_hc3) ** 2
    cov_hc3 = xtx_inv @ (Xm.T @ (w_hc3[:, None] * Xm)) @ xtx_inv
    se_hc3 = math.sqrt(max(float(cov_hc3[col_idx, col_idx]), 0.0))
    t_hc3 = (beta / se_hc3) if se_hc3 > 0.0 else 0.0
    p_hc3 = max(float(p_floor), float(2.0 * _stats.t.sf(abs(t_hc3), df=df))) if se_hc3 > 0.0 else 1.0

    mde_hom = compute_mde_80(se_hom, df=df) if se_hom > 0.0 else None
    mde_hc3 = compute_mde_80(se_hc3, df=df) if se_hc3 > 0.0 else None
    return {
        "status": "OK",
        "n": n,
        "df": int(df),
        "beta": round(beta, 5),
        "se_homoscedastic": round(se_hom, 5),
        "t_homoscedastic": round(t_hom, 4),
        "p_homoscedastic": p_hom,
        "se_hc3": round(se_hc3, 5),
        "t_hc3": round(t_hc3, 4),
        "p_hc3": p_hc3,
        "mde80_homoscedastic": round(mde_hom, 5) if mde_hom is not None else None,
        "mde80_hc3": round(mde_hc3, 5) if mde_hc3 is not None else None,
    }


def bh_fdr_strict(pvals: list[float] | tuple[float, ...]) -> list[float]:
    """Benjamini-Hochberg FDR enforcing strict `q[i] >= p[i]` monotonicity with zero 1-ULP underflow.

    Eliminates floating-point `q = p * m / m < p` underflow when `p` is near `1.0` and enforces
    `0.0 <= p[i] <= q[i] <= 1.0` across every returned entry.
    """
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(float(p) for p in pvals), key=lambda t: t[1])
    q_out = [1.0] * m
    prev = 1.0
    for rank in range(m, 0, -1):
        idx, p = indexed[rank - 1]
        p_clamped = min(1.0, max(0.0, p))
        q = min(prev, p_clamped * float(m) / float(rank))
        q = max(p_clamped, min(1.0, q))
        q_out[idx] = q
        prev = q
    return q_out


def ols_simple_with_influence(
    xs: Any,
    ys: Any,
    *,
    min_n: int = 5,
    p_floor: float = 1e-300,
) -> dict[str, Any]:
    """Bivariate OLS bundled with Cook's D, Leave-One-Out (LOLO) worst-p, and Spearman rank correlation.

    Prevents single-outlier leverage mirages in small-N clinical/biomarker regressions (e.g., one
    extreme duration survivor driving OLS F-stats to p<0.01 while LOLO p>0.40 and Spearman is null).
    """
    import numpy as _np
    from scipy import stats as _stats

    xv_raw = _np.asarray(xs, dtype=_np.float64)
    yv_raw = _np.asarray(ys, dtype=_np.float64)
    if len(xv_raw) != len(yv_raw):
        raise ValueError(f"LENGTH_MISMATCH: len(xs)={len(xv_raw)} != len(ys)={len(yv_raw)}")
    ok = _np.isfinite(xv_raw) & _np.isfinite(yv_raw)
    orig_idxs = _np.where(ok)[0].tolist()
    xv, yv = xv_raw[ok], yv_raw[ok]
    n = int(len(xv))
    if n < int(min_n) or float(_np.std(xv)) == 0.0 or float(_np.std(yv)) == 0.0:
        return {"status": f"INSUFFICIENT_OR_CONSTANT_N_{n}", "n": n}

    lr = _stats.linregress(xv, yv)
    r_val = float(lr.rvalue)
    p_ols = max(float(p_floor), float(lr.pvalue)) if math.isfinite(float(lr.pvalue)) else 1.0
    f_val = (r_val ** 2 / max(1e-12, 1.0 - r_val ** 2)) * float(n - 2)
    rho_sp, p_sp, _ = exact_spearman_two_sided_p(xv, yv, exact_max_n=8, p_floor=p_floor)

    X_d = _np.column_stack([_np.ones(n, dtype=_np.float64), xv])
    b_d, _, _, _ = _np.linalg.lstsq(X_d, yv, rcond=None)
    res_d = yv - X_d @ b_d
    h_ii = _np.diag(X_d @ _np.linalg.pinv(X_d.T @ X_d) @ X_d.T)
    mse_d = float(_np.sum(res_d ** 2) / max(1, n - 2))
    cooks = (res_d ** 2 / max(1e-12, 2.0 * mse_d)) * (h_ii / _np.maximum(1e-12, (1.0 - h_ii) ** 2))
    top_c = int(_np.argmax(cooks))

    lolo_ps: list[float] = []
    for j in range(n):
        xj, yj = _np.delete(xv, j), _np.delete(yv, j)
        if float(_np.std(xj)) == 0.0 or float(_np.std(yj)) == 0.0:
            lolo_ps.append(1.0)
        else:
            pj = float(_stats.linregress(xj, yj).pvalue)
            lolo_ps.append(max(float(p_floor), pj) if math.isfinite(pj) else 1.0)
    worst_j = int(_np.argmax(lolo_ps))
    lolo_worst_p = float(lolo_ps[worst_j])

    return {
        "status": "OK",
        "n": n,
        "slope": round(float(lr.slope), 6),
        "r_pearson": round(r_val, 4),
        "f_stat": round(float(f_val), 3),
        "p_ols": p_ols,
        "spearman_rho": round(float(rho_sp), 4),
        "p_spearman": float(p_sp),
        "max_cooks_d": round(float(cooks[top_c]), 3),
        "max_cooks_d_orig_idx": int(orig_idxs[top_c]),
        "max_cooks_d_x_val": round(float(xv[top_c]), 4),
        "lolo_worst_p_ols": lolo_worst_p,
        "lolo_dropped_orig_idx": int(orig_idxs[worst_j]),
        "lolo_dropped_x_val": round(float(xv[worst_j]), 4),
        "single_outlier_driven": bool(p_ols < 0.05 and lolo_worst_p >= 0.10),
    }


def verify_citations_non_vacuous(
    citations: dict[str, Any],
    expected_keys: list[str] | tuple[str, ...],
) -> tuple[bool, dict[str, Any]]:
    """Non-vacuous live-citation verification against `resolve_live_citations` schema.

    Checks `has_retraction_notice` AND `retraction_in_pmids` (eliminating the silent-vacuous
    `is_retracted` bug), missing keys, and complete title/first_author/journal/pubdate metadata.
    """
    cits = citations if isinstance(citations, dict) else {}
    missing = [str(k) for k in expected_keys if k not in cits]
    retracted: list[str] = []
    incomplete: list[str] = []
    for k, rec in cits.items():
        if not isinstance(rec, dict):
            incomplete.append(str(k))
            continue
        if rec.get("has_retraction_notice") is True or bool(rec.get("retraction_in_pmids")):
            retracted.append(str(k))
        has_date = bool(rec.get("pubdate") or rec.get("year") or rec.get("published_year"))
        has_auth = bool(rec.get("first_author"))
        has_title = bool(rec.get("title"))
        has_jrn = bool(rec.get("journal") or rec.get("source"))
        if not (has_date and has_auth and has_title and has_jrn):
            incomplete.append(str(k))
    ok = (len(missing) == 0) and (len(retracted) == 0) and (len(incomplete) == 0)
    return ok, {
        "n_resolved": len(cits),
        "n_expected": len(expected_keys),
        "missing": missing,
        "retracted": retracted,
        "incomplete_metadata": incomplete,
    }


def extract_work_citations(
    upstream_payloads: dict[str, dict[str, Any]],
    locked_citations: dict[str, Any],
    *,
    pmc_to_pmid_map: dict[str, dict[str, Any]] | None = None,
    substantive_erratum_pmids: set[str] | frozenset[str] | None = None,
    excluded_notice_pmids: set[str] | frozenset[str] | None = None,
    excluded_notice_dois: set[str] | frozenset[str] | None = None,
    known_non_gating_retracted_pmids: set[str] | frozenset[str] | None = None,
    extra_preprint_dois: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Canonical cross-wave citation delta extractor unifying all Phase 12+ citation schemas.

    Extracts PMIDs across `pmid`, `pmid_live_verified`, `pubmed_id_pending_cp4a_lock`, and optional
    cached live `pmc_to_pmid_map` resolution, separates strictly disjoint buckets (research PMIDs,
    substantive erratum PMIDs, unlocked DOIs, and locked-PMID DOI backfills), atomically filters
    excluded non-research notices (`excluded_notice_pmids`/`excluded_notice_dois`) across all 4
    output buckets, flags non-preprint journal DOIs lacking a numeric PMID, and detects retracted
    citations via BOTH work-JSON retraction metadata AND `verified_citations_lock.json` (`retracted=True`),
    separating unexpected primary retractions (`retracted_primary_seen`) from explicitly barred
    non-gating comparators (`known_retracted_non_gating_seen`).
    """
    _preprint_or_repo_prefixes = (
        "10.1101/",
        "10.64898/",
        "10.21203/",
        "10.31219/",
        "10.5281/",
        "10.17632/",
        "10.6084/",
        "10.0000/",
    )
    locked_pmids_map = locked_citations.get("pmids") or {}
    locked_pmids = set(locked_pmids_map.keys())
    locked_dois_explicit = {str(k).strip().lower() for k in (locked_citations.get("dois") or {}).keys()}
    locked_dois_on_pmids = {
        str(pv["doi"]).strip().lower()
        for pv in locked_pmids_map.values()
        if isinstance(pv, dict) and pv.get("doi")
    }
    locked_dois_all = locked_dois_explicit | locked_dois_on_pmids
    pmc_map = {str(k).strip().upper(): v for k, v in (pmc_to_pmid_map or {}).items() if isinstance(v, dict)}
    err_set = {str(p).strip() for p in (substantive_erratum_pmids or set()) if str(p).strip().isdigit()}
    excl_pmids = {str(p).strip() for p in (excluded_notice_pmids or set()) if str(p).strip().isdigit()}
    excl_dois = {str(d).strip().lower() for d in (excluded_notice_dois or set()) if str(d).strip()}
    known_ret_set = {str(p).strip() for p in (known_non_gating_retracted_pmids or set()) if str(p).strip().isdigit()}

    net_new_research_pmids: dict[str, dict[str, Any]] = {}
    net_new_erratum_pmids: dict[str, dict[str, Any]] = {}
    net_new_dois_unlocked_papers: dict[str, dict[str, Any]] = {}
    doi_backfills_for_locked_pmids: dict[str, dict[str, Any]] = {}
    retracted_seen: list[str] = []
    retracted_primary_seen: list[str] = []
    known_retracted_non_gating_seen: list[str] = []

    for code, payload in upstream_payloads.items():
        if not isinstance(payload, dict):
            continue
        cits = payload.get("citations_verified")
        if not isinstance(cits, dict):
            continue
        for ck, cv in cits.items():
            if not isinstance(cv, dict):
                continue
            pid = ""
            for pfld in ("pmid", "pmid_live_verified", "pubmed_id_pending_cp4a_lock"):
                cand = str(cv.get(pfld) or "").strip()
                if cand.isdigit():
                    pid = cand
                    break
            if not pid:
                pmcid_u = str(cv.get("pmcid") or ck).strip().upper()
                if pmcid_u in pmc_map and str(pmc_map[pmcid_u].get("pmid") or "").strip().isdigit():
                    pid = str(pmc_map[pmcid_u]["pmid"]).strip()
            doi = str(cv.get("doi") or "").strip()
            is_ret_meta = bool(cv.get("has_retraction_notice") is True or cv.get("retraction_in_pmids"))
            is_ret_lock = bool(pid and isinstance(locked_pmids_map.get(pid), dict) and locked_pmids_map[pid].get("retracted") is True)
            if is_ret_meta or is_ret_lock or (pid and pid in known_ret_set):
                lbl_r = f"{code}:{ck}"
                if lbl_r not in retracted_seen:
                    retracted_seen.append(lbl_r)
                if pid and pid in known_ret_set:
                    lbl_kn = f"{code}:{ck} (PMID:{pid})"
                    if lbl_kn not in known_retracted_non_gating_seen:
                        known_retracted_non_gating_seen.append(lbl_kn)
                else:
                    if lbl_r not in retracted_primary_seen:
                        retracted_primary_seen.append(lbl_r)
            if pid and pid in excl_pmids:
                if doi:
                    excl_dois.add(doi.lower())
                continue
            if doi and doi.lower() in excl_dois:
                continue
            if pid and pid not in locked_pmids:
                if pid in err_set:
                    if pid not in net_new_erratum_pmids:
                        net_new_erratum_pmids[pid] = {
                            "notice_pubmed_id_numeric": pid,
                            "first_wave": code,
                            "doi": doi or None,
                            "title": str(cv.get("title") or "")[:160],
                        }
                elif pid not in net_new_research_pmids:
                    net_new_research_pmids[pid] = {
                        "pubmed_id_numeric": pid,
                        "first_wave": code,
                        "first_author": cv.get("first_author"),
                        "pubdate": cv.get("pubdate"),
                        "journal": cv.get("journal"),
                        "doi": doi or None,
                        "title": str(cv.get("title") or "")[:160],
                    }
            if doi and doi.lower() not in locked_dois_all:
                if pid and pid in locked_pmids:
                    if doi.lower() not in doi_backfills_for_locked_pmids:
                        doi_backfills_for_locked_pmids[doi.lower()] = {
                            "locked_pmid": pid,
                            "doi": doi,
                            "first_wave": code,
                        }
                elif doi.lower() not in net_new_dois_unlocked_papers:
                    net_new_dois_unlocked_papers[doi.lower()] = {
                        "doi": doi,
                        "pubmed_id_numeric": pid or None,
                        "is_substantive_erratum_notice": bool(pid and pid in err_set),
                        "first_wave": code,
                        "first_author": cv.get("first_author"),
                        "year": cv.get("year") or (str(cv.get("pubdate") or "")[:4] or None),
                        "journal": cv.get("journal"),
                        "title": str(cv.get("title") or "")[:160],
                    }

    for ep in extra_preprint_dois or []:
        if not isinstance(ep, dict):
            continue
        pdoi = str(ep.get("doi") or "").strip()
        if pdoi and pdoi.lower() not in excl_dois and pdoi.lower() not in locked_dois_all and pdoi.lower() not in net_new_dois_unlocked_papers:
            net_new_dois_unlocked_papers[pdoi.lower()] = {
                "doi": pdoi,
                "pubmed_id_numeric": None,
                "is_substantive_erratum_notice": False,
                "first_wave": str(ep.get("first_wave") or "preprint"),
                "first_author": ep.get("first_author"),
                "year": ep.get("year"),
                "journal": ep.get("journal") or "preprint",
                "title": str(ep.get("title") or "")[:160],
            }

    # Atomic excluded-notice scrubbing across all 4 buckets (handles notices whose DOI appeared in another wave before exclusion)
    for ex_d in excl_dois:
        net_new_dois_unlocked_papers.pop(ex_d, None)
        doi_backfills_for_locked_pmids.pop(ex_d, None)
    for bk_k, bk_v in list(doi_backfills_for_locked_pmids.items()):
        if str(bk_v.get("locked_pmid") or "").strip() in excl_pmids:
            doi_backfills_for_locked_pmids.pop(bk_k, None)

    # Strictly deduplicate unlocked DOIs against locked-PMID backfills (prevents cross-wave double-counts)
    for bk_low in list(doi_backfills_for_locked_pmids.keys()):
        net_new_dois_unlocked_papers.pop(bk_low, None)

    assert not (set(net_new_research_pmids) & set(net_new_erratum_pmids)), "CITATION_OVERLAP_RESEARCH_VS_ERRATA"
    assert not (set(net_new_dois_unlocked_papers) & set(doi_backfills_for_locked_pmids)), "CITATION_OVERLAP_UNLOCKED_VS_BACKFILL"

    non_preprint_dois_missing_pmid = [
        rec
        for rec in net_new_dois_unlocked_papers.values()
        if not rec.get("pubmed_id_numeric")
        and not rec["doi"].lower().startswith(_preprint_or_repo_prefixes)
    ]

    return {
        "net_new_research_pmids": net_new_research_pmids,
        "net_new_erratum_pmids": net_new_erratum_pmids,
        "net_new_dois_unlocked_papers": net_new_dois_unlocked_papers,
        "doi_backfills_for_locked_pmids": doi_backfills_for_locked_pmids,
        "non_preprint_dois_missing_pmid": non_preprint_dois_missing_pmid,
        "retracted_seen": retracted_seen,
        "retracted_primary_seen": retracted_primary_seen,
        "known_retracted_non_gating_seen": known_retracted_non_gating_seen,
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
    out_fp.write_text(txt + "\n", encoding="utf-8", newline="\n")
    return out_fp


_PROSE_COHORT_NEGATION_RE = re.compile(
    r"\b(?:absent|null|missing|untested|undetected|excluded|not\s+in|no\s+\w+\s+rows|0\s+rows|0/\d+|non-?sig\w*|ns)\b",
    re.I,
)


def check_prose_notes_cohort_concordance(
    notes_by_entity: dict[str, str],
    evidence_by_entity: dict[str, Any],
    cohort_support_predicates: dict[str, Callable[[Any], bool]],
    *,
    context: str = "prose_notes",
) -> list[str]:
    """Verify non-negated cohort mentions in entity prose notes are backed by structured leaf evidence.

    Splits each prose note into clause segments (`;`, `.`, `(`, `)`) and checks whether any
    cohort token in ``cohort_support_predicates`` appears in a non-negated clause while its
    predicate returns ``False`` on ``evidence_by_entity[entity]``. Resolves prefixed keys such
    as ``PFKP_EALS039`` -> ``PFKP`` automatically.
    """
    errs: list[str] = []
    for raw_key, prose in notes_by_entity.items():
        if not isinstance(prose, str) or not prose.strip():
            continue
        ent_key = raw_key if raw_key in evidence_by_entity else raw_key.split("_")[0]
        if ent_key not in evidence_by_entity:
            continue
        ev = evidence_by_entity[ent_key]
        clauses = [c.strip() for c in re.split(r"[.;()]+", prose) if c.strip()]
        for cohort_tok, pred in cohort_support_predicates.items():
            tok_re = re.compile(rf"\b{re.escape(cohort_tok)}\b", re.I)
            for cl in clauses:
                if not tok_re.search(cl):
                    continue
                if _PROSE_COHORT_NEGATION_RE.search(cl):
                    continue
                if not bool(pred(ev)):
                    errs.append(
                        f"PROSE_COHORT_UNSUPPORTED_BY_LEAF: {context}[{raw_key}] claims non-negated "
                        f"'{cohort_tok}' in clause {cl[:110]!r} while leaf evidence predicate is False"
                    )
                    break
    return errs


def _clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided Clopper-Pearson binomial confidence interval for k/n."""
    if n <= 0:
        raise ValueError(f"Clopper-Pearson requires n > 0, got {n}")
    if not (0 <= k <= n):
        raise ValueError(f"Clopper-Pearson requires 0 <= k <= n, got {k}/{n}")
    from scipy.stats import beta as _beta  # lazy import keeps core io_guards startup fast

    lo = 0.0 if k == 0 else float(_beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(_beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return (round(lo, 4), round(hi, 4))


def evaluate_binary_classifier_small_n(
    y_true: Sequence[int | bool],
    y_pred_binary: Sequence[int | bool],
    *,
    y_score: Sequence[float] | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Audit a small-N binary classifier with sensitivity, specificity, exact Clopper-Pearson CIs, and native AUROC.

    Prevents selective reporting of custom ordinal/composite scores or zero-FP specificity without
    paired sensitivity, exact small-N confidence bounds, and the tool's native binary AUROC.
    """
    from scipy.stats import mannwhitneyu as _mwu

    yt = [int(bool(v)) for v in y_true]
    yp = [int(bool(v)) for v in y_pred_binary]
    if len(yt) != len(yp) or not yt:
        raise ValueError("y_true and y_pred_binary must be non-empty sequences of equal length")
    n_pos = sum(yt)
    n_neg = len(yt) - n_pos
    if n_pos == 0 or n_neg == 0:
        raise ValueError(f"Both positive and negative labels are required (got n_pos={n_pos}, n_neg={n_neg})")

    tp = sum(1 for a, b in zip(yt, yp) if a == 1 and b == 1)
    fn = sum(1 for a, b in zip(yt, yp) if a == 1 and b == 0)
    tn = sum(1 for a, b in zip(yt, yp) if a == 0 and b == 0)
    fp = sum(1 for a, b in zip(yt, yp) if a == 0 and b == 1)
    sens = tp / n_pos
    spec = tn / n_neg

    pos_bin = [b for a, b in zip(yt, yp) if a == 1]
    neg_bin = [b for a, b in zip(yt, yp) if a == 0]
    mwu_bin = _mwu(pos_bin, neg_bin, alternative="two-sided", method="asymptotic")
    native_auroc = float(mwu_bin.statistic) / (n_pos * n_neg)

    out: dict[str, Any] = {
        "n": len(yt),
        "n_pos": n_pos,
        "n_neg": n_neg,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "sensitivity": round(sens, 4),
        "sensitivity_ci95_clopper_pearson": list(_clopper_pearson_ci(tp, n_pos, alpha=alpha)),
        "specificity": round(spec, 4),
        "specificity_ci95_clopper_pearson": list(_clopper_pearson_ci(tn, n_neg, alpha=alpha)),
        "native_binary_auroc": round(native_auroc, 4),
        "native_binary_mwu_p_asymptotic": float(f"{float(mwu_bin.pvalue):.6g}"),
    }
    if y_score is not None:
        ys = [float(v) for v in y_score]
        if len(ys) != len(yt):
            raise ValueError("y_score length must match y_true")
        pos_sc = [s for a, s in zip(yt, ys) if a == 1]
        neg_sc = [s for a, s in zip(yt, ys) if a == 0]
        mwu_sc = _mwu(pos_sc, neg_sc, alternative="two-sided", method="asymptotic")
        out["custom_score_auroc"] = round(float(mwu_sc.statistic) / (n_pos * n_neg), 4)
        out["custom_score_mwu_p_asymptotic"] = float(f"{float(mwu_sc.pvalue):.6g}")
    return out


def compute_corr_mde_80(
    n: int,
    *,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float:
    """Return exact two-sided minimum detectable Pearson |r| at given alpha/power for sample size n (df = n - 2).

    Pairs with `compute_mde_80(se, df=...)` so within-arm correlation/progression nulls (e.g. Essen n=41
    ALSFRS-R slope correlation -> |r| = 0.4179) never borrow a two-sample case-control SD MDE80.
    Uses exact noncentral-t `nc_star = compute_mde_80(1.0, df=n-2)` inverted via `r = nc / sqrt(df + nc^2)`,
    inheriting `compute_mde_80`'s quadrature fallback and avoiding `scipy.stats.nct` large-nc NaN overflows.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 4:
        raise ValueError(f"INVALID_N_FOR_CORR_MDE80: expected int n >= 4, got {n!r}")
    falpha = float(alpha)
    fpower = float(power)
    if not (0.0 < falpha < 1.0) or not (falpha < fpower < 1.0):
        raise ValueError(f"INVALID_ALPHA_OR_POWER_FOR_CORR_MDE80: alpha={alpha}, power={power}")
    df = n - 2
    nc_star = compute_mde_80(1.0, df=df, alpha=falpha, power=fpower)
    assert nc_star is not None and nc_star > 0.0
    r_star = nc_star / math.sqrt(float(df) + nc_star * nc_star)
    return round(float(r_star), 4)


def clean_xml_preserving_inline_tokens(raw_text: str) -> str:
    """Strip XML/HTML markup cleanly while preserving inline chemical/biophysical tokens (e.g. K<sub>d</sub> -> Kd).

    Avoids the common `re.sub(r'<[^>]+>', ' ', raw)` pitfall that splits `K<sub>d</sub>` into `K d` and causes
    silent `[]` regex misses on biophysical constants, subscripts, and superscripts.
    """
    import html as _html

    s = str(raw_text or "")
    s = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"</?(?:sub|sup|italic|bold|i|b|em|strong)\b[^>]*>", "", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", _html.unescape(s)).strip()
