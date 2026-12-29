from core.exceptions import InvalidInputError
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


def test_convert_length_metric_and_imperial() -> None:
    assert round(convert_length(1, "km", "m"), 6) == 1000
    assert round(convert_length(12, "in", "ft"), 6) == 1


def test_convert_mass_metric_and_imperial() -> None:
    assert round(convert_mass(1, "kg", "g"), 6) == 1000
    assert round(convert_mass(2.2046226218, "lb", "kg"), 6) == 1


def test_convert_temperature_between_scales() -> None:
    assert round(convert_temperature(0, "C", "F"), 6) == 32
    assert round(convert_temperature(273.15, "K", "C"), 6) == 0


def test_convert_volume_common_units() -> None:
    assert round(convert_volume(1, "l", "ml"), 6) == 1000
    assert round(convert_volume(1, "m3", "l"), 6) == 1000


def test_convert_area_common_units() -> None:
    assert round(convert_area(1, "m2", "cm2"), 6) == 10000
    assert round(convert_area(1, "ha", "m2"), 6) == 10000


def test_convert_speed_common_units() -> None:
    assert round(convert_speed(36, "km/h", "m/s"), 6) == 10
    assert round(convert_speed(1, "m/s", "km/h"), 6) == 3.6


def test_convert_energy_common_units() -> None:
    assert round(convert_energy(1, "kwh", "j"), 6) == 3600000
    assert round(convert_energy(1000, "cal", "kcal"), 6) == 1


def test_convert_time_common_units() -> None:
    assert round(convert_time(1, "h", "min"), 6) == 60
    assert round(convert_time(2, "d", "h"), 6) == 48


def test_convert_data_common_units() -> None:
    assert round(convert_data(1, "MB", "KB"), 6) == 1000
    assert round(convert_data(1, "MiB", "KiB"), 6) == 1024


def test_convert_power_common_units() -> None:
    assert round(convert_power(1, "kw", "w"), 6) == 1000
    assert round(convert_power(745.6998715822702, "w", "hp"), 6) == 1


def test_convert_pressure_common_units() -> None:
    assert round(convert_pressure(1, "bar", "kpa"), 6) == 100
    assert round(convert_pressure(1, "atm", "pa"), 6) == 101325


def test_convert_angle_common_units() -> None:
    assert round(convert_angle(180, "deg", "rad"), 6) == 3.141593
    assert round(convert_angle(0.5, "turn", "deg"), 6) == 180


def test_convert_length_rejects_unknown_unit() -> None:
    try:
        convert_length(1, "m", "unknown")
        assert False, "Expected InvalidInputError"
    except InvalidInputError:
        assert True
