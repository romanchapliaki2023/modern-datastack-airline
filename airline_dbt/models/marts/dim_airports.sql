{{ config(materialized='table') }}

with stg_airports as (
    select * from {{ ref('stg_airports') }}
)

select
    airport_id,
    iata_code,
    airport_name,
    city,
    country
from stg_airports