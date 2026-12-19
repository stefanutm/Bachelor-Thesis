from __future__ import annotations
from collections import Counter
import math
from ..common import LABELS

REQUIRED = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")
FORBIDDEN_FEATURES = {"event_id", "label", "scenario_id", "timestamp"}


def validate(events: list[dict]) -> dict:
    issues: list[str] = []
    ids = [row.get("event_id") for row in events]
    if len(ids) != len(set(ids)):
        issues.append("Duplicate event_id values")
    for index, row in enumerate(events):
        missing = [key for key in REQUIRED if key not in row]
        if missing:
            issues.append(f"Row {index}: missing {', '.join(missing)}")
            continue
        if row["label"] not in LABELS:
            issues.append(f"Row {index}: invalid label")
        if not isinstance(row["features"], dict):
            issues.append(f"Row {index}: features must be an object")
            continue
        leakage = FORBIDDEN_FEATURES.intersection(row["features"])
        if leakage:
            issues.append(f"Row {index}: metadata leakage in features: {sorted(leakage)}")
        for key, value in row["features"].items():
            if isinstance(value, float) and not math.isfinite(value):
                issues.append(f"Row {index}: non-finite value in {key}")
    labels = Counter(row.get("label", "invalid") for row in events)
    return {"valid": not issues, "issues": issues, "rows": len(events),
            "label_counts": dict(labels), "duplicate_event_ids": len(ids) - len(set(ids)),
            "empty": not events}


def split_by_scenario(events: list[dict], test_fraction: float = .2, seed: int = 42) -> tuple[list[dict], list[dict]]:
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    import random
    groups = sorted({row["scenario_id"] for row in events})
    random.Random(seed).shuffle(groups)
    test_count = max(1, round(len(groups) * test_fraction)) if len(groups) > 1 else 0
    test_groups = set(groups[:test_count])
    return ([row for row in events if row["scenario_id"] not in test_groups],
            [row for row in events if row["scenario_id"] in test_groups])
