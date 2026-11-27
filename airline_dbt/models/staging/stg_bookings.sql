with source as (
    select * from {{ source('raw_airline', 'bookings') }}
),

cleaned as (
    select
        cast(booking_id as integer) as booking_id,
        cast(passenger_id as integer) as passenger_id,
        cast(flight_id as integer) as flight_id,
        cast(booking_date as timestamp) as created_at,
        trim(seat_class) as seat_class,
        -- Коефіцієнт тарифу залежно від класу обслуговування
        case trim(seat_class)
            when 'Economy' then cast(1.0 as numeric(4, 2))
            when 'Premium Economy' then cast(1.4 as numeric(4, 2))
            when 'Business' then cast(2.5 as numeric(4, 2))
            when 'First' then cast(4.0 as numeric(4, 2))
            else cast(1.0 as numeric(4, 2))
        end as seat_class_multiplier,
        -- Очищення аномальних цін (NULL та від'ємні значення переводимо в NULL для відновлення у вітрині)
        case
            when ticket_price is null or ticket_price < 0 then null
            else cast(ticket_price as numeric(10, 2))
        end as ticket_price,
        trim(booking_status) as booking_status
    from source
)

select * from cleaned