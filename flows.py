# flows.py (at repo root)
from prefect import flow, task
from backend.pipelines.ingest import run_ingest
from backend.pipelines.transform_load import daily_summary
# from backend.pipelines.visualize import plot_daily_summary

# --------------------
# Prefect tasks
# --------------------
@task(retries=2, retry_delay_seconds=5)
def task_ingest():
    run_ingest()

@task
def task_transform_load(city_id: int, date: str):
    # Calls your daily_summary function
    return daily_summary(city_id, date)

@task
def task_visualize():
    plot_daily_summary()

# --------------------
# Flows
# --------------------
@flow(name="Hourly Weather Ingest Flow")
def hourly_ingest_flow():
    task_ingest()

@flow(name="Daily Weather Analysis Flow")
def daily_analysis_flow(city_id: int, date: str):
    # Optional: ingest before aggregation
    task_ingest()
    task_transform_load(city_id, date)
    task_visualize()

# --------------------
# Optional: CLI run
# --------------------
if __name__ == "__main__":
    # Example: run daily analysis for city 1 today
    from datetime import date
    daily_analysis_flow(city_id=1, date=str(date.today()))
