from dataclasses import dataclass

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