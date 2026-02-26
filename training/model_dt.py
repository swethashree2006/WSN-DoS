import pandas as pd
import time
import joblib
import os
import matplotlib.pyplot as plt
from sklearn.model_selection import cross_validate, StratifiedKFold, train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
from sklearn.metrics import accuracy_score, classification_report

if not os.path.exists('models'):
    os.makedirs('models')

# 1. Load the TRAINING Data 
print("Loading training data...")
try:
    df = pd.read_csv('data/train_data.csv')
except FileNotFoundError:
    print("Error: 'data/train_data.csv' not found. Please run Step 1 first.")
    exit()

# Separate Features and Target
target_col = 'Attack type'
X = df.drop(target_col, axis=1)
y = df[target_col]

# Proposed Model
dt_model = DecisionTreeClassifier(criterion='gini', random_state=42)

# 10-Fold Cross-Validation
print("\n--- Starting 10-Fold Cross-Validation (Decision Tree) ---")
cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
scoring = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted']

start_time = time.time()
scores = cross_validate(dt_model, X, y, cv=cv, scoring=scoring)
end_time = time.time()

print(f"\nResults for Decision Tree:")
print(f"Accuracy:  {scores['test_accuracy'].mean() * 100:.2f}%")
print(f"Processing Time: {end_time - start_time:.4f} seconds")

# 4. Confusion Matrix
print("\nGenerating Confusion Matrix...")
X_train_internal, X_test_internal, y_train_internal, y_test_internal = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

dt_model.fit(X_train_internal, y_train_internal)

y_pred = dt_model.predict(X_test_internal)

cm = confusion_matrix(y_test_internal, y_pred, labels=dt_model.classes_)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=dt_model.classes_)

# Show the Plot 
plt.figure(figsize=(10, 8))
disp.plot(cmap=plt.cm.Blues, xticks_rotation=45)
plt.title("Confusion Matrix: Decision Tree (Internal Validation)")
plt.tight_layout()
plt.show()

"""
print("\nClassification Report (Internal Validation):\n")
print(classification_report(
    y_test_internal,
    y_pred,
    target_names=dt_model.classes_,
    digits=4
))
"""

# 5. Train Final Model
print("\nTraining Final Model on full training set...")
dt_model.fit(X, y)

model_path = 'models/dtmodel.pkl'
joblib.dump(dt_model, 'models/dtmodel.pkl')

file_size_bytes = os.path.getsize(model_path)
file_size_kb = file_size_bytes / 1024
n_nodes = dt_model.tree_.node_count
depth = dt_model.tree_.max_depth

print(f"3. Tree Complexity: {n_nodes} Nodes")
print(f"4. Tree Depth:      {depth} Layers")
print(f"5. RAM/Disk Usage:  {file_size_kb:.2f} KB")

print(f"\nModel saved successfully to '{model_path}'")