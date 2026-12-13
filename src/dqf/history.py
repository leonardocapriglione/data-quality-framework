"""Monitoring: keep a run history and detect regressions between runs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dqf.report import Report


def append_report(report: Report, path: str | Path) -> None:
    """Append one report as a JSON line."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(report.to_dict()) + "\n")


def load_history(path: str | Path) -> list[dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def compare_reports(previous: dict[str, Any] | None, current: Report) -> list[str]:
    """Return human-readable regressions versus the previous run.

    A regression is a rule that passed before and fails now, or a rule whose
    failed-row count increased.
    """
    if previous is None:
        return []
    before = {r["key"]: r for r in previous["results"]}
    issues = []
    for result in current.results:
        old = before.get(result.key)
        if old is None:
            continue
        if old["passed"] and not result.passed:
            issues.append(f"{result.key}: started failing ({result.failed} rows)")
        elif not old["passed"] and result.failed > old["failed"]:
            issues.append(f"{result.key}: failures increased {old['failed']} -> {result.failed}")
    return issues
