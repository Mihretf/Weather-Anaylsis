-- Create city table
CREATE TABLE IF NOT EXISTS city (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    region VARCHAR(100),
    country VARCHAR(100),
    time_zone VARCHAR(50),
    latitude FLOAT,
    longitude FLOAT,
    UNIQUE(name, region, country, time_zone, latitude, longitude)
);

-- Create current_weather table
CREATE TABLE IF NOT EXISTS current_weather (
    id SERIAL PRIMARY KEY,
    city_id INT REFERENCES city(id),
    date DATE NOT NULL,
    time TIME NOT NULL,
    temp_c FLOAT,
    wind_speed_kph FLOAT,
    wind_speed_mps FLOAT,
    wind_deg INT,
    humidity_perc INT,
    cloud_perc INT,
    precip_mm FLOAT,
    UNIQUE(city_id, date, time)
);

-- Create daily_weather_analyses table
CREATE TABLE IF NOT EXISTS daily_weather_analyses (
    id SERIAL PRIMARY KEY,
    city_id INT REFERENCES city(id),
    date DATE NOT NULL,
    max_temp_c FLOAT,
    min_temp_c FLOAT,
    avg_temp_c FLOAT,
    max_wind_speed_kph FLOAT,
    max_wind_speed_mps FLOAT,
    avg_wind_speed_kph FLOAT,
    avg_wind_speed_mps FLOAT,
    total_precip_mm FLOAT,
    avg_humidity_perc INT,
    sunrise TIME,
    sunset TIME,
    moonrise TIME,
    moonset TIME,
    moon_phase VARCHAR(50),
    UNIQUE(city_id, date)
);
