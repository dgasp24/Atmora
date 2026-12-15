from src.services.WeatherService import loadCurrentWeather, loadForecast

hourlyForecast = loadForecast()

for i in range(len(hourlyForecast)):
    print(f"Hour: {hourlyForecast[i].time}, Temperature: {hourlyForecast[i].temperature}\n"
          f"Feels Like: {hourlyForecast[i].apparent_temperature}, Chance of Precipitation: {hourlyForecast[i].precipitation}\n"
          f"Pressure: {hourlyForecast[i].pressure}, Wind Speed: {hourlyForecast[i].windSpeed}\n"
          f"Wind Direction: {hourlyForecast[i].windDirection}, Wind Gust Speed: {hourlyForecast[i].windGustSpeed}\n")

currentWeather = loadCurrentWeather()

print(f"CURRENT WEATHER\nHour: {currentWeather.getTime()}, Temperature: {currentWeather.getTemperature()}\n"
          f"Feels Like: {currentWeather.getAparentTemperature()}, Chance of Precipitation: {currentWeather.getPrecipitation()}\n"
          f"Pressure: {currentWeather.getPressure()}, Wind Speed: {currentWeather.getWindSpeed()}\n"
          f"Wind Direction: {currentWeather.getWindDirection()}, Wind Gust Speed: {currentWeather.getWindGustSpeed()}\n")
