import pandas as pd
import matplotlib.pyplot as plt
from backend.db import execute_query as execute_query_cleaned
import os

BASE_PLOT_DIR = "plots"
SINGULAR_DIR = os.path.join(BASE_PLOT_DIR, "singular")
HISTORICAL_DIR = os.path.join(BASE_PLOT_DIR, "historical")
os.makedirs(SINGULAR_DIR, exist_ok=True)
os.makedirs(HISTORICAL_DIR, exist_ok=True)

def plot_weather(city_id, date, city_name, folder_path):
    """Generate separate and combined plots for a city on a given date."""
    city_dir = os.path.join(folder_path, city_name)
    os.makedirs(city_dir, exist_ok=True)

    records = execute_query_cleaned(
        "SELECT time, temp_c, humidity_perc, wind_speed_mps FROM current_weather WHERE city_id=%s AND date=%s",
        (city_id, date)
    )
    if not records:
        print(f"No weather data for {city_name} on {date}")
        return

    df = pd.DataFrame(records, columns=["time", "temp_c", "humidity_perc", "wind_speed_mps"])
    df["time_str"] = df["time"].apply(lambda t: t.strftime("%H:%M"))

    # --- Separate metric plots ---
    metrics = {
        "temp_c": "Temperature (°C)",
        "humidity_perc": "Humidity (%)",
        "wind_speed_mps": "Wind Speed (m/s)"
    }
    for col, label in metrics.items():
        file_path = os.path.join(city_dir, f"{date}_{col}.png")
        if os.path.exists(file_path):
            print(f"Skipping existing plot: {file_path}")
            continue

        plt.figure(figsize=(10, 5))
        plt.plot(df["time_str"], df[col], marker="o")
        plt.title(f"{label} for {city_name} on {date}")
        plt.xlabel("Time")
        plt.ylabel(label)
        plt.grid(True)
        plt.savefig(file_path)
        plt.close()
        print(f"Plot saved to {file_path}")

    # --- Combined plot ---
    combined_path = os.path.join(city_dir, f"{date}_combined.png")
    if not os.path.exists(combined_path):
        plt.figure(figsize=(12, 6))
        plt.plot(df["time_str"], df["temp_c"], marker="o", label="Temperature (°C)")
        plt.plot(df["time_str"], df["humidity_perc"], marker="s", label="Humidity (%)")
        plt.plot(df["time_str"], df["wind_speed_mps"], marker="^", label="Wind Speed (m/s)")
        plt.title(f"Weather Metrics for {city_name} on {date}")
        plt.xlabel("Time")
        plt.ylabel("Value")
        plt.grid(True)
        plt.legend()
        plt.savefig(combined_path)
        plt.close()
        print(f"Combined plot saved to {combined_path}")
    else:
        print(f"Skipping existing combined plot: {combined_path}")


if __name__ == "__main__":
    # Fetch all cities
    cities = execute_query_cleaned("SELECT id, name FROM city", fetch=True)

    # --- Singular plots (latest date) ---
    latest_date = execute_query_cleaned("SELECT MAX(date) FROM current_weather", fetch=True)[0][0]
    print(f"Generating singular plots for latest date: {latest_date}")
    for city_id, city_name in cities:
        plot_weather(city_id, latest_date, city_name, SINGULAR_DIR)

    # --- Historical plots (all dates) ---
    all_dates = execute_query_cleaned("SELECT DISTINCT date FROM current_weather ORDER BY date", fetch=True)
    print(f"Generating historical plots for {len(all_dates)} dates")
    for date_tuple in all_dates:
        date = date_tuple[0]
        for city_id, city_name in cities:
            plot_weather(city_id, date, city_name, HISTORICAL_DIR)
