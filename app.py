"""
AI-Based Network Intrusion Detection System
Flask Web Application - Main Entry Point
"""

import os
import json
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename

from utils.prediction import IDSPredictor
from utils.data_loader import load_csv_file, validate_csv_features
from utils.demo_samples import get_normal_sample, get_attack_sample

# ── App Configuration ────────────────────────────────────────────────────────

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ids-secret-key-2024")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ALLOWED_EXTENSIONS = {"csv"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialise predictor once at startup
predictor = IDSPredictor(model_dir=os.path.join(os.path.dirname(__file__), "model"))

# ── Helpers ──────────────────────────────────────────────────────────────────

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Home / landing page."""
    model_info = predictor.get_model_info()
    return render_template("index.html", model_info=model_info)


@app.route("/predict", methods=["GET", "POST"])
def predict():
    """Single-record prediction page."""
    feature_names = predictor.get_feature_names()
    categorical_options = predictor.get_categorical_options()

    if request.method == "POST":
        try:
            raw = {}
            for feat in feature_names:
                raw[feat] = request.form.get(feat, "0")

            result = predictor.predict_single(raw)
            return render_template(
                "result.html",
                result=result,
                input_data=raw,
                mode="single",
            )
        except Exception as exc:
            flash(f"Prediction error: {exc}", "danger")
            return redirect(url_for("predict"))

    normal_sample = get_normal_sample()
    attack_sample = get_attack_sample()

    return render_template(
        "predict.html",
        feature_names=feature_names,
        categorical_options=categorical_options,
        normal_sample=json.dumps(normal_sample),
        attack_sample=json.dumps(attack_sample),
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    """CSV batch-upload prediction page."""
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file selected.", "warning")
            return redirect(url_for("upload"))

        file = request.files["file"]
        if file.filename == "":
            flash("No file selected.", "warning")
            return redirect(url_for("upload"))

        if not allowed_file(file.filename):
            flash("Only CSV files are accepted.", "danger")
            return redirect(url_for("upload"))

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        try:
            df, error = load_csv_file(filepath)
            if error:
                flash(error, "danger")
                return redirect(url_for("upload"))

            warnings = validate_csv_features(df, predictor.get_feature_names())

            results_df, summary = predictor.predict_batch(df)

            # Build table preview (first 50 rows)
            preview = results_df.head(50).to_dict(orient="records")
            columns = list(results_df.columns)

            # Chart data
            chart_data = {
                "labels": ["Normal", "Attack"],
                "values": [summary["normal_count"], summary["attack_count"]],
            }

            return render_template(
                "result.html",
                mode="batch",
                summary=summary,
                preview=preview,
                columns=columns,
                chart_data=json.dumps(chart_data),
                warnings=warnings,
                filename=filename,
            )
        except Exception as exc:
            flash(f"Processing error: {exc}", "danger")
            return redirect(url_for("upload"))

    return render_template("upload.html")


@app.route("/about")
def about():
    """About / methodology page."""
    model_info = predictor.get_model_info()
    return render_template("about.html", model_info=model_info)


# ── API endpoints (used by JS demo buttons) ──────────────────────────────────

@app.route("/api/demo/normal")
def api_demo_normal():
    return jsonify(get_normal_sample())


@app.route("/api/demo/attack")
def api_demo_attack():
    return jsonify(get_attack_sample())


# ── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
