import pytest

from src.api import OpenMeteoWX as wx
from src.models.CurrentWeather import CurrentWeather


@pytest.mark.integration
def test_live_current_weather():
    weather = wx.grabCurrentWeatherData()

    assert isinstance(weather, CurrentWeather)
    assert isinstance(weather.temperature, (int, float))
    assert weather.time is not None