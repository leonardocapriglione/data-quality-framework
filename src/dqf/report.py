"""Result objects."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class RuleResult:
    rule: str
    column: str | None
    severity: str  # "error" or "warn"
    checked: int
    failed: int
    samples: list[Any] = field(default_factory=list)  # a few offending (row_index, value) pairs

    @property
    def passed(self) -> bool:
        return self.failed == 0

    @property
    def pass_rate(self) -> float:
        return 1.0 if self.checked == 0 else 1 - self.failed / self.checked

    @property
    def key(self) -> str:
        return f"{self.rule}:{self.column}" if self.column else self.rule


@dataclass(frozen=True)
class Report:
    dataset: str
    run_at: str
    row_count: int
    results: list[RuleResult]

    @property
    def errors(self) -> list[RuleResult]:
        return [r for r in self.results if not r.passed and r.severity == "error"]

    @property
    def warnings(self) -> list[RuleResult]:
        return [r for r in self.results if not r.passed and r.severity == "warn"]

    @property
    def passed(self) -> bool:
        """True when no error-severity rule failed (warnings do not fail a run)."""
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {
            "dataset": self.dataset,
            "run_at": self.run_at,
            "row_count": self.row_count,
            "passed": self.passed,
            "results": [{**asdict(r), "passed": r.passed, "key": r.key} for r in self.results],
        }

    def summary(self) -> str:
        lines = [f"Dataset: {self.dataset} ({self.row_count} rows) - {'PASSED' if self.passed else 'FAILED'}"]
        for r in self.results:
            status = "PASS" if r.passed else ("WARN" if r.severity == "warn" else "FAIL")
            lines.append(f"  [{status}] {r.key:<32} failed {r.failed}/{r.checked}")
            if not r.passed and r.samples:
                lines.append(f"         e.g. {r.samples[:3]}")
        return "\n".join(lines)
