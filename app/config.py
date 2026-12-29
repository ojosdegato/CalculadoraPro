from dataclasses import dataclass
from pathlib import Path

APP_NAME = "Calculadora Tuxigma"
APP_ICON = Path(__file__).with_name("assets") / "calculadora-tuxigma.png"


@dataclass(frozen=True)
class AppConfig:
    app_name: str = APP_NAME
    organization: str = APP_NAME
