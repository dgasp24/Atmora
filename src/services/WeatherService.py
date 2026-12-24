from src.api.OpenMeteoLOC import grabCityCoords
from src.api.OpenMeteoWX import OpenMeteoWX
from src.models.CityLocation import CityLocation
from src.models.CurrentWeather import CurrentWeather
from src.models.HourlyForecast import HourlyForecast
from src.models.SevenDayForecast import SevenDayForecast


class WeatherService:
    def __init__(self):
        self.wx: OpenMeteoWX | None = None
        
    
    def searchCity(self, city: str) -> list[CityLocation]:
        cityLocations = grabCityCoords(city)
        return cityLocations

    def selectLocation(self, city: CityLocation) -> CityLocation:
        global wx
        self.wx = OpenMeteoWX(city.long, city.lat)
        return self.wx


    def loadCurrentWeather(self) -> CurrentWeather:
        if self.wx is None:
            raise RuntimeError("No location has been selected.")

        currentWeather = self.wx.grabCurrentWeatherData()
        return currentWeather

    def loadHourlyForecast(self) -> list[HourlyForecast]:
        if self.wx is None:
            raise RuntimeError("No location has been selected.")

        hourlyForecast = self.wx.grabHourlyWeatherData()
        return hourlyForecast
    
    def loadSevenDayForecast(self) -> list[SevenDayForecast]:
        if self.wx is None:
            raise RuntimeError("No location has been selected.")

        sevenDayForecast = self.wx.grabSevenDayForecast()
        return sevenDayForecast
