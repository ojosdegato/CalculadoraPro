from __future__ import annotations

from dataclasses import dataclass

from core.exceptions import InvalidInputError


@dataclass
class WordConfig:
    bits: int = 64

    @property
    def mask(self) -> int:
        return (1 << self.bits) - 1


class ProgrammerEngine:
    def __init__(self) -> None:
        self._word = WordConfig()
        self._carry = 0

    @property
    def carry_flag(self) -> int:
        return self._carry

    @property
    def word_size(self) -> int:
        return self._word.bits

    def set_word_size(self, bits: int) -> None:
        if bits not in {8, 16, 32, 64}:
            raise InvalidInputError("Ancho de palabra no válido.")
        self._word = WordConfig(bits=bits)
        self._carry = 0

    def convert_base(self, value: str, base_from: int, base_to: int) -> str:
        if base_from not in {2, 8, 10, 16} or base_to not in {2, 8, 10, 16}:
            raise InvalidInputError("Base no válida.")
        try:
            number = int(value.strip(), base_from)
        except ValueError as exc:
            raise InvalidInputError("Valor no válido para la base seleccionada.") from exc
        masked = number & self._word.mask
        if base_to == 2:
            return format(masked, "b")
        if base_to == 8:
            return format(masked, "o")
        if base_to == 16:
            return format(masked, "X")
        return str(masked)

    def rotate_left_with_carry(self, value: int, count: int = 1) -> int:
        mask = self._word.mask
        bits = self._word.bits
        result = value & mask
        for _ in range(max(0, count)):
            outgoing = (result >> (bits - 1)) & 1
            result = ((result << 1) & mask) | self._carry
            self._carry = outgoing
        return result

    def rotate_right_with_carry(self, value: int, count: int = 1) -> int:
        mask = self._word.mask
        bits = self._word.bits
        result = value & mask
        for _ in range(max(0, count)):
            outgoing = result & 1
            result = (result >> 1) | ((self._carry & 1) << (bits - 1))
            result &= mask
            self._carry = outgoing
        return result
