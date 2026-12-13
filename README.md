# data-quality-framework

A small, dependency-free Python framework for **rule-based data validation, inconsistency detection and monitoring**, with automated tests.

> **Disclaimer:** this is an independent, demonstrative project built with original code and **synthetic data**. It is not a delivery of any current or former employer or client, and it is intentionally small: it shows the design of a validation framework rather than replacing production tools.

## What it demonstrates

- **Validation rules** as small composable objects: `not_null`, `unique`, `in_set`, `in_range`, `matches`, `min_rows`, `fresh`
- **Severity levels**: `error` fails a run, `warn` is reported but does not fail it
- **Inconsistency detection** with counts, pass rates and sample offending values per rule
- **Monitoring**: every run can be appended to a JSONL history and compared with the previous run to flag regressions
- **Configuration as data**: rule suites defined in JSON, usable from a CLI or from Python
- **Automated tests** for each rule, the suite runner, history comparison and CLI exit codes (suitable for CI)

## Quick start

Requires Python 3.10+. No runtime dependencies (pytest is only needed for tests).

```bash
pip install -r requirements.txt

export PYTHONPATH=src
python examples/make_sample.py        # writes a synthetic CSV with injected problems
python -m dqf examples/orders_sample.csv --suite examples/orders_suite.json --history output/history.jsonl
pytest
```

Example output:

```
Dataset: orders_sample (200 rows) - FAILED
  [PASS] min_rows                         failed 0/1
  [FAIL] not_null:order_id                failed 1/200
  [FAIL] unique:order_id                  failed 2/199
  [FAIL] in_set:status                    failed 1/200
  [FAIL] in_range:amount                  failed 2/200
  [WARN] matches:customer_email           failed 1/200
  [PASS] fresh:created_at                 failed 0/1
```

The CLI exits with code `1` when any error-severity rule fails, so it can gate a pipeline step.

## Use from Python

```python
from dqf import not_null, unique, in_range, run

rows = [{"id": "1", "amount": "10"}, {"id": "1", "amount": "-5"}]
rules = [not_null("id"), unique("id"), in_range("amount", minimum=0)]
report = run(rows, rules, dataset="demo")
print(report.summary())
```

## Suite definition (JSON)

```json
{
  "dataset": "orders_sample",
  "rules": [
    {"rule": "not_null", "column": "order_id"},
    {"rule": "in_range", "column": "amount", "min": 0, "max": 10000},
    {"rule": "matches", "column": "customer_email", "pattern": "[^@\\s]+@[^@\\s]+\\.[^@\\s]+", "severity": "warn"}
  ]
}
```

## Project structure

```
├── src/dqf/
│   ├── rules.py      # rule factories
│   ├── runner.py     # run a suite against rows
│   ├── report.py     # results and summaries
│   ├── config.py     # JSON suites -> rules
│   ├── history.py    # run history and regression detection
│   └── cli.py        # command line interface
├── examples/         # synthetic sample data and suite
└── tests/
```

## Tech

Python · pytest · JSON configuration

## License

MIT
