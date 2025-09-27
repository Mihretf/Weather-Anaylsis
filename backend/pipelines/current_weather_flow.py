from prefect import flow, task
from backend.pipelines.ingest import run_ingest

@task(retries=2, retry_delay_seconds=5)
def ingest_task():
    run_ingest()

@flow
def current_weather_flow():
    ingest_task()
