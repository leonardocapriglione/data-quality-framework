"""Build rules from a JSON suite definition.

Example::

    {
      "dataset": "orders",
      "rules": [
        {"rule": "not_null", "column": "order_id"},
        {"rule": "in_set", "column": "status", "allowed": ["completed", "cancelled"], "severity": "warn"},
        {"rule": "in_range", "column": "amount", "min": 0},
        {"rule": "min_rows", "minimum": 10}
      ]
    }
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from dqf import rules as r


def rules_from_config(items: list[dict[str, Any]]) -> list[r.Rule]:
    built = []
    for item in items:
        kind = item["rule"]
        severity = item.get("severity", "error")
        if kind == "not_null":
            built.append(r.not_null(item["column"], severity))
        elif kind == "unique":
            built.append(r.unique(item["column"], severity))
        elif kind == "in_set":
            built.append(r.in_set(item["column"], item["allowed"], severity))
        elif kind == "in_range":
            built.append(r.in_range(item["column"], item.get("min"), item.get("max"), severity))
        elif kind == "matches":
            built.append(r.matches(item["column"], item["pattern"], severity))
        elif kind == "min_rows":
            built.append(r.min_rows(item["minimum"], severity))
        elif kind == "fresh":
            as_of = datetime.fromisoformat(item["as_of"]) if item.get("as_of") else None
            built.append(r.fresh(item["column"], item["max_age_days"], as_of, severity))
        else:
            raise ValueError(f"Unknown rule type: {kind!r}")
    return built


def load_suite(path: str | Path) -> tuple[str, list[r.Rule]]:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    return cfg.get("dataset", "dataset"), rules_from_config(cfg["rules"])
