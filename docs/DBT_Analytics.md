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



\## 9. Next Development Phase



The next phase will integrate application telemetry, including Daily Active Users (DAU), to calculate cloud cost per user and other unit economics metrics.

