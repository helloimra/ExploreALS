"""Backward-compatible stdlib unittest CLI runner for the modular ExploreALS / CarbonALS test suite."""

from __future__ import annotations

import argparse
import re
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests._bootstrap import IS_PUBLIC_EXPORT, ensure_paths  # noqa: E402

ensure_paths()

_SKIP_TAG_RE = re.compile(r"^\[TAG:([a-z0-9_]+)\]")


def _iter_tests(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _iter_tests(item)
        else:
            yield item


def _suite_dirs(suite_name: str) -> list[Path]:
    tests_root = ROOT / "tests"
    if suite_name == "unit":
        dirs = [tests_root / "unit"]
    elif suite_name == "gates":
        dirs = [tests_root / "gates"]
    elif suite_name == "workspace":
        dirs = [tests_root / "workspace"]
    elif suite_name == "integration":
        dirs = [tests_root / "integration"]
    elif suite_name == "fast":
        dirs = [tests_root / "unit", tests_root / "gates"]
        if not IS_PUBLIC_EXPORT and (tests_root / "workspace").is_dir():
            dirs.append(tests_root / "workspace")
    elif suite_name == "all":
        dirs = [tests_root / "unit", tests_root / "gates"]
        for extra in ("workspace", "integration"):
            if (tests_root / extra).is_dir():
                dirs.append(tests_root / extra)
    else:
        raise ValueError(f"Unknown suite {suite_name!r}")
    return [d for d in dirs if d.is_dir()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run ExploreALS / CarbonALS unittest suites.")
    ap.add_argument(
        "--suite",
        choices=("fast", "unit", "gates", "workspace", "integration", "all"),
        default="fast",
        help="Test tier to execute (default: fast = unit + gates [+ workspace locally]).",
    )
    ap.add_argument("--require-all", action="store_true", help="Fail non-zero if any test is skipped.")
    ap.add_argument(
        "--allow-skip-tags",
        default="",
        help="Comma-separated allowlist of [TAG:<tag>] skip prefixes (e.g. rdkit,h5py,node); fails on untagged or disallowed skips.",
    )
    ap.add_argument(
        "--clean-clone",
        action="store_true",
        help="Clean-clone CI preset: enforces zero unexpected skips while allowing documented optional extras (rdkit,h5py).",
    )
    ap.add_argument("-k", dest="pattern", default="", help="Case-insensitive substring filter matched against test IDs.")
    ap.add_argument("-v", "--verbose", action="store_true", help="Verbose unittest output.")
    args = ap.parse_args(argv)
    if args.require_all and (args.allow_skip_tags.strip() or args.clean_clone):
        print("FAIL: --require-all cannot be combined with --allow-skip-tags or --clean-clone", file=sys.stderr)
        return 2
    if args.clean_clone and not args.allow_skip_tags.strip():
        args.allow_skip_tags = "rdkit,h5py"

    t0 = time.perf_counter()
    loader = unittest.TestLoader()
    collected = unittest.TestSuite()
    for sdir in _suite_dirs(args.suite):
        disc = loader.discover(start_dir=str(sdir), pattern="test_*.py", top_level_dir=str(ROOT))
        for t in _iter_tests(disc):
            if not args.pattern or args.pattern.lower() in t.id().lower():
                collected.addTest(t)

    n_collected = collected.countTestCases()
    if n_collected == 0:
        print(f"FAIL: 0 tests collected for suite={args.suite!r} pattern={args.pattern!r}", file=sys.stderr)
        return 2

    runner = unittest.TextTestRunner(verbosity=2 if args.verbose else 1, stream=sys.stdout)
    res = runner.run(collected)
    elapsed = time.perf_counter() - t0

    skip_errors: list[str] = []
    if args.require_all and res.skipped:
        for test_case, reason in res.skipped:
            skip_errors.append(f"DISALLOWED_SKIP(--require-all): {test_case.id()} -> {reason}")
    elif args.allow_skip_tags.strip() and res.skipped:
        allowed_tags = {t.strip() for t in args.allow_skip_tags.split(",") if t.strip()}
        for test_case, reason in res.skipped:
            m = _SKIP_TAG_RE.match(str(reason).strip())
            tag = m.group(1) if m else None
            if tag not in allowed_tags:
                skip_errors.append(
                    f"UNALLOWED_SKIP_TAG(got={tag!r}, allowed={sorted(allowed_tags)}): {test_case.id()} -> {reason}"
                )

    if not res.wasSuccessful() or skip_errors:
        for se in skip_errors:
            print(f"FAIL: {se}", file=sys.stderr)
        print(
            f"FAIL: ExploreALS test suite [suite={args.suite}] ran {res.testsRun} tests in {elapsed:.2f}s "
            f"(failures={len(res.failures)}, errors={len(res.errors)}, skipped={len(res.skipped)}, skip_policy_errors={len(skip_errors)}).",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS: ExploreALS test suite [suite={args.suite}] ran {res.testsRun} tests in {elapsed:.2f}s "
        f"(skipped={len(res.skipped)}, 0 errors)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
