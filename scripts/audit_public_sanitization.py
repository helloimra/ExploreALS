"""Archive-aware biosecurity & host-sanitization gate for the exported ExploreALS public repository.

Scans every text file AND decompresses `.gz` / `.tar.*` streams in-memory inside the target export
directory (default: `reports/github_pages`) to block:
  1. Host paths, usernames, or internal CLI directories (Windows drive-letter paths, POSIX home dirs, dot-gemini / dot-claude).
  2. API keys / secret tokens (`AIza...`, `sk-...`, `ghp_...`, `ALPHAGENOME_API_KEY=<val>`).
  3. Synthetic antisense oligomer sequence disclosures (any `aso_seq` / `oligo_seq` / `antisense_seq` key or
     standalone chemical-modification-annotated oligomer literal).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import re
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HOST_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[/\\]+Users[/\\]+|(?<!https:)(?<!http:)/Users/[A-Za-z0-9._-]+/|"
    r"(?<![A-Za-z0-9_.:/-])/home/(?!about/)[A-Za-z0-9._-]+/|"
    r"\.gemini[/\\]|\.claude[/\\]|"
    r"(?<![A-Za-z0-9_.:/-])[cC]:[/\\]+(?:Windows|Temp|Documents|Projects|Antigravity))"
)
SECRET_TOKEN_RE = re.compile(
    r"(?:AIza[0-9A-Za-z\-_]{30,}|ghp_[0-9A-Za-z]{30,}|github_pat_[0-9A-Za-z_]{24,}|"
    r"sk-[0-9A-Za-z\-_]{24,}|"
    r"(?:SYNAPSE_AUTH_TOKEN|ALPHAGENOME_API_KEY)\s*=\s*['\"]?[A-Za-z0-9._\-]{16,}|"
    r"\bauthtoken\s*=\s*['\"]?eyJ[A-Za-z0-9._\-]{20,}|"
    r"\beyJ0eXAiOiJKV1QiLCJhbGci[A-Za-z0-9._\-]{20,})"
)
FORBIDDEN_AF3_PATH_RE = re.compile(
    r"(?:^|/)(?:af3_returned|alphafold3_returned)/|"
    r"(?:^|/)fold_af3_.*(?:\.cif|_summary_confidences_\d+\.json|_full_data_\d+\.json)$",
    re.IGNORECASE,
)
FORBIDDEN_SYNAPSE_PATH_RE = re.compile(
    r"(?:^|/)(?:synapse_wingo_fujita|synapse_22c)/|(?:^|/).*(?:syn52363777|syn64600176).*\.(?:tsv|csv|txt|gz|rds|xlsx|parquet)$",
    re.IGNORECASE,
)
FORBIDDEN_NONCOMM_PATH_RE = re.compile(
    r"(?:^|/)(?:zenodo_18931240_zfhx3|shibata2026_setd5|figshare_29628653|p27b_fulltexts|p27_noncomm)/|"
    r"(?:^|/).*(?:42003_2026_11466_MOESM3_ESM|figshare[_-]?29628653|29628653\.v\d+|oneill2025_mmc2|Tam2019_mmc2|Zhang2026_Spatial_MOESM8).*\.(?:xlsx|xls|csv|tsv|pdf|zip|gz|xml)$",
    re.IGNORECASE,
)
NONCOMM_LICENSE_RE = re.compile(r"BY-NC|NC-ND|non-?commercial|unspecified", re.IGNORECASE)
AF3_NONCOMMERCIAL_PAYLOAD_RE = re.compile(
    r'(?:"token_chain_ids"\s*:\s*\[.*"pae"\s*:\s*\[|data_fold_af3_|_ma_model_list.*AlphaFold\s*3)',
    re.IGNORECASE | re.DOTALL,
)
OLIGO_KEY_RE = re.compile(
    r'"(?:aso_sequence|oligo_sequence|oligomer_sequence|antisense_sequence|spacer_sequence|dna_plus_5to3)"\s*:\s*"[ACGTUacgtu]{15,}"'
)
MODIFIED_ASO_RE = re.compile(r"(?:\+[ACGTU]|\b(?:mA|mC|mG|mU|moeA|moeC|moeG|moeT)\*){8,}")
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)
GAPPED_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:[ACGTU][\s\-_:|,;/\\]+){14,}[ACGTU](?![A-Za-z0-9_])", re.IGNORECASE)
PRIVATE_REVIEW_FOLDER_RE = re.compile(r"\bExploreALS-(?:audit|whitespace|review)-\d{4}-\d{2}-\d{2}\b", re.IGNORECASE)
AF_KINOME_CC_BY_NC_LEAK_RE = re.compile(
    r"(?:alphafold_kinome_license|NON_COMMERCIAL_PRIVATE_EXPLORATORY_ONLY|"
    r"AlphaFold Kinome data,\s*which are available under.*NonCommercial|"
    r'"kinase_model_entity_id"\s*:|"site_prediction_confidence"\s*:|'
    r'"kinase_accession"\s*:|"af_kinome_tbk1_score"\s*:|"af_top5_kinases"\s*:|'
    r"https?://alphafold\.ebi\.ac\.uk/api/kinase-)",
    re.IGNORECASE | re.DOTALL,
)
AF_KINOME_SCAN_EXEMPT_EXACT = frozenset({
    "src/carbon_als/public_apis.py",
    "scripts/audit_public_sanitization.py",
    "LICENSE-DATA.md",
})

TEXT_EXTS = {
    ".py", ".md", ".csv", ".tsv", ".json", ".jsonl", ".ndjson", ".yaml", ".yml",
    ".html", ".js", ".css", ".toml", ".lock", ".cff", ".txt", ".bed", "",
}
PROSE_OR_DOC_PREFIXES = ("docs/", "registries/", "pipelines/flagship/", "README.md", "CITATION.cff", "LICENSE")
LF_REQUIRED_PREFIXES = (
    "docs/", "registries/", "schemas/", "src/", "scripts/", "tests/", "pipelines/",
    "README.md", "CITATION.cff", "LICENSE", "pyproject.toml", "uv.lock",
)
FORBIDDEN_LOCAL_TEST_PREFIXES = ("tests/workspace/", "tests/integration/")
LF_REQUIRED_WORK_RE = re.compile(
    r"^work/[^/]+/scripts/.*\.py$|^work/phase(?:3a_execution_safety|3b_denovo_discovery|4_final_synthesis)/outputs/run_p(?:3a_003|3b_003|4_0(?:01|0[6-9]|[1-9]\d))_.*\.json$"
)
FORBIDDEN_WORK_BIN_EXTS = frozenset({".xlsx", ".xls", ".docx", ".pptx", ".pdf", ".npz", ".h5ad", ".xml", ".parquet", ".feather"})
CANONICAL_PUBLIC_WORK_DIRS = frozenset({
    "phase1_batches",
    "phase2",
    "phase3a_execution_safety",
    "phase3b_denovo_discovery",
    "phase4_final_synthesis",
})
MAX_PUBLIC_FILE_BYTES = 10_000_000


def _is_noncanonical_work_path(rel: str) -> bool:
    """Return True if a public-repo relative path under work/ falls outside CANONICAL_PUBLIC_WORK_DIRS."""
    parts = Path(rel).parts
    return len(parts) >= 2 and parts[0] == "work" and parts[1] not in CANONICAL_PUBLIC_WORK_DIRS


def _is_af_kinome_exempt(inner_label: str) -> bool:
    norm = inner_label.lstrip("./")
    if norm in AF_KINOME_SCAN_EXEMPT_EXACT:
        return True
    return norm.startswith("tests/unit/") and norm.endswith(".py")


def _scan_text_blob(label: str, text: str, errors: list[str]) -> None:
    m_host = HOST_PATH_RE.search(text)
    if m_host:
        errors.append(f"[HOST_PATH_LEAK] {label}: matched {m_host.group(0)!r}")
    m_prv = PRIVATE_REVIEW_FOLDER_RE.search(text)
    if m_prv:
        errors.append(f"[PRIVATE_FOLDER_SLUG_LEAK] {label}: matched {m_prv.group(0)!r}")
    m_sec = SECRET_TOKEN_RE.search(text)
    if m_sec:
        errors.append(f"[SECRET_LEAK] {label}: matched secret token pattern")
    m_oli = OLIGO_KEY_RE.search(text)
    if m_oli:
        errors.append(f"[BIOSECURITY_OLIGO_KEY] {label}: serialized raw nucleotide sequence key")
    m_mod = MODIFIED_ASO_RE.search(text)
    if m_mod:
        errors.append(f"[BIOSECURITY_MOD_ASO] {label}: synthesis-ready modified oligomer notation")
    if label.startswith(PROSE_OR_DOC_PREFIXES):
        if RAW_OLIGO_SEQ_RE.search(text) or GAPPED_OLIGO_RE.search(text):
            errors.append(f"[BIOSECURITY_RAW_OLIGO] {label}: >=15-nt raw or gapped nucleotide sequence")
    inner_label = label.split("::", 1)[-1]
    if not _is_af_kinome_exempt(inner_label):
        if AF_KINOME_CC_BY_NC_LEAK_RE.search(text):
            errors.append(
                f"[CC_BY_NC_AF_KINOME_LEAK] {label}: raw non-commercial AlphaFold Kinome payload/URL must not be re-hosted in public export"
            )
        if AF3_NONCOMMERCIAL_PAYLOAD_RE.search(text):
            errors.append(
                f"[NONCOMMERCIAL_AF3_PAYLOAD_LEAK] {label}: raw non-commercial AlphaFold 3 .cif/PAE payload must not be re-hosted in public export"
            )


def _should_scan_archive_member(member_name: str) -> bool:
    low = member_name.lower()
    if low.endswith(".gz"):
        base_suf = Path(low[:-3]).suffix
        return base_suf in TEXT_EXTS
    return Path(low).suffix in TEXT_EXTS


def _load_noncommercial_manifest_guards(target_dir: Path) -> tuple[set[str], set[str]]:
    """Return (relpath_prefixes, leaf_filenames) for non-commercial/unspecified Tier B datasets in datasets_manifest.csv."""
    prefixes: set[str] = set()
    leaf_files: set[str] = set()
    for mf in (target_dir / "registries" / "datasets_manifest.csv", ROOT / "registries" / "datasets_manifest.csv"):
        if not mf.is_file():
            continue
        with mf.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                tier = str(row.get("redistribution_tier") or "").strip().upper()
                lic = str(row.get("license_or_access") or "").strip()
                loc = str(row.get("local_relpath") or "").strip().replace("\\", "/").lstrip("./")
                if not loc or tier == "TIER_A_BUNDLED":
                    continue
                if NONCOMM_LICENSE_RE.search(lic):
                    prefixes.add(loc.rstrip("/").lower())
                    leaf = Path(loc).name.lower()
                    if "." in leaf:
                        leaf_files.add(leaf)
        break
    return prefixes, leaf_files


def audit_directory(target_dir: Path) -> list[str]:
    errors: list[str] = []
    if not target_dir.is_dir():
        return [f"Target directory missing: {target_dir}"]
    nc_prefixes, nc_leaves = _load_noncommercial_manifest_guards(target_dir)
    for p in sorted(target_dir.rglob("*")):
        # Skip VCS metadata and gitignored local environments/caches (never published).
        if not p.is_file() or {".git", ".venv", "__pycache__"} & set(p.relative_to(target_dir).parts):
            continue
        rel = p.relative_to(target_dir).as_posix()
        rel_low = rel.lower()
        name_low = p.name.lower()
        if name_low == ".synapseconfig":
            errors.append(f"[SECRET_CONFIG_LEAK] {rel}: .synapseConfig credential file must never be exported to public repo")
            continue
        if FORBIDDEN_AF3_PATH_RE.search(rel):
            errors.append(f"[NONCOMMERCIAL_AF3_EXPORT] {rel}: non-commercial AlphaFold 3 returned .cif/PAE archive must not be exported to public repo")
            continue
        if FORBIDDEN_SYNAPSE_PATH_RE.search(rel):
            errors.append(f"[RESTRICTED_SYNAPSE_EXPORT] {rel}: Terms-of-Use Synapse raw dataset file must not be exported to public repo")
            continue
        if FORBIDDEN_NONCOMM_PATH_RE.search(rel) or any(
            rel_low == pref or rel_low.startswith(pref + "/") for pref in nc_prefixes
        ) or name_low in nc_leaves:
            errors.append(f"[NONCOMMERCIAL_THIRD_PARTY_EXPORT] {rel}: non-commercial or unspecified-license third-party raw file must not be redistributed in public repo")
            continue
        if _is_noncanonical_work_path(rel):
            errors.append(f"[EXPLORATORY_WORK_LEAK] {rel}: non-canonical work/ directory outside CANONICAL_PUBLIC_WORK_DIRS must not be exported to public repo")
            continue
        if rel.startswith(FORBIDDEN_LOCAL_TEST_PREFIXES):
            errors.append(f"[FORBIDDEN_LOCAL_TEST_EXPORT] {rel}: workspace/integration test directory must not be exported to public repo")
            continue
        if rel.startswith("work/") and p.suffix.lower() in FORBIDDEN_WORK_BIN_EXTS:
            errors.append(f"[FORBIDDEN_WORK_BINARY] {rel}: forbidden binary/publisher-supplement extension in public work/")
        if not name_low.endswith((".tar.gz", ".tgz")) and p.stat().st_size > MAX_PUBLIC_FILE_BYTES:
            errors.append(f"[FILE_SIZE_BLOAT] {rel}: {p.stat().st_size / 1e6:.2f} MB exceeds {MAX_PUBLIC_FILE_BYTES / 1e6:.0f} MB public-repo limit")
        if name_low.endswith((".tar.gz", ".tgz", ".tar", ".tar.xz", ".tar.bz2")):
            with tarfile.open(p, "r:*") as tf:
                for mem in tf.getmembers():
                    if mem.isfile() and _should_scan_archive_member(mem.name):
                        fobj = tf.extractfile(mem)
                        if fobj:
                            raw_m = fobj.read()
                            if mem.name.lower().endswith(".gz"):
                                raw_m = gzip.decompress(raw_m)
                            _scan_text_blob(f"{rel}::{mem.name}", raw_m.decode("utf-8", errors="ignore"), errors)
        elif name_low.endswith(".zip"):
            with zipfile.ZipFile(p, "r") as zf:
                for zinfo in zf.infolist():
                    if not zinfo.is_dir() and _should_scan_archive_member(zinfo.filename):
                        raw_m = zf.read(zinfo)
                        if zinfo.filename.lower().endswith(".gz"):
                            raw_m = gzip.decompress(raw_m)
                        _scan_text_blob(f"{rel}::{zinfo.filename}", raw_m.decode("utf-8", errors="ignore"), errors)
        elif name_low.endswith(".gz"):
            raw = gzip.decompress(p.read_bytes())
            _scan_text_blob(rel, raw.decode("utf-8", errors="ignore"), errors)
        elif p.suffix.lower() in TEXT_EXTS or p.name in {".gitignore", ".python-version", "LICENSE"}:
            raw_bytes = p.read_bytes()
            if (rel.startswith(LF_REQUIRED_PREFIXES) or LF_REQUIRED_WORK_RE.match(rel)) and b"\r\n" in raw_bytes:
                errors.append(f"[CRLF_EOL_DRIFT] {rel}: exported public text file contains Windows CRLF bytes (require LF)")
            _scan_text_blob(rel, raw_bytes.decode("utf-8", errors="ignore"), errors)
    return errors


def _run_selftest() -> None:
    errs: list[str] = []
    fake_win = "C" + ":" + "\\\\" + "Users" + "\\\\" + "dev_box"
    _scan_text_blob("selftest_host", f"path = '{fake_win}'", errs)
    _scan_text_blob("selftest_oligo", '{"aso_sequence": "' + ("ACGT" * 5) + '"}', errs)
    _scan_text_blob("selftest_priv_slug", "reproducing ExploreALS-" + "whitespace-2026-12-12", errs)
    _scan_text_blob("cache/selftest_afkinome.json", '{"alphafold_kinome_license": "CC BY-NC 4.0"}', errs)
    _scan_text_blob(
        "cache/selftest_afkinome_sorted.json",
        '{"kinase_model_entity_id": "AF-Q9UHD2-F1", "pad": "' + ("x" * 5000) + '", "site_prediction_confidence": 2.3}',
        errs,
    )
    _scan_text_blob("releases/explore.tar.gz::cache/site_Q9UHD2.json", '{"site_prediction_confidence": 1.5}', errs)
    _scan_text_blob("pipelines/flagship/selftest.py", 'URL = "https://alphafold.ebi.ac.uk/api/kinase-annotations/Q9UHD2"', errs)
    _scan_text_blob("LICENSE-DATA.md_backup.json", '{"kinase_accession": "Q9UHD2"}', errs)
    _scan_text_blob("tests/unit/leaked_cache.json", '{"af_kinome_tbk1_score": 0.51}', errs)
    fake_jwt = "eyJ0eXAi" + "OiJKV1Qi" + "LCJhbGci" + "OiJIUzI1NiJ9.payload.sig"
    _scan_text_blob("selftest_synapse_pat", f"[authentication]\nauthtoken = {fake_jwt}", errs)
    _scan_text_blob("work/cache/fold_af3_01.cif", ("data_" + "fold_af3_22c_02") + "\n_entry.id FOLD_AF3_22C_02", errs)
    _scan_text_blob("work/cache/pae.json", '{"token_' + 'chain_ids": ["A", "B"], "pae": [[0.1, 1.2]]}', errs)
    assert len(errs) == 12, f"Sanitization self-test failed: {errs}"
    assert FORBIDDEN_AF3_PATH_RE.search("work/phase4_final_synthesis/cache/af3_returned/fold_af3_01_model_0.cif"), "Must block af3_returned/ path"
    assert FORBIDDEN_AF3_PATH_RE.search("cache/fold_af3_22c_02_summary_confidences_0.json"), "Must block AF3 summary_confidences JSON"
    assert FORBIDDEN_SYNAPSE_PATH_RE.search("cache/synapse_wingo_fujita/Wingo_NHW.tsv.gz"), "Must block synapse_wingo_fujita path"
    assert FORBIDDEN_SYNAPSE_PATH_RE.search("data/syn52363777_fujita_mic.tsv.gz"), "Must block raw syn52363777 file"
    assert FORBIDDEN_NONCOMM_PATH_RE.search("data/expansion_2026_12_p27/zenodo_18931240_zfhx3/table.tsv"), "Must block non-commercial Zenodo ZFHX3 archive"
    assert FORBIDDEN_NONCOMM_PATH_RE.search("data/figshare_29628653/wald.csv"), "Must block unspecified-license Takeuchi Figshare CSV"
    assert FORBIDDEN_NONCOMM_PATH_RE.search("cache/42003_2026_11466_MOESM3_ESM.xlsx"), "Must block CC BY-NC-ND Shibata ESM"
    assert not FORBIDDEN_NONCOMM_PATH_RE.search("work/phase4_final_synthesis/outputs/run_p4_050_v2192_bucket1b_noncommercial_eval.json"), "Must allow derived summary JSON"
    assert not FORBIDDEN_AF3_PATH_RE.search("work/phase4_final_synthesis/cache/nov2026_retrospective/pdb_00004kc3.cif"), "Must allow CC0 RCSB PDB .cif"
    assert _should_scan_archive_member("cache/site_Q9UHD2.json.gz"), "Must scan .json.gz archive members"
    assert _is_noncanonical_work_path("work/.private_cc_by_nc_cache/site.json"), "Must block private CC BY-NC cache"
    assert _is_noncanonical_work_path("work/phase20a_exploratory/cache/x.json"), "Must block non-canonical phase5+ dirs"
    assert _is_noncanonical_work_path("work/private_scratch/notes.md"), "Must block arbitrary private work/ dirs"
    assert not _is_noncanonical_work_path("work/phase4_final_synthesis/outputs/run_p4_001_unified_portfolio.json"), "Must allow canonical work/ dir"
    clean: list[str] = []
    _scan_text_blob("selftest_protein_ok", "Hepatic:\\n\\n* MAGAGAGAGAGAGAGAGAGA protein", clean)
    _scan_text_blob("src/carbon_als/public_apis.py", 'ALPHAFOLD_KINOME_LICENSE_TAG = "CC BY-NC 4.0"', clean)
    _scan_text_blob("LICENSE-DATA.md", "EMBL-EBI / Google DeepMind AlphaFold Kinome CC BY-NC 4.0 notice", clean)
    _scan_text_blob("releases/pkg.tar.gz::./LICENSE-DATA.md", "EMBL-EBI / Google DeepMind AlphaFold Kinome CC BY-NC 4.0 notice", clean)
    assert not clean, f"False positive on benign protein/Hepatic newline or exempt file: {clean}"


def main() -> None:
    _run_selftest()
    default_target = ROOT / "reports" / "github_pages" if (ROOT / "reports" / "github_pages").is_dir() else ROOT
    ap = argparse.ArgumentParser(description="Audit exported public repository for host leaks & oligomer strings.")
    ap.add_argument("--target", default=str(default_target), help="Directory to scan.")
    args = ap.parse_args()
    target = Path(args.target).resolve()
    errs = audit_directory(target)
    if errs:
        for e in errs[:30]:
            print("ERROR:", e)
        raise SystemExit(f"FAIL: {len(errs)} sanitization error(s) in {target}")
    print(f"PASS: Sanitization & biosecurity audit clean across {target} (0 host leaks, 0 secrets, 0 oligo sequences).")


if __name__ == "__main__":
    main()
