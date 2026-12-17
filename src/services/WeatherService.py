from src.api.OpenMeteoWX import (
    grabCurrentWeatherData,
    grabHourlyWeatherData,
    grabSevenDayForecast,
)
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast


def loadCurrentWeather() -> CurrentWeather:
    currentWeather = grabCurrentWeatherData()
    return currentWeather


def loadHourlyForecast() -> list[HourlyForecast]:
    hourlyForecast = grabHourlyWeatherData()
    return hourlyForecast

def loadSevenDayForecast() -> list[SevenDayForecast]:
    sevenDayForecast = grabSevenDayForecast()
    return sevenDayForecast
