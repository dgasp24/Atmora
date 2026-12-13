from dataclasses import dataclass

import requests


@dataclass
class LocationService:
    longitude: float
    latitude: float
    name: str

    def __rpr__ (self)-> str:
        return f'{self.longitude}, {self.latitude}, {self.name}'

    
