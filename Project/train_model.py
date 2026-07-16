import os
import pickle
import logging
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from xgboost import XGBClassifier

from config import config
from utils.preprocessing import preprocess_pipeline
from utils.evaluation import evaluate_model, print_comparison_table, select_best_model

warnings.filterwarnings("ignore")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def save_artifact(obj, path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(obj, f)
    logger.info("Saved → %s", path)


def plot_correlation_heatmap(df: pd.DataFrame):
    plt.figure(figsize=(10, 8))
    sns.heatmap(df.corr(), annot=True, fmt=".2f", cmap="coolwarm", linewidths=0.5)
    plt.title("Feature Correlation Heatmap")
    plt.tight_layout()
    os.makedirs("static/images", exist_ok=True)
    plt.savefig("static/images/correlation_heatmap.png", dpi=100)
    plt.close()


def plot_feature_importance(model, feature_cols: list):
    if not hasattr(model, "feature_importances_"):
        return
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    plt.figure(figsize=(10, 6))
    plt.bar(range(len(feature_cols)), importances[indices], color="steelblue")
    plt.xticks(range(len(feature_cols)), [feature_cols[i] for i in indices], rotation=45, ha="right")
    plt.title("Feature Importance")
    plt.tight_layout()
    plt.savefig("static/images/feature_importance.png", dpi=100)
    plt.close()


def plot_model_comparison(results: list):
    names   = [r["name"] for r in results]
    metrics = ["accuracy", "precision", "recall", "f1"]
    x       = np.arange(len(names))
    width   = 0.2

    fig, ax = plt.subplots(figsize=(12, 6))
    for i, metric in enumerate(metrics):
        vals = [r[metric] for r in results]
        ax.bar(x + i * width, vals, width, label=metric.capitalize())

    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(names, rotation=15, ha="right")
    ax.set_ylabel("Score (%)")
    ax.set_title("Model Comparison")
    ax.legend()
    ax.set_ylim(0, 110)
    plt.tight_layout()
    plt.savefig("static/images/model_comparison.png", dpi=100)
    plt.close()


def plot_confusion_matrix(cm: list, model_name: str):
    plt.figure(figsize=(6, 5))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=["No Flood", "Flood"],
        yticklabels=["No Flood", "Flood"],
    )
    plt.title(f"Confusion Matrix — {model_name}")
    plt.ylabel("Actual")
    plt.xlabel("Predicted")
    plt.tight_layout()
    plt.savefig("static/images/confusion_matrix.png", dpi=100)
    plt.close()


def train():
    logger.info("Starting model training pipeline …")

    X_train, X_test, y_train, y_test, scaler, df = preprocess_pipeline(
        config.DATASET_PATH,
        config.FEATURE_COLUMNS,
        config.TARGET_COLUMN,
        config.TEST_SIZE,
        config.RANDOM_STATE,
    )

    plot_correlation_heatmap(df[config.FEATURE_COLUMNS + [config.TARGET_COLUMN]])

    models = {
        "Decision Tree":  DecisionTreeClassifier(random_state=config.RANDOM_STATE),
        "Random Forest":  RandomForestClassifier(n_estimators=100, random_state=config.RANDOM_STATE),
        "KNN":            KNeighborsClassifier(n_neighbors=5),
        "XGBoost":        XGBClassifier(
                              n_estimators=100,
                              random_state=config.RANDOM_STATE,
                              eval_metric="logloss",
                              verbosity=0,
                          ),
    }

    results = []
    trained = {}
    for name, model in models.items():
        logger.info("Training %s …", name)
        model.fit(X_train, y_train)
        metrics = evaluate_model(model, X_test, y_test, name)
        results.append(metrics)
        trained[name] = model

    print_comparison_table(results)

    best_model, best_metrics = select_best_model(trained, results)
    print(f"\nBest Model: {best_metrics['name']}  |  Accuracy: {best_metrics['accuracy']}%\n")

    save_artifact(best_model, config.MODEL_PATH)
    save_artifact(scaler,     config.SCALER_PATH)

    plot_feature_importance(best_model, config.FEATURE_COLUMNS)
    plot_model_comparison(results)
    plot_confusion_matrix(best_metrics["confusion_matrix"], best_metrics["name"])

    import json
    os.makedirs("static/images", exist_ok=True)
    with open("static/images/model_results.json", "w") as f:
        json.dump(results, f, indent=2)

    logger.info("Training complete.")
    return best_metrics


if __name__ == "__main__":
    train()
