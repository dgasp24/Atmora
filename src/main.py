from src.exceptions.WeatherAPIError import WeatherAPIError
from src.services.WeatherService import WeatherService


def display_hourly_forecast(hourly_forecasts):
    for forecast in hourly_forecasts:
        print(
            f"Hour: {forecast.time}, Temperature: {forecast.temperature}\n"
            f"Feels Like: {forecast.apparent_temperature}, "
            f"Chance of Precipitation: {forecast.precipitation}%\n"
            f"Pressure: {forecast.pressure}, Wind Speed: {forecast.windSpeed}\n"
            f"Wind Direction: {forecast.windDirection}, "
            f"Wind Gust Speed: {forecast.windGustSpeed}\n"
        )


def display_seven_day_forecast(daily_forecasts):
    for forecast in daily_forecasts:
        print(
            f"Day: {forecast.day}, Max Temp: {forecast.maxTemperature}, "
            f"Min Temp: {forecast.minTemperature}\n"
            f"Max Feels Like: {forecast.maxFeelsLike}, "
            f"Min Feels Like: {forecast.minFeelsLike}\n"
            f"Avg. Precipitation: {forecast.avgPrecipitation}%, "
            f"Pressure: {forecast.pressure}\n"
            f"Max Wind Speed: {forecast.maxWindSpeed}, "
            f"Max Wind Gust: {forecast.maxWindGustSpeed}\n"
            f"Wind Direction: {forecast.windDirection}\n"
        )


def display_current_weather(weather):
    print(
        f"CURRENT WEATHER\n"
        f"Hour: {weather.time}, "
        f"Temperature: {weather.temperature}\n"
        f"Feels Like: {weather.apparent_temperature}, "
        f"Chance of Precipitation: {weather.precipitation}%\n"
        f"Pressure: {weather.pressure}, "
        f"Wind Speed: {weather.windSpeed}\n"
        f"Wind Direction: {weather.windDirection}, "
        f"Wind Gust Speed: {weather.windGustSpeed}\n"
    )


def main():
    weather_service = WeatherService()

    while True:
        try:
            print("WEATHER APPLICATION\n===================")

            search_query = input("Enter City or Zip Code: ")
            locations = weather_service.searchCity(search_query)

            ##IF MULTIPLE LOCATIONS
            if len(locations) > 1:
                for index, location in enumerate(locations, start=1):
                    print(
                        f"{index}. {location.city}, "
                        f"{location.state}, {location.country}"
                    )
                while True:
                    location_choice = int(input("Select location: "))
                    if 1 <= location_choice <= len(locations):
                        break
                    print("Invalid input")
                selected_location = locations[location_choice - 1]

            else: ##IF ONLY ONE LOCATION
                selected_location = locations[0]


            weather_service.selectLocation(selected_location)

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
                    display_hourly_forecast(hourly_forecasts)

                case 2:
                    daily_forecasts = weather_service.loadSevenDayForecast()
                    display_seven_day_forecast(daily_forecasts)

                case 3:
                    current_weather = weather_service.loadCurrentWeather()
                    display_current_weather(current_weather)

                case 4:
                    break

                case _:
                    print("Invalid input")

        except WeatherAPIError as e:
            print(f"\n{e}")

        except ValueError:
            print("\nPlease enter a valid number.")


if __name__ == "__main__":
    main()