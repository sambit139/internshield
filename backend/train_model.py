import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score
)


# 1. Load and prepare data
df = pd.read_csv("data/job_postings_train.csv")

text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits"
]

df[text_columns] = df[text_columns].fillna("").astype(str)

X = df[text_columns].agg(" ".join, axis=1)
y = df["fraudulent"]


# 2. Split: 70% train, 15% tuning, 15% holdout
X_train, X_temp, y_train, y_temp = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

X_tune, X_holdout, y_tune, y_holdout = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

print("DATA SPLIT")
print("Training:", len(X_train))
print("Threshold tuning:", len(X_tune))
print("Final holdout:", len(X_holdout))


# 3. Build V1 model
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=100000,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True,
            strip_accents="unicode"
        )
    ),
    (
        "classifier",
        LogisticRegression(
            solver="liblinear",
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        )
    )
])


# 4. Train
print("\nTraining InternShield V1...")
model.fit(X_train, y_train)


# 5. Select threshold using tuning data
tune_probabilities = model.predict_proba(X_tune)[:, 1]

precision_values, recall_values, thresholds = (
    precision_recall_curve(y_tune, tune_probabilities)
)

f1_values = (
    2 * precision_values[:-1] * recall_values[:-1]
    / (
        precision_values[:-1] + recall_values[:-1] + 1e-10
    )
)

best_index = np.argmax(f1_values)
best_threshold = thresholds[best_index]

print("\nTHRESHOLD TUNING RESULTS")
print("Selected threshold:", round(best_threshold, 4))
print("Tuning precision:", round(precision_values[best_index], 4))
print("Tuning recall:", round(recall_values[best_index], 4))
print("Tuning F1:", round(f1_values[best_index], 4))


# 6. Evaluate ONCE on untouched holdout data
holdout_probabilities = model.predict_proba(X_holdout)[:, 1]

holdout_predictions = (
    holdout_probabilities >= best_threshold
).astype(int)

print("\nFINAL HOLDOUT CLASSIFICATION REPORT")

print(
    classification_report(
        y_holdout,
        holdout_predictions,
        target_names=["Genuine", "Fraudulent"],
        digits=4
    )
)

print("\nFINAL HOLDOUT CONFUSION MATRIX")
print(confusion_matrix(y_holdout, holdout_predictions))

print(
    "\nHOLDOUT AVERAGE PRECISION:",
    round(
        average_precision_score(y_holdout, holdout_probabilities),
        4
    )
)

print(
    "HOLDOUT ROC-AUC:",
    round(
        roc_auc_score(y_holdout, holdout_probabilities),
        4
    )
)

print("\nFINAL THRESHOLD:", round(best_threshold, 4))

# 7. Save the trained model and selected threshold
artifact = {
    "model": model,
    "threshold": float(best_threshold),
    "model_name": "InternShield V1",
    "fraud_label": 1
}

joblib.dump(
    artifact,
    "backend/internshield_model.joblib"
)

print("\nModel saved successfully!")
print("Location: backend/internshield_model.joblib")