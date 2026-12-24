"""Unit tests for WeatherService and location selection."""

from unittest.mock import Mock

import pytest
import requests

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast
from src.api.OpenMeteoWX import OpenMeteoWX
from src.services.WeatherService import WeatherService


@pytest.fixture
def locations():
    return {
        "Cleveland": CityLocation(
            "Cleveland", 41.50, -81.69, "US", "Ohio"
        ),
        "San Antonio": CityLocation(
            "San Antonio", 29.42, -98.49, "US", "Texas"
        ),
    }


def test_selected_location_initializes_api_client(locations):
    service = WeatherService()

    service.selectLocation(locations["Cleveland"])

    assert service.wx is not None
    assert service.wx.lat == 41.50
    assert service.wx.long == -81.69


def test_switching_location_updates_api_client(locations):
    service = WeatherService()

    service.selectLocation(locations["Cleveland"])
    service.selectLocation(locations["San Antonio"])

    assert service.wx.lat == 29.42
    assert service.wx.long == -98.49


def test_service_instances_keep_independent_locations(
    locations, monkeypatch
):
    monkeypatch.setattr(
        OpenMeteoWX,
        "grabCurrentWeatherData",
        lambda self: CurrentWeather(
            "2026-12-22T12:00",
            self.lat,
            0, 0, 1015, 0, 0, 0, 0
        ),
    )

    first = WeatherService()
    second = WeatherService()

    first.selectLocation(locations["Cleveland"])
    second.selectLocation(locations["San Antonio"])

    assert first.loadCurrentWeather().temperature == 41.50
    assert second.loadCurrentWeather().temperature == 29.42


@pytest.mark.parametrize(
    "service_method, api_method, expected",
    [
        (
            "loadCurrentWeather",
            "grabCurrentWeatherData",
            Mock(spec=CurrentWeather)
        ),
        (
            "loadHourlyForecast",
            "grabHourlyWeatherData",
            [Mock(spec=HourlyForecast)]
        ),
        (
            "loadSevenDayForecast",
            "grabSevenDayForecast",
            [Mock(spec=SevenDayForecast)]
        ),
    ],
)
def test_service_delegates_to_its_api_client(
    monkeypatch,
    locations,
    service_method,
    api_method,
    expected
):
    parser = Mock(return_value=expected)

    monkeypatch.setattr(OpenMeteoWX, api_method, parser)

    service = WeatherService()
    service.selectLocation(locations["Cleveland"])

    assert getattr(service, service_method)() is expected

    parser.assert_called_once_with()


@pytest.mark.parametrize(
    "method",
    [
        "loadCurrentWeather",
        "loadHourlyForecast",
        "loadSevenDayForecast"
    ]
)
def test_weather_requires_a_selected_location(method):
    service = WeatherService()

    with pytest.raises(
        RuntimeError,
        match="No location has been selected"
    ):
        getattr(service, method)()


def search_response():
    response = Mock()

    response.json.return_value = {
        "results": [
            {
                "name": "Cleveland",
                "latitude": 41.50,
                "longitude": -81.69,
                "country_code": "US",
                "admin1": "Ohio",
            },
            {
                "name": "Cleveland",
                "latitude": 35.16,
                "longitude": -84.88,
                "country_code": "US",
                "admin1": "Tennessee",
            },
        ]
    }

    return response


def test_search_does_not_initialize_weather_client(monkeypatch):
    get = Mock(return_value=search_response())

    monkeypatch.setattr(requests, "get", get)

    service = WeatherService()

    results = service.searchCity("Cleveland")

    assert len(results) == 2
    assert service.wx is None

    get.assert_called_once()


def test_search_preserves_existing_selection(
    monkeypatch, locations
):
    monkeypatch.setattr(
        requests,
        "get",
        Mock(return_value=search_response())
    )

    service = WeatherService()

    service.selectLocation(locations["San Antonio"])

    previous_client = service.wx

    service.searchCity("Cleveland")

    assert service.wx is previous_client
    assert service.wx.lat == 29.42
    assert service.wx.long == -98.49


def test_location_error_propagates_without_losing_existing_selection(
    monkeypatch, locations
):
    response = Mock()
    response.json.return_value = {}

    monkeypatch.setattr(
        requests,
        "get",
        Mock(return_value=response)
    )

    service = WeatherService()

    service.selectLocation(locations["San Antonio"])

    previous_client = service.wx

    with pytest.raises(
        WeatherAPIError,
        match="could not be found"
    ):
        service.searchCity("invalid")

    assert service.wx is previous_client


def test_selecting_second_matching_city_requests_correct_weather(
    monkeypatch
):
    geocoding = search_response()

    weather = Mock()

    weather.json.return_value = {
        "current": {
            "time": "2026-12-22T12:00",
            "temperature_2m": 64.0,
            "apparent_temperature": 61.0,
            "precipitation_probability": 10,
            "pressure_msl": 1015.0,
            "weather_code": 3,
            "wind_speed_10m": 8.0,
            "wind_direction_10m": 180,
            "wind_gusts_10m": 12.0,
        }
    }

    get = Mock(side_effect=[geocoding, weather])

    monkeypatch.setattr(requests, "get", get)

    service = WeatherService()

    results = service.searchCity("Cleveland")

    chosen_location = results[1]

    service.selectLocation(chosen_location)

    # Selecting a location shouldn't repeat the geocoding request.
    assert get.call_count == 1

    current = service.loadCurrentWeather()

    assert isinstance(current, CurrentWeather)
    assert current.temperature == 64.0
    assert get.call_count == 2

    assert get.call_args.args[0] == (
        "https://api.open-meteo.com/v1/forecast"
    )

    params = get.call_args.kwargs["params"]

    assert params["latitude"] == 35.16
    assert params["longitude"] == -84.88