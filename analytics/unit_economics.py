
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "service_unit_economics.parquet"


def calculate_unit_economics():
    """Calculate daily unit economics for each AWS cloud service."""

    con = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        query = """
            WITH daily_service_cost AS (
                SELECT
                    CAST(ChargePeriodStart AS DATE) AS UsageDate,
                    ServiceCategory,
                    ServiceName,
                    SUM(BilledCost) AS ServiceCloudCost
                FROM combined_focus
                WHERE Provider = 'AWS'
                GROUP BY
                    CAST(ChargePeriodStart AS DATE),
                    ServiceCategory,
                    ServiceName
            )

            SELECT
                u.UsageDate,
                c.ServiceCategory,
                c.ServiceName,
                u.DailyActiveUsers,
                u.APIRequests,

                ROUND(c.ServiceCloudCost, 2) AS ServiceCloudCost,

                ROUND(
                    c.ServiceCloudCost / NULLIF(u.DailyActiveUsers, 0),
                    4
                ) AS CostPerActiveUser,

                ROUND(
                    c.ServiceCloudCost / NULLIF(u.APIRequests, 0),
                    6
                ) AS CostPerAPIRequest

            FROM application_usage u

            INNER JOIN daily_service_cost c
                ON u.UsageDate = c.UsageDate

            ORDER BY
                u.UsageDate,
                ServiceCloudCost DESC
        """

        results = con.execute(query).fetchdf()

        print("\nSERVICE-LEVEL UNIT ECONOMICS")
        print(results.to_string(index=False))

        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        results.to_parquet(OUTPUT_PATH, index=False)

        print(f"\nResults saved to: {OUTPUT_PATH}")
        print(f"Total service records: {len(results)}")

    finally:
        con.close()


if __name__ == "__main__":
    calculate_unit_economics()
