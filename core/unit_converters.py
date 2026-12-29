from __future__ import annotations

from core.exceptions import InvalidInputError

LENGTH_TO_METERS: dict[str, float] = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "yd": 0.9144,
    "mi": 1609.344,
}

MASS_TO_KILOGRAMS: dict[str, float] = {
    "mg": 0.000001,
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "oz": 0.028349523125,
    "lb": 0.45359237,
}

VOLUME_TO_CUBIC_METERS: dict[str, float] = {
    "ml": 0.000001,
    "l": 0.001,
    "m3": 1.0,
    "cm3": 0.000001,
    "in3": 0.000016387064,
    "ft3": 0.028316846592,
    "gal_us": 0.003785411784,
}

AREA_TO_SQUARE_METERS: dict[str, float] = {
    "mm2": 0.000001,
    "cm2": 0.0001,
    "m2": 1.0,
    "km2": 1000000.0,
    "in2": 0.00064516,
    "ft2": 0.09290304,
    "yd2": 0.83612736,
    "ha": 10000.0,
    "ac": 4046.8564224,
}

SPEED_TO_METERS_PER_SECOND: dict[str, float] = {
    "m/s": 1.0,
    "km/h": 0.2777777777777778,
    "mph": 0.44704,
    "kn": 0.5144444444444445,
    "ft/s": 0.3048,
}

ENERGY_TO_JOULES: dict[str, float] = {
    "j": 1.0,
    "kj": 1000.0,
    "cal": 4.184,
    "kcal": 4184.0,
    "wh": 3600.0,
    "kwh": 3600000.0,
    "ev": 1.602176634e-19,
}

TIME_TO_SECONDS: dict[str, float] = {
    "ms": 0.001,
    "s": 1.0,
    "min": 60.0,
    "h": 3600.0,
    "d": 86400.0,
    "wk": 604800.0,
}

DATA_TO_BYTES: dict[str, float] = {
    "b": 1 / 8,
    "B": 1.0,
    "KB": 1000.0,
    "MB": 1000000.0,
    "GB": 1000000000.0,
    "KiB": 1024.0,
    "MiB": 1048576.0,
    "GiB": 1073741824.0,
}

POWER_TO_WATTS: dict[str, float] = {
    "w": 1.0,
    "kw": 1000.0,
    "mw": 1000000.0,
    "hp": 745.6998715822702,
    "cv": 735.49875,
}

PRESSURE_TO_PASCALS: dict[str, float] = {
    "pa": 1.0,
    "kpa": 1000.0,
    "bar": 100000.0,
    "atm": 101325.0,
    "psi": 6894.757293168,
    "mmhg": 133.322387415,
}

ANGLE_TO_DEGREES: dict[str, float] = {
    "deg": 1.0,
    "rad": 57.29577951308232,
    "grad": 0.9,
    "turn": 360.0,
}


def convert_length(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in LENGTH_TO_METERS or to_unit not in LENGTH_TO_METERS:
        raise InvalidInputError("Unidad de longitud no válida.")
    value_meters = value * LENGTH_TO_METERS[from_unit]
    return value_meters / LENGTH_TO_METERS[to_unit]


def convert_mass(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in MASS_TO_KILOGRAMS or to_unit not in MASS_TO_KILOGRAMS:
        raise InvalidInputError("Unidad de masa no válida.")
    value_kg = value * MASS_TO_KILOGRAMS[from_unit]
    return value_kg / MASS_TO_KILOGRAMS[to_unit]


def convert_volume(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in VOLUME_TO_CUBIC_METERS or to_unit not in VOLUME_TO_CUBIC_METERS:
        raise InvalidInputError("Unidad de volumen no válida.")
    value_m3 = value * VOLUME_TO_CUBIC_METERS[from_unit]
    return value_m3 / VOLUME_TO_CUBIC_METERS[to_unit]


def convert_area(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in AREA_TO_SQUARE_METERS or to_unit not in AREA_TO_SQUARE_METERS:
        raise InvalidInputError("Unidad de área no válida.")
    value_m2 = value * AREA_TO_SQUARE_METERS[from_unit]
    return value_m2 / AREA_TO_SQUARE_METERS[to_unit]


def convert_speed(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in SPEED_TO_METERS_PER_SECOND or to_unit not in SPEED_TO_METERS_PER_SECOND:
        raise InvalidInputError("Unidad de velocidad no válida.")
    value_ms = value * SPEED_TO_METERS_PER_SECOND[from_unit]
    return value_ms / SPEED_TO_METERS_PER_SECOND[to_unit]


def convert_energy(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in ENERGY_TO_JOULES or to_unit not in ENERGY_TO_JOULES:
        raise InvalidInputError("Unidad de energía no válida.")
    value_j = value * ENERGY_TO_JOULES[from_unit]
    return value_j / ENERGY_TO_JOULES[to_unit]


def convert_time(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in TIME_TO_SECONDS or to_unit not in TIME_TO_SECONDS:
        raise InvalidInputError("Unidad de tiempo no válida.")
    value_s = value * TIME_TO_SECONDS[from_unit]
    return value_s / TIME_TO_SECONDS[to_unit]


def convert_data(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in DATA_TO_BYTES or to_unit not in DATA_TO_BYTES:
        raise InvalidInputError("Unidad de datos no válida.")
    value_b = value * DATA_TO_BYTES[from_unit]
    return value_b / DATA_TO_BYTES[to_unit]


def convert_power(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in POWER_TO_WATTS or to_unit not in POWER_TO_WATTS:
        raise InvalidInputError("Unidad de potencia no válida.")
    value_w = value * POWER_TO_WATTS[from_unit]
    return value_w / POWER_TO_WATTS[to_unit]


def convert_pressure(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in PRESSURE_TO_PASCALS or to_unit not in PRESSURE_TO_PASCALS:
        raise InvalidInputError("Unidad de presión no válida.")
    value_pa = value * PRESSURE_TO_PASCALS[from_unit]
    return value_pa / PRESSURE_TO_PASCALS[to_unit]


def convert_angle(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in ANGLE_TO_DEGREES or to_unit not in ANGLE_TO_DEGREES:
        raise InvalidInputError("Unidad de ángulo no válida.")
    value_deg = value * ANGLE_TO_DEGREES[from_unit]
    return value_deg / ANGLE_TO_DEGREES[to_unit]


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    if from_unit not in {"C", "F", "K"} or to_unit not in {"C", "F", "K"}:
        raise InvalidInputError("Unidad de temperatura no válida.")

    if from_unit == "C":
        celsius = value
    elif from_unit == "F":
        celsius = (value - 32.0) * (5.0 / 9.0)
    else:
        celsius = value - 273.15

    if to_unit == "C":
        return celsius
    if to_unit == "F":
        return celsius * (9.0 / 5.0) + 32.0
    return celsius + 273.15
