from __future__ import annotations

from decimal import Decimal

from core.precision import DECIMAL_CONTEXT


class MemoryRegister:
    def __init__(self) -> None:
        self._value = Decimal("0")
        self._has_value = False

    @property
    def has_value(self) -> bool:
        return self._has_value

    def clear(self) -> None:
        self._value = Decimal("0")
        self._has_value = False

    def store(self, value: Decimal) -> None:
        self._value = DECIMAL_CONTEXT.create_decimal(value)
        self._has_value = True

    def recall(self) -> Decimal:
        return self._value

    def add(self, value: Decimal) -> None:
        self._value = DECIMAL_CONTEXT.add(self._value, value)
        self._has_value = True

    def subtract(self, value: Decimal) -> None:
        self._value = DECIMAL_CONTEXT.subtract(self._value, value)
        self._has_value = True
