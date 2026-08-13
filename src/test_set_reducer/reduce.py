from __future__ import annotations

from pathlib import Path

import fastr
import fastr_adequate

ALGOS: frozenset[str] = frozenset(
    {"FAST++", "FAST-CS", "FAST-pw", "FAST-all"}
)
GOALS: frozenset[str] = frozenset({"adequate", "inadequate"})


def budget_from_percent(suite_size: int, target_percent: float) -> int:
    if suite_size < 1:
        raise ValueError("suite size must be at least 1")
    if not (0 < target_percent <= 100):
        raise ValueError(
            f"target percent must be in (0, 100], got {target_percent}"
        )
    budget = int(suite_size * target_percent / 100)
    if budget < 1:
        raise ValueError(
            f"target percent {target_percent} yields budget 0 "
            f"for suite size {suite_size}"
        )
    return budget


def run_reduction(
    algo: str,
    suite_path: Path,
    coverage_path: Path | None = None,
    *,
    goal: str = "adequate",
    budget: int | None = None,
) -> list[int]:
    if algo not in ALGOS:
        allowed = ", ".join(sorted(ALGOS))
        raise ValueError(f"Unknown algo {algo!r}. Allowed: {allowed}")
    if goal not in GOALS:
        allowed = ", ".join(sorted(GOALS))
        raise ValueError(f"Unknown goal {goal!r}. Allowed: {allowed}")

    suite = str(suite_path)

    if goal == "inadequate":
        if budget is None or budget < 1:
            raise ValueError("inadequate reduction requires budget >= 1")
        return _run_inadequate(algo, suite, budget)

    if coverage_path is None:
        raise ValueError("adequate reduction requires a coverage path")
    return _run_adequate(algo, suite, str(coverage_path))


def _run_adequate(algo: str, suite: str, cov: str) -> list[int]:
    if algo == "FAST++":
        _p, _c, _r, sel = fastr_adequate.fastPlusPlus(suite, cov, dim=10)
    elif algo == "FAST-CS":
        _p, _c, _r, sel = fastr_adequate.fastCS(suite, cov, dim=10)
    elif algo == "FAST-pw":
        _p, _c, _r, sel = fastr_adequate.fast_pw(
            suite, cov, r=1, b=10, bbox=True, k=5, memory=True
        )
    else:  # FAST-all
        _p, _c, _r, sel = fastr_adequate.fast_(
            suite,
            cov,
            lambda x: x,
            r=1,
            b=10,
            bbox=True,
            k=5,
            memory=True,
        )
    return [int(i) for i in sel]


def _run_inadequate(algo: str, suite: str, budget: int) -> list[int]:
    if algo == "FAST++":
        _p, _r, sel = fastr.fastPlusPlus(suite, dim=10, B=budget)
    elif algo == "FAST-CS":
        _p, _r, sel = fastr.fastCS(suite, dim=10, B=budget)
    elif algo == "FAST-pw":
        _p, _r, sel = fastr.fast_pw(
            suite, r=1, b=10, bbox=True, k=5, memory=True, B=budget
        )
    else:  # FAST-all
        _p, _r, sel = fastr.fast_(
            suite,
            lambda x: x,
            r=1,
            b=10,
            bbox=True,
            k=5,
            memory=True,
            B=budget,
        )
    return [int(i) for i in sel]
