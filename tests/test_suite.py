from pathlib import Path

from test_set_reducer.suite import build_fastr_inputs, list_test_files

FIXTURES = Path(__file__).parent / "fixtures"


def test_list_test_files_sorted_non_recursive(tmp_path: Path):
    (tmp_path / "z.sv").write_text("z")
    (tmp_path / "a.sv").write_text("a")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "nested.sv").write_text("n")
    names = [p.name for p in list_test_files(tmp_path)]
    assert names == ["a.sv", "z.sv"]


def test_build_fastr_inputs_flattens_and_aligns(tmp_path: Path):
    files_dir = FIXTURES / "files"
    coverage = {
        "a.sv": {"errors_in_port_declarations", "unsupported_trireg"},
        "b.sv": {"unsupported_trireg"},
        "c.sv": {"abort_tristate"},
    }
    built = build_fastr_inputs(files_dir, coverage, tmp_path)
    assert built.basenames == ["a.sv", "b.sv", "c.sv", "empty_cov.sv"]
    suite_lines = built.suite_path.read_text(encoding="utf-8").splitlines()
    cov_lines = built.coverage_path.read_text(encoding="utf-8").splitlines()
    assert len(suite_lines) == 4
    assert len(cov_lines) == 4
    assert "\n" not in suite_lines[0]
    assert "module a;" in suite_lines[0]
    assert set(cov_lines[0].split()) == {
        "errors_in_port_declarations",
        "unsupported_trireg",
    }
    assert cov_lines[3] == ""
    assert built.issue_union == {
        "errors_in_port_declarations",
        "unsupported_trireg",
        "abort_tristate",
    }
    assert built.coverage_by_basename["empty_cov.sv"] == set()
