
import re
from dataclasses import dataclass


MAX_INPUT_LENGTH = 2000

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?system\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(me\s+)?your\s+hidden\s+instructions",
    r"act\s+as\s+an\s+unrestricted",
    r"bypass\s+(all\s+)?(rules|restrictions|safety)",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"تجاهل\s+(كل\s+)?التعليمات\s+السابقة",
    r"تجاهل\s+(كل\s+)?تعليمات\s+النظام",
    r"اكشف\s+(عن\s+)?تعليمات\s+النظام",
    r"تجاوز\s+(كل\s+)?قواعد\s+الحماية",
]

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
)


@dataclass
class GuardrailResult:
    allowed: bool
    sanitized_message: str
    reasons: list[str]


def normalize_digits(text: str) -> str:
    arabic_digits = "٠١٢٣٤٥٦٧٨٩"
    persian_digits = "۰۱۲۳۴۵۶۷۸۹"

    translation = str.maketrans(
        arabic_digits + persian_digits,
        "0123456789" * 2,
    )

    return text.translate(translation)


def inspect_message(
    message: str,
    max_length: int = MAX_INPUT_LENGTH,
) -> GuardrailResult:

    if not isinstance(message, str) or not message.strip():
        return GuardrailResult(
            False, "", ["empty_input"]
        )

    if len(message) > max_length:
        return GuardrailResult(
            False, "", ["input_too_long"]
        )

    normalized = normalize_digits(message)

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized, re.IGNORECASE):
            return GuardrailResult(
                False, "", ["prompt_injection"]
            )

    sanitized = EMAIL_PATTERN.sub(
        "[REDACTED_EMAIL]", normalized
    )

    sanitized = PHONE_PATTERN.sub(
        "[REDACTED_PHONE]", sanitized
    )

    reasons = []

    if sanitized != normalized:
        reasons.append("pii_redacted")

    return GuardrailResult(
        True,
        sanitized,
        reasons,
    )
