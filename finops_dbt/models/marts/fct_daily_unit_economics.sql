WITH daily_cloud_cost AS (

    SELECT
        CAST(ChargePeriodStart AS DATE) AS UsageDate,
        BillingCurrency,
        SUM(BilledCost) AS TotalCloudCost

    FROM {{ ref('stg_combined_focus') }}

    WHERE Provider = 'AWS'

    GROUP BY
        CAST(ChargePeriodStart AS DATE),
        BillingCurrency
),

daily_economics AS (

    SELECT
        u.UsageDate,
        c.BillingCurrency,
        u.DailyActiveUsers,
        u.PremiumUsers,
        u.FreeUsers,
        u.APIRequests,
        c.TotalCloudCost,

        c.TotalCloudCost * u.PremiumUsers
            / NULLIF(u.DailyActiveUsers, 0)
            AS PremiumAllocatedCost

    FROM {{ ref('stg_application_usage') }} u

    INNER JOIN daily_cloud_cost c
        ON u.UsageDate = c.UsageDate
)

SELECT
    UsageDate,
    BillingCurrency,

    DailyActiveUsers,
    PremiumUsers,
    FreeUsers,
    APIRequests,

    ROUND(TotalCloudCost, 2) AS TotalCloudCost,

    ROUND(PremiumAllocatedCost, 2) AS PremiumAllocatedCost,

    ROUND(
        TotalCloudCost, 2
    ) - ROUND(PremiumAllocatedCost, 2) AS FreeAllocatedCost,

    ROUND(
        PremiumAllocatedCost / NULLIF(PremiumUsers, 0),
        4
    ) AS CostPerPremiumUser,

    ROUND(
        (
            ROUND(TotalCloudCost, 2)
            - ROUND(PremiumAllocatedCost, 2)
        ) / NULLIF(FreeUsers, 0),
        4
    ) AS CostPerFreeUser,

    ROUND(
        TotalCloudCost / NULLIF(APIRequests, 0),
        6
    ) AS CostPerAPIRequest

FROM daily_economics