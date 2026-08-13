from __future__ import annotations

from pathlib import Path

import fastr_adequate

ALGOS: frozenset[str] = frozenset(
    {"FAST++", "FAST-CS", "FAST-pw", "FAST-all"}
)


def run_reduction(algo: str, suite_path: Path, coverage_path: Path) -> list[int]:
    if algo not in ALGOS:
        allowed = ", ".join(sorted(ALGOS))
        raise ValueError(f"Unknown algo {algo!r}. Allowed: {allowed}")

    suite = str(suite_path)
    cov = str(coverage_path)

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
