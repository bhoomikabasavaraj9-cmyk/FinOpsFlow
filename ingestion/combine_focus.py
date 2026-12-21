
import pandas as pd

from ingestion.focus_schema import (
    FOCUS_COLUMNS,
    validate_focus_schema,
    standardize_focus_dtypes,
)


AWS_INPUT = "data/processed/aws_focus.parquet"
AZURE_INPUT = "data/processed/azure_focus.parquet"
OUTPUT_PATH = "data/processed/combined_focus.parquet"


def combine_focus_data():

    print("\n========== COMBINING AWS AND AZURE FOCUS DATA ==========")

    # Step 1: Read normalized datasets
    print("\nStep 1: Reading AWS and Azure FOCUS datasets...")

    aws_df = pd.read_parquet(AWS_INPUT)
    azure_df = pd.read_parquet(AZURE_INPUT)

    print(f"AWS records: {len(aws_df)}")
    print(f"Azure records: {len(azure_df)}")

    # Step 2: Check column consistency
    print("\nStep 2: Checking column consistency...")

    expected_columns = list(FOCUS_COLUMNS.keys())

    if list(aws_df.columns) != expected_columns:
        raise ValueError("AWS FOCUS columns do not match the common schema.")

    if list(azure_df.columns) != expected_columns:
        raise ValueError("Azure FOCUS columns do not match the common schema.")

    if not aws_df.dtypes.equals(azure_df.dtypes):
        raise ValueError("AWS and Azure data types do not match.")

    print("Column and data type checks: PASSED")

    # Step 3: Combine datasets
    print("\nStep 3: Combining AWS and Azure records...")

    expected_rows = len(aws_df) + len(azure_df)

    combined_df = pd.concat(
        [aws_df, azure_df],
        ignore_index=True
    )

    combined_df = standardize_focus_dtypes(combined_df)

    if len(combined_df) != expected_rows:
        raise ValueError("Record count mismatch after combining datasets.")

    print(f"Combined records: {len(combined_df)}")
    print(f"Combined columns: {len(combined_df.columns)}")

    # Step 4: Validate combined dataset
    print("\nStep 4: Validating combined FOCUS dataset...")

    validate_focus_schema(combined_df)

    print("Combined FOCUS schema validation: PASSED")

    # Step 5: Save combined dataset
    print("\nStep 5: Saving combined FOCUS dataset...")

    combined_df.to_parquet(
        OUTPUT_PATH,
        engine="pyarrow",
        index=False
    )

    print(f"Output saved to: {OUTPUT_PATH}")

    print("\n========== INTEGRATION COMPLETE ==========")

    return combined_df


if __name__ == "__main__":
    combine_focus_data()
