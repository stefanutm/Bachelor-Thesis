from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from ..processing.labeling import sample_label


def generate(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    protocols = ("TCP", "UDP", "ICMP")
    for i in range(count):
        label = sample_label(rng, (0.75, 0.18, 0.07))
        anomaly = label != "benign"
        features = {
            "protocol": rng.choice(protocols),
            "duration_seconds": round(rng.expovariate(1 / (18 if anomaly else 7)), 3),
            "bytes_sent": rng.randint(3000, 180000 if anomaly else 45000),
            "bytes_received": rng.randint(200, 50000),
            "packets_sent": rng.randint(20, 800 if anomaly else 180),
            "packets_received": rng.randint(5, 400),
            "source_port": rng.randint(1024, 65535),
            "destination_port": rng.choice((22, 53, 80, 443, 445, 3389, 8080)),
            "connections_last_5m": rng.randint(20, 150 if anomaly else 25),
            "src_ip": f"192.0.2.{rng.randint(1, 254)}",
            "dst_ip": f"198.51.100.{rng.randint(1, 254)}",
        }
        rows.append(event(rng, "synthetic_network", "network_connection", label, features,
                          time_at(start, rng, i * 7), f"network-{i // 5:05d}"))
    return rows
