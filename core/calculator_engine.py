from __future__ import annotations

from enum import Enum
from typing import Final

from core.expression_parser import AngleMode
from core.history import HistoryEntry
from core.programmer_engine import ProgrammerEngine
from core.scientific_engine import ScientificEngine
from core.standard_engine import Operator, StandardEngine

MEMORY_KEYS: Final[set[str]] = {"MC", "MR", "M+", "M-", "MS"}
SCIENTIFIC_SIMPLE_KEYS: Final[set[str]] = {
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    ".", "+", "-", "×", "÷", "(", ")", "^", "%",
}
SCIENTIFIC_FUNCTION_KEYS: Final[dict[str, str]] = {
    "sin": "sin(",
    "cos": "cos(",
    "tan": "tan(",
    "sec": "sec(",
    "csc": "csc(",
    "cot": "cot(",
    "asin": "asin(",
    "acos": "acos(",
    "atan": "atan(",
    "sinh": "sinh(",
    "cosh": "cosh(",
    "tanh": "tanh(",
    "asinh": "asinh(",
    "acosh": "acosh(",
    "atanh": "atanh(",
    "ln": "ln(",
    "log": "log(",
    "√x": "sqrt(",
    "n!": "fact(",
    "|x|": "abs(",
    "floor": "floor(",
    "ceil": "ceil(",
    "deg": "deg(",
    "Ans": "ans",
}


class CalculatorMode(str, Enum):
    STANDARD = "standard"
    SCIENTIFIC = "scientific"
    PROGRAMMER = "programmer"


class CalculatorEngine:
    def __init__(self) -> None:
        self.mode = CalculatorMode.STANDARD
        self.standard = StandardEngine()
        self.scientific = ScientificEngine()
        self.programmer = ProgrammerEngine()

    @property
    def display_text(self) -> str:
        if self.mode == CalculatorMode.SCIENTIFIC:
            return self.scientific.display_text
        return self.standard.display_text

    @property
    def expression_text(self) -> str:
        if self.mode == CalculatorMode.SCIENTIFIC:
            return self.scientific.expression_text
        return self.standard.expression_text

    @property
    def history_entries(self) -> list[HistoryEntry]:
        if self.mode == CalculatorMode.SCIENTIFIC:
            return self.scientific.history.list_entries()
        return self.standard.history.list_entries()

    @property
    def memory_indicator(self) -> str:
        return "M" if self.standard.memory.has_value else ""

    @property
    def scientific_angle_mode_text(self) -> str:
        return self.scientific.angle_mode.value.upper()

    @property
    def scientific_display_precision(self) -> int:
        return self.scientific.display_precision

    def set_mode(self, mode: CalculatorMode) -> None:
        self.mode = mode

    def set_scientific_angle_mode(self, mode: str) -> None:
        if mode.lower() == "deg":
            self.scientific.set_angle_mode(AngleMode.DEG)
        else:
            self.scientific.set_angle_mode(AngleMode.RAD)

    def set_scientific_display_precision(self, precision: int) -> None:
        self.scientific.set_display_precision(precision)

    def press(self, key: str) -> str:
        if self.mode == CalculatorMode.SCIENTIFIC:
            return self._press_scientific(key)
        if self.mode != CalculatorMode.STANDARD:
            return self.display_text

        if key in "0123456789":
            return self.standard.input_digit(key)
        if key == ".":
            return self.standard.input_decimal_separator()
        if key == "±":
            return self.standard.toggle_sign()
        if key == "⌫":
            return self.standard.backspace()
        if key == "CE":
            self.standard.clear_entry()
            return self.display_text
        if key == "C":
            self.standard.clear_all()
            return self.display_text
        if key in {"+", "-", "×", "÷"}:
            op = Operator(key)
            return self.standard.set_operator(op)
        if key == "=":
            return self.standard.equals()
        if key == "%":
            return self.standard.percent()
        if key == "x²":
            return self.standard.square()
        if key == "√x":
            return self.standard.sqrt()
        if key == "1/x":
            return self.standard.reciprocal()
        if key in MEMORY_KEYS:
            if key == "MC":
                self.standard.memory_clear()
                return self.display_text
            if key == "MR":
                return self.standard.memory_recall()
            if key == "M+":
                self.standard.memory_add()
                return self.display_text
            if key == "M-":
                self.standard.memory_subtract()
                return self.display_text
            self.standard.memory_store()
            return self.display_text
        return self.display_text

    def _press_scientific(self, key: str) -> str:
        if key in MEMORY_KEYS:
            memory = self.standard.memory
            if key == "MR":
                self.scientific.clear_all()
                return self.scientific.append_token(str(memory.recall()))
            if key == "MC":
                memory.clear()
            else:
                operation = {"M+": memory.add, "M-": memory.subtract, "MS": memory.store}[key]
                operation(self.scientific.current_value())
            return self.scientific.display_text
        if key in {"^2", "^3", "10^", "e^"}:
            return self.scientific.append_token(key)
        if key in SCIENTIFIC_SIMPLE_KEYS:
            return self.scientific.append_token(key)
        if key in SCIENTIFIC_FUNCTION_KEYS:
            return self.scientific.append_token(SCIENTIFIC_FUNCTION_KEYS[key])
        if key == "π":
            return self.scientific.append_token("pi")
        if key == "e":
            return self.scientific.append_token("e")
        if key == "Exp":
            return self.scientific.append_token("e")
        if key.endswith("("):
            return self.scientific.append_token(key)
        if key == "⌫":
            return self.scientific.backspace()
        if key == "DEL":
            return self.scientific.delete()
        if key == "←":
            self.scientific.move_cursor_left()
            return self.scientific.display_text
        if key == "→":
            self.scientific.move_cursor_right()
            return self.scientific.display_text
        if key in {"C", "CE"}:
            self.scientific.clear_all()
            return self.scientific.display_text
        if key == "DEG/RAD":
            self.scientific.toggle_angle_mode()
            return self.scientific.display_text
        if key == "=":
            return self.scientific.evaluate_current()
        return self.scientific.display_text
