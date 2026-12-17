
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
    Validate whether a DataFrame contains all mandatory FOCUS 1.0 columns.
    """

    actual_columns = set(df.columns)
    missing_columns = [
        column
        for column in MANDATORY_COLUMNS
        if column not in actual_columns
    ]

    if missing_columns:
        print("FOCUS schema validation FAILED.")
        print("Missing mandatory columns:", missing_columns)
        return False

    print("FOCUS schema validation PASSED.")
    print("All mandatory FOCUS columns are present.")

    return True