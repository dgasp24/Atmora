from src.exceptions.WeatherAPIError import WeatherAPIError
from src.services.WeatherService import WeatherService


def display_hourly_forecast(hourly_forecasts, temp):
    for forecast in hourly_forecasts:
        unit = "°F" if temp == 1 else "°C"

        temperature = forecast.temperature if temp == 1 else forecast.celsius
        feels_like = forecast.apparent_temperature if temp == 1 else forecast.apparentTempCelsius

        print(
            f"Day: {forecast.time}\n"
            f"Weather: {forecast.weatherDescription}\n"
            f"Temp: {temperature:.1f}{unit}\n"
            f"Feels Like: {feels_like:.1f}{unit}\n"
            f"Avg. Precipitation: {forecast.precipitation}%\n"
            f"Pressure: {forecast.pressure} hPa\n"
            f"Wind Speed: {forecast.windSpeed} mph\n"
            f"Wind Gust: {forecast.windGustSpeed} mph\n"
            f"Wind Direction: {forecast.windDirection}°\n"
        )


def display_seven_day_forecast(daily_forecasts, temp):
    for forecast in daily_forecasts:
        unit = "°F" if temp == 1 else "°C"

        max_temp = forecast.maxTemperature if temp == 1 else forecast.celsius
        min_temp = forecast.minTemperature if temp == 1 else forecast.minCelsius
        max_feels = forecast.maxFeelsLike if temp == 1 else forecast.maxFeelsCelsius
        min_feels = forecast.minFeelsLike if temp == 1 else forecast.minFeelsCelsius

        print(
            f"Day: {forecast.day}\n"
            f"Weather: {forecast.weatherDescription}\n"
            f"Max Temp: {max_temp:.1f}{unit}, Min Temp: {min_temp:.1f}{unit}\n"
            f"Max Feels Like: {max_feels:.1f}{unit}, Min Feels Like: {min_feels:.1f}{unit}\n"
            f"Avg. Precipitation: {forecast.avgPrecipitation}%\n"
            f"Pressure: {forecast.pressure} hPa\n"
            f"Max Wind Speed: {forecast.maxWindSpeed} mph\n"
            f"Max Wind Gust: {forecast.maxWindGustSpeed} mph\n"
            f"Wind Direction: {forecast.windDirection}°\n"
        )


def display_current_weather(weather, temp):
    unit = "°F" if temp == 1 else "°C"

    temperature = weather.temperature if temp == 1 else weather.celsius
    feels_like = (
        weather.apparent_temperature if temp == 1 else weather.apparentTempCelsius
    )

    print(
        f"CURRENT WEATHER\n"
        f"Hour: {weather.time}\n"
        f"Weather: {weather.weatherDescription}\n"
        f"Temperature: {temperature:.1f}{unit}\n"
        f"Feels Like: {feels_like:.1f}{unit}\n"
        f"Chance of Precipitation: {weather.precipitation}%\n"
        f"Pressure: {weather.pressure} hPa\n"
        f"Wind Speed: {weather.windSpeed} mph\n"
        f"Wind Gust Speed: {weather.windGustSpeed} mph\n"
        f"Wind Direction: {weather.windDirection}°\n"
    )


def main():
    weather_service = WeatherService()

    while True:
        try:
            print("WEATHER APPLICATION\n===================")
            temp = int(input("Select temperature:\n1. F \n2. C\n"))
            search_query = input("Enter City or Zip Code: \n")
            locations = weather_service.searchCity(search_query)

            ##IF MULTIPLE LOCATIONS
            if len(locations) > 1:
                for index, location in enumerate(locations, start=1):
                    print(
                        f"{index}. {location.city}, "
                        f"{location.state}, {location.country}"
                    )
                while True:
                    location_choice = int(input("Select location: \n"))
                    if 1 <= location_choice <= len(locations):
                        break
                    print("Invalid input")
                selected_location = locations[location_choice - 1]

            else: ##IF ONLY ONE LOCATION
                selected_location = locations[0]

            weather_service.selectLocation(selected_location)

            while True:

                print(selected_location.full_name)

                menu_choice = int(input(
                    "Which would you like to do?\n"
                    "1. Hourly\n"
                    "2. 7 Day\n"
                    "3. Current\n"
                    "4. Exit\n"
                ))

                match menu_choice:
                    case 1:
                        hourly_forecasts = weather_service.loadHourlyForecast()
                        display_hourly_forecast(hourly_forecasts, temp)

                    case 2:
                        daily_forecasts = weather_service.loadSevenDayForecast()
                        display_seven_day_forecast(daily_forecasts, temp)

                    case 3:
                        current_weather = weather_service.loadCurrentWeather()
                        display_current_weather(current_weather, temp)

                    case 4:
                        break

                    case _:
                        print("Invalid input")

            break
        except WeatherAPIError as e:
            print(f"\n{e}")

        except ValueError:
            print("\nPlease enter a valid number.")


if __name__ == "__main__":
    main()