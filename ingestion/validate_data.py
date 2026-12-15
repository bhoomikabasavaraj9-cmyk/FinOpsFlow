
import pandas as pd


def validate_billing_data(
    df,
    required_columns=None,
    date_columns=None,
    numeric_columns=None
):

    required_columns = required_columns or []
    date_columns = date_columns or []
    numeric_columns = numeric_columns or []

    print("\nStarting billing data validation...")

    # 1. Check required columns
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    # 2. Check missing values
    missing_values = df.isnull().sum()

    # Check missing values only in required columns
    missing_required_values = {
        column: int(df[column].isnull().sum())
        for column in required_columns
        if column in df.columns and df[column].isnull().sum() > 0
    }

    # Identify optional columns containing missing values
    optional_missing_values = {
        column: int(count)
        for column, count in missing_values.items()
        if column not in required_columns and count > 0
    }

    # Identify completely empty columns
    empty_columns = [
        column for column in df.columns
        if df[column].isnull().all()
    ]

    # 3. Check invalid dates
    invalid_dates = {}

    for column in date_columns:
        if column in df.columns:
            converted = pd.to_datetime(
                df[column], errors="coerce"
            )

            invalid_count = (
                df[column].notna() & converted.isna()
            ).sum()

            invalid_dates[column] = int(invalid_count)

    # 4. Check invalid numeric values
    invalid_numbers = {}

    for column in numeric_columns:
        if column in df.columns:
            converted = pd.to_numeric(
                df[column], errors="coerce"
            )

            invalid_count = (
                df[column].notna() & converted.isna()
            ).sum()

            invalid_numbers[column] = int(invalid_count)

    # 5. Check duplicate records
    duplicate_count = int(df.duplicated().sum())

    # 6. Determine validation status
    has_missing_required_values = bool(missing_required_values)
    has_invalid_dates = any(invalid_dates.values())
    has_invalid_numbers = any(invalid_numbers.values())
    has_duplicates = duplicate_count > 0

    if missing_columns or has_missing_required_values:
        status = "FAIL"

    elif (
        has_invalid_dates
        or has_invalid_numbers
        or has_duplicates
    ):
        status = "WARNING"

    else:
        status = "PASS"

    # 7. Display validation results
    print("\n--- Validation Results ---")

    print("\nMissing required columns:")
    print(missing_columns)

    print("\nMissing values in required columns:")
    print(missing_required_values)

    print("\nMissing values in optional columns:")
    print(optional_missing_values)

    print("\nCompletely empty columns:")
    print(empty_columns)

    print("\nInvalid dates:")
    print(invalid_dates)

    print("\nInvalid numeric values:")
    print(invalid_numbers)

    print("\nDuplicate records:")
    print(duplicate_count)

    print(f"\nOverall Validation Status: {status}")

    # 8. Return results
    return {
        "status": status,
        "missing_columns": missing_columns,
        "missing_required_values": missing_required_values,
        "optional_missing_values": optional_missing_values,
        "empty_columns": empty_columns,
        "invalid_dates": invalid_dates,
        "invalid_numbers": invalid_numbers,
        "duplicate_count": duplicate_count
    }
