from __future__ import annotations

from pathlib import Path


def selection_to_basenames(
    selection: list[int], basenames: list[str]
) -> list[str]:
    result: list[str] = []
    for tc_id in selection:
        idx = tc_id - 1
        if idx < 0 or idx >= len(basenames):
            raise IndexError(f"selection id {tc_id} out of range")
        result.append(basenames[idx])
    return result


def write_basename_list(path: Path, names: list[str]) -> None:
    path.write_text("".join(f"{name}\n" for name in names), encoding="utf-8")
