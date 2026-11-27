with source as (
    select * from {{ source('raw_airline', 'airports') }}
),

cleaned as (
    select
        cast(airport_id as integer) as airport_id,
        upper(trim(iata_code)) as iata_code,
        trim(airport_name) as airport_name,
        trim(city) as city,
        trim(country) as country
    from source
)

select * from cleaned