# Modern Data Stack — Airline DWH (Raw Layer)

Навчальний проєкт із побудови базового конвеєра генерації та завантаження транзакційних даних авіакомпанії (OLTP) у локальне аналітичне сховище даних (DWH) на базі PostgreSQL у Docker.

## Архітектура проєкту

```text
Python (Faker + Pandas + SQLAlchemy) ──▶ Docker (PostgreSQL 15 DWH: схема raw)