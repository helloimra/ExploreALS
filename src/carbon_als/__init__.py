"""CarbonALS shared computational biology, dataset loader, structural, allostery/PKPD, and verification library."""
from __future__ import annotations

import importlib
from types import ModuleType

__version__ = "0.6.4"
__all__ = [
    "accessions",
    "allostery_pkpd",
    "alphagenome_polarity",
    "fastq_forensics",
    "finemapping",
    "gtf_splice_index",
    "io_guards",
    "loaders",
    "medchem",
    "mmcif_parser",
    "offtarget_scanner",
    "public_apis",
    "release_guards",
    "skill_cli",
    "splice_design",
    "stats_utils",
]


def __getattr__(name: str) -> ModuleType:
    """PEP 562 lazy submodule loader so lightweight modules (e.g. alphagenome_polarity) import cleanly without statsmodels/pandas."""
    if name in __all__:
        mod = importlib.import_module(f".{name}", __name__)
        globals()[name] = mod
        return mod
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
