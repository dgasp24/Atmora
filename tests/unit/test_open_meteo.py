"""Initial unit tests for Open-Meteo's weather parsers.

The API response is simulated so these tests do not need internet access.
"""

import pytest

from src.api.OpenMeteoWX import OpenMeteoWX
from src.exceptions.WeatherAPIError import WeatherAPIError
from unittest.mock import Mock

import requests
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast


@pytest.fixture
def weather_client(monkeypatch):
    """Replace the real API request with predictable test data."""
    data = {
        "current": {
            "time": "2026-12-21T08:00",
            "temperature_2m": 42.5,
            "apparent_temperature": 36.2,
            "precipitation_probability": 20,
            "precipitation": 0.01,
            "pressure_msl": 1015.2,
            "weather_code": 3,
            "wind_speed_10m": 12.0,
            "wind_direction_10m": 180,
            "wind_gusts_10m": 18.0,
        },
        "hourly": {
            "time": ["2026-12-21T08:00", "2026-12-21T09:00"],
            "temperature_2m": [42.5, 45.1],
            "apparent_temperature": [36.2, 39.4],
            "precipitation_probability": [20, 30],
            "precipitation": [0.01, 0.02],
            "pressure_msl": [1015.2, 1016.3],
            "weather_code": [3, 61],
            "wind_speed_10m": [12.0, 13.0],
            "wind_direction_10m": [180, 190],
            "wind_gusts_10m": [18.0, 21.0],
        },
        "daily": {
            "time": [f"2026-12-{day}" for day in range(21, 28)],
            "weather_code": [3, 2, 0, 61, 3, 2, 0],
            "temperature_2m_max": [55, 56, 57, 58, 59, 60, 61],
            "temperature_2m_min": [35, 36, 37, 38, 39, 40, 41],
            "apparent_temperature_max": [51, 52, 53, 54, 55, 56, 57],
            "apparent_temperature_min": [29, 30, 31, 32, 33, 34, 35],
            "precipitation_probability_mean": [20, 10, 0, 60, 30, 10, 5],
            "pressure_msl_mean": [1015, 1016, 1017, 1018, 1019, 1020, 1021],
            "wind_speed_10m_max": [12, 13, 14, 15, 16, 17, 18],
            "wind_gusts_10m_max": [20, 21, 22, 23, 24, 25, 26],
            "wind_direction_10m_dominant": [180, 190, 200, 210, 220, 230, 240],
        },
    }
    client = OpenMeteoWX(long=-81.69, lat=41.50)
    monkeypatch.setattr(client, "requestWeatherData", lambda: data)
    return client


def test_current_weather_parsing(weather_client):
    weather = weather_client.grabCurrentWeatherData()

    assert isinstance(weather, CurrentWeather)
    # Dataclasses compare all their attributes by value.
    assert weather == CurrentWeather(
        time="2026-12-21T08:00",
        temperature=42.5,
        apparent_temperature=36.2,
        precipitation=20,
        pressure=1015.2,
        weatherCode=3,
        windSpeed=12.0,
        windDirection=180,
        windGustSpeed=18.0,
    )


def test_hourly_forecast_parsing(weather_client):
    forecasts = weather_client.grabHourlyWeatherData()

    assert len(forecasts) == 2
    assert all(isinstance(hour, HourlyForecast) for hour in forecasts)
    assert forecasts == [
        HourlyForecast("2026-12-21T08:00", 42.5, 36.2, 20, 1015.2, 3, 12, 180, 18),
        HourlyForecast("2026-12-21T09:00", 45.1, 39.4, 30, 1016.3, 61, 13, 190, 21),
    ]


def test_seven_day_forecast_parsing(weather_client):
    forecasts = weather_client.grabSevenDayForecast()

    assert len(forecasts) == 7
    assert all(isinstance(day, SevenDayForecast) for day in forecasts)
    assert [day.getDay() for day in forecasts] == [
        "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24",
        "2026-12-25", "2026-12-26", "2026-12-27",
    ]
    assert forecasts == [
        SevenDayForecast("2026-12-21", 3, 55, 35, 51, 29, 20, 1015, 12, 20, 180),
        SevenDayForecast("2026-12-22", 2, 56, 36, 52, 30, 10, 1016, 13, 21, 190),
        SevenDayForecast("2026-12-23", 0, 57, 37, 53, 31, 0, 1017, 14, 22, 200),
        SevenDayForecast("2026-12-24", 61, 58, 38, 54, 32, 60, 1018, 15, 23, 210),
        SevenDayForecast("2026-12-25", 3, 59, 39, 55, 33, 30, 1019, 16, 24, 220),
        SevenDayForecast("2026-12-26", 2, 60, 40, 56, 34, 10, 1020, 17, 25, 230),
        SevenDayForecast("2026-12-27", 0, 61, 41, 57, 35, 5, 1021, 18, 26, 240),
    ]


def test_repeated_hourly_parsing_does_not_duplicate_forecasts(weather_client):
    first = weather_client.grabHourlyWeatherData()
    second = weather_client.grabHourlyWeatherData()

    assert len(first) == len(second) == 2
    assert first == second
    assert first is not second


@pytest.mark.parametrize("lat, lon", [(41.50, -81.69), (29.42, -98.49)])
def test_request_uses_selected_coordinates(monkeypatch, lat, lon):
    """Regression test for the previously hardcoded San Antonio coordinates."""
    response = Mock()
    response.json.return_value = {"current": {}}
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)

    client = OpenMeteoWX(long=lon, lat=lat)
    assert client.requestWeatherData() == {"current": {}}

    get.assert_called_once()
    args, kwargs = get.call_args
    assert args[0] == "https://api.open-meteo.com/v1/forecast"
    assert kwargs["params"]["latitude"] == lat
    assert kwargs["params"]["longitude"] == lon
    assert kwargs["params"]["timezone"] == "auto"
    assert kwargs["params"]["temperature_unit"] == "fahrenheit"
    assert kwargs["params"]["wind_speed_unit"] == "mph"
    assert kwargs["params"]["precipitation_unit"] == "inch"
    assert kwargs["timeout"] == 5
    response.raise_for_status.assert_called_once()


@pytest.mark.parametrize(
    "error_type, message",
    [
        (requests.exceptions.HTTPError, "Weather API returned an unsuccessful response."),
        (requests.exceptions.Timeout, "Request took too long to receive"),
        (requests.exceptions.ConnectionError, "Internet connection error"),
        (requests.exceptions.RequestException, "Unexpected Error"),
    ],
)
def test_weather_request_wraps_requests_errors(monkeypatch, error_type, message):
    original = error_type("simulated error")
    response = Mock()
    get = Mock(return_value=response)
    if error_type is requests.exceptions.HTTPError:
        response.raise_for_status.side_effect = original
    else:
        get.side_effect = original
    monkeypatch.setattr(requests, "get", get)

    client = OpenMeteoWX(long=-81.69, lat=41.50)
    with pytest.raises(WeatherAPIError) as exc:
        client.requestWeatherData()

    assert str(exc.value) == message
    assert exc.value.__cause__ is original
