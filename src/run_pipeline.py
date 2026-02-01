from datetime import date
from src.config import CONFIG
from src.ingest import fetch_open_meteo, write_raw
from src.transform import transform_raw_to_df, write_processed_parquet
from src.load import pg_engine, create_staging_table, upsert_staging, add_indexes
from src.model import build_mart, add_mart_indexes

def main():
    city = CONFIG["location"]["city"]
    lat = CONFIG["location"]["lat"]
    lon = CONFIG["location"]["lon"]
    tz = CONFIG["location"]["tz"]
    raw_dir = CONFIG["paths"]["raw_dir"]
    processed_dir = CONFIG["paths"]["processed_dir"]
    run_date = date.today().isoformat()

    print("1) Ingest")
    payload = fetch_open_meteo(lat, lon, tz)
    raw_path = write_raw(payload, raw_dir, city)
    print(f"   Raw saved: {raw_path}")

    print("2) Transform")
    df = transform_raw_to_df(raw_path, city)
    pq_path = write_processed_parquet(df, processed_dir, run_date, city)
    print(f"   Processed saved: {pq_path} rows={len(df)}")

    print("3) Load to Postgres (staging)")
    engine = pg_engine(CONFIG["pg"])
    create_staging_table(engine)
    upsert_staging(engine, df)
    add_indexes(engine)
    print("   Loaded to stg_weather_hourly")

    print("4) Build mart (analytics)")
    build_mart(engine)
    add_mart_indexes(engine)
    print("   Built mart_weather_daily")

    print("DONE ✅")

if __name__ == "__main__":
    main()
