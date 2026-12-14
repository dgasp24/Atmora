from src.services.WeatherService import loadForecast

hourlyForecast = loadForecast()

for i in range(len(hourlyForecast)):
    print(hourlyForecast[i])

