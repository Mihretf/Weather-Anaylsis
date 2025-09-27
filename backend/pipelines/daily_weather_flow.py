from prefect import flow, task
from backend.db import execute_query as execute_query_cleaned  # cleaned DB
from backend.pipelines.transform_load import daily_aggregate
from backend.pipelines.visualize import plot_daily_weather_separate
  # make sure visualize.py is in pipelines
from datetime import date

@task
def process_city(city_id, city_name):
    # Aggregate daily data in the cleaned DB
    daily_aggregate(city_id, date.today())
    # Generate plots from cleaned DB
    plot_daily_weather_separate(city_id, date.today(), city_name)

@flow
def daily_weather_flow():
    # Get cities from the cleaned DB
    cities = execute_query_cleaned("SELECT id, name FROM city")
    if not cities:
        print("No cities found in cleaned DB.")
        return
    for city_id, city_name in cities:
        print(f"Processing {city_name}...")
        process_city(city_id, city_name)

if __name__ == "__main__":
    daily_weather_flow()
