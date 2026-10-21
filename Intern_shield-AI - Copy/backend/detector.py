from pathlib import Path
import joblib

from backend.rules import detect_indicators


# ============================================================
# 1. Load the trained ML model
# ============================================================

MODEL_PATH = Path(__file__).resolve().parent / "fraud_email_model.pkl"

try:
    model = joblib.load(MODEL_PATH)
    MODEL_STATUS = "Loaded"
except Exception as exc:
    model = None
    MODEL_STATUS = f"Unavailable: {type(exc).__name__}"


# ============================================================
# 2. Model label configuration
# ============================================================

# Class 1 is NOT confirmed to mean fraud yet.
# Do not use this label for risk classification until verified.
FRAUD_LABEL = 1
FRAUD_LABEL_VERIFIED = False


# ============================================================
# 3. Analyze internship offer
# ============================================================

def analyze_offer(text: str) -> dict:
    text = text.strip()

    if len(text) < 10:
        raise ValueError(
            "Please enter a longer internship offer message."
        )

    # --------------------------------------------------------
    # Rule-based detection
    # --------------------------------------------------------

    indicators = detect_indicators(text)

    payment_warning = any(
        "payment" in str(item).lower()
        for item in indicators
    )

    credential_warning = any(
        "credentials" in str(item).lower()
        for item in indicators
    )

    # --------------------------------------------------------
    # Machine learning prediction
    # --------------------------------------------------------

    ml_prediction = None
    ml_confidence = None
    ml_fraud_probability = None
    model_status_local = MODEL_STATUS

    if model is not None:
        try:
            prediction = model.predict([text])[0]

            ml_prediction = (
                prediction.item()
                if hasattr(prediction, "item")
                else prediction
            )

            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba([text])[0]
                classes = list(model.classes_)

                predicted_index = classes.index(ml_prediction)

                ml_confidence = round(
                    float(probabilities[predicted_index]) * 100,
                    2
                )

                # Calculate fraud probability only after
                # the meaning of the fraud label is verified.
                if FRAUD_LABEL_VERIFIED and FRAUD_LABEL in classes:
                    fraud_index = classes.index(FRAUD_LABEL)

                    ml_fraud_probability = round(
                        float(probabilities[fraud_index]) * 100,
                        2
                    )

            model_status_local = "Active"

        except Exception as exc:
            ml_prediction = None
            ml_confidence = None
            ml_fraud_probability = None
            model_status_local = (
                f"Prediction failed: {type(exc).__name__}"
            )

    # --------------------------------------------------------
    # Risk classification
    # --------------------------------------------------------
    # Until the model's class labels are verified, use
    # rule-based indicators to determine the risk category.

    if payment_warning or credential_warning:
        category = "high_risk"

    elif indicators:
        category = "suspicious"

    else:
        category = "needs_verification"

    # --------------------------------------------------------
    # Recommended next steps
    # --------------------------------------------------------

    next_steps = {
        "high_risk": [
            "Do not pay any upfront fee.",
            "Never share passwords, OTPs or UPI PINs.",
            "Verify the company independently.",
            "Contact your college placement cell."
        ],

        "suspicious": [
            "Verify the recruiter and company domain.",
            "Check the official company careers website.",
            "Ask your college placement cell for help."
        ],

        "needs_verification": [
            "Check the official company website.",
            "Verify the recruiter independently.",
            "Read all offer terms before accepting."
        ]
    }

    # --------------------------------------------------------
    # Explanation
    # --------------------------------------------------------

    if payment_warning or credential_warning:
        explanation = (
            "Potentially serious warning signs detected. "
            "Do not send money or sensitive information. "
            "Verify the offer independently."
        )

    elif indicators:
        explanation = (
            "Some warning signs were detected. "
            "Verify the recruiter and offer independently."
        )

    else:
        explanation = (
            "No configured warning signs were detected. "
            "This does not mean the offer is safe. "
            "Verify it independently."
        )

    # --------------------------------------------------------
    # Return analysis result
    # --------------------------------------------------------

    return {
        "risk_category": category,
        "model_status": model_status_local,
        "ml_prediction": ml_prediction,
        "model_confidence_percent": ml_confidence,
        "ml_fraud_probability_percent": ml_fraud_probability,
        "indicators": indicators,
        "explanation": explanation,
        "next_steps": next_steps[category],
        "disclaimer": (
            "Prototype result using machine learning and "
            "rule-based checks. Predictions may be incorrect. "
            "The model's fraud-label mapping has not yet been "
            "verified. Always verify the offer independently."
        )
    }