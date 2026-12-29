from __future__ import annotations

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.config import APP_ICON, AppConfig
from app.migration import import_previous_data
from core.calculator_engine import CalculatorEngine
from ui.main_window import MainWindow


def run() -> int:
    config = AppConfig()
    app = QApplication([])
    app.setWindowIcon(QIcon(str(APP_ICON)))
    app.setApplicationName(config.app_name)
    app.setOrganizationName(config.organization)
    import_previous_data()

    engine = CalculatorEngine()
    window = MainWindow(engine)
    window.show()
    return app.exec()
