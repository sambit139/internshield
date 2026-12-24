
import re

RULES = [
    (
        r"\b(registration fee|security fee|security deposit|"
        r"processing fee|application fee|training fee|"
        r"joining fee|upfront payment|advance payment|"
        r"pay to secure|payment required)\b",
        "Upfront payment requested"
    ),
    (
        r"\b(otp|one[- ]time password|upi pin|"
        r"bank password|email password|account password|"
        r"login credentials|password)\b",
        "Sensitive authentication information requested"
    ),
    (
        r"\b(bank details|bank account details|"
        r"account details|card details|"
        r"credit card number)\b",
        "Financial information requested"
    ),
    (
        r"\b(act now|immediately|urgent|limited time|"
        r"within \d+ hours?|respond today|last chance|"
        r"expires today|hurry)\b",
        "Urgent response pressure"
    ),
    (
        r"\b(without an? interview|no interview|"
        r"selected without interview|"
        r"direct selection without interview)\b",
        "Selection without an interview"
    ),
    (
        r"\b(guarantee(?:d)?\s+(?:an?\s+)?"
        r"(?:internship|placement|job)|"
        r"100%\s+placement\s+guarantee)\b",
        "Potentially misleading guarantee"
    ),
    (
        r"\b(earn(?:ing)?|income)\b.{0,50}"
        r"\b(per day|daily|per week|weekly|"
        r"every day|every week)\b",
        "Potentially misleading earnings claim"
    ),
]


def detect_indicators(text: str) -> list[str]:
    indicators = []

    for pattern, message in RULES:
        if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
            indicators.append(message)

    return indicators
