from __future__ import annotations
import random


def split_by_scenario(events: list[dict], test_fraction: float = .2,
                      seed: int = 42) -> tuple[list[dict], list[dict]]:
    """Split whole scenarios to keep correlated events in one partition."""
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    groups = sorted({row["scenario_id"] for row in events})
    random.Random(seed).shuffle(groups)
    # Keep both partitions non-empty whenever two or more scenarios exist.
    test_count = min(len(groups) - 1, max(1, round(len(groups) * test_fraction))) if len(groups) > 1 else 0
    test_groups = set(groups[:test_count])
    return ([row for row in events if row["scenario_id"] not in test_groups],
            [row for row in events if row["scenario_id"] in test_groups])
