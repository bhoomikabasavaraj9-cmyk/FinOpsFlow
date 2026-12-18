import pandas as pd
"""
FOCUS 1.0 common schema definition for FinOpsFlow.

Defines the standard FOCUS columns, their categories,
feature levels, and expected data types.
"""

FOCUS_VERSION = "1.0"

FOCUS_COLUMNS = {
    "AvailabilityZone": {"category": "Dimension", "feature_level": "Recommended", "data_type": "String"},
    "BilledCost": {"category": "Metric", "feature_level": "Mandatory", "data_type": "Decimal"},
    "BillingAccountId": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "BillingAccountName": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "BillingCurrency": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "BillingPeriodEnd": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "Date/Time"},
    "BillingPeriodStart": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "Date/Time"},
    "ChargeCategory": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "ChargeClass": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "ChargeDescription": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "ChargeFrequency": {"category": "Dimension", "feature_level": "Recommended", "data_type": "String"},
    "ChargePeriodEnd": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "Date/Time"},
    "ChargePeriodStart": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "Date/Time"},
    "CommitmentDiscountCategory": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "CommitmentDiscountId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "CommitmentDiscountName": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "CommitmentDiscountStatus": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "CommitmentDiscountType": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "ConsumedQuantity": {"category": "Metric", "feature_level": "Conditional", "data_type": "Decimal"},
    "ConsumedUnit": {"category": "Metric", "feature_level": "Conditional", "data_type": "String"},
    "ContractedCost": {"category": "Metric", "feature_level": "Mandatory", "data_type": "Decimal"},
    "ContractedUnitPrice": {"category": "Metric", "feature_level": "Conditional", "data_type": "Decimal"},
    "EffectiveCost": {"category": "Metric", "feature_level": "Mandatory", "data_type": "Decimal"},
    "InvoiceIssuer": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "ListCost": {"category": "Metric", "feature_level": "Mandatory", "data_type": "Decimal"},
    "ListUnitPrice": {"category": "Metric", "feature_level": "Conditional", "data_type": "Decimal"},
    "PricingCategory": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "PricingQuantity": {"category": "Metric", "feature_level": "Mandatory", "data_type": "Decimal"},
    "PricingUnit": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "Provider": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "Publisher": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "RegionId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "RegionName": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "ResourceId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "ResourceName": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "ResourceType": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "ServiceCategory": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "ServiceName": {"category": "Dimension", "feature_level": "Mandatory", "data_type": "String"},
    "SkuId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "SkuPriceId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "SubAccountId": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "SubAccountName": {"category": "Dimension", "feature_level": "Conditional", "data_type": "String"},
    "Tags": {"category": "Dimension", "feature_level": "Conditional", "data_type": "JSON"},
}

MANDATORY_COLUMNS = [
    column
    for column, details in FOCUS_COLUMNS.items()
    if details["feature_level"] == "Mandatory"
]

CONDITIONAL_COLUMNS = [
    column
    for column, details in FOCUS_COLUMNS.items()
    if details["feature_level"] == "Conditional"
]

RECOMMENDED_COLUMNS = [
    column
    for column, details in FOCUS_COLUMNS.items()
    if details["feature_level"] == "Recommended"
]



def validate_focus_schema(df):
    """
    Validate a DataFrame against the FOCUS 1.0 common schema.

    Checks:
    1. Duplicate column names.
    2. Missing mandatory columns.
    3. Missing values in mandatory columns.
    4. Unexpected columns.
    5. Numeric and date/time data types.
    """

    errors = []

    # 1. Check duplicate column names
    duplicate_columns = df.columns[df.columns.duplicated()].tolist()

    if duplicate_columns:
        errors.append(f"Duplicate columns: {duplicate_columns}")

    # 2. Check missing mandatory columns
    missing_columns = [
        column for column in MANDATORY_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        errors.append(f"Missing mandatory columns: {missing_columns}")

    # 3. Check unexpected columns
    unexpected_columns = [
        column for column in df.columns
        if column not in FOCUS_COLUMNS
    ]

    if unexpected_columns:
        errors.append(f"Unexpected columns: {unexpected_columns}")

        # 4. Validate missing values in mandatory columns
    # ChargeClass is mandatory but allows nulls when not applicable.
    for column in MANDATORY_COLUMNS:
        if column in df.columns:
            if column == "ChargeClass":
                continue

            missing_count = df[column].isna().sum()

            if missing_count > 0:
                errors.append(
                    f"{column}: {missing_count} missing values"
                )

    # 5. Validate numeric and date/time columns
    for column in df.columns:
        if column not in FOCUS_COLUMNS:
            continue

        data_type = FOCUS_COLUMNS[column]["data_type"]

        if data_type == "Decimal":
            invalid_mask = (
                df[column].notna()
                & pd.to_numeric(df[column], errors="coerce").isna()
            )

            invalid_count = invalid_mask.sum()

            if invalid_count > 0:
                errors.append(
                    f"{column}: {invalid_count} invalid numeric values"
                )

        elif data_type == "Date/Time":
            invalid_mask = (
                df[column].notna()
                & pd.to_datetime(df[column], errors="coerce").isna()
            )

            invalid_count = invalid_mask.sum()

            if invalid_count > 0:
                errors.append(
                    f"{column}: {invalid_count} invalid date/time values"
                )

    # 6. Print validation results
    if errors:
        print("\nFOCUS schema validation FAILED.")

        for error in errors:
            print("-", error)

        return False

    print("\nFOCUS schema validation PASSED.")
    print("All present columns follow the defined FOCUS schema.")
    print("Mandatory columns are present and contain no missing values.")

    return True

    if missing_columns:
        print("FOCUS schema validation FAILED.")
        print("Missing mandatory columns:", missing_columns)
        return False

    print("FOCUS schema validation PASSED.")
    print("All mandatory FOCUS columns are present.")

    return True