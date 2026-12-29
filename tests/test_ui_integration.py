import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings, Qt, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PySide6.QtTest import QTest
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from core.calculator_engine import CalculatorEngine
from ui.main_window import MainWindow


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def main_window(qt_app, tmp_path, monkeypatch):
    settings = QSettings(str(tmp_path / "preferences.ini"), QSettings.Format.IniFormat)
    monkeypatch.setattr("ui.main_window.QSettings", lambda *args: settings)
    get = QNetworkAccessManager.get
    def offline_get(manager, request):
        return get(manager, QNetworkRequest(QUrl("data:application/json,%7B%7D")))

    monkeypatch.setattr(QNetworkAccessManager, "get", offline_get)
    window = MainWindow(CalculatorEngine())
    window._currency_auto_sync_timer.stop()
    yield window
    window.close()
    window.deleteLater()
    qt_app.processEvents()


def _send_key(window: MainWindow, key: int, text: str = "") -> None:
    event = QKeyEvent(QKeyEvent.Type.KeyPress, key, Qt.KeyboardModifier.NoModifier, text)
    window.keyPressEvent(event)


def test_navigation_changes_page_and_title(main_window: MainWindow) -> None:
    main_window._on_navigation_selected("graph", "Gráfica")
    assert main_window._current_nav_option == "graph"
    assert main_window.page_title_label.text() == "Gráfica"

    main_window._on_navigation_selected("currency", "Moneda")
    assert main_window._current_nav_option == "currency"
    assert main_window.page_title_label.text() == "Moneda"


def test_keyboard_shortcuts_update_standard_display(main_window: MainWindow) -> None:
    main_window._on_navigation_selected("standard", "Estándar")
    _send_key(main_window, Qt.Key.Key_1, "1")
    _send_key(main_window, Qt.Key.Key_Plus, "+")
    _send_key(main_window, Qt.Key.Key_2, "2")
    _send_key(main_window, Qt.Key.Key_Return, "")
    assert main_window.std_display_label.text() == "3"


def test_theme_switching_applies_stylesheet(main_window: MainWindow) -> None:
    main_window._apply_theme("dark")
    assert main_window._theme_mode == "dark"
    assert "#1F232A" in main_window.styleSheet()

    main_window._apply_theme("light")
    assert main_window._theme_mode == "light"
    assert "#F3F7FD" in main_window.styleSheet()


def test_language_switch_updates_labels(main_window: MainWindow) -> None:
    es_index = main_window.language_selector.findData("es")
    assert es_index >= 0
    main_window.language_selector.setCurrentIndex(es_index)
    main_window._on_navigation_selected("standard", main_window.page_title_for("standard"))
    es_title = main_window.page_title_label.text()

    en_index = main_window.language_selector.findData("en")
    assert en_index >= 0
    main_window.language_selector.setCurrentIndex(en_index)

    assert main_window.page_title_label.text() != es_title
    assert main_window.settings_button.text() == "Settings"
    assert main_window.page_title_label.text() == "Standard"


def test_navigation_fits_and_drawer_overlays_content(main_window, qt_app):
    main_window.resize(800, 600)
    main_window.show()
    qt_app.processEvents()
    width = main_window.pages.width()
    main_window.menu_button.click()
    QTest.qWait(220)
    assert main_window.drawer.isVisible()
    assert main_window.pages.width() == width
    QTest.keyClick(main_window.drawer_close_button, Qt.Key.Key_Escape)
    QTest.qWait(220)
    assert not main_window.drawer.isVisible()
    for key in main_window._nav_buttons:
        main_window._on_navigation_selected(key, main_window.page_title_for(key))
        qt_app.processEvents()
        assert main_window.pages.currentWidget().horizontalScrollBar().maximum() == 0, key
    main_window.resize(480, 540)
    qt_app.processEvents()
    assert main_window.width() == 480
    for key in main_window._nav_buttons:
        main_window._on_navigation_selected(key, main_window.page_title_for(key))
        qt_app.processEvents()
        assert main_window.pages.currentWidget().horizontalScrollBar().maximum() == 0, key


def test_scientific_memory_and_editing(main_window):
    main_window._on_navigation_selected("scientific", "Científica")
    for key in ("3", "x²", "MS", "C", "MR"):
        main_window._on_scientific_key(key)
    assert main_window.sci_display_label.text() == "9"
    assert main_window.engine.mode.value == "scientific"
    QTest.keyClick(main_window, Qt.Key.Key_Left)
    QTest.keyClick(main_window, Qt.Key.Key_1)
    assert main_window.sci_display_label.text() == "19"


def test_programmer_hex_keyboard_and_shift(main_window):
    from ui.main_window import ProgrammerBase

    main_window._on_navigation_selected("programmer", "Programador")
    assert not main_window.prog_digits["C"].isEnabled()
    main_window.prog_base_buttons[ProgrammerBase.HEX].click()
    QTest.keyClicks(main_window, "ac")
    assert main_window.prog_display.text() == "AC"
    main_window._set_programmer_shift_mode("programmer.shift.rotate")
    assert main_window._apply_programmer_operation(1, 1, ">>") == 1 << 63


def test_dates_and_keys_stay_on_active_page(main_window):
    main_window._on_standard_key("7")
    main_window._on_navigation_selected("date_calc", "Cálculo de fecha")
    main_window.date_mode_combo.setCurrentIndex(1)
    assert all(label.isHidden() for label in main_window.date_delta_labels)
    QTest.keyClick(main_window, Qt.Key.Key_Escape)
    assert main_window.std_display_label.text() == "7"


def test_graph_editing_and_legend(main_window):
    main_window._on_navigation_selected("graph", "Gráfica")
    main_window.graph_expression_input.setText("x12")
    main_window.graph_expression_input.setCursorPosition(2)
    main_window._on_graph_key("⌫")
    assert main_window.graph_expression_input.text() == "x2"
    main_window.graph_expression_input.setText("-1<y<1")
    main_window._on_graph_key("↵")
    assert "&lt;y&lt;" in main_window.graph_legend_label.text()


def test_currency_refresh_returns_control_and_preserves_rates(main_window):
    controls = main_window._converter_widgets["currency"]
    original = controls["result"].text()
    QTest.qWait(30)
    assert controls["refresh_button"].isEnabled()
    controls["refresh_button"].click()
    assert not controls["refresh_button"].isEnabled()
    main_window._on_standard_key("5")
    assert main_window.std_display_label.text() == "5"
    QTest.qWait(30)
    assert controls["refresh_button"].isEnabled()
    assert controls["result"].text() == original
    assert controls["status"].text() == main_window.t("currency.update_failed")


def test_decimal_input_and_error_recovery(main_window):
    QTest.keyClicks(main_window, "1.00")
    assert main_window.std_display_label.text() == "1.00"
    main_window._on_navigation_selected("scientific", "Científica")
    for key in ("0", "÷", "0", "="):
        main_window._on_scientific_key(key)
    assert main_window.mode_state_label.text()
    for key in ("C", "4", "n!", "="):
        main_window._on_scientific_key(key)
    assert main_window.sci_display_label.text() == "24"
    assert not main_window.mode_state_label.text()


def test_selection_lists_in_both_themes(main_window, qt_app):
    from PySide6.QtWidgets import QComboBox

    main_window.resize(480, 540)
    main_window.show()
    for theme in ("light", "dark"):
        main_window._apply_theme(theme)
        seen = set()
        for key in main_window._nav_buttons:
            main_window._on_navigation_selected(key, main_window.page_title_for(key))
            page = main_window.pages.currentWidget()
            for box in page.findChildren(QComboBox):
                page.ensureWidgetVisible(box)
                qt_app.processEvents()
                box.showPopup()
                qt_app.processEvents()
                view = box.view()
                assert view.isVisible()
                assert view.viewport().rect().contains(view.visualRect(view.currentIndex()))
                assert view.viewport().width() >= view.sizeHintForColumn(0)
                assert view.verticalScrollBar().isVisible() == (box.count() > box.maxVisibleItems())
                box.hidePopup()
                seen.add(box)
        assert len(seen) == 29


def test_currency_popup_keyboard_and_mouse(main_window, qt_app):
    main_window.show()
    main_window._on_navigation_selected("currency", "Moneda")
    box = main_window._converter_widgets["currency"]["from"]
    qt_app.processEvents()
    box.showPopup()
    view = box.view()
    QTest.keyClick(view, Qt.Key.Key_End)
    QTest.keyClick(view, Qt.Key.Key_Return)
    assert box.currentIndex() == box.count() - 1
    box.showPopup()
    QTest.keyClick(view, Qt.Key.Key_Home)
    QTest.keyClick(view, Qt.Key.Key_Escape)
    assert box.currentIndex() == box.count() - 1
    box.showPopup()
    qt_app.processEvents()
    target = box.model().index(box.count() - 2, 0)
    assert view.viewport().rect().contains(view.visualRect(target))
    QTest.mouseMove(view.viewport(), view.visualRect(target).center())
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=view.visualRect(target).center())
    assert box.currentIndex() == target.row()


def test_selection_wheel_and_language_change(main_window, qt_app):
    from PySide6.QtCore import QPoint, QPointF
    from PySide6.QtGui import QWheelEvent

    controls = main_window._converter_widgets["length"]
    box = controls["from"]
    box.setCurrentIndex(2)
    wheel = QWheelEvent(QPointF(), QPointF(), QPoint(), QPoint(0, -120),
                        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                        Qt.ScrollPhase.ScrollUpdate, False)
    qt_app.sendEvent(box, wheel)
    assert not wheel.isAccepted()
    assert box.currentData() == "m"
    main_window.language_selector.setCurrentIndex(main_window.language_selector.findData("en"))
    assert box.currentData() == "m"
    assert box.currentText() == "Meters (m)"
    assert box.toolTip() == box.currentText()


def test_logo_and_window_icon(main_window):
    assert not main_window.windowIcon().pixmap(32, 32).isNull()
    assert not main_window.logo_label.pixmap().isNull()


def test_graph_shades_correct_side_and_handles_extreme_values(main_window):
    canvas = main_window.graph_canvas
    canvas.resize(360, 300)

    def sample(expression):
        canvas.set_expression(expression)
        image = canvas.grab().toImage()
        x, y = image.width() // 2 + 21, image.height() // 2
        return image.pixelColor(x, y - 20), image.pixelColor(x, y + 20)

    above, below = sample("")
    upper = sample("y>0")
    lower = sample("0>y")
    assert upper[0] != above and upper[1] == below
    assert lower[0] == above and lower[1] != below
    assert sample("1<y<-1") == (above, below)
    assert sample("1>y>-1") == sample("-1<y<1")
    assert sample("10^307") == (above, below)


def test_programmer_zero_division_can_be_corrected(main_window):
    main_window._on_navigation_selected("programmer", "Programador")
    for key in ("8", "÷", "0", "="):
        main_window._on_programmer_key(key)
    assert main_window.mode_state_label.text() == main_window.t("programmer.zero_division")
    for key in ("2", "="):
        main_window._on_programmer_key(key)
    assert main_window.prog_display.text() == "4"
    assert not main_window.mode_state_label.text()


def test_converters_reject_non_finite_values(main_window):
    for controls in main_window._converter_widgets.values():
        for text in ("inf", "NaN", "1e9999"):
            controls["input"].setText(text)
            assert controls["result"].text() == main_window.t("converter.invalid_value")
