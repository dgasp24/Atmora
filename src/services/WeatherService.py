from src.api.OpenMeteoWX import grabWeatherData
from src.models.HourlyForecast import HourlyForecast


def loadForecast() -> list[HourlyForecast]:
    hourlyForecast = grabWeatherData()
    return hourlyForecast
