"""Deterministic integrity, v1.2 SHA-64 provenance, & Epistemic Asymmetry Rule validator for CarbonALS / ExploreALS."""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
CARBON_ROOT = SCRIPTS_DIR.parent
REG_DIR = CARBON_ROOT / "registries"

ALLOWED_REANALYSIS = {"PENDING_PHASE1_REANALYSIS", "IN_PROGRESS", "ADJUDICATED_VERIFIED"}
ALLOWED_EPISTEMIC = {
    "PENDING", "SUPPORTED", "UNPROVEN_UNTESTED", "FALSIFIED_CLINICAL",
    "FALSIFIED_PK_SAFETY", "DEPRIORITIZED_TESTED_REGIMEN", "ARTIFACT_CONFOUNDED",
    "ESTABLISHED_BENCHMARK", "CANDIDATE_BIOMARKER",
}
ALLOWED_DECISIONS = {
    "PENDING", "KEEP_CORE", "KEEP_EXPLORATORY_UNPROVEN",
    "RECLASSIFY_BENCHMARK_OR_BIOMARKER", "DROP",
}
ALLOWED_DROP_EPISTEMIC = {
    "FALSIFIED_CLINICAL", "FALSIFIED_PK_SAFETY",
    "DEPRIORITIZED_TESTED_REGIMEN", "ARTIFACT_CONFOUNDED",
}
FALSIFIED_STATES = ALLOWED_DROP_EPISTEMIC
ALLOWED_BENCHMARK_EPISTEMIC = {"ESTABLISHED_BENCHMARK", "CANDIDATE_BIOMARKER"}
ALLOWED_REDIST_TIERS = {
    "TIER_A_OPEN_REDISTRIBUTABLE",
    "TIER_B_PUBLISHER_HTTPS_FETCH",
    "TIER_C_DUA_OR_BASELINE",
}
BUNDLED_DATASET_IDS = {"DS001_FEAT", "DS_ELIG_BED"}
ALLOWED_ANCHOR_TYPES = {"STAGED_DATASET", "CACHED_API_SNAPSHOT", "DETERMINISTIC_MODEL_OUTPUT"}
EXP_OVERLAP_COLS = [
    "overlap_group_id", "cluster_name", "datasets_involved",
    "overlap_mechanism", "donor_accounting_and_anti_pseudoreplication_rule", "canonical_model_formula",
]
EXP_STAT_COLS = [
    "evidence_id", "analysis_run_id", "inference_class", "statistical_unit",
    "n_statistical_units", "n_unique_donors_or_participants", "exact_contrast",
    "model_formula_or_test", "effect_metric", "effect_estimate", "se_or_ci95",
    "unadjusted_or_primary_nominal_p", "covariate_adjusted_nominal_p", "multiplicity_adjusted_p",
    "multiple_testing_family", "missingness_or_exclusion_rule", "overlap_group_id",
    "anchor_type", "anchor_relpath", "sha64",
]
EXP_UPDATES_COLS = [
    "update_id", "date_iso", "release_tag", "update_category", "affected_ids",
    "decision_impact", "headline", "prior_state_or_assumption",
    "new_evidence_or_revision", "portfolio_and_gate_consequence",
    "primary_sources", "verification_anchor",
]
EXP_LIV_CAND_COLS = [
    "living_id", "origin_subcohort", "gene_or_drug", "candidate_type", "primary_modality_specific",
    "mechanism_summary", "causal_vs_reactive_assessment", "epistemic_state", "decision",
    "clinical_readiness_trl", "next_gate_experimental_class", "primary_evidence_basis",
    "model_prior_dependency", "unsolved_hurdle_count", "unsolved_hurdles_structured",
    "scientific_actionability_tier", "factual_justification", "discriminating_next_test",
    "supporting_living_evidence_ids", "analysis_run_id",
]
EXP_LIV_EV_COLS = [
    "evidence_id", "carbon_id", "subnode_id", "analysis_run_id", "source_type", "source_id_or_locator",
    "cohort_and_stratum", "assay_and_contrast", "effect_direction", "effect_estimate",
    "p_value", "fdr_or_adjusted_p", "sample_size_n", "epistemic_weight", "notes",
]
ALLOWED_UPDATE_CATEGORIES = {
    "CLINICAL_TRIAL", "LITERATURE_INGESTION", "MODEL_REVISION",
}
EXP_TRIALS_COLS = [
    "nct_id", "brief_title", "official_title", "overall_status", "phases", "enrollment", "enrollment_type",
    "has_results", "primary_completion_date", "primary_completion_date_type", "completion_date",
    "completion_date_type", "last_update_post_date", "sponsor",
    "affected_eals_ids", "trial_role", "indication_scope", "verified_as_of_date",
]
ALLOWED_TRIAL_VALUE_TYPES = {"", "ACTUAL", "ESTIMATED"}
ALLOWED_TRIAL_ROLES = {
    "ACTIVE_PORTFOLIO_READOUT",
    "PORTFOLIO_BENCHMARK_OR_HISTORY",
    "EXTERNAL_WATCHLIST",
    "SAFETY_OR_FUTILITY_BENCHMARK",
    "HISTORICAL_OR_COMPARATOR_REFERENCE",
}
ALLOWED_INDICATION_SCOPES = {
    "ALS_CLINICAL",
    "HEALTHY_VOLUNTEER_PK_PD",
    "MIXED_NEURODEGENERATION_INCLUDES_ALS",
    "NON_ALS_MECHANISM_OR_SAFETY_COMPARATOR",
}
ACTIVE_TRIAL_STATUSES = {
    "RECRUITING",
    "NOT_YET_RECRUITING",
    "ACTIVE_NOT_RECRUITING",
    "ENROLLING_BY_INVITATION",
    "AVAILABLE",
}
OPTION_C_BANNED_JARGON_RE = re.compile(
    r"\b(?:MeshALS|DefyALS|ShieldALS|ObserveALS|EnterALS|RewindALS|ForgeALS|CP-[0-5]|V25-Q\d+|G-1|Option\s+[12C])\b",
    re.IGNORECASE,
)


def _semver_tuple(tag: str) -> tuple[int, int, int]:
    m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", (tag or "").strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (0, 0, 0)


def verify_option_c_atomic_update(ur: dict[str, str]) -> list[str]:
    """Enforce V25-C1 Option C atomicity & plain-English length caps strictly on release_tag >= v2.5.0."""
    if _semver_tuple(ur.get("release_tag", "")) < (2, 5, 0):
        return []
    errs: list[str] = []
    uid = ur.get("update_id", "?")
    hdr_words = len(ur.get("headline", "").split())
    imp_words = len(ur.get("decision_impact", "").split())
    rev_words = len(ur.get("new_evidence_or_revision", "").split())
    if hdr_words == 0 or hdr_words > 14:
        errs.append(f"{uid}: V25-C1 Option C headline must be 1..14 words (got {hdr_words})")
    if imp_words == 0 or imp_words > 50:
        errs.append(f"{uid}: V25-C1 Option C decision_impact must be 1..50 words (got {imp_words})")
    if rev_words == 0 or rev_words > 260:
        errs.append(f"{uid}: V25-C1 Option C new_evidence_or_revision exceeds 260-word atomic cap (got {rev_words})")
    sub_pts = re.findall(r"(?:^|[\s;.(])\((\d+)\)\s", ur.get("new_evidence_or_revision", ""))
    if sub_pts and max(int(x) for x in sub_pts) > 2:
        errs.append(f"{uid}: V25-C1 Option C atomic entry may contain at most 2 sub-points (found up to ({max(int(x) for x in sub_pts)}))")
    joined = " ".join(str(v) for v in ur.values())
    m_bad = OPTION_C_BANNED_JARGON_RE.search(joined)
    if m_bad:
        errs.append(f"{uid}: V25-C1 Option C leaked internal sibling/plan token '{m_bad.group(0)}'")
    if _semver_tuple(ur.get("release_tag", "")) >= (2, 9, 1):
        prose_cols = (
            "headline",
            "decision_impact",
            "prior_state_or_assumption",
            "new_evidence_or_revision",
            "portfolio_and_gate_consequence",
        )
        prose_txt = " ".join(ur.get(c, "") for c in prose_cols)
        inline_ids = set(re.findall(r"(?:PMID:\d+|NCT\d{8})", prose_txt))
        src_ids = {
            tok.strip()
            for tok in ur.get("primary_sources", "").split(";")
            if re.fullmatch(r"(?:PMID:\d+|NCT\d{8})", tok.strip())
        }
        missing_in_src = sorted(inline_ids - src_ids)
        orphan_in_src = sorted(src_ids - inline_ids)
        if missing_in_src:
            errs.append(f"{uid}: V291_PRIMARY_SOURCES_PARITY inline IDs absent from primary_sources: {missing_in_src}")
        if orphan_in_src:
            errs.append(f"{uid}: V291_PRIMARY_SOURCES_PARITY primary_sources IDs absent from inline prose: {orphan_in_src}")
    return errs


def verify_analysis_run_datasets_fk(
    runs: list[dict[str, str]],
    valid_ds_ids: set[str],
) -> list[str]:
    """Enforce exact datasets_manifest.csv foreign keys, formatting, and uniqueness on analysis_runs.csv datasets_used."""
    errs: list[str] = []
    for ar in runs:
        rid = str(ar.get("analysis_run_id", "")).strip() or "<missing_run_id>"
        raw = str(ar.get("datasets_used", ""))
        if not raw.strip():
            if raw != "":
                errs.append(f"Analysis run {rid} has whitespace-only datasets_used")
            continue
        seen: set[str] = set()
        for part in raw.split(";"):
            if part == "" or part != part.strip():
                errs.append(
                    f"Analysis run {rid} has malformed or padded datasets_used token '{part}' in '{raw}'"
                )
                continue
            if part not in valid_ds_ids:
                errs.append(f"Analysis run {rid} references unknown dataset_id '{part}'")
            if part in seen:
                errs.append(f"Analysis run {rid} repeats duplicate dataset_id '{part}'")
            seen.add(part)
    return errs


def verify_clinical_trials_ledger(
    rows: list[dict[str, str]],
    cite_lock: dict,
    valid_acc_ids: set[str],
) -> list[str]:
    """Enforce deterministic 1-to-1 bijection between registries/clinical_trials_ledger.csv and verified_citations_lock.json."""
    errs: list[str] = []
    if not rows:
        return ["clinical_trials_ledger.csv must contain at least 1 row"]
    if list(rows[0].keys()) != EXP_TRIALS_COLS:
        return [f"Schema header mismatch in clinical_trials_ledger.csv: {list(rows[0].keys())}"]
    lock_ncts: dict[str, dict] = cite_lock.get("ncts", {})
    got_ids = [r["nct_id"].strip() for r in rows]
    if len(got_ids) != len(set(got_ids)) or set(got_ids) != set(lock_ncts):
        errs.append(
            f"clinical_trials_ledger.csv NCT bijection failed: {len(got_ids)} rows vs {len(lock_ncts)} locked NCTs"
        )
    if got_ids != sorted(got_ids):
        errs.append("clinical_trials_ledger.csv must be sorted ascending by nct_id")
    valid_aff = valid_acc_ids | {"NONE", "PORTFOLIO_WIDE"}
    for r in rows:
        nid = r["nct_id"].strip()
        rec = lock_ncts.get(nid)
        if not rec:
            continue
        exp_brief = re.sub(r"\s+", " ", str(rec.get("brief_title") or rec.get("title") or "")).strip()
        exp_official = re.sub(r"\s+", " ", str(rec.get("official_title") or exp_brief)).strip()
        exp_status = re.sub(r"\s+", " ", str(rec.get("overall_status") or rec.get("status") or "")).strip()
        exp_res = "true" if rec.get("has_results") is True else ("false" if rec.get("has_results") is False else "")
        exp_enr = "" if rec.get("enrollment") is None else str(rec["enrollment"])
        exp_enrt = re.sub(r"\s+", " ", str(rec.get("enrollment_type") or "")).strip()
        exp_pcdt = re.sub(r"\s+", " ", str(rec.get("primary_completion_date_type") or "")).strip()
        exp_cdt = re.sub(r"\s+", " ", str(rec.get("completion_date_type") or "")).strip()
        if r["brief_title"].strip() != exp_brief:
            errs.append(f"clinical_trials_ledger.csv {nid}: brief_title drift vs verified_citations_lock.json")
        if r["official_title"].strip() != exp_official:
            errs.append(f"clinical_trials_ledger.csv {nid}: official_title drift vs verified_citations_lock.json")
        if r["overall_status"].strip() != exp_status:
            errs.append(f"clinical_trials_ledger.csv {nid}: overall_status '{r['overall_status']}' != lock '{exp_status}'")
        if r["has_results"].strip() != exp_res:
            errs.append(f"clinical_trials_ledger.csv {nid}: has_results '{r['has_results']}' != lock '{exp_res}'")
        if r["enrollment"].strip() != exp_enr:
            errs.append(f"clinical_trials_ledger.csv {nid}: enrollment '{r['enrollment']}' != lock '{exp_enr}'")
        for col_k, exp_v in (
            ("enrollment_type", exp_enrt),
            ("primary_completion_date_type", exp_pcdt),
            ("completion_date_type", exp_cdt),
        ):
            got_v = r[col_k].strip()
            if got_v not in ALLOWED_TRIAL_VALUE_TYPES:
                errs.append(f"clinical_trials_ledger.csv {nid}: invalid {col_k} '{got_v}'")
            elif got_v != exp_v:
                errs.append(f"clinical_trials_ledger.csv {nid}: {col_k} '{got_v}' != lock '{exp_v}'")
        if r["trial_role"].strip() not in ALLOWED_TRIAL_ROLES:
            errs.append(f"clinical_trials_ledger.csv {nid}: invalid trial_role '{r['trial_role']}'")
        if r["trial_role"].strip() in {"ACTIVE_PORTFOLIO_READOUT", "EXTERNAL_WATCHLIST"} and r["overall_status"].strip() not in ACTIVE_TRIAL_STATUSES:
            errs.append(
                f"clinical_trials_ledger.csv {nid}: active trial_role '{r['trial_role']}' paired with non-active status '{r['overall_status']}'"
            )
        if r["trial_role"].strip() == "ACTIVE_PORTFOLIO_READOUT" and r["indication_scope"].strip() != "ALS_CLINICAL":
            errs.append(
                f"clinical_trials_ledger.csv {nid}: ACTIVE_PORTFOLIO_READOUT must have indication_scope ALS_CLINICAL (got '{r['indication_scope']}')"
            )
        if r["indication_scope"].strip() not in ALLOWED_INDICATION_SCOPES:
            errs.append(f"clinical_trials_ledger.csv {nid}: invalid indication_scope '{r['indication_scope']}'")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["verified_as_of_date"].strip()):
            errs.append(f"clinical_trials_ledger.csv {nid}: invalid verified_as_of_date '{r['verified_as_of_date']}'")
        affs = [x.strip() for x in r["affected_eals_ids"].split(";") if x.strip()]
        if not affs or any(a not in valid_aff for a in affs):
            errs.append(f"clinical_trials_ledger.csv {nid}: invalid affected_eals_ids '{r['affected_eals_ids']}'")
    return errs
FLAGSHIP_RUN_IDS = {
    "FLAGSHIP-EALS-030", "FLAGSHIP-EALS-006", "FLAGSHIP-EALS-031", "FLAGSHIP-EALS-001",
    "FLAGSHIP-EALS-002", "FLAGSHIP-EALS-007", "FLAGSHIP-EALS-034", "FLAGSHIP-EALS-037",
}


def load_csv(name: str) -> list[dict[str, str]]:
    path = REG_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing required registry: {path}")
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        for idx, r in enumerate(rows, start=2):
            if None in r or any(v is None for v in r.values()):
                raise ValueError(f"{name} row {idx} has malformed column count.")
        return rows


TEXT_EXTS = {".csv", ".tsv", ".json", ".txt", ".md", ".bed", ".cif", ".gtf", ".vcf"}
_SHA_PATH_MEMO: dict[tuple[str, str], str] = {}
_SHA_ANCHOR_MEMO: dict[tuple[str, str], tuple[bool, str]] = {}


def clear_sha256_memo() -> None:
    """Clear per-process SHA-256 memoization tables (for unit tests mutating files in place)."""
    _SHA_PATH_MEMO.clear()
    _SHA_ANCHOR_MEMO.clear()


def sha256_path(path: Path, eol_mode: str = "raw") -> str:
    memo_key = (str(path.resolve()), eol_mode)
    cached = _SHA_PATH_MEMO.get(memo_key)
    if cached is not None:
        return cached
    if path.is_file():
        if eol_mode != "raw" and path.suffix.lower() in TEXT_EXTS:
            raw = path.read_bytes()
            lf = raw.replace(b"\r\n", b"\n")
            data = lf if eol_mode == "lf" else lf.replace(b"\n", b"\r\n")
            digest = hashlib.sha256(data).hexdigest()
            _SHA_PATH_MEMO[memo_key] = digest
            return digest
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        digest = h.hexdigest()
        _SHA_PATH_MEMO[memo_key] = digest
        return digest
    tree = hashlib.sha256()
    for fp in sorted((x for x in path.rglob("*") if x.is_file()), key=lambda x: x.relative_to(path).as_posix()):
        rel = fp.relative_to(path).as_posix()
        tree.update(f"{rel}:{sha256_path(fp, eol_mode=eol_mode)}\n".encode("utf-8"))
    digest = tree.hexdigest()
    _SHA_PATH_MEMO[memo_key] = digest
    return digest


def sha256_matches(path: Path, expected: str) -> tuple[bool, str]:
    raw_hex = sha256_path(path, "raw")
    if raw_hex == expected:
        return True, raw_hex
    if (path.is_file() and path.suffix.lower() in TEXT_EXTS) or path.is_dir():
        for em in ("crlf", "lf"):
            if sha256_path(path, em) == expected:
                return True, expected
    return False, raw_hex


def sha256_anchor(path: Path, expected: str = "") -> tuple[bool, str]:
    memo_key = (str(path.resolve()), expected)
    cached = _SHA_ANCHOR_MEMO.get(memo_key)
    if cached is not None:
        return cached
    if path.exists():
        if expected:
            _, got = sha256_matches(path, expected)
            res = (True, got)
        else:
            res = (True, sha256_path(path))
        _SHA_ANCHOR_MEMO[memo_key] = res
        return res
    gz_path = Path(str(path) + ".gz")
    if gz_path.is_file():
        h = hashlib.sha256()
        with gzip.open(gz_path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        res = (True, h.hexdigest())
        _SHA_ANCHOR_MEMO[memo_key] = res
        return res
    res = (False, "")
    _SHA_ANCHOR_MEMO[memo_key] = res
    return res


def resolve_mode(mode_arg: str) -> str:
    if mode_arg in {"full", "cached"}:
        return mode_arg
    return "full" if (CARBON_ROOT / "reports" / "candidates").is_dir() else "cached"


def verify_citations_blob(txt: str, label: str, cite_lock: dict) -> list[str]:
    errs: list[str] = []
    banned = set(cite_lock.get("banned_mismatched_ids", []))
    pmids_ok = cite_lock.get("pmids", {})
    ncts_ok = cite_lock.get("ncts", {})
    dois_ok = cite_lock.get("dois", {})
    dois_ok_ci = {str(k).lower(): v for k, v in dois_ok.items()}
    for m in sorted(set(re.findall(r"PMID:(\d{5,9})", txt))):
        tok = f"PMID:{m}"
        if tok in banned:
            errs.append(f"CITATION LOCK VIOLATION in {label}: banned/mismatched {tok}")
        elif m not in pmids_ok or not pmids_ok[m].get("title"):
            errs.append(f"CITATION LOCK VIOLATION in {label}: unverified {tok} absent from schemas/verified_citations_lock.json")
    for nct in sorted(set(re.findall(r"\b(NCT\d{8})\b", txt))):
        if nct in banned:
            errs.append(f"CITATION LOCK VIOLATION in {label}: banned/mismatched {nct}")
        elif nct not in ncts_ok or not ncts_ok[nct].get("title"):
            errs.append(f"CITATION LOCK VIOLATION in {label}: unverified {nct} absent from schemas/verified_citations_lock.json")
    for raw_doi in sorted(set(re.findall(r"(?<![A-Za-z0-9_])(10\.\d{4,9}/[A-Za-z0-9._()/:+-]+)", txt))):
        clean_d = raw_doi.rstrip(".,:)]'\"\\")
        if len(clean_d) <= 8 or clean_d.endswith("/"):
            continue
        if clean_d in banned or clean_d.lower() in {b.lower() for b in banned}:
            errs.append(f"CITATION LOCK VIOLATION in {label}: banned/mismatched DOI {clean_d}")
        else:
            drec = dois_ok.get(clean_d) or dois_ok_ci.get(clean_d.lower())
            if not drec or not drec.get("title"):
                errs.append(f"CITATION LOCK VIOLATION in {label}: unverified DOI {clean_d} absent from schemas/verified_citations_lock.json")
    return errs


def validate_citations_lock_hygiene(cite_lock: dict) -> list[str]:
    """Enforce lexicographical key ordering on pmids/dois and complete metadata on verified_via lock entries."""
    errs: list[str] = []
    pmids = cite_lock.get("pmids") or {}
    dois = cite_lock.get("dois") or {}
    p_keys = list(pmids.keys())
    d_keys = list(dois.keys())
    if p_keys != sorted(p_keys):
        errs.append("CITATIONS_LOCK_UNSORTED_PMIDS: schemas/verified_citations_lock.json['pmids'] must be sorted lexicographically")
    if d_keys != sorted(d_keys):
        errs.append("CITATIONS_LOCK_UNSORTED_DOIS: schemas/verified_citations_lock.json['dois'] must be sorted lexicographically")
    for pid, rec in pmids.items():
        if not isinstance(rec, dict) or not str(rec.get("title") or "").strip():
            errs.append(f"CITATIONS_LOCK_MISSING_TITLE: PMID:{pid} has empty title")
            continue
        if rec.get("verified_via"):
            for req_f in ("pubdate", "journal", "first_author"):
                if not str(rec.get(req_f) or "").strip():
                    errs.append(f"CITATIONS_LOCK_MISSING_{req_f.upper()}: verified_via entry PMID:{pid} missing {req_f}")
    return errs


def verify_citations_lock(mode: str) -> list[str]:
    cite_fp = CARBON_ROOT / "schemas" / "verified_citations_lock.json"
    if not cite_fp.is_file():
        return ["Missing schemas/verified_citations_lock.json"]
    try:
        cite_lock = json.loads(cite_fp.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return [f"Invalid schemas/verified_citations_lock.json: {exc}"]
    errs: list[str] = validate_citations_lock_hygiene(cite_lock)
    targets: list[Path] = sorted(REG_DIR.glob("*.csv"))
    if mode == "full":
        targets.extend([
            CARBON_ROOT / "reports" / "CARBON_ALS_FINAL_PORTFOLIO_SYNTHESIS.md",
            CARBON_ROOT / "reports" / "CARBON_ALS_INTERACTIVE_EXPLORER.html",
            *sorted((CARBON_ROOT / "reports" / "monographs").glob("*.html")),
            CARBON_ROOT / "reports" / "github_pages" / "docs" / "index.html",
            *sorted((CARBON_ROOT / "reports" / "github_pages" / "docs" / "monographs").glob("*.html")),
        ])
    else:
        targets.extend([
            CARBON_ROOT / "docs" / "index.html",
            *sorted((CARBON_ROOT / "docs" / "monographs").glob("*.html")),
        ])
    for fp in targets:
        if fp.is_file():
            errs.extend(verify_citations_blob(fp.read_text(encoding="utf-8"), fp.relative_to(CARBON_ROOT).as_posix(), cite_lock))
    return errs


def validate_dataset_files_lock_schema(lock_ds: dict, ds_ids: set[str]) -> list[str]:
    """Validate schemas/dataset_files_lock.json keys, single-file rel=='.' invariant, dir paths, and SHA-256 format."""
    errs: list[str] = []
    if set(lock_ds.keys()) != ds_ids:
        errs.append("schemas/dataset_files_lock.json dataset_id set does not match datasets_manifest.csv")
    for dsid, entry in sorted(lock_ds.items()):
        if not isinstance(entry, dict):
            errs.append(f"DATASET_FILES_LOCK_SCHEMA[{dsid}]: entry must be a JSON object")
            continue
        is_dir = bool(entry.get("is_dir"))
        files = entry.get("files") or []
        if not isinstance(files, list) or not files:
            errs.append(f"DATASET_FILES_LOCK_SCHEMA[{dsid}]: non-empty 'files' list required")
            continue
        if not is_dir:
            if len(files) != 1 or files[0].get("rel") != ".":
                errs.append(
                    f"DATASET_FILES_LOCK_SINGLE_FILE_REL[{dsid}]: is_dir=False must have exactly 1 file entry with rel='.' (got {files!r})"
                )
        else:
            for f in files:
                rel = str(f.get("rel", ""))
                if not rel or rel == "." or rel.startswith(("/", "\\", "..")) or "/../" in rel:
                    errs.append(f"DATASET_FILES_LOCK_DIR_REL[{dsid}]: invalid dir file relpath {rel!r}")
        for f in files:
            sha = str(f.get("sha256", ""))
            sz = f.get("size_bytes")
            if not re.fullmatch(r"[0-9a-f]{64}", sha):
                errs.append(f"DATASET_FILES_LOCK_SHA[{dsid}]: invalid 64-char hex sha256 {sha!r}")
            if not isinstance(sz, int) or isinstance(sz, bool) or sz < 0:
                errs.append(f"DATASET_FILES_LOCK_SIZE[{dsid}]: invalid non-negative int size_bytes {sz!r}")
    return errs


def verify_all(
    decisions_override: list[dict[str, str]] | None = None,
    evidence_override: list[dict[str, str]] | None = None,
    mode: str = "full",
) -> list[str]:
    from provenance_gates import verify_provenance_gates

    errors: list[str] = []
    datasets = load_csv("datasets_manifest.csv")
    intake = load_csv("candidate_intake_ledger.csv")
    subnodes = load_csv("subnode_dissection.csv")
    decisions = decisions_override if decisions_override is not None else load_csv("candidate_decisions.csv")
    evidence = evidence_override if evidence_override is not None else load_csv("evidence_ledger.csv")
    runs = load_csv("analysis_runs.csv")
    errors.extend(verify_provenance_gates(intake, evidence, runs))

    ds_ids = {d["dataset_id"] for d in datasets}
    lock_fp = CARBON_ROOT / "schemas" / "dataset_files_lock.json"
    lock_ds: dict = {}
    if not lock_fp.is_file():
        errors.append("Missing schemas/dataset_files_lock.json")
    else:
        try:
            lock_obj = json.loads(lock_fp.read_text(encoding="utf-8"))
            lock_ds = lock_obj.get("datasets", lock_obj)
            errors.extend(validate_dataset_files_lock_schema(lock_ds, ds_ids))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Invalid schemas/dataset_files_lock.json: {exc}")

    if decisions_override is None and evidence_override is None:
        for d in datasets:
            dsid = d["dataset_id"]
            if d.get("redistribution_tier") not in ALLOWED_REDIST_TIERS:
                errors.append(f"{dsid}: invalid redistribution_tier '{d.get('redistribution_tier')}'")
            if not d.get("canonical_fetch_url_or_instructions", "").strip():
                errors.append(f"{dsid}: missing canonical_fetch_url_or_instructions")
            p = CARBON_ROOT / d["local_relpath"]
            must_exist = (mode == "full") or (dsid in BUNDLED_DATASET_IDS)
            if not p.exists():
                if must_exist:
                    errors.append(f"Missing staged dataset path: {d['local_relpath']}")
            elif not sha256_matches(p, d["sha256"])[0]:
                lf_files = (lock_ds.get(dsid) or {}).get("files") or []
                actual_rels = sorted(x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file()) if p.is_dir() else []
                per_file_ok = (
                    p.is_dir()
                    and bool(lf_files)
                    and actual_rels == sorted(f["rel"] for f in lf_files)
                    and all(sha256_matches(p / f["rel"], f["sha256"])[0] for f in lf_files)
                )
                if not per_file_ok:
                    errors.append(f"SHA-256 mismatch on staged dataset ({'file' if p.is_file() else 'dir'}): {d['local_relpath']}")

    from _v1_2_manifest_specs import COHORT_OVERLAP_CLUSTERS
    exp_ovl_n = len(COHORT_OVERLAP_CLUSTERS)
    ovl_rows = load_csv("cohort_overlap_map.csv")
    if ovl_rows and list(ovl_rows[0].keys()) != EXP_OVERLAP_COLS:
        errors.append(f"Schema header mismatch in cohort_overlap_map.csv: {list(ovl_rows[0].keys())}")
    if len(ovl_rows) != exp_ovl_n:
        errors.append(f"cohort_overlap_map.csv must define {exp_ovl_n} overlap clusters (got {len(ovl_rows)})")
    ovl_ids = {r["overlap_group_id"] for r in ovl_rows}
    for r in ovl_rows:
        for tok in filter(None, r["datasets_involved"].split(";")):
            tok_s = tok.strip()
            if tok_s.startswith("EXT:"):
                if len(tok_s) <= 4:
                    errors.append(f"cohort_overlap_map.csv {r['overlap_group_id']} has empty EXT: reference")
                continue
            base_ds = tok_s.split(":")[0].strip()
            if base_ds not in ds_ids:
                errors.append(f"cohort_overlap_map.csv {r['overlap_group_id']} cites unknown dataset_id '{base_ds}'")

    stat_rows = load_csv("statistical_models_and_contrasts.csv")
    if stat_rows and list(stat_rows[0].keys()) != EXP_STAT_COLS:
        errors.append(f"Schema header mismatch in statistical_models_and_contrasts.csv: {list(stat_rows[0].keys())}")
    p3b_ev_rows = load_csv("phase3b_denovo_evidence.csv")
    liv_cand_rows = load_csv("living_evidence_candidates.csv")
    liv_ev_rows = load_csv("living_evidence_candidate_evidence.csv")
    if liv_cand_rows and list(liv_cand_rows[0].keys()) != EXP_LIV_CAND_COLS:
        errors.append(f"Schema header mismatch in living_evidence_candidates.csv: {list(liv_cand_rows[0].keys())}")
    if liv_ev_rows and list(liv_ev_rows[0].keys()) != EXP_LIV_EV_COLS:
        errors.append(f"Schema header mismatch in living_evidence_candidate_evidence.csv: {list(liv_ev_rows[0].keys())}")
    errors.extend(verify_provenance_gates([], liv_ev_rows, runs))
    run_ids_prelim = {ar["analysis_run_id"] for ar in runs}
    if evidence_override is None:
        exp_all_ev_ids = {e["evidence_id"] for e in evidence} | {e["evidence_id"] for e in p3b_ev_rows} | {e["evidence_id"] for e in liv_ev_rows}
        got_stat_ev_ids = [r["evidence_id"] for r in stat_rows]
        if len(got_stat_ev_ids) != len(set(got_stat_ev_ids)) or set(got_stat_ev_ids) != exp_all_ev_ids:
            errors.append(
                f"statistical_models_and_contrasts.csv evidence_id bijection failed: "
                f"{len(got_stat_ev_ids)} rows vs {len(exp_all_ev_ids)} union evidence rows"
            )
    for sr in stat_rows:
        ev_id = sr["evidence_id"]
        if sr["analysis_run_id"] not in run_ids_prelim:
            errors.append(f"{ev_id}: statistical_models_and_contrasts.csv unknown run {sr['analysis_run_id']}")
        if sr["overlap_group_id"] not in (ovl_ids | {"NONE_INDEPENDENT_OR_EXTERNAL"}):
            errors.append(f"{ev_id}: statistical_models_and_contrasts.csv unknown overlap_group_id '{sr['overlap_group_id']}'")
        if sr["anchor_type"] not in ALLOWED_ANCHOR_TYPES:
            errors.append(f"{ev_id}: invalid anchor_type '{sr['anchor_type']}'")
        if not re.fullmatch(r"[0-9a-f]{64}", sr["sha64"]):
            errors.append(f"{ev_id}: invalid 64-char sha64 '{sr['sha64']}'")
        se_val = sr["se_or_ci95"].strip()
        if se_val and (
            not re.match(r"^(?:SE|95%\s*CI|CI95)\b", se_val)
            or se_val.count("(") != se_val.count(")")
            or se_val.count("[") != se_val.count("]")
        ):
            errors.append(f"{ev_id}: malformed se_or_ci95 '{se_val}'")
        if sr["statistical_unit"] == "visium_55um_spot" and sr["n_statistical_units"] and sr["n_statistical_units"] == sr["n_unique_donors_or_participants"]:
            errors.append(f"{ev_id}: visium_55um_spot must not equate n_statistical_units with n_unique_donors_or_participants")
        if "/100" in sr["effect_estimate"] or re.search(r"liability\s*=\s*[0-9.]+\s*pct", sr["effect_estimate"], re.I):
            errors.append(f"{ev_id}: retired /100 or liability pct score leaked into statistical_models_and_contrasts.csv")
        if sr["covariate_adjusted_nominal_p"].strip():
            cov_blob = f"{sr['model_formula_or_test']} ; {sr['exact_contrast']}"
            if (
                "survival days" in sr["model_formula_or_test"].lower()
                or "z_diff" in sr["effect_metric"].lower()
                or not re.search(
                    r"\b(?:ols|cox|adjusted|adj|residualized|center|rin|gc|gc_z|age|sex|pmi|tricals|pnfh)\b", cov_blob, re.I
                )
            ):
                errors.append(f"{ev_id}: covariate_adjusted_nominal_p populated without covariate-adjusted model formula")
        if sr["multiple_testing_family"] == "NOT_APPLICABLE_NON_FREQUENTIST" and re.search(r"\bols\b", sr["model_formula_or_test"], re.I):
            errors.append(f"{ev_id}: non-frequentist row carries OLS model_formula_or_test")
        if sr["anchor_relpath"].endswith("41593_2025_2118_MOESM3_ESM.xlsx") and "survival days" in sr["model_formula_or_test"].lower():
            if sr["statistical_unit"] != "paired_ipsc_donor_line" or any(
                k in sr["exact_contrast"].lower() for k in ("deg ", "splicing", "scn8a", "pearson")
            ):
                errors.append(f"{ev_id}: copied Bye survival-screen model formula onto non-survival contrast")
        if decisions_override is None and evidence_override is None:
            found_anc, got_sha = sha256_anchor(CARBON_ROOT / sr["anchor_relpath"], sr["sha64"])
            must_have_anc = (mode == "full") or (sr["anchor_type"] in {"CACHED_API_SNAPSHOT", "DETERMINISTIC_MODEL_OUTPUT"})
            if not found_anc:
                if must_have_anc:
                    errors.append(f"{ev_id}: missing anchor_relpath '{sr['anchor_relpath']}'")
            elif got_sha != sr["sha64"]:
                errors.append(f"{ev_id}: sha64 mismatch on '{sr['anchor_relpath']}' ({got_sha[:12]} != {sr['sha64'][:12]})")
    stat_by_eid = {r["evidence_id"]: r for r in stat_rows}
    ev_by_eid = {r["evidence_id"]: r for r in evidence}
    curated_stat_guards = {
        "EV-B1-001": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-B1-011": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-B2-001": ("PUBLISHED_TRIAL_OR_GENETIC_INFERENCE", "unique_human_donor", "Tsitkov"),
        "EV-B2-004": ("PUBLISHED_TRIAL_OR_GENETIC_INFERENCE", "unique_human_donor", "Table S9"),
        "EV-B2-011": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-B2-014": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-P2-T3-004": ("PRIMARY_FREQUENTIST_RECOMPUTE", "unique_human_donor", "Pearson r"),
        "EV-B4-007": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-P4-001": ("STRUCTURAL_OR_MECHANISTIC_MODEL_PRIOR", "cryoem_structure_entry_and_gnomad_variant_set", "NMN-bound ARM-SAM"),
        "EV-P4-002": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-P4-003": ("PRIMARY_FREQUENTIST_RECOMPUTE", "in_vitro_perturbation_replicate", "ClinVar"),
        "EV-P4-004": ("STRUCTURAL_OR_MECHANISTIC_MODEL_PRIOR", "genomic_cis_variant", "AlphaGenome"),
        "EV-P4-005": ("PUBLISHED_TRIAL_OR_GENETIC_INFERENCE", "gwas_credible_set_variant", "59-variant"),
        "EV-P4-006": ("STRUCTURAL_OR_MECHANISTIC_MODEL_PRIOR", "c1q_heterotrimer_subunit_chain", "1 heterotrimer / 3 chains"),
        "EV-P4-007": ("PUBLISHED_TRIAL_OR_GENETIC_INFERENCE", "unique_human_donor", "n=189"),
        "EV-P4-008": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
        "EV-P4-009": ("PUBLISHED_TRIAL_OR_GENETIC_INFERENCE", "human_trial_or_genetic_participant", "Unadjusted 18-mo survival relative risk"),
        "EV-LIV-003": ("PRIMARY_BAYESIAN_SPLICING_RECOMPUTE", "in_vitro_perturbation_replicate", "p_d_psi_0_05_per_lsv_junction"),
    }
    for g_eid, (exp_ic, exp_unit, exp_kw) in curated_stat_guards.items():
        if g_eid in stat_by_eid:
            gsr = stat_by_eid[g_eid]
            if gsr["inference_class"] != exp_ic or gsr["statistical_unit"] != exp_unit or exp_kw not in gsr["model_formula_or_test"]:
                errors.append(f"{g_eid}: curated statistical record overwritten ({gsr['inference_class']} / {gsr['statistical_unit']} / {gsr['model_formula_or_test'][:48]})")
    for qtl_eid in ("EV-B2-001", "EV-B2-004"):
        if qtl_eid in stat_by_eid and ("Bonferroni" not in stat_by_eid[qtl_eid]["multiple_testing_family"] or "BH-FDR" in stat_by_eid[qtl_eid]["multiple_testing_family"]):
            errors.append(f"{qtl_eid}: Answer ALS QTL record must use study-adjusted Bonferroni family, not BH-FDR")
    all_majiq_eids = ("EV-B1-001", "EV-B1-011", "EV-B2-011", "EV-B2-014", "EV-B4-007", "EV-P4-002", "EV-P4-008", "EV-LIV-003")
    for maj_eid in all_majiq_eids:
        if maj_eid in stat_by_eid:
            msr = stat_by_eid[maj_eid]
            if msr["multiplicity_adjusted_p"].strip() or "1 - P(|dPSI|" in json.dumps(msr) or "1-P(|dPSI|" in json.dumps(msr):
                errors.append(f"{maj_eid}: MAJIQ Bayesian p_d_psi_0_05 output must not use 0.10 complement formula or populate frequentist multiplicity_adjusted_p")
            if msr["n_statistical_units"].strip():
                errors.append(f"{maj_eid}: PRIMARY_BAYESIAN_SPLICING_RECOMPUTE row must leave n_statistical_units blank (got '{msr['n_statistical_units']}')")
            if "p_d_psi_0_05_per_lsv_junction" not in msr["multiple_testing_family"] or "Transcriptome-wide BH-FDR" in msr["multiple_testing_family"] or "LeafCutter" in msr["multiple_testing_family"]:
                errors.append(f"{maj_eid}: MAJIQ Bayesian p_d_psi_0_05 output must use MAJIQ non-frequentist multiple_testing_family")
        if evidence_override is None and maj_eid in ev_by_eid and ev_by_eid[maj_eid]["fdr_or_adjusted_p"].strip():
            errors.append(f"{maj_eid}: MAJIQ Bayesian p_d_psi_0_05 output must be stored separately from frequentist fdr_or_adjusted_p")
    for sr in stat_rows:
        if sr["inference_class"] == "PRIMARY_BAYESIAN_SPLICING_RECOMPUTE" and sr["n_statistical_units"].strip():
            errors.append(f"{sr['evidence_id']}: PRIMARY_BAYESIAN_SPLICING_RECOMPUTE must leave n_statistical_units blank (got '{sr['n_statistical_units']}')")
    if evidence_override is None:
        if "EV-B1-001" in ev_by_eid and ("cryptic donor" in json.dumps(ev_by_eid["EV-B1-001"]).lower() or "novel_acceptor" not in json.dumps(ev_by_eid["EV-B1-001"])):
            errors.append("EV-B1-001: UNC13A MOESM11 line 983 must be classified as novel_acceptor, not cryptic donor")
        if "EV-B1-006" in ev_by_eid and ("LeafCutter" in ev_by_eid["EV-B1-006"]["notes"] or "line 4857" not in ev_by_eid["EV-B1-006"]["notes"]):
            errors.append("EV-B1-006: STMN2 exon-2a note must cite Brown 2022 MOESM11 line 4857 MAJIQ, not LeafCutter")
        if "EV-B1-011" in ev_by_eid and ("confirm 126-bp" in ev_by_eid["EV-B1-011"]["notes"] or "PMID:41174170" not in ev_by_eid["EV-B1-011"]["notes"]):
            errors.append("EV-B1-011: KCNQ2 note must credit Joseph et al. 2025 (PMID:41174170) for translated KCNQ2-DeltaE5 protein")
        if "EV-B4-007" in ev_by_eid:
            n407 = json.dumps(ev_by_eid["EV-B4-007"])
            if any(bad in n407 for bad in ("-0.431", "-0.692", "0.000485", "4.85e-4")) or "line 9820" not in n407 or "line 12022" not in n407 or "PMID:38771640" not in n407:
                errors.append("EV-B4-007: SCN8A note must cite MOESM12 line 9820 (-0.06007, padj=0.49335) & MOESM13 line 12022 (+0.10750, padj=0.99867) and Vanoye 2024 (PMID:38771640)")
        if "EV-B2-001" in ev_by_eid and ("N=261" in json.dumps(ev_by_eid["EV-B2-001"]) or "-0.2955" not in ev_by_eid["EV-B2-001"]["notes"] or "[PREPRINT]" not in ev_by_eid["EV-B2-001"]["cohort_and_stratum"]):
            errors.append("EV-B2-001: SCFD1 record must identify Tsitkov 2026 [PREPRINT], avoid pooled N=261, and report same-variant rs229143-A iMGL slopes")
        if "EV-P3A-002" in ev_by_eid and ("max_mm=0" in ev_by_eid["EV-P3A-002"]["notes"] or "95,283" not in ev_by_eid["EV-P3A-002"]["notes"]):
            errors.append("EV-P3A-002: G2E3 #1 note must report completed 1-mm off-target counts (max_mm=1, 95,283 loci) and NA 2-mm")
        if "EV-P4-007" in ev_by_eid and ("186" not in ev_by_eid["EV-P4-007"]["notes"] or "Zenodo:21471267" not in ev_by_eid["EV-P4-007"]["source_id_or_locator"]):
            errors.append("EV-P4-007: SCFD1 iMGL record must distinguish published 189/188/188 cohorts from inferred 186/185/185 fit counts and retain Zenodo:21471267 locator")
        if "EV-P4-001" in ev_by_eid and "NMN/1AD-activated" in json.dumps(ev_by_eid["EV-P4-001"]):
            errors.append("EV-P4-001: SARM1 7NAL must describe NMN-bound ARM-SAM ring from an NMN/1AD-incubated preparation")
    ds_desc_map = {d["dataset_id"]: d["description"] for d in datasets}
    if any(
        (dsid in ds_desc_map and req not in ds_desc_map[dsid])
        for dsid, req in (("DS_PDB_7ANW", "2.68A"), ("DS_PDB_7DJT", "H8L"), ("DS_PDB_4KC3", "3.27A"), ("DS_PDB_2Z0D", "1.90A"))
    ):
        errors.append("datasets_manifest.csv: PDB descriptions must match deposited resolutions/ligands (7ANW 2.68A, 7DJT VI3+H8L, 4KC3 3.27A, 2Z0D 1.90A)")
    if mode == "full" and all(k in stat_by_eid for k in all_majiq_eids):
        moesm11_fp = CARBON_ROOT / "data" / "genomics_splicing" / "tdp43_cryptic_sources" / "Brown2022_41586_2022_4436_MOESM11_ESM.csv"
        if moesm11_fp.is_file():
            with moesm11_fp.open(encoding="utf-8") as mf:
                m_rows = list(csv.DictReader(mf))
            for maj_eid, fline, exp_tok in (
                ("EV-B1-001", 983, "2.310e-19"),
                ("EV-B1-011", 4527, "4.153e-24"),
                ("EV-B2-011", 5690, "3.272e-06"),
                ("EV-B2-014", 4145, "3.256e-06"),
                ("EV-B4-007", 210, "1.95e-06"),
                ("EV-P4-002", 981, "1.822e-15"),
                ("EV-P4-008", 4145, "3.256e-06"),
            ):
                raw_fdr = float(m_rows[fline - 2]["FDR"])
                if abs(raw_fdr - float(exp_tok)) / max(raw_fdr, 1e-30) > 0.01 or exp_tok not in stat_by_eid[maj_eid]["effect_estimate"]:
                    errors.append(f"{maj_eid}: MOESM11 line {fline} FDR concordance check failed ({raw_fdr} vs {exp_tok})")
    schemas_md_fp = CARBON_ROOT / "schemas" / "SCHEMAS.md"
    if schemas_md_fp.is_file():
        sm_txt = schemas_md_fp.read_text(encoding="utf-8")
        if "public_release_manifest.json" in sm_txt or "reports/github_pages" in sm_txt or "TIER_C_DUA_OR_BASELINE" not in sm_txt:
            errors.append("schemas/SCHEMAS.md: must list 2 shipped JSON lock manifests, include TIER_C_DUA_OR_BASELINE, and omit public_release_manifest.json / reports/github_pages")
    if "EV-P4-006" in stat_by_eid and stat_by_eid["EV-P4-006"]["n_statistical_units"] != "3":
        errors.append(f"EV-P4-006: C1q c1q_heterotrimer_subunit_chain count must be 3 (got {stat_by_eid['EV-P4-006']['n_statistical_units']})")
    if "EV-P4-007" in stat_by_eid:
        r07 = stat_by_eid["EV-P4-007"]
        if r07["n_statistical_units"] != "189" or r07["n_unique_donors_or_participants"] != "189" or "genome-wide" in r07["multiple_testing_family"].lower() or "251-gene" not in r07["multiple_testing_family"]:
            errors.append(f"EV-P4-007: SCFD1 must record n=189 untreated eQTL donor count and targeted 251-gene NeuroKO screen")
    if "EV-P4-009" in stat_by_eid:
        r09 = stat_by_eid["EV-P4-009"]
        if r09["unadjusted_or_primary_nominal_p"] != "0.0760" or r09["covariate_adjusted_nominal_p"] != "0.00200" or r09["n_statistical_units"] != "478" or r09["n_unique_donors_or_participants"] != "478":
            errors.append(f"EV-P4-009: riluzole must record n=478 (236+242), unadjusted p=0.0760, and covariate-adjusted p=0.00200")

    intake_ids = {r["carbon_id"] for r in intake}
    if len(intake_ids) != len(intake):
        errors.append("Duplicate carbon_id in candidate_intake_ledger.csv")

    for r in intake:
        for dsid in filter(None, r["staged_dataset_ids"].split(";")):
            if dsid not in ds_ids:
                errors.append(f"{r['carbon_id']} references unknown dataset_id '{dsid}'")

    subnode_ids = {sn["subnode_id"] for sn in subnodes}
    for sn in subnodes:
        if sn["parent_carbon_id"] not in intake_ids:
            errors.append(f"Subnode {sn['subnode_id']} references unknown parent {sn['parent_carbon_id']}")

    ev_ids = {e["evidence_id"] for e in evidence}
    run_ids = {ar["analysis_run_id"] for ar in runs}
    errors.extend(verify_analysis_run_datasets_fk(runs, ds_ids))
    for e in evidence:
        if e["carbon_id"] not in intake_ids:
            errors.append(f"Evidence {e['evidence_id']} references unknown carbon_id {e['carbon_id']}")
        if e["analysis_run_id"] and e["analysis_run_id"] not in run_ids:
            errors.append(f"Evidence {e['evidence_id']} references unknown run {e['analysis_run_id']}")

    p2_spans: set[str] = set()
    p2_rows: list[dict[str, str]] = []
    p2_path = REG_DIR / "phase2_multiplex_intervals.csv"
    if p2_path.exists():
        p2_rows = load_csv("phase2_multiplex_intervals.csv")
        if p2_rows:
            for col in p2_rows[0]:
                if any(tok in col.lower() for tok in ("sequence", "rna_5to3", "dna_5to3", "oligomer", "aso_")):
                    errors.append(f"phase2_multiplex_intervals.csv contains banned raw sequence column '{col}'")
        for row in p2_rows:
            if row["candidate_id"] not in (intake_ids | subnode_ids):
                errors.append(f"Phase2 interval {row['interval_id']} references unknown candidate_id {row['candidate_id']}")
            if row["analysis_run_id"] not in run_ids:
                errors.append(f"Phase2 interval {row['interval_id']} references unknown run {row['analysis_run_id']}")
            s_pos, e_pos, w_len = int(row["grch38_start"]), int(row["grch38_end"]), int(row["length_bp"])
            if s_pos > e_pos or (e_pos - s_pos + 1) != w_len:
                errors.append(f"Phase2 interval {row['interval_id']} has invalid GRCh38 span ({s_pos}..{e_pos} vs {w_len})")
            p2_spans.add(f"{row['chrom']}:{row['grch38_start']}-{row['grch38_end']}({row['strand']})")

    coord_re = re.compile(r"chr[0-9XYM]+:\d+-\d+\([+-]\)")
    if p2_spans:
        for e in evidence:
            if e["evidence_id"] == "EV-P2-T1-002":
                for sp in coord_re.findall(e["effect_estimate"] + " " + e["notes"]):
                    if sp not in p2_spans:
                        errors.append(f"EV-P2-T1-002 cites interval {sp} absent from phase2_multiplex_intervals.csv")

    dec_ids = {d["carbon_id"] for d in decisions}
    if dec_ids != intake_ids:
        errors.append("candidate_decisions.csv carbon_id set does not match candidate_intake_ledger.csv 1-to-1")

    for d in decisions:
        cid = d["carbon_id"]
        if d["reanalysis_state"] not in ALLOWED_REANALYSIS:
            errors.append(f"{cid}: invalid reanalysis_state '{d['reanalysis_state']}'")
        if d["epistemic_state"] not in ALLOWED_EPISTEMIC:
            errors.append(f"{cid}: invalid epistemic_state '{d['epistemic_state']}'")
        if d["decision"] not in ALLOWED_DECISIONS:
            errors.append(f"{cid}: invalid decision '{d['decision']}'")

        # HARD EPISTEMIC ASYMMETRY INVARIANT:
        if d["decision"] == "DROP":
            if d["epistemic_state"] == "UNPROVEN_UNTESTED":
                errors.append(f"EPISTEMIC VIOLATION on {cid}: Cannot DROP an UNPROVEN_UNTESTED candidate!")
            if d["epistemic_state"] not in ALLOWED_DROP_EPISTEMIC:
                errors.append(f"EPISTEMIC VIOLATION on {cid}: DROP requires epistemic_state in {sorted(ALLOWED_DROP_EPISTEMIC)}")
            if not d["factual_justification"].strip() or not d["supporting_evidence_ids"].strip():
                errors.append(f"EPISTEMIC VIOLATION on {cid}: DROP requires factual_justification and supporting_evidence_ids")
        if d["decision"] == "RECLASSIFY_BENCHMARK_OR_BIOMARKER" and d["epistemic_state"] not in ALLOWED_BENCHMARK_EPISTEMIC:
            errors.append(f"EPISTEMIC VIOLATION on {cid}: RECLASSIFY_BENCHMARK_OR_BIOMARKER requires epistemic_state in {sorted(ALLOWED_BENCHMARK_EPISTEMIC)}")

        if d["reanalysis_state"] == "ADJUDICATED_VERIFIED":
            if d["decision"] == "PENDING" or d["epistemic_state"] == "PENDING":
                errors.append(f"{cid}: ADJUDICATED_VERIFIED cannot leave decision or epistemic_state PENDING")
            for evid in filter(None, d["supporting_evidence_ids"].split(";")):
                if evid not in ev_ids:
                    errors.append(f"{cid}: supporting_evidence_id '{evid}' missing from evidence_ledger.csv")
            if d["decision"] == "KEEP_EXPLORATORY_UNPROVEN" and not d["discriminating_next_test"].strip():
                errors.append(f"{cid}: KEEP_EXPLORATORY_UNPROVEN requires discriminating_next_test")
            if p2_spans and cid in {"C001", "C002", "C006"}:
                for sp in coord_re.findall(d["discriminating_next_test"]):
                    if sp not in p2_spans:
                        errors.append(f"{cid} discriminating_next_test cites interval {sp} absent from phase2_multiplex_intervals.csv")

        if mode == "full" and decisions_override is None and evidence_override is None:
            md_fp = CARBON_ROOT / "reports" / "candidates" / f"{cid}.md"
            if not md_fp.is_file():
                errors.append(f"Missing candidate dossier: reports/candidates/{cid}.md")
            else:
                md_txt = md_fp.read_text(encoding="utf-8")
                if "<!-- CARBON_SYNC_START -->" not in md_txt:
                    errors.append(f"reports/candidates/{cid}.md missing <!-- CARBON_SYNC_START --> block")
                if f"decision = {d['decision']}" not in md_txt or f"epistemic_state = {d['epistemic_state']}" not in md_txt:
                    errors.append(f"reports/candidates/{cid}.md out of sync with candidate_decisions.csv decision/epistemic_state")
                for evid in filter(None, d["supporting_evidence_ids"].split(";")):
                    if f"`{evid}`" not in md_txt:
                        errors.append(f"reports/candidates/{cid}.md missing supporting_evidence_id {evid}")
                if re.search(r"work/phase1_batches/batch_\d+/(evidence_ledger|subnode_dissection|candidate_decisions)\.csv", md_txt):
                    errors.append(f"reports/candidates/{cid}.md contains stale batch registry link")

    if decisions_override is None and evidence_override is None:
        from phase3_gates import RAW_OLIGO_SEQ_RE, verify_phase3a_gates
        from phase3b_gates import GAPPED_OLIGO_RE, _build_explore_exclusions, verify_phase3b_gates
        from phase4_gates import BARE_MAJIQ_FDR_RE, CAPITAL_DOLLAR_LEAK_RE, verify_phase4_gates

        excl_g, excl_d = _build_explore_exclusions(intake, subnodes)
        p3b_gd = {r["gene_or_drug"].strip() for r in load_csv("phase3b_denovo_candidates.csv")}
        liv_ids = {r["living_id"] for r in liv_cand_rows}
        liv_ev_ids = {e["evidence_id"] for e in liv_ev_rows}
        if len(liv_ids) != len(liv_cand_rows):
            errors.append("Duplicate living_id in living_evidence_candidates.csv")
        for le in liv_ev_rows:
            if le["carbon_id"] not in liv_ids or le["analysis_run_id"] not in run_ids:
                errors.append(f"Living evidence {le['evidence_id']} has invalid carbon_id/analysis_run_id")
            if BARE_MAJIQ_FDR_RE.search(" ".join(le.values())):
                errors.append(f"Living evidence {le['evidence_id']} uses bare unquoted MAJIQ FDR= after deltaPSI=")
        for lc in liv_cand_rows:
            lid, lgd = lc["living_id"], lc["gene_or_drug"].strip()
            if BARE_MAJIQ_FDR_RE.search(" ".join(lc.values())):
                errors.append(f"{lid}: living_evidence_candidates.csv uses bare unquoted MAJIQ FDR= after deltaPSI=")
            if not re.fullmatch(r"L(?:0[1-9]|[1-9]\d)", lid):
                errors.append(f"living_evidence_candidates.csv invalid living_id '{lid}'")
            if ";" in lgd or "/" in lgd or not lgd:
                errors.append(f"{lid}: non-atomic gene_or_drug '{lgd}'")
            if lgd in excl_g or lgd.lower() in excl_d or lgd in p3b_gd:
                errors.append(f"LIVING_OVERLAP VIOLATION on {lid}: '{lgd}' overlaps existing intake/subnodes/Phase 3B!")
            if lc["decision"] == "DROP":
                if lc["epistemic_state"] == "UNPROVEN_UNTESTED":
                    errors.append(f"EPISTEMIC VIOLATION on {lid}: Cannot DROP an UNPROVEN_UNTESTED living candidate!")
                if lc["epistemic_state"] not in FALSIFIED_STATES:
                    errors.append(f"EPISTEMIC VIOLATION on {lid}: DROP requires falsified epistemic_state")
            if lc["decision"] == "KEEP_EXPLORATORY_UNPROVEN" and not lc["discriminating_next_test"].strip():
                errors.append(f"{lid}: KEEP_EXPLORATORY_UNPROVEN requires discriminating_next_test")
            if lc["analysis_run_id"] not in run_ids:
                errors.append(f"{lid}: unknown analysis_run_id '{lc['analysis_run_id']}'")
            for levid in filter(None, lc["supporting_living_evidence_ids"].split(";")):
                if levid not in liv_ev_ids:
                    errors.append(f"{lid}: supporting_living_evidence_id '{levid}' missing from living_evidence_candidate_evidence.csv")

        upd_rows = load_csv("living_evidence_updates.csv")
        if not upd_rows:
            errors.append("living_evidence_updates.csv must contain at least 1 row")
        elif list(upd_rows[0].keys()) != EXP_UPDATES_COLS:
            errors.append(f"Schema header mismatch in living_evidence_updates.csv: {list(upd_rows[0].keys())}")
        acc_ids = {r["accession_id"] for r in load_csv("candidate_accessions.csv")}
        valid_aff = acc_ids | {"PORTFOLIO_WIDE"}
        valid_anc = ev_ids | {e["evidence_id"] for e in p3b_ev_rows} | liv_ev_ids | run_ids | FLAGSHIP_RUN_IDS
        seen_upd_ids: set[str] = set()
        sort_keys: list[tuple[str, str]] = []
        for ur in upd_rows:
            uid = ur["update_id"].strip()
            if not re.fullmatch(r"UPD-\d{4}-\d{2}-\d{2}-\d{2}", uid):
                errors.append(f"living_evidence_updates.csv invalid update_id '{uid}'")
            if uid in seen_upd_ids:
                errors.append(f"living_evidence_updates.csv duplicate update_id '{uid}'")
            seen_upd_ids.add(uid)
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ur["date_iso"].strip()) or not uid.startswith(f"UPD-{ur['date_iso'].strip()}-"):
                errors.append(f"{uid}: date_iso '{ur['date_iso']}' mismatch with update_id")
            sort_keys.append((ur["date_iso"].strip(), uid))
            if not re.fullmatch(r"v\d+\.\d+\.\d+", ur["release_tag"].strip()):
                errors.append(f"{uid}: release_tag must be bare semantic version vX.Y.Z (got '{ur['release_tag']}')")
            if ur["update_category"] not in ALLOWED_UPDATE_CATEGORIES:
                errors.append(f"{uid}: invalid update_category '{ur['update_category']}'")
            for col_k in EXP_UPDATES_COLS:
                if not ur[col_k].strip():
                    errors.append(f"{uid}: empty required column '{col_k}'")
            for aid in filter(None, ur["affected_ids"].split(";")):
                if aid.strip() not in valid_aff:
                    errors.append(f"{uid}: unknown affected_id '{aid}'")
            for anc_tok in filter(None, ur["verification_anchor"].split(";")):
                if anc_tok.strip() not in valid_anc:
                    errors.append(f"{uid}: unknown verification_anchor '{anc_tok}'")
            joined_txt = " ".join(ur.values())
            if RAW_OLIGO_SEQ_RE.search(joined_txt) or GAPPED_OLIGO_RE.search(joined_txt):
                errors.append(f"{uid}: biosecurity oligomer sequence guard failed in living_evidence_updates.csv")
            if CAPITAL_DOLLAR_LEAK_RE.search(joined_txt):
                errors.append(f"{uid}: financial/capital token leaked in living_evidence_updates.csv")
            if (
                "/100" in joined_txt
                or "CarbonALS" in joined_txt
                or "ExploreALS v1.0" in joined_txt
                or "ExploreALS v1.1" in joined_txt
                or re.search(r"\bwave\b", joined_txt, re.IGNORECASE)
            ):
                errors.append(f"{uid}: banned nomenclature leaked in living_evidence_updates.csv")
            errors.extend(verify_option_c_atomic_update(ur))
        if sort_keys != sorted(sort_keys, reverse=True):
            errors.append("living_evidence_updates.csv must be sorted reverse-chronologically by (date_iso, update_id)")

        cite_lock_fp = CARBON_ROOT / "schemas" / "verified_citations_lock.json"
        if cite_lock_fp.is_file():
            cite_lock_obj = json.loads(cite_lock_fp.read_text(encoding="utf-8"))
            trials_rows = load_csv("clinical_trials_ledger.csv")
            errors.extend(verify_clinical_trials_ledger(trials_rows, cite_lock_obj, acc_ids))
            for tr in trials_rows:
                tr_blob = " ".join(tr.values())
                if RAW_OLIGO_SEQ_RE.search(tr_blob) or GAPPED_OLIGO_RE.search(tr_blob):
                    errors.append(f"{tr['nct_id']}: biosecurity oligomer sequence guard failed in clinical_trials_ledger.csv")
                if CAPITAL_DOLLAR_LEAK_RE.search(tr_blob):
                    errors.append(f"{tr['nct_id']}: financial/capital token leaked in clinical_trials_ledger.csv")

        errors.extend(verify_phase3a_gates(CARBON_ROOT, p2_rows, decisions, run_ids, load_csv, mode=mode))
        errors.extend(verify_phase3b_gates(CARBON_ROOT, intake, subnodes, runs, load_csv, mode=mode))
        errors.extend(verify_phase4_gates(CARBON_ROOT, decisions, run_ids, load_csv, mode=mode))
        errors.extend(verify_citations_lock(mode=mode))
        if (CARBON_ROOT / ".agents" / "rules").is_dir() and (SCRIPTS_DIR / "lint_markdown_doc.py").is_file():
            from lint_markdown_doc import audit_agent_rule_hygiene

            errors.extend(audit_agent_rule_hygiene(CARBON_ROOT))

    return errors


def run_selftest(mode: str = "full") -> None:
    cite_lock = json.loads((CARBON_ROOT / "schemas" / "verified_citations_lock.json").read_text(encoding="utf-8"))
    errs_cite1 = verify_citations_blob("Fake citation PMID:99999999 and NCT99999999", "selftest", cite_lock)
    assert len(errs_cite1) == 2 and all("unverified" in e for e in errs_cite1), "Self-test failed to block unverified PMID/NCT!"
    errs_cite2 = verify_citations_blob("Mismatched PMID:24145411", "selftest", cite_lock)
    assert any("banned/mismatched" in e for e in errs_cite2), "Self-test failed to block banned mismatched PMID!"
    base = load_csv("candidate_decisions.csv")
    bad = [dict(r) for r in base]
    bad[0]["epistemic_state"] = "UNPROVEN_UNTESTED"
    bad[0]["decision"] = "DROP"
    errs = verify_all(decisions_override=bad, mode=mode)
    assert any("Cannot DROP an UNPROVEN_UNTESTED" in e for e in errs), "Self-test failed to block UNPROVEN DROP!"
    bad_bm_drop = [dict(r) for r in base]
    bad_bm_drop[0]["epistemic_state"] = "CANDIDATE_BIOMARKER"
    bad_bm_drop[0]["decision"] = "DROP"
    errs_bm_drop = verify_all(decisions_override=bad_bm_drop, mode=mode)
    assert any("DROP requires epistemic_state" in e for e in errs_bm_drop), "Self-test failed to block CANDIDATE_BIOMARKER DROP!"
    bad_bm_epi = [dict(r) for r in base]
    bad_bm_epi[0]["epistemic_state"] = "UNPROVEN_UNTESTED"
    bad_bm_epi[0]["decision"] = "RECLASSIFY_BENCHMARK_OR_BIOMARKER"
    errs_bm_epi = verify_all(decisions_override=bad_bm_epi, mode=mode)
    assert any("RECLASSIFY_BENCHMARK_OR_BIOMARKER requires epistemic_state" in e for e in errs_bm_epi), "Self-test failed to block invalid benchmark epistemic_state!"

    ev_base = load_csv("evidence_ledger.csv")
    if ev_base:
        bad_ev = [dict(r) for r in ev_base]
        bad_ev[0]["p_value"] = "0.05"
        bad_ev[0]["fdr_or_adjusted_p"] = "1e-10"
        errs_ev = verify_all(evidence_override=bad_ev, mode=mode)
        assert any("CONTRAST MIXING VIOLATION" in e for e in errs_ev), "Self-test failed to block p > fdr mixing!"
        bad_ev2 = [dict(r) for r in ev_base]
        bad_ev2[0]["fdr_or_adjusted_p"] = "0.99"
        errs_ev2 = verify_all(evidence_override=bad_ev2, mode=mode)
        assert any("banned placeholder" in e for e in errs_ev2), "Self-test failed to block 0.99 placeholder!"

    from phase3b_gates import verify_phase3b_gates

    p3b_base = load_csv("phase3b_denovo_candidates.csv")
    bad_p3b_epi = [dict(r) for r in p3b_base]
    bad_p3b_epi[0]["epistemic_state"] = "UNPROVEN_UNTESTED"
    bad_p3b_epi[0]["decision"] = "DROP"
    errs_p3b_epi = verify_phase3b_gates(CARBON_ROOT, load_csv("candidate_intake_ledger.csv"), load_csv("subnode_dissection.csv"), load_csv("analysis_runs.csv"), load_csv, cand_override=bad_p3b_epi, mode=mode)
    assert any("Cannot DROP an UNPROVEN_UNTESTED" in e for e in errs_p3b_epi), "Phase 3B self-test failed to block UNPROVEN DROP!"
    bad_p3b_ov = [dict(r) for r in p3b_base]
    bad_p3b_ov[0]["gene_or_drug"] = "UNC13A"
    errs_p3b_ov = verify_phase3b_gates(CARBON_ROOT, load_csv("candidate_intake_ledger.csv"), load_csv("subnode_dissection.csv"), load_csv("analysis_runs.csv"), load_csv, cand_override=bad_p3b_ov, mode=mode)
    assert any("EXPLORE_OVERLAP VIOLATION" in e for e in errs_p3b_ov), "Phase 3B self-test failed to block ExploreALS overlap!"
    bad_p3b_bundle = [dict(r) for r in p3b_base]
    bad_p3b_bundle[0]["gene_or_drug"] = "DPP6;DPP10"
    errs_p3b_bundle = verify_phase3b_gates(CARBON_ROOT, load_csv("candidate_intake_ledger.csv"), load_csv("subnode_dissection.csv"), load_csv("analysis_runs.csv"), load_csv, cand_override=bad_p3b_bundle, mode=mode)
    assert any("non-atomic gene_or_drug" in e for e in errs_p3b_bundle), "Phase 3B self-test failed to block non-atomic gene_or_drug bundle!"

    from phase4_gates import BARE_MAJIQ_FDR_RE, SITE_BAD_PDB_RE, STALE_RANK_DENOM_RE, verify_phase4_gates

    p4_base = load_csv("phase4_unified_portfolio.csv")
    bad_p4_epi = [dict(r) for r in p4_base]
    bad_p4_epi[0]["epistemic_state"] = "UNPROVEN_UNTESTED"
    bad_p4_epi[0]["decision"] = "DROP"
    errs_p4_epi = verify_phase4_gates(CARBON_ROOT, base, {r["analysis_run_id"] for r in load_csv("analysis_runs.csv")}, load_csv, port_override=bad_p4_epi, mode=mode)
    assert any("Cannot DROP an UNPROVEN_UNTESTED" in e for e in errs_p4_epi), "Phase 4 self-test failed to block UNPROVEN DROP!"
    assert re.search(r"\((EALS-\d{3}(?:\.\d+)?)\s*/\s*\1\)", "bad (EALS-053 / EALS-053) token"), "Self-test duplicate EALS regex failed!"
    assert SITE_BAD_PDB_RE.search("PDB NADS") and not SITE_BAD_PDB_RE.search("PDB 6OFB"), "Self-test bad PDB regex failed!"
    assert STALE_RANK_DENOM_RE.search("#17/61") and not STALE_RANK_DENOM_RE.search("#17/62"), "Self-test stale rank regex failed!"
    assert BARE_MAJIQ_FDR_RE.search("deltaPSI=+0.4255, FDR=6.85e-20") and not BARE_MAJIQ_FDR_RE.search("deltaPSI=+0.4255, source MAJIQ 'FDR'=6.85e-20"), "Self-test MAJIQ FDR regex failed!"
    fk_ds = {"DS_CRYPTIC", "DS_BRYCE_APA"}
    assert not verify_analysis_run_datasets_fk(
        [{"analysis_run_id": "RUN-OK", "datasets_used": "DS_CRYPTIC;DS_BRYCE_APA"}, {"analysis_run_id": "RUN-API", "datasets_used": ""}],
        fk_ds,
    ), "Self-test valid datasets_used FK fixture failed!"
    fk_bad = verify_analysis_run_datasets_fk(
        [
            {"analysis_run_id": "RUN-BAD-UNK", "datasets_used": "DS_UNREGISTERED_FAKE"},
            {"analysis_run_id": "RUN-BAD-DUP", "datasets_used": "DS_CRYPTIC;DS_CRYPTIC"},
            {"analysis_run_id": "RUN-BAD-PAD", "datasets_used": "DS_CRYPTIC;;DS_BRYCE_APA"},
        ],
        fk_ds,
    )
    assert any("unknown dataset_id 'DS_UNREGISTERED_FAKE'" in e for e in fk_bad), "Self-test failed to block unknown datasets_used!"
    assert any("duplicate dataset_id 'DS_CRYPTIC'" in e for e in fk_bad), "Self-test failed to block duplicate datasets_used!"
    assert any("malformed or padded datasets_used token" in e for e in fk_bad), "Self-test failed to block malformed datasets_used!"


def _read_cff_version(root: Path = CARBON_ROOT) -> str:
    cff_fp = root / "CITATION.cff"
    if cff_fp.is_file():
        m = re.search(r'^version:\s*"([^"]+)"', cff_fp.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    return "unknown"


def main() -> None:
    rel_ver = _read_cff_version(CARBON_ROOT)
    ap = argparse.ArgumentParser(description=f"Verify ExploreALS v{rel_ver} registries, 64-char SHA-256 anchors, & gates.")
    ap.add_argument("--mode", choices=("auto", "full", "cached"), default="auto")
    args = ap.parse_args()
    if args.mode == "cached" and (CARBON_ROOT / "reports" / "candidates").is_dir() and not (CARBON_ROOT / "docs").is_dir():
        print(
            "ERROR: --mode cached targets the standalone public repository layout (with top-level docs/ and README.md), "
            "not the CarbonALS workspace root.\n"
            "  - To verify the exported public repository in cached mode, run:\n"
            "      python reports/github_pages/scripts/verify_explore_als.py --mode cached\n"
            "  - To verify the CarbonALS workspace root, run:\n"
            "      python scripts/verify_carbon_als.py --mode full",
            file=sys.stderr,
        )
        sys.exit(2)
    eff_mode = resolve_mode(args.mode)
    clear_sha256_memo()
    errs = verify_all(mode=eff_mode)
    if errs:
        print("VERIFICATION FAILED:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    run_selftest(mode=eff_mode)
    n_ds = len(load_csv("datasets_manifest.csv"))
    n_reg = len(list(REG_DIR.glob("*.csv")))
    n_port = len(load_csv("phase4_unified_portfolio.csv"))
    n_cis = len(load_csv("phase4_unified_cis_intervals.csv"))
    stat_all = load_csv("statistical_models_and_contrasts.csv")
    n_stat = len(stat_all)
    n_uniq_anc = len({(r["anchor_relpath"], r["sha64"]) for r in stat_all})
    n_matched_local = sum(
        1 for r in stat_all if sha256_anchor(CARBON_ROOT / r["anchor_relpath"], r["sha64"]) == (True, r["sha64"])
    )
    print(
        f"PASS [{eff_mode}]: All {n_reg} registries, {n_stat}/{n_stat} recorded 64-char SHA-256 contrast digests "
        f"({n_uniq_anc} unique anchors; {n_matched_local}/{n_stat} locally byte/EOL-matched in {eff_mode} mode), "
        f"{n_ds} dataset manifest entries, {n_port}-hypothesis/{n_cis}-interval portfolio, "
        f"ExploreALS v{rel_ver} Explorer + 8 Monographs, biosecurity/provenance gates, and self-tests verified (0 errors)."
    )


if __name__ == "__main__":
    main()
