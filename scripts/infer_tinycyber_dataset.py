from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

from thesis_ml.ml.tinycyber import LABELS, classify_with_gguf, load_events, sha256_file


def classification_metrics(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    scored = [row for row in rows if row["reference_label"] in LABELS]
    if not scored:
        return None
    confusion = {actual: {predicted: 0 for predicted in LABELS} for actual in LABELS}
    for row in scored:
        confusion[row["reference_label"]][row["prediction"]] += 1
    total = len(scored)
    correct = sum(confusion[label][label] for label in LABELS)
    per_class = {}
    for label in LABELS:
        tp = confusion[label][label]
        fp = sum(confusion[actual][label] for actual in LABELS if actual != label)
        fn = sum(confusion[label][predicted] for predicted in LABELS if predicted != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {"precision": precision, "recall": recall, "f1": f1,
                            "support": sum(confusion[label].values())}
    return {"count": total, "accuracy": correct / total, "macro_f1":
            sum(per_class[label]["f1"] for label in LABELS) / len(LABELS),
            "per_class": per_class, "confusion_matrix": confusion}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run TinyCyber GGUF predictions on this repository's events.json/events.csv export")
    parser.add_argument("--dataset", default="datasets/synthetic/events.json")
    parser.add_argument("--model", required=True, help="Path to TinyCyber-1M-Q4_K_M.gguf")
    parser.add_argument("--llama-cli", default="llama-cli", help="llama.cpp CLI executable")
    parser.add_argument("--grammar", default="configs/tinycyber_label.gbnf")
    parser.add_argument("--output", default="reports/tinycyber_predictions.json")
    parser.add_argument("--limit", type=int, help="Optional maximum rows for a quick run")
    parser.add_argument("--timeout", type=int, default=60, help="Per-event inference timeout in seconds")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.timeout < 1:
        parser.error("--timeout must be at least 1")

    dataset_path = Path(args.dataset)
    model_path = Path(args.model)
    grammar_path = Path(args.grammar)
    if not model_path.is_file():
        parser.error(f"model file not found: {model_path}")
    if not grammar_path.is_file():
        parser.error(f"grammar file not found: {grammar_path}")
    events = load_events(dataset_path)
    if args.limit is not None:
        events = events[:args.limit]

    predictions = []
    for index, event in enumerate(events, start=1):
        prediction = classify_with_gguf(event, model_path, args.llama_cli,
                                        grammar_path, args.timeout)
        predictions.append({
            "event_id": event["event_id"], "timestamp": event["timestamp"],
            "source": event["source"], "event_type": event["event_type"],
            "prediction": prediction, "reference_label": event.get("label"),
            "scenario_id": event.get("scenario_id"),
        })
        if index % 25 == 0 or index == len(events):
            print(f"processed {index}/{len(events)} events", file=sys.stderr)

    manifest_path = dataset_path.parent / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else None
    result = {
        "model": {"name": "TinyCyber-1M", "format": "GGUF", "quantization": "Q4_K_M",
                  "sha256": sha256_file(model_path)},
        "dataset": {"path": str(dataset_path), "sha256": sha256_file(dataset_path),
                    "manifest": manifest, "rows_scored": len(events)},
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "label_use": "reference_label is retained only for retrospective metrics; it is excluded from prompts",
        "metrics": classification_metrics(predictions),
        "predictions": predictions,
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(json.dumps({"output": str(output_path), "rows_scored": len(predictions),
                      "metrics": result["metrics"]}, indent=2))


if __name__ == "__main__":
    main()
