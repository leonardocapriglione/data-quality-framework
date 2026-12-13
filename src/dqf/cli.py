"""Command line interface: ``python -m dqf data.csv --suite suite.json``."""

from __future__ import annotations

import argparse
import csv
import json
import sys

from dqf.config import load_suite
from dqf.history import append_report, compare_reports, load_history
from dqf.runner import run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dqf", description="Validate a CSV file against a rule suite.")
    parser.add_argument("csv_path")
    parser.add_argument("--suite", required=True, help="JSON suite definition")
    parser.add_argument("--history", help="JSONL file to append run results to and compare against")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--fail-on-warn", action="store_true", help="also exit non-zero on warnings")
    args = parser.parse_args(argv)

    dataset, rules = load_suite(args.suite)
    with open(args.csv_path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    report = run(rows, rules, dataset)
    print(json.dumps(report.to_dict(), indent=2) if args.json else report.summary())

    if args.history:
        previous = (load_history(args.history) or [None])[-1]
        for issue in compare_reports(previous, report):
            print(f"REGRESSION: {issue}")
        append_report(report, args.history)

    if not report.passed or (args.fail_on_warn and report.warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
