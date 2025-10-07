import pandas as pd
from backend.db import execute_query as execute_query_cleaned  # use cleaned DB
from datetime import datetime
import pytz

def daily_summary(city_id, date):
    # Fetch records from the cleaned DB
    records = execute_query_cleaned(
        "SELECT * FROM cleaned_weather_db WHERE city_id=%s AND date=%s",
        (city_id, date)
    )
    if not records:
        print(f"No records for city_id {city_id} on {date}")
        return None

    df = pd.DataFrame(
        records,
        columns=[
            "id","city_id","date","time","temp_c","wind_speed_kph","wind_speed_mps",
            "wind_deg","humidity_perc","cloud_perc","precip_mm"
        ]
    )

    daily_data = {
        "city_id": city_id,
        "date": date,
        "max_temp_c": df["temp_c"].max(),
        "min_temp_c": df["temp_c"].min(),
        "avg_temp_c": df["temp_c"].mean(),
        "max_wind_speed_kph": df["wind_speed_kph"].max(),
        "avg_wind_speed_kph": df["wind_speed_kph"].mean(),
        "total_precip_mm": df["precip_mm"].sum(),
        "avg_humidity_perc": df["humidity_perc"].mean(),
        "sunrise": datetime.now(pytz.UTC).time(),  # placeholder
        "sunset": datetime.now(pytz.UTC).time(),
        "moonrise": datetime.now(pytz.UTC).time(),
        "moonset": datetime.now(pytz.UTC).time(),
        "moon_phase": "waxing"
    }

    columns = ", ".join(daily_data.keys())
    placeholders = ", ".join(["%s"] * len(daily_data))
    updates = ", ".join([f"{k}=EXCLUDED.{k}" for k in daily_data.keys()])

    # Insert into daily_weather_analyses in cleaned DB

    daily_values = tuple(
    v.item() if hasattr(v, "item") else v  # converts numpy types to Python scalars
    for v in daily_data.values()
)

    execute_query_cleaned(
    f"INSERT INTO daily_weather_analyses ({columns}) VALUES ({placeholders}) "
    f"ON CONFLICT(city_id,date) DO UPDATE SET {updates}",
    daily_values,
    fetch=False
)
