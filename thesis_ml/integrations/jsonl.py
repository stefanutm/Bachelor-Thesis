from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any

from ..common import LABELS


def _event_id(source: str, index: int, record: dict[str, Any]) -> str:
    raw = json.dumps([source, index, record], sort_keys=True, default=str).encode()
    return hashlib.sha256(raw).hexdigest()[:32]


def import_jsonl(path: str | Path, source: str) -> list[dict[str, Any]]:
    """Normalize a local exported JSONL file; this function never opens a network connection."""
    rows = []
    for index, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        raw = json.loads(line)
        if not isinstance(raw, dict):
            raise ValueError(f"line {index + 1} must contain a JSON object")
        stamp = raw.get("timestamp") or raw.get("@timestamp") or raw.get("time")
        try:
            parsed = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"line {index + 1} has no valid ISO timestamp") from exc
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        label = raw.get("label", "benign")
        if label not in LABELS:
            raise ValueError(f"line {index + 1} has unsupported label")
        features = raw.get("features")
        if not isinstance(features, dict):
            features = {key: value for key, value in raw.items()
                        if key not in {"timestamp", "@timestamp", "time", "label", "scenario_id"}}
        rows.append({"event_id": _event_id(source, index, raw),
                     "timestamp": parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
                     "source": source, "event_type": str(raw.get("event_type", "lab_event")),
                     "severity": str(raw.get("severity", "low")), "features": features,
                     "label": label, "scenario_id": str(raw.get("scenario_id", f"{source}-{index}"))})
    return rows
