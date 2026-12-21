# Azure to FOCUS 1.0 Mapping Documentation

## 1. Introduction

This document describes the implementation of Azure billing data normalization into the FinOps Open Cost and Usage Specification (FOCUS) 1.0 format for the FinOpsFlow project.

The transformation converts Azure-specific billing columns into a common 43-column FOCUS structure so that Azure and AWS billing data can be analyzed using a consistent schema.

**Source dataset:**

`data/processed/azure_billing.parquet`

**Normalized output:**

`data/processed/azure_focus.parquet`

### Source dataset details

| Property | Value |
|---|---|
| Cloud provider | Microsoft Azure |
| Source records | 135,253 |
| Source columns | 55 |
| Billing currency | USD |
| Billing period | June 2024 |
| Output records | 135,253 |
| Output columns | 43 |

## 2. Direct and Derived Mappings

| FOCUS Column | Azure Source Column | Transformation |
|---|---|---|
| AvailabilityZone | AvailabilityZone | Convert to string; source values are currently all null |
| BillingAccountId | BillingAccountId | Convert to string |
| BillingAccountName | BillingAccountName | Direct mapping |
| BillingCurrency | BillingCurrencyCode | Direct mapping |
| BillingPeriodStart | BillingPeriodStartDate | Direct mapping |
| BillingPeriodEnd | BillingPeriodEndDate | Direct mapping |
| ChargeDescription | ProductName | Direct mapping |
| ConsumedQuantity | Quantity | Direct mapping |
| ConsumedUnit | UnitOfMeasure | Direct mapping; missing Spot units inferred as Hours |
| InvoiceIssuer | Constant | Microsoft |
| Provider | Constant | Azure |
| Publisher | PublisherName | Missing values filled with Microsoft |
| PricingUnit | UnitOfMeasure | Direct mapping; missing Spot units inferred as Hours |
| RegionId | Not available | Null |
| RegionName | ResourceLocation | Direct mapping |
| ResourceId | ResourceId | Direct mapping |
| ResourceName | ResourceName | Direct mapping |
| ResourceType | Not established | Null |
| ServiceCategory | ServiceFamily | Direct mapping |
| ServiceName | ProductName | Direct mapping |
| SubAccountId | SubscriptionId | Convert to string |
| SubAccountName | SubscriptionName | Direct mapping |
| SkuId | PartNumber | Direct mapping |
| SkuPriceId | MeterId | Direct mapping |
| Tags | Tags | Parse Azure tag text into JSON-formatted strings |

### Charge period mapping

| FOCUS Column | Azure Source Column | Transformation |
|---|---|---|
| ChargePeriodStart | Date | Direct mapping |
| ChargePeriodEnd | Date | Add one day to the source date |

The daily Azure billing date is used as the charge period start, with the following day used as the exclusive end boundary.

## 3. Cost and Pricing Mappings

| FOCUS Column | Azure Source Column | Transformation |
|---|---|---|
| BilledCost | CostInBillingCurrency | Direct mapping |
| ContractedUnitPrice | UnitPrice | Direct mapping |
| ListUnitPrice | PayGPrice | Direct mapping |
| PricingQuantity | Quantity | Direct mapping |
| ContractedCost | UnitPrice × Quantity | Derived calculation |
| ListCost | PayGPrice × Quantity | Derived calculation |
| EffectiveCost | CostInBillingCurrency | Provisional mapping; Purchase records set to zero |

### Cost calculation findings

The source dataset was examined to identify the relationship between quantity, prices, and billed cost.

The following relationship was verified:

`Quantity × EffectivePrice = CostInBillingCurrency`

This relationship matched all 135,253 source records within floating-point precision.

The implementation uses:

- **BilledCost:** Azure's actual `CostInBillingCurrency`.
- **ContractedCost:** `UnitPrice × Quantity`.
- **ListCost:** `PayGPrice × Quantity`.
- **ContractedUnitPrice:** `UnitPrice`.
- **ListUnitPrice:** `PayGPrice`.

These calculations retain negative quantities and costs because they may represent billing adjustments or credits.

### EffectiveCost limitation

FOCUS EffectiveCost represents amortized cost, including the appropriate allocation of prepaid commitment costs.

The current Azure dataset does not contain sufficient commitment amortization allocation information to calculate this accurately.

Therefore, the current implementation uses a provisional approach:

- Usage records retain their BilledCost as EffectiveCost.
- Purchase records have EffectiveCost set to zero.

The zero value for prepaid commitment purchases prevents the purchase amount from being counted as an immediate usage cost.

This is not a complete amortization calculation. Accurate EffectiveCost requires an Azure amortized-cost export or equivalent commitment allocation data.

## 4. Charge and Commitment Mappings

### Charge mappings

| FOCUS Column | Azure Source Column | Transformation |
|---|---|---|
| ChargeCategory | ChargeType | Usage → Usage; Purchase → Purchase; Refund → Credit |
| ChargeClass | Not established | Null |
| ChargeFrequency | Frequency | UsageBased → Usage-Based; Recurring → Recurring; OneTime → One-Time |
| ChargeDescription | ProductName | Direct mapping |

### Pricing category mapping

| Azure PricingModel | FOCUS PricingCategory |
|---|---|
| OnDemand | Standard |
| Reservation | Committed |
| SavingsPlan | Committed |
| Spot | Dynamic |
| Other or unmapped values | Other |

The resulting dataset contains:

| PricingCategory | Records |
|---|---:|
| Standard | 134,547 |
| Committed | 684 |
| Dynamic | 22 |
| Total | 135,253 |

### Commitment mappings

| FOCUS Column | Azure Source Column | Transformation |
|---|---|---|
| CommitmentDiscountId | ReservationId / benefitId | ReservationId takes precedence; benefitId is used as fallback |
| CommitmentDiscountName | ReservationName / benefitName | ReservationName takes precedence; benefitName is used as fallback |
| CommitmentDiscountType | PricingModel | Reservation → Reservation; SavingsPlan → Savings Plan |
| CommitmentDiscountCategory | PricingModel | Reservation → Usage; SavingsPlan → Spend |
| CommitmentDiscountStatus | Derived from commitment ID and ChargeCategory | Usage records with commitment IDs → Used; Purchase record remains null |

### Commitment data findings

The source dataset contains 684 commitment-related records:

| Commitment type | Records |
|---|---:|
| Reservation | 618 |
| Savings Plan | 66 |
| Total | 684 |

Commitment category distribution:

| Category | Records |
|---|---:|
| Usage | 618 |
| Spend | 66 |

Commitment status distribution:

| Status | Records |
|---|---:|
| Used | 683 |
| Null | 1 |

The single null status belongs to a Reservation Purchase record. Its BilledCost is 20.64 and its EffectiveCost is 0.00.

The current dataset does not provide enough information to identify unused commitment capacity independently. Therefore, the implementation does not invent Unused status records.

## 5. Remaining Conditional and Unavailable Fields

Some FOCUS fields cannot be populated reliably from the available Azure source columns.

| FOCUS Column | Current Implementation | Reason |
|---|---|---|
| AvailabilityZone | Null | Source column contains no values |
| ChargeClass | Null | No reliable source mapping established |
| RegionId | Null | No verified region identifier mapping |
| ResourceType | Null | No verified resource type mapping |
| CommitmentDiscountCategory | Derived | Mapped from Reservation and SavingsPlan pricing models |
| CommitmentDiscountStatus | Derived | Usage commitment records marked Used |
| EffectiveCost | Provisional | Amortization allocation data unavailable |

Conditional and recommended fields are retained in the common FOCUS output even when the source does not provide enough information to populate them.

Missing source information is not replaced with fabricated identifiers or values.

## 6. Data Quality Considerations

The following source data characteristics were identified:

- The cleaned Azure dataset contains 135,253 records and 55 columns.
- BillingAccountId and SubscriptionId are populated and converted to strings.
- InvoiceSectionId is entirely null.
- UnitOfMeasure is missing in 22 records. These records were identified as Spot usage with Hours inferred from the product description.
- PublisherName is missing in 618 records. The implementation uses Microsoft as the fallback publisher.
- AvailabilityZone is entirely null.
- Tags are stored as Azure-specific text and converted into JSON-formatted strings.
- Negative costs and quantities are retained.
- Reservation and Savings Plan records are mapped using their available commitment identifiers and pricing models.
- No records are removed during FOCUS transformation.

## 7. Implementation

The transformation is implemented in:

`ingestion/azure_to_focus.py`

The implementation performs the following operations:

1. Reads the cleaned Azure billing Parquet dataset.
2. Creates a FOCUS DataFrame using the common schema.
3. Maps direct source fields.
4. Applies required data type conversions.
5. Derives charge period boundaries.
6. Calculates cost and pricing fields.
7. Maps pricing categories and commitment information.
8. Parses Azure tags.
9. Preserves all 43 FOCUS columns in the defined order.
10. Checks record count consistency.
11. Validates the output against the common FOCUS schema.
12. Saves the normalized dataset as Parquet.

### Output file

`data/processed/azure_focus.parquet`

## 8. Validation Results

The normalized Azure dataset was successfully generated and validated.

| Validation | Result |
|---|---|
| Source record count | 135,253 |
| Output record count | 135,253 |
| Record count consistency | Passed |
| FOCUS output columns | 43 |
| PricingCategory completeness | Passed |
| Commitment category completeness | Passed |
| Commitment status checks | Passed |
| Mandatory FOCUS columns | Passed |
| Mandatory value checks | Passed |
| Numeric and date validation | Passed |
| Unexpected output columns | None |
| Parquet output generation | Passed |

The common schema and validation rules are defined in:

`ingestion/focus_schema.py`

The validation confirms structural compliance with the project's defined FOCUS schema. It does not independently establish complete semantic conformance for every FOCUS field.

## 9. Limitations and Future Improvements

The current implementation successfully converts the available Azure billing dataset into the common FOCUS structure.

The following improvements remain:

1. Obtain amortized-cost data to calculate accurate EffectiveCost values.
2. Verify ChargeClass mapping when additional source information becomes available.
3. Populate RegionId and ResourceType if reliable source fields are identified.
4. Validate commitment allocation and unused capacity using more detailed commitment data.
5. Perform final integration testing with the AWS-to-FOCUS normalized dataset.

## 10. Conclusion

The Azure-to-FOCUS transformation has been implemented and tested successfully.

All 135,253 Azure billing records are preserved in the generated 43-column FOCUS output. Direct mappings, derived pricing fields, charge categories, and commitment information have been implemented and checked.

The normalized Azure Parquet dataset is ready for integration testing with the common FinOpsFlow FOCUS schema, subject to the documented EffectiveCost and other source-data limitations.

## 11. Source Metadata and Duplicate Record Investigation

### Azure AdditionalInfo metadata

The Azure source dataset contains an `AdditionalInfo` field with structured JSON metadata. It includes information such as:

- SourceEventId
- AmlWorkspaceId
- SourceResourceProvider
- ConfigType
- NodeType
- UsageType
- PoolName

These fields provide additional context about Azure billing events and resources. They are not currently mapped to separate columns in the common 43-column FOCUS schema.

### Source event identifier analysis

The `SourceEventId` field was extracted from `AdditionalInfo` for investigation.

| Measurement | Result |
|---|---:|
| Rows containing SourceEventId | 22,788 |
| Unique SourceEventIds | 7,596 |
| Repeated SourceEventIds | 15,192 |
| Duplicate FOCUS groups with different SourceEventIds | 1,854 |
| Duplicate FOCUS groups containing missing SourceEventIds | 654 |

The investigation identified that multiple source records can have identical values across all 43 FOCUS columns while containing different SourceEventIds in their original Azure metadata.

This indicates that some source-level distinctions are not represented in the current standardized output.

### Duplicate record findings

The cleaned Azure billing dataset contains 135,253 records with no exact duplicate source rows.

After FOCUS transformation, 18,246 rows belong to exact duplicate groups. These groups occur because some source metadata fields, particularly AdditionalInfo, are not represented in the current common schema.

The presence of identical FOCUS records does not establish that the original billing events are duplicates.

**No records are removed during transformation or integration.** All source records are retained to avoid losing potentially distinct billing information.

### Mapping limitation and future improvement

The current common FOCUS schema contains 43 columns and does not provide a dedicated Azure source event identifier field.

SourceEventId is therefore not currently represented in the normalized FOCUS output. It is also not added to the Tags field because it represents billing event metadata rather than a resource tag.

A future improvement could preserve source event identifiers through a separate provider-specific traceability dataset or an explicitly supported source-record identifier mechanism.

Any future change must preserve compatibility with the common FOCUS schema and avoid treating repeated SourceEventIds as proof of duplicate billing records.