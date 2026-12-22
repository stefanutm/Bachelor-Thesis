from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import random
from pathlib import Path

from .processing.merging import merge
from .reporting.export import export
from .economics import generators as econ
from .generators import authentication, endpoint, firewall, ids, network
from .validation.quality import validate

GENERATORS = {
    "network": network.generate,
    "auth": authentication.generate,
    "endpoint": endpoint.generate,
    "ids": ids.generate,
    "firewall": firewall.generate,
    "financial_impact": econ.financial_impact,
    "security_budget": econ.security_budget,
    "business_continuity": econ.business_continuity,
    "transaction": econ.transactions,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a reproducible synthetic thesis dataset")
    parser.add_argument("--config", default="configs/dataset_config.json")
    parser.add_argument("--output", default="datasets/synthetic")
    parser.add_argument("--rows", type=int, help="Approximate total rows across selected sources")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--start-time")
    parser.add_argument("--sources", nargs="+", choices=sorted(GENERATORS))
    parser.add_argument("--formats", nargs="+", choices=("csv", "json", "parquet"))
    args = parser.parse_args()
    try:
        config = json.loads(Path(args.config).read_text(encoding="utf-8")) if args.config else {}
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(f"cannot read config {args.config}: {exc}")
    rows = args.rows if args.rows is not None else config.get("rows", 500)
    seed = args.seed if args.seed is not None else config.get("seed", 42)
    start_text = args.start_time or config.get("start_time", "2025-01-01T00:00:00Z")
    sources = args.sources or config.get("sources", list(GENERATORS))
    formats = args.formats or config.get("formats", ["csv", "json"])
    if not isinstance(rows, int) or rows < 1:
        parser.error("--rows must be at least 1")
    if not isinstance(seed, int):
        parser.error("seed must be an integer")
    if not sources or any(source not in GENERATORS for source in sources):
        parser.error("config contains an unknown or empty source list")
    if not formats or any(value not in ("csv", "json", "parquet") for value in formats):
        parser.error("config contains an unsupported export format")
    start = datetime.fromisoformat(start_text.replace("Z", "+00:00"))
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    rng = random.Random(seed)
    base, remainder = divmod(rows, len(sources))
    collections = []
    for index, name in enumerate(sources):
        count = base + (1 if index < remainder else 0)
        if count:
            collections.append(GENERATORS[name](count, rng, start))
    events = merge(*collections)
    quality = validate(events)
    if not quality["valid"]:
        raise SystemExit("Generated dataset failed validation: " + "; ".join(quality["issues"]))
    manifest = export(events, args.output, tuple(formats), seed)
    print(json.dumps({"output": str(Path(args.output).resolve()), "rows": len(events),
                      "label_counts": quality["label_counts"], "manifest": manifest}, indent=2))


if __name__ == "__main__":
    main()
