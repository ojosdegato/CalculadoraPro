from __future__ import annotations

from decimal import Decimal, InvalidOperation
from enum import Enum

from core.exceptions import DivisionByZeroError, InvalidInputError
from core.history import HistoryStore
from core.memory import MemoryRegister
from core.precision import DECIMAL_CONTEXT, normalize_for_display


class Operator(str, Enum):
    ADD = "+"
    SUB = "-"
    MUL = "×"
    DIV = "÷"


class StandardEngine:
    def __init__(self) -> None:
        self.memory = MemoryRegister()
        self.history = HistoryStore()
        self.clear_all()

    def clear_all(self) -> None:
        self._display_value = Decimal("0")
        self._input_buffer = "0"
        self._accumulator: Decimal | None = None
        self._pending_operator: Operator | None = None
        self._expression_parts: list[str] = []
        self._new_input = True

    def clear_entry(self) -> None:
        self._display_value = Decimal("0")
        self._input_buffer = "0"
        self._new_input = True

    def input_digit(self, digit: str) -> str:
        if digit not in "0123456789":
            raise InvalidInputError("Se esperaba un dígito.")
        if self._new_input:
            self._input_buffer = digit
            self._new_input = False
        elif self._input_buffer == "0":
            self._input_buffer = digit
        else:
            self._input_buffer += digit
        self._sync_display()
        return self.display_text

    def input_decimal_separator(self) -> str:
        if self._new_input:
            self._input_buffer = "0."
            self._new_input = False
        elif "." not in self._input_buffer:
            self._input_buffer += "."
        self._sync_display()
        return self.display_text

    def toggle_sign(self) -> str:
        if self._input_buffer.startswith("-"):
            self._input_buffer = self._input_buffer[1:]
        elif self._input_buffer != "0":
            self._input_buffer = f"-{self._input_buffer}"
        self._sync_display()
        return self.display_text

    def backspace(self) -> str:
        if self._new_input:
            return self.display_text
        self._input_buffer = self._input_buffer[:-1]
        if not self._input_buffer or self._input_buffer == "-":
            self._input_buffer = "0"
            self._new_input = True
        self._sync_display()
        return self.display_text

    def set_operator(self, op: Operator) -> str:
        self._commit_input()
        if self._accumulator is None:
            self._accumulator = self._display_value
        elif self._pending_operator is not None:
            self._accumulator = self._apply(self._accumulator, self._display_value, self._pending_operator)
            self._display_value = self._accumulator
            self._input_buffer = normalize_for_display(self._display_value)
        self._pending_operator = op
        self._new_input = True
        self._expression_parts = [normalize_for_display(self._accumulator), op.value]
        return self.display_text

    def equals(self) -> str:
        self._commit_input()
        if self._accumulator is None or self._pending_operator is None:
            return self.display_text
        result = self._apply(self._accumulator, self._display_value, self._pending_operator)
        expression = f"{normalize_for_display(self._accumulator)} {self._pending_operator.value} {normalize_for_display(self._display_value)}"
        self.history.add(expression, result)
        self._display_value = result
        self._input_buffer = normalize_for_display(result)
        self._accumulator = None
        self._pending_operator = None
        self._expression_parts = []
        self._new_input = True
        return self.display_text

    def percent(self) -> str:
        self._commit_input()
        if self._pending_operator not in {Operator.ADD, Operator.SUB}:
            self._display_value = DECIMAL_CONTEXT.divide(self._display_value, Decimal("100"))
        else:
            percent_value = DECIMAL_CONTEXT.divide(self._display_value, Decimal("100"))
            self._display_value = DECIMAL_CONTEXT.multiply(self._accumulator, percent_value)
        self._input_buffer = normalize_for_display(self._display_value)
        self._new_input = True
        return self.display_text

    def reciprocal(self) -> str:
        self._commit_input()
        if self._display_value == 0:
            raise DivisionByZeroError("No se puede dividir entre cero.")
        self._display_value = DECIMAL_CONTEXT.divide(Decimal("1"), self._display_value)
        self._input_buffer = normalize_for_display(self._display_value)
        self._new_input = True
        return self.display_text

    def square(self) -> str:
        self._commit_input()
        self._display_value = DECIMAL_CONTEXT.multiply(self._display_value, self._display_value)
        self._input_buffer = normalize_for_display(self._display_value)
        self._new_input = True
        return self.display_text

    def sqrt(self) -> str:
        self._commit_input()
        if self._display_value < 0:
            raise InvalidInputError("No se puede calcular la raíz de un número negativo.")
        self._display_value = DECIMAL_CONTEXT.sqrt(self._display_value)
        self._input_buffer = normalize_for_display(self._display_value)
        self._new_input = True
        return self.display_text

    def memory_store(self) -> None:
        self._commit_input()
        self.memory.store(self._display_value)
        self._new_input = True

    def memory_recall(self) -> str:
        recalled = self.memory.recall()
        self._display_value = recalled
        self._input_buffer = normalize_for_display(recalled)
        self._new_input = True
        return self.display_text

    def memory_clear(self) -> None:
        self.memory.clear()

    def memory_add(self) -> None:
        self._commit_input()
        self.memory.add(self._display_value)

    def memory_subtract(self) -> None:
        self._commit_input()
        self.memory.subtract(self._display_value)

    @property
    def display_text(self) -> str:
        if not self._new_input:
            return self._input_buffer
        return normalize_for_display(self._display_value)

    @property
    def expression_text(self) -> str:
        return " ".join(self._expression_parts)

    def _sync_display(self) -> None:
        try:
            self._display_value = DECIMAL_CONTEXT.create_decimal(self._input_buffer)
        except InvalidOperation as exc:
            raise InvalidInputError("Número inválido.") from exc

    def _commit_input(self) -> None:
        # A computed value has more precision than the formatted input buffer.
        if not self._new_input:
            self._sync_display()

    def _apply(self, left: Decimal, right: Decimal, op: Operator) -> Decimal:
        if op == Operator.ADD:
            return DECIMAL_CONTEXT.add(left, right)
        if op == Operator.SUB:
            return DECIMAL_CONTEXT.subtract(left, right)
        if op == Operator.MUL:
            return DECIMAL_CONTEXT.multiply(left, right)
        if right == 0:
            raise DivisionByZeroError("No se puede dividir entre cero.")
        return DECIMAL_CONTEXT.divide(left, right)
