# loads file from the env
import os                          # Provides functions to access environment variables and system functions
from dotenv import load_dotenv     # Allows loading variables from a .env file into environment variables
load_dotenv()                      # Reads key=value pairs from a .env file and sets them in the environment

# === API Configuration ===
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')                  # Weather API key (must be set in .env or system environment)
BASE_URL = os.getenv('BASE_URL', 'https://api.weatherapi.com/v1')  # Base URL for the weather API (defaults to WeatherAPI if not provided)

# === Database Configuration ===
DB = {
  'HOST': os.getenv('DB_HOST','localhost'),     # Database host (default: localhost)
  'PORT': int(os.getenv('DB_PORT',5432)),       # Database port (default: 5432 for PostgreSQL)
  'NAME': os.getenv('DB_NAME','weatherdb'),     # Database name (default: weatherdb)
  'USER': os.getenv('DB_USER','postgres'),      # Database user (default: postgres)
  'PASSWORD': os.getenv('DB_PASSWORD','postgres'),      # Database password (default: postgres)
}

# === Cities & Time Zones ===
CITIES_RAW = os.getenv('CITIES','').split('|')  # Get raw city list from environment variable, split by '|' into separate entries
CITIES = []                                     # Will hold processed city dictionaries

for entry in CITIES_RAW:                        # Loop through each raw city entry
    if not entry.strip(): continue              # Skip if the entry is empty or just whitespace
    name, tz = entry.split(',',1)               # Split each entry into city name and time zone (split only on first comma)
    CITIES.append({'name':name.strip(),         # Add a dictionary with city name (trimmed of spaces) ...
                   'tz': tz.strip()})           # ... and time zone (also trimmed)

# === Rate Limiting & Retry Settings ===
REQUESTS_PER_MINUTE = int(os.getenv('REQUESTS_PER_MINUTE', 50)) # Max number of API requests allowed per minute (default: 50)
RETRY_MAX = int(os.getenv('RETRY_MAX',3))                       # Maximum number of retry attempts on failed API calls (default: 3)
