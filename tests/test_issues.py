# tests/test_issues.py
from pathlib import Path

from test_set_reducer.issues import parse_issues

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_issues_groups_names_by_filename():
    known = {"a.sv", "b.sv", "c.sv", "empty_cov.sv"}
    cov, skipped = parse_issues(FIXTURES / "issues.csv", known)
    assert cov["a.sv"] == {"errors_in_port_declarations", "unsupported_trireg"}
    assert cov["b.sv"] == {"unsupported_trireg"}
    assert cov["c.sv"] == {"abort_tristate"}
    assert "empty_cov.sv" not in cov
    assert skipped == 1  # missing.sv


def test_parse_issues_ignores_unknown_files_only():
    known = {"a.sv"}
    cov, skipped = parse_issues(FIXTURES / "issues.csv", known)
    assert set(cov.keys()) == {"a.sv"}
    assert skipped == 3  # b.sv, c.sv, missing.sv rows
