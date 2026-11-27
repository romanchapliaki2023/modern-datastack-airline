{{ config(materialized='table') }}

with stg_flights as (
    select * from {{ ref('stg_flights') }}
),

stg_airports as (
    select * from {{ ref('stg_airports') }}
)

select
    f.flight_id,
    f.flight_number,
    f.origin_airport_id,
    orig.iata_code as origin_iata_code,
    orig.city as origin_city,
    f.destination_airport_id,
    dest.iata_code as destination_iata_code,
    dest.city as destination_city,
    f.departure_time,
    f.arrival_time,
    f.duration_minutes,
    f.aircraft_type,
    f.base_price,
    f.flight_status
from stg_flights f
left join stg_airports orig on f.origin_airport_id = orig.airport_id
left join stg_airports dest on f.destination_airport_id = dest.airport_id