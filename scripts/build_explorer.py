"""Public CLI entrypoint for building the zero-CDN ExploreALS v2.8 interactive Explorer and 8 Monographs."""
from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RENDER_SCRIPT = ROOT / "work" / "phase4_final_synthesis" / "scripts" / "02_render_phase4_synthesis.py"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description="Build the zero-CDN ExploreALS interactive Explorer (docs/index.html) and 8 standalone Flagship Monographs."
    )
    ap.add_argument(
        "--public-docs-only",
        action="store_true",
        help="Rebuild only docs/ inside a standalone public checkout (auto-enabled when reports/ does not exist).",
    )
    args = ap.parse_args(argv)
    eff_public_only = args.public_docs_only or not (ROOT / "reports").is_dir()
    if str(RENDER_SCRIPT.parent) not in sys.path:
        sys.path.insert(0, str(RENDER_SCRIPT.parent))
    orig_argv = sys.argv[:]
    try:
        sys.argv = [str(RENDER_SCRIPT), *(["--public-docs-only"] if eff_public_only else [])]
        runpy.run_path(str(RENDER_SCRIPT), run_name="__main__")
    finally:
        sys.argv = orig_argv


if __name__ == "__main__":
    main()
