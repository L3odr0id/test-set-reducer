from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from test_set_reducer.issues import parse_issues
from test_set_reducer.output import selection_to_basenames, write_basename_list
from test_set_reducer.reduce import ALGOS, run_reduction
from test_set_reducer.suite import build_fastr_inputs, list_test_files


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="reduce-tests",
        description=(
            "Reduce a test suite with FAST-R Adequate reduction "
            "using issue-name coverage from issues.csv."
        ),
    )
    p.add_argument("--files", type=Path, required=True, help="Directory of test files")
    p.add_argument("--issues", type=Path, required=True, help="Path to issues.csv")
    p.add_argument(
        "--algo",
        required=True,
        help=f"FAST-R algorithm: {', '.join(sorted(ALGOS))}",
    )
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Path to write reduced basename list",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    files_dir: Path = args.files
    issues_path: Path = args.issues
    algo: str = args.algo
    output_path: Path = args.output

    if not files_dir.is_dir():
        print(f"error: --files is not a directory: {files_dir}", file=sys.stderr)
        return 2
    if not issues_path.is_file():
        print(f"error: --issues is not a file: {issues_path}", file=sys.stderr)
        return 2
    if algo not in ALGOS:
        print(
            f"error: unknown algo {algo!r}. Allowed: {', '.join(sorted(ALGOS))}",
            file=sys.stderr,
        )
        return 2
    if output_path.parent != Path(".") and not output_path.parent.is_dir():
        print(
            f"error: --output parent is not a directory: {output_path.parent}",
            file=sys.stderr,
        )
        return 2

    paths = list_test_files(files_dir)
    if not paths:
        print("error: no tests found in files directory", file=sys.stderr)
        return 2

    known = {p.name for p in paths}
    try:
        cov_map, skipped = parse_issues(issues_path, known)
    except UnicodeDecodeError as exc:
        print(
            f"error: --issues is not valid UTF-8: {issues_path}: {exc}",
            file=sys.stderr,
        )
        return 2
    if skipped:
        print(
            f"warning: skipped {skipped} issues.csv row(s) with unknown filename",
            file=sys.stderr,
        )

    try:
        with tempfile.TemporaryDirectory(prefix="reduce-tests-") as tmp:
            work = Path(tmp)
            built = build_fastr_inputs(files_dir, cov_map, work)
            if not built.issue_union:
                print(
                    "error: no issue names to preserve (empty coverage)",
                    file=sys.stderr,
                )
                return 2
            try:
                sel = run_reduction(algo, built.suite_path, built.coverage_path)
            except Exception as exc:  # noqa: BLE001 — surface FAST-R failures
                print(f"error: reduction failed: {exc}", file=sys.stderr)
                return 1
            names = selection_to_basenames(sel, built.basenames)
            covered: set[str] = set()
            for name in names:
                covered |= built.coverage_by_basename[name]
            if covered != built.issue_union:
                missing = ", ".join(sorted(built.issue_union - covered))
                print(
                    "error: reduction is not adequate; "
                    f"missing issue name(s): {missing}",
                    file=sys.stderr,
                )
                return 1
            write_basename_list(output_path, names)
            print(
                f"original={len(built.basenames)} "
                f"reduced={len(names)} "
                f"issues_covered={len(covered)}",
                file=sys.stderr,
            )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
