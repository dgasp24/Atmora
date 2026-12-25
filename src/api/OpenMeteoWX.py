from typing import Any
import time

import requests

from src.exceptions.WeatherAPIError import WeatherAPIError
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast

temperature_unit = "fahrenheit"
wind_unit = "mph"
precipitation_unit = "inch"
model = "best_match"
url = "https://api.open-meteo.com/v1/forecast"
weatherMetrics = [
    "temperature_2m",
    "apparent_temperature",
    "precipitation_probability",
    "pressure_msl",
    "weather_code",
    "precipitation",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
]


class OpenMeteoWX:

    def __init__(self, long: float, lat: float):
        self.long = long
        self.lat = lat
        self.weatherDataCache = None
        self.lastRequestTime = None
        self.cacheTTL = 900

    
    def requestWeatherData(self) -> dict[str, Any]:

        try:
            ##IF CACHED AND THE TIME HAS NOT SURPASSED 15 MIN
            if (self.weatherDataCache is not None
                and self.lastRequestTime is not None
                and time.monotonic() - self.lastRequestTime < self.cacheTTL):

                print("USING CACHED DATA")
                return self.weatherDataCache

            params: dict[str, Any] = {
                "latitude": self.lat,
                "longitude": self.long,
                "daily": [
                    "weather_code",
                    "precipitation_probability_mean",
                    "temperature_2m_min",
                    "temperature_2m_max",
                    "apparent_temperature_max",
                    "apparent_temperature_min",
                    "wind_speed_10m_max",
                    "wind_gusts_10m_max",
                    "wind_direction_10m_dominant",
                    "pressure_msl_mean",
                ],
                "hourly": weatherMetrics,
                "current": weatherMetrics,
                "models": model,
                "timezone": "auto",
                "wind_speed_unit": wind_unit,
                "temperature_unit": temperature_unit,
                "precipitation_unit": precipitation_unit,
            }

            print("Requesting Data")

            ##REQUESTING DATA
            responses = requests.get(url, params=params, timeout=5)
            responses.raise_for_status()
            weather_data = responses.json()

            ##CACHING DATA AND TIME WHEN CACHED
            self.weatherDataCache = weather_data
            self.lastRequestTime = time.monotonic()

            return weather_data

        except requests.exceptions.HTTPError as e:
            raise WeatherAPIError("Weather API returned an unsuccessful response.") from e
        except requests.exceptions.Timeout as e:
            raise WeatherAPIError("Request took too long to receive") from e
        except requests.exceptions.ConnectionError as e:
            raise WeatherAPIError("Internet connection error") from e
        except requests.exceptions.RequestException as e:
            raise WeatherAPIError("Unexpected Error") from e
    
    
    
    
    def grabHourlyWeatherData(self) -> list[HourlyForecast]:
        hourlyForecastList = []

        weatherData = self.requestWeatherData()
            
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
    
    def grabCurrentWeatherData(self) -> CurrentWeather:

        weatherData = self.requestWeatherData()
            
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
    
    def grabSevenDayForecast(self) -> list[SevenDayForecast]:
        sevenDayForecastList = []

        weatherData = self.requestWeatherData()
            
        sevenDayForecast = weatherData["daily"]
    
        for i in range(len(sevenDayForecast['time'])):
    
            time = sevenDayForecast['time'][i]
            weather_code = sevenDayForecast['weather_code'][i]
            maxTemperature = sevenDayForecast['temperature_2m_max'][i]
            minTemperature = sevenDayForecast['temperature_2m_min'][i]
            avgPrecipitation = sevenDayForecast["precipitation_probability_mean"][i]
            avgPressure = sevenDayForecast["pressure_msl_mean"][i]
            maxFeelsLike = sevenDayForecast['apparent_temperature_max'][i]
            minFeelsLike = sevenDayForecast['apparent_temperature_min'][i]
            maxWind = sevenDayForecast['wind_speed_10m_max'][i]
            maxWindGust = sevenDayForecast['wind_gusts_10m_max'][i]
            windDirection = sevenDayForecast["wind_direction_10m_dominant"][i]
        
    
            sevenDayForecastList.append(SevenDayForecast(time, weather_code, maxTemperature, minTemperature, maxFeelsLike, minFeelsLike, avgPrecipitation, avgPressure, maxWind, maxWindGust, windDirection))
    
        return sevenDayForecastList
    
    
    
