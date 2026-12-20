from __future__ import annotations
from collections import Counter
import math
from ..processing.labeling import LABELS
from .leakage import find_feature_leaks

REQUIRED = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")


def validate(events: list[dict]) -> dict:
    """Check shared schema, timestamps, IDs, labels, finite values, and feature leakage."""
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
        try:
            from datetime import datetime
            datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            issues.append(f"Row {index}: invalid ISO 8601 timestamp")
        if not isinstance(row["features"], dict):
            issues.append(f"Row {index}: features must be an object")
            continue
        for key, value in row["features"].items():
            if isinstance(value, float) and not math.isfinite(value):
                issues.append(f"Row {index}: non-finite value in {key}")
    issues.extend(find_feature_leaks(events))
    labels = Counter(row.get("label", "invalid") for row in events)
    return {"valid": not issues, "issues": issues, "rows": len(events),
            "label_counts": dict(labels), "duplicate_event_ids": len(ids) - len(set(ids)),
            "empty": not events}
