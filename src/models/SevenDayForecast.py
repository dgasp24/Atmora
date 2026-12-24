from dataclasses import dataclass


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
