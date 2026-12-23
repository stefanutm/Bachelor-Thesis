from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
from typing import Any

LABELS = ("benign", "suspicious", "malicious-simulated")


def load_events(path: str | Path) -> list[dict[str, Any]]:
    """Load this repository's canonical JSON or CSV dataset export."""
    source = Path(path)
    if source.suffix.lower() == ".json":
        payload = json.loads(source.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and isinstance(payload.get("events"), list):
            payload = payload["events"]
        if not isinstance(payload, list):
            raise ValueError(f"{source} must contain a JSON array of events")
        events = payload
    elif source.suffix.lower() == ".csv":
        with source.open(encoding="utf-8-sig", newline="") as stream:
            events = list(csv.DictReader(stream))
        for event in events:
            try:
                event["features"] = json.loads(event.get("features") or "{}")
            except json.JSONDecodeError as exc:
                raise ValueError(f"{source} contains invalid JSON in a features cell") from exc
    else:
        raise ValueError("dataset input must be an events.json or events.csv export")

    for index, event in enumerate(events):
        if not isinstance(event, dict) or not isinstance(event.get("features"), dict):
            raise ValueError(f"event at row {index} must have an object-valued features field")
        if not all(key in event for key in ("event_id", "timestamp", "source", "event_type", "severity")):
            raise ValueError(f"event at row {index} is missing canonical envelope fields")
        if event.get("label") is not None and event["label"] not in LABELS:
            raise ValueError(f"event at row {index} has an unsupported reference label")
    return events


def event_prompt(event: dict[str, Any]) -> str:
    """Build the inference prompt without IDs, scenario IDs, or the reference label."""
    features = json.dumps(event["features"], sort_keys=True, ensure_ascii=True)
    return (
        "### Task: assess a synthetic cyber event.\\n"
        f"Source: {event['source']}\\nType: {event['event_type']}\\n"
        f"Severity: {event['severity']}\\nFeatures: {features}\\n"
        "Assessment:"
    )


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify_with_gguf(event: dict[str, Any], model: str | Path, llama_cli: str,
                       grammar: str | Path, timeout: int = 60) -> str:
    command = [
        llama_cli, "-m", str(model), "-p", event_prompt(event), "-n", "16",
        "--no-display-prompt", "--simple-io", "--grammar-file", str(grammar),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode:
        raise RuntimeError(f"llama-cli failed for {event['event_id']}: {result.stderr[-1200:]}")
    matches = re.findall(r"malicious-simulated|suspicious|benign", result.stdout)
    if not matches:
        raise RuntimeError(f"llama-cli returned no valid class for {event['event_id']}")
    return matches[-1]
