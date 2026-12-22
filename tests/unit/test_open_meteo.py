"""Initial unit tests for Open-Meteo's weather parsers.

The API response is simulated so these tests do not need internet access.
"""

import pytest

from src.api import OpenMeteoWX as wx
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast


@pytest.fixture
def sample_weather(monkeypatch):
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
    monkeypatch.setattr(wx, "requestWeatherData", lambda: data)
    return data


def test_current_weather_parsing(sample_weather):
    weather = wx.grabCurrentWeatherData()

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


def test_hourly_forecast_parsing(sample_weather):
    forecasts = wx.grabHourlyWeatherData()

    assert len(forecasts) == 2
    assert all(isinstance(hour, HourlyForecast) for hour in forecasts)
    assert forecasts == [
        HourlyForecast("2026-12-21T08:00", 42.5, 36.2, 20, 1015.2, 3, 12, 180, 18),
        HourlyForecast("2026-12-21T09:00", 45.1, 39.4, 30, 1016.3, 61, 13, 190, 21),
    ]


def test_seven_day_forecast_parsing(sample_weather):
    forecasts = wx.grabSevenDayForecast()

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


def test_repeated_hourly_parsing_does_not_duplicate_forecasts(sample_weather):
    first = wx.grabHourlyWeatherData()
    second = wx.grabHourlyWeatherData()

    assert len(first) == len(second) == 2
    assert first == second
    assert first is not second
