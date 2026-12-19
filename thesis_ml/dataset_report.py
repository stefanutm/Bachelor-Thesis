from __future__ import annotations
from pathlib import Path
from typing import Any


def save_label_chart(events: list[dict[str, Any]], output_path: str | Path) -> bool:
    """Write a label-count chart when optional matplotlib is installed."""
    from collections import Counter
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    counts = Counter(row.get("label", "invalid") for row in events)
    labels = sorted(counts)
    figure, axis = plt.subplots(figsize=(7, 4))
    axis.bar(labels, [counts[label] for label in labels], color="#3569a8")
    axis.set(title="Synthetic dataset label distribution", xlabel="Label", ylabel="Events")
    axis.tick_params(axis="x", labelrotation=15)
    figure.tight_layout()
    figure.savefig(output_path, dpi=150)
    plt.close(figure)
    return True
