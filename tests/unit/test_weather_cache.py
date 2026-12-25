"""Unit tests for weather data caching and expiration."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from src.api import OpenMeteoWX as wx_module
from src.api.OpenMeteoWX import OpenMeteoWX
from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast


@pytest.fixture
def client():
    return OpenMeteoWX(long=-81.69, lat=41.50)


@pytest.fixture
def clock(monkeypatch):
    """Simulate the passage of time without actually waiting."""
    clock = Mock(return_value=1000.0)

    monkeypatch.setattr(
        wx_module,
        "time",
        SimpleNamespace(monotonic=clock)
    )

    return clock


def mock_response(data):
    response = Mock()
    response.json.return_value = data
    return response


def test_first_request_populates_cache(
    monkeypatch, client, clock
):
    data = {"current": {"temperature_2m": 42.5}}

    get = Mock(return_value=mock_response(data))
    monkeypatch.setattr(requests, "get", get)

    assert client.weatherDataCache is None
    assert client.lastRequestTime is None

    result = client.requestWeatherData()

    assert result == data
    assert client.weatherDataCache == data
    assert client.lastRequestTime == 1000.0

    get.assert_called_once()


@pytest.mark.parametrize(
    "elapsed_time, expected_requests",
    [
        (0, 1),
        (899, 1),
        (900, 2),
        (901, 2),
    ],
)
def test_cache_expiration(
    monkeypatch,
    client,
    clock,
    elapsed_time,
    expected_requests
):
    original_data = {"current": {"temperature_2m": 42.5}}
    updated_data = {"current": {"temperature_2m": 45.0}}

    get = Mock(
        side_effect=[
            mock_response(original_data),
            mock_response(updated_data)
        ]
    )

    monkeypatch.setattr(requests, "get", get)

    client.requestWeatherData()

    # Simulate elapsed time.
    clock.return_value = 1000.0 + elapsed_time

    result = client.requestWeatherData()

    assert get.call_count == expected_requests

    if elapsed_time < client.cacheTTL:
        assert result == original_data
        assert client.lastRequestTime == 1000.0
    else:
        assert result == updated_data
        assert client.weatherDataCache == updated_data
        assert client.lastRequestTime == 1000.0 + elapsed_time


def test_all_forecast_methods_share_cache(
    monkeypatch, client, clock
):
    data = {
        "current": {
            "time": "2026-12-25T08:00",
            "temperature_2m": 42.5,
            "apparent_temperature": 36.2,
            "precipitation_probability": 20,
            "pressure_msl": 1015.2,
            "weather_code": 3,
            "wind_speed_10m": 12.0,
            "wind_direction_10m": 180,
            "wind_gusts_10m": 18.0,
        },
        "hourly": {
            "time": ["2026-12-25T08:00"],
            "temperature_2m": [42.5],
            "apparent_temperature": [36.2],
            "precipitation_probability": [20],
            "pressure_msl": [1015.2],
            "weather_code": [3],
            "wind_speed_10m": [12.0],
            "wind_direction_10m": [180],
            "wind_gusts_10m": [18.0],
        },
        "daily": {
            "time": [
                f"2026-12-{day}" for day in range(25, 32)
            ],
            "weather_code": [3] * 7,
            "temperature_2m_max": [55.0] * 7,
            "temperature_2m_min": [35.0] * 7,
            "apparent_temperature_max": [51.0] * 7,
            "apparent_temperature_min": [29.0] * 7,
            "precipitation_probability_mean": [20] * 7,
            "pressure_msl_mean": [1015.2] * 7,
            "wind_speed_10m_max": [12.0] * 7,
            "wind_gusts_10m_max": [18.0] * 7,
            "wind_direction_10m_dominant": [180] * 7,
        },
    }

    get = Mock(return_value=mock_response(data))
    monkeypatch.setattr(requests, "get", get)

    current = client.grabCurrentWeatherData()
    hourly = client.grabHourlyWeatherData()
    daily = client.grabSevenDayForecast()

    assert isinstance(current, CurrentWeather)

    assert len(hourly) == 1
    assert isinstance(hourly[0], HourlyForecast)

    assert len(daily) == 7
    assert all(
        isinstance(day, SevenDayForecast)
        for day in daily
    )

    assert current.temperature == 42.5
    assert hourly[0].temperature == 42.5
    assert daily[0].maxTemperature == 55.0

    # All three forecast methods should share one API request.
    get.assert_called_once()


def test_different_locations_have_independent_caches(
    monkeypatch, clock
):
    cleveland = OpenMeteoWX(
        long=-81.69,
        lat=41.50
    )

    san_antonio = OpenMeteoWX(
        long=-98.49,
        lat=29.42
    )

    cleveland_data = {
        "current": {"temperature_2m": 35.0}
    }

    san_antonio_data = {
        "current": {"temperature_2m": 70.0}
    }

    get = Mock(
        side_effect=[
            mock_response(cleveland_data),
            mock_response(san_antonio_data)
        ]
    )

    monkeypatch.setattr(requests, "get", get)

    assert cleveland.requestWeatherData() == cleveland_data
    assert san_antonio.requestWeatherData() == san_antonio_data

    assert cleveland.weatherDataCache == cleveland_data
    assert san_antonio.weatherDataCache == san_antonio_data

    # Both locations should now use their own cached responses.
    assert cleveland.requestWeatherData() == cleveland_data
    assert san_antonio.requestWeatherData() == san_antonio_data

    assert get.call_count == 2


def test_failed_first_request_does_not_populate_cache(
    monkeypatch, client, clock
):
    get = Mock(
        side_effect=requests.exceptions.ConnectionError()
    )

    monkeypatch.setattr(requests, "get", get)

    with pytest.raises(
        WeatherAPIError,
        match="Internet connection error"
    ):
        client.requestWeatherData()

    assert client.weatherDataCache is None
    assert client.lastRequestTime is None


def test_failed_refresh_preserves_previous_cache(
    monkeypatch, client, clock
):
    original_data = {
        "current": {"temperature_2m": 42.5}
    }

    updated_data = {
        "current": {"temperature_2m": 45.0}
    }

    get = Mock(
        side_effect=[
            mock_response(original_data),
            requests.exceptions.Timeout(),
            mock_response(updated_data)
        ]
    )

    monkeypatch.setattr(requests, "get", get)

    client.requestWeatherData()

    original_request_time = client.lastRequestTime

    # Expire the cache.
    clock.return_value = 1000.0 + client.cacheTTL

    with pytest.raises(
        WeatherAPIError,
        match="Request took too long to receive"
    ):
        client.requestWeatherData()

    # The unsuccessful request should not overwrite the cache.
    assert client.weatherDataCache == original_data
    assert client.lastRequestTime == original_request_time

    # A subsequent request should try refreshing again.
    result = client.requestWeatherData()

    assert result == updated_data
    assert client.weatherDataCache == updated_data
    assert client.lastRequestTime == 1000.0 + client.cacheTTL

    assert get.call_count == 3