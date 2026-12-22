from __future__ import annotations
import math
from typing import Any


def clean_events(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Drop malformed envelopes and recursively replace non-finite numbers with None."""
    def clean_value(value: Any) -> Any:
        if isinstance(value, float) and not math.isfinite(value):
            return None
        if isinstance(value, dict):
            return {key: clean_value(item) for key, item in value.items()}
        if isinstance(value, list):
            return [clean_value(item) for item in value]
        return value
    cleaned = []
    required = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")
    for row in rows:
        if not isinstance(row, dict) or any(key not in row for key in required):
            continue
        item = dict(row)
        item["features"] = clean_value(row["features"])
        cleaned.append(item)
    return cleaned
