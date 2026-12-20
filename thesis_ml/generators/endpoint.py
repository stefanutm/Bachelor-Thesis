from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from ..processing.labeling import sample_label


def generate(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = sample_label(rng, (0.82, 0.14, 0.04))
        rows.append(event(rng, "synthetic_endpoint", "endpoint_telemetry", label, {
            "os_family": rng.choice(("windows", "linux")),
            "event_kind": rng.choice(("process_start", "service_change", "config_change", "resource_sample")),
            "process_category": rng.choice(("browser", "office", "system", "admin_tool")),
            "cpu_percent": round(rng.uniform(1, 95 if label != "benign" else 65), 2),
            "memory_mb": rng.randint(80, 6000),
            "is_privileged": int(label == "malicious-simulated" or rng.random() < .08),
            "change_count_1h": rng.randint(0, 18 if label != "benign" else 4),
        }, time_at(start, rng, i * 11), f"endpoint-{i // 5:05d}"))
    return rows
