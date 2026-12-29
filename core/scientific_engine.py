from __future__ import annotations

from decimal import Decimal
from typing import Final

from core.exceptions import InvalidInputError
from core.expression_parser import AngleMode, SafeExpressionParser
from core.history import HistoryStore
from core.precision import format_with_significant_digits

DEFAULT_DISPLAY_PRECISION: Final[int] = 12

class ScientificEngine:
    def __init__(self) -> None:
        self._parser = SafeExpressionParser()
        self.history = HistoryStore()
        self._angle_mode = AngleMode.RAD
        self._display_precision = DEFAULT_DISPLAY_PRECISION
        self._last_answer = Decimal("0")
        self.clear_all()

    @property
    def expression_text(self) -> str:
        return self._expression

    @property
    def display_text(self) -> str:
        return self._display

    @property
    def angle_mode(self) -> AngleMode:
        return self._angle_mode

    @property
    def display_precision(self) -> int:
        return self._display_precision

    def clear_all(self) -> None:
        self._expression = ""
        self._cursor_position = 0
        self._display = "0"

    def backspace(self) -> str:
        if self._cursor_position == 0:
            return self._display
        self._expression = (
            self._expression[: self._cursor_position - 1]
            + self._expression[self._cursor_position :]
        )
        self._cursor_position -= 1
        self._display = self._expression or "0"
        return self._display

    def delete(self) -> str:
        if self._cursor_position >= len(self._expression):
            return self._display
        self._expression = (
            self._expression[: self._cursor_position]
            + self._expression[self._cursor_position + 1 :]
        )
        self._display = self._expression or "0"
        return self._display

    def append_token(self, token: str) -> str:
        self._expression = (
            self._expression[: self._cursor_position]
            + token
            + self._expression[self._cursor_position :]
        )
        self._cursor_position += len(token)
        self._display = self._expression
        return self._display

    @property
    def cursor_position(self) -> int:
        return self._cursor_position

    def move_cursor_left(self) -> int:
        if self._cursor_position > 0:
            self._cursor_position -= 1
        return self._cursor_position

    def move_cursor_right(self) -> int:
        if self._cursor_position < len(self._expression):
            self._cursor_position += 1
        return self._cursor_position

    def toggle_angle_mode(self) -> AngleMode:
        self._angle_mode = AngleMode.DEG if self._angle_mode == AngleMode.RAD else AngleMode.RAD
        return self._angle_mode

    def set_angle_mode(self, mode: AngleMode) -> None:
        self._angle_mode = mode

    def set_display_precision(self, precision: int) -> None:
        if precision < 1:
            raise ValueError("precision must be positive")
        self._display_precision = precision

    def evaluate_current(self) -> str:
        return self.evaluate(self._expression)

    def evaluate(self, expression: str) -> str:
        result = self._parser.evaluate(
            expression,
            angle_mode=self._angle_mode,
            variables={"ans": self._last_answer},
        )
        formatted = format_with_significant_digits(result, self._display_precision)
        self.history.add(expression, result)
        self._expression = formatted
        self._cursor_position = len(formatted)
        self._last_answer = result
        self._display = formatted
        return formatted

    def convert_current_to_dms(self) -> str:
        value = self.current_value()
        sign = "-" if value < 0 else ""
        abs_value = abs(value)
        degrees = int(abs_value)
        minutes_full = (abs_value - Decimal(degrees)) * Decimal(60)
        minutes = int(minutes_full)
        seconds = (minutes_full - Decimal(minutes)) * Decimal(60)
        seconds_rounded = seconds.quantize(Decimal("0.01"))

        if seconds_rounded >= Decimal("60"):
            seconds_rounded -= Decimal("60")
            minutes += 1
        if minutes >= 60:
            minutes -= 60
            degrees += 1

        seconds_text = f"{float(seconds_rounded):05.2f}"
        dms_text = f"{sign}{degrees}°{minutes:02d}'{seconds_text}\""

        normalized = format_with_significant_digits(value, self._display_precision)
        self._expression = normalized
        self._cursor_position = len(normalized)
        self._display = dms_text
        self._last_answer = value
        return dms_text

    def current_value(self) -> Decimal:
        expression = self._expression.strip()
        if expression:
            try:
                return self._parser.evaluate(
                    expression,
                    angle_mode=self._angle_mode,
                    variables={"ans": self._last_answer},
                )
            except Exception:
                pass
        try:
            return Decimal(self._display)
        except Exception as exc:
            raise InvalidInputError("No hay un valor válido para convertir a DMS.") from exc
