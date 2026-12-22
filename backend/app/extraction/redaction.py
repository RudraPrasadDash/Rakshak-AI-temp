"""Deterministic multilingual redaction rules for sensitive values."""

import re
from dataclasses import dataclass
from typing import Callable


_DIGITS = "0-9०-९୦-୯"
_NUMBER = rf"[{_DIGITS}](?:[ \t-]*[{_DIGITS}]){{3,17}}"
_CONNECTOR = r"(?:\s*(?:is|are|number|no\.?|नंबर|संख्या|ନମ୍ବର|ସଂଖ୍ୟା|:|=)\s*)"
_PASSWORD_CONNECTOR = r"(?:\s*(?:is|are|है|हैं|ହେଉଛି|:|=)\s*)"
_PASSWORD_TOKEN = r"[^\s,.;!?]+"
_CARD_NUMBER = rf"[{_DIGITS}](?:[ \t-]*[{_DIGITS}]){{12,18}}"
_CVV = rf"[{_DIGITS}](?:[ \t-]*[{_DIGITS}]){{2,3}}"
_EXPIRY = rf"[{_DIGITS}]{{2}}\s*/\s*[{_DIGITS}]{{2,4}}"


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


def _expiry(value: str) -> bool:
    return bool(re.search(rf"[{_DIGITS}]{{2}}\s*/\s*[{_DIGITS}]{{2,4}}", value))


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
        _PASSWORD_CONNECTOR
        + rf"(?:[\"']([^\"']+)[\"']|({_PASSWORD_TOKEN}))"
        + rf"|\s+(?!(?:your|apna|aapka|tumhara|please|now|share|do|not|आपका|अपना|कृपया|ଦୟାକରି)(?:\s|$))({_PASSWORD_TOKEN})",
        lambda _: True,
    ),
    RedactionRule(
        "CARD_NUMBER",
        (
            "card number",
            "debit card",
            "credit card",
            "कार्ड नंबर",
            "कार्ड संख्या",
            "ଡେବିଟ୍ କାର୍ଡ",
            "କ୍ରେଡିଟ୍ କାର୍ଡ",
            "କାର୍ଡ ନମ୍ବର",
            "card number",
        ),
        _CONNECTOR + _CARD_NUMBER,
        _count_between(13, 19),
    ),
    RedactionRule(
        "CVV",
        (
            "cvv",
            "cvc",
            "सीवीवी",
            "ସିଭିଭି",
            "cvv number",
        ),
        _CONNECTOR + _CVV,
        _count_between(3, 4),
    ),
    RedactionRule(
        "EXPIRY_DATE",
        (
            "expiry date",
            "expiration date",
            "expiry",
            "समाप्ति तारीख",
            "समाप्ति तिथि",
            "ମେୟାଦ ତାରିଖ",
            "ମেয়ାଦ ତାରିଖ",
            "expiry date",
        ),
        _CONNECTOR + _EXPIRY,
        _expiry,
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


def _rule_expression(rule: RedactionRule) -> re.Pattern[str]:
    return re.compile(
        rf"(?<![A-Za-z]){_label_expression(rule.labels)}(?![A-Za-z])"
        rf"(?:{rule.value_pattern})",
        flags=re.IGNORECASE,
    )


def find_pending_sensitive(text: str) -> str | None:
    """Return a sensitive rule whose keyword appears without its value."""

    for rule in RULES:
        label_expression = re.compile(
            rf"(?<![A-Za-z]){_label_expression(rule.labels)}(?![A-Za-z])",
            flags=re.IGNORECASE,
        )
        if label_expression.search(text) and not _rule_expression(rule).search(text):
            return rule.name
    return None


def _bare_value_pattern(rule_name: str) -> tuple[str, Callable[[str], bool]]:
    for rule in RULES:
        if rule.name == rule_name:
            if rule.name == "PASSWORD":
                return _PASSWORD_TOKEN, lambda _: True
            if rule.name == "EXPIRY_DATE":
                return _EXPIRY, _expiry
            return {
                "OTP": (_NUMBER, _count_between(4, 8)),
                "PIN": (_NUMBER, _count_between(4, 6)),
                "AADHAAR": (_NUMBER, _count_between(12, 12)),
                "BANK_ACCOUNT": (_NUMBER, _count_between(9, 18)),
                "CARD_NUMBER": (_CARD_NUMBER, _count_between(13, 19)),
                "CVV": (_CVV, _count_between(3, 4)),
            }[rule.name]
    raise ValueError(f"Unknown redaction rule: {rule_name}")


def redact_pending(text: str, rule_name: str) -> str:
    """Redact the value carried over from a preceding keyword-only segment."""

    pattern, valid_value = _bare_value_pattern(rule_name)
    expression = re.compile(pattern, flags=re.IGNORECASE)

    def replace(match: re.Match[str]) -> str:
        if not valid_value(match.group(0)):
            return match.group(0)
        return f"[REDACTED_{rule_name}]"

    return expression.sub(replace, text, count=1)


def redact(text: str) -> str:
    """Replace matched sensitive label/value pairs without using Indic word boundaries."""

    redacted = text
    for rule in RULES:
        expression = _rule_expression(rule)

        def replace(match: re.Match[str]) -> str:
            value = match.group(0)
            # The final numeric/PAN value is validated after matching the full pair.
            if rule.name == "EXPIRY_DATE":
                candidate = value
            else:
                value_match = re.search(rf"[{_DIGITS}A-Za-z][{_DIGITS}A-Za-z \t-]*$", value)
                candidate = value_match.group(0) if value_match else value
            if not rule.valid_value(candidate):
                return value
            return f"[REDACTED_{rule.name}]"

        redacted = expression.sub(replace, redacted)
    return redacted
