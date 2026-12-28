from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"


def calculate_unit_economics():
    """Calculate daily cloud cost per active user and API request."""

    con = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        query = """
            WITH daily_cloud_cost AS (
                SELECT
                    CAST(ChargePeriodStart AS DATE) AS UsageDate,
                    SUM(BilledCost) AS TotalCloudCost
                FROM combined_focus
                WHERE Provider = 'AWS'
                GROUP BY CAST(ChargePeriodStart AS DATE)
            )

            SELECT
                u.UsageDate,
                u.DailyActiveUsers,
                u.APIRequests,
                ROUND(c.TotalCloudCost, 2) AS TotalCloudCost,

                ROUND(
                    c.TotalCloudCost / NULLIF(u.DailyActiveUsers, 0),
                    4
                ) AS CostPerActiveUser,

                ROUND(
                    c.TotalCloudCost / NULLIF(u.APIRequests, 0),
                    6
                ) AS CostPerAPIRequest

            FROM application_usage u

            INNER JOIN daily_cloud_cost c
                ON u.UsageDate = c.UsageDate

            ORDER BY u.UsageDate
        """

        results = con.execute(query).fetchdf()

        print("\nDAILY UNIT ECONOMICS")
        print(results.to_string(index=False))

        output_path = (
            PROJECT_ROOT
            / "data"
            / "processed"
            / "unit_economics.parquet"
        )

        results.to_parquet(output_path, index=False)

        print(f"\nUnit economics data saved to: {output_path}")
        print(f"Total matching days: {len(results)}")

    finally:
        con.close()


if __name__ == "__main__":
    calculate_unit_economics()