import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

from dqf import fresh, in_range, in_set, matches, min_rows, not_null, run, unique  # noqa: E402


def result(rule, rows):
    return rule.evaluate(rows)


def test_not_null_flags_none_and_blank():
    rows = [{"a": "x"}, {"a": ""}, {"a": None}, {"a": "  "}, {}]
    r = result(not_null("a"), rows)
    assert (r.checked, r.failed) == (5, 4)


def test_unique_flags_every_duplicate_row_and_ignores_nulls():
    rows = [{"id": "1"}, {"id": "1"}, {"id": "2"}, {"id": ""}, {"id": ""}]
    r = result(unique("id"), rows)
    assert r.failed == 2
    assert r.checked == 3


def test_in_set_skips_missing_values():
    rows = [{"s": "a"}, {"s": "z"}, {"s": ""}]
    r = result(in_set("s", ["a", "b"]), rows)
    assert (r.checked, r.failed) == (2, 1)


def test_in_range_handles_non_numeric_and_bounds():
    rows = [{"x": "5"}, {"x": "-1"}, {"x": "101"}, {"x": "abc"}, {"x": ""}]
    r = result(in_range("x", 0, 100), rows)
    assert r.failed == 3
    assert r.checked == 4


def test_matches_uses_full_match():
    rows = [{"e": "a@b.com"}, {"e": "a@b.com extra"}, {"e": "nope"}]
    r = result(matches("e", r"[^@\s]+@[^@\s]+\.[a-z]+"), rows)
    assert r.failed == 2


def test_min_rows():
    assert result(min_rows(3), [{}, {}]).failed == 1
    assert result(min_rows(2), [{}, {}]).failed == 0


def test_fresh_uses_latest_value():
    rows = [{"t": "2025-12-01 00:00:00"}, {"t": "2025-12-30 12:00:00"}]
    as_of = datetime(2025, 12, 31)
    assert result(fresh("t", 2, as_of), rows).passed
    assert not result(fresh("t", 0.1, as_of), rows).passed


def test_invalid_severity_is_rejected():
    with pytest.raises(ValueError):
        not_null("a", severity="fatal")


def test_warnings_do_not_fail_a_run_but_errors_do():
    rows = [{"a": "", "b": ""}]
    assert run(rows, [not_null("a", "warn")]).passed
    assert not run(rows, [not_null("a", "error")]).passed
