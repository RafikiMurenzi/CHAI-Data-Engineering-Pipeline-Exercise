import json
from pathlib import Path
import pandas as pd

def transform_raw_to_df(raw_json_path: str, city: str) -> pd.DataFrame:
    payload = json.loads(Path(raw_json_path).read_text(encoding="utf-8"))

    hourly = payload.get("hourly", {})
    df = pd.DataFrame({
        "timestamp": pd.to_datetime(hourly.get("time", []), utc=False),
        "temperature_c": hourly.get("temperature_2m", []),
        "humidity_pct": hourly.get("relative_humidity_2m", []),
        "precip_mm": hourly.get("precipitation", []),
        "wind_kph": hourly.get("windspeed_10m", []),
    })

    # Light cleaning / normalization
    df["city"] = city
    df = df.dropna(subset=["timestamp"])
    df["temperature_c"] = pd.to_numeric(df["temperature_c"], errors="coerce")
    df["humidity_pct"] = pd.to_numeric(df["humidity_pct"], errors="coerce")
    df["precip_mm"] = pd.to_numeric(df["precip_mm"], errors="coerce")
    df["wind_kph"] = pd.to_numeric(df["wind_kph"], errors="coerce")

    # Basic enrichment
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df = df.drop_duplicates(subset=["city", "timestamp"])
    return df

def write_processed_parquet(df, processed_dir: str, run_date: str, city: str) -> str:
    out_folder = Path(processed_dir) / f"dt={run_date}"
    out_folder.mkdir(parents=True, exist_ok=True)
    out_path = out_folder / f"{city.lower()}_weather_hourly.parquet"
    df.to_parquet(out_path, index=False)
    return str(out_path)
