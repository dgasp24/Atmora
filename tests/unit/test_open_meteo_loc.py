"""Offline tests of Open-Meteo geocoding and exception handling."""
from unittest.mock import Mock

import pytest
import requests

from src.api.OpenMeteoLOC import grabCityCoords
from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation


@pytest.fixture
def location_result():
    return {
        "name": "Cleveland",
        "latitude": 41.50,
        "longitude": -81.69,
        "country_code": "US",
        "admin1": "Ohio",
    }


def mock_response(monkeypatch, payload):
    response = Mock()
    response.json.return_value = payload
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    return get, response


def test_city_search_returns_city_location(monkeypatch, location_result):
    get, response = mock_response(monkeypatch, {"results": [location_result]})

    city = grabCityCoords("Cleveland")

    assert isinstance(city, CityLocation)
    assert city.getCity() == "Cleveland"
    assert city.getLat() == 41.50
    assert city.getLong() == -81.69
    assert city.getCountry() == "US"
    assert city.getState() == "Ohio"
    get.assert_called_once_with(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": "Cleveland", "count": 1},
        timeout=5,
    )
    response.raise_for_status.assert_called_once()


@pytest.mark.parametrize("payload", [{}, {"results": []}, {"results": None}])
def test_city_not_found_raises_custom_error(monkeypatch, payload):
    mock_response(monkeypatch, payload)

    with pytest.raises(WeatherAPIError) as exc:
        grabCityCoords("ajshfasf")

    assert str(exc.value) == "City 'ajshfasf' could not be found."


def test_city_without_state_is_still_valid(monkeypatch, location_result):
    # Regression test: optional administrative area should not crash parsing.
    location_result.pop("admin1")
    mock_response(monkeypatch, {"results": [location_result]})

    city = grabCityCoords("Cleveland")
    assert city.getCity() == "Cleveland"
    assert city.getState() == "Unknown"


@pytest.mark.parametrize(
    "error_type, message",
    [
        (requests.exceptions.HTTPError, "Weather API returned an unsuccessful response."),
        (requests.exceptions.Timeout, "Request took too long to receive"),
        (requests.exceptions.ConnectionError, "Internet connection error"),
        (requests.exceptions.RequestException, "Unexpected Error"),
    ],
)
def test_city_request_wraps_requests_errors(monkeypatch, error_type, message):
    original = error_type("simulated error")
    response = Mock()
    get = Mock(return_value=response)
    if error_type is requests.exceptions.HTTPError:
        response.raise_for_status.side_effect = original
    else:
        get.side_effect = original
    monkeypatch.setattr(requests, "get", get)

    with pytest.raises(WeatherAPIError) as exc:
        grabCityCoords("Cleveland")

    assert str(exc.value) == message
    assert exc.value.__cause__ is original
