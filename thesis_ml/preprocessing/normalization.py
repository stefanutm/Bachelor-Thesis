from __future__ import annotations
from statistics import median
from typing import Any


def impute_numeric(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, float]]:
    """Replace missing numeric values with per-column medians; all-missing columns use 0."""
    columns = {key for row in rows for key, value in row.items()
               if key != "label" and (value is None or isinstance(value, (int, float)))}
    fills = {}
    for key in columns:
        values = [float(row[key]) for row in rows if isinstance(row.get(key), (int, float))]
        fills[key] = median(values) if values else 0.0
    result = []
    for row in rows:
        result.append({key: (fills[key] if value is None and key in fills else value)
                       for key, value in row.items()})
    return result, fills


def fit_standardizer(train_rows: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Fit z-score parameters on training rows only."""
    from math import sqrt
    columns = {key for row in train_rows for key, value in row.items()
               if key != "label" and isinstance(value, (int, float))}
    params: dict[str, dict[str, float]] = {}
    for key in columns:
        values = [float(row[key]) for row in train_rows if isinstance(row.get(key), (int, float))]
        mean = sum(values) / len(values) if values else 0.0
        scale = sqrt(sum((value - mean) ** 2 for value in values) / len(values)) if values else 0.0
        params[key] = {"mean": mean, "scale": scale or 1.0}
    return params


def apply_standardizer(rows: list[dict[str, Any]], params: dict[str, dict[str, float]]) -> list[dict[str, Any]]:
    """Apply training parameters to train or held-out rows."""
    return [{key: ((float(value) - params[key]["mean"]) / params[key]["scale"]
                  if key in params and isinstance(value, (int, float)) else value)
             for key, value in row.items()} for row in rows]


def standardize(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, dict[str, float]]]:
    """Convenience for exploratory work; use fit/apply after splitting for evaluation."""
    params = fit_standardizer(rows)
    return apply_standardizer(rows, params), params
