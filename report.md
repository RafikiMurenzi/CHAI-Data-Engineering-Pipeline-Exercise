Data Pipeline Design Report
=============================

Project: Health Data Engineering Pipeline
Author: Rafiki Murenzi

1. Project Objective
====================

The goal of this project was to design and implement a containerized end-to-end data pipeline that:

- Ingests external public data
- Processes and standardizes it
- Loads it into a relational database
- Builds an analytical data mart
- Runs automatically via orchestration

The focus was on clean architecture, reproducibility, and production-style design rather than only writing scripts.

2. High-Level Architecture
==========================

Public API (World Bank Health Indicators)
            │
            ▼
     Ingestion Layer (Python)
            │
            ▼
        Raw Data (JSON)
            │
            ▼
   Transformation Layer (Parquet)
            │
            ▼
    Staging Layer (Postgres - stg_health_long)
            │
            ▼
      Mart Layer (mart_health_country_year)
            │
            ▼
        Analytics / BI Ready


The system follows a modern layered data architecture.

3. Design Choices
=================

Layered Architecture:

* The pipeline uses three logical layers:

Layer	               Purpose
Raw	                   Exact copy of source data
Staging	               Cleaned, normalized dataset
Mart	               Aggregated, analysis-ready dataset

This structure improves: - Traceability
                         - Reproducibility
                         - Data quality control

* Technology Stack

Component	                               Tool	                                  Reason
Orchestration	                        Airflow (Dockerized)	            Workflow automation
Database	                            PostgreSQL	                        Reliable relational warehouse
Processing	                            Python (Pandas + SQLAlchemy)	    Flexible transformation
Storage Format	                        Parquet	                            Efficient columnar storage
Containerization	                    Docker + docker-compose	            Reproducibility

4. Pipeline Stages
======================

1. Ingestion: - Data pulled from World Bank API
              - Stored as raw JSON
              - Guarantees source reproducibility

2. Transformation: - JSON → Structured tabular format
                   - Saved as Parquet for performance
                   - Standardized schema applied

3. Load to Staging: - Data loaded into stg_weather_hourly
                    - Maintains normalized hourly weather records

4. Mart Build

mart_weather_daily created using aggregation logic:

Column	              Description
city	              Location name
date	              Observation date
avg_temp_c	          Average daily temperature
max_temp_c	          Maximum daily temperature
min_temp_c	          Minimum daily temperature
total_precip_mm	      Total daily precipitation
avg_humidity_pct	  Average daily humidity
avg_wind_kph	      Average daily wind speed

This table is optimized for analytics.


5. Optimization Strategies
===========================

Strategy	                                        Benefit
Columnar Parquet storage	                        Faster transformation reads
Batch loading	                                    Reduced DB overhead
Idempotent SQL	                                    Safe re-runs
Containerized environment	                        Consistent execution
Layer separation	                                Easier debugging



6. Orchestration Strategy
===========================

Airflow orchestrates:

        ingest_weather_data
              ↓
        transform_weather_data
              ↓
        load_to_staging
              ↓
        build_weather_mart


Benefits: - Fully automated runs
          - Retry on failure
          - Dependency management
          - Scheduling ready


7. Scalability Considerations
================================

This pipeline can scale by: - Adding new cities
                            - Introducing partitioning by date
                            - Moving storage to cloud (S3/GCS)
                            - Using a distributed engine (Spark)
                            - Expanding marts for BI use cases



9. Conclusion
=================

This project demonstrates:

    - End-to-end pipeline design
    - Modern data engineering patterns
    - Orchestration fundamentals
    - Data modeling for analytics

The system is production-style, automated, and scalable.