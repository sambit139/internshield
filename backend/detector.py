
from pathlib import Path
import joblib

from backend.rules import detect_indicators


# ============================================================
# 1. Load InternShield V1
# ============================================================

MODEL_PATH = Path(__file__).resolve().parent / "internshield_model.joblib"

try:
    artifact = joblib.load(MODEL_PATH)

    model = artifact["model"]
    FRAUD_LABEL = artifact["fraud_label"]
    FRAUD_THRESHOLD = artifact["threshold"]

    if FRAUD_LABEL not in model.classes_:
        raise ValueError("Fraud label not found in model classes.")

    MODEL_STATUS = "Loaded"

except Exception as exc:
    model = None
    FRAUD_LABEL = None
    FRAUD_THRESHOLD = None
    MODEL_STATUS = f"Unavailable: {type(exc).__name__}"


# ============================================================
# 2. Risk classification configuration
# ============================================================

HIGH_RISK_INDICATORS = {
    "Upfront payment requested",
    "Sensitive authentication information requested",
}

SUSPICIOUS_INDICATORS = {
    "Urgent response pressure",
    "Selection without an interview",
    "Potentially misleading guarantee",
    "Potentially misleading earnings claim",
}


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

    high_risk_found = any(
        item in HIGH_RISK_INDICATORS
        for item in indicators
    )

    suspicious_found = any(
        item in SUSPICIOUS_INDICATORS
        for item in indicators
    )

    # --------------------------------------------------------
    # Machine learning prediction
    # --------------------------------------------------------

    ml_prediction = None
    ml_confidence = None
    ml_fraud_probability = None
    ml_flagged = False
    model_status_local = MODEL_STATUS

    if model is not None:

        try:
            probabilities = model.predict_proba([text])[0]
            classes = list(model.classes_)

            fraud_index = classes.index(FRAUD_LABEL)

            ml_fraud_probability = (
                float(probabilities[fraud_index]) * 100
            )

            ml_flagged = (
                ml_fraud_probability >= FRAUD_THRESHOLD * 100
            )

            ml_prediction = int(
                FRAUD_LABEL if ml_flagged
                else next(c for c in classes if c != FRAUD_LABEL)
            )

            predicted_index = classes.index(ml_prediction)

            ml_confidence = round(
                float(probabilities[predicted_index]) * 100,
                2
            )

            ml_fraud_probability = round(
                ml_fraud_probability,
                2
            )

            model_status_local = "Active"

        except Exception as exc:

            ml_prediction = None
            ml_confidence = None
            ml_fraud_probability = None
            ml_flagged = False

            model_status_local = (
                f"Prediction failed: {type(exc).__name__}"
            )

    # --------------------------------------------------------
    # Risk classification
    # --------------------------------------------------------

    if high_risk_found:
        category = "high_risk"

    elif suspicious_found or ml_flagged:
        category = "suspicious"

    else:
        category = "needs_verification"

    # --------------------------------------------------------
    # Recommendations
    # --------------------------------------------------------

    next_steps = {

        "high_risk": [
            "Do not pay any upfront internship fee.",
            "Never share OTPs, passwords or UPI PINs.",
            "Verify the recruiter through official company channels.",
            "Contact your college placement cell."
        ],

        "suspicious": [
            "Verify the recruiter and company domain.",
            "Confirm the interview and selection process.",
            "Check the official company careers website.",
            "Ask your placement cell to verify the opportunity."
        ],

        "needs_verification": [
            "Check the official company website.",
            "Verify the recruiter independently.",
            "Review the offer and payment terms carefully.",
            "Never share authentication credentials."
        ]
    }

    # --------------------------------------------------------
    # Explanation
    # --------------------------------------------------------

    explanations = {

        "high_risk": (
            "Serious warning signs were detected by rule-based "
            "checks. The offer requests upfront payment or "
            "sensitive authentication information. Do not proceed "
            "until independently verified."
        ),

        "suspicious": (
            "Potentially suspicious recruitment practices or "
            "suspicious text patterns were detected. Verify the "
            "recruiter, company and selection process independently."
        ),

        "needs_verification": (
            "No configured warning signs were detected. However, "
            "this does not establish that the offer is legitimate. "
            "Verify it independently."
        )
    }

    # --------------------------------------------------------
    # Return analysis result
    # --------------------------------------------------------

    return {

        "risk_category": category,

        "model_status": model_status_local,

        "ml_prediction": ml_prediction,

        "model_confidence_percent": ml_confidence,

        "ml_fraud_probability_percent": ml_fraud_probability,

        "ml_threshold_percent": (
            round(FRAUD_THRESHOLD * 100, 2)
            if FRAUD_THRESHOLD is not None
            else None
        ),

        "ml_flagged": ml_flagged,

        "indicators": indicators,

        "explanation": explanations[category],

        "next_steps": next_steps[category],

        "disclaimer": (
            "InternShield is a prototype using a machine learning "
            "model trained on a job-posting dataset and heuristic "
            "rule-based checks. Model performance was evaluated "
            "on a held-out portion of that dataset. Results on "
            "individual internship offers may differ. A risk "
            "category is not proof of fraud or legitimacy. "
            "Always verify internship offers independently."
        )
    }
