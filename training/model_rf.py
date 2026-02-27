import pandas as pd
import time
import joblib
import os
import matplotlib.pyplot as plt
from sklearn.model_selection import cross_validate, StratifiedKFold, train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    confusion_matrix, ConfusionMatrixDisplay, 
    accuracy_score, precision_score, recall_score, f1_score
)

# Ensure models directory exists
if not os.path.exists('models'):
    os.makedirs('models')

# 1. Load the TRAINING Data
print("Loading training data...")
try:
    df = pd.read_csv('data/train_data.csv')
except FileNotFoundError:
    print("Error: 'data/train_data.csv' not found.")
    exit()

X = df.drop('Attack type', axis=1)
y = df['Attack type']

# 2. Initialize Random Forest
rf_model = RandomForestClassifier(n_estimators=10, criterion='gini', random_state=42)

# 3. Scientific Validation (Cross-Validation)
# Note: Changed cv to 10 instead of 100 for standard efficiency, 
# but feel free to change it back if needed.
print("\n--- Starting 10-Fold Cross-Validation ---")
cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
start_time = time.time()
cv_results = cross_validate(rf_model, X, y, cv=cv, scoring='accuracy')
end_time = time.time()

print(f"CV Mean Accuracy: {cv_results['test_score'].mean() * 100:.2f}%")
print(f"CV Processing Time: {end_time - start_time:.4f} seconds")

# 4. Generate Metrics for Plotting (Single Split)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

rf_model.fit(X_train, y_train)

p_start = time.time()
y_pred = rf_model.predict(X_test)
p_end = time.time()

print(f"Prediction Time: {p_end - p_start:.4f} seconds")
print(f"Average time per sample: {(p_end - p_start)/len(X_test):.6f} seconds")

print("\nGenerating Visualizations and Metrics...")

# Calculate metrics ONCE
metrics = {
    "Accuracy": accuracy_score(y_test, y_pred),
    "Precision": precision_score(y_test, y_pred, average='weighted'),
    "Recall": recall_score(y_test, y_pred, average='weighted'),
    "F1-Score": f1_score(y_test, y_pred, average='weighted')
}

# Create DataFrame for display and plotting
metrics_df = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Score'])

# --- Visualizations ---

# Plot 1: Confusion Matrix
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

cm = confusion_matrix(y_test, y_pred, labels=rf_model.classes_)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=rf_model.classes_)
disp.plot(ax=ax1, cmap=plt.cm.Blues, xticks_rotation=45)
ax1.set_title("Confusion Matrix")

# Plot 2: Performance Bar Chart
ax2.bar(metrics_df["Metric"], metrics_df["Score"], color=['#4C72B0', '#55A868', '#C44E52', '#8172B3'])
ax2.set_ylim(0, 1.1) # Extra space for text labels
ax2.set_title("Model Performance Metrics")
ax2.set_ylabel("Score")

# Add text labels on bars
for i, v in enumerate(metrics_df["Score"]):
    ax2.text(i, v + 0.02, f"{v:.4f}", ha='center', fontweight='bold')

plt.tight_layout()
plt.show()

# 5. Final Output and Save
print("\nFinal Model Performance (Hold-out Set):")
print(metrics_df.to_string(index=False))

model_path = 'models/rf_model.pkl'
file_size_bytes = os.path.getsize(model_path)
file_size_kb = file_size_bytes / 1024
print(f"RAM/Disk Usage:  {file_size_kb:.2f} KB")

print("\nTraining Final Model on full dataset...")
rf_model.fit(X, y)
joblib.dump(rf_model, 'models/rf_model.pkl')
print("Saved: 'models/rf_model.pkl'")