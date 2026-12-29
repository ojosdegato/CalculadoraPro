"""One-way import of user data from the previous desktop application."""

from pathlib import Path

from PySide6.QtCore import QSettings

from app.config import APP_NAME


def import_previous_data() -> None:
    settings = QSettings(APP_NAME, APP_NAME)
    if settings.contains("migration/imported"):
        return

    previous = QSettings("CalculadoraPro", "CalculadoraQT6")
    for key in previous.allKeys():
        if key.startswith(("ui/", "scientific/")) and not settings.contains(key):
            settings.setValue(key, previous.value(key))

    source = Path.home() / ".calculadorapro" / "currency_rates_cache.json"
    target = Path.home() / ".tuxigma" / source.name
    try:
        if source.is_file() and not target.exists():
            data = source.read_bytes()
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as cache:
                cache.write(data)
    except OSError:
        # Keep startup usable and retry the import on the next launch.
        return
    settings.setValue("migration/imported", True)
    settings.sync()
