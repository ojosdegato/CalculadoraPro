from __future__ import annotations

from decimal import Context, Decimal, ROUND_HALF_EVEN

DECIMAL_CONTEXT = Context(prec=50, rounding=ROUND_HALF_EVEN)
DISPLAY_PLACES = Decimal("1.000000000000")


def normalize_for_display(value: Decimal) -> str:
    if value.adjusted() >= DECIMAL_CONTEXT.prec - 12:
        return format(value.normalize(context=DECIMAL_CONTEXT), "g")
    quantized = value.quantize(DISPLAY_PLACES, context=DECIMAL_CONTEXT).normalize(context=DECIMAL_CONTEXT)
    text = format(quantized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def format_with_significant_digits(value: Decimal, significant_digits: int) -> str:
    if significant_digits < 1:
        raise ValueError("significant_digits must be positive")
    text = format(value.normalize(), f".{significant_digits}g")
    if "e" in text.lower():
        fixed = format(value.normalize(), "f")
        digits = fixed.replace("-", "").replace(".", "").lstrip("0")
        if len(digits) <= significant_digits:
            text = fixed
    if "." in text and "e" not in text.lower():
        text = text.rstrip("0").rstrip(".")
    return text if text != "-0" else "0"
