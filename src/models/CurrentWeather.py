from dataclasses import dataclass


@dataclass
class CurrentWeather:
    time: str
    temperature: float
    apparent_temperature: float
    precipitation: float
    pressure: float
    weatherCode: int
    windSpeed: float
    windDirection: float
    windGustSpeed: float