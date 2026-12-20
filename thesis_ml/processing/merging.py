from __future__ import annotations
from typing import Any


def merge(*collections: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge source event lists and order them deterministically by timestamp then id."""
    rows = [row for collection in collections for row in collection]
    return sorted(rows, key=lambda row: (row["timestamp"], row["event_id"]))
