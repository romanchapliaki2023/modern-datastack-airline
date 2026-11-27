# Modern Data Stack — Airline DWH (Варіант №22)

Навчальний проєкт із дисципліни **«Технології сховищ даних»**, що реалізує повний ELT-конвеєр (Extract, Load, Transform) з автоматизованою оркестрацією та перевіркою якості даних для предметної області **«Авіакомпанія»**.

## Стек технологій

* **Генерація та завантаження (ЛР №1):** Python 3.12 (`pandas`, `Faker`, `SQLAlchemy`, `psycopg2-binary`)
* **Сховище даних (DWH):** PostgreSQL 15 у Docker (`airline_dwh_postgres`)
* **Трансформація та тестування (ЛР №2):** dbt Core (`dbt-postgres`) — схема «Зірка» (Star Schema)
* **Оркестрація (ЛР №3):** Apache Airflow 2.10.5 у Docker (`airline_airflow`)
* **Середовище:** Windows 10 (PowerShell), Docker Desktop

## Архітектура ELT-конвеєра

```text
[ Python: data_generator.py ]
              │  Extract & Load (ідемпотентний TRUNCATE + append)
              ▼
[ PostgreSQL: схема raw (6 таблиць) ]
              │  Transform (dbt run)
              ▼
[ PostgreSQL: схема analytics ]
  ├── Staging (6 Views: очищення, приведення типів, обробка NULL)
  └── Data Marts (6 Tables: 3 Dimensions + 3 Facts — Схема «Зірка»)
              │  Data Quality Gate (dbt test)
              ▼
[ Перевірка unique / not_null у models/staging/schema.yml ]

* Автоматизація всього ланцюга: Apache Airflow DAG `airline_elt_pipeline`
```

---

## Послідовність дій і команд для запуску (ЛР №1, №2, №3)

Усі команди нижче призначені для **Windows PowerShell**. Перед початком запустіть **Docker Desktop** і дочекайтеся статусу **Engine running**.

### Етап 0. Підготовка середовища (виконується один раз)

1. Склонуйте репозиторій та перейдіть у папку проєкту (або просто перейдіть у вже існуючу локальну папку):

```powershell
git clone [https://github.com/romanchapliaki2023/modern-datastack-airline.git](https://github.com/romanchapliaki2023/modern-datastack-airline.git)
cd modern-datastack-airline
```

*(Якщо проєкт уже локально на диску: `cd "D:\4 kurs 1 sem\tsd\modern-datastack-airline"`.)*

2. Створіть віртуальне середовище Python, активуйте його та встановіть залежності:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

### Етап 1. Запуск Лабораторної роботи №1 (Data Ingestion у схему `raw`)

1. Запустіть контейнер PostgreSQL 15 у фоновому режимі:

```powershell
docker compose up -d dwh_postgres
docker compose ps
```

Переконайтеся, що контейнер `airline_dwh_postgres` має статус **`Up (healthy)`**.

2. Активуйте `venv` (якщо ще не активовано) та запустіть генератор і завантажувач даних:

```powershell
.\venv\Scripts\Activate.ps1
python data_generator.py
```

Скрипт згенерує та ідемпотентно завантажить 6 таблиць у схему `raw` бази `airline_dwh` (`airports`, `passengers`, `flights`, `bookings`, `baggage_claims`, `reviews`).

3. **(Перевірка ЛР №1)** Переконайтеся, що таблиці створено та заповнено в PostgreSQL:

```powershell
docker exec -it airline_dwh_postgres psql -U admin -d airline_dwh -c "SELECT table_name FROM information_schema.tables WHERE table_schema = 'raw' ORDER BY table_name;"
```

---

### Етап 2. Запуск Лабораторної роботи №2 (Трансформація в dbt — схема `analytics`)

1. У тому самому вікні PowerShell (з активованим `venv` і запущеним `airline_dwh_postgres`) вкажіть шлях до `profiles.yml` та перевірте підключення dbt до бази даних:

```powershell
$env:DBT_PROFILES_DIR = "$PWD\airline_dbt"
dbt debug --project-dir ".\airline_dbt"
```

Усі перевірки мають завершитися зі статусом **`All checks passed!`**.

2. Запустіть побудову staging-представлень (6 Views) та аналітичних вітрин (6 Tables — Схема «Зірка»):

```powershell
dbt run --project-dir ".\airline_dbt"
```

3. Запустіть Data Quality тести (`unique`, `not_null` із `airline_dbt/models/staging/schema.yml`):

```powershell
dbt test --project-dir ".\airline_dbt"
```

У підсумку всі моделі та тести мають завершитися без помилок (`ERROR=0`).

4. **(Перевірка ЛР №2)** Перевірте створені представлення й таблиці у схемі `analytics`:

```powershell
docker exec -it airline_dwh_postgres psql -U admin -d airline_dwh -c "SELECT table_name, table_type FROM information_schema.tables WHERE table_schema = 'analytics' ORDER BY table_type, table_name;"
```

---

### Етап 3. Запуск Лабораторної роботи №3 (Оркестрація в Apache Airflow)

Оскільки Apache Airflow нативно не підтримує Windows, його розгорнуто у Docker-контейнері `airline_airflow` разом з ізольованим середовищем `dbt-postgres` (`/opt/airflow/dbt_venv`) та підключенням до `airline_dwh_postgres`.

1. Зберіть образ Airflow та підніміть обидва контейнери (`dwh_postgres` + `airflow`):

```powershell
docker compose up -d --build
docker compose ps
```

*(Якщо під час збірки на Windows виникне конфлікт BuildKit Bake, виконайте перед збіркою `$env:COMPOSE_BAKE = "false"` і повторіть `docker compose up -d --build`.)*

2. Зачекайте **20–40 секунд** на ініціалізацію Airflow та отримайте згенерований пароль адміністратора:

```powershell
docker exec airline_airflow cat /opt/airflow/standalone_admin_password.txt
```

3. Виконайте запуск конвеєра у веб-інтерфейсі Airflow:
   1. Відкрийте у браузері **`http://localhost:8080`**.
   2. Увійдіть із логіном **`admin`** та паролем із попереднього кроку.
   3. У списку DAG-ів знайдіть **`airline_elt_pipeline`**.
   4. Увімкніть DAG перемикачем зліва (**Unpause**).
   5. Натисніть кнопку **Trigger DAG** (іконка ▶ справа).
   6. Клікніть на назву **`airline_elt_pipeline`** і перейдіть на вкладку **Graph**.
   7. Дочекайтеся, поки всі 3 завдання послідовно стануть темно-зеленими (**Success**):
      * `extract_and_load_raw_data` → `dbt_run_transformations` → `dbt_test_data_quality`.

---

### Керування контейнерами та повторний запуск ЛР №1–2

* **Зупинити лише Airflow** (залишити PostgreSQL працювати для ЛР №1–2):
  ```powershell
  docker compose stop airflow
  ```
* **Зупинити всі контейнери** (дані БД збережуться у Docker volume `pgdata`):
  ```powershell
  docker compose down
  ```
* **Якщо після запуску dbt у Docker локальний `dbt run` свариться на кеш у `target/`:**
  ```powershell
  dbt clean --project-dir ".\airline_dbt"
  dbt run --project-dir ".\airline_dbt"
  ```

---

## Опис шарів даних та структури проєкту

### 1. Сирий шар (`raw` — ЛР №1)

| Таблиця | Тип | Рядків | Навмисні дефекти («брудні» дані) |
| :--- | :--- | :---: | :--- |
| `raw.airports` | Dimension | 30 | Унікальні 3-літерні IATA-коди |
| `raw.passengers` | Dimension | 1 000 | ~10% `NULL` у `email`, ~5% `NULL` у `passport_number` |
| `raw.flights` | Dimension | 200 | ~3% `NULL` у `base_price` |
| `raw.bookings` | Fact | 5 000 | ~1% `NULL` та ~1% від'ємних значень `ticket_price` |
| `raw.baggage_claims` | Fact | 600 | ~10% `NULL` у `compensation_amount` |
| `raw.reviews` | Fact | 1 500 | ~20% `NULL` у `comment` (додаткове завдання) |

### 2. Аналітичний шар (`analytics` — ЛР №2)

* **Staging (`airline_dbt/models/staging/`, `view`):** `stg_airports`, `stg_passengers`, `stg_flights`, `stg_bookings`, `stg_baggage_claims`, `stg_reviews`.
* **Data Marts (`airline_dbt/models/marts/`, `table`):**
  * Виміри: `dim_airports`, `dim_passengers`, `dim_flights`.
  * Факти: `fct_bookings`, `fct_baggage_claims`, `fct_reviews`.
* **Data Quality (`airline_dbt/models/staging/schema.yml`):** тести `unique` та `not_null` на ключових полях (зокрема `passenger_id` у `stg_passengers`) і `not_null` на очищеному `email`.

### 3. Оркестрація (`airflow/dags/airline_pipeline.py` — ЛР №3)

* **DAG ID:** `airline_elt_pipeline` (`schedule="@daily"`, `catchup=False`, `retries=1`).
* **Залежності:** `extract_load_task >> dbt_run_task >> dbt_test_task`.

### Результат виконання конвеєра (Airflow Graph)

![Airflow DAG Graph](images/airflow_graph.png)