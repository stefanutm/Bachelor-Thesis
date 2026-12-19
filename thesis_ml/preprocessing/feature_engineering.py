from __future__ import annotations
from typing import Any

METADATA = {"event_id", "timestamp", "source", "event_type", "severity", "label", "scenario_id"}


def model_rows(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten predictors while excluding identifiers and target/partition metadata."""
    return [{**event["features"], "label": event["label"]} for event in events]


def numeric_encoding(rows: list[dict[str, Any]]) -> tuple[list[dict[str, float | int | None]], dict[str, dict[str, int]]]:
    """Fit category maps and one-hot encode rows. For evaluation, fit on train rows only."""
    categories: dict[str, list[str]] = {}
    for row in rows:
        for key, value in row.items():
            if isinstance(value, str) and key != "label":
                categories.setdefault(key, []).append(value)
    maps = {key: {value: index for index, value in enumerate(sorted(set(values)))}
            for key, values in categories.items()}
    return apply_one_hot(rows, maps), maps


def apply_one_hot(rows: list[dict[str, Any]], maps: dict[str, dict[str, int]]) -> list[dict[str, float | int | None]]:
    """Apply training category maps; unseen categories become all-zero columns."""
    encoded: list[dict[str, float | int | None]] = []
    for row in rows:
        result: dict[str, float | int | None] = {}
        for key, value in row.items():
            if key in maps and isinstance(value, str):
                result.update({f"{key}__{category}": int(value == category) for category in maps[key]})
            else:
                result[key] = value
        encoded.append(result)
    return encoded
