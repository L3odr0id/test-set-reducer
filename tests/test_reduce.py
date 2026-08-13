from pathlib import Path

import pytest

from test_set_reducer.reduce import ALGOS, budget_from_percent, run_reduction
from test_set_reducer.suite import build_fastr_inputs

FIXTURES = Path(__file__).parent / "fixtures"


def test_unknown_algo_raises(tmp_path: Path):
    with pytest.raises(ValueError, match="Unknown algo"):
        run_reduction("NOPE", tmp_path / "s.txt", tmp_path / "c.txt")


def test_budget_from_percent():
    assert budget_from_percent(100, 10) == 10
    assert budget_from_percent(4, 50) == 2
    with pytest.raises(ValueError, match="budget 0"):
        budget_from_percent(4, 10)
    with pytest.raises(ValueError, match=r"\(0, 100\]"):
        budget_from_percent(10, 0)


def test_fast_plusplus_covers_all_issue_names(tmp_path: Path):
    coverage = {
        "a.sv": {"errors_in_port_declarations", "unsupported_trireg"},
        "b.sv": {"unsupported_trireg"},
        "c.sv": {"abort_tristate"},
    }
    built = build_fastr_inputs(FIXTURES / "files", coverage, tmp_path)
    sel = run_reduction("FAST++", built.suite_path, built.coverage_path)
    assert isinstance(sel, list)
    assert len(sel) >= 1
    assert all(1 <= i <= len(built.basenames) for i in sel)
    covered: set[str] = set()
    for tc_id in sel:
        covered |= built.coverage_by_basename[built.basenames[tc_id - 1]]
    assert covered == built.issue_union
    # empty-coverage file need not be selected
    selected_names = {built.basenames[i - 1] for i in sel}
    assert selected_names <= set(built.basenames)


def test_inadequate_fast_plusplus_respects_budget(tmp_path: Path):
    coverage = {
        "a.sv": {"errors_in_port_declarations", "unsupported_trireg"},
        "b.sv": {"unsupported_trireg"},
        "c.sv": {"abort_tristate"},
    }
    built = build_fastr_inputs(FIXTURES / "files", coverage, tmp_path)
    budget = budget_from_percent(len(built.basenames), 50)
    sel = run_reduction(
        "FAST++",
        built.suite_path,
        goal="inadequate",
        budget=budget,
    )
    assert len(sel) == budget
    assert all(1 <= i <= len(built.basenames) for i in sel)
    assert len(set(sel)) == budget
