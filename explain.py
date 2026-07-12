"""
Sentinel — Credit Card Fraud Detection System
Flask app: serves the frontend AND the prediction API from one process,
so a single Render deployment covers the whole app (no CORS, no second
Netlify deployment needed for V1).

Run locally:
    pip install -r requirements.txt
    python app.py
    -> open http://localhost:5000

Deploy on Render:
    See README.md — build command: pip install -r requirements.txt
    start command: gunicorn app:app --bind 0.0.0.0:$PORT
"""

import os
import time
import json
import re
import csv
import io
from datetime import datetime, timezone

import joblib
import numpy as np
from flask import Flask, request, jsonify, render_template, make_response, Response, stream_with_context
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from db import (
    init_db, log_prediction_async, log_predictions_batch, get_stats,
    get_recent_predictions, get_predictions_page,
)
from explain import Explainer

app = Flask(__name__)
CORS(app)  # harmless to keep even same-origin; useful if you split frontend later

# --- Rate limiting (V3) ---
# No auth in this build, so there's no per-user identity to key on — every
# limit is per-IP. Storage defaults to in-process memory, which is fine for
# a single-dyno deployment; set RATELIMIT_STORAGE_URI (e.g. a Redis URL)
# before scaling to multiple instances, or limits won't be shared across them.
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["200 per hour"],
    storage_uri=os.environ.get("RATELIMIT_STORAGE_URI", "memory://"),
)

# --- V3: adjustable risk threshold ---
# The model always returns a raw probability; where the flag/clear line
# sits is a business call, not a modeling one. This is the server-side
# default used when logging a verdict; the frontend lets a user recompute
# verdicts against any threshold in [0.1, 0.9] from stored probabilities
# without re-scoring anything.
DEFAULT_RISK_THRESHOLD = float(os.environ.get("DEFAULT_RISK_THRESHOLD", "0.5"))
MIN_RISK_THRESHOLD = 0.1
MAX_RISK_THRESHOLD = 0.9

# --- V3: batch upload limits ---
MAX_BATCH_ROWS = int(os.environ.get("MAX_BATCH_ROWS", "5000"))
app.config["MAX_CONTENT_LENGTH"] = int(os.environ.get("MAX_UPLOAD_BYTES", 8 * 1024 * 1024))  # 8MB

EXPECTED_FEATURE_COUNT = 28  # V1-V28
MODEL_PATH = "models/fraud_model.pkl"
SCALER_PATH = "models/amount_scaler.pkl"
METRICS_PATH = "models/metrics.json"
FEATURE_NAMES = [f"V{i}" for i in range(1, 29)] + ["Amount"]

# --- Load model + scaler once at startup (if they exist) ---
MODEL_LOADED = os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH)
model = joblib.load(MODEL_PATH) if MODEL_LOADED else None
scaler = joblib.load(SCALER_PATH) if MODEL_LOADED else None
explainer = Explainer(model, FEATURE_NAMES) if MODEL_LOADED else None

if not MODEL_LOADED:
    print("WARNING: models/fraud_model.pkl or models/amount_scaler.pkl not found.")
    print("Run train_model.py first, or the app will run in demo-only mode "
          "(frontend falls back to a mock score automatically).")

# --- Persistence (V2): SQLite by default, swap in Postgres/Supabase via
# DATABASE_URL. See db.py. A DB outage should never break predictions, so
# init failures are logged, not raised. ---
try:
    init_db()
except Exception as e:
    print(f"WARNING: could not initialize database ({e}). "
          "Predictions will still work; logging/stats will be unavailable.")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": MODEL_LOADED})


@app.route("/api/model-info", methods=["GET"])
def model_info():
    """Returns real training metrics for the frontend's performance table.
    If the model hasn't been trained yet, tells the frontend to keep its
    placeholder numbers instead of erroring out."""
    if not os.path.exists(METRICS_PATH):
        return jsonify({"trained": False})

    with open(METRICS_PATH) as f:
        metrics = json.load(f)
    metrics["trained"] = True
    return jsonify(metrics)


@app.route("/api/predict", methods=["POST"])
@limiter.limit("30 per minute")
def predict():
    if not MODEL_LOADED:
        return jsonify({"error": "Model not loaded on server yet"}), 503

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    features = data.get("features")
    amount = data.get("amount")

    if not isinstance(features, list) or len(features) != EXPECTED_FEATURE_COUNT:
        return jsonify({
            "error": f"'features' must be a list of {EXPECTED_FEATURE_COUNT} numbers (V1-V28)"
        }), 400
    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in features):
        return jsonify({"error": "All values in 'features' must be finite numbers"}), 400
    if not isinstance(amount, (int, float)) or not np.isfinite(amount) or amount < 0:
        return jsonify({"error": "'amount' must be a non-negative finite number"}), 400

    start = time.perf_counter()

    # Build the feature vector in the EXACT order used during training:
    # V1..V28, then scaled Amount
    scaled_amount = scaler.transform([[amount]])[0][0]
    feature_vector = np.array(features + [scaled_amount]).reshape(1, -1)

    try:
        probability = float(model.predict_proba(feature_vector)[0][1])
        top_factors = explainer.top_factors(feature_vector)
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction failed on the server"}), 500

    verdict = "flagged" if probability >= DEFAULT_RISK_THRESHOLD else "clear"
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    # Fire-and-forget log — never blocks or fails the response
    log_prediction_async(features, amount, probability, verdict, latency_ms, top_factors, source="single")

    return jsonify({
        "fraud_probability": round(probability, 4),
        "verdict": verdict,
        "top_factors": top_factors,
        "latency_ms": latency_ms,
        "threshold_used": DEFAULT_RISK_THRESHOLD,
    })


# ---------------------------------------------------------------------
# Batch prediction (V3)
# ---------------------------------------------------------------------

def _parse_batch_row(row_dict, row_num):
    """Parses+validates one CSV row into (features, amount) or raises
    ValueError with a human-readable message identifying the row."""
    try:
        features = [float(row_dict[f"V{i}"]) for i in range(1, 29)]
    except (KeyError, TypeError, ValueError):
        raise ValueError("missing or non-numeric V1-V28 column(s)")

    if not all(np.isfinite(v) for v in features):
        raise ValueError("V1-V28 must be finite numbers")

    try:
        amount = float(row_dict["Amount"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("missing or non-numeric Amount column")

    if not np.isfinite(amount) or amount < 0:
        raise ValueError("Amount must be a non-negative finite number")

    return features, amount


@app.route("/api/predict/batch", methods=["POST"])
@limiter.limit("5 per minute")
def predict_batch():
    """Accepts a CSV upload (multipart field 'file') with columns
    V1..V28,Amount (an optional 'id' column is passed through untouched
    for the caller's own reference). Streams results back as
    newline-delimited JSON (one object per line) so the frontend can
    render rows as they're scored instead of waiting on the whole file —
    useful once files run into the thousands of rows.

    SHAP explanations are skipped here (they're the slow part of a single
    /api/predict call); batch scoring optimizes for throughput over
    per-row explainability. Use the single-scan tab for that.
    """
    if not MODEL_LOADED:
        return jsonify({"error": "Model not loaded on server yet"}), 503

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded — expected a multipart field named 'file'"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file selected"}), 400

    try:
        text_stream = io.TextIOWrapper(file.stream, encoding="utf-8-sig", errors="strict")
        reader = csv.DictReader(text_stream)
        if reader.fieldnames is None:
            return jsonify({"error": "CSV appears to be empty"}), 400

        missing = [c for c in FEATURE_NAMES if c not in reader.fieldnames]
        if missing:
            return jsonify({
                "error": f"CSV is missing required column(s): {', '.join(missing)}"
            }), 400

        rows = list(reader)
    except UnicodeDecodeError:
        return jsonify({"error": "Could not read file as UTF-8 CSV text"}), 400
    except csv.Error as e:
        return jsonify({"error": f"Could not parse CSV: {e}"}), 400

    if len(rows) == 0:
        return jsonify({"error": "CSV has a header but no data rows"}), 400
    if len(rows) > MAX_BATCH_ROWS:
        return jsonify({"error": f"CSV has {len(rows)} rows — the limit is {MAX_BATCH_ROWS} per upload"}), 400

    threshold = DEFAULT_RISK_THRESHOLD

    def generate():
        flagged_count = 0
        error_count = 0
        to_log = []
        CHUNK = 200

        for chunk_start in range(0, len(rows), CHUNK):
            chunk = rows[chunk_start:chunk_start + CHUNK]
            valid_idx, feature_matrix, amounts, row_ids = [], [], [], []

            for offset, row_dict in enumerate(chunk):
                row_num = chunk_start + offset + 2  # +2: 1-indexed, plus header row
                row_id = row_dict.get("id") or row_dict.get("ID") or str(row_num)
                try:
                    features, amount = _parse_batch_row(row_dict, row_num)
                except ValueError as e:
                    error_count += 1
                    yield json.dumps({"row": row_num, "id": row_id, "error": str(e)}) + "\n"
                    continue
                valid_idx.append(row_num)
                feature_matrix.append(features + [amount])
                amounts.append(amount)
                row_ids.append(row_id)

            if not feature_matrix:
                continue

            amounts_arr = np.array(amounts).reshape(-1, 1)
            scaled_amounts = scaler.transform(amounts_arr).flatten()
            matrix = np.array(feature_matrix)
            matrix[:, -1] = scaled_amounts  # replace raw Amount with scaled Amount, last column

            try:
                probs = model.predict_proba(matrix)[:, 1]
            except Exception:
                app.logger.exception("Batch prediction failed on a chunk")
                for row_num, row_id in zip(valid_idx, row_ids):
                    error_count += 1
                    yield json.dumps({"row": row_num, "id": row_id, "error": "Prediction failed on the server"}) + "\n"
                continue

            for row_num, row_id, amount, prob, feats in zip(valid_idx, row_ids, amounts, probs, feature_matrix):
                probability = float(prob)
                verdict = "flagged" if probability >= threshold else "clear"
                if verdict == "flagged":
                    flagged_count += 1
                to_log.append({
                    "features": feats[:-1], "amount": amount, "probability": probability,
                    "verdict": verdict, "latency_ms": 0.0, "top_factors": [],
                })
                yield json.dumps({
                    "row": row_num, "id": row_id, "amount": amount,
                    "fraud_probability": round(probability, 4), "verdict": verdict,
                }) + "\n"

        if to_log:
            log_predictions_batch(to_log, source="batch")

        yield json.dumps({
            "done": True, "total": len(rows), "flagged": flagged_count,
            "errors": error_count, "threshold_used": threshold,
        }) + "\n"

    return Response(stream_with_context(generate()), mimetype="application/x-ndjson")


@app.route("/api/config", methods=["GET"])
def config():
    """Frontend init: default/allowed threshold range and batch limits, so
    the slider and upload UI don't hardcode server-side constants."""
    return jsonify({
        "default_threshold": DEFAULT_RISK_THRESHOLD,
        "min_threshold": MIN_RISK_THRESHOLD,
        "max_threshold": MAX_RISK_THRESHOLD,
        "max_batch_rows": MAX_BATCH_ROWS,
    })


@app.route("/api/stats", methods=["GET"])
def stats():
    """Live usage stats (V2) — total scans, flag rate, avg latency, backed
    by whatever DATABASE_URL points at (SQLite by default)."""
    return jsonify(get_stats())


@app.route("/api/predictions/recent", methods=["GET"])
def recent_predictions():
    limit = request.args.get("limit", default=20, type=int)
    limit = max(1, min(limit, 100))
    return jsonify({"predictions": get_recent_predictions(limit)})


def _parse_iso_date(s, end_of_day=False):
    """Accepts 'YYYY-MM-DD' (from an <input type=date>) or a full ISO
    timestamp. Returns a UTC-aware datetime, or None if s is falsy."""
    if not s:
        return None
    try:
        if len(s) == 10:  # YYYY-MM-DD
            dt = datetime.strptime(s, "%Y-%m-%d")
            if end_of_day:
                dt = dt.replace(hour=23, minute=59, second=59)
        else:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@app.route("/api/predictions/history", methods=["GET"])
def predictions_history():
    """Paginated, filterable scan history for the History tab. `threshold`
    lets the caller recompute the flagged/clear split from stored
    probabilities instead of relying on the verdict captured at scan
    time — see get_predictions_page() in db.py for why."""
    args = request.args
    page = args.get("page", default=1, type=int)
    page_size = args.get("page_size", default=25, type=int)
    verdict = args.get("verdict")
    if verdict not in ("flagged", "clear"):
        verdict = None

    threshold = args.get("threshold", default=DEFAULT_RISK_THRESHOLD, type=float)
    threshold = max(MIN_RISK_THRESHOLD, min(MAX_RISK_THRESHOLD, threshold))

    date_from = _parse_iso_date(args.get("date_from"))
    date_to = _parse_iso_date(args.get("date_to"), end_of_day=True)
    amount_min = args.get("amount_min", type=float)
    amount_max = args.get("amount_max", type=float)

    result = get_predictions_page(
        page=page, page_size=page_size, verdict=verdict, threshold=threshold,
        date_from=date_from, date_to=date_to, amount_min=amount_min, amount_max=amount_max,
    )
    result["threshold_used"] = threshold
    return jsonify(result)



if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
