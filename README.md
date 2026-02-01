Weather Data Engineering Pipeline
=================================

Open-Meteo → Python → Parquet → PostgreSQL → Analytics Mart

A fully containerised end-to-end data pipeline that ingests weather forecast data, applies data engineering best practices, and builds an analytics-ready warehouse table.

Project Goal
==============

A simple data processing pipeline that including:

- API ingestion
- Data lake storage (raw + processed)
- ETL transformations
- Relational data modelling
- Incremental loading
- Containerisation (Docker)
- Analytics mart design

Architecture
==============

Data Flow

Open-Meteo API
      ↓
Raw JSON (Data Lake - Bronze)
      ↓
Parquet (Clean Layer - Silver)
      ↓
Postgres Staging Tables
      ↓
Analytics Mart (Gold)


Data Source
==============

Open-Meteo Forecast API: Free weather forecast API with no API key required.

Fields used: Temperature (°C), Humidity (%), Precipitation (mm), Wind speed (kph)

Link : https://open-meteo.com/en/docs

Tech Stack
==============

Area	                   Tool
Language	             Python 3.11
Storage (lake)	         JSON + Parquet
Database	             PostgreSQL 16
Transformation	         Pandas + SQL
Orchestration	         Custom Python pipeline
Containerisation	     Docker + Docker Compose


Pipeline Stages
=================

1. Ingest: Pulls hourly forecast data from Open-Meteo API.

    Output: data/raw/dt=YYYY-MM-DD/kigali_open_meteo.json

2. Transform: Cleans and reshapes data into analytics-friendly format.

    Output: data/processed/dt=YYYY-MM-DD/kigali_weather_hourly.parquet

3. Load (Staging): Loads structured data into Postgres staging table: stg_weather_hourly


4. Analytics Mart: Builds daily aggregated dataset: mart_weather_daily

This table is ready for dashboards or BI tools.

Run the Project
====================

docker compose up --build

Pipeline runs automatically and performs:

✔ Ingest
✔ Transform
✔ Load
✔ Build mart

Connect to Database
==========================

docker exec -it chaiexercise-db-1 psql -U dev -d weather


Useful queries:

SELECT COUNT(*) FROM stg_weather_hourly;
SELECT * FROM mart_weather_daily;

Project Structure
=====================

src/
 ├── ingest.py       # API extraction
 ├── transform.py    # Data cleaning
 ├── load.py         # Database load logic
 ├── model.py        # Mart SQL
 └── run_pipeline.py # Orchestrator



🔮 Future Improvements

- Add Airflow orchestration

- Add incremental load logic

- Add tests

- Add dashboard (Power BI / Metabase)