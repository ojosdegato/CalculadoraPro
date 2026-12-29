from __future__ import annotations

import calendar
import json
from html import escape
import math
from datetime import date
from decimal import Decimal
from enum import Enum

from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtCore import QLocale, QUrl, QEasingCurve, QDate, QPropertyAnimation, QSettings, QSize, QTimer, Qt
from PySide6.QtGui import QColor, QIcon, QKeyEvent, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QButtonGroup,
    QComboBox,
    QDateEdit,
    QFrame,
    QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QStyle,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.config import APP_ICON, APP_NAME
from core.calculator_engine import CalculatorEngine, CalculatorMode
from core.currency_rates import CurrencyRateProvider
from core.exceptions import CalculatorError, InvalidInputError
from core.expression_parser import AngleMode, SafeExpressionParser
from core.unit_converters import (
    convert_angle,
    convert_area,
    convert_data,
    convert_energy,
    convert_length,
    convert_mass,
    convert_power,
    convert_pressure,
    convert_speed,
    convert_temperature,
    convert_time,
    convert_volume,
)
from ui.combo_box import SelectionBox
from ui.event_controller import MainWindowEventController
from ui.i18n import I18N
from ui.pages.converter_pages import (
    build_converter_pages,
    build_currency_page,
    refresh_converter_unit_labels,
)
from ui.pages.graph_page import apply_graph_second_mode, build_graph_insert_menu, build_graph_page, graph_function_entries, graph_trig_entries
from ui.pages.settings_page import build_settings_page
from ui.theme_styles import build_theme_stylesheet

GRAPH_SERIES_COLORS = ["#3182E8", "#D97706", "#0D9488", "#A855F7"]


class GraphCanvas(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._zoom = 1.0
        self._expression = ""
        self._parser = SafeExpressionParser()
        self.setMinimumSize(230, 240)

    def set_expression(self, expression: str) -> None:
        self._expression = expression.strip()
        self.update()

    def zoom_in(self) -> None:
        self._zoom = min(5.0, self._zoom * 1.2)
        self.update()

    def zoom_out(self) -> None:
        self._zoom = max(0.25, self._zoom / 1.2)
        self.update()

    def reset_zoom(self) -> None:
        self._zoom = 1.0
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        bg = self.palette().window().color()
        painter.fillRect(self.rect(), bg)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        width = self.width()
        height = self.height()
        center_x = width // 2
        center_y = height // 2
        step = int(36 * self._zoom)
        if step < 8:
            step = 8

        grid_color = self.palette().text().color()
        grid_color.setAlpha(38)
        minor_pen = QPen(grid_color, 1)
        major_pen = QPen(self.palette().mid().color(), 1)
        axis_pen = QPen(self.palette().text().color(), 2)

        for x in range(center_x % step, width, step):
            painter.setPen(major_pen if x == center_x else minor_pen)
            painter.drawLine(x, 0, x, height)
        for y in range(center_y % step, height, step):
            painter.setPen(major_pen if y == center_y else minor_pen)
            painter.drawLine(0, y, width, y)

        painter.setPen(axis_pen)
        painter.drawLine(0, center_y, width, center_y)
        painter.drawLine(center_x, 0, center_x, height)
        painter.drawText(width - 18, center_y + 20, "x")
        painter.drawText(center_x + 10, 20, "y")

        self._draw_axis_numbers(painter, center_x, center_y, step, width, height)
        self._draw_function(painter, center_x, center_y, step, width, height)

    def _draw_axis_numbers(self, painter: QPainter, center_x: int, center_y: int, step: int, width: int, height: int) -> None:
        text_pen = QPen(self.palette().text().color(), 1)
        painter.setPen(text_pen)
        for n in range(-10, 11, 5):
            if n == 0:
                continue
            x = center_x + int(n * step)
            y = center_y - int(n * step)
            if 0 <= x <= width:
                painter.drawText(x - 8, center_y + 18, str(n))
            if 0 <= y <= height:
                painter.drawText(center_x - 20, y + 6, str(n))
        painter.drawText(center_x - 8, center_y + 18, "0")

    def _draw_function(self, painter: QPainter, center_x: int, center_y: int, step: int, width: int, _height: int) -> None:
        expressions = self._split_expressions(self._expression)
        if not expressions:
            return
        for index, raw_expression in enumerate(expressions):
            expression = self._normalize_expression(raw_expression)
            if not expression:
                continue
            relation = self._split_relation(expression)
            color = QColor(GRAPH_SERIES_COLORS[index % len(GRAPH_SERIES_COLORS)])
            if relation is not None:
                self._draw_relation(painter, center_x, center_y, step, width, relation, color)
                continue
            self._draw_curve(painter, center_x, center_y, step, width, expression, color)

    def _draw_curve(
        self,
        painter: QPainter,
        center_x: int,
        center_y: int,
        step: int,
        width: int,
        expression: str,
        color: QColor,
    ) -> None:
        function_pen = QPen(color, 2)
        painter.setPen(function_pen)
        previous_point: tuple[int, int] | None = None
        for pixel_x in range(0, width + 1, 2):
            math_x = (pixel_x - center_x) / step
            y_value = self._evaluate_y(expression, math_x)
            if y_value is None or not math.isfinite(y_value):
                previous_point = None
                continue
            pixel_y = center_y - int(y_value * step)
            if previous_point is not None and abs(pixel_y - previous_point[1]) < 2000:
                painter.drawLine(previous_point[0], previous_point[1], pixel_x, pixel_y)
            previous_point = (pixel_x, pixel_y)

    def _split_expressions(self, expression: str) -> list[str]:
        if not expression:
            return []
        return [part for part in expression.split(";") if part.strip()]

    def _split_relation(self, expression: str) -> tuple[str, str, str] | tuple[str, str, str, str, str] | None:
        chained = self._split_chained_relation(expression)
        if chained is not None:
            return chained
        for op in ("<=", ">=", "<", ">", "="):
            if op in expression:
                left, right = expression.split(op, 1)
                return left.strip(), op, right.strip()
        return None

    def _split_chained_relation(self, expression: str) -> tuple[str, str, str, str, str] | None:
        for var in ("y", "x"):
            for op1 in ("<=", ">=", "<", ">"):
                token1 = f"{op1}{var}"
                if token1 not in expression:
                    continue
                left, tail = expression.split(token1, 1)
                for op2 in ("<=", ">=", "<", ">"):
                    token2 = op2
                    if token2 not in tail:
                        continue
                    middle, right = tail.split(token2, 1)
                    if middle != "":
                        continue
                    if left.strip() and right.strip():
                        return left.strip(), op1, var, op2, right.strip()
        return None

    def _draw_relation(
        self,
        painter: QPainter,
        center_x: int,
        center_y: int,
        step: int,
        width: int,
        relation: tuple[str, str, str] | tuple[str, str, str, str, str],
        color: QColor,
    ) -> None:
        if len(relation) == 5:
            left_expr, op1, var, op2, right_expr = relation
            if op1[0] != op2[0]:
                return
            if op1.startswith(">"):
                left_expr, right_expr = right_expr, left_expr
                op1, op2 = self._reverse_op(op2), self._reverse_op(op1)
            if var == "y":
                self._shade_y_band(painter, center_x, center_y, step, width, left_expr, op1, right_expr, op2, color)
                return
            self._shade_x_band(painter, center_x, step, left_expr, op1, right_expr, op2, color)
            return

        left, op, right = relation
        if left == "y" or right == "y":
            expression = right if left == "y" else left
            final_op = op if left == "y" else self._reverse_op(op)
            self._shade_y_inequality(painter, center_x, center_y, step, width, expression, final_op, color)
            return
        if left == "x" or right == "x":
            expression = right if left == "x" else left
            final_op = op if left == "x" else self._reverse_op(op)
            self._shade_x_inequality(painter, center_x, step, expression, final_op, color)
            return

    def _shade_y_inequality(
        self,
        painter: QPainter,
        center_x: int,
        center_y: int,
        step: int,
        width: int,
        expression: str,
        op: str,
        color: QColor,
    ) -> None:
        strict = op in {"<", ">"}
        shade_upper = op in {">", ">="}
        border_pen = QPen(color, 2)
        if strict:
            border_pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(border_pen)
        shade_color = QColor(color.red(), color.green(), color.blue(), 46)

        previous_point: tuple[int, int] | None = None
        for pixel_x in range(0, width + 1, 2):
            math_x = (pixel_x - center_x) / step
            y_value = self._evaluate_y(expression, math_x)
            if y_value is None or not math.isfinite(y_value):
                previous_point = None
                continue
            pixel_y = center_y - int(y_value * step)
            if op != "=":
                if shade_upper:
                    top = 0
                    height = max(0, min(self.height(), pixel_y))
                    painter.fillRect(pixel_x, top, 2, height, shade_color)
                else:
                    top = max(0, min(self.height(), pixel_y))
                    painter.fillRect(pixel_x, top, 2, max(0, self.height() - top), shade_color)

            if previous_point is not None and abs(pixel_y - previous_point[1]) < 2000:
                painter.drawLine(previous_point[0], previous_point[1], pixel_x, pixel_y)
            previous_point = (pixel_x, pixel_y)

    def _shade_x_inequality(self, painter: QPainter, center_x: int, step: int, expression: str, op: str, color: QColor) -> None:
        constant = self._evaluate_constant(expression)
        if constant is None or not math.isfinite(constant):
            return
        strict = op in {"<", ">"}
        shade_left = op in {"<", "<="}
        border_pen = QPen(color, 2)
        if strict:
            border_pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(border_pen)
        x_pos = center_x + int(constant * step)
        shade_color = QColor(color.red(), color.green(), color.blue(), 46)
        if op != "=":
            if shade_left:
                painter.fillRect(0, 0, max(0, x_pos), self.height(), shade_color)
            else:
                painter.fillRect(max(0, x_pos), 0, max(0, self.width() - x_pos), self.height(), shade_color)
        painter.drawLine(x_pos, 0, x_pos, self.height())

    def _shade_y_band(
        self,
        painter: QPainter,
        center_x: int,
        center_y: int,
        step: int,
        width: int,
        left_expr: str,
        left_op: str,
        right_expr: str,
        right_op: str,
        color: QColor,
    ) -> None:
        lower_rule = self._rule_from_side(left_expr, left_op, is_left_side=True)
        upper_rule = self._rule_from_side(right_expr, right_op, is_left_side=False)
        if lower_rule is None or upper_rule is None:
            return
        lower_expr, lower_strict = lower_rule
        upper_expr, upper_strict = upper_rule

        lower_pen = QPen(color, 2)
        upper_pen = QPen(color, 2)
        if lower_strict:
            lower_pen.setStyle(Qt.PenStyle.DashLine)
        if upper_strict:
            upper_pen.setStyle(Qt.PenStyle.DashLine)

        shade_color = QColor(color.red(), color.green(), color.blue(), 46)
        prev_lower: tuple[int, int] | None = None
        prev_upper: tuple[int, int] | None = None
        for pixel_x in range(0, width + 1, 2):
            math_x = (pixel_x - center_x) / step
            lower_y = self._evaluate_y(lower_expr, math_x)
            upper_y = self._evaluate_y(upper_expr, math_x)
            if lower_y is None or upper_y is None or lower_y > upper_y:
                prev_lower = None
                prev_upper = None
                continue
            low, high = lower_y, upper_y
            y_low = center_y - int(low * step)
            y_high = center_y - int(high * step)
            top = max(0, min(self.height(), y_high))
            bottom = max(0, min(self.height(), y_low))
            if bottom > top:
                painter.fillRect(pixel_x, top, 2, bottom - top, shade_color)

            if prev_lower is not None and abs(y_low - prev_lower[1]) < 2000:
                painter.setPen(lower_pen)
                painter.drawLine(prev_lower[0], prev_lower[1], pixel_x, y_low)
            if prev_upper is not None and abs(y_high - prev_upper[1]) < 2000:
                painter.setPen(upper_pen)
                painter.drawLine(prev_upper[0], prev_upper[1], pixel_x, y_high)
            prev_lower = (pixel_x, y_low)
            prev_upper = (pixel_x, y_high)

    def _shade_x_band(
        self,
        painter: QPainter,
        center_x: int,
        step: int,
        left_expr: str,
        left_op: str,
        right_expr: str,
        right_op: str,
        color: QColor,
    ) -> None:
        lower_rule = self._rule_from_side(left_expr, left_op, is_left_side=True)
        upper_rule = self._rule_from_side(right_expr, right_op, is_left_side=False)
        if lower_rule is None or upper_rule is None:
            return
        left_value = self._evaluate_constant(lower_rule[0])
        right_value = self._evaluate_constant(upper_rule[0])
        if left_value is None or right_value is None:
            return
        if left_value > right_value:
            return
        low_value, high_value = left_value, right_value
        low_x = center_x + int(low_value * step)
        high_x = center_x + int(high_value * step)
        shade_color = QColor(color.red(), color.green(), color.blue(), 46)
        start = max(0, low_x)
        painter.fillRect(start, 0, max(0, min(self.width(), high_x) - start), self.height(), shade_color)

        left_pen = QPen(color, 2)
        right_pen = QPen(color, 2)
        if lower_rule[1]:
            left_pen.setStyle(Qt.PenStyle.DashLine)
        if upper_rule[1]:
            right_pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(left_pen)
        painter.drawLine(low_x, 0, low_x, self.height())
        painter.setPen(right_pen)
        painter.drawLine(high_x, 0, high_x, self.height())

    def _rule_from_side(self, expression: str, op: str, *, is_left_side: bool) -> tuple[str, bool] | None:
        if is_left_side:
            if op in {"<", "<="}:
                return expression, op == "<"
            if op in {">", ">="}:
                return expression, op == ">"
            return None
        if op in {"<", "<="}:
            return expression, op == "<"
        if op in {">", ">="}:
            return expression, op == ">"
        return None

    def _reverse_op(self, op: str) -> str:
        return {
            "<": ">",
            "<=": ">=",
            ">": "<",
            ">=": "<=",
            "=": "=",
        }[op]

    def _normalize_expression(self, expression: str) -> str:
        if not expression:
            return ""
        text = expression.replace(" ", "")
        if text.lower().startswith("y="):
            return text[2:]
        return text

    def _evaluate_y(self, expression: str, x_value: float) -> float | None:
        try:
            decimal_x = Decimal(str(x_value))
            result = self._parser.evaluate(
                expression,
                angle_mode=AngleMode.RAD,
                variables={"x": decimal_x},
            )
            value = float(result)
            if not math.isfinite(value):
                return None
            # Keep off-screen coordinates within the Qt rasterizer's range.
            return max(-1e6, min(1e6, value))
        except (CalculatorError, ArithmeticError, ValueError):
            return None

    def _evaluate_constant(self, expression: str) -> float | None:
        try:
            result = self._parser.evaluate(expression, angle_mode=AngleMode.RAD)
            value = float(result)
            if not math.isfinite(value):
                return None
            # Keep off-screen coordinates within the Qt rasterizer's range.
            return max(-1e6, min(1e6, value))
        except (CalculatorError, ArithmeticError, ValueError):
            return None


class ProgrammerBase(str, Enum):
    HEX = "HEX"
    DEC = "DEC"
    OCT = "OCT"
    BIN = "BIN"


class PageStack(QStackedWidget):
    """Keep the minimum size of each tool local to its viewport."""

    def addWidget(self, page: QWidget) -> int:
        viewport = QScrollArea()
        viewport.setWidgetResizable(True)
        viewport.setWidget(page)
        return super().addWidget(viewport)


class MainWindow(QMainWindow):
    def __init__(self, engine: CalculatorEngine) -> None:
        super().__init__()
        self.setWindowIcon(QIcon(str(APP_ICON)))
        self.engine = engine
        self._settings = QSettings(APP_NAME, APP_NAME)
        self._i18n = I18N(str(self._settings.value("ui/language", "es")))
        self._nav_buttons: dict[str, QPushButton] = {}
        self._nav_labels: dict[str, str] = {}
        self._nav_section_labels: list[tuple[QLabel, str]] = []
        self._current_nav_option = "standard"
        self._drawer_open = False
        self._drawer_open_width = 300
        self._theme_mode = "light"
        self._drawer_opacity_preset = "glass"
        self._converter_widgets: dict[str, dict[str, QWidget]] = {}
        self._currency_rates = CurrencyRateProvider()
        self._currency_auto_sync_timer = QTimer(self)
        self._graph_second_mode = False
        self._event_controller = MainWindowEventController(self)

        self._programmer_base = ProgrammerBase.DEC
        self._programmer_input = "0"
        self._programmer_accumulator: int | None = None
        self._programmer_pending_op: str | None = None
        self._programmer_bit_mode = self.t("programmer.bitwise")
        self._programmer_shift_mode_key = "programmer.shift.arithmetic"
        self._programmer_shift_mode = self.t(self._programmer_shift_mode_key)

        self.setWindowTitle(self.t("app.title"))
        self.setWindowFlag(Qt.WindowType.WindowMinimizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, True)
        self.setMinimumSize(380, 420)
        self._set_initial_window_size()

        root = QWidget(self)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.drawer = self._build_navigation_drawer()
        self.drawer.setMaximumWidth(0)
        self.drawer.setMinimumWidth(0)
        self._apply_drawer_shadow()
        self.scrim = QPushButton(root)
        self.scrim.setStyleSheet("background: rgba(15, 23, 42, 100); border: none; border-radius: 0;")
        self.scrim.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.scrim.clicked.connect(self._toggle_drawer)
        self.scrim.hide()
        self.drawer.setParent(root)
        self.drawer.hide()

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(16, 12, 16, 12)
        content_layout.setSpacing(10)

        self._build_header(content_layout)

        self.pages = PageStack()
        content_layout.addWidget(self.pages, 1)

        self.memory_buttons = []
        self._build_standard_page()
        self._build_scientific_page()
        self._build_graph_page()
        self._build_programmer_page()
        self._build_date_page()
        build_converter_pages(self)
        self._build_settings_page()
        self._build_currency_page()
        for label in (self.std_display_label, self.sci_display_label, self.prog_display,
                      self.std_expression_label, self.sci_expression_label, *self.prog_base_value_labels.values()):
            label.setReadOnly(True)
            label.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            label.setStyleSheet(label.styleSheet() + "background: transparent; padding: 0; border: 0;")
            label.setMinimumWidth(40)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.mode_state_label.setWordWrap(True)
        self.mode_state_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.date_result_label.setWordWrap(True)

        root_layout.addWidget(content, 1)
        self.setCentralWidget(root)

        self._load_scientific_preferences()
        self._load_language_preferences()
        self._load_theme_preferences()
        QApplication.styleHints().colorSchemeChanged.connect(self._sync_system_theme)
        self._configure_drawer_animation()
        self._setup_currency_auto_sync()
        self._set_navigation_selected("standard")
        self._event_controller.switch_page("standard")
        self._refresh_all_views()

    def _set_initial_window_size(self) -> None:
        screen = QApplication.primaryScreen()
        if screen is None:
            self.resize(1240, 820)
            return
        available = screen.availableGeometry()
        target_width = min(920, available.width() - 48)
        target_height = min(800, available.height() - 64)
        self.resize(target_width, target_height)

    def _build_header(self, parent_layout: QVBoxLayout) -> None:
        header = QHBoxLayout()
        self.menu_button = QPushButton("")
        self.menu_button.setFixedWidth(52)
        self.menu_button.setProperty("role", "ghost")
        self.menu_button.setText("☰")
        self.menu_button.setStyleSheet("font-size: 20px;")
        self.menu_button.clicked.connect(self._toggle_drawer)
        header.addWidget(self.menu_button)

        self.page_title_label = QLabel(self.page_title_for("standard"))
        self.page_title_label.setWordWrap(True)
        self.page_title_label.setStyleSheet("font-size: 29px; font-weight: 700;")
        header.addWidget(self.page_title_label)
        header.addStretch(1)

        self.mode_state_label = QLabel("")
        self.mode_state_label.setStyleSheet("font-size: 14px;")
        header.addWidget(self.mode_state_label)
        self.logo_label = QLabel()
        self.logo_label.setPixmap(self.windowIcon().pixmap(QSize(36, 36), self.devicePixelRatioF()))
        self.logo_label.setAccessibleName(APP_NAME)
        header.addWidget(self.logo_label)
        parent_layout.addLayout(header)

    def t(self, key: str, **kwargs: object) -> str:
        return self._i18n.t(key, **kwargs)

    def page_title_for(self, option_key: str) -> str:
        return self.t(f"page.{option_key}")

    def _graph_canvas_factory(self) -> GraphCanvas:
        return GraphCanvas()

    def _add_memory_row(self, layout, handler) -> None:
        row = QHBoxLayout()
        for key in ("MC", "MR", "M+", "M-", "MS"):
            button = QPushButton(key)
            button.setProperty("role", "muted")
            button.clicked.connect(lambda checked=False, token=key: handler(token))
            if key in {"MC", "MR"}:
                self.memory_buttons.append(button)
            row.addWidget(button)
        layout.addLayout(row)

    def _refresh_memory_buttons(self) -> None:
        memory = self.engine.standard.memory
        for button in self.memory_buttons:
            button.setEnabled(memory.has_value)
            button.setToolTip(str(memory.recall()) if memory.has_value else "")

    def _build_standard_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        self.std_expression_label = QLineEdit("")
        self.std_expression_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.std_expression_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(self.std_expression_label)

        self.std_display_label = QLineEdit("0")
        self.std_display_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.std_display_label.setStyleSheet("font-size: 50px; font-weight: 700;")
        layout.addWidget(self.std_display_label)

        self._add_memory_row(layout, self._on_standard_key)

        grid = QGridLayout()
        keys = [
            ("%", 0, 0), ("CE", 0, 1), ("C", 0, 2), ("⌫", 0, 3),
            ("1/x", 1, 0), ("x²", 1, 1), ("√x", 1, 2), ("÷", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("×", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("-", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("+", 4, 3),
            ("+/-", 5, 0), ("0", 5, 1), (",", 5, 2), ("=", 5, 3),
        ]
        for text, row, col in keys:
            button = QPushButton(text)
            if text == "=":
                button.setProperty("role", "primary")
            elif text in {"%", "CE", "C", "⌫", "1/x", "x²", "√x", "÷", "×", "-", "+", "+/-"}:
                button.setProperty("role", "secondary")
            button.setMinimumHeight(36)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setStyleSheet("font-size: 20px;")
            button.clicked.connect(lambda _checked=False, key=text: self._on_standard_key(key))
            grid.addWidget(button, row, col)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        layout.addLayout(grid, 1)
        self.pages.addWidget(page)

    def _build_scientific_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        self.sci_expression_label = QLineEdit("")
        self.sci_expression_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.sci_expression_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(self.sci_expression_label)

        self.sci_display_label = QLineEdit("0")
        self.sci_display_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.sci_display_label.setStyleSheet("font-size: 50px; font-weight: 700;")
        layout.addWidget(self.sci_display_label)

        top = QHBoxLayout()
        self.sci_angle_button = QPushButton("DEG")
        self.sci_angle_button.setProperty("role", "secondary")
        self.sci_angle_button.setStyleSheet("font-size: 17px;")
        self.sci_angle_button.clicked.connect(lambda: self._on_scientific_key("DEG/RAD"))
        top.addWidget(self.sci_angle_button)
        self.sci_fe_button = QPushButton("F-E")
        self.sci_fe_button.setProperty("role", "secondary")
        self.sci_fe_button.setStyleSheet("font-size: 17px;")
        self.sci_fe_button.clicked.connect(self._toggle_scientific_precision)
        top.addWidget(self.sci_fe_button)
        top.addStretch(1)
        layout.addLayout(top)

        self._add_memory_row(layout, self._on_scientific_key)

        selectors = QHBoxLayout()
        self.sci_trig_button = QToolButton()
        self.sci_trig_button.setText(self.t("scientific.trigonometry"))
        self.sci_trig_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.sci_trig_button.setMenu(self._build_scientific_menu([
            ("sin", "sin"), ("cos", "cos"), ("tan", "tan"),
            ("sec", "sec"), ("csc", "csc"), ("cot", "cot"),
            ("asin", "asin"), ("acos", "acos"), ("atan", "atan"),
            ("sinh", "sinh"), ("cosh", "cosh"), ("tanh", "tanh"),
        ]))
        self.sci_trig_button.setStyleSheet("font-size: 14px;")
        selectors.addWidget(self.sci_trig_button)

        self.sci_func_button = QToolButton()
        self.sci_func_button.setText(self.t("scientific.function"))
        self.sci_func_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.sci_func_button.setMenu(self._build_scientific_menu([
            ("|x|", "|x|"), ("⌊x⌋", "floor"), ("⌈x⌉", "ceil"),
            ("rand", "rand"), ("→dms", "dms"), ("→deg", "deg"),
        ]))
        self.sci_func_button.setStyleSheet("font-size: 14px;")
        selectors.addWidget(self.sci_func_button)
        selectors.addStretch(1)
        layout.addLayout(selectors)

        self.sci_secondary = {}
        grid = QGridLayout()
        keys = [
            ("2ⁿᵈ", 0, 0), ("π", 0, 1), ("e", 0, 2), ("C", 0, 3), ("⌫", 0, 4),
            ("x²", 1, 0), ("1/x", 1, 1), ("|x|", 1, 2), ("exp", 1, 3), ("mod", 1, 4),
            ("²√x", 2, 0), ("(", 2, 1), (")", 2, 2), ("n!", 2, 3), ("÷", 2, 4),
            ("xʸ", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("×", 3, 4),
            ("10ˣ", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4),
            ("log", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4),
            ("ln", 6, 0), ("+/-", 6, 1), ("0", 6, 2), (",", 6, 3), ("=", 6, 4),
        ]
        for text, row, col in keys:
            button = QPushButton(text)
            if text == "=":
                button.setProperty("role", "primary")
            elif text in {
                "2ⁿᵈ", "π", "e", "C", "⌫", "x²", "1/x", "|x|", "exp", "mod",
                "²√x", "(", ")", "n!", "÷", "xʸ", "10ˣ", "log", "ln", "+/-",
                "×", "-", "+",
            }:
                button.setProperty("role", "secondary")
            button.setMinimumHeight(36)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setStyleSheet("font-size: 17px;")
            if text == "2ⁿᵈ":
                button.setCheckable(True)
                button.toggled.connect(self._toggle_scientific_keys)
            else:
                self.sci_secondary[text] = button
                button.clicked.connect(lambda checked=False, btn=button: self._on_scientific_key(btn.text()))
            grid.addWidget(button, row, col)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        layout.addLayout(grid, 1)
        self.pages.addWidget(page)

    def _build_scientific_menu(self, entries: list[tuple[str, str]]) -> QFrame:
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self)
        menu.setStyleSheet("QMenu { font-size: 14px; }")
        for label, key in entries:
            action = menu.addAction(label)
            action.triggered.connect(lambda _checked=False, pressed=key: self._on_scientific_key(pressed))
        return menu

    def _build_graph_page(self) -> None:
        build_graph_page(self)

    def _build_graph_insert_menu(self, entries: list[tuple[str, str]]) -> QFrame:
        return build_graph_insert_menu(self, entries)

    def _graph_trig_entries(self) -> list[tuple[str, str]]:
        return graph_trig_entries(self)

    def _graph_function_entries(self) -> list[tuple[str, str]]:
        return graph_function_entries(self)

    def _apply_graph_second_mode(self) -> None:
        apply_graph_second_mode(self)

    def _build_programmer_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)

        self.prog_display = QLineEdit("0")
        self.prog_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.prog_display.setStyleSheet("font-size: 43px; font-weight: 700;")
        layout.addWidget(self.prog_display)

        base_grid = QGridLayout()
        self.prog_base_value_labels: dict[ProgrammerBase, QLabel] = {}
        self.prog_base_buttons: dict[ProgrammerBase, QPushButton] = {}
        for row, base in enumerate((ProgrammerBase.HEX, ProgrammerBase.DEC, ProgrammerBase.OCT, ProgrammerBase.BIN)):
            btn = QPushButton(base.value)
            btn.setCheckable(True)
            btn.setStyleSheet("font-size: 17px; text-align: left;")
            btn.clicked.connect(lambda _checked=False, b=base: self._set_programmer_base(b))
            val = QLineEdit("0")
            val.setStyleSheet("font-size: 17px;")
            base_grid.addWidget(btn, row, 0)
            base_grid.addWidget(val, row, 1)
            self.prog_base_buttons[base] = btn
            self.prog_base_value_labels[base] = val
        base_grid.setColumnStretch(1, 1)
        base_grid.setVerticalSpacing(4)
        layout.addLayout(base_grid)

        row = QHBoxLayout()
        self.prog_bit_mode_button = QToolButton()
        self.prog_bit_mode_button.setText(self.t("programmer.bitwise"))
        self.prog_bit_mode_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.prog_bit_mode_button.setMenu(self._build_programmer_bit_menu())
        self.prog_bit_mode_button.setStyleSheet("font-size: 14px;")
        row.addWidget(self.prog_bit_mode_button)

        self.prog_shift_mode_button = QToolButton()
        self.prog_shift_mode_button.setText(self.t("programmer.bit_shift"))
        self.prog_shift_mode_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.prog_shift_mode_button.setMenu(self._build_programmer_shift_menu())
        self.prog_shift_mode_button.setStyleSheet("font-size: 14px;")
        row.addWidget(self.prog_shift_mode_button)

        row.addStretch(1)
        row.addWidget(QLabel("QWORD"))
        self.prog_digits = {}
        layout.addLayout(row)

        grid = QGridLayout()
        keys = [
            ("A", 0, 0), ("<<", 0, 1), (">>", 0, 2), ("C", 0, 3), ("⌫", 0, 4),
            ("B", 1, 0), ("(", 1, 1), (")", 1, 2), ("%", 1, 3), ("÷", 1, 4),
            ("C#", 2, 0), ("7", 2, 1), ("8", 2, 2), ("9", 2, 3), ("×", 2, 4),
            ("D", 3, 0), ("4", 3, 1), ("5", 3, 2), ("6", 3, 3), ("-", 3, 4),
            ("E", 4, 0), ("1", 4, 1), ("2", 4, 2), ("3", 4, 3), ("+", 4, 4),
            ("F", 5, 0), ("+/-", 5, 1), ("0", 5, 2), (",", 5, 3), ("=", 5, 4),
        ]
        for text, row_idx, col in keys:
            shown = {"C#": "C", "C": "AC"}.get(text, text)
            button = QPushButton(shown)
            if shown in "0123456789ABCDEF":
                self.prog_digits[shown] = button
            if shown in {"(", ")", ","}:
                button.setEnabled(False)
            if shown == "=":
                button.setProperty("role", "primary")
            elif shown in {
                "A", "B", "C", "D", "E", "F", "<<", ">>", "%", "÷", "×", "-", "+", "+/-", "⌫", "C"
            }:
                button.setProperty("role", "secondary")
            button.setMinimumHeight(36)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            button.setStyleSheet("font-size: 17px;")
            button.clicked.connect(lambda _checked=False, key=text: self._on_programmer_key(key))
            grid.addWidget(button, row_idx, col)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        layout.addLayout(grid, 1)
        self.pages.addWidget(page)

    def _build_programmer_bit_menu(self) -> QFrame:
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self)
        menu.setStyleSheet("QMenu { font-size: 14px; }")
        for op in ("AND", "OR", "NOT", "NAND", "NOR", "XOR"):
            action = menu.addAction(op)
            action.triggered.connect(lambda _checked=False, operation=op: self._on_programmer_key(operation))
        return menu

    def _build_programmer_shift_menu(self) -> QFrame:
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self)
        menu.setStyleSheet("QMenu { font-size: 14px; }")
        options = [
            "programmer.shift.arithmetic",
            "programmer.shift.logical",
            "programmer.shift.rotate",
            "programmer.shift.rotate_carry",
        ]
        for option_key in options:
            action = menu.addAction(self.t(option_key))
            action.setData(option_key)
            action.triggered.connect(lambda _checked=False, key=option_key: self._set_programmer_shift_mode(key))
        return menu

    def _build_date_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(18)

        self.date_mode_combo = SelectionBox()
        self.date_mode_combo.addItems([self.t("date.mode.add_subtract"), self.t("date.mode.diff")])
        self.date_mode_combo.currentTextChanged.connect(self._refresh_date_result)
        layout.addWidget(self.date_mode_combo)

        self.date_from_edit = QDateEdit(QDate.currentDate())
        self.date_from_edit.setCalendarPopup(True)
        self.date_from_edit.setDisplayFormat("d 'de' MMMM 'de' yyyy")
        self.date_from_edit.setStyleSheet("font-size: 20px;")
        self.date_from_edit.dateChanged.connect(self._refresh_date_result)
        self.date_from_label = QLabel(self.t("date.from"))
        layout.addWidget(self.date_from_label)
        layout.addWidget(self.date_from_edit)

        self.date_to_label = QLabel(self.t("date.to"))
        self.date_to_edit = QDateEdit(QDate.currentDate())
        self.date_to_edit.setCalendarPopup(True)
        self.date_to_edit.setDisplayFormat("d 'de' MMMM 'de' yyyy")
        self.date_to_edit.setStyleSheet("font-size: 20px;")
        self.date_to_edit.dateChanged.connect(self._refresh_date_result)
        layout.addWidget(self.date_to_label)
        layout.addWidget(self.date_to_edit)

        op_row = QHBoxLayout()
        self.date_add_radio = QRadioButton(self.t("date.add"))
        self.date_sub_radio = QRadioButton(self.t("date.subtract"))
        self.date_add_radio.setChecked(True)
        self.date_add_radio.setStyleSheet("font-size: 18px;")
        self.date_sub_radio.setStyleSheet("font-size: 18px;")
        self.date_add_radio.toggled.connect(self._refresh_date_result)
        op_row.addWidget(self.date_add_radio)
        op_row.addWidget(self.date_sub_radio)
        op_row.addStretch(1)
        layout.addLayout(op_row)

        delta_row = QHBoxLayout()
        self.years_spin = self._make_date_spin()
        self.months_spin = self._make_date_spin()
        self.days_spin = self._make_date_spin()
        self.date_delta_labels: list[QLabel] = []
        for label_text, spin in (
            (self.t("date.years"), self.years_spin),
            (self.t("date.months"), self.months_spin),
            (self.t("date.days"), self.days_spin),
        ):
            col = QVBoxLayout()
            label = QLabel(label_text)
            label.setStyleSheet("font-size: 17px;")
            col.addWidget(label)
            self.date_delta_labels.append(label)
            col.addWidget(spin)
            delta_row.addLayout(col)
        delta_row.addStretch(1)
        layout.addLayout(delta_row)

        self.date_result_title_label = QLabel(self.t("date.result"))
        layout.addWidget(self.date_result_title_label)
        self.date_result_label = QLabel("")
        self.date_result_label.setStyleSheet("font-size: 23px;")
        layout.addWidget(self.date_result_label)
        layout.addStretch(1)
        self.pages.addWidget(page)

    def _make_date_spin(self) -> QSpinBox:
        spin = QSpinBox()
        spin.setRange(0, 999)
        spin.setStyleSheet("font-size: 18px;")
        spin.valueChanged.connect(self._refresh_date_result)
        return spin

    def _build_currency_page(self) -> None:
        build_currency_page(self)

    def _build_settings_page(self) -> None:
        build_settings_page(self)

    def _build_navigation_drawer(self) -> QFrame:
        drawer = QFrame()
        drawer.setObjectName("navigationDrawer")
        drawer.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        drawer.setStyleSheet(
            "QPushButton { text-align: left; padding: 8px 12px; font-size: 16px; }"
            "QLabel { font-size: 14px; font-weight: 600; padding: 8px; }"
        )
        layout = QVBoxLayout(drawer)
        layout.setContentsMargins(8, 8, 8, 8)

        top_row = QHBoxLayout()
        close_button = QPushButton("")
        close_button.setFixedWidth(52)
        close_button.setProperty("role", "ghost")
        close_button.setText("✕")
        top_row.addWidget(QLabel(APP_NAME))
        top_row.addStretch(1)
        close_button.clicked.connect(self._toggle_drawer)
        self.drawer_close_button = close_button
        top_row.addWidget(close_button)
        layout.addLayout(top_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(4)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self._add_nav_section(
            content_layout,
            self.t("section.calculator"),
            [
                ("standard", self.page_title_for("standard")),
                ("scientific", self.page_title_for("scientific")),
                ("graph", self.page_title_for("graph")),
                ("programmer", self.page_title_for("programmer")),
                ("date_calc", self.page_title_for("date_calc")),
            ],
        )
        self._add_nav_section(
            content_layout,
            self.t("section.converter"),
            [
                ("currency", self.page_title_for("currency")),
                ("volume", self.page_title_for("volume")),
                ("length", self.page_title_for("length")),
                ("weight_mass", self.page_title_for("weight_mass")),
                ("temperature", self.page_title_for("temperature")),
                ("energy", self.page_title_for("energy")),
                ("area", self.page_title_for("area")),
                ("speed", self.page_title_for("speed")),
                ("time", self.page_title_for("time")),
                ("power", self.page_title_for("power")),
                ("data", self.page_title_for("data")),
                ("pressure", self.page_title_for("pressure")),
                ("angle", self.page_title_for("angle")),
            ],
        )
        content_layout.addStretch(1)
        scroll.setWidget(content)
        layout.addWidget(scroll)

        settings_button = QPushButton(self.t("action.settings"))
        settings_button.setCheckable(True)
        settings_button.setProperty("role", "secondary")
        self._set_button_icon(settings_button, "preferences-system", QStyle.StandardPixmap.SP_FileDialogContentsView)
        settings_button.clicked.connect(lambda: self._on_navigation_selected("settings", self.page_title_for("settings")))
        self._nav_buttons["settings"] = settings_button
        self._nav_labels["settings"] = "page.settings"
        self.settings_button = settings_button
        layout.addWidget(settings_button)

        exit_button = QPushButton(self.t("action.exit"))
        exit_button.setProperty("role", "secondary")
        self._set_button_icon(exit_button, "application-exit", QStyle.StandardPixmap.SP_DialogCloseButton)
        exit_button.clicked.connect(self.close)
        self.exit_button = exit_button
        layout.addWidget(exit_button)
        return drawer

    def _add_nav_section(self, parent_layout: QVBoxLayout, title: str, options: list[tuple[str, str]]) -> None:
        title_label = QLabel(title)
        section_key = "section.calculator" if len(self._nav_section_labels) == 0 else "section.converter"
        self._nav_section_labels.append((title_label, section_key))
        parent_layout.addWidget(title_label)
        for key, text in options:
            button = QPushButton(text)
            button.setCheckable(True)
            button.setProperty("role", "secondary")
            button.clicked.connect(
                lambda _checked=False, option_key=key: self._on_navigation_selected(option_key, self.page_title_for(option_key))
            )
            parent_layout.addWidget(button)
            self._nav_buttons[key] = button
            self._nav_labels[key] = f"page.{key}"

    def _set_button_icon(self, button: QPushButton | QToolButton, theme_name: str, fallback: QStyle.StandardPixmap) -> None:
        icon = QIcon.fromTheme(theme_name)
        if icon.isNull() and not button.text():
            icon = self.style().standardIcon(fallback)
        button.setIcon(icon)
        button.setIconSize(QSize(22, 22))

    def _configure_drawer_animation(self) -> None:
        self._drawer_animation = QPropertyAnimation(self.drawer, b"maximumWidth", self)
        self._drawer_animation.valueChanged.connect(lambda width: self.drawer.resize(width, self.centralWidget().height()))
        self._drawer_animation.setDuration(160)
        self._drawer_animation.finished.connect(self._finish_drawer_animation)
        self._drawer_animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "drawer"):
            self.scrim.setGeometry(self.centralWidget().rect())
            self.drawer.resize(self._drawer_open_width, self.centralWidget().height())
            self.graph_zoom.setDirection(QBoxLayout.Direction.LeftToRight if self.width() < 770
                                         else QBoxLayout.Direction.TopToBottom)
            self.graph_body.setDirection(QBoxLayout.Direction.TopToBottom if self.width() < 770
                                         else QBoxLayout.Direction.LeftToRight)

    def _finish_drawer_animation(self) -> None:
        if not self._drawer_open:
            self.drawer.hide()

    def _toggle_drawer(self) -> None:
        self._drawer_open = not self._drawer_open
        self._drawer_animation.stop()
        if self._drawer_open:
            self.scrim.show()
            self.scrim.raise_()
            self.drawer.show()
            self.drawer.raise_()
            self.drawer_close_button.setFocus()
        else:
            self.scrim.hide()
            self.menu_button.setFocus()
        self._drawer_animation.setStartValue(self.drawer.maximumWidth())
        self._drawer_animation.setEndValue(self._drawer_open_width if self._drawer_open else 0)
        self._drawer_animation.start()

    def _animate_current_page_transition(self) -> None:
        page = self.pages.currentWidget()
        if page is None:
            return
        opacity_effect = QGraphicsOpacityEffect(self)
        opacity_effect.setOpacity(0.0)
        page.setGraphicsEffect(opacity_effect)
        animation = QPropertyAnimation(opacity_effect, b"opacity", self)
        animation.setDuration(140)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        def clear_effect() -> None:
            page.setGraphicsEffect(None)

        animation.finished.connect(clear_effect)
        animation.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)

    def _apply_drawer_shadow(self) -> None:
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setOffset(2, 0)
        shadow.setColor(QColor(0, 0, 0, 90))
        self.drawer.setGraphicsEffect(shadow)

    def _on_navigation_selected(self, option_key: str, option_text: str) -> None:
        self._event_controller.handle_navigation_selected(option_key, option_text)

    def _set_navigation_selected(self, option_key: str) -> None:
        for key, button in self._nav_buttons.items():
            button.setChecked(key == option_key)

    def _switch_page(self, option_key: str) -> None:
        self._event_controller.switch_page(option_key)

    def _on_standard_key(self, key: str) -> None:
        self.mode_state_label.clear()
        mapped = {"+/-": "±", ",": "."}.get(key, key)
        try:
            self.engine.set_mode(CalculatorMode.STANDARD)
            self.engine.press(mapped)
        except CalculatorError as exc:
            self.mode_state_label.setText(str(exc))
        self._refresh_standard_view()

    def _toggle_scientific_keys(self, enabled: bool) -> None:
        for first, second in (("x²", "x³"), ("π", "Ans"), ("log", "10ˣ"), ("ln", "eˣ")):
            self.sci_secondary[first].setText(second if enabled else first)

    def _on_scientific_key(self, key: str) -> None:
        self.mode_state_label.clear()
        mapping = {
            "²√x": "√x",
            "xʸ": "^",
            "10ˣ": "10^",
            "x²": "^2",
            "x³": "^3",
            "1/x": "1/(",
            "eˣ": "e^",
            "mod": "%",
            "exp": "Exp",
            "+/-": "-",
            ",": ".",
            "|x|": "abs",
            "floor": "floor",
            "ceil": "ceil",
            "rand": "rand",
            "dms": "dms",
            "deg": "deg",
        }
        mapped = mapping.get(key, key)

        expression = self.engine.scientific.expression_text
        if key in {"1/x", "n!", "+/-", "²√x", "|x|"} and expression and expression[-1] not in "+-*/^(%":
            prefix = {"1/x": "1/", "n!": "fact", "+/-": "-", "²√x": "sqrt", "|x|": "abs"}[key]
            self.engine.scientific.clear_all()
            self.engine.scientific.append_token(f"{prefix}({expression})")
            self._refresh_scientific_view()
            return
        if mapped == "rand":
            import random

            self.engine.set_mode(CalculatorMode.SCIENTIFIC)
            self.engine.scientific.append_token(str(round(random.random(), 12)))
            self._refresh_scientific_view()
            return
        if mapped == "dms":
            try:
                self.engine.set_mode(CalculatorMode.SCIENTIFIC)
                self.engine.scientific.convert_current_to_dms()
                self.mode_state_label.setText(self.t("status.dms_applied"))
            except CalculatorError as exc:
                self.mode_state_label.setText(str(exc))
            self._refresh_scientific_view()
            return

        if mapped in {"abs", "floor", "ceil", "deg"}:
            func_map = {"abs": "abs(", "floor": "floor(", "ceil": "ceil(", "deg": "deg("}
            mapped = func_map[mapped]

        try:
            self.engine.set_mode(CalculatorMode.SCIENTIFIC)
            self.engine.press(mapped)
            if mapped == "DEG/RAD":
                self._settings.setValue("scientific/angle_mode", self.engine.scientific_angle_mode_text)
        except CalculatorError as exc:
            self.mode_state_label.setText(str(exc))
        self._refresh_scientific_view()

    def _toggle_scientific_precision(self) -> None:
        current = self.engine.scientific_display_precision
        next_precision = 16 if current == 8 else 8 if current == 12 else 12
        self.engine.set_scientific_display_precision(next_precision)
        self._settings.setValue("scientific/precision", str(next_precision))
        self.mode_state_label.setText(self.t("status.precision", precision=next_precision))
        self._refresh_scientific_view()

    def _insert_graph_token(self, token: str) -> None:
        if not hasattr(self, "graph_expression_input"):
            return
        self.graph_expression_input.insert(token)
        self.graph_expression_input.setFocus()

    def _on_graph_zoom_in(self) -> None:
        self.graph_canvas.zoom_in()
        self._plot_graph_expression()

    def _on_graph_zoom_out(self) -> None:
        self.graph_canvas.zoom_out()
        self._plot_graph_expression()

    def _on_graph_reset_zoom(self) -> None:
        self.graph_canvas.reset_zoom()
        self._plot_graph_expression()

    def _on_graph_key(self, key: str) -> None:
        token_map = {
            ",": ".",
            "÷": "/",
            "×": "*",
            "xʸ": "^",
            "²√x": "sqrt(",
            "x²": "^2",
            "10ˣ": "10^",
            "1/x": "1/(",
            "|x|": "abs(",
            "log": "log(",
            "ln": "ln(",
            "(-)": "-",
            "x": "x",
            "y": "y",
        }
        if key == "C":
            self.graph_expression_input.clear()
            self.graph_canvas.set_expression("")
            self._refresh_graph_legend("")
            self.mode_state_label.setText("")
            return
        if key == "⌫":
            self.graph_expression_input.backspace()
            return
        if key == "=":
            self._insert_graph_token("=")
            return
        if key == "↵":
            self._plot_graph_expression()
            return
        if key == "2ⁿᵈ":
            self._graph_second_mode = not self._graph_second_mode
            self._apply_graph_second_mode()
            if self._graph_second_mode:
                self.mode_state_label.setText(self.t("graph.status.second_on"))
            else:
                self.mode_state_label.setText(self.t("graph.status.second_off"))
            return
        token = token_map.get(key, key)
        self._insert_graph_token(token)

    def _plot_graph_expression(self) -> None:
        expression = self.graph_expression_input.text().strip()
        normalized = expression.replace(",", ".")
        for symbol, replacement in (("x²", "^2"), ("xʸ", "^"), ("²√x", "sqrt("), ("×", "*"), ("÷", "/"), ("π", "pi")):
            normalized = normalized.replace(symbol, replacement)
        lowered = normalized.lower().replace(" ", "")
        self.graph_canvas.set_expression(lowered)
        self._refresh_graph_legend(lowered)
        if any(sign in lowered for sign in ("<=", ">=", "<", ">")):
            self.mode_state_label.setText(self.t("graph.status.inequality"))
        elif lowered:
            self.mode_state_label.setText(self.t("graph.status.function"))
        else:
            self.mode_state_label.setText("")

    def _refresh_graph_legend(self, expression: str) -> None:
        parts = [part.strip() for part in expression.split(";") if part.strip()]
        if not parts:
            self.graph_legend_label.clear()
            self.graph_legend_label.setVisible(False)
            return
        chunks: list[str] = []
        for index, part in enumerate(parts):
            color = GRAPH_SERIES_COLORS[index % len(GRAPH_SERIES_COLORS)]
            item = (
                f"<span style='color:{color};font-weight:700'>■ R{index + 1}</span>: "
                f"<span style='color:inherit'>{escape(part)}</span>"
            )
            chunks.append(item)
        self.graph_legend_label.setText(" &nbsp;&nbsp; ".join(chunks))
        self.graph_legend_label.setVisible(True)

    def _swap_converter_units(self, key: str) -> None:
        controls = self._converter_widgets.get(key)
        if controls is None:
            return
        from_combo = controls["from"]
        to_combo = controls["to"]
        if not isinstance(from_combo, QComboBox) or not isinstance(to_combo, QComboBox):
            return
        source_index = from_combo.currentIndex()
        target_index = to_combo.currentIndex()
        from_combo.setCurrentIndex(target_index)
        to_combo.setCurrentIndex(source_index)
        self._refresh_converter_result(key)

    def _refresh_converter_result(self, key: str) -> None:
        controls = self._converter_widgets.get(key)
        if controls is None:
            return
        value_input = controls["input"]
        from_combo = controls["from"]
        to_combo = controls["to"]
        result_label = controls["result"]
        if not isinstance(value_input, QLineEdit) or not isinstance(from_combo, QComboBox) or not isinstance(to_combo, QComboBox) or not isinstance(result_label, QLabel):
            return

        raw_value = value_input.text().strip().replace(",", ".")
        if not raw_value:
            result_label.setText("")
            if key == "currency":
                self._set_currency_status("")
            return

        try:
            value = float(raw_value)
            if not math.isfinite(value):
                raise ValueError
        except ValueError:
            result_label.setText(self.t("converter.invalid_value"))
            if key == "currency":
                self._set_currency_status("")
            return

        from_unit = str(from_combo.currentData())
        to_unit = str(to_combo.currentData())
        try:
            if key == "length":
                converted = convert_length(value, from_unit, to_unit)
            elif key == "weight_mass":
                converted = convert_mass(value, from_unit, to_unit)
            elif key == "temperature":
                converted = convert_temperature(value, from_unit, to_unit)
            elif key == "volume":
                converted = convert_volume(value, from_unit, to_unit)
            elif key == "area":
                converted = convert_area(value, from_unit, to_unit)
            elif key == "speed":
                converted = convert_speed(value, from_unit, to_unit)
            elif key == "energy":
                converted = convert_energy(value, from_unit, to_unit)
            elif key == "time":
                converted = convert_time(value, from_unit, to_unit)
            elif key == "data":
                converted = convert_data(value, from_unit, to_unit)
            elif key == "power":
                converted = convert_power(value, from_unit, to_unit)
            elif key == "pressure":
                converted = convert_pressure(value, from_unit, to_unit)
            elif key == "angle":
                converted = convert_angle(value, from_unit, to_unit)
            elif key == "currency":
                converted = self._currency_rates.convert(value, from_unit, to_unit)
            else:
                result_label.setText("")
                return
        except InvalidInputError:
            result_label.setText(self.t("converter.unavailable"))
            if key == "currency":
                self._set_currency_status(self.t("currency.no_local_rate"))
            return

        if not math.isfinite(converted):
            result_label.setText(self.t("converter.invalid_value"))
            return
        result_label.setText(f"{self._format_converter_value(converted)} {to_unit}")
        if key == "currency":
            update_text = self.t("currency.base", base=self._currency_rates.base_code)
            if self._currency_rates.updated_at:
                update_text += f" · {self._currency_rates.updated_at}"
            self._set_currency_status(update_text)

    def _format_converter_value(self, value: float) -> str:
        if abs(value) >= 1_000_000 or (0 < abs(value) < 0.0001):
            return f"{value:.8e}"
        text = f"{value:.12f}".rstrip("0").rstrip(".")
        return text if text else "0"

    def _set_currency_status(self, text: str) -> None:
        controls = self._converter_widgets.get("currency")
        if controls is None:
            return
        status_label = controls.get("status")
        if isinstance(status_label, QLabel):
            status_label.setText(text)

    def _setup_currency_auto_sync(self) -> None:
        self._network = QNetworkAccessManager(self)
        self._network.finished.connect(self._currency_reply_finished)
        self._currency_pending = False
        self._currency_auto_sync_timer.setInterval(15 * 60 * 1000)
        self._currency_auto_sync_timer.timeout.connect(lambda: self._refresh_currency_rates_live(silent=True))
        self._currency_auto_sync_timer.start()
        self._refresh_currency_rates_live(silent=True)

    def _refresh_currency_rates_live(self, *, silent: bool = False) -> None:
        if self._currency_pending:
            return
        self._currency_pending = True
        self._currency_silent = silent
        self._converter_widgets["currency"]["refresh_button"].setEnabled(False)
        request = QNetworkRequest(QUrl(CurrencyRateProvider.URL))
        request.setTransferTimeout(5000)
        self._network.get(request)

    def _currency_reply_finished(self, reply: QNetworkReply) -> None:
        self._currency_pending = False
        self._converter_widgets["currency"]["refresh_button"].setEnabled(True)
        reply.deleteLater()
        success = False
        if reply.error() == QNetworkReply.NetworkError.NoError:
            try:
                payload = json.loads(bytes(reply.readAll()))
                success = isinstance(payload, dict) and self._currency_rates.apply_payload(payload)
            except (ValueError, OverflowError):
                pass
        self._refresh_converter_result("currency")
        if not self._currency_silent:
            key = "currency.updated" if success else "currency.update_failed"
            self._set_currency_status(self.t(key, updated_at=self._currency_rates.updated_at))

    def _refresh_standard_view(self) -> None:
        self._refresh_memory_buttons()
        self.std_expression_label.setText(self.engine.standard.expression_text)
        self.std_display_label.setText(self.engine.standard.display_text)

    def _refresh_scientific_view(self) -> None:
        self._refresh_memory_buttons()
        self.sci_expression_label.setText(self.engine.scientific.expression_text)
        self.sci_display_label.setText(self.engine.scientific.display_text)
        cursor = self.engine.scientific.cursor_position
        expression = self.engine.scientific.expression_text
        if cursor < len(expression):
            self.sci_expression_label.setText(expression[:cursor] + "│" + expression[cursor:])
        self.sci_angle_button.setText(self.engine.scientific_angle_mode_text)
        self.sci_fe_button.setText(f"F-E · {self.engine.scientific_display_precision}")

    def _on_programmer_key(self, key: str) -> None:
        self.mode_state_label.clear()
        try:
            self._handle_programmer_key(key)
        except ZeroDivisionError:
            self.mode_state_label.setText(self.t("programmer.zero_division"))
            self._programmer_input = "0"
            self._refresh_programmer_view()

    def _handle_programmer_key(self, key: str) -> None:
        if key == "C":
            self._programmer_input = "0"
            self._programmer_accumulator = None
            self._programmer_pending_op = None
            self._refresh_programmer_view()
            return
        if key == "⌫":
            self._programmer_input = self._programmer_input[:-1] or "0"
            self._refresh_programmer_view()
            return
        if key == "+/-":
            value = -self._parse_programmer_input()
            self._programmer_input = self._format_programmer_value(value, self._programmer_base)
            self._refresh_programmer_view()
            return
        if key in {"AND", "OR", "XOR", "NAND", "NOR", "NOT"}:
            if key == "NOT":
                value = ~self._parse_programmer_input()
                self._programmer_input = self._format_programmer_value(value, self._programmer_base)
                self._refresh_programmer_view()
                return
            self._set_programmer_pending_op(key)
            return

        mapped_ops = {"×": "*", "÷": "/", "+": "+", "-": "-", "%": "%", "<<": "<<", ">>": ">>"}
        if key in mapped_ops:
            self._set_programmer_pending_op(mapped_ops[key])
            return
        if key == "=":
            self._apply_programmer_equals()
            return
        if key in {"(", ")", ","}:
            return
        if key == "C#":
            key = "C"
        if key in "0123456789ABCDEF":
            if not self._is_digit_allowed_for_base(key):
                return
            if self._programmer_input == "0":
                self._programmer_input = key
            else:
                self._programmer_input += key
            self._refresh_programmer_view()

    def _set_programmer_pending_op(self, op: str) -> None:
        current = self._parse_programmer_input()
        if self._programmer_accumulator is None:
            self._programmer_accumulator = current
        elif self._programmer_pending_op is not None:
            self._programmer_accumulator = self._apply_programmer_operation(
                self._programmer_accumulator,
                current,
                self._programmer_pending_op,
            )
        self._programmer_pending_op = op
        self._programmer_input = "0"
        self._refresh_programmer_view()

    def _apply_programmer_equals(self) -> None:
        if self._programmer_accumulator is None or self._programmer_pending_op is None:
            return
        right = self._parse_programmer_input()
        result = self._apply_programmer_operation(self._programmer_accumulator, right, self._programmer_pending_op)
        self._programmer_input = self._format_programmer_value(result, self._programmer_base)
        self._programmer_accumulator = None
        self._programmer_pending_op = None
        self._refresh_programmer_view()

    def _apply_programmer_operation(self, left: int, right: int, op: str) -> int:
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            return left // right
        if op == "%":
            return left % right
        if op in {"<<", ">>"}:
            count = max(0, right)
            word = left & ((1 << 64) - 1)
            if self._programmer_shift_mode_key == "programmer.shift.rotate_carry":
                engine = self.engine.programmer
                rotate = engine.rotate_left_with_carry if op == "<<" else engine.rotate_right_with_carry
                return rotate(word, count % 65)
            if self._programmer_shift_mode_key == "programmer.shift.rotate":
                shift = (count if op == "<<" else -count) % 64
                return ((word << shift) | (word >> (64 - shift))) & ((1 << 64) - 1)
            if op == "<<":
                return (word << min(count, 64)) & ((1 << 64) - 1)
            if self._programmer_shift_mode_key == "programmer.shift.logical":
                return word >> min(count, 64)
            signed = word - (1 << 64) if word >= (1 << 63) else word
            return signed >> min(count, 64)
        if op == "AND":
            return left & right
        if op == "OR":
            return left | right
        if op == "XOR":
            return left ^ right
        if op == "NAND":
            return ~(left & right)
        if op == "NOR":
            return ~(left | right)
        return right

    def _parse_programmer_input(self) -> int:
        text = self._programmer_input.upper()
        try:
            if self._programmer_base == ProgrammerBase.HEX:
                return int(text, 16)
            if self._programmer_base == ProgrammerBase.OCT:
                return int(text, 8)
            if self._programmer_base == ProgrammerBase.BIN:
                return int(text, 2)
            return int(text, 10)
        except ValueError:
            return 0

    def _format_programmer_value(self, value: int, base: ProgrammerBase) -> str:
        if base == ProgrammerBase.HEX:
            return format(value & ((1 << 64) - 1), "X")
        if base == ProgrammerBase.OCT:
            return format(value & ((1 << 64) - 1), "o")
        if base == ProgrammerBase.BIN:
            return format(value & ((1 << 64) - 1), "b")
        return str(value)

    def _is_digit_allowed_for_base(self, digit: str) -> bool:
        if self._programmer_base == ProgrammerBase.BIN:
            return digit in {"0", "1"}
        if self._programmer_base == ProgrammerBase.OCT:
            return digit in "01234567"
        if self._programmer_base == ProgrammerBase.DEC:
            return digit in "0123456789"
        return digit in "0123456789ABCDEF"

    def _set_programmer_base(self, base: ProgrammerBase) -> None:
        value = self._parse_programmer_input()
        self._programmer_base = base
        self._programmer_input = self._format_programmer_value(value, base)
        self._refresh_programmer_view()

    def _set_programmer_shift_mode(self, key: str) -> None:
        self._programmer_shift_mode_key = key
        self._programmer_shift_mode = self.t(key)
        self.prog_shift_mode_button.setText(self._programmer_shift_mode)

    def _refresh_programmer_view(self) -> None:
        for digit, button in self.prog_digits.items():
            button.setEnabled(self._is_digit_allowed_for_base(digit))
        for base, button in self.prog_base_buttons.items():
            button.setChecked(base == self._programmer_base)

        value = self._parse_programmer_input()
        self.prog_display.setText(self._format_programmer_value(value, self._programmer_base))
        self.prog_base_value_labels[ProgrammerBase.HEX].setText(self._format_programmer_value(value, ProgrammerBase.HEX))
        self.prog_base_value_labels[ProgrammerBase.DEC].setText(self._format_programmer_value(value, ProgrammerBase.DEC))
        self.prog_base_value_labels[ProgrammerBase.OCT].setText(self._format_programmer_value(value, ProgrammerBase.OCT))
        self.prog_base_value_labels[ProgrammerBase.BIN].setText(self._format_programmer_value(value, ProgrammerBase.BIN))
        self.prog_bit_mode_button.setText(self.t("programmer.bitwise"))
        self.prog_shift_mode_button.setText(self.t(self._programmer_shift_mode_key))

    def _refresh_date_result(self) -> None:
        mode_index = self.date_mode_combo.currentIndex()
        from_date = self.date_from_edit.date().toPython()
        to_date = self.date_to_edit.date().toPython()
        is_diff = mode_index == 1

        self.date_to_label.setVisible(is_diff)
        self.date_to_edit.setVisible(is_diff)
        self.date_add_radio.setVisible(not is_diff)
        self.date_sub_radio.setVisible(not is_diff)
        for spin in (self.years_spin, self.months_spin, self.days_spin):
            spin.setVisible(not is_diff)
        for label in self.date_delta_labels:
            label.setVisible(not is_diff)

        if is_diff:
            delta = (to_date - from_date).days
            if delta == 0:
                self.date_result_label.setText(self.t("date.same_dates"))
            else:
                self.date_result_label.setText(self.t("date.day_count", days=abs(delta)))
            return

        years = self.years_spin.value()
        months = self.months_spin.value()
        days = self.days_spin.value()
        sign = 1 if self.date_add_radio.isChecked() else -1
        try:
            result = self._add_years_months_days(from_date, sign * years, sign * months, sign * days)
        except (OverflowError, ValueError):
            self.date_result_label.setText(self.t("date.invalid"))
            return
        pattern = "dddd, MMMM d, yyyy" if self._i18n.language == "en" else "dddd, d 'de' MMMM 'de' yyyy"
        self.date_result_label.setText(self.date_from_edit.locale().toString(QDate(result), pattern))

    def _add_years_months_days(self, value: date, years: int, months: int, days: int) -> date:
        year = value.year + years
        month = value.month + months
        while month > 12:
            month -= 12
            year += 1
        while month < 1:
            month += 12
            year -= 1
        max_day = calendar.monthrange(year, month)[1]
        day = min(value.day, max_day)
        result = date(year, month, day)
        return date.fromordinal(result.toordinal() + days)

    def _refresh_all_views(self) -> None:
        self._refresh_standard_view()
        self._refresh_scientific_view()
        self._refresh_programmer_view()
        self._refresh_date_result()
        for key in self._converter_widgets:
            self._refresh_converter_result(key)

    def _set_settings_section_state(self, *, appearance_expanded: bool, about_expanded: bool) -> None:
        if hasattr(self, "appearance_content"):
            self.appearance_content.setVisible(appearance_expanded)
            self.appearance_expand_button.setText("▴" if appearance_expanded else "▾")
        if hasattr(self, "about_content"):
            self.about_content.setVisible(about_expanded)
            self.about_expand_button.setText("▴" if about_expanded else "▾")

    def _toggle_appearance_section(self) -> None:
        if not hasattr(self, "appearance_content"):
            return
        self._set_settings_section_state(
            appearance_expanded=not self.appearance_content.isVisible(),
            about_expanded=self.about_content.isVisible() if hasattr(self, "about_content") else True,
        )

    def _toggle_about_section(self) -> None:
        if not hasattr(self, "about_content"):
            return
        self._set_settings_section_state(
            appearance_expanded=self.appearance_content.isVisible() if hasattr(self, "appearance_content") else True,
            about_expanded=not self.about_content.isVisible(),
        )

    def _on_theme_radio_toggled(self, selected_mode: str, checked: bool) -> None:
        if not checked:
            return
        resolved_mode = selected_mode
        if selected_mode == "system":
            resolved_mode = self._resolve_system_theme_mode()
        self._apply_theme(resolved_mode)
        self._settings.setValue("ui/theme", selected_mode)

    def _on_drawer_opacity_changed(self, _index: int | None = None) -> None:
        if not hasattr(self, "drawer_opacity_selector"):
            return
        preset = str(self.drawer_opacity_selector.currentData() or "glass")
        self._drawer_opacity_preset = preset
        self._settings.setValue("ui/drawer_opacity_preset", preset)
        self._apply_theme(self._theme_mode)

    def _load_scientific_preferences(self) -> None:
        angle_mode = str(self._settings.value("scientific/angle_mode", "RAD"))
        self.engine.set_scientific_angle_mode(angle_mode)
        precision = str(self._settings.value("scientific/precision", "12"))
        if precision in {"8", "12", "16"}:
            self.engine.set_scientific_display_precision(int(precision))

    def _load_language_preferences(self) -> None:
        language = str(self._settings.value("ui/language", self._i18n.language))
        self._i18n.set_language(language)
        if hasattr(self, "language_selector"):
            index = self.language_selector.findData(language)
            if index >= 0:
                self.language_selector.setCurrentIndex(index)
        self._refresh_translations()

    def _on_language_changed(self, _index: int | None = None) -> None:
        if not hasattr(self, "language_selector"):
            return
        language = str(self.language_selector.currentData() or "es")
        self._i18n.set_language(language)
        self._settings.setValue("ui/language", language)
        self._refresh_translations()

    def _refresh_translations(self) -> None:
        self.setWindowTitle(self.t("app.title"))
        self.menu_button.setAccessibleName(self.t("action.menu"))
        self.menu_button.setToolTip(self.t("action.menu"))
        self.drawer_close_button.setAccessibleName(self.t("action.menu"))
        self.page_title_label.setText(self.page_title_for(self._current_nav_option))
        for key, button in self._nav_buttons.items():
            label_key = self._nav_labels.get(key)
            if label_key is not None:
                button.setText(self.t(label_key))
        for label, key in self._nav_section_labels:
            label.setText(self.t(key))
        if hasattr(self, "settings_button"):
            self.settings_button.setText(self.t("action.settings"))
        if hasattr(self, "exit_button"):
            self.exit_button.setText(self.t("action.exit"))
        if hasattr(self, "graph_expression_input"):
            self.graph_expression_input.setPlaceholderText(self.t("graph.placeholder"))
        if hasattr(self, "graph_trig_button"):
            self.graph_trig_button.setText(self.t("graph.trigonometry"))
        if hasattr(self, "graph_ineq_button"):
            self.graph_ineq_button.setText(self.t("graph.inequalities"))
        if hasattr(self, "graph_func_button"):
            self.graph_func_button.setText(self.t("graph.function"))
        if hasattr(self, "sci_trig_button"):
            self.sci_trig_button.setText(self.t("scientific.trigonometry"))
        if hasattr(self, "sci_func_button"):
            self.sci_func_button.setText(self.t("scientific.function"))
        if hasattr(self, "prog_bit_mode_button"):
            self.prog_bit_mode_button.setText(self.t("programmer.bitwise"))
        if hasattr(self, "prog_shift_mode_button"):
            for action in self.prog_shift_mode_button.menu().actions():
                action.setText(self.t(action.data()))
            self.prog_shift_mode_button.setText(self.t("programmer.bit_shift"))
            self.prog_shift_mode_button.setMenu(self._build_programmer_shift_menu())
        if hasattr(self, "theme_light_radio"):
            self.theme_light_radio.setText(self.t("settings.theme.light"))
            self.theme_dark_radio.setText(self.t("settings.theme.dark"))
            self.theme_system_radio.setText(self.t("settings.theme.system"))
        if hasattr(self, "settings_appearance_title"):
            self.settings_appearance_title.setText(self.t("settings.appearance"))
            self.settings_theme_title.setText(self.t("settings.theme_title"))
            self.settings_theme_desc.setText(self.t("settings.theme_desc"))
            self.settings_language_title.setText(self.t("settings.language"))
            self.settings_language_desc.setText(self.t("settings.language_desc"))
            self.settings_drawer_title.setText(self.t("settings.drawer"))
            self.settings_drawer_note.setText(self.t("settings.drawer.note"))
            self.settings_about_title.setText(self.t("settings.about"))
            self.settings_about_name.setText(self.t("settings.about.app"))
        if hasattr(self, "drawer_opacity_selector"):
            self.drawer_opacity_selector.setItemText(0, self.t("settings.drawer.glass"))
            self.drawer_opacity_selector.setItemText(1, self.t("settings.drawer.solid"))
        if hasattr(self, "_about_labels"):
            for label, key in self._about_labels:
                label.setText(self.t(key))
        converter_page_keys = (
            "length",
            "weight_mass",
            "temperature",
            "volume",
            "area",
            "speed",
            "energy",
            "time",
            "data",
            "power",
            "pressure",
            "angle",
            "currency",
        )
        for key in converter_page_keys:
            controls = self._converter_widgets.get(key)
            if controls is None:
                continue
            title_label = controls.get("title_label")
            input_label = controls.get("input_label")
            from_label = controls.get("from_label")
            to_label = controls.get("to_label")
            result_title = controls.get("result_title")
            swap_button = controls.get("swap_button")
            if isinstance(title_label, QLabel):
                if key == "currency":
                    title_label.setText(self.t("converter.currency.title"))
                else:
                    title_label.setText(self.t("converter.title", title=self.page_title_for(key)))
            if isinstance(input_label, QLabel):
                input_label.setText(self.t("converter.input"))
            if isinstance(from_label, QLabel):
                from_label.setText(self.t("converter.from"))
            if isinstance(to_label, QLabel):
                to_label.setText(self.t("converter.to"))
            if isinstance(result_title, QLabel):
                result_title.setText(self.t("converter.result"))
            if isinstance(swap_button, QPushButton):
                swap_button.setText(self.t("converter.swap"))
            if key == "currency":
                refresh_button = controls.get("refresh_button")
                if isinstance(refresh_button, QPushButton):
                    refresh_button.setText(self.t("converter.refresh_rates"))
        refresh_converter_unit_labels(self)
        if hasattr(self, "date_mode_combo"):
            current_index = self.date_mode_combo.currentIndex()
            self.date_mode_combo.blockSignals(True)
            self.date_mode_combo.setAccessibleName(self.t("page.date_calc"))
            self.date_mode_combo.setItemText(0, self.t("date.mode.add_subtract"))
            self.date_mode_combo.setItemText(1, self.t("date.mode.diff"))
            self.date_mode_combo.setCurrentIndex(current_index)
            self.date_mode_combo.blockSignals(False)
            if self._i18n.language == "en":
                date_format = "MMMM d, yyyy"
            else:
                date_format = "d 'de' MMMM 'de' yyyy"
            locale = QLocale(self._i18n.language)
            self.date_from_edit.setLocale(locale)
            self.date_to_edit.setLocale(locale)
            self.date_from_edit.setDisplayFormat(date_format)
            self.date_to_edit.setDisplayFormat(date_format)
            self.date_from_label.setText(self.t("date.from"))
            self.date_to_label.setText(self.t("date.to"))
            self.date_add_radio.setText(self.t("date.add"))
            self.date_sub_radio.setText(self.t("date.subtract"))
            self.date_result_title_label.setText(self.t("date.result"))
            delta_keys = ("date.years", "date.months", "date.days")
            for label, key in zip(self.date_delta_labels, delta_keys):
                label.setText(self.t(key))
            self._refresh_date_result()

    def _load_theme_preferences(self) -> None:
        mode = str(self._settings.value("ui/theme", "system"))
        resolved_mode = self._resolve_system_theme_mode() if mode == "system" else ("dark" if mode == "dark" else "light")
        preset = str(self._settings.value("ui/drawer_opacity_preset", "glass"))
        self._drawer_opacity_preset = "solid" if preset == "solid" else "glass"
        if hasattr(self, "theme_light_radio"):
            self.theme_light_radio.setChecked(mode == "light")
            self.theme_dark_radio.setChecked(mode == "dark")
            self.theme_system_radio.setChecked(mode == "system")
        if hasattr(self, "drawer_opacity_selector"):
            index = self.drawer_opacity_selector.findData(self._drawer_opacity_preset)
            if index >= 0:
                self.drawer_opacity_selector.setCurrentIndex(index)
        self._apply_theme(resolved_mode)

    def _sync_system_theme(self, scheme: Qt.ColorScheme) -> None:
        if self.theme_system_radio.isChecked():
            self._apply_theme("dark" if scheme == Qt.ColorScheme.Dark else "light")

    def _resolve_system_theme_mode(self) -> str:
        window_color = QApplication.palette().window().color()
        return "dark" if window_color.lightness() < 128 else "light"

    def _apply_theme(self, mode: str) -> None:
        self._theme_mode = mode
        self.setStyleSheet(build_theme_stylesheet(mode, self._drawer_opacity_preset))

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self._drawer_open:
            if event.key() == Qt.Key.Key_Escape:
                self._toggle_drawer()
            return
        if self._event_controller.handle_key_press(event):
            return
        super().keyPressEvent(event)
