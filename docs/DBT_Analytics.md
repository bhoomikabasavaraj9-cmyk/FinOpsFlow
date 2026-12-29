\# FinOpsFlow - dbt Analytics



\## 1. Overview



FinOpsFlow uses dbt Core with DuckDB to transform standardized AWS and Azure FOCUS 1.0 billing data into analytical datasets.



\## 2. Data Source



\- Database: DuckDB

\- Source table: combined\_focus

\- Total records: 136,753

\- AWS records: 1,500

\- Azure records: 135,253



\## 3. dbt Models



\### Staging

\- stg\_combined\_focus: Reads and exposes the combined FOCUS billing data.



\### Analytical Models

\- fct\_daily\_cloud\_cost: Calculates daily billed and effective costs by provider.

\- fct\_monthly\_cloud\_cost: Calculates monthly billed and effective costs by provider.

\- fct\_service\_cloud\_cost: Calculates costs by provider and cloud service.



\## 4. Data Quality Tests



Five tests were implemented:



\- Provider must not be null.

\- Provider must be AWS or Azure.

\- BillingCurrency must not be null.

\- BilledCost must not be null.

\- ChargePeriodStart must not be null.



All five tests passed.



\## 5. Model Results



\- Daily analytical records: 49

\- Monthly analytical records: 2

\- Service-level analytical records: 349

\- Total billed cloud cost: USD 48,143.33



\## 6. Execution Commands



Run all models:



&#x20;   dbt run --project-dir ./finops\_dbt



Run all data quality tests:



&#x20;   dbt test --project-dir ./finops\_dbt



Validate the connection:



&#x20;   dbt debug --project-dir ./finops\_dbt



\## 7. Materialization



\- Staging model: View

\- Analytical models: Tables



\## 8. Data Limitation



AWS billing data covers November 2026, while Azure billing data covers June 2024.



The datasets therefore do not represent the same billing period. Cross-provider monthly comparisons must account for this limitation.



## 9. Unit Economics

Application usage data was generated for November 1–30, 2026, and joined with AWS billing data for the same period.

The pipeline calculates:
- Daily cloud cost per active user.
- Daily cloud cost per API request.
- Service-level cost per active user.
- Service-level cost per API request.

Note: Application usage data is synthetic. These metrics demonstrate the calculation process and do not represent actual measured user-level cost attribution.

## 10. Service Cost Allocation

AWS billed costs are grouped by cloud service to calculate each service's contribution to total AWS spending.

Results:
- AWS services analyzed: 6
- Total AWS billed cost: USD 12,697.47
- AmazonRDS: USD 4,115.70 (32.41%)
- AmazonEC2: USD 2,560.30 (20.16%)
- AmazonEKS: USD 2,513.11 (19.79%)
- AmazonCloudWatch: USD 1,832.70 (14.43%)
- AmazonS3: USD 1,203.02 (9.47%)
- AWSLambda: USD 472.64 (3.72%)

## 11. Robust Cloud Cost Anomaly Detection

Daily AWS spending is analyzed using the Median and Median Absolute Deviation (MAD) method.

The anomaly threshold is calculated as:

Median + (3 × 1.4826 × MAD)

Results:
- Median daily cost: approximately USD 322.43
- Median Absolute Deviation: USD 74.42
- Anomaly threshold: USD 653.45
- Anomalies detected: 1
- Flagged date: November 1, 2026
- Flagged daily cost: USD 3,104.17

The detected value is unusually high compared with the available 30-day dataset. This is an analytical anomaly flag, not proof of an actual cloud incident. A longer billing history would provide a stronger baseline.
