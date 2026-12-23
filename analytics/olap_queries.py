
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"


def run_query(query):
    """Execute an analytical query using the FinOps DuckDB database."""
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_PATH}. "
            "Run analytics.duckdb_setup first."
        )

    con = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        return con.execute(query).fetchdf()
    finally:
        con.close()


def total_cloud_cost():
    """Calculate total cloud spending."""
    query = """
        SELECT
            BillingCurrency,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        GROUP BY BillingCurrency
        ORDER BY BillingCurrency
    """
    return run_query(query)


def provider_wise_cost():
    """Compare cloud spending across providers."""
    query = """
        SELECT
            Provider,
            BillingCurrency,
            COUNT(*) AS Records,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        GROUP BY Provider, BillingCurrency
        ORDER BY TotalCost DESC
    """
    return run_query(query)


def service_wise_cost():
    """Calculate spending by provider and service."""
    query = """
        SELECT
            Provider,
            ServiceName,
            BillingCurrency,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        GROUP BY Provider, ServiceName, BillingCurrency
        ORDER BY TotalCost DESC
    """
    return run_query(query)


def monthly_cost_trend():
    """Analyze cloud spending by billing month."""
    query = """
        SELECT
            Provider,
            BillingCurrency,
            DATE_TRUNC('month', ChargePeriodStart) AS BillingMonth,
            ROUND(SUM(BilledCost), 2) AS TotalCost
        FROM combined_focus
        WHERE ChargePeriodStart IS NOT NULL
        GROUP BY Provider, BillingCurrency, BillingMonth
        ORDER BY BillingMonth, Provider
    """
    return run_query(query)

def check_date_coverage():
    """Check billing date coverage for each cloud provider."""
    query = """
        SELECT
            Provider,
            MIN(ChargePeriodStart) AS FirstDate,
            MAX(ChargePeriodStart) AS LastDate,
            COUNT(DISTINCT DATE_TRUNC('month', ChargePeriodStart)) AS BillingMonths,
            COUNT(DISTINCT ChargePeriodStart) AS DistinctDates
        FROM combined_focus
        GROUP BY Provider
        ORDER BY Provider
    """
    return run_query(query)


def daily_cost_trend():
    """Analyze daily cloud spending by provider."""
    query = """
        SELECT
            Provider,
            BillingCurrency,
            CAST(ChargePeriodStart AS DATE) AS BillingDate,
            ROUND(SUM(BilledCost), 2) AS DailyCost
        FROM combined_focus
        WHERE ChargePeriodStart IS NOT NULL
        GROUP BY
            Provider,
            BillingCurrency,
            BillingDate
        ORDER BY
            BillingDate,
            Provider
    """
    return run_query(query)


def daily_cost_summary():
    """Summarize daily spending for each cloud provider."""
    query = """
        SELECT
            Provider,
            BillingCurrency,
            ROUND(AVG(DailyCost), 2) AS AverageDailyCost,
            ROUND(MIN(DailyCost), 2) AS MinimumDailyCost,
            ROUND(MAX(DailyCost), 2) AS MaximumDailyCost,
            COUNT(*) AS BillingDays
        FROM (
            SELECT
                Provider,
                BillingCurrency,
                CAST(ChargePeriodStart AS DATE) AS BillingDate,
                SUM(BilledCost) AS DailyCost
            FROM combined_focus
            WHERE ChargePeriodStart IS NOT NULL
            GROUP BY
                Provider,
                BillingCurrency,
                BillingDate
        )
        GROUP BY Provider, BillingCurrency
        ORDER BY Provider
    """
    return run_query(query)

if __name__ == "__main__":
    print("\nTOTAL CLOUD COST")
    print(total_cloud_cost().to_string(index=False))

    print("\nPROVIDER-WISE COST")
    print(provider_wise_cost().to_string(index=False))

    print("\nTOP 10 SERVICES BY COST")
    print(service_wise_cost().head(10).to_string(index=False))

    print("\nMONTHLY COST TREND")
    print(monthly_cost_trend().to_string(index=False))

    print("\nBILLING DATE COVERAGE")
    print(check_date_coverage().to_string(index=False))

    print("\nDAILY CLOUD COST")
    print(daily_cost_trend().to_string(index=False))

    print("\nDAILY COST SUMMARY")
    print(daily_cost_summary().to_string(index=False))