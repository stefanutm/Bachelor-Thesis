from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import random
from pathlib import Path

from .dataset import export, merge
from .economics import generators as econ
from .generators import auth_generator, firewall_generator, ids_generator, network_generator, system_generator
from .validation.dataset_validator import validate

GENERATORS = {
    "network": network_generator.generate,
    "auth": auth_generator.generate,
    "endpoint": system_generator.generate,
    "ids": ids_generator.generate,
    "firewall": firewall_generator.generate,
    "financial_impact": econ.financial_impact,
    "security_budget": econ.security_budget,
    "business_continuity": econ.business_continuity,
    "transaction": econ.transactions,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a reproducible synthetic thesis dataset")
    parser.add_argument("--output", default="datasets/synthetic")
    parser.add_argument("--rows", type=int, default=500, help="Approximate total rows across selected sources")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start-time", default="2025-01-01T00:00:00Z")
    parser.add_argument("--sources", nargs="+", choices=sorted(GENERATORS), default=list(GENERATORS))
    parser.add_argument("--formats", nargs="+", choices=("csv", "json", "parquet"), default=("csv", "json"))
    args = parser.parse_args()
    if args.rows < 1:
        parser.error("--rows must be at least 1")
    start = datetime.fromisoformat(args.start_time.replace("Z", "+00:00"))
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    rng = random.Random(args.seed)
    base, remainder = divmod(args.rows, len(args.sources))
    collections = []
    for index, name in enumerate(args.sources):
        count = base + (1 if index < remainder else 0)
        if count:
            collections.append(GENERATORS[name](count, rng, start))
    events = merge(*collections)
    quality = validate(events)
    if not quality["valid"]:
        raise SystemExit("Generated dataset failed validation: " + "; ".join(quality["issues"]))
    manifest = export(events, args.output, tuple(args.formats), args.seed)
    print(json.dumps({"output": str(Path(args.output).resolve()), "rows": len(events),
                      "label_counts": quality["label_counts"], "manifest": manifest}, indent=2))


if __name__ == "__main__":
    main()
