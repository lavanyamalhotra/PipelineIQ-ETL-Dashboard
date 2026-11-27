# PipelineIQ — Project 70
Local educational prototype; not production deployment. The 500 supplied records are retained, and 4,500 synthetic rows extend the original timeline to 60 days. Original error counts are retained because row-level errors and execution failures are distinct. Failure labels use status, not errors_count. No real employee data is added.

## Start on macOS
Install and open Docker Desktop for Apple Silicon. Extract this archive, open Terminal in PipelineIQ, then run `docker compose up --build -d`. Check `docker compose ps` and `docker compose logs airflow`. The standalone Airflow startup logs show the local admin credentials (also obtainable with `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`). Open http://localhost:8080, log in, unpause and trigger `pipelineiq_ingest`. Wait for green task states. Open http://localhost:8501 and choose PostgreSQL. CSV preview is available before the first load. Stop using `docker compose down` (keeps database). Do not expose these demo credentials publicly.

## Local API demonstration
In a separate terminal in PipelineIQ run `python3 -m http.server 8765 --directory data --bind 127.0.0.1`. The included api_sample.json provides a small JSON list in the same schema. Restart containers with `SOURCE_API_URL=http://host.docker.internal:8765/api_sample.json docker compose up -d --force-recreate --no-deps airflow`; trigger DAG again. The sample reuses existing IDs, so total rows should remain 5000. API input is optional; the default CSV path is always run. The API server is a controlled fixture, not a live third-party API.

## Dashboard dependencies and local tests
Use the tested PyArrow pin `pyarrow==18.1.0` alongside NumPy 1.26.4. The light-mode update includes `dashboard/app.py` and `.streamlit/config.toml`. If restarting the dashboard after changing requirements, run `docker compose up -d --force-recreate --no-deps dashboard`.

## Local tests and charts
Use Python 3.11 in a virtual environment: `python3.11 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`, `python scripts/prepare.py`, `python scripts/eda.py`, `python -m pytest -q`. The generation script is deterministic. The supplied local screenshots verify three successful DAG runs, 5,000 database records, five accepted API records and the final light-mode interface. The first two DAG runs displayed a mean duration of about two seconds. Docker was not run in the authoring environment. Do not present historical duration_s as application execution time. Use a stopwatch for DAG wall time or Airflow task duration, and record environment, repeated trials and observed outcomes. Verify repeated ingestion remains 5000 unique IDs, audit rows grow, and invalid rows are rejected. Report any errors honestly.

## Submission
Submit source code, data/dataset.csv, data/data_dictionary.csv, scripts/eda.py and charts, final report, completed synopsis, signed ethical declaration, and 1–2 minute screen demo or live expo demo. Learner details and observed integration results are included in the final documents; mentor name is left blank. Confirm whether 5,000 or 10,000 records are expected; the provided prompt contains both targets. Disclose ChatGPT assistance in code, synthetic data and writing. Review and understand all code before submission.
