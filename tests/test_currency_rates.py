import json
from pathlib import Path

from core.currency_rates import CurrencyRateProvider
from core.exceptions import InvalidInputError


def test_currency_provider_converts_between_codes() -> None:
    provider = CurrencyRateProvider(
        catalog={"USD": "US Dollar", "EUR": "Euro"},
        rates={"USD": 1.0, "EUR": 0.8},
    )
    converted = provider.convert(10, "USD", "EUR")
    assert round(converted, 6) == 8


def test_currency_provider_rejects_missing_rate() -> None:
    provider = CurrencyRateProvider(
        catalog={"USD": "US Dollar", "EUR": "Euro"},
        rates={"USD": 1.0},
    )
    try:
        provider.convert(5, "USD", "EUR")
        assert False, "Expected InvalidInputError"
    except InvalidInputError:
        assert True


def test_currency_provider_uses_cached_payload_when_available(tmp_path: Path) -> None:
    cache_file = tmp_path / "rates.json"
    cache_file.write_text(
        json.dumps(
            {
                "base_code": "USD",
                "time_last_update_utc": "cached",
                "rates": {"USD": 1.0, "EUR": 0.9},
            }
        ),
        encoding="utf-8",
    )
    provider = CurrencyRateProvider(
        catalog={"USD": "US Dollar", "EUR": "Euro"},
        cache_path=cache_file,
    )
    assert provider.updated_at == "cached"
    assert round(provider.convert(10, "USD", "EUR"), 6) == 9


def test_currency_provider_rejects_corrupted_feed() -> None:
    provider = CurrencyRateProvider(
        catalog={"USD": "US Dollar", "EUR": "Euro"},
        rates={"USD": 1.0, "EUR": 0.8},
        fetcher=lambda: {"result": "success", "rates": "bad"},
    )
    assert provider.refresh_from_live_feed() is False


def test_invalid_cache_and_rates_preserve_bundled_values(tmp_path):
    path = tmp_path / "cache.json"
    for content in (b"[]", b"null", b"\xff", b'{"rates":{"USD":false}}'):
        path.write_bytes(content)
        provider = CurrencyRateProvider(cache_path=path)
        assert provider.has_rate("USD")
        assert not provider.apply_payload({"result": "success", "rates": {
            "USD": 0, "GBP": -1, "EUR": float("nan"), "JPY": float("inf"),
        }})
        assert provider.has_rate("EUR")
