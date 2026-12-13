import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pytest  # noqa: E402

from dqf import append_report, compare_reports, load_history, load_suite, not_null, rules_from_config, run  # noqa: E402
from dqf.cli import main  # noqa: E402

SAMPLE = ROOT / "examples" / "orders_sample.csv"
SUITE = ROOT / "examples" / "orders_suite.json"


def test_sample_suite_finds_the_injected_problems():
    dataset, rules = load_suite(SUITE)
    with SAMPLE.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    report = run(rows, rules, dataset)
    by_key = {r.key: r for r in report.results}
    assert by_key["not_null:order_id"].failed == 1
    assert by_key["unique:order_id"].failed == 2
    assert by_key["in_set:status"].failed == 1
    assert by_key["in_range:amount"].failed == 2
    assert by_key["matches:customer_email"].failed == 1
    assert by_key["fresh:created_at"].passed
    assert not report.passed


def test_unknown_rule_type_raises():
    with pytest.raises(ValueError):
        rules_from_config([{"rule": "does_not_exist"}])


def test_history_detects_regression(tmp_path):
    history = tmp_path / "history.jsonl"
    rules = [not_null("a")]
    good = run([{"a": "1"}], rules, "d")
    bad = run([{"a": ""}], rules, "d")

    append_report(good, history)
    previous = load_history(history)[-1]
    assert compare_reports(previous, good) == []
    assert compare_reports(previous, bad) == ["not_null:a: started failing (1 rows)"]


def test_cli_exit_codes(tmp_path, capsys):
    assert main([str(SAMPLE), "--suite", str(SUITE)]) == 1  # sample data has errors
    ok_csv = tmp_path / "ok.csv"
    ok_csv.write_text("order_id,status,amount,customer_email,created_at\nO1,completed,10,a@b.com,2025-12-30 00:00:00\n")
    suite = tmp_path / "suite.json"
    suite.write_text('{"rules": [{"rule": "not_null", "column": "order_id"}]}')
    assert main([str(ok_csv), "--suite", str(suite)]) == 0
    capsys.readouterr()
