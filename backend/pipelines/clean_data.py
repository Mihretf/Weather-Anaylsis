import pandas as pd
import numpy as np
from backend.db import execute_query as execute_query_raw  # for raw DB
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

# --- Connect to the cleaned DB ---
conn_cleaned = psycopg2.connect(
    dbname=os.getenv("DB_CLEANED_NAME"),  # <- NEW environment variable for cleaned DB
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT", 5432)
)

def execute_query_clean(query, params=None, fetch=True):
    """Execute a query on the cleaned DB."""
    with conn_cleaned.cursor() as cur:
        cur.execute(query, params)
        if fetch:
            try:
                return cur.fetchall()
            except psycopg2.ProgrammingError:
                conn_cleaned.commit()
                return None
        else:
            conn_cleaned.commit()
            return None

# --- Fetch raw data ---
def fetch_raw_data():
    records = execute_query_raw("SELECT * FROM current_weather")
    if not records:
        print("No raw data found.")
        return pd.DataFrame()  # return empty DataFrame instead of []
    df = pd.DataFrame(records, columns=[
        "id","city_id","date","time","temp_c","wind_speed_kph","wind_speed_mps",
        "wind_deg","humidity_perc","cloud_perc","precip_mm"
    ])
    return df

# --- Clean / transform data ---
def clean_data(df):
    """Convert numeric columns to floats to prevent insertion errors."""
    numeric_cols = ["temp_c","wind_speed_kph","wind_speed_mps","wind_deg",
                    "humidity_perc","cloud_perc","precip_mm"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).astype(float)
    return df

# --- Insert cleaned data into cleaned DB ---
def insert_cleaned_data(df):
    for _, row in df.iterrows():
        execute_query_clean(
            """
            INSERT INTO current_weather (id, city_id, date, time, temp_c, wind_speed_kph,
                                         wind_speed_mps, wind_deg, humidity_perc, cloud_perc, precip_mm)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(id) DO UPDATE SET
                temp_c=EXCLUDED.temp_c,
                wind_speed_kph=EXCLUDED.wind_speed_kph,
                wind_speed_mps=EXCLUDED.wind_speed_mps,
                wind_deg=EXCLUDED.wind_deg,
                humidity_perc=EXCLUDED.humidity_perc,
                cloud_perc=EXCLUDED.cloud_perc,
                precip_mm=EXCLUDED.precip_mm
            """,
            tuple(row)
        )
    print("Cleaned data inserted into cleaned DB.")

# --- Main pipeline ---
def run_cleaning():
    print("Fetching raw data from raw DB...")
    raw_df = fetch_raw_data()
    if raw_df.empty:
        print("No data to clean.")
        return
    print(f"Found {len(raw_df)} rows of raw data.")
    cleaned_df = clean_data(raw_df)
    print(f"{len(cleaned_df)} rows after cleaning.")
    insert_cleaned_data(cleaned_df)

if __name__ == "__main__":
    run_cleaning()
