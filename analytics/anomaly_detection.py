from pathlib import Path

import duckdb
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cost_anomalies.parquet"


def detect_cost_anomalies():
    """Detect unusually high daily AWS cloud spending."""

    con = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        query = """
            SELECT
                CAST(ChargePeriodStart AS DATE) AS BillingDate,
                ROUND(SUM(BilledCost), 2) AS DailyCloudCost
            FROM combined_focus
            WHERE Provider = 'AWS'
            GROUP BY CAST(ChargePeriodStart AS DATE)
            ORDER BY BillingDate
        """

        df = con.execute(query).fetchdf()

    finally:
        con.close()

    average_cost = df["DailyCloudCost"].mean()
    std_cost = df["DailyCloudCost"].std()

    threshold = average_cost + (2 * std_cost)

    df["AverageCost"] = round(average_cost, 2)
    df["AnomalyThreshold"] = round(threshold, 2)

    df["IsAnomaly"] = df["DailyCloudCost"] > threshold

    anomalies = df[df["IsAnomaly"]].copy()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    anomalies.to_parquet(OUTPUT_PATH, index=False)

    print("\nCLOUD COST ANOMALY DETECTION")
    print(f"Average daily cost: ${average_cost:.2f}")
    print(f"Anomaly threshold: ${threshold:.2f}")
    print(f"Anomalies detected: {len(anomalies)}")

    if not anomalies.empty:
        print("\nDETECTED ANOMALIES")
        print(anomalies.to_string(index=False))
    else:
        print("\nNo unusual spending detected.")

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    detect_cost_anomalies()