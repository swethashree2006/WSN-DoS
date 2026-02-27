import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split

# Ensure output directories exist
if not os.path.exists('data'):
    os.makedirs('data')
if not os.path.exists('models'):
    os.makedirs('models')

# 1. Load Original Data
print("Loading original dataset...")
try:
    df = pd.read_csv('../data/WSN-DS.csv')
    df.columns = df.columns.str.strip()
except FileNotFoundError:
    df = pd.read_csv('WSN-DS.csv')

target_col = df.columns[-1]
X = df.drop(target_col, axis=1)
y = df[target_col]

# Encode labels
le = LabelEncoder()
y_encoded = le.fit_transform(y)
joblib.dump(le, 'models/label_encoder.pkl')

# 2. Feature Selection (Top 16 via Random Forest)
print("Calculating Gini Importance...")
rf_selector = RandomForestClassifier(n_estimators=100, criterion='gini', random_state=42, n_jobs=-1)
rf_selector.fit(X, y_encoded)

feature_scores = pd.DataFrame({'Feature': X.columns, 'Weight': rf_selector.feature_importances_})
feature_scores = feature_scores.sort_values(by='Weight', ascending=False)
top_16_features = feature_scores['Feature'].head(16).tolist()
print(f"Selected Top 16 Features: {top_16_features}")
joblib.dump(top_16_features, 'models/feature_names.pkl')

# 3. Normalization (Min-Max)
print("Applying Normalization...")
scaler = MinMaxScaler()
X_selected = df[top_16_features]
X_normalized = scaler.fit_transform(X_selected)
joblib.dump(scaler, 'models/scaler.pkl')

# Create Enhanced DataFrame
df_enhanced = pd.DataFrame(X_normalized, columns=top_16_features)
df_enhanced['Attack type'] = y.values

# 4. SPLITTING & SAVING
print("\nSplitting Data: 80% Training vs 20% Unseen Simulation...")
train_df, unseen_df = train_test_split(df_enhanced, test_size=0.2, random_state=42, stratify=df_enhanced['Attack type'])

# Save Files
train_df.to_csv('data/train_data.csv', index=False)
unseen_df.to_csv('data/unseen_simulation_data.csv', index=False)

print(f"\nSuccess! Files Generated:")
print(f"1. Training Data (80%): 'data/train_data.csv' <-- Use this for DT, RF, KNN")
print(f"2. Simulation Data (20%): 'data/unseen_simulation_data.csv' <-- Use this for Dashboard")


import matplotlib.pyplot as plt

top_features_df = feature_scores.head(16)

plt.figure(figsize=(10,6))
plt.barh(top_features_df['Feature'], top_features_df['Weight'])
plt.gca().invert_yaxis()
plt.xlabel("Gini Importance Score")
plt.title("Top 16 Features based on Gini Importance")
plt.tight_layout()
plt.show()