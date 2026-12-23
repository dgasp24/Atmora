import requests

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation

url = "https://geocoding-api.open-meteo.com/v1/search"


def grabCityCoords(cityName) -> CityLocation:

    params = {"name": cityName, "count": 1}
    
    try:
        responses = requests.get(url, params=params, timeout=5)
        responses.raise_for_status()
        weather_data = responses.json()
        results = weather_data.get("results")

        if not results:
            raise WeatherAPIError(f"City '{cityName}' could not be found.")

        name = results[0]["name"]
        latitude = results[0]["latitude"]
        longitude = results[0]["longitude"]
        country = results[0]["country_code"]
        state = results[0].get("admin1", "Unknown")

        return CityLocation(name, latitude, longitude, country, state)
    
    except requests.exceptions.HTTPError as e:
        raise WeatherAPIError("Weather API returned an unsuccessful response.") from e
    except requests.exceptions.Timeout as e:
        raise WeatherAPIError("Request took too long to receive") from e
    except requests.exceptions.ConnectionError as e:
        raise WeatherAPIError("Internet connection error") from e
    except requests.exceptions.RequestException as e:
        raise WeatherAPIError("Unexpected Error") from e