
import sys
import pandas as pd

from ingestion.provider_config import AWS_CONFIG, AZURE_CONFIG
from ingestion.clean_data import (
    clean_billing_data,
    clean_aws_specific_data
)
from ingestion.validate_data import validate_billing_data
from ingestion.convert_parquet import convert_to_parquet


def run_ingestion(
    input_path,
    output_path,
    required_columns,
    date_columns,
    numeric_columns,
    provider_name
):

    print(f"\n========== {provider_name} BILLING INGESTION ==========")

    # 1. Read CSV file
    print("\nStep 1: Reading billing CSV...")

    df = pd.read_csv(input_path, low_memory=False)

    print(f"Rows loaded: {len(df)}")
    print(f"Columns loaded: {len(df.columns)}")

    # 2. Validate original data
    print("\nStep 2: Validating original data...")

    raw_results = validate_billing_data(
        df,
        required_columns,
        date_columns,
        numeric_columns
    )

    if raw_results["missing_columns"]:
        raise ValueError(
            f"Required columns missing: {raw_results['missing_columns']}"
        )

    # 3. Clean data
    print("\nStep 3: Cleaning billing data...")

    # Apply AWS-specific synthetic data corrections
    if provider_name == "AWS":
        df = clean_aws_specific_data(df)

    # Apply common cleaning to all providers
    cleaned_df = clean_billing_data(
        df,
        date_columns,
        numeric_columns
    )

    # 4. Validate cleaned data
    print("\nStep 4: Validating cleaned data...")

    cleaned_results = validate_billing_data(
        cleaned_df,
        required_columns,
        date_columns,
        numeric_columns
    )

    if cleaned_results["missing_columns"]:
        raise ValueError(
            "Ingestion stopped: Required columns are missing."
        )

    if cleaned_results["status"] == "WARNING":
        print("\nWARNING: Data contains quality issues.")
        print("Problematic values are preserved for further review.")

    # 5. Convert to Parquet
    print("\nStep 5: Converting to Parquet...")

    convert_to_parquet(cleaned_df, output_path)

    print(f"\n{provider_name} INGESTION COMPLETED!")


if __name__ == "__main__":

    provider = sys.argv[1].lower() if len(sys.argv) > 1 else "sample"

    if provider == "aws":
        config = AWS_CONFIG
        input_path = "data/raw/aws_cur_synthetic.csv"
        output_path = "data/processed/aws_billing.parquet"

    elif provider == "azure":
        config = AZURE_CONFIG
        input_path = "data/raw/azure_billing.csv"
        output_path = "data/processed/azure_billing.parquet"

    elif provider == "sample":
        config = {
            "required_columns": [
                "date", "service", "region",
                "usage_amount", "unit_cost", "cost"
            ],
            "date_columns": ["date"],
            "numeric_columns": [
                "usage_amount", "unit_cost", "cost"
            ]
        }
        input_path = "data/raw/sample_billing.csv"
        output_path = "data/processed/sample_billing.parquet"

    else:
        raise ValueError(
            "Invalid provider. Choose sample, aws, or azure."
        )

    run_ingestion(
        input_path=input_path,
        output_path=output_path,
        required_columns=config["required_columns"],
        date_columns=config["date_columns"],
        numeric_columns=config["numeric_columns"],
        provider_name=provider.upper()
    )
