from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSizePolicy, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QToolButton, QVBoxLayout, QWidget


def build_graph_page(window) -> None:
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setSpacing(10)

    expression_row = QHBoxLayout()
    fx_label = QLabel("ƒ")
    fx_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    fx_label.setMinimumWidth(56)
    fx_label.setStyleSheet("font-size: 26px; border-radius: 10px; padding: 6px;")
    expression_row.addWidget(fx_label)
    window.graph_expression_input = QLineEdit()
    window.graph_expression_input.setPlaceholderText(window.t("graph.placeholder"))
    window.graph_expression_input.setStyleSheet("font-size: 26px; min-height: 28px;")
    window.graph_expression_input.returnPressed.connect(window._plot_graph_expression)
    expression_row.addWidget(window.graph_expression_input, 1)
    layout.addLayout(expression_row)

    window.graph_legend_label = QLabel("")
    window.graph_legend_label.setStyleSheet("font-size: 14px;")
    window.graph_legend_label.setWordWrap(True)
    window.graph_legend_label.setVisible(False)
    layout.addWidget(window.graph_legend_label)

    body = QHBoxLayout()
    window.graph_body = body
    window.graph_canvas = window._graph_canvas_factory()
    body.addWidget(window.graph_canvas, 1)

    zoom_col = QVBoxLayout()
    window.graph_zoom = zoom_col
    plus = QPushButton("")
    minus = QPushButton("")
    reset = QPushButton("")
    plus.setProperty("role", "secondary")
    minus.setProperty("role", "secondary")
    reset.setProperty("role", "secondary")
    plus.setText("+")
    minus.setText("−")
    reset.setText("1:1")
    for btn in (plus, minus, reset):
        btn.setFixedSize(46, 36)
        btn.setStyleSheet("font-size: 17px;")
        zoom_col.addWidget(btn)
    plus.clicked.connect(window._on_graph_zoom_in)
    minus.clicked.connect(window._on_graph_zoom_out)
    reset.clicked.connect(window._on_graph_reset_zoom)
    zoom_col.addStretch(1)
    body.addLayout(zoom_col)
    controls = QVBoxLayout()

    selectors = QHBoxLayout()
    selectors.setSpacing(8)
    window.graph_trig_button = QToolButton()
    window.graph_trig_button.setText(window.t("graph.trigonometry"))
    window.graph_trig_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    window.graph_trig_button.setStyleSheet("font-size: 15px;")
    selectors.addWidget(window.graph_trig_button)

    window.graph_ineq_button = QToolButton()
    window.graph_ineq_button.setText(window.t("graph.inequalities"))
    window.graph_ineq_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    window.graph_ineq_button.setMenu(build_graph_insert_menu(window, [
        ("<", "<"), ("≤", "<="), ("=", "="), ("≥", ">="), (">", ">"),
    ]))
    window.graph_ineq_button.setStyleSheet("font-size: 15px;")
    selectors.addWidget(window.graph_ineq_button)

    window.graph_func_button = QToolButton()
    window.graph_func_button.setText(window.t("graph.function"))
    window.graph_func_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    window.graph_func_button.setStyleSheet("font-size: 15px;")
    selectors.addWidget(window.graph_func_button)
    selectors.addStretch(1)
    controls.addLayout(selectors)

    keypad = QGridLayout()
    keypad.setSpacing(6)
    keys = [
        ("2ⁿᵈ", 0, 0), ("π", 0, 1), ("e", 0, 2), ("C", 0, 3), ("⌫", 0, 4),
        ("x²", 1, 0), ("1/x", 1, 1), ("|x|", 1, 2), ("x", 1, 3), ("y", 1, 4),
        ("²√x", 2, 0), ("(", 2, 1), (")", 2, 2), ("=", 2, 3), ("÷", 2, 4),
        ("xʸ", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("×", 3, 4),
        ("10ˣ", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4),
        ("log", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4),
        ("ln", 6, 0), ("(-)", 6, 1), ("0", 6, 2), (",", 6, 3), ("↵", 6, 4),
    ]
    for text, row, col in keys:
        button = QPushButton(text)
        if text == "↵":
            button.setProperty("role", "primary")
        elif text in {
            "2ⁿᵈ", "π", "e", "C", "⌫", "x²", "1/x", "|x|", "x", "y",
            "²√x", "(", ")", "=", "÷", "xʸ", "10ˣ", "log", "ln", "(-)",
            "×", "-", "+",
        }:
            button.setProperty("role", "secondary")
        button.setMinimumHeight(34)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        button.setStyleSheet("font-size: 15px;")
        button.clicked.connect(lambda _checked=False, key=text: window._on_graph_key(key))
        keypad.addWidget(button, row, col)
        if text == "2ⁿᵈ":
            window.graph_second_button = button
            window.graph_second_button.setCheckable(True)
    controls.addLayout(keypad, 1)
    body.addLayout(controls, 1)
    layout.addLayout(body, 1)
    window._apply_graph_second_mode()
    window.pages.addWidget(page)


def build_graph_insert_menu(window, entries: list[tuple[str, str]]) -> QFrame:
    from PySide6.QtWidgets import QMenu

    menu = QMenu(window)
    menu.setStyleSheet("QMenu { font-size: 14px; }")
    for label, token in entries:
        action = menu.addAction(label)
        action.triggered.connect(lambda _checked=False, text=token: window._insert_graph_token(text))
    return menu


def graph_trig_entries(window) -> list[tuple[str, str]]:
    if window._graph_second_mode:
        return [
            ("asin", "asin("),
            ("acos", "acos("),
            ("atan", "atan("),
            ("asinh", "asinh("),
            ("acosh", "acosh("),
            ("atanh", "atanh("),
            ("sec", "sec("),
            ("csc", "csc("),
        ]
    return [
        ("sin", "sin("),
        ("cos", "cos("),
        ("tan", "tan("),
        ("sinh", "sinh("),
        ("cosh", "cosh("),
        ("tanh", "tanh("),
        ("sec", "sec("),
        ("csc", "csc("),
    ]


def graph_function_entries(window) -> list[tuple[str, str]]:
    if window._graph_second_mode:
        return [
            ("⌊x⌋", "floor("),
            ("⌈x⌉", "ceil("),
            ("ln", "ln("),
            ("log", "log("),
        ]
    return [
        ("|x|", "abs("),
        ("x²", "^2"),
        ("√x", "sqrt("),
        ("10ˣ", "10^"),
    ]


def apply_graph_second_mode(window) -> None:
    if hasattr(window, "graph_second_button"):
        window.graph_second_button.setChecked(window._graph_second_mode)
        window.graph_second_button.setText("1ʳᵒ" if window._graph_second_mode else "2ⁿᵈ")
    if hasattr(window, "graph_trig_button"):
        old_menu = window.graph_trig_button.menu()
        if old_menu is not None:
            old_menu.deleteLater()
        window.graph_trig_button.setMenu(build_graph_insert_menu(window, window._graph_trig_entries()))
        window.graph_trig_button.setText(window.t("graph.trigonometry"))
    if hasattr(window, "graph_func_button"):
        old_menu = window.graph_func_button.menu()
        if old_menu is not None:
            old_menu.deleteLater()
        window.graph_func_button.setMenu(build_graph_insert_menu(window, window._graph_function_entries()))
        window.graph_func_button.setText(window.t("graph.function"))
    if hasattr(window, "graph_ineq_button"):
        window.graph_ineq_button.setText(window.t("graph.inequalities"))
