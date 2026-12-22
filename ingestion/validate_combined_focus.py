
import pandas as pd

from ingestion.focus_schema import (
    FOCUS_COLUMNS,
    MANDATORY_COLUMNS,
    validate_focus_schema,
)

AWS_FILE = "data/processed/aws_focus.parquet"
AZURE_FILE = "data/processed/azure_focus.parquet"
COMBINED_FILE = "data/processed/combined_focus.parquet"


def validate_combined_focus():
    print("\n========== COMBINED FOCUS DATA VALIDATION ==========")

    # Step 1: Read datasets
    print("\nStep 1: Reading datasets...")

    aws = pd.read_parquet(AWS_FILE)
    azure = pd.read_parquet(AZURE_FILE)
    combined = pd.read_parquet(COMBINED_FILE)

    print(f"AWS source records: {len(aws)}")
    print(f"Azure source records: {len(azure)}")
    print(f"Combined records: {len(combined)}")

    errors = []

    # Step 2: Check record counts
    print("\nStep 2: Checking record counts...")

    expected_rows = len(aws) + len(azure)

    if len(combined) != expected_rows:
        errors.append(
            f"Expected {expected_rows} rows, found {len(combined)}"
        )
    else:
        print("Record count check: PASSED")

    # Step 3: Check provider records
    print("\nStep 3: Checking provider records...")

    expected_providers = {
        "AWS": len(aws),
        "Azure": len(azure),
    }

    actual_providers = combined["Provider"].value_counts(
        dropna=False
    ).to_dict()

    for provider, expected_count in expected_providers.items():
        actual_count = actual_providers.get(provider, 0)

        print(
            f"{provider}: expected {expected_count}, "
            f"found {actual_count}"
        )

        if actual_count != expected_count:
            errors.append(
                f"{provider} record count mismatch"
            )

    unexpected_providers = [
        provider
        for provider in actual_providers
        if provider not in expected_providers
    ]

    if unexpected_providers:
        errors.append(
            f"Unexpected providers: {unexpected_providers}"
        )

    # Step 4: Check columns
    print("\nStep 4: Checking FOCUS columns...")

    expected_columns = list(FOCUS_COLUMNS.keys())

    if list(combined.columns) != expected_columns:
        errors.append(
            "Combined dataset columns do not match FOCUS schema order"
        )
    else:
        print("Column names and order: PASSED")

    # Step 5: Check data types
    print("\nStep 5: Checking data types...")

    for column in combined.columns:
        if column not in aws.columns or column not in azure.columns:
            errors.append(
                f"{column}: missing from an original provider dataset"
            )
            continue

        if not (
            combined[column].dtype
            == aws[column].dtype
            == azure[column].dtype
        ):
            errors.append(
                f"{column}: data type mismatch"
            )

    if not errors:
        print("AWS, Azure and combined data types: PASSED")

    # Step 6: Check numeric cost columns
    print("\nStep 6: Checking numeric cost columns...")

    cost_columns = [
        column
        for column, details in FOCUS_COLUMNS.items()
        if details["data_type"] == "Decimal"
    ]

    for column in cost_columns:
        if column not in combined.columns:
            continue

        invalid_count = (
            combined[column].notna()
            & pd.to_numeric(
                combined[column], errors="coerce"
            ).isna()
        ).sum()

        print(f"{column}: {invalid_count} invalid values")

        if invalid_count > 0:
            errors.append(
                f"{column}: contains invalid numeric values"
            )

    # Step 7: Run common FOCUS schema validation
    print("\nStep 7: Running common FOCUS schema validation...")

    schema_valid = validate_focus_schema(combined)

    if not schema_valid:
        errors.append("Common FOCUS schema validation failed")

    # Step 8: Final result
    print("\n========== VALIDATION SUMMARY ==========")

    if errors:
        print("COMBINED DATA VALIDATION FAILED")

        for error in errors:
            print("-", error)

        return False

    print("COMBINED DATA VALIDATION PASSED")
    print(f"Total records: {len(combined)}")
    print(f"Total columns: {len(combined.columns)}")
    print("AWS and Azure provider counts match.")
    print("Column order and data types are consistent.")
    print("Numeric cost fields contain valid values.")

    return True


if __name__ == "__main__":
    success = validate_combined_focus()

    if not success:
        raise SystemExit(1)
