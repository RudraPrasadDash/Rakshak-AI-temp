"""Deterministic multilingual redaction rules for sensitive values."""

import re
from dataclasses import dataclass
from typing import Callable


_DIGITS = "0-9०-९୦-୯"
_NUMBER = rf"[{_DIGITS}](?:[ \t-]*[{_DIGITS}]){{3,17}}"
_CONNECTOR = r"(?:\s*(?:is|are|number|no\.?|नंबर|संख्या|ନମ୍ବର|ସଂଖ୍ୟା|:|=)\s*)"
_PASSWORD_CONNECTOR = r"(?:\s*(?:is|are|है|हैं|ହେଉଛି|:|=)\s*)"


@dataclass(frozen=True)
class RedactionRule:
    name: str
    labels: tuple[str, ...]
    value_pattern: str
    valid_value: Callable[[str], bool]


def _digits_only(value: str) -> str:
    translated = value.translate(str.maketrans("०१२३४५६७८९୦୧୨୩୪୫୬୭୮୯", "01234567890123456789"))
    return "".join(char for char in translated if char.isdigit())


def _count_between(minimum: int, maximum: int) -> Callable[[str], bool]:
    return lambda value: minimum <= len(_digits_only(value)) <= maximum


def _pan(value: str) -> bool:
    compact = "".join(char for char in value if char.isalnum()).upper()
    return bool(re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", compact))


RULES: tuple[RedactionRule, ...] = (
    RedactionRule(
        "OTP",
        (
            "one time password",
            "one-time password",
            "verification code",
            "security code",
            "otp",
            "ओटीपी",
            "वन टाइम पासवर्ड",
            "एक बार का पासवर्ड",
            "सत्यापन कोड",
            "ପ୍ରମାଣୀକରଣ କୋଡ",
            "ଓଟିପି",
            "one time password",
            "ek baar ka password",
            "ek bar ka password",
            "satyapan code",
        ),
        _CONNECTOR + _NUMBER,
        _count_between(4, 8),
    ),
    RedactionRule(
        "PIN",
        (
            "pin number",
            "atm pin",
            "upi pin",
            "pin",
            "पिन नंबर",
            "गुप्त पिन",
            "ପିନ୍ ନମ୍ବର",
            "ଗୁପ୍ତ ପିନ୍",
            "pin number",
            "gopniya pin",
        ),
        _CONNECTOR + _NUMBER,
        _count_between(4, 6),
    ),
    RedactionRule(
        "PASSWORD",
        (
            "password",
            "passcode",
            "पासवर्ड",
            "पासकोड",
            "ପାସୱାର୍ଡ",
            "ପାସକୋଡ",
            "gopniya password",
            "gupt password",
        ),
        _PASSWORD_CONNECTOR + r"(?:[\"']([^\"']+)[\"']|([^\s,.;!?]+))",
        lambda _: True,
    ),
    RedactionRule(
        "AADHAAR",
        (
            "aadhaar number",
            "aadhar number",
            "aadhaar",
            "aadhar",
            "आधार नंबर",
            "आधार संख्या",
            "आधार",
            "ଆଧାର ନମ୍ବର",
            "ଆଧାର ସଂଖ୍ୟା",
            "ଆଧାର",
            "aadhaar number",
            "aadhar no",
        ),
        _CONNECTOR + _NUMBER,
        _count_between(12, 12),
    ),
    RedactionRule(
        "PAN",
        (
            "pan card",
            "pan number",
            "pan",
            "पैन कार्ड",
            "पैन नंबर",
            "पैन",
            "ପାନ କାର୍ଡ",
            "ପାନ ନମ୍ବର",
            "ପାନ",
            "pan card",
        ),
        _CONNECTOR + r"[A-Za-z]{5}[0-9०-९]{4}[A-Za-z]",
        _pan,
    ),
    RedactionRule(
        "BANK_ACCOUNT",
        (
            "bank account number",
            "account number",
            "bank account",
            "a/c",
            "ac no",
            "बैंक खाता नंबर",
            "खाता नंबर",
            "खाता संख्या",
            "बैंक अकाउंट",
            "ବ୍ୟାଙ୍କ ଖାତା ନମ୍ବର",
            "ଖାତା ନମ୍ବର",
            "ବ୍ୟାଙ୍କ ଆକାଉଣ୍ଟ",
            "bank account",
            "account number",
            "khata number",
            "khata sankhya",
        ),
        _CONNECTOR + _NUMBER,
        _count_between(9, 18),
    ),
)


def _label_expression(labels: tuple[str, ...]) -> str:
    ordered = sorted(labels, key=len, reverse=True)
    return "(?:" + "|".join(re.escape(label) for label in ordered) + ")"


def redact(text: str) -> str:
    """Replace matched sensitive label/value pairs without using Indic word boundaries."""

    redacted = text
    for rule in RULES:
        expression = re.compile(
            rf"(?<![A-Za-z]){_label_expression(rule.labels)}(?![A-Za-z])"
            rf"{rule.value_pattern}",
            flags=re.IGNORECASE,
        )

        def replace(match: re.Match[str]) -> str:
            value = match.group(0)
            # The final numeric/PAN value is validated after matching the full pair.
            value_match = re.search(rf"[{_DIGITS}A-Za-z][{_DIGITS}A-Za-z \t-]*$", value)
            candidate = value_match.group(0) if value_match else value
            if not rule.valid_value(candidate):
                return value
            return f"[REDACTED_{rule.name}]"

        redacted = expression.sub(replace, redacted)
    return redacted
