from pathlib import Path

import pytest

from test_set_reducer.cli import main
from test_set_reducer.issues import parse_issues
from test_set_reducer.reduce import ALGOS

FIXTURES = Path(__file__).parent / "fixtures"


def test_cli_unknown_algo_exits_2(tmp_path: Path, capsys):
    out = tmp_path / "out.txt"
    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            "NOPE",
            "--output",
            str(out),
        ]
    )
    assert code == 2


def test_cli_missing_files_dir_exits_2(tmp_path: Path):
    code = main(
        [
            "--files",
            str(tmp_path / "missing"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            "FAST++",
            "--output",
            str(tmp_path / "out.txt"),
        ]
    )
    assert code == 2


@pytest.mark.parametrize("algo", sorted(ALGOS))
def test_cli_all_algos_are_adequate_or_rejected(
    algo: str, tmp_path: Path, capsys
):
    out = tmp_path / "reduced.txt"
    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            algo,
            "--output",
            str(out),
        ]
    )
    err = capsys.readouterr().err
    if code == 1:
        assert "not adequate" in err
        assert not out.exists()
        return

    assert code == 0
    names = out.read_text(encoding="utf-8").splitlines()
    assert names
    assert set(names) <= {"a.sv", "b.sv", "c.sv", "empty_cov.sv"}
    # adequacy: selected files cover all fixture issue names
    cov, _ = parse_issues(
        FIXTURES / "issues.csv", {"a.sv", "b.sv", "c.sv", "empty_cov.sv"}
    )
    covered: set[str] = set()
    for n in names:
        covered |= cov.get(n, set())
    assert covered == {
        "errors_in_port_declarations",
        "unsupported_trireg",
        "abort_tristate",
    }
    assert "original=4" in err
    assert "issues_covered=3" in err


def test_cli_rejects_inadequate_selection_before_writing(
    tmp_path: Path, capsys, monkeypatch
):
    out = tmp_path / "reduced.txt"
    monkeypatch.setattr(
        "test_set_reducer.cli.run_reduction",
        lambda _algo, _suite, _coverage, **_kwargs: [1],
    )

    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            "FAST++",
            "--output",
            str(out),
        ]
    )

    assert code == 1
    assert not out.exists()
    err = capsys.readouterr().err
    assert "not adequate" in err
    assert "abort_tristate" in err
    assert "original=" not in err


def test_cli_inadequate_requires_target_percent(tmp_path: Path, capsys):
    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--algo",
            "FAST++",
            "--goal",
            "inadequate",
            "--output",
            str(tmp_path / "out.txt"),
        ]
    )
    assert code == 2
    assert "target-percent" in capsys.readouterr().err


def test_cli_adequate_rejects_target_percent(tmp_path: Path, capsys):
    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            "FAST++",
            "--goal",
            "adequate",
            "--target-percent",
            "50",
            "--output",
            str(tmp_path / "out.txt"),
        ]
    )
    assert code == 2
    assert "only valid with --goal inadequate" in capsys.readouterr().err


def test_cli_inadequate_budget_reduction(tmp_path: Path, capsys):
    out = tmp_path / "reduced.txt"
    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--algo",
            "FAST++",
            "--goal",
            "inadequate",
            "--target-percent",
            "50",
            "--output",
            str(out),
        ]
    )
    assert code == 0
    names = out.read_text(encoding="utf-8").splitlines()
    assert len(names) == 2
    assert set(names) <= {"a.sv", "b.sv", "c.sv", "empty_cov.sv"}
    err = capsys.readouterr().err
    assert "goal=inadequate" in err
    assert "target_percent=50" in err
    assert "budget=2" in err
    assert "original=4" in err
    assert "reduced=2" in err


def test_cli_missing_output_parent_exits_2_before_listing_tests(
    tmp_path: Path, capsys, monkeypatch
):
    monkeypatch.setattr(
        "test_set_reducer.cli.list_test_files",
        lambda _files_dir: pytest.fail("expensive work must not start"),
    )

    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(FIXTURES / "issues.csv"),
            "--algo",
            "FAST++",
            "--output",
            str(tmp_path / "missing" / "reduced.txt"),
        ]
    )

    assert code == 2
    assert "output parent is not a directory" in capsys.readouterr().err


def test_cli_non_utf8_issues_exits_2(tmp_path: Path, capsys):
    issues = tmp_path / "issues.csv"
    issues.write_bytes(b"\xff")
    out = tmp_path / "reduced.txt"

    code = main(
        [
            "--files",
            str(FIXTURES / "files"),
            "--issues",
            str(issues),
            "--algo",
            "FAST++",
            "--output",
            str(out),
        ]
    )

    assert code == 2
    assert not out.exists()
    assert "not valid UTF-8" in capsys.readouterr().err
