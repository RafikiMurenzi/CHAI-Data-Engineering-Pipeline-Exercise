import os

def env(key: str, default: str | None = None) -> str:
    val = os.getenv(key, default)
    if val is None or val == "":
        raise ValueError(f"Missing required env var: {key}")
    return val

CONFIG = {
    "pg": {
        "host": env("POSTGRES_HOST"),
        "port": env("POSTGRES_PORT", "5432"),
        "user": env("POSTGRES_USER"),
        "password": env("POSTGRES_PASSWORD"),
        "db": env("POSTGRES_DB"),
    },
    "location": {
        "city": env("CITY", "Kigali"),
        "lat": float(env("LAT")),
        "lon": float(env("LON")),
        "tz": env("TZ", "Africa/Kigali"),
    },
    "paths": {
        "raw_dir": "data/raw",
        "processed_dir": "data/processed",
    }
}

