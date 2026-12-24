
class CityLocation:
    city: str
    lat: float
    lon: float
    country : str

    def __init__(self, city: str, lat: float, long: float, country: str, state :str):
        self.city = city
        self.lat = lat
        self.long = long
        self.country = country
        self.state = state

    @property
    def full_name(self) -> str:
        return f"{self.city}, {self.state}, {self.country}"