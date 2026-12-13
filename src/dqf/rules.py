"""Built-in validation rules.

Rules operate on ``rows``: a list of dicts (for example from ``csv.DictReader``).
Missing values are ``None`` or empty/whitespace-only strings. Value-level rules
(``in_set``, ``in_range``, ``matches``, ``fresh``) skip missing values; use
``not_null`` to require presence.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable

from dqf.report import RuleResult

Row = dict[str, Any]
# A check returns (rows_checked, [(row_index, offending_value), ...]).
Check = Callable[[list[Row]], tuple[int, list[tuple[int, Any]]]]

MAX_SAMPLES = 5


def is_missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


@dataclass(frozen=True)
class Rule:
    name: str
    column: str | None
    severity: str
    check: Check

    def evaluate(self, rows: list[Row]) -> RuleResult:
        checked, violations = self.check(rows)
        return RuleResult(
            rule=self.name,
            column=self.column,
            severity=self.severity,
            checked=checked,
            failed=len(violations),
            samples=violations[:MAX_SAMPLES],
        )


def _check_severity(severity: str) -> str:
    if severity not in {"error", "warn"}:
        raise ValueError(f"severity must be 'error' or 'warn', got {severity!r}")
    return severity


def not_null(column: str, severity: str = "error") -> Rule:
    def check(rows: list[Row]):
        bad = [(i, None) for i, r in enumerate(rows) if is_missing(r.get(column))]
        return len(rows), bad

    return Rule("not_null", column, _check_severity(severity), check)


def unique(column: str, severity: str = "error") -> Rule:
    def check(rows: list[Row]):
        values = [r.get(column) for r in rows if not is_missing(r.get(column))]
        counts = Counter(values)
        bad = [(i, r[column]) for i, r in enumerate(rows) if not is_missing(r.get(column)) and counts[r[column]] > 1]
        return len(values), bad

    return Rule("unique", column, _check_severity(severity), check)


def in_set(column: str, allowed: Iterable[Any], severity: str = "error") -> Rule:
    allowed_set = set(allowed)

    def check(rows: list[Row]):
        present = [(i, r[column]) for i, r in enumerate(rows) if not is_missing(r.get(column))]
        return len(present), [(i, v) for i, v in present if v not in allowed_set]

    return Rule("in_set", column, _check_severity(severity), check)


def in_range(column: str, minimum: float | None = None, maximum: float | None = None, severity: str = "error") -> Rule:
    def check(rows: list[Row]):
        present = [(i, r[column]) for i, r in enumerate(rows) if not is_missing(r.get(column))]
        bad = []
        for i, v in present:
            try:
                x = float(v)
            except (TypeError, ValueError):
                bad.append((i, v))  # not numeric at all
                continue
            if (minimum is not None and x < minimum) or (maximum is not None and x > maximum):
                bad.append((i, v))
        return len(present), bad

    return Rule("in_range", column, _check_severity(severity), check)


def matches(column: str, pattern: str, severity: str = "error") -> Rule:
    regex = re.compile(pattern)

    def check(rows: list[Row]):
        present = [(i, r[column]) for i, r in enumerate(rows) if not is_missing(r.get(column))]
        return len(present), [(i, v) for i, v in present if not regex.fullmatch(str(v))]

    return Rule("matches", column, _check_severity(severity), check)


def min_rows(minimum: int, severity: str = "error") -> Rule:
    def check(rows: list[Row]):
        return 1, ([] if len(rows) >= minimum else [(-1, len(rows))])

    return Rule("min_rows", None, _check_severity(severity), check)


def fresh(column: str, max_age_days: float, as_of: datetime | None = None, severity: str = "error") -> Rule:
    """Fail when the most recent value in ``column`` is older than ``max_age_days``."""

    def check(rows: list[Row]):
        now = as_of or datetime.now(timezone.utc)
        parsed = []
        for r in rows:
            v = r.get(column)
            if is_missing(v):
                continue
            try:
                dt = datetime.fromisoformat(str(v).strip())
            except ValueError:
                continue
            parsed.append(dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc))
        if not parsed:
            return 1, [(-1, "no parseable timestamps")]
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        latest = max(parsed)
        return 1, ([] if now - latest <= timedelta(days=max_age_days) else [(-1, latest.isoformat())])

    return Rule("fresh", column, _check_severity(severity), check)
