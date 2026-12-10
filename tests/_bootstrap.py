"""Canonical bootstrap, path wiring, and tagged-skip helpers for ExploreALS / CarbonALS tests."""

from __future__ import annotations

import csv
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
SCRIPTS = ROOT / "scripts"
FLAGSHIP_DIR = ROOT / "pipelines" / "flagship"
PHASE4_SCRIPTS_DIR = ROOT / "work" / "phase4_final_synthesis" / "scripts"


def ensure_paths() -> None:
    """Ensure canonical import order so discovery works identically from any working directory."""
    for p in (PHASE4_SCRIPTS_DIR, FLAGSHIP_DIR, SCRIPTS, SRC, ROOT):
        sp = str(p)
        if p.is_dir() and sp not in sys.path:
            sys.path.insert(0, sp)


ensure_paths()

IS_PUBLIC_EXPORT = (ROOT / "docs" / "index.html").is_file() and not (ROOT / "reports" / "candidates").is_dir()
HAS_RDKIT = importlib.util.find_spec("rdkit") is not None
HAS_H5PY = importlib.util.find_spec("h5py") is not None
HAS_NODE = shutil.which("node") is not None
HAS_PACK_C_MANIFEST = (ROOT / "data" / "expansion_2026_11" / "EXPANSION_MANIFEST_2026_11.csv").is_file()


def has_ds(dataset_id: str) -> bool:
    """Return True iff the staged dataset path resolves and exists on disk."""
    from carbon_als.loaders import resolve_dataset_path

    try:
        return resolve_dataset_path(dataset_id, verify_hash=False).exists()
    except (FileNotFoundError, KeyError):
        return False


def has_workspace_script(script_name: str) -> bool:
    """Return True iff a local workspace-only script exists under scripts/."""
    return (SCRIPTS / script_name).is_file()


def skip_unless_tag(condition: bool, tag: str, reason: str) -> Callable[[Any], Any]:
    """unittest.skipUnless wrapper stamping a machine-parseable [TAG:<tag>] prefix for skip-allowlist audits."""
    return unittest.skipUnless(condition, f"[TAG:{tag}] {reason}")


def load_csv(filename: str) -> list[dict[str, str]]:
    """Load a UTF-8 registry CSV from ROOT/registries/."""
    with (ROOT / "registries" / filename).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))
