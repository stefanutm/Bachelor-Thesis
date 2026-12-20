from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from ..processing.labeling import sample_label


def generate(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = sample_label(rng, (.8, .15, .05))
        rows.append(event(rng, "synthetic_firewall", "firewall_decision", label, {
            "action": "deny" if label == "malicious-simulated" else rng.choice(("allow", "allow", "deny")),
            "protocol": rng.choice(("TCP", "UDP")),
            "destination_port": rng.choice((53, 80, 443, 445, 3389, 8080)),
            "bytes": rng.randint(64, 90000), "rule_group": rng.choice(("web", "dns", "internal", "remote_access")),
            "connections_last_5m": rng.randint(1, 100 if label != "benign" else 15),
        }, time_at(start, rng, i * 5), f"firewall-{i // 6:05d}"))
    return rows
