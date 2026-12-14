import requests

from src.models.HourlyForecast import HourlyForecast

temperature_unit = "fahrenheit"
wind_unit = "mph"
precipitation_unit = "inch"
model = "est_match"
url = "https://api.open-meteo.com/v1/forecast"
hourlyForecastList = []

def grabWeatherData() -> list:
    params = {
        "latitude": 29.4241,
        "longitude": -98.4936,
        "hourly": ["temperature_2m", "apparent_temperature", "precipitation_probability", "pressure_msl", "weather_code", "precipitation", "wind_speed_10m", "wind_direction_10m", "wind_gusts_10m"],
        "models": model,
        "timezone": "auto",
        "wind_speed_unit": wind_unit,
        "temperature_unit": temperature_unit,
        "precipitation_unit": precipitation_unit,
    }

    responses = requests.get(url, params=params)

    if responses.status_code == 200:
        weather_data = responses.json()  #RAW JSON DATA
        weatherHourly = weather_data["hourly"] #PARSES TO THE MAIN DATA

        for i in range(len(weatherHourly['time'])):

            time = weatherHourly['time'][i]
            temperature = weatherHourly['temperature_2m'][i]
            apparent_temperature = weatherHourly['apparent_temperature'][i]
            precipitation = weatherHourly['precipitation_probability'][i]
            pressure = weatherHourly['pressure_msl'][i]
            wind = weatherHourly['wind_speed_10m'][i]
            wind_direction = weatherHourly['wind_direction_10m'][i]
            wind_gusts = weatherHourly['wind_gusts_10m'][i]

            hourlyForecastList.append(HourlyForecast(time, temperature, apparent_temperature, precipitation, pressure, wind, wind_direction, wind_gusts))
    else:
        print("Data failed to grab")


    return hourlyForecastList

