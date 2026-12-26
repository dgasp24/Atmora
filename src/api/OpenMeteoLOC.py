import requests

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CityLocation import CityLocation

url = "https://geocoding-api.open-meteo.com/v1/search"


def grabCityCoords(cityName) -> list[CityLocation]:
    cityList = []
    params = {"name": cityName, "count": 100}
    
    try:
        responses = requests.get(url, params=params, timeout=5)
        responses.raise_for_status()
        weather_data = responses.json()
        results = weather_data.get("results")

        if not results:
            raise WeatherAPIError(f"City '{cityName}' could not be found.")
        
        for i in range(len(results)):
            name = results[i]["name"]
            latitude = results[i]["latitude"]
            longitude = results[i]["longitude"]
            country = results[i]["country_code"]
            state = results[i].get("admin1", "Unknown")

            cityList.append(CityLocation(name, latitude, longitude, country, state))
        return cityList
    
    except requests.exceptions.HTTPError as e:
        raise WeatherAPIError("Weather API returned an unsuccessful response.") from e
    except requests.exceptions.Timeout as e:
        raise WeatherAPIError("Request took too long to receive") from e
    except requests.exceptions.ConnectionError as e:
        raise WeatherAPIError("Internet connection error") from e
    except requests.exceptions.RequestException as e:
        raise WeatherAPIError("Unexpected Error") from e