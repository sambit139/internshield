
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score
)


# 1. Load dataset
df = pd.read_csv("data/job_postings_train.csv")

text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits"
]

categorical_columns = []

binary_columns = [
    "telecommuting",
    "has_company_logo",
    "has_questions"
]


# 2. Prepare text features
df[text_columns] = df[text_columns].fillna("").astype(str)

df["combined_text"] = df[text_columns].agg(" ".join, axis=1)

# Missing categorical values get their own category
df[categorical_columns] = (
    df[categorical_columns].fillna("Unknown").astype(str)
)

X = df[
    ["combined_text"] + categorical_columns + binary_columns
].copy()

y = df["fraudulent"]


# 3. Split data
X_train, X_val, y_train, y_val = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# 4. Build preprocessing pipeline
preprocessor = ColumnTransformer(
    transformers=[
        (
            "text",
            TfidfVectorizer(
                max_features=100000,
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True,
                strip_accents="unicode"
            ),
            "combined_text"
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_columns
        ),
        (
            "binary",
            "passthrough",
            binary_columns
        )
    ]
)


# 5. Build complete ML pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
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


# 6. Train
print("Training InternShield Model V2...")
model.fit(X_train, y_train)

predictions = model.predict(X_val)
probabilities = model.predict_proba(X_val)[:, 1]


# 7. Evaluate
print("\nCLASSIFICATION REPORT")

print(
    classification_report(
        y_val,
        predictions,
        target_names=["Genuine", "Fraudulent"],
        digits=4
    )
)

print("\nCONFUSION MATRIX")
print(confusion_matrix(y_val, predictions))

print(
    "\nAVERAGE PRECISION:",
    round(average_precision_score(y_val, probabilities), 4)
)

print(
    "ROC-AUC:",
    round(roc_auc_score(y_val, probabilities), 4)
)


# 8. Compare classification thresholds
print("\nTHRESHOLD COMPARISON")

for threshold in [0.30, 0.40, 0.45, 0.50, 0.55, 0.60]:
    threshold_predictions = (
        probabilities >= threshold
    ).astype(int)

    precision = precision_score(
        y_val, threshold_predictions, zero_division=0
    )

    recall = recall_score(
        y_val, threshold_predictions, zero_division=0
    )

    f1 = f1_score(
        y_val, threshold_predictions, zero_division=0
    )

    print(
        f"Threshold: {threshold:.2f} | "
        f"Precision: {precision:.4f} | "
        f"Recall: {recall:.4f} | "
        f"F1: {f1:.4f}"
    )


# 9. Inspect a few prediction errors
results = pd.DataFrame({
    "text": X_val["combined_text"],
    "actual": y_val,
    "predicted": predictions,
    "fraud_probability": probabilities
})

missed_fraud = results[
    (results["actual"] == 1) &
    (results["predicted"] == 0)
]

false_positives = results[
    (results["actual"] == 0) &
    (results["predicted"] == 1)
]

print("\nMISSED FRAUDULENT POSTINGS")
print(
    missed_fraud[["text", "fraud_probability"]]
    .head(3)
    .to_string(index=False, max_colwidth=250)
)

print("\nFALSE POSITIVES")
print(
    false_positives[["text", "fraud_probability"]]
    .head(3)
    .to_string(index=False, max_colwidth=250)
)
