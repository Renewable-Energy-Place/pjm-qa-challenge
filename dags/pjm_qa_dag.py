from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator


default_args = {
    "owner": "replace",
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
}


def run_qa_validator():
    # TODO: update paths as needed for your Airflow environment
    import sys
    sys.path.insert(0, "/opt/airflow")
    from qa_validator import load_data, validate, write_report
    rows = load_data("/opt/airflow/data/pjm_projects.csv")
    violations = validate(rows)
    write_report(violations, "/opt/airflow/data/qa_report.csv")
    print(f"{len(violations)} violations written to qa_report.csv")


with DAG(
    dag_id="pjm_qa_validator",
    default_args=default_args,
    schedule_interval="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["replace", "pjm", "qa"],
) as dag:

    qa_task = PythonOperator(
        task_id="run_qa_validator",
        python_callable=run_qa_validator,
    )
