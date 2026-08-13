# test-set-reducer

CLI to reduce a test directory with FAST-R, using either adequate (coverage-preserving) or inadequate (fixed-budget) reduction. Adequate mode uses issue names from `issues.csv` as coverage.

```bash
pip install -e ".[dev]"

# Adequate (default): preserve issue-name coverage
reduce-tests --files PATH --issues PATH --algo FAST++ --output reduced.txt

# Inadequate: keep a target percent of the initial suite size
reduce-tests --files PATH --algo FAST++ --goal inadequate --target-percent 10 --output reduced.txt
```
