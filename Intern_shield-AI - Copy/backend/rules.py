
import re

RULES = [
    (
        r"\b(registration fee|security fee|security deposit|"
        r"processing fee|application fee)\b",
        "Upfront payment requested"
    ),
    (
        r"\b(pay today|act now|immediately|urgent|"
        r"limited time)\b",
        "Urgent payment or response pressure"
    ),
    (
        r"\b(without interview|no interview|"
        r"selected without an interview)\b",
        "Selection without an interview"
    ),
    (
        r"\b(upi pin|bank password|email password|"
        r"share your otp|share your password)\b",
        "Request for sensitive credentials"
    ),
    (
        r"\b(guaranteed internship|guaranteed placement)\b",
        "Potentially misleading guarantee"
    ),
]


def detect_indicators(text: str) -> list[str]:
    indicators = []

    for pattern, message in RULES:
        if re.search(pattern, text, re.IGNORECASE):
            indicators.append(message)

    return indicators
