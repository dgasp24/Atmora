"""Live API checks. Run separately from offline unit tests."""
from datetime import date, datetime

import pytest

from src.api.OpenMeteoLOC import grabCityCoords
from src.models.CityLocation import CityLocation
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast
from src.services.WeatherService import WeatherService

pytestmark = pytest.mark.integration


def test_live_geocoding():
    city = grabCityCoords("Cleveland, Ohio")
    assert isinstance(city, CityLocation)
    assert city.getCity() == "Cleveland"
    assert city.getCountry() == "US"
    assert city.getState() == "Ohio"
    assert city.getLat() == pytest.approx(41.50, abs=0.25)
    assert city.getLong() == pytest.approx(-81.69, abs=0.25)


def test_live_weather_through_service():
    service = WeatherService()
    location = service.loadLocationCoordinates("Cleveland, Ohio")
    assert service.wx.lat == location.getLat()
    assert service.wx.long == location.getLong()

    current = service.loadCurrentWeather()
    assert isinstance(current, CurrentWeather)
    assert isinstance(current.temperature, (int, float))
    datetime.fromisoformat(current.time)

    hourly = service.loadHourlyForecast()
    assert hourly
    assert all(isinstance(hour, HourlyForecast) for hour in hourly)
    timestamps = [datetime.fromisoformat(hour.time) for hour in hourly]
    assert timestamps == sorted(timestamps)

    daily = service.loadSevenDayForecast()
    assert len(daily) == 7
    assert all(isinstance(day, SevenDayForecast) for day in daily)
    dates = [date.fromisoformat(day.day) for day in daily]
    assert dates == sorted(set(dates))
    assert all(day.maxTemperature >= day.minTemperature for day in daily)
