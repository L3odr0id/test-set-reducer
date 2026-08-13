from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BuiltSuite:
    basenames: list[str]
    suite_path: Path
    coverage_path: Path
    issue_union: set[str]
    coverage_by_basename: dict[str, set[str]]


def list_test_files(files_dir: Path) -> list[Path]:
    return sorted(
        (p for p in files_dir.iterdir() if p.is_file()),
        key=lambda p: p.name,
    )


def _flatten_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    return " ".join(text.splitlines())


def build_fastr_inputs(
    files_dir: Path,
    coverage_by_name: dict[str, set[str]],
    work_dir: Path,
) -> BuiltSuite:
    paths = list_test_files(files_dir)
    if not paths:
        raise ValueError("no tests found in files directory")

    basenames = [p.name for p in paths]
    coverage_by_basename = {
        name: set(coverage_by_name.get(name, set())) for name in basenames
    }
    issue_union: set[str] = set()
    for names in coverage_by_basename.values():
        issue_union |= names

    suite_path = work_dir / "suite.txt"
    coverage_path = work_dir / "coverage.txt"
    with suite_path.open("w", encoding="utf-8") as suite_out, coverage_path.open(
        "w", encoding="utf-8"
    ) as cov_out:
        for path in paths:
            suite_out.write(_flatten_text(path))
            suite_out.write("\n")
            names = coverage_by_basename[path.name]
            cov_out.write(" ".join(sorted(names)))
            cov_out.write("\n")

    return BuiltSuite(
        basenames=basenames,
        suite_path=suite_path,
        coverage_path=coverage_path,
        issue_union=issue_union,
        coverage_by_basename=coverage_by_basename,
    )
