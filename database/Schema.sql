
-- EV Charging Analytics Data Warehouse
-- Database: EV_Charging_DW
-- Schema: Star Schema

-- 1. Date Dimension
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    day INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    quarter INTEGER,
    year INTEGER,
    day_of_week VARCHAR(20),
    is_weekend BOOLEAN
);

-- 2. Time Dimension
CREATE TABLE IF NOT EXISTS dim_time (
    time_key INTEGER PRIMARY KEY,
    hour INTEGER NOT NULL,
    minute INTEGER,
    time_period VARCHAR(30)
);

-- 3. Charger Dimension
CREATE TABLE IF NOT EXISTS dim_charger (
    charger_key SERIAL PRIMARY KEY,
    charger_id VARCHAR(100) NOT NULL,
    charger_company VARCHAR(150),
    charger_type VARCHAR(100)
);

-- 4. Location Dimension
CREATE TABLE IF NOT EXISTS dim_location (
    location_key SERIAL PRIMARY KEY,
    location_name VARCHAR(150) NOT NULL
);

-- 5. User Dimension
CREATE TABLE IF NOT EXISTS dim_user (
    user_key SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL
);

-- 6. Charging Session Fact Table
CREATE TABLE IF NOT EXISTS fact_charging_session (
    session_key BIGSERIAL PRIMARY KEY,
    user_key INTEGER REFERENCES dim_user(user_key),
    charger_key INTEGER REFERENCES dim_charger(charger_key),
    location_key INTEGER REFERENCES dim_location(location_key),
    start_date_key INTEGER REFERENCES dim_date(date_key),
    start_time_key INTEGER REFERENCES dim_time(time_key),
    end_date_key INTEGER REFERENCES dim_date(date_key),
    end_time_key INTEGER REFERENCES dim_time(time_key),
    duration NUMERIC(12, 2),
    demand NUMERIC(12, 2)
);

-- Indexes for analytical queries
CREATE INDEX IF NOT EXISTS idx_fact_start_date
ON fact_charging_session(start_date_key);

CREATE INDEX IF NOT EXISTS idx_fact_location
ON fact_charging_session(location_key);

CREATE INDEX IF NOT EXISTS idx_fact_charger
ON fact_charging_session(charger_key);

CREATE INDEX IF NOT EXISTS idx_fact_user
ON fact_charging_session(user_key);
