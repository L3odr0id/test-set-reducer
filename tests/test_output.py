from pathlib import Path

from test_set_reducer.output import selection_to_basenames, write_basename_list


def test_selection_to_basenames_preserves_order():
    basenames = ["a.sv", "b.sv", "c.sv"]
    assert selection_to_basenames([3, 1], basenames) == ["c.sv", "a.sv"]


def test_write_basename_list(tmp_path: Path):
    out = tmp_path / "reduced.txt"
    write_basename_list(out, ["c.sv", "a.sv"])
    assert out.read_text(encoding="utf-8") == "c.sv\na.sv\n"
