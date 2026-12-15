from src.api.OpenMeteoWX import grabCurrentWeatherData, grabHourlyWeatherData
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast


def loadCurrentWeather() -> CurrentWeather:
    currentWeather = grabCurrentWeatherData()
    return currentWeather



def loadForecast() -> list[HourlyForecast]:
    hourlyForecast = grabHourlyWeatherData()
    return hourlyForecast
