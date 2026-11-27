import random
from datetime import timedelta
import pandas as pd
from faker import Faker
from sqlalchemy import create_engine, inspect, text

# Фіксація seed для відтворюваності результатів
fake = Faker()
Faker.seed(42)
random.seed(42)

# Параметри підключення до локального PostgreSQL DWH у Docker
DB_URL = "postgresql://admin:adminpassword@localhost:5432/airline_dwh"


def generate_airports(num=30):
    """Генерація довідника аеропортів (Dimension)."""
    airports = []
    used_iata = set()

    for i in range(1, num + 1):
        # Генеруємо унікальний 3-літерний IATA-код
        while True:
            iata = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=3))
            if iata not in used_iata:
                used_iata.add(iata)
                break

        city = fake.city()
        airports.append({
            "airport_id": i,
            "iata_code": iata,
            "airport_name": f"{city} International Airport",
            "city": city,
            "country": fake.country(),
        })
    return pd.DataFrame(airports)


def generate_passengers(num=1000):
    """Генерація таблиці пасажирів (Dimension) з навмисними пропусками (брудні дані)."""
    passengers = []
    for i in range(1, num + 1):
        # 10% записів мають порожній email (NULL)
        email = fake.email() if random.random() > 0.1 else None
        # 5% записів мають порожній номер паспорта (NULL)
        passport = fake.bothify(text="??######").upper() if random.random() > 0.05 else None

        passengers.append({
            "passenger_id": i,
            "full_name": fake.name(),
            "email": email,
            "passport_number": passport,
            "nationality": fake.country(),
            "registration_date": fake.date_between(start_date="-2y", end_date="today"),
        })
    return pd.DataFrame(passengers)


def generate_flights(airports_df, num=200):
    """Генерація таблиці рейсів (Dimension)."""
    flights = []
    airport_ids = airports_df["airport_id"].tolist()
    airlines_prefix = ["PS", "LH", "LO", "BA", "AF", "KL", "FR", "W6"]
    aircrafts = ["Boeing 737-800", "Airbus A320", "Airbus A321", "Boeing 787-9", "Embraer E195"]
    statuses = ["Completed", "Scheduled", "Delayed", "Cancelled"]

    for i in range(1, num + 1):
        origin_id, dest_id = random.sample(airport_ids, 2)
        departure_time = fake.date_time_between(start_date="-1y", end_date="+30d")
        duration_minutes = random.randint(60, 600)
        arrival_time = departure_time + timedelta(minutes=duration_minutes)

        # 3% аномальних/порожніх базових цін (брудні дані)
        if random.random() < 0.03:
            base_price = None
        else:
            base_price = round(random.uniform(50.0, 1200.0), 2)

        flights.append({
            "flight_id": i,
            "flight_number": f"{random.choice(airlines_prefix)}{random.randint(100, 9999)}",
            "origin_airport_id": origin_id,
            "destination_airport_id": dest_id,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "aircraft_type": random.choice(aircrafts),
            "base_price": base_price,
            "flight_status": random.choices(statuses, weights=[0.65, 0.2, 0.1, 0.05], k=1)[0],
        })
    return pd.DataFrame(flights)


def generate_bookings(passengers_df, flights_df, num=5000):
    """Генерація таблиці фактів бронювань (Fact)."""
    bookings = []
    passenger_ids = passengers_df["passenger_id"].tolist()
    flight_records = flights_df[["flight_id", "base_price"]].to_dict("records")
    seat_classes = ["Economy", "Premium Economy", "Business", "First"]
    booking_statuses = ["Confirmed", "Cancelled", "Checked-In", "No-Show"]

    for i in range(1, num + 1):
        flight = random.choice(flight_records)
        seat_class = random.choices(seat_classes, weights=[0.7, 0.15, 0.12, 0.03], k=1)[0]

        multiplier = {
            "Economy": 1.0,
            "Premium Economy": 1.4,
            "Business": 2.5,
            "First": 4.0,
        }[seat_class]

        base = flight["base_price"] if pd.notnull(flight["base_price"]) else random.uniform(80.0, 600.0)

        # 2% записів з від'ємною ціною або NULL (брудні дані)
        roll = random.random()
        if roll < 0.01:
            ticket_price = None
        elif roll < 0.02:
            ticket_price = -round(base * multiplier, 2)
        else:
            ticket_price = round(base * multiplier * random.uniform(0.9, 1.25), 2)

        bookings.append({
            "booking_id": i,
            "passenger_id": random.choice(passenger_ids),
            "flight_id": flight["flight_id"],
            "booking_date": fake.date_time_between(start_date="-1y", end_date="now"),
            "seat_class": seat_class,
            "ticket_price": ticket_price,
            "booking_status": random.choices(booking_statuses, weights=[0.5, 0.1, 0.35, 0.05], k=1)[0],
        })
    return pd.DataFrame(bookings)


def generate_baggage_claims(bookings_df, num=600):
    """Генерація таблиці фактів скарг щодо багажу (Fact)."""
    claims = []
    sampled_bookings = bookings_df.sample(n=min(num, len(bookings_df)), random_state=42).to_dict("records")
    claim_types = ["Lost", "Damaged", "Delayed", "Missing Items"]
    claim_statuses = ["Open", "In Review", "Resolved", "Rejected"]

    for i, booking in enumerate(sampled_bookings, start=1):
        claim_status = random.choice(claim_statuses)
        # 10% записів мають NULL у сумі компенсації
        if random.random() < 0.1:
            compensation = None
        elif claim_status == "Rejected":
            compensation = 0.0
        else:
            compensation = round(random.uniform(30.0, 1500.0), 2)

        claims.append({
            "claim_id": i,
            "booking_id": booking["booking_id"],
            "passenger_id": booking["passenger_id"],
            "flight_id": booking["flight_id"],
            "claim_date": fake.date_time_between(start_date="-1y", end_date="now"),
            "claim_type": random.choice(claim_types),
            "compensation_amount": compensation,
            "claim_status": claim_status,
        })
    return pd.DataFrame(claims)


def generate_reviews(passengers_df, flights_df, num=1500):
    """
    Генерація таблиці відгуків про рейси (додаткове завдання).
    Поле comment порожнє (NULL) для 20% записів.
    """
    reviews = []
    passenger_ids = passengers_df["passenger_id"].tolist()
    flight_ids = flights_df["flight_id"].tolist()

    for i in range(1, num + 1):
        # Залишаємо comment порожнім (NULL) для 20% записів
        comment = fake.sentence() if random.random() > 0.2 else None

        reviews.append({
            "review_id": i,
            "flight_id": random.choice(flight_ids),
            "passenger_id": random.choice(passenger_ids),
            "rating": random.randint(1, 5),
            "comment": comment,
        })
    return pd.DataFrame(reviews)


def build_all_tables() -> dict:
    """Генерація всіх таблиць для варіанту Airline."""
    print("Генерація даних для варіанту Airline...")
    df_airports = generate_airports()
    df_passengers = generate_passengers()
    df_flights = generate_flights(df_airports)
    df_bookings = generate_bookings(df_passengers, df_flights)
    df_baggage_claims = generate_baggage_claims(df_bookings)
    df_reviews = generate_reviews(df_passengers, df_flights)

    print(
        f"Згенеровано: "
        f"{len(df_airports)} airports, "
        f"{len(df_passengers)} passengers, "
        f"{len(df_flights)} flights, "
        f"{len(df_bookings)} bookings, "
        f"{len(df_baggage_claims)} baggage_claims, "
        f"{len(df_reviews)} reviews."
    )

    return {
        "airports": df_airports,
        "passengers": df_passengers,
        "flights": df_flights,
        "bookings": df_bookings,
        "baggage_claims": df_baggage_claims,
        "reviews": df_reviews,
    }


def load_data_to_dwh(tables: dict | None = None):
    """Підключення до PostgreSQL у Docker та ідемпотентне завантаження таблиць у схему raw."""
    if tables is None:
        tables = build_all_tables()

    engine = create_engine(DB_URL)
    inspector = inspect(engine)

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw;"))

    for table_name, df in tables.items():
        print(f"Завантаження таблиці raw.{table_name} ({len(df)} рядків)...")
        if inspector.has_table(table_name, schema="raw"):
            with engine.begin() as conn:
                conn.execute(text(f"TRUNCATE TABLE raw.{table_name};"))
            df.to_sql(table_name, engine, schema="raw", if_exists="append", index=False)
        else:
            df.to_sql(table_name, engine, schema="raw", if_exists="replace", index=False)

    print("Усі дані успішно завантажено до схеми 'raw' в DWH!")


if __name__ == "__main__":
    load_data_to_dwh()