
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"
OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "service_cost_allocation.parquet"
)


def calculate_service_cost_allocation():
    """Calculate total AWS service costs and percentage contributions."""

    con = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        query = """
            WITH service_costs AS (
                SELECT
                    ServiceCategory,
                    ServiceName,
                    SUM(BilledCost) AS TotalServiceCost
                FROM combined_focus
                WHERE Provider = 'AWS'
                GROUP BY ServiceCategory, ServiceName
            )

            SELECT
                ServiceCategory,
                ServiceName,
                ROUND(TotalServiceCost, 2) AS TotalServiceCost,

                ROUND(
                    TotalServiceCost * 100.0 /
                    NULLIF(SUM(TotalServiceCost) OVER (), 0),
                    2
                ) AS CostPercentage

            FROM service_costs
            ORDER BY TotalServiceCost DESC
        """

        results = con.execute(query).fetchdf()

        print("\nAWS SERVICE COST ALLOCATION")
        print(results.to_string(index=False))

        print(f"\nTotal AWS services: {len(results)}")
        print(
            f"Total allocated cost: "
            f"${results['TotalServiceCost'].sum():,.2f}"
        )

        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        results.to_parquet(OUTPUT_PATH, index=False)

        print(f"\nResults saved to: {OUTPUT_PATH}")

    finally:
        con.close()


if __name__ == "__main__":
    calculate_service_cost_allocation()
