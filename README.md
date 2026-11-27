# PipelineIQ — ETL Monitoring Dashboard

PipelineIQ is a data pipeline and monitoring dashboard designed
to automate data ingestion, transformation, validation and
visualisation using Apache Airflow and PostgreSQL.

Developed as part of HCLTech Career Shaper Industry Project 70.

## Features

- Automated CSV and REST-style API ingestion
- Data validation and duplicate prevention
- Scheduled ETL workflows using Apache Airflow
- Interactive pipeline monitoring dashboard
- Execution status and failure rate analysis
- Pipeline, status and date range filters
- Searchable execution logs and CSV export
- Ingestion audit trail with SHA-256 source tracking

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Workflow Orchestration | Apache Airflow |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Dashboard | Streamlit, Plotly |
| Deployment | Docker Compose |
| Testing | Pytest |

## Dataset and Results

| Metric | Result |
|---|---:|
| Historical execution records | 5,000 |
| Historical pipelines | 10 |
| Dataset coverage | 60 days |
| Historical success rate | 96.88% |
| Historical failure rate | 3.00% |
| Successful Airflow runs | 3/3 |
| API records accepted | 5 |
| Unit tests passed | 3/3 |

The dataset contains 500 supplied records and 4,500 synthetic
records. Historical processing metrics do not represent actual
application performance.

## Getting Started

### Prerequisites

- Docker Desktop
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/lavanyamalhotra/PipelineIQ-ETL-Dashboard.git
cd PipelineIQ-ETL-Dashboard
```

Start the application:

```bash
docker compose up --build -d
```

### Access the Application

| Service | URL |
|---|---|
| Apache Airflow | http://localhost:8080 |
| PipelineIQ Dashboard | http://localhost:8501 |

Retrieve the local Airflow admin password:

```bash
docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
```

Log in to Airflow, enable and trigger `pipelineiq_ingest`.
Once the tasks complete successfully, open the dashboard
and select PostgreSQL.

### Optional API Demonstration

Start the local sample API in a separate terminal:

```bash
python3 -m http.server 8765 --directory data --bind 127.0.0.1
```

Configure Airflow and trigger the DAG again:

```bash
SOURCE_API_URL=http://host.docker.internal:8765/api_sample.json docker compose up -d --force-recreate --no-deps airflow
```

### Run Tests

```bash
docker compose exec dashboard python -m pytest /app/tests -v -p no:cacheprovider
```

### Stop the Application

```bash
docker compose down
```

## Dashboard Preview

![PipelineIQ Dashboard](reports/screenshots/Dashboard_01_Overview.png)

## Project Architecture

![System Architecture](reports/architecture.png)

## Project Structure

```text
PipelineIQ/
├── dashboard/          # Streamlit application
├── dags/               # Airflow workflows
├── data/               # Dataset and API sample
├── scripts/            # ETL, preprocessing and EDA
├── tests/              # Unit tests
├── reports/            # Documentation and results
├── .streamlit/         # Dashboard configuration
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Academic Information

**Learner:** Lavanya Malhotra  
**Institution:** ABES Engineering College  
**Programme:** B.Tech CSE  
**Project:** HCLTech Career Shaper — Project 70

## Disclaimer

This project is an educational prototype using synthetic data
and a controlled local API. AI assistance was used in
development, dataset generation and documentation.
