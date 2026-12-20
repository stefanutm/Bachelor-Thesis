from __future__ import annotations
import random
from datetime import datetime
from ..common import event, time_at
from ..processing.labeling import sample_label


def generate(count: int, rng: random.Random, start: datetime) -> list[dict]:
    rows = []
    for i in range(count):
        label = sample_label(rng, (0.76, 0.18, 0.06))
        success = label == "benign" or (label == "suspicious" and rng.random() < 0.35)
        attempts = rng.randint(1, 3) if label == "benign" else rng.randint(3, 12)
        features = {
            "user_id": f"user_{rng.randint(1, 80):03d}",
            "auth_type": rng.choice(("interactive", "network", "service", "remote")),
            "success": int(success), "account_locked": int(not success and attempts >= 8),
            "attempts_last_10m": attempts,
            "source_ip": f"203.0.113.{rng.randint(1, 254)}",
            "hour_utc": (i * 3) % 24,
        }
        rows.append(event(rng, "synthetic_auth", "authentication", label, features,
                          time_at(start, rng, i * 13), f"auth-{i // 4:05d}"))
    return rows
