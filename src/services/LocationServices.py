from dataclasses import dataclass

import requests

@dataclass
class LocationService:
    longitude: float
    latitude: float
    name: str

    def getLongitude(self):
        return float(self.longitude)

    def getLatitude(self):
        return float(self.latitude)

    def getName(self):
        return str(self.name)

    def __rpr__ (self)-> str:
        return f'{self.longitude}, {self.latitude}, {self.name}'

    
