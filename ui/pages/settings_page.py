from __future__ import annotations

from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QRadioButton, QVBoxLayout, QWidget

from ui.combo_box import SelectionBox


def build_settings_page(window) -> None:
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setSpacing(18)

    appearance_title = QLabel(window.t("settings.appearance"))
    window.settings_appearance_title = appearance_title
    appearance_title.setStyleSheet("font-size: 19px; font-weight: 600;")
    layout.addWidget(appearance_title)

    appearance_card = QFrame()
    appearance_card.setStyleSheet("QFrame { border-radius: 12px; }")
    appearance_layout = QVBoxLayout(appearance_card)
    appearance_layout.setSpacing(10)

    appearance_header = QHBoxLayout()
    appearance_label = QLabel(window.t("settings.theme_title"))
    window.settings_theme_title = appearance_label
    appearance_label.setStyleSheet("font-size: 22px; font-weight: 500;")
    appearance_header.addWidget(appearance_label)
    appearance_header.addStretch(1)
    window.appearance_expand_button = QPushButton("▾")
    window.appearance_expand_button.setFixedWidth(48)
    window.appearance_expand_button.setProperty("role", "ghost")
    window.appearance_expand_button.clicked.connect(window._toggle_appearance_section)
    appearance_header.addWidget(window.appearance_expand_button)
    appearance_layout.addLayout(appearance_header)

    appearance_desc = QLabel(window.t("settings.theme_desc"))
    window.settings_theme_desc = appearance_desc
    appearance_desc.setStyleSheet("font-size: 16px;")
    appearance_layout.addWidget(appearance_desc)

    window.appearance_content = QWidget()
    appearance_content_layout = QVBoxLayout(window.appearance_content)
    appearance_content_layout.setContentsMargins(0, 0, 0, 0)
    appearance_content_layout.setSpacing(10)

    window.theme_button_group = QButtonGroup(window)
    window.theme_light_radio = QRadioButton(window.t("settings.theme.light"))
    window.theme_dark_radio = QRadioButton(window.t("settings.theme.dark"))
    window.theme_system_radio = QRadioButton(window.t("settings.theme.system"))
    for radio, mode in (
        (window.theme_light_radio, "light"),
        (window.theme_dark_radio, "dark"),
        (window.theme_system_radio, "system"),
    ):
        radio.setStyleSheet("font-size: 16px;")
        window.theme_button_group.addButton(radio)
        appearance_content_layout.addWidget(radio)
        radio.toggled.connect(lambda checked, selected_mode=mode: window._on_theme_radio_toggled(selected_mode, checked))
    appearance_layout.addWidget(window.appearance_content)
    layout.addWidget(appearance_card)

    language_title = QLabel(window.t("settings.language"))
    window.settings_language_title = language_title
    language_title.setStyleSheet("font-size: 19px; font-weight: 600;")
    layout.addWidget(language_title)
    window.language_selector = SelectionBox()
    language_title.setBuddy(window.language_selector)
    for code, label in window._i18n.language_options():
        window.language_selector.addItem(label, code)
    window.language_selector.currentIndexChanged.connect(window._on_language_changed)
    layout.addWidget(window.language_selector)
    language_desc = QLabel(window.t("settings.language_desc"))
    window.settings_language_desc = language_desc
    language_desc.setStyleSheet("font-size: 14px;")
    layout.addWidget(language_desc)

    drawer_title = QLabel(window.t("settings.drawer"))
    window.settings_drawer_title = drawer_title
    drawer_title.setStyleSheet("font-size: 19px; font-weight: 600;")
    layout.addWidget(drawer_title)

    window.drawer_opacity_selector = SelectionBox()
    drawer_title.setBuddy(window.drawer_opacity_selector)
    window.drawer_opacity_selector.addItem(window.t("settings.drawer.glass"), "glass")
    window.drawer_opacity_selector.addItem(window.t("settings.drawer.solid"), "solid")
    window.drawer_opacity_selector.currentIndexChanged.connect(window._on_drawer_opacity_changed)
    layout.addWidget(window.drawer_opacity_selector)

    drawer_note = QLabel(window.t("settings.drawer.note"))
    window.settings_drawer_note = drawer_note
    drawer_note.setStyleSheet("font-size: 14px;")
    layout.addWidget(drawer_note)

    about_title = QLabel(window.t("settings.about"))
    window.settings_about_title = about_title
    about_title.setStyleSheet("font-size: 19px; font-weight: 600;")
    layout.addWidget(about_title)

    about_card = QFrame()
    about_layout = QVBoxLayout(about_card)
    about_layout.setSpacing(8)

    about_header = QHBoxLayout()
    about_name = QLabel(window.t("settings.about.app"))
    window.settings_about_name = about_name
    about_name.setStyleSheet("font-size: 22px; font-weight: 500;")
    about_header.addWidget(about_name)
    about_header.addStretch(1)
    window.about_expand_button = QPushButton("▾")
    window.about_expand_button.setFixedWidth(48)
    window.about_expand_button.setProperty("role", "ghost")
    window.about_expand_button.clicked.connect(window._toggle_about_section)
    about_header.addWidget(window.about_expand_button)
    about_layout.addLayout(about_header)

    window.about_content = QWidget()
    about_content_layout = QVBoxLayout(window.about_content)
    about_content_layout.setContentsMargins(0, 0, 0, 0)
    about_content_layout.setSpacing(8)
    window._about_labels = []
    for key in (
        "settings.about.app",
        "settings.about.site",
        "settings.about.license",
        "settings.about.version",
        "settings.about.author",
        "settings.about.email",
    ):
        label = QLabel(window.t(key))
        label.setStyleSheet("font-size: 17px;")
        about_content_layout.addWidget(label)
        window._about_labels.append((label, key))
    about_layout.addWidget(window.about_content)
    layout.addWidget(about_card)

    window._set_settings_section_state(appearance_expanded=True, about_expanded=True)

    for label in page.findChildren(QLabel):
        label.setWordWrap(True)
    layout.addStretch(1)
    window.pages.addWidget(page)
