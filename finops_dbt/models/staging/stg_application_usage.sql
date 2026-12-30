SELECT
    CAST(UsageDate AS DATE) AS UsageDate,
    DailyActiveUsers,
    PremiumUsers,
    FreeUsers,
    APIRequests
FROM {{ source('finops', 'application_usage') }}