import pandas as pd
import numpy as np
from backend.db import execute_query as execute_query_raw  # raw DB function
import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

# --- Connect to cleaned DB ---
def connect_cleaned_db():
    return psycopg2.connect(
        dbname=os.getenv("CLEAN_DB_NAME"),
        user=os.getenv("CLEAN_DB_USER"),
        password=os.getenv("CLEAN_DB_PASSWORD"),
        host=os.getenv("CLEAN_DB_HOST"),
        port=os.getenv("CLEAN_DB_PORT", 5432)
    )

def execute_query_clean(conn, query, params=None, fetch=False):
    """Execute a query on the cleaned DB."""
    with conn.cursor() as cur:
        cur.execute(query, params)
        if fetch:
            return cur.fetchall()
        conn.commit()

# --- Fetch raw data ---
def fetch_raw_data():
    print("Fetching raw data from raw DB...")
    records = execute_query_raw("SELECT * FROM current_weather")
    if not records:
        print("⚠️ No raw data found.")
        return pd.DataFrame()
    
    df = pd.DataFrame(records, columns=[
        "id", "city_id", "date", "time", "temp_c", "wind_speed_kph",
        "wind_speed_mps", "wind_deg", "humidity_perc", "cloud_perc", "precip_mm"
    ])
    print(f"✅ Retrieved {len(df)} rows from raw DB.")
    return df

# --- Clean / transform data ---
def clean_data(df):
    print("Cleaning data...")
    numeric_cols = [
        "temp_c", "wind_speed_kph", "wind_speed_mps", "wind_deg",
        "humidity_perc", "cloud_perc", "precip_mm"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).astype(float)

    # Drop duplicates by city/date/time
    df = df.drop_duplicates(subset=["city_id", "date", "time"])
    print(f"✅ {len(df)} rows after cleaning.")
    return df

# --- Insert cleaned data ---
def insert_cleaned_data(conn, df):
    print("Inserting cleaned data into cleaned DB...")
    for _, row in df.iterrows():
        execute_query_clean(
            conn,
            """
            INSERT INTO current_weather (id, city_id, date, time, temp_c, wind_speed_kph,
                                         wind_speed_mps, wind_deg, humidity_perc, cloud_perc, precip_mm)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (city_id, date, time) DO UPDATE SET
                temp_c = EXCLUDED.temp_c,
                wind_speed_kph = EXCLUDED.wind_speed_kph,
                wind_speed_mps = EXCLUDED.wind_speed_mps,
                wind_deg = EXCLUDED.wind_deg,
                humidity_perc = EXCLUDED.humidity_perc,
                cloud_perc = EXCLUDED.cloud_perc,
                precip_mm = EXCLUDED.precip_mm;
            """,
            tuple(row)
        )
    print("✅ Cleaned data successfully inserted or updated!")

# --- Main pipeline ---
def run_cleaning():
    raw_df = fetch_raw_data()
    if raw_df.empty:
        print("❌ No data to clean. Exiting.")
        return
    
    cleaned_df = clean_data(raw_df)
    conn_cleaned = connect_cleaned_db()
    insert_cleaned_data(conn_cleaned, cleaned_df)
    conn_cleaned.close()
    print("🎉 Cleaning pipeline completed successfully.")

if __name__ == "__main__":
    run_cleaning()
