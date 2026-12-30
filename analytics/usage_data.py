
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "application_usage.parquet"


def generate_usage_data():
    """Generate synthetic daily application usage data."""

    dates = pd.date_range(
        start="2026-11-01",
        end="2026-11-30",
        freq="D"
    )

    usage = pd.DataFrame({
        "UsageDate": dates,
        "DailyActiveUsers": [
            1200, 1250, 1300, 1280, 1350,
            1400, 1380, 1450, 1500, 1480,
            1550, 1600, 1580, 1650, 1700,
            1680, 1750, 1800, 1780, 1850,
            1900, 1880, 1950, 2000, 1980,
            2050, 2100, 2080, 2150, 2200
        ],
        "APIRequests": [
            12000, 12500, 13000, 12800, 13500,
            14000, 13800, 14500, 15000, 14800,
            15500, 16000, 15800, 16500, 17000,
            16800, 17500, 18000, 17800, 18500,
            19000, 18800, 19500, 20000, 19800,
            20500, 21000, 20800, 21500, 22000
        ]
    })

    # Assume 30% of active users are premium users.
    usage["PremiumUsers"] = (
        usage["DailyActiveUsers"] * 0.30
    ).round().astype("int64")

    usage["FreeUsers"] = (
        usage["DailyActiveUsers"] - usage["PremiumUsers"]
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    usage.to_parquet(OUTPUT_PATH, index=False)

    print("APPLICATION USAGE DATA GENERATED")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Total records: {len(usage)}")
    print("\nFirst five records:")
    print(usage.head().to_string(index=False))


if __name__ == "__main__":
    generate_usage_data()
