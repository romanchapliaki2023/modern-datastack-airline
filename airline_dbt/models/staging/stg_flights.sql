with source as (
    select * from {{ source('raw_airline', 'flights') }}
),

cleaned as (
    select
        cast(flight_id as integer) as flight_id,
        upper(trim(flight_number)) as flight_number,
        cast(origin_airport_id as integer) as origin_airport_id,
        cast(destination_airport_id as integer) as destination_airport_id,
        cast(departure_time as timestamp) as departure_time,
        cast(arrival_time as timestamp) as arrival_time,
        cast(
            extract(epoch from (cast(arrival_time as timestamp) - cast(departure_time as timestamp))) / 60
            as integer
        ) as duration_minutes,
        trim(aircraft_type) as aircraft_type,
        -- Очищення базової ціни: гарантуємо, що ціна не NULL і не менша за 0
        case
            when base_price is null or base_price < 0 then cast(0.00 as numeric(10, 2))
            else cast(base_price as numeric(10, 2))
        end as base_price,
        trim(flight_status) as flight_status
    from source
)

select * from cleaned