from prefect import flow, task
from datetime import datetime
from backend.pipelines.ingest import run_ingest
from backend.pipelines.transform_load import daily_summary
from backend.pipelines.visualize import plot_daily_summary

@task(retries=2, retry_delay_seconds=5)
def task_ingest():
    run_ingest()

@task
def task_transform_load():
    return daily_summary()

@task
def task_visualize():
    plot_daily_summary()

@flow(name="Hourly Weather Ingest Flow")
def hourly_ingest_flow():
    task_ingest()

@flow(name="Daily Weather Analysis Flow")
def daily_analysis_flow():
    task_ingest()          # Optional: capture last hour before aggregation
    task_transform_load()
    task_visualize()
