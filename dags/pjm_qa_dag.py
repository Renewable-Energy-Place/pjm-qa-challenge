from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.models import Variable


default_args = {
    "owner": "replace",
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
}

# run this command so Variable.get("PROJECT_ROOT") doesnt break
# $ airflow variables set PROJECT_ROOT path-to-directory
def run_qa_validator():
    import sys
    project_root = Variable.get("PROJECT_ROOT")
    sys.path.insert(0, project_root)
    from qa_validator import load_data, validate, write_report
    rows = load_data(f"{project_root}/data/pjm_projects.csv")
    violations = validate(rows)
    write_report(violations, f"{project_root}/data/qa_report.csv")
    print(f"{len(violations)} violations written to qa_report.csv")


with DAG(
    dag_id="pjm_qa_validator",
    default_args=default_args,
    schedule="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["replace", "pjm", "qa"],
) as dag:

    qa_task = PythonOperator(
        task_id="run_qa_validator",
        python_callable=run_qa_validator,
    )
