from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QStyle, QVBoxLayout, QWidget

from ui.combo_box import SelectionBox


def build_converter_pages(window) -> None:
    for key, units in converter_specs():
        build_converter_page(window, key, units)


def converter_specs() -> list[tuple[str, list[tuple[str, str]]]]:
    return [
        ("length", [
            ("Milímetros (mm)", "mm"),
            ("Centímetros (cm)", "cm"),
            ("Metros (m)", "m"),
            ("Kilómetros (km)", "km"),
            ("Pulgadas (in)", "in"),
            ("Pies (ft)", "ft"),
            ("Yardas (yd)", "yd"),
            ("Millas (mi)", "mi"),
        ]),
        ("weight_mass", [
            ("Miligramos (mg)", "mg"),
            ("Gramos (g)", "g"),
            ("Kilogramos (kg)", "kg"),
            ("Toneladas (t)", "t"),
            ("Onzas (oz)", "oz"),
            ("Libras (lb)", "lb"),
        ]),
        ("temperature", [
            ("Celsius (°C)", "C"),
            ("Fahrenheit (°F)", "F"),
            ("Kelvin (K)", "K"),
        ]),
        ("volume", [
            ("Mililitros (ml)", "ml"),
            ("Litros (l)", "l"),
            ("Metros cúbicos (m³)", "m3"),
            ("Centímetros cúbicos (cm³)", "cm3"),
            ("Pulgadas cúbicas (in³)", "in3"),
            ("Pies cúbicos (ft³)", "ft3"),
            ("Galones US (gal)", "gal_us"),
        ]),
        ("area", [
            ("Milímetros cuadrados (mm²)", "mm2"),
            ("Centímetros cuadrados (cm²)", "cm2"),
            ("Metros cuadrados (m²)", "m2"),
            ("Kilómetros cuadrados (km²)", "km2"),
            ("Pulgadas cuadradas (in²)", "in2"),
            ("Pies cuadrados (ft²)", "ft2"),
            ("Yardas cuadradas (yd²)", "yd2"),
            ("Hectáreas (ha)", "ha"),
            ("Acres (ac)", "ac"),
        ]),
        ("speed", [
            ("Metros por segundo (m/s)", "m/s"),
            ("Kilómetros por hora (km/h)", "km/h"),
            ("Millas por hora (mph)", "mph"),
            ("Nudos (kn)", "kn"),
            ("Pies por segundo (ft/s)", "ft/s"),
        ]),
        ("energy", [
            ("Julios (J)", "j"),
            ("Kilojulios (kJ)", "kj"),
            ("Calorías (cal)", "cal"),
            ("Kilocalorías (kcal)", "kcal"),
            ("Vatio-hora (Wh)", "wh"),
            ("Kilovatio-hora (kWh)", "kwh"),
            ("Electrón-voltio (eV)", "ev"),
        ]),
        ("time", [
            ("Milisegundos (ms)", "ms"),
            ("Segundos (s)", "s"),
            ("Minutos (min)", "min"),
            ("Horas (h)", "h"),
            ("Días (d)", "d"),
            ("Semanas (wk)", "wk"),
        ]),
        ("data", [
            ("Bits (b)", "b"),
            ("Bytes (B)", "B"),
            ("Kilobytes (KB)", "KB"),
            ("Megabytes (MB)", "MB"),
            ("Gigabytes (GB)", "GB"),
            ("Kibibytes (KiB)", "KiB"),
            ("Mebibytes (MiB)", "MiB"),
            ("Gibibytes (GiB)", "GiB"),
        ]),
        ("power", [
            ("Vatios (W)", "w"),
            ("Kilovatios (kW)", "kw"),
            ("Megavatios (MW)", "mw"),
            ("Caballo de vapor mecánico (hp)", "hp"),
            ("Caballo de vapor métrico (CV)", "cv"),
        ]),
        ("pressure", [
            ("Pascal (Pa)", "pa"),
            ("Kilopascal (kPa)", "kpa"),
            ("Bar (bar)", "bar"),
            ("Atmósfera (atm)", "atm"),
            ("PSI (psi)", "psi"),
            ("Milímetro de mercurio (mmHg)", "mmhg"),
        ]),
        ("angle", [
            ("Grados (°)", "deg"),
            ("Radianes (rad)", "rad"),
            ("Gradianes (gon)", "grad"),
            ("Vueltas (turn)", "turn"),
        ]),
    ]


_UNIT_LABELS_EN: dict[str, dict[str, str]] = {
    "length": {"mm": "Millimeters (mm)", "cm": "Centimeters (cm)", "m": "Meters (m)", "km": "Kilometers (km)", "in": "Inches (in)", "ft": "Feet (ft)", "yd": "Yards (yd)", "mi": "Miles (mi)"},
    "weight_mass": {"mg": "Milligrams (mg)", "g": "Grams (g)", "kg": "Kilograms (kg)", "t": "Tons (t)", "oz": "Ounces (oz)", "lb": "Pounds (lb)"},
    "temperature": {"C": "Celsius (°C)", "F": "Fahrenheit (°F)", "K": "Kelvin (K)"},
    "volume": {"ml": "Milliliters (ml)", "l": "Liters (l)", "m3": "Cubic meters (m³)", "cm3": "Cubic centimeters (cm³)", "in3": "Cubic inches (in³)", "ft3": "Cubic feet (ft³)", "gal_us": "US gallons (gal)"},
    "area": {"mm2": "Square millimeters (mm²)", "cm2": "Square centimeters (cm²)", "m2": "Square meters (m²)", "km2": "Square kilometers (km²)", "in2": "Square inches (in²)", "ft2": "Square feet (ft²)", "yd2": "Square yards (yd²)", "ha": "Hectares (ha)", "ac": "Acres (ac)"},
    "speed": {"m/s": "Meters per second (m/s)", "km/h": "Kilometers per hour (km/h)", "mph": "Miles per hour (mph)", "kn": "Knots (kn)", "ft/s": "Feet per second (ft/s)"},
    "energy": {"j": "Joules (J)", "kj": "Kilojoules (kJ)", "cal": "Calories (cal)", "kcal": "Kilocalories (kcal)", "wh": "Watt-hour (Wh)", "kwh": "Kilowatt-hour (kWh)", "ev": "Electron-volt (eV)"},
    "time": {"ms": "Milliseconds (ms)", "s": "Seconds (s)", "min": "Minutes (min)", "h": "Hours (h)", "d": "Days (d)", "wk": "Weeks (wk)"},
    "data": {"b": "Bits (b)", "B": "Bytes (B)", "KB": "Kilobytes (KB)", "MB": "Megabytes (MB)", "GB": "Gigabytes (GB)", "KiB": "Kibibytes (KiB)", "MiB": "Mebibytes (MiB)", "GiB": "Gibibytes (GiB)"},
    "power": {"w": "Watts (W)", "kw": "Kilowatts (kW)", "mw": "Megawatts (MW)", "hp": "Mechanical horsepower (hp)", "cv": "Metric horsepower (CV)"},
    "pressure": {"pa": "Pascal (Pa)", "kpa": "Kilopascal (kPa)", "bar": "Bar (bar)", "atm": "Atmosphere (atm)", "psi": "PSI (psi)", "mmhg": "Millimeters of mercury (mmHg)"},
    "angle": {"deg": "Degrees (°)", "rad": "Radians (rad)", "grad": "Gradians (gon)", "turn": "Turns (turn)"},
}


def _localized_unit_label(window, converter_key: str, unit: str, fallback_label: str) -> str:
    if window._i18n.language != "en":
        return fallback_label
    return _UNIT_LABELS_EN.get(converter_key, {}).get(unit, fallback_label)


def refresh_converter_unit_labels(window) -> None:
    for key, controls in window._converter_widgets.items():
        if key == "currency":
            continue
        units = controls.get("unit_options")
        from_combo = controls.get("from")
        to_combo = controls.get("to")
        if not isinstance(units, list) or not isinstance(from_combo, QComboBox) or not isinstance(to_combo, QComboBox):
            continue
        for index, (fallback_label, unit) in enumerate(units):
            label = _localized_unit_label(window, key, unit, fallback_label)
            from_combo.setItemText(index, label)
            to_combo.setItemText(index, label)


def build_currency_page(window) -> None:
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setSpacing(16)

    title_label = QLabel(window.t("converter.currency.title"))
    title_label.setWordWrap(True)
    title_label.setStyleSheet("font-size: 25px; font-weight: 700;")
    layout.addWidget(title_label)

    card = QFrame()
    card_layout = QVBoxLayout(card)
    card_layout.setSpacing(14)

    input_row = QVBoxLayout()
    value_label = QLabel(window.t("converter.input"))
    value_label.setStyleSheet("font-size: 17px;")
    input_row.addWidget(value_label)
    value_input = QLineEdit("1")
    value_input.setStyleSheet("font-size: 20px; min-height: 28px;")
    input_row.addWidget(value_input)
    card_layout.addLayout(input_row)

    from_row = QVBoxLayout()
    from_label = QLabel(window.t("converter.from"))
    from_label.setStyleSheet("font-size: 16px;")
    from_row.addWidget(from_label)
    from_combo = SelectionBox()
    currencies = window._currency_rates.list_currencies()
    for code, name in currencies:
        from_combo.addItem(f"{code} - {name}", code)
    default_from = from_combo.findData("EUR")
    if default_from >= 0:
        from_combo.setCurrentIndex(default_from)
    from_label.setBuddy(from_combo)
    from_row.addWidget(from_combo)
    card_layout.addLayout(from_row)

    to_row = QVBoxLayout()
    to_label = QLabel(window.t("converter.to"))
    to_label.setStyleSheet("font-size: 16px;")
    to_row.addWidget(to_label)
    to_combo = SelectionBox()
    for code, name in currencies:
        to_combo.addItem(f"{code} - {name}", code)
    default_to = to_combo.findData("USD")
    if default_to >= 0:
        to_combo.setCurrentIndex(default_to)
    to_label.setBuddy(to_combo)
    to_row.addWidget(to_combo)
    card_layout.addLayout(to_row)

    actions = QHBoxLayout()
    swap_button = QPushButton(window.t("converter.swap"))
    swap_button.setProperty("role", "secondary")
    swap_button.setStyleSheet("font-size: 14px; min-height: 28px;")
    window._set_button_icon(swap_button, "view-refresh", QStyle.StandardPixmap.SP_BrowserReload)
    actions.addWidget(swap_button)

    refresh_button = QPushButton(window.t("converter.refresh_rates"))
    refresh_button.setProperty("role", "primary")
    refresh_button.setStyleSheet("font-size: 14px; min-height: 28px;")
    window._set_button_icon(refresh_button, "view-refresh", QStyle.StandardPixmap.SP_BrowserReload)
    refresh_button.clicked.connect(window._refresh_currency_rates_live)
    actions.addWidget(refresh_button)
    actions.addStretch(1)
    card_layout.addLayout(actions)

    result_title = QLabel(window.t("converter.result"))
    result_title.setStyleSheet("font-size: 17px;")
    card_layout.addWidget(result_title)
    result_label = QLabel("")
    result_label.setWordWrap(True)
    result_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    result_label.setStyleSheet("font-size: 24px; font-weight: 700;")
    card_layout.addWidget(result_label)

    status_label = QLabel("")
    status_label.setStyleSheet("font-size: 14px;")
    status_label.setWordWrap(True)
    card_layout.addWidget(status_label)
    layout.addWidget(card)
    layout.addStretch(1)

    window._converter_widgets["currency"] = {
        "title_label": title_label,
        "input_label": value_label,
        "from_label": from_label,
        "to_label": to_label,
        "result_title": result_title,
        "swap_button": swap_button,
        "refresh_button": refresh_button,
        "input": value_input,
        "from": from_combo,
        "to": to_combo,
        "result": result_label,
        "status": status_label,
    }

    value_input.textChanged.connect(lambda _text, converter_key="currency": window._refresh_converter_result(converter_key))
    from_combo.currentIndexChanged.connect(lambda _idx, converter_key="currency": window._refresh_converter_result(converter_key))
    to_combo.currentIndexChanged.connect(lambda _idx, converter_key="currency": window._refresh_converter_result(converter_key))
    swap_button.clicked.connect(lambda _checked=False, converter_key="currency": window._swap_converter_units(converter_key))

    window.pages.addWidget(page)


def build_converter_page(window, key: str, units: list[tuple[str, str]]) -> None:
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setSpacing(16)

    title_label = QLabel(window.t("converter.title", title=window.page_title_for(key)))
    title_label.setWordWrap(True)
    title_label.setStyleSheet("font-size: 25px; font-weight: 700;")
    layout.addWidget(title_label)

    card = QFrame()
    card_layout = QVBoxLayout(card)
    card_layout.setSpacing(14)

    input_row = QVBoxLayout()
    value_label = QLabel(window.t("converter.input"))
    value_label.setStyleSheet("font-size: 17px;")
    input_row.addWidget(value_label)
    value_input = QLineEdit("1")
    value_input.setStyleSheet("font-size: 20px; min-height: 28px;")
    input_row.addWidget(value_input)
    card_layout.addLayout(input_row)

    from_row = QVBoxLayout()
    from_label = QLabel(window.t("converter.from"))
    from_label.setStyleSheet("font-size: 16px;")
    from_row.addWidget(from_label)
    from_combo = SelectionBox()
    for label, unit in units:
        from_combo.addItem(_localized_unit_label(window, key, unit, label), unit)
    from_label.setBuddy(from_combo)
    from_row.addWidget(from_combo)
    card_layout.addLayout(from_row)

    to_row = QVBoxLayout()
    to_label = QLabel(window.t("converter.to"))
    to_label.setStyleSheet("font-size: 16px;")
    to_row.addWidget(to_label)
    to_combo = SelectionBox()
    for label, unit in units:
        to_combo.addItem(_localized_unit_label(window, key, unit, label), unit)
    if to_combo.count() > 1:
        to_combo.setCurrentIndex(1)
    to_label.setBuddy(to_combo)
    to_row.addWidget(to_combo)
    card_layout.addLayout(to_row)

    action_row = QHBoxLayout()
    swap_button = QPushButton(window.t("converter.swap"))
    swap_button.setProperty("role", "secondary")
    swap_button.setStyleSheet("font-size: 14px; min-height: 28px;")
    window._set_button_icon(swap_button, "view-refresh", QStyle.StandardPixmap.SP_BrowserReload)
    action_row.addWidget(swap_button)
    action_row.addStretch(1)
    card_layout.addLayout(action_row)

    result_title = QLabel(window.t("converter.result"))
    result_title.setStyleSheet("font-size: 17px;")
    card_layout.addWidget(result_title)
    result_label = QLabel("")
    result_label.setWordWrap(True)
    result_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    result_label.setStyleSheet("font-size: 24px; font-weight: 700;")
    card_layout.addWidget(result_label)

    layout.addWidget(card)
    layout.addStretch(1)
    window.pages.addWidget(page)

    window._converter_widgets[key] = {
        "title_label": title_label,
        "input_label": value_label,
        "from_label": from_label,
        "to_label": to_label,
        "result_title": result_title,
        "swap_button": swap_button,
        "input": value_input,
        "from": from_combo,
        "to": to_combo,
        "result": result_label,
        "unit_options": units,
    }
    value_input.textChanged.connect(lambda _text, converter_key=key: window._refresh_converter_result(converter_key))
    from_combo.currentIndexChanged.connect(lambda _idx, converter_key=key: window._refresh_converter_result(converter_key))
    to_combo.currentIndexChanged.connect(lambda _idx, converter_key=key: window._refresh_converter_result(converter_key))
    swap_button.clicked.connect(lambda _checked=False, converter_key=key: window._swap_converter_units(converter_key))
