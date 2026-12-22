from __future__ import annotations
from typing import Any

FORBIDDEN_FEATURES = {"event_id", "label", "scenario_id", "timestamp"}


def find_feature_leaks(events: list[dict[str, Any]]) -> list[str]:
    """Return row-indexed errors when target or event metadata appears in predictors."""
    issues = []
    for index, row in enumerate(events):
        if not isinstance(row, dict):
            continue
        features = row.get("features")
        if isinstance(features, dict):
            leakage = FORBIDDEN_FEATURES.intersection(features)
            if leakage:
                issues.append(f"Row {index}: metadata leakage in features: {sorted(leakage)}")
    return issues
