import pandas as pd
from sqlalchemy import create_engine, text

def pg_engine(pg: dict):
    url = f"postgresql+psycopg2://{pg['user']}:{pg['password']}@{pg['host']}:{pg['port']}/{pg['db']}"
    return create_engine(url, pool_pre_ping=True)

def create_staging_table(engine):
    ddl = """
    CREATE TABLE IF NOT EXISTS stg_weather_hourly (
      city TEXT NOT NULL,
      timestamp TIMESTAMPTZ NOT NULL,
      date DATE NOT NULL,
      hour SMALLINT NOT NULL,
      temperature_c REAL,
      humidity_pct REAL,
      precip_mm REAL,
      wind_kph REAL,
      ingested_at TIMESTAMPTZ DEFAULT NOW(),
      PRIMARY KEY (city, timestamp)
    );
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))

def upsert_staging(engine, df: pd.DataFrame):
    # Write into a temp table, then MERGE via ON CONFLICT (Postgres upsert)
    with engine.begin() as conn:
        conn.execute(text("CREATE TEMP TABLE tmp_weather_hourly (LIKE stg_weather_hourly INCLUDING DEFAULTS) ON COMMIT DROP;"))

    df2 = df.copy()
    # Make timestamp timezone-aware (assume local times; store as UTC or as-is consistently)
    # For simplicity, treat as UTC-naive -> Postgres will coerce; in real projects, be explicit.
    df2.to_sql("tmp_weather_hourly", engine, if_exists="append", index=False, method="multi", chunksize=2000)

    sql = """
    INSERT INTO stg_weather_hourly (city, timestamp, date, hour, temperature_c, humidity_pct, precip_mm, wind_kph)
    SELECT city, timestamp, date, hour, temperature_c, humidity_pct, precip_mm, wind_kph
    FROM tmp_weather_hourly
    ON CONFLICT (city, timestamp)
    DO UPDATE SET
      date = EXCLUDED.date,
      hour = EXCLUDED.hour,
      temperature_c = EXCLUDED.temperature_c,
      humidity_pct = EXCLUDED.humidity_pct,
      precip_mm = EXCLUDED.precip_mm,
      wind_kph = EXCLUDED.wind_kph,
      ingested_at = NOW();
    """
    with engine.begin() as conn:
        conn.execute(text(sql))

def add_indexes(engine):
    # Optimization: indexes for common filters/joins
    with engine.begin() as conn:
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stg_weather_date ON stg_weather_hourly(date);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stg_weather_city_date ON stg_weather_hourly(city, date);"))
