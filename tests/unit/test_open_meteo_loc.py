"""Unit tests for Open-Meteo location searches."""

from unittest.mock import Mock

import pytest
import requests

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation
from src.services.WeatherService import WeatherService


def mock_response(monkeypatch, payload):
    response = Mock()
    response.json.return_value = payload

    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)

    return get, response


def location_result(
    name="Cleveland",
    lat=41.50,
    lon=-81.69,
    state="Ohio"
):
    return {
        "name": name,
        "latitude": lat,
        "longitude": lon,
        "country_code": "US",
        "admin1": state,
    }


def assert_location(city, expected):
    assert isinstance(city, CityLocation)
    assert city.city == expected["name"]
    assert city.lat == expected["latitude"]
    assert city.long == expected["longitude"]
    assert city.country == expected["country_code"]
    assert city.state == expected.get("admin1", "Unknown")


@pytest.mark.parametrize("count", [1, 3, 10])
def test_search_returns_all_matching_locations_in_order(
    monkeypatch, count
):
    results = [
        location_result(
            lat=40 + i / 10,
            lon=-80 - i / 10,
            state=f"State {i}"
        )
        for i in range(count)
    ]

    get, response = mock_response(
        monkeypatch,
        {"results": results}
    )

    locations = WeatherService().searchCity("Cleveland")

    assert isinstance(locations, list)
    assert len(locations) == count

    for city, expected in zip(locations, results):
        assert_location(city, expected)

    get.assert_called_once_with(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": "Cleveland", "count": 10},
        timeout=5,
    )

    response.raise_for_status.assert_called_once()


def test_search_accepts_zip_code_as_string(monkeypatch):
    result = location_result(
        "Boston", 42.36, -71.06, "Massachusetts"
    )

    get, _ = mock_response(
        monkeypatch,
        {"results": [result]}
    )

    locations = WeatherService().searchCity("02108")

    assert len(locations) == 1
    assert_location(locations[0], result)

    assert get.call_args.kwargs["params"]["name"] == "02108"


@pytest.mark.parametrize(
    "payload",
    [{}, {"results": []}, {"results": None}]
)
def test_city_not_found_raises_custom_error(
    monkeypatch, payload
):
    mock_response(monkeypatch, payload)

    with pytest.raises(
        WeatherAPIError,
        match="City 'ajshfasf' could not be found"
    ):
        WeatherService().searchCity("ajshfasf")


def test_missing_state_does_not_prevent_parsing_other_results(
    monkeypatch
):
    first = location_result()

    second = location_result(
        "Cleveland", 35.16, -84.88, "Tennessee"
    )

    second.pop("admin1")

    mock_response(
        monkeypatch,
        {"results": [first, second]}
    )

    locations = WeatherService().searchCity("Cleveland")

    assert len(locations) == 2
    assert_location(locations[0], first)
    assert_location(locations[1], second)


@pytest.mark.parametrize(
    "error_type, message",
    [
        (
            requests.exceptions.HTTPError,
            "Weather API returned an unsuccessful response."
        ),
        (
            requests.exceptions.Timeout,
            "Request took too long to receive"
        ),
        (
            requests.exceptions.ConnectionError,
            "Internet connection error"
        ),
        (
            requests.exceptions.RequestException,
            "Unexpected Error"
        ),
    ],
)
def test_city_request_wraps_requests_errors(
    monkeypatch, error_type, message
):
    original = error_type("simulated error")

    response = Mock()
    get = Mock(return_value=response)

    if error_type is requests.exceptions.HTTPError:
        response.raise_for_status.side_effect = original
    else:
        get.side_effect = original

    monkeypatch.setattr(requests, "get", get)

    with pytest.raises(WeatherAPIError) as exc:
        WeatherService().searchCity("Cleveland")

    assert str(exc.value) == message
    assert exc.value.__cause__ is original