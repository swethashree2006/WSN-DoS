import pandas as pd
import time
import joblib
import os
import matplotlib.pyplot as plt
from sklearn.model_selection import cross_validate, StratifiedKFold, train_test_split
from sklearn.tree import DecisionTreeClassifier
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

# 2. Initialize Pruned Decision Tree
# ccp_alpha helps prune the tree to prevent overfitting
dt_model = DecisionTreeClassifier(criterion='gini', random_state=42, ccp_alpha=0.0001)

# 3. Scientific Validation (10-Fold CV)
print("\n--- Starting 10-Fold Cross-Validation (Pruned DT) ---")
cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
start_time = time.time()
cv_results = cross_validate(dt_model, X, y, cv=cv, scoring='accuracy')
end_time = time.time()

print(f"CV Mean Accuracy: {cv_results['test_score'].mean() * 100:.2f}%")
print(f"CV Processing Time: {end_time - start_time:.4f} seconds")

# 4. Generate Metrics & Visualizations (Hold-out Split)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

dt_model.fit(X_train, y_train)
p_start = time.time()
y_pred = dt_model.predict(X_test)
p_end = time.time()

print(f"Prediction Time: {p_end - p_start:.4f} seconds")
print(f"Average time per sample: {(p_end - p_start)/len(X_test):.6f} seconds")

print("\nGenerating Visualizations and Metrics...")

# Calculate metrics for the hold-out set
metrics = {
    "Accuracy": accuracy_score(y_test, y_pred),
    "Precision": precision_score(y_test, y_pred, average='weighted'),
    "Recall": recall_score(y_test, y_pred, average='weighted'),
    "F1-Score": f1_score(y_test, y_pred, average='weighted')
}
metrics_df = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Score'])

# --- Visualizations ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Plot 1: Confusion Matrix
cm = confusion_matrix(y_test, y_pred, labels=dt_model.classes_)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=dt_model.classes_)
disp.plot(ax=ax1, cmap=plt.cm.Purples, xticks_rotation=45) # Purple for Pruned DT
ax1.set_title("Confusion Matrix: Pruned Decision Tree")

# Plot 2: Performance Bar Chart
ax2.bar(metrics_df["Metric"], metrics_df["Score"], color=['#9467bd', '#bcbd22', '#17becf', '#1f77b4'])
ax2.set_ylim(0, 1.1)
ax2.set_title("Performance Metrics: Pruned Decision Tree")
ax2.set_ylabel("Score")

# Add text labels on bars
for i, v in enumerate(metrics_df["Score"]):
    ax2.text(i, v + 0.02, f"{v:.4f}", ha='center', fontweight='bold')

plt.tight_layout()
plt.show()

# 5. Final Output and Save
print("\nFinal Model Performance (Hold-out Set):")
print(metrics_df.to_string(index=False))

print("\nTraining Final Model on full dataset...")
dt_model.fit(X, y)
model_path = 'models/wsn_model.pkl'
joblib.dump(dt_model, model_path)

# Complexity Stats
n_nodes = dt_model.tree_.node_count
depth = dt_model.tree_.max_depth
file_size_kb = os.path.getsize(model_path) / 1024

print(f"\nModel Details:")
print(f"- Tree Complexity: {n_nodes} Nodes")
print(f"- Tree Depth:      {depth} Layers")
print(f"- Disk Usage:      {file_size_kb:.2f} KB")
print(f"Saved: '{model_path}'")