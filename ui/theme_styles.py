from __future__ import annotations


def build_theme_stylesheet(mode: str, drawer_opacity_preset: str) -> str:
    return _base_stylesheet(mode, drawer_opacity_preset) + _selection_stylesheet(mode)


def _base_stylesheet(mode: str, drawer_opacity_preset: str) -> str:
    opacity_presets = {
        "glass": {
            "dark_bg": 236,
            "dark_border": 64,
            "dark_border_right": 84,
            "light_bg": 236,
            "light_border": 236,
            "light_border_right": 186,
        },
        "solid": {
            "dark_bg": 255,
            "dark_border": 58,
            "dark_border_right": 76,
            "light_bg": 255,
            "light_border": 228,
            "light_border_right": 180,
        },
    }
    preset = opacity_presets[drawer_opacity_preset]
    if mode == "dark":
        return """
            QWidget { font-size: 15px; }
            QMainWindow, QWidget { background: #1F232A; color: #E6EAF0; }
             .QFrame { background: #262C35; border: 1px solid #343C47; border-radius: 14px; }
            #navigationDrawer {
            """ + (
            f"background: rgba(36, 44, 54, {preset['dark_bg']});"
            f"border: 1px solid rgba(214, 225, 241, {preset['dark_border']});"
            f"border-right: 1px solid rgba(232, 239, 248, {preset['dark_border_right']});"
        ) + """
            }
            QLabel { background: transparent; border: none; color: #E6EAF0; }
            QPushButton, QToolButton, QComboBox, QSpinBox, QDateEdit, QLineEdit {
                background: #2A303A; color: #E6EAF0; border: 1px solid #3A4452;
                border-radius: 12px; padding: 5px 10px;
            }
            QPushButton[role="secondary"], QToolButton[role="secondary"] {
                background: #2E3642; border-color: #425062;
            }
            QPushButton[role="muted"] {
                background: #242A33; color: #AAB4C2; border-color: #323A45;
            }
            QPushButton[role="primary"] {
                background: #0A65CC; color: #FFFFFF; border-color: #1A73E8; font-weight: 700;
            }
            QPushButton[role="ghost"] {
                background: transparent; border-color: transparent; padding: 6px 8px;
            }
            QPushButton:hover, QToolButton:hover, QComboBox:hover, QSpinBox:hover, QDateEdit:hover, QLineEdit:hover {
                border-color: #5A6A80;
            }
            QPushButton[role="secondary"]:hover, QToolButton[role="secondary"]:hover {
                background: #354050;
            }
            QPushButton[role="primary"]:hover { background: #1A73E8; border-color: #4F97F0; }
            QPushButton:pressed, QToolButton:pressed {
                background: #3B4657;
                padding-top: 6px;
                padding-bottom: 4px;
            }
            QPushButton[role="primary"]:pressed { background: #185FB8; }
            QPushButton:checked, QToolButton:checked { background: #344053; border-color: #4A5A70; }
            QPushButton:disabled, QToolButton:disabled, QComboBox:disabled, QSpinBox:disabled, QDateEdit:disabled, QLineEdit:disabled {
                color: #7D8796; background: #252B34; border-color: #303845;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus, QPushButton:focus, QToolButton:focus {
                border: 2px solid #5FA3FF;
                padding: 4px 9px;
                outline: none;
            }

            QListWidget {
                background: #1F232A; border: 1px solid #343C47; border-radius: 12px;
            }
            QScrollArea, QStackedWidget { border: none; }
            #navigationDrawer QPushButton:checked { background: #155DB8; color: white; }
            QMenu { background: #2A303A; color: #E6EAF0; border: 1px solid #3A4452; }
            QMenu::item { padding: 8px 12px; border-radius: 6px; margin: 2px 6px; }
            QMenu::item:selected { background: #364255; }
            QRadioButton { color: #E6EAF0; spacing: 10px; }
            QRadioButton::indicator {
                width: 18px; height: 18px; border-radius: 9px;
                border: 2px solid #607188; background: #26303A;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #5FA3FF; background: #5FA3FF;
            }
            """
    return """
            QWidget { font-size: 15px; }
            QMainWindow, QWidget { background: #F3F7FD; color: #1F232A; }
             .QFrame { background: #F8FAFE; border: 1px solid #DCE3EF; border-radius: 14px; }
            #navigationDrawer {
            """ + (
        f"background: rgba(248, 251, 255, {preset['light_bg']});"
        f"border: 1px solid rgba(255, 255, 255, {preset['light_border']});"
        f"border-right: 1px solid rgba(175, 192, 218, {preset['light_border_right']});"
    ) + """
            }
            QLabel { background: transparent; border: none; color: #1F232A; }
            QPushButton, QToolButton, QComboBox, QSpinBox, QDateEdit, QLineEdit {
                background: #FFFFFF; color: #1F232A; border: 1px solid #CFD8E6;
                border-radius: 12px; padding: 5px 10px;
            }
            QPushButton[role="secondary"], QToolButton[role="secondary"] {
                background: #F6F9FF;
            }
            QPushButton[role="muted"] { color: #6D7684; background: #EEF3FA; }
            QPushButton[role="primary"] {
                background: #0A65CC; color: #FFFFFF; border-color: #0A65CC; font-weight: 700;
            }
            QPushButton[role="ghost"] {
                background: transparent; border-color: transparent; padding: 6px 8px;
            }
            QPushButton:hover, QToolButton:hover, QComboBox:hover, QSpinBox:hover, QDateEdit:hover, QLineEdit:hover {
                border-color: #92A9CB;
            }
            QPushButton[role="secondary"]:hover, QToolButton[role="secondary"]:hover { background: #EAF1FD; }
            QPushButton[role="primary"]:hover { background: #1A73E8; border-color: #1A73E8; }
            QPushButton:pressed, QToolButton:pressed {
                background: #E1E9F8;
                padding-top: 6px;
                padding-bottom: 4px;
            }
            QPushButton[role="primary"]:pressed { background: #1666CF; }
            QPushButton:checked, QToolButton:checked { background: #E7EEFA; border-color: #B7C7E4; }
            QPushButton:disabled, QToolButton:disabled, QComboBox:disabled, QSpinBox:disabled, QDateEdit:disabled, QLineEdit:disabled {
                color: #96A2B3; background: #F1F4F9; border-color: #D7DEE9;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus, QPushButton:focus, QToolButton:focus {
                border: 2px solid #1A73E8;
                padding: 4px 9px;
                outline: none;
            }

            QListWidget {
                background: #F3F7FD; border: 1px solid #DCE3EF; border-radius: 12px;
            }
            QScrollArea, QStackedWidget { border: none; }
            #navigationDrawer QPushButton:checked { background: #155DB8; color: white; }
            QMenu { background: #FFFFFF; color: #1F232A; border: 1px solid #CFD8E6; }
            QMenu::item { padding: 8px 12px; border-radius: 6px; margin: 2px 6px; }
            QMenu::item:selected { background: #E7EEFA; }
            QRadioButton { color: #1F232A; spacing: 10px; }
            QRadioButton::indicator {
                width: 18px; height: 18px; border-radius: 9px;
                border: 2px solid #9AAAC2; background: #FFFFFF;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #1A73E8; background: #1A73E8;
            }
            """


def _selection_stylesheet(mode: str) -> str:
    dark = mode == "dark"
    surface, text = ("#2A303A", "#E6EAF0") if dark else ("#FFFFFF", "#1F2937")
    border, hover = ("#536278", "#39485F") if dark else ("#BBC9DD", "#EAF2FF")
    accent = "#76B2FF" if dark else "#1866C7"
    thumb = "#8294AC" if dark else "#91A6BF"
    return f"""
        QComboBox {{
            combobox-popup: 0;
            font-size: 16px; min-height: 30px; border-radius: 9px;
            padding: 5px 38px 5px 12px;
        }}
        QComboBox:focus, QComboBox:on {{
            padding: 4px 37px 4px 11px; border: 2px solid {accent};
        }}
        QComboBox::drop-down {{ width: 34px; border: none; background: transparent; }}
        QComboBox::down-arrow {{ image: none; width: 0; height: 0; }}
        QListView#selectionList {{
            font-size: 16px; background: {surface}; color: {text};
            border: 1px solid {border}; outline: none;
            selection-background-color: #155DB8; selection-color: white;
        }}
        QListView#selectionList::item {{ padding: 8px 12px; }}
        QListView#selectionList::item:hover {{ background: {hover}; color: {text}; }}
        QListView#selectionList::item:selected {{ background: #155DB8; color: white; }}
        QListView#selectionList QScrollBar:vertical {{
            width: 14px; background: {surface}; margin: 0;
        }}
        QListView#selectionList QScrollBar::handle:vertical {{
            background: {thumb}; min-height: 28px; margin: 2px 3px; border-radius: 4px;
        }}
        QListView#selectionList QScrollBar::add-line:vertical,
        QListView#selectionList QScrollBar::sub-line:vertical {{ height: 0; }}
        QListView#selectionList QScrollBar::add-page:vertical,
        QListView#selectionList QScrollBar::sub-page:vertical {{ background: transparent; }}
    """
