from __future__ import annotations
import math
from typing import Any


def clean_events(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Drop malformed envelopes and recursively replace non-finite numbers with None."""
    cleaned = []
    required = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")
    for row in rows:
        if not isinstance(row, dict) or any(key not in row for key in required):
            continue
        item = dict(row)
        item["features"] = {key: (None if isinstance(value, float) and not math.isfinite(value) else value)
                            for key, value in row["features"].items()}
        cleaned.append(item)
    return cleaned
