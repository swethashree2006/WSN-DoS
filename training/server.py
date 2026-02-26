import pandas as pd
import pickle
import os
import random
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable React communication

# ==========================================
# CONFIGURATION
# ==========================================
CSV_PATH = "data/unseen_simulation_data.csv"
MODEL_DIR = "models"

print("--- SERVER STARTING ---")

# 1. LOAD SIMULATION DATA
# ------------------------------------------
try:
    df_test = pd.read_csv(CSV_PATH)
    print(f"✅ Loaded Data: {len(df_test)} rows from '{CSV_PATH}'")
except FileNotFoundError:
    print(f"❌ Error: Could not find '{CSV_PATH}'")
    exit()

# 2. LOAD SUPPORT FILES (Scaler, Encoder, Features)
# ------------------------------------------
try:
    # Load Feature Names
    with open(f"{MODEL_DIR}/feature_names.pkl", "rb") as f:
        feature_names = pickle.load(f)
    
    # Load Scaler
    with open(f"{MODEL_DIR}/scaler.pkl", "rb") as f:
        scaler = pickle.load(f)

    # Load Label Encoder
    with open(f"{MODEL_DIR}/label_encoder.pkl", "rb") as f:
        le = pickle.load(f)
        # Create map: {0: 'Normal', 1: 'Flooding'...}
        label_map = dict(zip(range(len(le.classes_)), le.classes_))

    print("✅ Loaded Scaler, Encoder, and Feature Names.")

except Exception as e:
    print(f"❌ Error loading support files: {e}")
    exit()

# 3. LOAD MODELS
# ------------------------------------------
models = {}
# Map your actual filenames to the IDs used in React
file_map = {
    "dt_model.pkl": "decision_tree",
    "rf_model.pkl": "random_forest",
    "knn_model.pkl": "knn"
}

print("Loading Models...")
for filename, key in file_map.items():
    try:
        path = os.path.join(MODEL_DIR, filename)
        with open(path, "rb") as f:
            content = pickle.load(f)
            # Handle if model is inside a dict or just the object
            if isinstance(content, dict) and "model" in content:
                models[key] = content["model"]
            else:
                models[key] = content
        print(f"  ✅ Loaded: {filename} -> mapped to '{key}'")
    except FileNotFoundError:
        print(f"  ⚠️ Warning: Model '{filename}' not found.")

# ==========================================
# API ENDPOINT
# ==========================================
@app.route('/predict', methods=['GET'])
def predict():
    # 1. Select Model (Default to decision_tree)
    model_name = request.args.get('model', 'decision_tree')
    
    # Get model object (fallback to DT if key invalid)
    active_model = models.get(model_name, models.get('decision_tree'))
    
    if not active_model:
        return jsonify({"error": "No models loaded"}), 500

    # 2. Pick Random Packet
    if df_test.empty:
        return jsonify({"error": "No data available"}), 500
        
    rand_idx = random.randint(0, len(df_test) - 1)
    row = df_test.iloc[[rand_idx]]

    # 3. Preprocess Input
    try:
        # Select features & Scale
        X_input = row[feature_names]
        X_scaled = scaler.transform(X_input)
    except Exception as e:
        return jsonify({"error": f"Preprocessing failed: {str(e)}"}), 500

    # 4. Predict
    pred_idx = active_model.predict(X_scaled)[0]
    pred_label = label_map.get(pred_idx, str(pred_idx))

    # 5. Get Ground Truth (Actual Label)
    actual_label = "Unknown"
    if 'Class' in row.columns:
        actual_label = row['Class'].values[0]
    elif 'Label' in row.columns:
        actual_label = row['Label'].values[0]

    # 6. Return JSON Response
    return jsonify({
        "node_id": int(row['Node_ID'].values[0]) if 'Node_ID' in row.columns else random.randint(1, 100),
        "prediction": pred_label,
        "actual": actual_label,
        "match": str(pred_label) == str(actual_label),
        "model_used": model_name
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)