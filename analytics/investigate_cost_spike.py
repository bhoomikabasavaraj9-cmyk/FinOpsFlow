import duckdb

con = duckdb.connect(
    "data/processed/finops.db",
    read_only=True
)

query = """
SELECT
    ServiceName,
    ROUND(SUM(BilledCost), 2) AS Cost
FROM combined_focus
WHERE Provider = 'AWS'
  AND CAST(ChargePeriodStart AS DATE) = DATE '2026-11-01'
GROUP BY ServiceName
ORDER BY Cost DESC
LIMIT 10
"""

results = con.execute(query).fetchdf()

print("\nTOP AWS SERVICES ON NOVEMBER 1")
print(results.to_string(index=False))

con.close()