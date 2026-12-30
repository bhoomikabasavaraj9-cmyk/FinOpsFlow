
from pathlib import Path

import duckdb
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cost_anomalies.parquet"


def detect_cost_anomalies():
    """Detect unusual daily AWS spending using Median and MAD."""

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

    if df.empty:
        raise ValueError("No AWS billing records found.")

    median_cost = df["DailyCloudCost"].median()

    absolute_deviations = (
        df["DailyCloudCost"] - median_cost
    ).abs()

    mad = absolute_deviations.median()

    # Robust anomaly threshold using Median Absolute Deviation
    threshold = median_cost + (3 * 1.4826 * mad)

    df["MedianCost"] = round(median_cost, 2)
    df["MAD"] = round(mad, 2)
    df["AnomalyThreshold"] = round(threshold, 2)

    df["IsAnomaly"] = df["DailyCloudCost"] > threshold

    anomalies = df[df["IsAnomaly"]].copy()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    anomalies.to_parquet(OUTPUT_PATH, index=False)

    print("\nROBUST CLOUD COST ANOMALY DETECTION")
    print(f"Median daily cost: ${median_cost:.2f}")
    print(f"Median absolute deviation: ${mad:.2f}")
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
