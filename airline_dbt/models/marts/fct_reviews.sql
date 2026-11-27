{{ config(materialized='table') }}

with stg_reviews as (
    select * from {{ ref('stg_reviews') }}
),

stg_passengers as (
    select * from {{ ref('stg_passengers') }}
),

stg_flights as (
    select * from {{ ref('stg_flights') }}
)

select
    r.review_id,
    r.flight_id,
    r.passenger_id,
    r.rating,
    r.comment
from stg_reviews r
inner join stg_passengers p on r.passenger_id = p.passenger_id
inner join stg_flights f on r.flight_id = f.flight_id