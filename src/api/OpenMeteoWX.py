import requests

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 29.4241,
    "longitude": -98.4936,
    "hourly": ["temperature_2m", "showers"],
}


response = requests.get(url, params=params)

if response.status_code == 200:
    print(response.json())
else:
    print("Data failed to grab")
