from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable
from urllib.error import URLError
from urllib.request import urlopen

from core.exceptions import InvalidInputError


def _valid_rates(rates: object) -> dict[str, float]:
    if not isinstance(rates, dict):
        return {}
    result = {}
    for code, amount in rates.items():
        if not isinstance(code, str) or type(amount) not in (int, float):
            continue
        try:
            value = float(amount)
        except OverflowError:
            continue
        if math.isfinite(value) and value > 0:
            result[code] = value
    return result


class CurrencyRateProvider:
    URL = "https://open.er-api.com/v6/latest/USD"

    def __init__(
        self,
        *,
        catalog: dict[str, str] | None = None,
        rates: dict[str, float] | None = None,
        cache_path: Path | None = None,
        fetcher: Callable[[], dict[str, object]] | None = None,
    ) -> None:
        self._catalog = catalog or self._load_catalog()
        self._cache_path = cache_path or (Path.home() / ".calculadora-tuxigma" / "currency_rates_cache.json")
        self._fetcher = fetcher or self._fetch_live_payload
        bundled_payload = self._load_rates_payload()
        cached_payload = self._load_cached_payload()
        rate_payload = {"base_code": "USD", "rates": rates} if rates is not None else (cached_payload or bundled_payload)
        self.base_code = str(rate_payload.get("base_code", "USD"))
        raw_rates = rate_payload.get("rates", {})
        self._rates = _valid_rates(raw_rates)
        self.updated_at = str(rate_payload.get("time_last_update_utc", "local"))

    def list_currencies(self) -> list[tuple[str, str]]:
        return sorted(self._catalog.items(), key=lambda item: item[0])

    def has_rate(self, code: str) -> bool:
        return code in self._rates

    def convert(self, value: float, from_code: str, to_code: str) -> float:
        from_rate = self._rates.get(from_code)
        to_rate = self._rates.get(to_code)
        if from_rate is None or to_rate is None or from_rate == 0:
            raise InvalidInputError("Tipo de cambio no disponible para una de las monedas seleccionadas.")
        value_in_usd = value / from_rate
        return value_in_usd * to_rate

    def refresh_from_live_feed(self) -> bool:
        try:
            payload = self._fetcher()
        except (URLError, TimeoutError, json.JSONDecodeError):
            return False

        return self.apply_payload(payload)

    def apply_payload(self, payload: dict[str, object]) -> bool:
        if not isinstance(payload, dict) or payload.get("result") != "success":
            return False
        filtered_rates = _valid_rates(payload.get("rates"))
        if not filtered_rates:
            return False

        self.base_code = str(payload.get("base_code", "USD"))
        self.updated_at = str(payload.get("time_last_update_utc", ""))
        self._rates = filtered_rates
        self._save_cache({**payload, "rates": filtered_rates})
        return True

    def _fetch_live_payload(self) -> dict[str, object]:
        with urlopen(self.URL, timeout=5) as response:
            return json.loads(response.read().decode("utf-8"))

    def _load_cached_payload(self) -> dict[str, object] | None:
        try:
            if not self._cache_path.exists():
                return None
            payload = json.loads(self._cache_path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict) or not _valid_rates(payload.get("rates")):
                return None
            return payload
        except (OSError, ValueError):
            return None

    def _save_cache(self, payload: dict[str, object]) -> None:
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._cache_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError:
            return

    def _load_catalog(self) -> dict[str, str]:
        data_path = Path(__file__).with_name("data").joinpath("currencies.json")
        return json.loads(data_path.read_text(encoding="utf-8"))

    def _load_rates_payload(self) -> dict[str, object]:
        data_path = Path(__file__).with_name("data").joinpath("currency_rates_usd.json")
        return json.loads(data_path.read_text(encoding="utf-8"))
