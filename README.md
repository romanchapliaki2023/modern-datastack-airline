# Modern Data Stack — Airline DWH

Навчальний проєкт із побудови аналітичного сховища даних (DWH) авіакомпанії за парадигмою **ELT (Extract, Load, Transform)** на базі Python, Docker, PostgreSQL та dbt Core.

## Архітектура проєкту

```text
Python (Faker + Pandas + SQLAlchemy) ──▶ PostgreSQL 15 (схема raw) ──▶ dbt Core (схема analytics: Staging Views + Star Schema Marts)