SELECT
    Provider,
    BillingCurrency,
    ServiceCategory,
    ServiceName,
    COUNT(*) AS BillingRecords,
    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,
    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost
FROM {{ ref('stg_combined_focus') }}
GROUP BY
    Provider,
    BillingCurrency,
    ServiceCategory,
    ServiceName