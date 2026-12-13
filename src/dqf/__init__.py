"""dqf: a small, dependency-free framework for rule-based data validation."""

from dqf.config import load_suite, rules_from_config
from dqf.history import append_report, compare_reports, load_history
from dqf.report import Report, RuleResult
from dqf.rules import Rule, fresh, in_range, in_set, matches, min_rows, not_null, unique
from dqf.runner import run

__all__ = [
    "Report",
    "Rule",
    "RuleResult",
    "append_report",
    "compare_reports",
    "fresh",
    "in_range",
    "in_set",
    "load_history",
    "load_suite",
    "matches",
    "min_rows",
    "not_null",
    "rules_from_config",
    "run",
    "unique",
]
