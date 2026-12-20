
import json
from pathlib import Path

import pandas as pd

from ingestion.focus_schema import (
    FOCUS_COLUMNS,
    validate_focus_schema,
    standardize_focus_dtypes,
)

INPUT_FILE = Path("data/processed/aws_billing.parquet")
OUTPUT_FILE = Path("data/processed/aws_focus.parquet")


def create_aws_focus():

    print("Reading AWS billing dataset...")
    df = pd.read_parquet(INPUT_FILE)

    focus = pd.DataFrame(index=df.index)

    # --------------------------------------------------
    # 1. Billing account and billing period
    # --------------------------------------------------

    account_id = df["line_item_usage_account_id"].astype("string")
    account_name = df["line_item_usage_account_name"].astype("string")

    focus["BillingAccountId"] = account_id
    focus["BillingAccountName"] = account_name.fillna(account_id)

    focus["BillingCurrency"] = df["line_item_currency_code"]

    focus["BillingPeriodStart"] = pd.to_datetime(
        df["bill_billing_period_start_date"]
    )

    focus["BillingPeriodEnd"] = pd.to_datetime(
        df["bill_billing_period_end_date"]
    )

    # Usage account is used as a billing account proxy.
    # A separate payer account ID is unavailable in the source.
    focus["SubAccountId"] = account_id
    focus["SubAccountName"] = account_name.fillna(account_id)

    # --------------------------------------------------
    # 2. Charge category
    # --------------------------------------------------

    category_mapping = {
        "Usage": "Usage",
        "SavingsPlanCoveredUsage": "Usage",
        "RIFee": "Purchase",
        "Credit": "Credit",
        "Tax": "Tax",
        "Discount": "Adjustment",
        "Refund": "Usage",
    }

    focus["ChargeCategory"] = (
        df["line_item_type"]
        .map(category_mapping)
        .fillna("Adjustment")
    )

    focus["ChargeClass"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    focus["ChargeDescription"] = (
        df["line_item_description"]
        .fillna(df["line_item_usage_type"])
        .fillna("AWS billing charge")
    )

    focus["ChargeFrequency"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    # Refund is provisionally classified as Usage because
    # the source describes it as a service billing refund.
    # The original charge category is not available.

    # --------------------------------------------------
    # 3. Charge period
    # --------------------------------------------------

    focus["ChargePeriodStart"] = pd.to_datetime(
        df["line_item_usage_start_date"]
    )

    focus["ChargePeriodEnd"] = pd.to_datetime(
        df["line_item_usage_end_date"]
    )

    # --------------------------------------------------
    # 4. Commitment discount fields
    # --------------------------------------------------

    commitment_columns = [
        "CommitmentDiscountCategory",
        "CommitmentDiscountId",
        "CommitmentDiscountName",
        "CommitmentDiscountStatus",
        "CommitmentDiscountType",
    ]

    for column in commitment_columns:
        focus[column] = pd.Series(
            pd.NA, index=df.index, dtype="string"
        )

    # Commitment identifiers and allocation details
    # are not available in the source dataset.

    # --------------------------------------------------
    # 5. Usage and pricing quantities
    # --------------------------------------------------

    quantity = pd.to_numeric(
        df["line_item_usage_amount"], errors="coerce"
    )

    rate = pd.to_numeric(
        df["pricing_rate"], errors="coerce"
    )

    focus["PricingQuantity"] = quantity
    focus["ConsumedQuantity"] = quantity

    focus["PricingUnit"] = df["pricing_unit"]
    focus["ConsumedUnit"] = df["line_item_usage_unit"]

    focus["ContractedUnitPrice"] = rate
    focus["ListUnitPrice"] = rate

    # --------------------------------------------------
    # 6. Cost mapping
    # --------------------------------------------------

    unblended = pd.to_numeric(
        df["line_item_unblended_cost"], errors="coerce"
    )

    blended = pd.to_numeric(
        df["line_item_blended_cost"], errors="coerce"
    )

    net_unblended = pd.to_numeric(
        df["line_item_net_unblended_cost"], errors="coerce"
    )

    # BilledCost uses source unblended cost as a proxy.
    # Invoice-level reconciliation information is unavailable.

    focus["BilledCost"] = net_unblended

    # ContractedCost is calculated using the available
    # pricing rate and quantity.
    # For adjustments, credits, taxes and refunds, retain
    # the source charge amount.

    calculated_cost = rate * quantity

    focus["ContractedCost"] = calculated_cost.where(
        calculated_cost.notna(),
        unblended
    )

    non_usage_types = [
        "Credit",
        "Tax",
        "Discount",
        "Refund",
    ]

    non_usage_mask = df["line_item_type"].isin(non_usage_types)

    focus.loc[non_usage_mask, "ContractedCost"] = (
        unblended[non_usage_mask]
    )

    # ListCost uses source unblended cost as a proxy.
    # List pricing information is not independently available.

    focus["ListCost"] = unblended

    # EffectiveCost is provisional.
    # The dataset does not contain commitment amortization
    # or allocation information.
    #
    # Blended cost is used for Savings Plan covered usage
    # as an approximation, not verified amortized cost.

    focus["EffectiveCost"] = unblended

    savings_plan_mask = (
        df["line_item_type"] == "SavingsPlanCoveredUsage"
    )

    focus.loc[savings_plan_mask, "EffectiveCost"] = (
        blended[savings_plan_mask]
    )

    # --------------------------------------------------
    # 7. Invoice issuer and provider
    # --------------------------------------------------

    focus["InvoiceIssuer"] = "Amazon Web Services, Inc."
    focus["Provider"] = "AWS"
    focus["Publisher"] = "Amazon Web Services"

    # --------------------------------------------------
    # 8. Pricing category
    # --------------------------------------------------

    focus["PricingCategory"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    # Ordinary usage is classified as Standard.
    standard_usage_mask = df["line_item_type"] == "Usage"

    focus.loc[
        standard_usage_mask, "PricingCategory"
    ] = "Standard"

    # Savings Plan covered usage is classified as Committed.
    focus.loc[
        savings_plan_mask, "PricingCategory"
    ] = "Committed"

    # RIFee represents a recurring Reserved Instance fee.
    # It is therefore classified as Committed.
    ri_fee_mask = df["line_item_type"] == "RIFee"

    focus.loc[
        ri_fee_mask, "PricingCategory"
    ] = "Committed"

    # Refund pricing category remains null because the
    # original pricing model cannot be identified.

    # --------------------------------------------------
    # 9. Region and resource information
    # --------------------------------------------------

    focus["AvailabilityZone"] = df[
        "product_availability_zone"
    ]

    focus["RegionId"] = df["product_region"]

    focus["RegionName"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    focus["ResourceId"] = df["line_item_resource_id"]

    focus["ResourceName"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    focus["ResourceType"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    # --------------------------------------------------
    # 10. Service information
    # --------------------------------------------------

    focus["ServiceCategory"] = df[
        "product_product_family"
    ]

    focus["ServiceName"] = df[
        "product_servicecode"
    ]

    # --------------------------------------------------
    # 11. SKU information
    # --------------------------------------------------

    focus["SkuId"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    focus["SkuPriceId"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    # --------------------------------------------------
    # 12. Resource tags
    # --------------------------------------------------

    tag_columns = {
        "team": "resource_tags_team",
        "environment": "resource_tags_environment",
        "application": "resource_tags_application",
    }

    def create_tags(row):

        tags = {}

        for tag_name, source_column in tag_columns.items():

            value = row[source_column]

            if pd.notna(value) and str(value).strip():
                tags[tag_name] = str(value).strip()

        if not tags:
            return None

        return json.dumps(tags, ensure_ascii=False)

    focus["Tags"] = df.apply(create_tags, axis=1)

    # --------------------------------------------------
    # 13. Arrange columns using common FOCUS schema
    # --------------------------------------------------

    focus = focus[list(FOCUS_COLUMNS.keys())]
    focus = standardize_focus_dtypes(focus)

    # --------------------------------------------------
    # 14. Validation and output
    # --------------------------------------------------

    print("\nAWS source rows:", len(df))
    print("FOCUS output rows:", len(focus))
    print("FOCUS output columns:", len(focus.columns))

    if len(df) != len(focus):
        raise ValueError("Record count mismatch!")

    if focus.isna().any().any():
        print("\nMissing value counts:")
        print(focus.isna().sum()[focus.isna().sum() > 0])

    if not validate_focus_schema(focus):
        raise ValueError("FOCUS schema validation failed!")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    focus.to_parquet(
        OUTPUT_FILE,
        index=False,
        engine="pyarrow"
    )

    print("\nAWS-to-FOCUS transformation completed.")
    print("Output saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    create_aws_focus()
