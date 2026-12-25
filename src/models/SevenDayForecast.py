from dataclasses import dataclass

from src.utils.WeatherCodes import grabWeatherCodes


@dataclass
class SevenDayForecast:
    day: str
    weatherCode: int
    maxTemperature: float
    minTemperature: float
    maxFeelsLike: float
    minFeelsLike: float
    avgPrecipitation: float
    pressure: float
    maxWindSpeed: float
    maxWindGustSpeed: float
    windDirection: float

    @property
    def maxCelsius(self) -> float:
        return round((self.maxTemperature -32) * 5 / 9,1)

    @property
    def minCelsius(self) -> float:
        return round((self.minTemperature -32) * 5 / 9,1)

    @property
    def maxFeelsCelsius(self) -> float:
        return round((self.maxTemperature - 32) * 5 / 9,1)

    @property
    def minFeelsCelsius(self) -> float:
        return round((self.minTemperature - 32) * 5 / 9,1)

    @property
    def weatherDescription(self) -> str:
        return grabWeatherCodes(self.weatherCode)