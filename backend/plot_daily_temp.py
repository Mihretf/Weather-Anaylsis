from datetime import date
from prefect import flow, task
from backend.visualize import plot_daily_weather_separate

# List of cities: (id, name)
CITIES = [
    (1, "Sofia"),
    (2, "New York"),
    (3, "London"),
    (4, "Tokyo")
]

@task # tells prefect that is a task unit
def process_city(city_id, city_name):
    plot_daily_weather_separate(city_id, date.today(), city_name)

@flow(name="daily-weather-flow")
def daily_weather_flow():
    for city_id, city_name in CITIES:
        process_city(city_id, city_name)

if __name__ == "__main__":
    daily_weather_flow()
