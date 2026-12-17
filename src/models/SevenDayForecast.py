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

    def getDay(self):
        return self.day
    def getMaxTemperature(self):
        return self.maxTemperature
    def getMinTemperature(self):
        return self.minTemperature
    def getMaxFeelsLike(self):
        return self.maxFeelsLike
    def getMinFeelsLike(self):
        return self.minFeelsLike
    def getAvgPrecipitation(self):
        return self.avgPrecipitation
    def getPressure(self):
        return self.pressure
    def getMaxWindSpeed(self):
        return self.maxWindSpeed
    def getWindDirection(self):
        return self.windDirection
    def getMaxWindGustSpeed(self):
        return self.maxWindGustSpeed
