from __future__ import annotations
from collections import Counter
from typing import Any
from ..validation.quality import validate


def report(events: list[dict[str, Any]]) -> dict[str, Any]:
    labels = Counter(row.get("label", "invalid") for row in events)
    sources = Counter(row.get("source", "unknown") for row in events)
    types = Counter(row.get("event_type", "unknown") for row in events)
    return {"row_count": len(events), "label_distribution": dict(sorted(labels.items())),
            "source_distribution": dict(sorted(sources.items())),
            "event_type_distribution": dict(sorted(types.items())),
            "validation": validate(events)}
