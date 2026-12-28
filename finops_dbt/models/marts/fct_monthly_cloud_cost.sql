SELECT
    Provider,
    BillingCurrency,
    DATE_TRUNC('month', ChargePeriodStart) AS BillingMonth,
    COUNT(*) AS BillingRecords,
    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,
    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost
FROM {{ ref('stg_combined_focus') }}
WHERE ChargePeriodStart IS NOT NULL
GROUP BY
    Provider,
    BillingCurrency,
    DATE_TRUNC('month', ChargePeriodStart)