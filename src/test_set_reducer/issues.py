from __future__ import annotations

import csv
from pathlib import Path


def parse_issues(
    issues_path: Path, known_basenames: set[str]
) -> tuple[dict[str, set[str]], int]:
    coverage: dict[str, set[str]] = {}
    skipped = 0
    with issues_path.open(newline="", encoding="utf-8") as fin:
        for row in csv.reader(fin):
            if len(row) < 5:
                continue
            issue_name = row[2]
            filename = row[4]
            if filename not in known_basenames:
                skipped += 1
                continue
            coverage.setdefault(filename, set()).add(issue_name)
    return coverage, skipped
