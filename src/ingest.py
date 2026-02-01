import json
from datetime import date
from pathlib import Path
import requests

def fetch_open_meteo(lat: float, lon: float, tz: str) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,windspeed_10m",
        "timezone": tz
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def write_raw(payload: dict, raw_dir: str, city: str) -> str:
    run_date = date.today().isoformat()
    folder = Path(raw_dir) / f"dt={run_date}"
    folder.mkdir(parents=True, exist_ok=True)

    out_path = folder / f"{city.lower()}_open_meteo.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(out_path)
