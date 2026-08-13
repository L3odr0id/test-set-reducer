# test-set-reducer

CLI to reduce a test directory with FAST-R Adequate reduction, using issue names from `issues.csv` as coverage.

```bash
pip install -e ".[dev]"
reduce-tests --files PATH --issues PATH --algo FAST++ --output reduced.txt
```
