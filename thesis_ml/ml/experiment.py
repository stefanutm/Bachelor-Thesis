from __future__ import annotations
import argparse
import json
from pathlib import Path

from .training import train_classifier, train_anomaly_detector
from .evaluation import evaluate_classifier, evaluate_anomaly


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate a scenario-split baseline")
    parser.add_argument("--input", required=True, help="JSON event dataset exported by this package")
    parser.add_argument("--output", default="reports/evaluation.json")
    parser.add_argument("--model", choices=("random_forest", "logistic_regression", "isolation_forest"),
                        default="random_forest")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    events = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(events, list):
        parser.error("input JSON must be an event array")
    bundle = (train_anomaly_detector(events, args.seed) if args.model == "isolation_forest"
              else train_classifier(events, args.model, args.seed))
    metrics = evaluate_anomaly(bundle) if args.model == "isolation_forest" else evaluate_classifier(bundle)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"model": args.model, "seed": args.seed, "metrics": metrics},
                                 indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
