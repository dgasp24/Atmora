from dataclasses import dataclass


@dataclass
class CurrentWeather:
    day: str
    max_temperature: float
    min_temperature: float
    precipitation: float
    pressure: float
    weatherCode: int
    avg_windSpeed: float
    avg_windDirection: float
    avg_windGustSpeed: float

    def getTime(self):
        return self.time

    def getTemperature(self):
        return self.temperature

    def getPrecipitation(self):
        return self.precipitation

    def getPressure(self):
        return self.pressure

    def getWindSpeed(self):
        return self.windSpeed

    def getWindDirection(self):
        return self.windDirection

    def getWindGustSpeed(self):
        return self.windGustSpeed
