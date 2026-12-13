import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Heavy rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def get_location(city):
    """Convert a city name into latitude/longitude."""
    params = {"name": city, "count": 1, "language": "en", "format": "json"}
    response = requests.get(GEO_URL, params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        return None
    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "lat": place["latitude"],
        "lon": place["longitude"],
    }


def get_weather(lat, lon):
    """Fetch current weather and a 5-day forecast."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code",
        "timezone": "auto",
        "forecast_days": 5,
    }
    response = requests.get(WEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def describe(code):
    return WEATHER_CODES.get(code, "Unknown")


def show_weather(location, data):
    current = data["current"]
    print("\n" + "=" * 40)
    print(f"Weather in {location['name']}, {location['country']}")
    print("=" * 40)
    print(f"Condition  : {describe(current['weather_code'])}")
    print(f"Temperature: {current['temperature_2m']} °C")
    print(f"Humidity   : {current['relative_humidity_2m']} %")
    print(f"Wind speed : {current['wind_speed_10m']} km/h")

    print("\n5-Day Forecast")
    print("-" * 40)
    daily = data["daily"]
    for i in range(len(daily["time"])):
        print(
            f"{daily['time'][i]} | "
            f"{daily['temperature_2m_min'][i]}° - {daily['temperature_2m_max'][i]}° | "
            f"{describe(daily['weather_code'][i])}"
        )
    print()


def main():
    print("Weather App (type 'quit' to exit)")
    while True:
        city = input("\nEnter city name: ").strip()
        if city.lower() in ("quit", "exit", "q"):
            print("Bye!")
            break
        if not city:
            print("Please enter a city name.")
            continue

        try:
            location = get_location(city)
            if location is None:
                print("City not found. Try another name.")
                continue
            data = get_weather(location["lat"], location["lon"])
            show_weather(location, data)
        except requests.exceptions.ConnectionError:
            print("No internet connection.")
        except requests.exceptions.Timeout:
            print("Request timed out. Try again.")
        except requests.exceptions.RequestException as error:
            print(f"Something went wrong: {error}")


if __name__ == "__main__":
    main()