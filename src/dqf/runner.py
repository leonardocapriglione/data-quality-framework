"""Run a suite of rules against a dataset."""

from __future__ import annotations

from datetime import datetime, timezone

from dqf.report import Report
from dqf.rules import Row, Rule


def run(rows: list[Row], rules: list[Rule], dataset: str = "dataset", run_at: datetime | None = None) -> Report:
    when = run_at or datetime.now(timezone.utc)
    return Report(
        dataset=dataset,
        run_at=when.isoformat(),
        row_count=len(rows),
        results=[rule.evaluate(rows) for rule in rules],
    )
