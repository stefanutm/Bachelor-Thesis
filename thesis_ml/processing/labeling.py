from __future__ import annotations
import random

LABELS = ("benign", "suspicious", "malicious-simulated")


def sample_label(rng: random.Random, weights: tuple[float, float, float]) -> str:
    """Draw a scenario label from non-negative weights in LABELS order."""
    if len(weights) != len(LABELS) or any(weight < 0 for weight in weights) or sum(weights) <= 0:
        raise ValueError("Provide three non-negative label weights with a positive sum")
    return rng.choices(LABELS, weights=weights, k=1)[0]
