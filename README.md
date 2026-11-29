# Modern Data Stack — Airline DWH (Варіант №22)

Навчальний end-to-end проєкт із дисципліни **«Технології сховищ даних»**, що реалізує повний цикл сучасної інженерії даних (**Modern Data Stack**) для предметної області **«Авіакомпанія»**: від генерації та завантаження «сирих» даних до побудови схеми «Зірка», автоматизованої оркестрації, BI-візуалізації та Data Governance (Data Lineage).

## Стек технологій

* **Генерація та завантаження (ЛР №1):** Python 3.12 (`pandas`, `Faker`, `SQLAlchemy`, `psycopg2-binary`)
* **Сховище даних (DWH):** PostgreSQL 15 у Docker (`airline_dwh_postgres`)
* **Трансформація, тестування та Data Governance (ЛР №2, ЛР №4):** dbt Core (`dbt-postgres`) — схема «Зірка» (Star Schema), Data Quality тести, dbt Docs & Data Lineage
* **Оркестрація (ЛР №3):** Apache Airflow 2.10.5 у Docker (`airline_airflow`)
* **BI та візуалізація (ЛР №4):** Metabase у Docker (`airline_metabase`)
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
[ Перевірка unique / not_null у staging/schema.yml та marts/schema.yml ]
              │
      ┌───────┴────────────────────────────┐
      ▼                                    ▼
[ Metabase BI (:3000) ]          [ dbt Docs & Data Lineage (:8081) ]
  ├── Динаміка бронювань           ├── Документація як код (Docs as Code)
  └── Топ-5 пасажирів              └── Інтерактивний граф залежностей

* Автоматизація ELT-ланцюга: Apache Airflow DAG `airline_elt_pipeline` (:8080)