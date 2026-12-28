SELECT
    Provider,
    BillingCurrency,
    CAST(ChargePeriodStart AS DATE) AS BillingDate,
    COUNT(*) AS BillingRecords,
    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,
    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost
FROM {{ ref('stg_combined_focus') }}
WHERE ChargePeriodStart IS NOT NULL
GROUP BY
    Provider,
    BillingCurrency,
    CAST(ChargePeriodStart AS DATE)