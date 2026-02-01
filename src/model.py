from sqlalchemy import text

def build_mart(engine):
    ddl = """
    CREATE TABLE IF NOT EXISTS mart_weather_daily (
      city TEXT NOT NULL,
      date DATE NOT NULL,
      avg_temp_c REAL,
      max_temp_c REAL,
      min_temp_c REAL,
      total_precip_mm REAL,
      avg_humidity_pct REAL,
      avg_wind_kph REAL,
      updated_at TIMESTAMPTZ DEFAULT NOW(),
      PRIMARY KEY (city, date)
    );
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))

    # Rebuild or upsert aggregates
    sql = """
    INSERT INTO mart_weather_daily (city, date, avg_temp_c, max_temp_c, min_temp_c, total_precip_mm, avg_humidity_pct, avg_wind_kph)
    SELECT
      city,
      date,
      AVG(temperature_c) AS avg_temp_c,
      MAX(temperature_c) AS max_temp_c,
      MIN(temperature_c) AS min_temp_c,
      COALESCE(SUM(precip_mm), 0) AS total_precip_mm,
      AVG(humidity_pct) AS avg_humidity_pct,
      AVG(wind_kph) AS avg_wind_kph
    FROM stg_weather_hourly
    GROUP BY city, date
    ON CONFLICT (city, date)
    DO UPDATE SET
      avg_temp_c = EXCLUDED.avg_temp_c,
      max_temp_c = EXCLUDED.max_temp_c,
      min_temp_c = EXCLUDED.min_temp_c,
      total_precip_mm = EXCLUDED.total_precip_mm,
      avg_humidity_pct = EXCLUDED.avg_humidity_pct,
      avg_wind_kph = EXCLUDED.avg_wind_kph,
      updated_at = NOW();
    """
    with engine.begin() as conn:
        conn.execute(text(sql))

def add_mart_indexes(engine):
    with engine.begin() as conn:
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_mart_city_date ON mart_weather_daily(city, date);"))
