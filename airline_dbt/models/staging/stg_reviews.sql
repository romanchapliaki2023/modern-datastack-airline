with source as (
    select * from {{ source('raw_airline', 'reviews') }}
),

cleaned as (
    select
        cast(review_id as integer) as review_id,
        cast(flight_id as integer) as flight_id,
        cast(passenger_id as integer) as passenger_id,
        cast(rating as integer) as rating,
        -- Обробка порожніх коментарів (20% NULL у raw)
        coalesce(comment, 'No comment') as comment
    from source
)

select * from cleaned