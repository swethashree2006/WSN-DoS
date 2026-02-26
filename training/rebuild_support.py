import pandas as pd
import pickle
import os
from sklearn.preprocessing import LabelEncoder, StandardScaler

# CONFIG
TRAIN_DATA = "data/train_data.csv"  # Check if this name matches yours exactly!
MODEL_DIR = "models"

if not os.path.exists(MODEL_DIR): os.makedirs(MODEL_DIR)

print("--- REBUILDING SUPPORT FILES ---")

# 1. Load Training Data
if not os.path.exists(TRAIN_DATA):
    print(f"❌ Error: Could not find '{TRAIN_DATA}'. Please verify the filename.")
    exit()

print(f"Loading {TRAIN_DATA}...")
df = pd.read_csv(TRAIN_DATA)

# 2. Identify Target and Features
# We assume the target column is named 'Class' or 'Label'
target_col = 'Attack type'
if 'Attack type' not in df.columns:
    if 'Label' in df.columns:
        target_col = 'Label'
    else:
        print("❌ Error: Could not find 'Class' or 'Label' column in CSV.")
        exit()

print(f"Target Column found: '{target_col}'")

# Separate features
X = df.drop(columns=[target_col])
y = df[target_col]

# Remove 'Node_ID' from features if it exists (we don't train on IDs)
if 'Node_ID' in X.columns:
    X = X.drop(columns=['Node_ID'])
    print("Dropped 'Node_ID' from features.")

# 3. FIT & SAVE LABEL ENCODER
print("Recreating Label Encoder...")
le = LabelEncoder()
le.fit(y)
with open(f"{MODEL_DIR}/label_encoder.pkl", "wb") as f:
    pickle.dump(le, f)

# 4. FIT & SAVE SCALER
print("Recreating Scaler...")
scaler = StandardScaler()
scaler.fit(X)
with open(f"{MODEL_DIR}/scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

# 5. SAVE FEATURE NAMES
print("Saving Feature Names...")
feature_names = X.columns.tolist()
with open(f"{MODEL_DIR}/features_names.pkl", "wb") as f:
    pickle.dump(feature_names, f)

print("\n✅ SUCCESS: All support files rebuilt in 'models/'.")
print("You can now run 'python server.py'.")