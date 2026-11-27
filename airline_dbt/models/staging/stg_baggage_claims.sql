with source as (
    select * from {{ source('raw_airline', 'baggage_claims') }}
),

cleaned as (
    select
        cast(claim_id as integer) as claim_id,
        cast(booking_id as integer) as booking_id,
        cast(passenger_id as integer) as passenger_id,
        cast(flight_id as integer) as flight_id,
        cast(claim_date as timestamp) as created_at,
        trim(claim_type) as claim_type,
        -- Заміна NULL та від'ємних компенсацій на 0.00
        case
            when compensation_amount is null or compensation_amount < 0 then cast(0.00 as numeric(10, 2))
            else cast(compensation_amount as numeric(10, 2))
        end as compensation_amount,
        trim(claim_status) as claim_status
    from source
)

select * from cleaned