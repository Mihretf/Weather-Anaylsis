import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT", 5432)
)

CLEANED_DB = {
    "dbname": "cleaned_weather_db",
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "your_password"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432")
}

def execute_query(query, params=None, fetch=True):
    with conn.cursor() as cur:
        cur.execute(query, params)
        if fetch:
            try:
                return cur.fetchall()
            except psycopg2.ProgrammingError:
                conn.commit()
                return None
        else:
            conn.commit()
            return None



