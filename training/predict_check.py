import pandas as pd
import joblib
import time
import os
import random

# 1. Load the Trained Model
print("Loading WSN Defense System...")
if not os.path.exists('models/knn_model.pkl'):
    print("Error: 'models/knn_model.pkl' not found.")
    exit()

model = joblib.load('models/knn_model.pkl')

# 2. Load the Unseen Data
print("Connecting to Sensor Node Feed (Unseen Data)...")
try:
    full_data = pd.read_csv('data/unseen_simulation_data.csv')

    full_data = full_data.sample(frac=1, random_state=42).reset_index(drop=True)

except FileNotFoundError:
    print("Error: 'data/unseen_simulation_data.csv' not found.")
    exit()

print("\n" + "=" * 60)
print("     WSN LIVE INTRUSION DETECTION SYSTEM     ")
print("=" * 60)
print("Status:  ONLINE")
print("Model:   Lightweight Decision Tree")
print(f"Traffic: {len(full_data)} Packets Queued")
print("=" * 60 + "\n")

time.sleep(2)  # System startup delay 

# 3. Initialize Counters
total_scanned = 0
correct_detections = 0

# Timing variables
total_prediction_time = 0.0
min_prediction_time = float('inf')
max_prediction_time = 0.0

# 4. Live Detection Simulation
try:
    for index, row in full_data.iterrows():
        total_scanned += 1

        # Save true label
        actual_attack = row['Attack type']

        # (remove label)
        packet_features = row.drop('Attack type').values.reshape(1, -1)

        # Simulated network latency
        delay = random.uniform(0.3, 1.5)
        print(f"Scanning Packet #{total_scanned}...", end="\r")
        time.sleep(delay)

        # MODEL PREDICTION (TIMED)
        start_pred = time.perf_counter()
        prediction = model.predict(packet_features)[0]
        end_pred = time.perf_counter()

        pred_time = end_pred - start_pred
        total_prediction_time += pred_time

        min_prediction_time = min(min_prediction_time, pred_time)
        max_prediction_time = max(max_prediction_time, pred_time)
        # -------------------------------

        # Accuracy check
        if prediction == actual_attack:
            correct_detections += 1

        # Display output with ACTUAL label
        if prediction == "Normal":
            print(
                f"Packet #{total_scanned} | Status: [SAFE]   | "
                f"Predicted: Normal     | Actual: {actual_attack}"
            )
        else:
            print(
                f"Packet #{total_scanned} | Status: [ALERT!] | "
                f"Predicted: {prediction:<10} | Actual: {actual_attack}"
            )

# 5. Graceful Exit
except KeyboardInterrupt:
    print("\n\nSimulation stopped by user.")

# 6. Final Performance Report
avg_prediction_time = total_prediction_time / total_scanned

print("\n" + "=" * 50)
print("FINAL SYSTEM PERFORMANCE REPORT")
print("=" * 50)
print(f"Packets Scanned           : {total_scanned}")
print(f"Detection Accuracy        : {(correct_detections / total_scanned) * 100:.2f}%")
print(f"Avg Prediction Time       : {avg_prediction_time * 1000:.4f} ms")
print(f"Min Prediction Time       : {min_prediction_time * 1000:.4f} ms")
print(f"Max Prediction Time       : {max_prediction_time * 1000:.4f} ms")
print("=" * 50)
