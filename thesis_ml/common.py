from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import hashlib
import json
import random
import uuid

LABELS = ("benign", "suspicious", "malicious-simulated")
SEVERITIES = ("low", "medium", "high", "critical")


def event(rng: random.Random, source: str, event_type: str, label: str,
          features: dict[str, Any], timestamp: datetime, scenario_id: str | None = None,
          severity: str | None = None) -> dict[str, Any]:
    if label not in LABELS:
        raise ValueError(f"Unsupported label: {label}")
    stable = json.dumps([source, event_type, label, features, timestamp.isoformat(), scenario_id],
                        sort_keys=True, default=str)
    event_id = str(uuid.UUID(hashlib.md5(stable.encode(), usedforsecurity=False).hexdigest()))
    return {
        "event_id": event_id,
        "timestamp": timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source": source,
        "event_type": event_type,
        "severity": severity or ("low" if label == "benign" else "medium" if label == "suspicious" else "high"),
        "features": features,
        "label": label,
        "scenario_id": scenario_id or f"scenario-{event_id[:8]}",
    }


def time_at(start: datetime, rng: random.Random, offset_seconds: int) -> datetime:
    from datetime import timedelta
    return start + timedelta(seconds=offset_seconds + rng.randrange(0, 60))
