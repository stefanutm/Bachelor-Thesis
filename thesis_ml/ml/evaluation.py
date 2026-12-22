from __future__ import annotations
from typing import Any


def evaluate_classifier(bundle: dict[str, Any]) -> dict[str, Any]:
    try:
        from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                                     f1_score, precision_score, recall_score, roc_auc_score)
    except ImportError as exc:
        raise RuntimeError("Model evaluation requires the optional 'ml' dependencies") from exc
    estimator, rows = bundle["estimator"], bundle["test_rows"]
    columns = bundle["columns"]
    x = [[float(row.get(c) or 0) for c in columns] for row in rows]
    truth = bundle["test_labels"]
    predicted = estimator.predict(x)
    result = {"accuracy": accuracy_score(truth, predicted),
              "precision_macro": precision_score(truth, predicted, average="macro", zero_division=0),
              "recall_macro": recall_score(truth, predicted, average="macro", zero_division=0),
              "f1_macro": f1_score(truth, predicted, average="macro", zero_division=0),
              "confusion_matrix": confusion_matrix(truth, predicted, labels=estimator.classes_).tolist(),
              "classes": estimator.classes_.tolist(),
              "classification_report": classification_report(truth, predicted, output_dict=True, zero_division=0)}
    if hasattr(estimator, "predict_proba") and len(estimator.classes_) > 1:
        try:
            result["roc_auc_ovr_macro"] = roc_auc_score(truth, estimator.predict_proba(x),
                                                        labels=estimator.classes_, multi_class="ovr", average="macro")
        except ValueError:
            result["roc_auc_ovr_macro"] = None
    if hasattr(estimator, "feature_importances_"):
        result["feature_importance"] = dict(sorted(zip(columns, estimator.feature_importances_.tolist()),
                                                   key=lambda item: item[1], reverse=True))
    return result


def evaluate_anomaly(bundle: dict[str, Any]) -> dict[str, Any]:
    try:
        from sklearn.metrics import classification_report, confusion_matrix, f1_score, precision_score, recall_score
    except ImportError as exc:
        raise RuntimeError("Anomaly evaluation requires the optional 'ml' dependencies") from exc
    rows, cols = bundle["test_rows"], bundle["columns"]
    x = [[float(row.get(c) or 0) for c in cols] for row in rows]
    truth = [int(label != "benign") for label in bundle["test_labels"]]
    predicted = [int(value == -1) for value in bundle["estimator"].predict(x)]
    return {"precision": precision_score(truth, predicted, zero_division=0),
            "recall": recall_score(truth, predicted, zero_division=0),
            "f1": f1_score(truth, predicted, zero_division=0),
            "confusion_matrix": confusion_matrix(truth, predicted, labels=[0, 1]).tolist(),
            "classification_report": classification_report(truth, predicted, output_dict=True, zero_division=0)}
