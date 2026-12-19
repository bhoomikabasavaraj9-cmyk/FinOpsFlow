
import json
import pandas as pd

from ingestion.focus_schema import FOCUS_COLUMNS, validate_focus_schema


INPUT_FILE = "data/processed/azure_billing.parquet"
OUTPUT_FILE = "data/processed/azure_focus.parquet"


def parse_tags(value):
    """Convert Azure tag text into valid JSON object text."""

    if pd.isna(value) or str(value).strip() == "":
        return None

    value = str(value).strip()

    if not value.startswith("{"):
        value = "{" + value + "}"

    try:
        parsed = json.loads(value)

        if isinstance(parsed, dict):
            return json.dumps(parsed, sort_keys=True)

        return None

    except (json.JSONDecodeError, TypeError):
        return None


def transform_azure_to_focus(df):
    """Transform cleaned Azure billing data into FOCUS 1.0 format."""

    focus = pd.DataFrame(index=df.index)

    # 1. Billing account information
    focus["BillingAccountId"] = df["BillingAccountId"].astype("string")
    focus["BillingAccountName"] = df["BillingAccountName"]
    focus["BillingCurrency"] = df["BillingCurrencyCode"]

    focus["BillingPeriodStart"] = df["BillingPeriodStartDate"]
    focus["BillingPeriodEnd"] = df["BillingPeriodEndDate"]

    # 2. Charge information
    charge_mapping = {
        "Usage": "Usage",
        "Purchase": "Purchase",
        "Refund": "Credit",
    }

    focus["ChargeCategory"] = df["ChargeType"].map(charge_mapping)

    focus["ChargeClass"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    focus["ChargeDescription"] = df["ProductName"]

    frequency_mapping = {
        "UsageBased": "Usage-Based",
        "Recurring": "Recurring",
        "OneTime": "One-Time",
    }

    focus["ChargeFrequency"] = df["Frequency"].map(
        frequency_mapping
    )

    # Azure Date represents the daily charge date.
    focus["ChargePeriodStart"] = pd.to_datetime(df["Date"])
    focus["ChargePeriodEnd"] = (
        pd.to_datetime(df["Date"]) + pd.Timedelta(days=1)
    )

    # 3. Quantity and unit information
    quantity = pd.to_numeric(df["Quantity"], errors="coerce")

    unit = df["UnitOfMeasure"].copy()

    # Derive Hours for Spot VM records explicitly identified
    # as Spot Hours in the product description.
    missing_spot_hours = (
        unit.isna()
        & df["ProductName"].str.contains(
            "Spot Hours", case=False, na=False
        )
    )

    unit.loc[missing_spot_hours] = "Hours"

    focus["PricingQuantity"] = quantity
    focus["PricingUnit"] = unit

    focus["ConsumedQuantity"] = quantity
    focus["ConsumedUnit"] = unit

    # 4. Cost and pricing information
    unit_price = pd.to_numeric(df["UnitPrice"], errors="coerce")
    payg_price = pd.to_numeric(df["PayGPrice"], errors="coerce")
    billed_cost = pd.to_numeric(
        df["CostInBillingCurrency"], errors="coerce"
    )

    focus["BilledCost"] = billed_cost

    focus["ContractedUnitPrice"] = unit_price
    focus["ListUnitPrice"] = payg_price

    # UnitPrice represents the negotiated/contracted unit price.
    focus["ContractedCost"] = unit_price * quantity

    # PayGPrice represents the provider's pay-as-you-go price.
    focus["ListCost"] = payg_price * quantity

    # IMPORTANT:
    # This source dataset contains actual-cost characteristics.
    # It does not provide sufficient information to allocate
    # prepaid commitment costs across eligible usage.
    #
    # Therefore, this is a provisional EffectiveCost mapping,
    # NOT a completed FOCUS amortization calculation.
    #
    # Purchase rows intended to cover future eligible charges
    # must have EffectiveCost = 0.
    focus["EffectiveCost"] = billed_cost.where(
        df["ChargeType"] != "Purchase",
        0
    )

    # 5. Provider and publisher
    focus["InvoiceIssuer"] = "Microsoft"
    focus["Provider"] = "Azure"

    focus["Publisher"] = df["PublisherName"].fillna("Microsoft")

    # 6. Service information
    focus["ServiceCategory"] = df["ServiceFamily"]
    focus["ServiceName"] = df["ProductName"]

    # 7. Subscription information
    focus["SubAccountId"] = df["SubscriptionId"].astype("string")
    focus["SubAccountName"] = df["SubscriptionName"]

    # 8. Resource information
    focus["ResourceId"] = df["ResourceId"]
    focus["ResourceName"] = df["ResourceName"]
    focus["RegionName"] = df["ResourceLocation"]

    focus["SkuId"] = df["PartNumber"]
    focus["SkuPriceId"] = df["MeterId"]

    # 9. Availability zone
    focus["AvailabilityZone"] = (
        df["AvailabilityZone"].astype("string")
    )

    # 10. Commitment information
    commitment_id = (
        df["ReservationId"].combine_first(df["benefitId"])
    )

    commitment_name = (
        df["ReservationName"].combine_first(df["benefitName"])
    )

    focus["CommitmentDiscountId"] = commitment_id
    focus["CommitmentDiscountName"] = commitment_name

    commitment_type_mapping = {
        "Reservation": "Reservation",
        "SavingsPlan": "Savings Plan",
    }

    focus["CommitmentDiscountType"] = (
        df["PricingModel"].map(commitment_type_mapping)
    )

    # Reservation discounts are usage-based.
    # Savings Plans are spend-based.
    commitment_category_mapping = {
        "Reservation": "Usage",
        "SavingsPlan": "Spend",
    }

    focus["CommitmentDiscountCategory"] = (
        df["PricingModel"].map(commitment_category_mapping)
    )

    # FOCUS status:
    # Usage rows associated with a commitment are marked Used.
    # Purchase rows do not represent commitment usage.
    focus["CommitmentDiscountStatus"] = pd.Series(
        pd.NA, index=df.index, dtype="string"
    )

    used_commitment = (
        commitment_id.notna()
        & (focus["ChargeCategory"] == "Usage")
    )

    focus.loc[
        used_commitment, "CommitmentDiscountStatus"
    ] = "Used"

    # 11. Pricing category
    pricing_category_mapping = {
        "OnDemand": "Standard",
        "Reservation": "Committed",
        "SavingsPlan": "Committed",
        "Spot": "Dynamic",
    }

    focus["PricingCategory"] = (
        df["PricingModel"]
        .map(pricing_category_mapping)
        .fillna("Other")
    )

    # 12. Other conditional fields not reliably available
    focus["RegionId"] = pd.NA
    focus["ResourceType"] = pd.NA

    # 13. Tags
    focus["Tags"] = df["Tags"].apply(parse_tags)

    # 14. Preserve common FOCUS schema column order
    focus = focus[list(FOCUS_COLUMNS.keys())]

    # Convert String fields according to the common schema.
    string_columns = [
        column
        for column, details in FOCUS_COLUMNS.items()
        if details["data_type"] == "String"
    ]

    for column in string_columns:
        focus[column] = focus[column].astype("string")

    return focus


def main():
    print("\n========== AZURE TO FOCUS TRANSFORMATION ==========")

    print("\nStep 1: Reading cleaned Azure billing data...")

    df = pd.read_parquet(INPUT_FILE)

    print("Source rows:", len(df))
    print("Source columns:", len(df.columns))

    print("\nStep 2: Transforming Azure data into FOCUS 1.0...")

    focus_df = transform_azure_to_focus(df)

    print("FOCUS rows:", len(focus_df))
    print("FOCUS columns:", len(focus_df.columns))

    print("\nStep 3: Checking record count...")

    if len(df) != len(focus_df):
        raise ValueError("Source and FOCUS row counts do not match.")

    print("Record count check: PASSED")

    print("\nStep 4: Checking pricing and commitment mappings...")

    if focus_df["PricingCategory"].isna().any():
        raise ValueError("PricingCategory contains missing values.")

    commitment_rows = focus_df["CommitmentDiscountId"].notna()

    if focus_df.loc[
        commitment_rows, "CommitmentDiscountCategory"
    ].isna().any():
        raise ValueError(
            "CommitmentDiscountCategory missing for commitment rows."
        )

    used_rows = (
        commitment_rows
        & (focus_df["ChargeCategory"] == "Usage")
    )

    if focus_df.loc[
        used_rows, "CommitmentDiscountStatus"
    ].isna().any():
        raise ValueError(
            "CommitmentDiscountStatus missing for commitment usage."
        )

    print("PricingCategory check: PASSED")
    print("Commitment category check: PASSED")
    print("Commitment status check: PASSED")

    print("\nStep 5: Validating FOCUS schema...")

    validation_passed = validate_focus_schema(focus_df)

    if not validation_passed:
        raise ValueError(
            "FOCUS validation failed. Output was not saved."
        )

    print("\nStep 6: Saving normalized Parquet output...")

    focus_df.to_parquet(OUTPUT_FILE, index=False)

    print("Output saved:", OUTPUT_FILE)

    print("\n========== TRANSFORMATION COMPLETE ==========")


if __name__ == "__main__":
    main()
