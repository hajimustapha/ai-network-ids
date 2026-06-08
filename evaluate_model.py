"""
evaluate_model.py
─────────────────
Standalone script to evaluate the saved IDS model on the NSL-KDD test set
and produce a confusion matrix, classification report, and ROC curve.

Usage
-----
  python evaluate_model.py --test_csv path/to/KDDTest+.csv
  python evaluate_model.py --test_csv path/to/KDDTest+.csv --label_col label

The script writes the following artefacts to ./evaluation_output/:
  - confusion_matrix.png
  - roc_curve.png
  - classification_report.txt
"""

import os
import sys
import argparse
import pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    roc_curve,
    roc_auc_score,
    ConfusionMatrixDisplay,
)

# ── Configuration ────────────────────────────────────────────────────────────

MODEL_DIR   = os.path.join(os.path.dirname(__file__), "model")
OUTPUT_DIR  = os.path.join(os.path.dirname(__file__), "evaluation_output")
CATEGORICALS = ["protocol_type", "service", "flag"]

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def load_pkl(filename: str):
    path = os.path.join(MODEL_DIR, filename)
    with open(path, "rb") as fh:
        return pickle.load(fh)


def preprocess(df: pd.DataFrame, feature_names, scaler, encoders):
    df = df.copy()
    for feat in CATEGORICALS:
        if feat in df.columns and feat in encoders:
            enc = encoders[feat]
            df[feat] = df[feat].apply(
                lambda v: v if v in enc.classes_ else enc.classes_[0]
            )
            df[feat] = enc.transform(df[feat].astype(str))
    df = df[feature_names]
    df = df.apply(pd.to_numeric, errors="coerce").fillna(0)
    return scaler.transform(df.values)


def map_labels(series: pd.Series) -> np.ndarray:
    """Convert string or int labels to binary 0/1."""
    if series.dtype == object:
        # 'normal' → 0, anything else → 1
        return (series.str.strip().str.lower() != "normal").astype(int).values
    else:
        # Assume 0 already means normal
        return (series != 0).astype(int).values


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Evaluate IDS model")
    parser.add_argument("--test_csv",  required=True, help="Path to the test CSV file")
    parser.add_argument("--label_col", default="label",
                        help="Name of the label column (default: label)")
    args = parser.parse_args()

    # Load artefacts
    print("[*] Loading model artefacts …")
    model         = load_pkl("ids_model.pkl")
    scaler        = load_pkl("scaler.pkl")
    encoders      = load_pkl("encoders.pkl")
    feature_names = load_pkl("feature_names.pkl")

    # Load test data
    print(f"[*] Loading test data from: {args.test_csv}")
    df = pd.read_csv(args.test_csv)
    print(f"    Rows: {len(df)}  |  Columns: {len(df.columns)}")

    if args.label_col not in df.columns:
        print(f"[!] Label column '{args.label_col}' not found. Available columns:")
        print("   ", list(df.columns[:20]))
        sys.exit(1)

    y_true = map_labels(df[args.label_col])
    X = preprocess(df.drop(columns=[args.label_col], errors="ignore"),
                   feature_names, scaler, encoders)

    # Predict
    print("[*] Running predictions …")
    y_pred  = model.predict(X)
    y_proba = model.predict_proba(X)[:, 1]

    # ── Classification report ────────────────────────────────────────────
    report = classification_report(
        y_true, y_pred, target_names=["Normal", "Attack"]
    )
    print("\n── Classification Report ──────────────────────────────────")
    print(report)

    report_path = os.path.join(OUTPUT_DIR, "classification_report.txt")
    with open(report_path, "w") as fh:
        fh.write(report)
    print(f"[+] Saved: {report_path}")

    # ── Confusion matrix ─────────────────────────────────────────────────
    cm = confusion_matrix(y_true, y_pred)

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor("#0d1520")
    ax.set_facecolor("#0d1520")

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Normal", "Attack"],
        yticklabels=["Normal", "Attack"],
        ax=ax,
        linewidths=0.5,
        linecolor="#1e3a5f",
        cbar_kws={"shrink": 0.8},
    )
    ax.set_xlabel("Predicted", color="#c8d0e0", labelpad=10)
    ax.set_ylabel("Actual",    color="#c8d0e0", labelpad=10)
    ax.set_title("Confusion Matrix", color="#00c8ff", pad=14, fontsize=13)
    ax.tick_params(colors="#c8d0e0")
    plt.tight_layout()

    cm_path = os.path.join(OUTPUT_DIR, "confusion_matrix.png")
    fig.savefig(cm_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"[+] Saved: {cm_path}")

    # ── ROC curve ────────────────────────────────────────────────────────
    fpr, tpr, _ = roc_curve(y_true, y_proba)
    auc_score   = roc_auc_score(y_true, y_proba)

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor("#0d1520")
    ax.set_facecolor("#0d1520")

    ax.plot(fpr, tpr, color="#00c8ff", linewidth=2.5,
            label=f"AUC = {auc_score:.4f}")
    ax.plot([0, 1], [0, 1], color="#5a6a80", linewidth=1, linestyle="--")
    ax.set_xlim([0, 1]);  ax.set_ylim([0, 1.02])
    ax.set_xlabel("False Positive Rate", color="#c8d0e0")
    ax.set_ylabel("True Positive Rate",  color="#c8d0e0")
    ax.set_title("ROC Curve", color="#00c8ff", pad=14, fontsize=13)
    ax.tick_params(colors="#c8d0e0")
    ax.spines[:].set_color("#1e3a5f")
    legend = ax.legend(loc="lower right", facecolor="#111d2e",
                        edgecolor="#1e3a5f", labelcolor="#c8d0e0")
    ax.fill_between(fpr, tpr, alpha=0.08, color="#00c8ff")
    plt.tight_layout()

    roc_path = os.path.join(OUTPUT_DIR, "roc_curve.png")
    fig.savefig(roc_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"[+] Saved: {roc_path}")

    print("\n── Summary ────────────────────────────────────────────────")
    print(f"   ROC-AUC : {auc_score:.4f}")
    print(f"   Total   : {len(y_true)}")
    print(f"   Normal  : {int((y_true == 0).sum())}")
    print(f"   Attack  : {int((y_true == 1).sum())}")
    print(f"\n[✓] All evaluation artefacts saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
