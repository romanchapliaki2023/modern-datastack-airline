from datetime import datetime, timedelta
import os
import sys

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

# Додаємо шлях до папки scripts, щоб імпортувати data_generator.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "scripts")))
from data_generator import load_data_to_dwh  # noqa: E402

default_args = {
    "owner": "data_engineer",
    "depends_on_past": False,
    "start_date": datetime(2026, 1, 1),
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

# Шляхи всередині контейнера Airflow (можна перевизначити через env)
DBT_PROJECT_DIR = os.getenv("DBT_PROJECT_DIR", "/opt/airflow/airline_dbt")
DBT_PROFILES_DIR = os.getenv("DBT_PROFILES_DIR", "/opt/airflow/airline_dbt")
DBT_BIN = os.getenv("DBT_BIN", "/opt/airflow/dbt_venv/bin/dbt")

with DAG(
    dag_id="airline_elt_pipeline",
    default_args=default_args,
    description="Конвеєр завантаження, трансформації та тестування даних авіакомпанії (ELT + Data Quality Gates)",
    schedule="@daily",
    catchup=False,
    tags=["airline", "elt", "dbt"],
) as dag:
    # Task 1: Генерація та завантаження сирих даних у схему raw (ЛР №1)
    extract_load_task = PythonOperator(
        task_id="extract_and_load_raw_data",
        python_callable=load_data_to_dwh,
    )

    # Task 2: Побудова staging views та marts tables у схемі analytics (ЛР №2)
    dbt_run_task = BashOperator(
        task_id="dbt_run_transformations",
        bash_command=(
            f"{DBT_BIN} run "
            f"--project-dir {DBT_PROJECT_DIR} "
            f"--profiles-dir {DBT_PROFILES_DIR}"
        ),
    )

    # Task 3: Data Quality Gate — перевірка тестів dbt (ЛР №3)
    dbt_test_task = BashOperator(
        task_id="dbt_test_data_quality",
        bash_command=(
            f"{DBT_BIN} test "
            f"--project-dir {DBT_PROJECT_DIR} "
            f"--profiles-dir {DBT_PROFILES_DIR}"
        ),
    )

    # Послідовність виконання: Extract/Load -> Transform -> Test
    extract_load_task >> dbt_run_task >> dbt_test_task