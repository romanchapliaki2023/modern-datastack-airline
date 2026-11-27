with source as (
    select * from {{ source('raw_airline', 'passengers') }}
),

renamed_and_cleaned as (
    select
        cast(passenger_id as integer) as passenger_id,
        trim(full_name) as full_name,
        -- Обробка порожніх email (10% NULL у raw)
        coalesce(email, 'unknown@example.com') as email,
        -- Обробка порожніх номерів паспорта (5% NULL у raw)
        coalesce(passport_number, 'UNKNOWN') as passport_number,
        trim(nationality) as nationality,
        cast(registration_date as date) as registration_date
    from source
)

select * from renamed_and_cleaned