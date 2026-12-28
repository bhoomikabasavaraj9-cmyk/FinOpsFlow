
from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "combined_focus.parquet"
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"


def setup_database():
    """Create a persistent DuckDB database and load FOCUS data."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"FOCUS dataset not found: {DATA_PATH}"
        )

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(DATABASE_PATH))
    usage_path = PROJECT_ROOT / "data" / "processed" / "application_usage.parquet"

    con.execute("""
            CREATE OR REPLACE TABLE application_usage AS
            SELECT *
            FROM read_parquet(?)
        """, [str(usage_path)])

    usage_count = con.execute(
            "SELECT COUNT(*) FROM application_usage"
        ).fetchone()[0]

    print(f"Application usage records loaded: {usage_count}")

    try:
        con.execute("""
            CREATE OR REPLACE TABLE combined_focus AS
            SELECT *
            FROM read_parquet(?)
        """, [str(DATA_PATH)])

        total_records = con.execute(
            "SELECT COUNT(*) FROM combined_focus"
        ).fetchone()[0]

        provider_summary = con.execute("""
            SELECT
                Provider,
                BillingCurrency,
                COUNT(*) AS Records,
                ROUND(SUM(BilledCost), 2) AS TotalCost
            FROM combined_focus
            GROUP BY Provider, BillingCurrency
            ORDER BY Provider, BillingCurrency
        """).fetchdf()

        print("DUCKDB SETUP SUCCESSFUL")
        print(f"Database: {DATABASE_PATH}")
        print(f"Total records: {total_records}")
        print("\nProvider-wise cost summary:")
        print(provider_summary.to_string(index=False))

    finally:
        con.close()


if __name__ == "__main__":
    setup_database()
