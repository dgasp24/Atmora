
class CityLocation:
    city: str
    lat: float
    lon: float
    country : str

    def __init__(self, city: str, lat: float, lon: float, country: str, state :str):
        self.city = city
        self.lat = lat
        self.lon = lon
        self.country = country
        self.state = state

    def getCity(self):
        return self.city
    def getLat(self):
        return self.lat
    def getLong(self):
        return self.lon
    def getCountry(self):
        return self.country
    def getState(self):
        return self.state