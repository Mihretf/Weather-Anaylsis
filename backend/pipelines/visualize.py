import pandas as pd
import matplotlib.pyplot as plt
from backend.db import execute_query as execute_query_cleaned
import os

PLOT_DIR = "plots"
os.makedirs(PLOT_DIR, exist_ok=True)

def plot_daily_weather_separate(city_id, date, city_name):
    """
    Generate separate PNGs for multiple weather metrics:
    - Temperature (°C)
    - Humidity (%)
    - Wind speed (m/s)
    """

    # Fetch records from cleaned DB with correct column names
    records = execute_query_cleaned(
        "SELECT time, temp_c, humidity_perc, wind_speed_mps FROM current_weather WHERE city_id=%s AND date=%s",
        (city_id, date)
    )

    if not records:
        print(f"No weather data to plot for {city_name} on {date}")
        return

    df = pd.DataFrame(records, columns=["time", "temp_c", "humidity_perc", "wind_speed_mps"])

    # Convert time to string for matplotlib (avoids datetime.time errors)
    df["time_str"] = df["time"].apply(lambda t: t.strftime("%H:%M"))

    # Map DB columns to plot labels
    metrics = {
        "temp_c": "Temperature (°C)",
        "humidity_perc": "Humidity (%)",
        "wind_speed_mps": "Wind Speed (m/s)"
    }

    # Generate separate PNG for each metric
    for col, label in metrics.items():
        plt.figure(figsize=(10, 5))
        plt.plot(df["time_str"], df[col], marker="o")
        plt.title(f"{label} for {city_name} on {date}")
        plt.xlabel("Time")
        plt.ylabel(label)
        plt.grid(True)

        file_path = os.path.join(PLOT_DIR, f"{city_name}_{date}_{col}.png")
        plt.savefig(file_path)
        plt.close()
        print(f"Plot saved to {file_path}")
