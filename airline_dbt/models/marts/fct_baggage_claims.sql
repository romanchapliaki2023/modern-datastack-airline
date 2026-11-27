{{ config(materialized='table') }}

with stg_baggage_claims as (
    select * from {{ ref('stg_baggage_claims') }}
),

stg_bookings as (
    select * from {{ ref('stg_bookings') }}
),

stg_passengers as (
    select * from {{ ref('stg_passengers') }}
),

stg_flights as (
    select * from {{ ref('stg_flights') }}
)

select
    c.claim_id,
    c.booking_id,
    c.passenger_id,
    c.flight_id,
    c.claim_type,
    c.compensation_amount,
    c.claim_status,
    c.created_at
from stg_baggage_claims c
inner join stg_bookings b on c.booking_id = b.booking_id
inner join stg_passengers p on c.passenger_id = p.passenger_id
inner join stg_flights f on c.flight_id = f.flight_id