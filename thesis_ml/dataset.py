from __future__ import annotations
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

from .validation.dataset_validator import validate
from .dataset_report import save_label_chart


def merge(*collections: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge source event lists and order them deterministically by timestamp then id."""
    rows = [row for collection in collections for row in collection]
    return sorted(rows, key=lambda row: (row["timestamp"], row["event_id"]))


def report(events: list[dict[str, Any]]) -> dict[str, Any]:
    labels = Counter(row.get("label", "invalid") for row in events)
    sources = Counter(row.get("source", "unknown") for row in events)
    types = Counter(row.get("event_type", "unknown") for row in events)
    return {"row_count": len(events), "label_distribution": dict(sorted(labels.items())),
            "source_distribution": dict(sorted(sources.items())),
            "event_type_distribution": dict(sorted(types.items())),
            "validation": validate(events)}


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export(events: list[dict[str, Any]], output_dir: str | Path, formats: tuple[str, ...] = ("csv", "json"),
           seed: int = 42) -> dict[str, Any]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    if "json" in formats:
        path = out / "events.json"
        path.write_text(json.dumps(events, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written.append(path)
    if "csv" in formats:
        path = out / "events.csv"
        columns = ("event_id", "timestamp", "source", "event_type", "severity", "features", "label", "scenario_id")
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            for row in events:
                writer.writerow({**row, "features": json.dumps(row["features"], sort_keys=True, ensure_ascii=False)})
        written.append(path)
    if "parquet" in formats:
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError as exc:
            raise RuntimeError("Parquet export requires optional dependency pyarrow") from exc
        path = out / "events.parquet"
        normalized = [{**row, "features": json.dumps(row["features"], sort_keys=True)} for row in events]
        pq.write_table(pa.Table.from_pylist(normalized), path)
        written.append(path)
    summary = report(events)
    report_path = out / "report.json"
    report_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    written.append(report_path)
    chart_path = out / "label_distribution.png"
    if save_label_chart(events, chart_path):
        written.append(chart_path)
    manifest = {
        "dataset_version": "0.1.0",
        "seed": seed, "row_count": len(events), "schema_version": "1.0",
        "label_counts": summary["label_distribution"],
        "files": {path.name: {"sha256": _sha(path), "bytes": path.stat().st_size} for path in written},
        "provenance": "synthetic_only",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest
