import os
from datetime import datetime, timezone
from io import StringIO, BytesIO
from typing import List, Dict, Any

import joblib
import pandas as pd
from flask import Flask, jsonify, send_file
from flask_cors import CORS


# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "wsn_model.pkl")  # or "dtmodel.pkl"
DATA_PATH = os.path.join(BASE_DIR, "unseen_simulation_data.csv")

# -----------------------------------------------------------------------------
# Application factory
# -----------------------------------------------------------------------------

def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)
    app.config["MODEL"] = load_model(MODEL_PATH)
    app.config["DATAFRAME"], app.config["FEATURE_COLUMNS"] = load_streaming_data(DATA_PATH)
    app.config["CURRENT_INDEX"] = 0
    app.config["LOGS"]: List[Dict[str, Any]] = []

    register_routes(app)

    return app


# -----------------------------------------------------------------------------
# Helper functions
# -----------------------------------------------------------------------------

def load_model(model_path: str):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found at path: {model_path}")

    try:
        model = joblib.load(model_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load model: {exc}") from exc

    return model


def load_streaming_data(csv_path: str):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Simulation data CSV not found at path: {csv_path}")

    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to read CSV: {exc}") from exc

    if df.empty:
        raise ValueError("Simulation data CSV is empty.")

    # 🔥 CRITICAL FIX — REMOVE ALL WHITESPACE FROM COLUMN NAMES
    df.columns = df.columns.str.strip()

    feature_columns = [
        col.strip()
        for col in df.columns
        if col not in ["label", "Attack type"]
    ]

    if not feature_columns:
        raise ValueError("No feature columns found in CSV.")

    return df, feature_columns


def make_prediction_row(app: Flask) -> Dict[str, Any]:

    model = app.config["MODEL"]
    df: pd.DataFrame = app.config["DATAFRAME"]
    current_index: int = app.config["CURRENT_INDEX"]

    # Wrap around for continuous streaming
    if current_index >= len(df):
        current_index = 0

    row = df.iloc[current_index]

    # 🔥 CRITICAL FIX — CLEAN MODEL FEATURE NAMES
    model_features = [col.strip() for col in model.feature_names_in_]

    # Select only model-required columns
    try:
        features = pd.DataFrame(
            [row[model_features].values],
            columns=model_features
        )
    except KeyError as exc:
        raise RuntimeError(f"Feature mismatch between model and CSV: {exc}")

    try:
        prediction =model.predict(features)[0]
    except Exception as exc:
        raise RuntimeError(f"Model prediction failed: {exc}") from exc

    if prediction == "Normal":
        status = "SAFE"
        alert = False
    else:
        status = "ATTACK"
        alert = True

    # Use timezone-aware UTC datetime to avoid deprecation warning
    timestamp = datetime.now(timezone.utc).isoformat()

    actual_label = row.get("label") or row.get("Attack type")  # match your CSV
    print(f"[Row {current_index}] Predicted: {prediction} | Actual: {actual_label}")

    # Build a rich log entry that includes the full packet (features)
    # so logs/table/CSV show the history of all packets encountered.
    packet_data = row.to_dict()

    log_entry = {
        "timestamp": timestamp,
        "packet_index": int(current_index),
        **packet_data,
        "prediction": prediction,
        "status": status,
    }

    app.config["CURRENT_INDEX"] = current_index + 1
    app.config["LOGS"].append(log_entry)

    return {
        "prediction": prediction,
        "status": status,
        "alert": alert,
        "timestamp": timestamp,
    }


def logs_to_csv(logs: List[Dict[str, Any]]) -> BytesIO:
    """
    Convert logs to a CSV stored in a binary buffer (BytesIO) so it can be
    safely returned by Flask's send_file.
    """
    if not logs:
        df = pd.DataFrame(columns=["timestamp", "prediction", "status"])
    else:
        df = pd.DataFrame(logs)

    # First write to a text buffer, then encode as bytes
    text_buffer = StringIO()
    df.to_csv(text_buffer, index=False)
    csv_bytes = text_buffer.getvalue().encode("utf-8")

    byte_buffer = BytesIO(csv_bytes)
    byte_buffer.seek(0)
    return byte_buffer


# -----------------------------------------------------------------------------
# Routes
# -----------------------------------------------------------------------------

def register_routes(app: Flask) -> None:

    @app.route("/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok"}), 200

    @app.route("/predict-live", methods=["GET"])
    def predict_live():
        try:
            payload = make_prediction_row(app)
            return jsonify(payload), 200
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500

    @app.route("/logs", methods=["GET"])
    def get_logs():
        logs: List[Dict[str, Any]] = app.config["LOGS"]
        return jsonify({"logs": logs, "count": len(logs)}), 200

    @app.route("/download-logs", methods=["GET"])
    def download_logs():
        try:
            logs: List[Dict[str, Any]] = app.config["LOGS"]
            csv_buffer = logs_to_csv(logs)

            return send_file(
                csv_buffer,
                as_attachment=True,
                download_name="dos_detection_logs.csv",
                mimetype="text/csv",
            )
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500


# -----------------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------------

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)