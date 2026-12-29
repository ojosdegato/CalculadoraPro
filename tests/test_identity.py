from pathlib import Path

from PySide6.QtCore import QSettings

from app import migration
from app.config import APP_ICON, AppConfig
from core.currency_rates import CurrencyRateProvider
from ui.i18n import I18N


def test_calculadora_tuxigma_identity():
    assert AppConfig().app_name == AppConfig().organization == "Calculadora Tuxigma"
    assert APP_ICON.name == "calculadora-tuxigma.png" and APP_ICON.is_file()
    for language in ("es", "en"):
        labels = I18N(language)
        assert labels.t("app.title") == labels.t("settings.about.app") == "Calculadora Tuxigma"


def test_first_launch_preserves_existing_preferences_and_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    def settings(org, name):
        return QSettings(str(tmp_path / f"{org}-{name}.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(migration, "QSettings", settings)
    previous = settings("CalculadoraPro", "CalculadoraQT6")
    previous.setValue("ui/language", "en")
    previous.setValue("ui/theme", "dark")
    previous.setValue("scientific/precision", "16")
    current = settings("Calculadora Tuxigma", "Calculadora Tuxigma")
    current.setValue("ui/theme", "light")
    source = tmp_path / ".calculadorapro" / "currency_rates_cache.json"
    source.parent.mkdir()
    source.write_text('{"rates":{"USD":1,"EUR":0.8}}')
    migration.import_previous_data()
    assert current.value("ui/theme") == "light"
    assert current.value("ui/language") == "en"
    assert current.value("scientific/precision") == "16"
    assert CurrencyRateProvider().convert(10, "USD", "EUR") == 8
    current.remove("ui/language")
    migration.import_previous_data()
    assert not current.contains("ui/language")
    assert source.exists()


def test_import_from_tuxigma(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    def settings(org, name):
        return QSettings(str(tmp_path / f"{org}-{name}.ini"), QSettings.Format.IniFormat)

    monkeypatch.setattr(migration, "QSettings", settings)
    settings("Tuxigma", "Tuxigma").setValue("ui/theme", "dark")
    source = tmp_path / ".tuxigma" / "currency_rates_cache.json"
    source.parent.mkdir()
    source.write_text('{"rates":{"USD":1,"EUR":0.8}}')
    migration.import_previous_data()
    assert settings("Calculadora Tuxigma", "Calculadora Tuxigma").value("ui/theme") == "dark"
    assert (tmp_path / ".calculadora-tuxigma" / source.name).read_bytes() == source.read_bytes()
