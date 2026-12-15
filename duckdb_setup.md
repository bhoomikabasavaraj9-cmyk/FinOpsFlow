# DuckDB Setup and SQL Queries

## 1. Overview

This document explains the installation and configuration of DuckDB, loading Parquet files, and performing basic cloud cost analysis using SQL.

The objective is to analyze AWS billing data and calculate total cloud costs, service-wise costs, and date-wise costs.

## 2. DuckDB Installation

DuckDB was installed using Python's pip package manager.

```bash
pip install duckdb
```

## 3. Import and Configure DuckDB

Import the DuckDB library and create a database connection.

```python
import duckdb

con = duckdb.connect()
```

## 4. Loading Parquet Data

The AWS billing dataset was converted into Parquet format and loaded into DuckDB.

```python
con.execute("""
CREATE TABLE aws_billing AS
SELECT *
FROM read_parquet('YOUR_PARQUET_FILE_PATH')
""")
```

Replace the file path with your actual Parquet file path.

## 5. SQL Queries for Cloud Cost Analysis

### Query 1: Calculate Total Cloud Cost

```sql
SELECT
    ROUND(SUM(line_item_unblended_cost), 2) AS total_cloud_cost
FROM aws_billing;
```

**Purpose:** Calculates the overall cloud expenditure.

### Query 2: Calculate Cost by Service

```sql
SELECT
    product_servicecode,
    ROUND(SUM(line_item_unblended_cost), 2) AS total_cost
FROM aws_billing
GROUP BY product_servicecode
ORDER BY total_cost DESC;
```

**Purpose:** Identifies the cost incurred by each AWS service.

### Query 3: Calculate Cost by Date

```sql
SELECT
    CAST(line_item_usage_start_date AS DATE) AS usage_date,
    ROUND(SUM(line_item_unblended_cost), 2) AS daily_cost
FROM aws_billing
GROUP BY usage_date
ORDER BY usage_date;
```

**Purpose:** Calculates daily cloud expenditure to understand cost trends over time.

## 6. Query Performance Testing

Basic query performance was tested using DuckDB's `EXPLAIN ANALYZE` command.

```sql
EXPLAIN ANALYZE
SELECT
    product_servicecode,
    SUM(line_item_unblended_cost) AS total_cost
FROM aws_billing
GROUP BY product_servicecode;
```

**Purpose:** Examines the query execution plan and execution time.

## 7. Conclusion

DuckDB was successfully configured to work with Parquet billing data. SQL queries were used to calculate total cloud costs, service-wise expenditure, and daily costs.

Basic query performance was also examined using DuckDB's query profiling capabilities.

This setup demonstrates how DuckDB can be used for efficient analytical queries on cloud billing datasets.
