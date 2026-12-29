from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class HistoryEntry:
    expression: str
    result: Decimal
    created_at: datetime


class HistoryStore:
    def __init__(self) -> None:
        self._entries: list[HistoryEntry] = []

    def add(self, expression: str, result: Decimal) -> None:
        self._entries.append(HistoryEntry(expression=expression, result=result, created_at=datetime.now()))

    def list_entries(self) -> list[HistoryEntry]:
        return list(self._entries)

    def clear(self) -> None:
        self._entries.clear()
