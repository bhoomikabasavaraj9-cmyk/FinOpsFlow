
import pandas as pd


def clean_billing_data(
    df,
    date_columns=None,
    numeric_columns=None
):
    df = df.copy()

    date_columns = date_columns or []
    numeric_columns = numeric_columns or []

    original_rows = len(df)

    # 1. Replace empty strings and whitespace with missing values
    df = df.replace(r"^\s*$", pd.NA, regex=True)

    # 2. Remove unnecessary spaces from text columns
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

    # 3. Convert date columns
    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column],
                errors="coerce"
            )

    # 4. Convert numeric columns
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # 5. Identify and remove exact duplicate records
    duplicate_count = int(df.duplicated().sum())

    df = df.drop_duplicates().copy()

    print(f"Duplicate records removed: {duplicate_count}")

    print("\nData cleaning completed.")
    print(f"Original rows: {original_rows}")
    print(f"Rows after cleaning: {len(df)}")
    print(f"Duplicate records found: {duplicate_count}")

    print("\nMissing values after cleaning:")
    print(df.isnull().sum())

    return df


def clean_aws_specific_data(df):
    df = df.copy()

    # 1. Correct currency code
    df["line_item_currency_code"] = (
        df["line_item_currency_code"].replace("USDD", "USD")
    )

    # 2. Correct unexpected line item type
    df["line_item_type"] = (
        df["line_item_type"].replace("FreeLunch", "Usage")
    )

    # 3. Correct negative usage amount in synthetic data
    df.loc[
        df["line_item_id"] == "li-000131",
        "line_item_usage_amount"
    ] = 25.0

    # 4. Correct invalid date in synthetic data
    df.loc[
        df["line_item_id"] == "li-000901",
        "line_item_usage_start_date"
    ] = "2026-11-28"

    print("\nAWS-specific corrections applied:")
    print("USDD changed to USD")
    print("FreeLunch changed to Usage")
    print("li-000131 usage amount changed to 25.0")

    return df
