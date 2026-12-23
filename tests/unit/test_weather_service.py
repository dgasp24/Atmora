"""Unit tests for the service's selected location and API delegation."""
from unittest.mock import Mock

import pytest

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast
from src.services import WeatherService as service_module
from src.services.WeatherService import WeatherService


@pytest.fixture
def locations(monkeypatch):
    cities = {
        "Cleveland": CityLocation("Cleveland", 41.50, -81.69, "US", "Ohio"),
        "San Antonio": CityLocation("San Antonio", 29.42, -98.49, "US", "Texas"),
    }
    monkeypatch.setattr(service_module, "grabCityCoords", cities.__getitem__)
    return cities


def test_selected_location_initializes_api_client(locations):
    service = WeatherService()
    assert service.loadLocationCoordinates("Cleveland") is locations["Cleveland"]
    assert service.wx is not None
    assert service.wx.lat == 41.50
    assert service.wx.long == -81.69


def test_switching_location_updates_api_client(locations):
    service = WeatherService()
    service.loadLocationCoordinates("Cleveland")
    service.loadLocationCoordinates("San Antonio")

    assert service.wx.lat == 29.42
    assert service.wx.long == -98.49


def test_service_instances_keep_independent_locations(locations, monkeypatch):
    # The parser returns a temperature that represents its own client's latitude.
    from src.api.OpenMeteoWX import OpenMeteoWX

    monkeypatch.setattr(
        OpenMeteoWX, "grabCurrentWeatherData",
        lambda self: CurrentWeather("2026-12-22T12:00", self.lat, 0, 0, 1015, 0, 0, 0, 0),
    )

    first = WeatherService()
    second = WeatherService()
    first.loadLocationCoordinates("Cleveland")
    second.loadLocationCoordinates("San Antonio")

    assert first.loadCurrentWeather().temperature == 41.50
    assert second.loadCurrentWeather().temperature == 29.42


@pytest.mark.parametrize(
    "service_method, api_method, expected",
    [
        ("loadCurrentWeather", "grabCurrentWeatherData", Mock(spec=CurrentWeather)),
        ("loadHourlyForecast", "grabHourlyWeatherData", [Mock(spec=HourlyForecast)]),
        ("loadSevenDayForecast", "grabSevenDayForecast", [Mock(spec=SevenDayForecast)]),
    ],
)
def test_service_delegates_to_its_api_client(
    monkeypatch, locations, service_method, api_method, expected
):
    from src.api.OpenMeteoWX import OpenMeteoWX

    parser = Mock(return_value=expected)
    monkeypatch.setattr(OpenMeteoWX, api_method, parser)
    service = WeatherService()
    service.loadLocationCoordinates("Cleveland")

    assert getattr(service, service_method)() is expected
    parser.assert_called_once_with()


@pytest.mark.parametrize(
    "method", ["loadCurrentWeather", "loadHourlyForecast", "loadSevenDayForecast"]
)
def test_weather_requires_a_selected_location(method):
    service = WeatherService()

    with pytest.raises(RuntimeError, match="No location has been selected"):
        getattr(service, method)()


def test_location_error_propagates_to_application(monkeypatch):
    error = WeatherAPIError("City 'invalid' could not be found.")
    monkeypatch.setattr(service_module, "grabCityCoords", Mock(side_effect=error))
    service = WeatherService()

    with pytest.raises(WeatherAPIError) as exc:
        service.loadLocationCoordinates("invalid")

    assert exc.value is error
    assert service.wx is None
