# Modern Data Stack — Airline DWH (Raw Layer)

Навчальний проєкт із побудови базового конвеєра генерації та завантаження транзакційних даних авіакомпанії (OLTP) у локальне аналітичне сховище даних (DWH) на базі PostgreSQL у Docker.

## Архітектура проєкту

```text
Python (Faker + Pandas + SQLAlchemy) ──▶ Docker (PostgreSQL 15 DWH: схема raw)
```

1. **Генерація даних (`data_generator.py`):** імітація роботи інформаційної системи авіакомпанії з навмисним додаванням «брудних даних» (пропуски `NULL`, аномальні ціни) для подальшого очищення та моделювання в DWH.
2. **Сховище даних (`docker-compose.yml`):** локальний екземпляр PostgreSQL 15 (`airline_dwh`), розгорнутий у Docker-контейнері зі збереженням даних у volume `pgdata`.
3. **Завантаження (Ingestion):** автоматичне створення схеми `raw` та завантаження згенерованих таблиць за допомогою SQLAlchemy і Pandas.

## Структура даних (схема `raw`)

| Таблиця | Тип | Опис | Особливості («брудні дані») |
| :--- | :--- | :--- | :--- |
| `airports` | Dimension | Довідник аеропортів (IATA-коди, міста, країни) | Унікальні IATA-коди |
| `passengers` | Dimension | Дані про пасажирів | ~10% `email` = `NULL`, ~5% `passport_number` = `NULL` |
| `flights` | Dimension | Розклад та характеристики рейсів | ~3% `base_price` = `NULL` |
| `bookings` | Fact | Бронювання квитків пасажирами | ~1% `ticket_price` = `NULL`, ~1% від'ємні ціни |
| `baggage_claims` | Fact | Скарги щодо втрати/пошкодження багажу | ~10% `compensation_amount` = `NULL` |
| `reviews` | Fact | Відгуки пасажирів про рейси (`rating` від 1 до 5) | ~20% `comment` = `NULL` |

## Технологічний стек

- **Python 3.10+** (`pandas`, `Faker`, `SQLAlchemy`, `psycopg` / `psycopg2-binary`)
- **Docker & Docker Compose**
- **PostgreSQL 15**

## Інструкція із запуску

### 1. Клонування репозиторію
```bash
git clone https://github.com/romanchapliaki2023/modern-datastack-airline.git
cd modern-datastack-airline
```

### 2. Налаштування віртуального середовища та встановлення залежностей
```bash
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Запуск локального DWH у Docker
```bash
docker-compose up -d
```

### 4. Генерація та завантаження даних у схему `raw`
```bash
python data_generator.py
```

### 5. Перевірка результату в PostgreSQL
```bash
docker exec -it airline_dwh_postgres psql -U admin -d airline_dwh -c "\dt raw.*"
```

### 6. Зупинка контейнера після завершення роботи
```bash
docker-compose down
```