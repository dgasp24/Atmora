from src.exceptions.WeatherAPIError import WeatherAPIError
from src.services.WeatherService import WeatherService

wx = WeatherService()

while(True):

    try:

        print("WEATHER APPLICATION\n===================")
        city = input("Enter City: ")
        location = wx.loadLocationCoordinates(city)
        print(f'{location.city}, {location.state}, {location.country}')
        choice = input("Which would you like to do?\n1. Hourly\n2. 7 Day \n3. Current\n4. Exit\n")
        choice = int(choice)

        match choice:
            case 1:
                hourlyForecast = wx.loadHourlyForecast()
                for i in range(len(hourlyForecast)):
                    print(f"Hour: {hourlyForecast[i].time}, Temperature: {hourlyForecast[i].temperature}\n"
                          f"Feels Like: {hourlyForecast[i].apparent_temperature}, Chance of Precipitation: {hourlyForecast[i].precipitation}\n"
                          f"Pressure: {hourlyForecast[i].pressure}, Wind Speed: {hourlyForecast[i].windSpeed}\n"
                          f"Wind Direction: {hourlyForecast[i].windDirection}, Wind Gust Speed: {hourlyForecast[i].windGustSpeed}\n")
            case 2:
                sevenDay = wx.loadSevenDayForecast()
                for i in range(len(sevenDay)):
                    print(f"Day: {sevenDay[i].day}, Max Temp: {sevenDay[i].maxTemperature}, Min Temp: {sevenDay[i].minTemperature}\n"
                          f"Max Feels Like: {sevenDay[i].maxFeelsLike}, Min Feels Like: {sevenDay[i].minFeelsLike}\n"
                          f"Avg. Precipitation: {sevenDay[i].avgPrecipitation}, Pressure: {sevenDay[i].pressure}\n"
                          f"Max Wind Speed: {sevenDay[i].maxWindSpeed}, Max Wind Gust: {sevenDay[i].maxWindGustSpeed}\n"
                          f"Wind Direction: {sevenDay[i].windDirection}\n")
            case 3:
                currentWeather = wx.loadCurrentWeather()
                print(f"CURRENT WEATHER\nHour: {currentWeather.getTime()}, Temperature: {currentWeather.getTemperature()}\n"
                          f"Feels Like: {currentWeather.getAparentTemperature()}, Chance of Precipitation: {currentWeather.getPrecipitation()}\n"
                          f"Pressure: {currentWeather.getPressure()}, Wind Speed: {currentWeather.getWindSpeed()}\n"
                          f"Wind Direction: {currentWeather.getWindDirection()}, Wind Gust Speed: {currentWeather.getWindGustSpeed()}\n")
            case 4:
                break
            case _:
                print("Invalid input")
    except WeatherAPIError as e:
        print(f"\n{e}")
    except ValueError:
        print("\nPlease enter a valid number.")
