from dataclasses import dataclass

from src.utils.WeatherCodes import grabWeatherCodes


@dataclass
class HourlyForecast:
    time: str
    temperature: float
    apparent_temperature: float
    precipitation: float
    pressure: float
    weatherCode: int
    windSpeed: float
    windDirection: float
    windGustSpeed: float

    @property
    def celsius(self) -> float:
        return round((self.temperature - 32) * 5 / 9, 1)

    @property
    def apparentTempCelsius(self) -> float:
        return round((self.apparent_temperature - 32) * 5 / 9, 1)

    @property
    def weatherDescription(self) -> str:
        return grabWeatherCodes(self.weatherCode)