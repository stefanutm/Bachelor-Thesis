from __future__ import annotations
from typing import Any
import random

from .feature_engineering import apply_one_hot, model_rows, numeric_encoding


def train_classifier(events: list[dict], model: str = "random_forest", seed: int = 42) -> dict[str, Any]:
    """Train a small reproducible sklearn classifier; preprocessing fits on train only."""
    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
    except ImportError as exc:
        raise RuntimeError("ML training requires the optional 'ml' dependencies") from exc
    from ..validation.splitting import split_by_scenario
    train_events, test_events = split_by_scenario(events, .2, seed)
    if not train_events or not test_events:
        raise ValueError("Training requires at least two distinct scenarios")
    train_rows, category_map = numeric_encoding(model_rows(train_events))
    test_rows = apply_one_hot(model_rows(test_events), category_map)
    if model == "logistic_regression":
        from .normalization import fit_standardizer, apply_standardizer, impute_numeric
        train_rows, fills = impute_numeric(train_rows)
        test_rows = [{key: fills.get(key, value) if value is None else value for key, value in row.items()}
                     for row in test_rows]
        parameters = fit_standardizer(train_rows)
        train_rows = apply_standardizer(train_rows, parameters)
        test_rows = apply_standardizer(test_rows, parameters)
    columns = sorted({key for row in train_rows + test_rows for key in row if key != "label"})
    def matrix(rows):
        return [[float(row.get(column) or 0) for column in columns] for row in rows]
    labels = [row["label"] for row in train_rows]
    if model == "random_forest":
        estimator = RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=seed)
    elif model == "logistic_regression":
        estimator = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed)
    else:
        raise ValueError("model must be random_forest or logistic_regression")
    estimator.fit(matrix(train_rows), labels)
    return {"estimator": estimator, "columns": columns, "category_map": category_map,
            "test_rows": test_rows, "test_labels": [row["label"] for row in test_rows]}


def train_anomaly_detector(events: list[dict], seed: int = 42):
    """Fit Isolation Forest on benign training scenarios only."""
    try:
        from sklearn.ensemble import IsolationForest
    except ImportError as exc:
        raise RuntimeError("Anomaly detection requires the optional 'ml' dependencies") from exc
    from ..validation.splitting import split_by_scenario
    train, test = split_by_scenario(events, .2, seed)
    normal = [event for event in train if event.get("label") == "benign"]
    if len(normal) < 2 or not test:
        raise ValueError("Anomaly detection needs at least two benign training events and a test scenario")
    rows, maps = numeric_encoding(model_rows(normal))
    test_rows = apply_one_hot(model_rows(test), maps)
    columns = sorted({key for row in rows + test_rows for key in row if key != "label"})
    matrix = lambda values: [[float(row.get(c) or 0) for c in columns] for row in values]
    estimator = IsolationForest(random_state=seed, contamination="auto")
    estimator.fit(matrix(rows))
    return {"estimator": estimator, "columns": columns, "test_rows": test_rows,
            "test_labels": [row["label"] for row in test_rows]}
