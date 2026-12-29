from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent

from core.calculator_engine import CalculatorMode


class MainWindowEventController:
    def __init__(self, window) -> None:
        self.window = window

    def handle_navigation_selected(self, option_key: str, option_text: str | None = None) -> None:
        self.window._set_navigation_selected(option_key)
        self.window._current_nav_option = option_key
        self.window.page_title_label.setText(option_text or self.window.page_title_for(option_key))
        self.switch_page(option_key)
        self.window._refresh_all_views()
        if self.window._drawer_open:
            self.window._toggle_drawer()

    def switch_page(self, option_key: str) -> None:
        page_map = {
            "standard": 0,
            "scientific": 1,
            "graph": 2,
            "programmer": 3,
            "date_calc": 4,
            "length": 5,
            "weight_mass": 6,
            "temperature": 7,
            "volume": 8,
            "area": 9,
            "speed": 10,
            "energy": 11,
            "time": 12,
            "data": 13,
            "power": 14,
            "pressure": 15,
            "angle": 16,
            "settings": 17,
            "currency": 18,
        }
        idx = page_map.get(option_key, 17)
        self.window.pages.setCurrentIndex(idx)
        self.window._animate_current_page_transition()
        modes = {
            "standard": CalculatorMode.STANDARD,
            "scientific": CalculatorMode.SCIENTIFIC,
            "programmer": CalculatorMode.PROGRAMMER,
        }
        if option_key in modes:
            self.window.engine.set_mode(modes[option_key])
        self.window.mode_state_label.clear()

    def handle_key_press(self, event: QKeyEvent) -> bool:
        key_text = event.text()
        current = self.window._current_nav_option
        if current not in {"standard", "scientific", "programmer", "graph"}:
            return False
        if current == "standard":
            mapping = {
                "/": "÷",
                "*": "×",
                "-": "-",
                "+": "+",
                ".": ",",
                ",": ",",
                "%": "%",
                "=": "=",
            }
            if key_text.isdigit():
                self.window._on_standard_key(key_text)
                return True
            if key_text in mapping:
                self.window._on_standard_key(mapping[key_text])
                return True
        elif current == "scientific":
            editing = {Qt.Key.Key_Left: "←", Qt.Key.Key_Right: "→", Qt.Key.Key_Delete: "DEL"}
            if event.key() in editing:
                self.window._on_scientific_key(editing[event.key()])
                return True
            mapping = {
                "/": "÷",
                "*": "×",
                "-": "-",
                "+": "+",
                ".": ",",
                ",": ",",
                "=": "=",
                "(": "(",
                ")": ")",
                "^": "xʸ",
                "%": "mod",
            }
            if key_text.isdigit():
                self.window._on_scientific_key(key_text)
                return True
            if key_text in mapping:
                self.window._on_scientific_key(mapping[key_text])
                return True
        elif current == "programmer":
            if key_text and key_text.upper() in "0123456789ABCDEF":
                self.window._on_programmer_key("C#" if key_text.upper() == "C" else key_text.upper())
                return True
            mapping = {
                "/": "÷",
                "*": "×",
                "-": "-",
                "+": "+",
                "=": "=",
                "%": "%",
            }
            if key_text in mapping:
                self.window._on_programmer_key(mapping[key_text])
                return True
        elif current == "graph":
            graph_mapping = {
                "/": "÷",
                "*": "×",
                "-": "-",
                "+": "+",
                ".": ",",
                ",": ",",
                "=": "=",
                "(": "(",
                ")": ")",
                "^": "xʸ",
            }
            if key_text.isdigit():
                self.window._on_graph_key(key_text)
                return True
            if key_text.lower() in {"x", "y"}:
                self.window._on_graph_key(key_text.lower())
                return True
            if key_text in graph_mapping:
                self.window._on_graph_key(graph_mapping[key_text])
                return True
        special = {
            Qt.Key.Key_Backspace: "⌫",
            Qt.Key.Key_Enter: "=",
            Qt.Key.Key_Return: "=",
            Qt.Key.Key_Escape: "C",
        }
        mapped = special.get(event.key())
        if mapped is None:
            return False
        if current == "scientific":
            self.window._on_scientific_key(mapped)
        elif current == "programmer":
            self.window._on_programmer_key(mapped)
        elif current == "graph":
            self.window._on_graph_key("↵" if mapped == "=" else mapped)
        else:
            self.window._on_standard_key(mapped)
        return True
