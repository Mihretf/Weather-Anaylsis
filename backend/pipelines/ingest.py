import os
import requests
from datetime import datetime
from backend.db import execute_query
from backend.rate_limiter import check_limit
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("WEATHER_API_KEY")
CITIES = [
    {"name": "Sofia", "country": "Bulgaria"},
    {"name": "Rome", "country": "Italy"},
    {"name": "London", "country": "UK"},
    {"name": "New York", "country": "USA"}
]

def get_city_id(name, country):
    print(f"Checking DB for city {name}, {country}")
    result = execute_query("SELECT id FROM city WHERE name=%s AND country=%s", (name, country))
    if result:
        print(f"Found city ID: {result[0][0]}")
        return result[0][0]
    print("City not found, inserting into DB")
    execute_query("INSERT INTO city (name, country) VALUES (%s,%s)", (name, country), fetch=False)
    city_id = execute_query("SELECT id FROM city WHERE name=%s AND country=%s", (name, country))[0][0]
    print(f"Inserted city, new ID: {city_id}")
    return city_id

def fetch_weather(city):
    if not check_limit():
        print("Rate limit reached, skipping fetch")
        return None
    url = f"https://api.weatherapi.com/v1/current.json?key={API_KEY}&q={city['name']},{city['country']}"
    print("Fetching URL:", url)
    res = requests.get(url)
    if res.status_code != 200:
        print("Failed request for", city, "Status code:", res.status_code)
        return None
    return res.json()

def run_ingest():
    print("Entered run_ingest()")
    for city in CITIES:
        print(f"Fetching data for {city['name']}...")
        data = fetch_weather(city)
        print("API response:", data)
        if not data:
            print("No data for", city)
            continue
        city_id = get_city_id(city["name"], city["country"])
        current = data["current"]
        execute_query(
            """INSERT INTO current_weather 
            (city_id, date, time, temp_c, wind_speed_kph, wind_deg, humidity_perc, cloud_perc, precip_mm) 
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(city_id,date,time) DO NOTHING""",
            (
                city_id,
                datetime.strptime(data["location"]["localtime"], "%Y-%m-%d %H:%M").date(),
                datetime.strptime(data["location"]["localtime"], "%Y-%m-%d %H:%M").time(),
                current["temp_c"],
                current["wind_kph"],
                current["wind_degree"],
                current["humidity"],
                current["cloud"],
                current["precip_mm"]
            ),
            fetch=False
        )
        print(f"Inserted weather data for {city['name']}")
    print("Finished ingestion for all cities")

if __name__ == "__main__":
    print("Starting ingestion script")
    run_ingest()
