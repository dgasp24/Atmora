"""Live integration tests for Open-Meteo."""

from datetime import date, datetime

import pytest

from src.models.CityLocation import CityLocation
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast
from src.services.WeatherService import WeatherService


pytestmark = pytest.mark.integration


def find_cleveland_ohio(service):
    locations = service.searchCity("Cleveland")

    assert 1 <= len(locations) <= 10

    assert all(
        isinstance(location, CityLocation)
        for location in locations
    )

    matches = [
        city
        for city in locations
        if city.city == "Cleveland"
        and city.state == "Ohio"
        and city.country == "US"
    ]

    assert matches, (
        "Cleveland, Ohio was not returned by geocoding"
    )

    return matches[0]


def test_live_geocoding():
    service = WeatherService()

    city = find_cleveland_ohio(service)

    assert city.lat == pytest.approx(41.50, abs=0.25)
    assert city.long == pytest.approx(-81.69, abs=0.25)


def test_live_weather_through_service():
    service = WeatherService()

    location = find_cleveland_ohio(service)

    service.selectLocation(location)

    assert service.wx.lat == location.lat
    assert service.wx.long == location.long

    # Current weather
    current = service.loadCurrentWeather()

    assert isinstance(current, CurrentWeather)
    assert isinstance(current.temperature, (int, float))

    datetime.fromisoformat(current.time)

    # Hourly forecast
    hourly = service.loadHourlyForecast()

    assert hourly

    assert all(
        isinstance(hour, HourlyForecast)
        for hour in hourly
    )

    timestamps = [
        datetime.fromisoformat(hour.time)
        for hour in hourly
    ]

    assert timestamps == sorted(timestamps)

    # Seven-day forecast
    daily = service.loadSevenDayForecast()

    assert len(daily) == 7

    assert all(
        isinstance(day, SevenDayForecast)
        for day in daily
    )

    dates = [
        date.fromisoformat(day.day)
        for day in daily
    ]

    assert dates == sorted(set(dates))

    assert all(
        day.maxTemperature >= day.minTemperature
        for day in daily
    )