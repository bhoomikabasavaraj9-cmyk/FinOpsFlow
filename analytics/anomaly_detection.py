
from pathlib import Path

import duckdb
import pandas as pd
from sklearn.ensemble import IsolationForest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "processed" / "finops.db"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cost_anomalies.parquet"


def detect_cost_anomalies():
    """Detect unusual daily AWS spending using MAD and Isolation Forest."""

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

    if len(df) < 10:
        raise ValueError("At least 10 daily records are required.")

    # Method 1: Median Absolute Deviation (MAD)
    median_cost = df["DailyCloudCost"].median()

    absolute_deviations = (
        df["DailyCloudCost"] - median_cost
    ).abs()

    mad = absolute_deviations.median()

    threshold = median_cost + (3 * 1.4826 * mad)

    df["MedianCost"] = round(median_cost, 2)
    df["MAD"] = round(mad, 2)
    df["AnomalyThreshold"] = round(threshold, 2)

    df["IsAnomalyMAD"] = df["DailyCloudCost"] > threshold

    # Method 2: Isolation Forest
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    predictions = model.fit_predict(
        df[["DailyCloudCost"]]
    )

    df["IsAnomalyIsolationForest"] = predictions == -1

    # Combined anomaly result
    df["IsAnomaly"] = (
        df["IsAnomalyMAD"]
        | df["IsAnomalyIsolationForest"]
    )

    anomalies = df[df["IsAnomaly"]].copy()

    # Save results
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    anomalies.to_parquet(OUTPUT_PATH, index=False)

    # Display results
    print("\nCLOUD COST ANOMALY DETECTION")
    print("-" * 45)

    print(f"Total billing days: {len(df)}")
    print(f"Median daily cost: ${median_cost:.2f}")
    print(f"MAD: ${mad:.2f}")
    print(f"MAD threshold: ${threshold:.2f}")

    print("\nANOMALY COMPARISON")
    print(f"MAD anomalies: {df['IsAnomalyMAD'].sum()}")
    print(
        "Isolation Forest anomalies: "
        f"{df['IsAnomalyIsolationForest'].sum()}"
    )
    print(f"Combined anomalies: {len(anomalies)}")

    if not anomalies.empty:
        print("\nDETECTED ANOMALIES")
        print(anomalies.to_string(index=False))
    else:
        print("\nNo unusual spending detected.")

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    detect_cost_anomalies()
