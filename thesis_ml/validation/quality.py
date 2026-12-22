from __future__ import annotations
from collections import Counter
import math
from ..processing.labeling import LABELS
from .leakage import find_feature_leaks

REQUIRED = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")


def validate(events: list[dict]) -> dict:
    """Check shared schema, timestamps, IDs, labels, finite values, and feature leakage."""
    issues: list[str] = []
    ids = [row.get("event_id") for row in events if isinstance(row, dict) and isinstance(row.get("event_id"), str)]
    if len(ids) != len(set(ids)):
        issues.append("Duplicate event_id values")
    for index, row in enumerate(events):
        if not isinstance(row, dict):
            issues.append(f"Row {index}: event must be an object")
            continue
        missing = [key for key in REQUIRED if key not in row]
        if missing:
            issues.append(f"Row {index}: missing {', '.join(missing)}")
            continue
        if not isinstance(row["label"], str) or row["label"] not in LABELS:
            issues.append(f"Row {index}: invalid label")
        for field in ("event_id", "timestamp", "source", "event_type", "severity", "scenario_id"):
            if not isinstance(row[field], str) or not row[field].strip():
                issues.append(f"Row {index}: {field} must be a non-empty string")
        try:
            from datetime import datetime
            datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            issues.append(f"Row {index}: invalid ISO 8601 timestamp")
        if not isinstance(row["features"], dict):
            issues.append(f"Row {index}: features must be an object")
            continue
        for key, value in row["features"].items():
            if not isinstance(key, str):
                issues.append(f"Row {index}: feature names must be strings")
            if isinstance(value, float) and not math.isfinite(value):
                issues.append(f"Row {index}: non-finite value in {key}")
            if value is not None and not isinstance(value, (str, int, float, bool, list, dict)):
                issues.append(f"Row {index}: unsupported feature value type in {key}")
    issues.extend(find_feature_leaks(events))
    labels = Counter(row.get("label", "invalid") if isinstance(row, dict) and isinstance(row.get("label", "invalid"), str)
                     else "invalid" for row in events)
    return {"valid": not issues, "issues": issues, "rows": len(events),
            "label_counts": dict(labels), "duplicate_event_ids": len(ids) - len(set(ids)),
            "empty": not events}
