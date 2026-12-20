from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from ..processing.labeling import sample_label


def generate(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    categories = ("policy", "anomaly", "scan_indicator", "unusual_volume")
    for i in range(count):
        label = sample_label(rng, (0.78, .17, .05))
        rows.append(event(rng, "synthetic_suricata", "ids_alert", label, {
            "signature_category": rng.choice(categories),
            "signature_id": f"SIM-{rng.randint(1000, 9999)}",
            "severity_score": rng.randint(1, 4),
            "flow_packets": rng.randint(2, 900),
            "flow_bytes": rng.randint(500, 300000),
            "transport": rng.choice(("TCP", "UDP", "ICMP")),
        }, time_at(start, rng, i * 9), f"ids-{i // 3:05d}"))
    return rows
