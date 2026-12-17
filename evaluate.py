"""Model evaluation, comparison, and metadata persistence for PhishGuard AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from config import METADATA_PATH


def compute_classification_metrics(
    y_true: np.ndarray | list[int],
    y_pred: np.ndarray | list[int],
    y_prob: np.ndarray | list[float] | None = None,
) -> dict[str, Any]:
    """Compute binary classification metrics and confusion matrix on evaluation data."""
    accuracy = float(accuracy_score(y_true, y_pred))
    precision = float(precision_score(y_true, y_pred, pos_label=1, zero_division=0))
    recall = float(recall_score(y_true, y_pred, pos_label=1, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, pos_label=1, zero_division=0))

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist()
    report = classification_report(
        y_true,
        y_pred,
        labels=[0, 1],
        target_names=["Safe Email", "Phishing Email"],
        output_dict=True,
        zero_division=0,
    )

    metrics: dict[str, Any] = {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": cm,
        "classification_report": report,
    }

    if y_prob is not None:
        auc = float(roc_auc_score(y_true, y_prob))
        metrics["roc_auc"] = round(auc, 4)

    return metrics


def select_best_model(model_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Select the highest-performing model based on held-out F1, Recall, and Accuracy."""
    if not model_results:
        raise ValueError("Cannot select best model from an empty results list.")

    return max(
        model_results,
        key=lambda item: (
            item["metrics"]["f1_score"],
            item["metrics"]["recall"],
            item["metrics"]["accuracy"],
        ),
    )


def save_evaluation_metadata(metadata: dict[str, Any], path: Path = METADATA_PATH) -> Path:
    """Persist training metadata, dataset stats, and model comparison results as JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2)
    return path


def load_evaluation_metadata(path: Path = METADATA_PATH) -> dict[str, Any] | None:
    """Load persisted evaluation metadata if present and valid."""
    path = Path(path)
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            return data
    except (OSError, json.JSONDecodeError):
        return None
    return None
