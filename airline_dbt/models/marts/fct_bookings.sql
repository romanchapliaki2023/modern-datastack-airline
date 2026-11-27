{{ config(materialized='table') }}

with stg_bookings as (
    select * from {{ ref('stg_bookings') }}
),

stg_passengers as (
    select * from {{ ref('stg_passengers') }}
),

stg_flights as (
    select * from {{ ref('stg_flights') }}
)

select
    b.booking_id,
    b.passenger_id,
    b.flight_id,
    b.seat_class,
    b.seat_class_multiplier,
    f.base_price as flight_base_price,
    b.ticket_price,
    -- Підсумкова сума бронювання: очищена ціна квитка або розрахунок (base_price * seat_class_multiplier)
    cast(
        coalesce(
            b.ticket_price,
            round(f.base_price * b.seat_class_multiplier, 2)
        ) as numeric(10, 2)
    ) as total_amount,
    b.booking_status,
    b.created_at
from stg_bookings b
-- Перевіряємо цілісність даних (Data Integrity): лише існуючі пасажири та рейси
inner join stg_passengers p on b.passenger_id = p.passenger_id
inner join stg_flights f on b.flight_id = f.flight_id