from typing import Any

import requests

from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast

temperature_unit = "fahrenheit"
wind_unit = "mph"
precipitation_unit = "inch"
model = "best_match"
url = "https://api.open-meteo.com/v1/forecast"
weatherMetrics = ["temperature_2m",
                    "apparent_temperature",
                    "precipitation_probability",
                    "pressure_msl",
                    "weather_code",
                    "precipitation",
                    "wind_speed_10m",
                    "wind_direction_10m",
                    "wind_gusts_10m"]

def requestWeatherData() -> str:

    params: dict[str, Any] = {
        "latitude": 41.53,
        "longitude": -81.67,
        "hourly": weatherMetrics,
        "current": weatherMetrics,
        "models": model,
        "timezone": "auto",
        "wind_speed_unit": wind_unit,
        "temperature_unit": temperature_unit,
        "precipitation_unit": precipitation_unit,
    }

    try:
        responses = requests.get(url, params=params, timeout= 5)
        responses.raise_for_status()
        weather_data = responses.json()
        return weather_data
    except requests.exceptions.HTTPError as e:
        print(f"Unable to load data: {e}")
    except requests.exceptions.Timeout as e:
        print(f"Data took too long to load: {e}")
    except requests.exceptions.ConnectionError as e:
        print(f"Connection error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")



def grabHourlyWeatherData() -> list[HourlyForecast]:
    hourlyForecastList = []
    weatherData = requestWeatherData()
    print(weatherData)
    weatherHourly = weatherData["hourly"] #PARSES TO THE MAIN DATA

    for i in range(len(weatherHourly['time'])):

        time = weatherHourly['time'][i]
        temperature = weatherHourly['temperature_2m'][i]
        apparent_temperature = weatherHourly['apparent_temperature'][i]
        precipitation = weatherHourly['precipitation_probability'][i]
        pressure = weatherHourly['pressure_msl'][i]
        weatherCode = weatherHourly['weather_code'][i]
        wind = weatherHourly['wind_speed_10m'][i]
        wind_direction = weatherHourly['wind_direction_10m'][i]
        wind_gusts = weatherHourly['wind_gusts_10m'][i]

        hourlyForecastList.append(HourlyForecast(time, temperature, apparent_temperature, precipitation, pressure, weatherCode, wind, wind_direction, wind_gusts))
    return hourlyForecastList

def grabCurrentWeatherData() -> CurrentWeather:

    weatherData = requestWeatherData()
    currentWeather = weatherData["current"] #PARSES TO THE MAIN DATA

    time = currentWeather['time']
    temperature = currentWeather['temperature_2m']
    apparent_temperature = currentWeather['apparent_temperature']
    precipitation = currentWeather['precipitation_probability']
    pressure = currentWeather['pressure_msl']
    weatherCode = currentWeather['weather_code']
    wind = currentWeather['wind_speed_10m']
    wind_direction = currentWeather['wind_direction_10m']
    wind_gusts = currentWeather['wind_gusts_10m']

    return CurrentWeather(time, temperature, apparent_temperature, precipitation, pressure, weatherCode, wind, wind_direction, wind_gusts)

