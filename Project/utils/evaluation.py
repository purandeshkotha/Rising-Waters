import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report, roc_auc_score
)
import logging

logger = logging.getLogger(__name__)


def evaluate_model(model, X_test, y_test, model_name: str = "Model") -> dict:
    y_pred = model.predict(X_test)
    y_prob = (
        model.predict_proba(X_test)[:, 1]
        if hasattr(model, "predict_proba")
        else None
    )

    metrics = {
        "name":      model_name,
        "accuracy":  round(accuracy_score(y_test, y_pred) * 100, 2),
        "precision": round(precision_score(y_test, y_pred, zero_division=0) * 100, 2),
        "recall":    round(recall_score(y_test, y_pred, zero_division=0) * 100, 2),
        "f1":        round(f1_score(y_test, y_pred, zero_division=0) * 100, 2),
        "roc_auc":   round(roc_auc_score(y_test, y_prob) * 100, 2) if y_prob is not None else None,
        "confusion_matrix":      confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred),
    }
    logger.info("%s → Acc: %.2f%% | F1: %.2f%%", model_name, metrics["accuracy"], metrics["f1"])
    return metrics


def print_comparison_table(results: list):
    header = f"{'Model':<25} {'Accuracy':>10} {'Precision':>10} {'Recall':>10} {'F1':>10} {'ROC-AUC':>10}"
    print("\n" + "=" * 80)
    print("MODEL COMPARISON")
    print("=" * 80)
    print(header)
    print("-" * 80)
    for r in results:
        roc = f"{r['roc_auc']}%" if r["roc_auc"] else "N/A"
        print(
            f"{r['name']:<25} {r['accuracy']:>9}% {r['precision']:>9}% "
            f"{r['recall']:>9}% {r['f1']:>9}% {roc:>10}"
        )
    print("=" * 80)


def select_best_model(models_dict: dict, results: list) -> tuple:
    best = max(results, key=lambda r: r["accuracy"])
    logger.info("Best model: %s (%.2f%%)", best["name"], best["accuracy"])
    return models_dict[best["name"]], best
