
import joblib

model = joblib.load("fraud_email_model.pkl")

normal_text = (
    "Thank you for applying for our software development internship. "
    "Our recruitment team will review your application and contact you "
    "regarding the interview schedule and internship details."
)

suspicious_text = (
    "Congratulations! You are selected for an internship. "
    "Pay a registration fee immediately to secure your position. "
    "No interview is required."
)

for name, text in [
    ("Normal message", normal_text),
    ("Suspicious message", suspicious_text),
]:
    prediction = model.predict([text])[0]
    probabilities = model.predict_proba([text])[0]

    print(f"\n{name}")
    print("Prediction:", prediction)
    print("Classes:", model.classes_)
    print("Probabilities:", probabilities)
