"""Archive-aware biosecurity & host-sanitization gate for the exported ExploreALS v1.2 repository.

Scans every text file AND decompresses `.gz` / `.tar.*` streams in-memory inside the target export
directory (default: `reports/github_pages`) to block:
  1. Host paths, usernames, or internal CLI directories (Windows drive-letter paths, POSIX home dirs, dot-gemini / dot-claude).
  2. API keys / secret tokens (`AIza...`, `sk-...`, `ghp_...`, `ALPHAGENOME_API_KEY=<val>`).
  3. Synthetic antisense oligomer sequence disclosures (any `aso_seq` / `oligo_seq` / `antisense_seq` key or
     standalone chemical-modification-annotated oligomer literal).
"""
from __future__ import annotations

import argparse
import gzip
import io
import re
import tarfile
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
    r"sk-[0-9A-Za-z\-_]{24,}|(?:SYNAPSE_AUTH_TOKEN|ALPHAGENOME_API_KEY)\s*=\s*['\"]?[A-Za-z0-9._\-]{16,})"
)
OLIGO_KEY_RE = re.compile(
    r'"(?:aso_sequence|oligo_sequence|oligomer_sequence|antisense_sequence|spacer_sequence|dna_plus_5to3)"\s*:\s*"[ACGTUacgtu]{15,}"'
)
MODIFIED_ASO_RE = re.compile(r"(?:\+[ACGTU]|\b(?:mA|mC|mG|mU|moeA|moeC|moeG|moeT)\*){8,}")
RAW_OLIGO_SEQ_RE = re.compile(r"(?<![A-Za-z0-9_])[ACGTU]{15,}(?![A-Za-z0-9_])", re.IGNORECASE)
GAPPED_OLIGO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:[ACGTU][\s\-_:|,;/\\]+){14,}[ACGTU](?![A-Za-z0-9_])", re.IGNORECASE)
PRIVATE_REVIEW_FOLDER_RE = re.compile(r"\bExploreALS-(?:audit|whitespace|review)-\d{4}-\d{2}-\d{2}\b", re.IGNORECASE)

TEXT_EXTS = {".py", ".md", ".csv", ".tsv", ".json", ".html", ".js", ".css", ".toml", ".lock", ".cff", ".txt", ".bed", ""}
PROSE_OR_DOC_PREFIXES = ("docs/", "registries/", "pipelines/flagship/", "README.md", "CITATION.cff", "LICENSE")
LF_REQUIRED_PREFIXES = (
    "docs/", "registries/", "schemas/", "src/", "scripts/", "tests/", "pipelines/",
    "README.md", "CITATION.cff", "LICENSE", "pyproject.toml", "uv.lock",
)
FORBIDDEN_LOCAL_TEST_PREFIXES = ("tests/workspace/", "tests/integration/")
LF_REQUIRED_WORK_RE = re.compile(
    r"^work/[^/]+/scripts/.*\.py$|^work/phase(?:3a_execution_safety|3b_denovo_discovery|4_final_synthesis)/outputs/run_p(?:3a_003|3b_003|4_001)_.*\.json$"
)
FORBIDDEN_WORK_BIN_EXTS = frozenset({".xlsx", ".xls", ".docx", ".pptx", ".pdf", ".npz", ".h5ad", ".xml", ".parquet", ".feather"})
EXPLORATORY_WORK_DIR_RE = re.compile(r"^work/phase(?:[5-9]|\d{2,})_")
MAX_PUBLIC_FILE_BYTES = 10_000_000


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


def audit_directory(target_dir: Path) -> list[str]:
    errors: list[str] = []
    if not target_dir.is_dir():
        return [f"Target directory missing: {target_dir}"]
    for p in sorted(target_dir.rglob("*")):
        # Skip VCS metadata and gitignored local environments/caches (never published).
        if not p.is_file() or {".git", ".venv", "__pycache__"} & set(p.relative_to(target_dir).parts):
            continue
        rel = p.relative_to(target_dir).as_posix()
        name_low = p.name.lower()
        if EXPLORATORY_WORK_DIR_RE.match(rel):
            errors.append(f"[EXPLORATORY_WORK_LEAK] {rel}: exploratory phase5+ workspace must not be exported to public repo")
            continue
        if rel.startswith(FORBIDDEN_LOCAL_TEST_PREFIXES):
            errors.append(f"[FORBIDDEN_LOCAL_TEST_EXPORT] {rel}: workspace/integration test directory must not be exported to public repo")
            continue
        if rel.startswith("work/") and p.suffix.lower() in FORBIDDEN_WORK_BIN_EXTS:
            errors.append(f"[FORBIDDEN_WORK_BINARY] {rel}: forbidden binary/publisher-supplement extension in public work/")
        if not name_low.endswith((".tar.gz", ".tgz")) and p.stat().st_size > MAX_PUBLIC_FILE_BYTES:
            errors.append(f"[FILE_SIZE_BLOAT] {rel}: {p.stat().st_size / 1e6:.2f} MB exceeds {MAX_PUBLIC_FILE_BYTES / 1e6:.0f} MB public-repo limit")
        if name_low.endswith((".tar.gz", ".tgz")):
            with tarfile.open(p, "r:*") as tf:
                for mem in tf.getmembers():
                    msuf = Path(mem.name).suffix.lower()
                    if mem.isfile() and (msuf in TEXT_EXTS or mem.name.lower().endswith((".txt.gz", ".tsv.gz", ".csv.gz"))):
                        fobj = tf.extractfile(mem)
                        if fobj:
                            raw_m = fobj.read()
                            if mem.name.lower().endswith(".gz"):
                                raw_m = gzip.decompress(raw_m)
                            _scan_text_blob(f"{rel}::{mem.name}", raw_m.decode("utf-8", errors="ignore"), errors)
        elif name_low.endswith(".gz"):
            raw = gzip.decompress(p.read_bytes())
            if name_low.endswith(".tar.gz"):
                with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
                    for mem in tf.getmembers():
                        if mem.isfile() and (fobj := tf.extractfile(mem)):
                            _scan_text_blob(f"{rel}::{mem.name}", fobj.read().decode("utf-8", errors="ignore"), errors)
            else:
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
    assert len(errs) == 3, f"Sanitization self-test failed: {errs}"
    clean: list[str] = []
    _scan_text_blob("selftest_protein_ok", "Hepatic:\\n\\n* MAGAGAGAGAGAGAGAGAGA protein", clean)
    assert not clean, f"False positive on benign protein/Hepatic newline: {clean}"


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
