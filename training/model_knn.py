import pandas as pd
import time
import joblib
import os
import matplotlib.pyplot as plt
from sklearn.model_selection import cross_validate, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

if not os.path.exists('models'):
    os.makedirs('models')

# 1. Load the TRAINING Data (80%)
print("Loading training data...")
try:
    df = pd.read_csv('data/train_data.csv')
except FileNotFoundError:
    print("Error: 'data/train_data.csv' not found. Please run Step 1 first.")
    exit()

X = df.drop('Attack type', axis=1)
y = df['Attack type']

# 2. Initialize KNN (k=5)
knn_model = KNeighborsClassifier(n_neighbors=5)

# 3. Scientific Validation (10-Fold CV)
print("\n--- Starting 10-Fold Cross-Validation (KNN) ---")
cv = StratifiedKFold(n_splits=10, shuffle=True, random_state=42)
scoring = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted']

start_time = time.time()
scores = cross_validate(knn_model, X, y, cv=cv, scoring=scoring)
end_time = time.time()

print(f"\nResults for KNN:")
print(f"Accuracy:  {scores['test_accuracy'].mean() * 100:.2f}%")
print(f"Processing Time: {end_time - start_time:.4f} seconds")

# 4. Confusion Matrix
print("\nGenerating Confusion Matrix...")
X_train_internal, X_test_internal, y_train_internal, y_test_internal = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
knn_model.fit(X_train_internal, y_train_internal)
y_pred = knn_model.predict(X_test_internal)

cm = confusion_matrix(y_test_internal, y_pred, labels=knn_model.classes_)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=knn_model.classes_)

plt.figure(figsize=(10, 8))
disp.plot(cmap=plt.cm.Reds, xticks_rotation=45)
plt.title("Confusion Matrix: KNN")
plt.tight_layout()
plt.show()

# 5. Train Final Model & SAVE
print("\nTraining Final Model on full training set...")
knn_model.fit(X, y)

# Save the model
joblib.dump(knn_model, 'models/knn_model.pkl')
print("Saved trained model to 'models/knn_model.pkl'")

