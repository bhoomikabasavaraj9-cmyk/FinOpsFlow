# FOCUS 1.0 Schema Notes

## 1. Introduction

FOCUS (FinOps Open Cost and Usage Specification) is an open standard developed by the FinOps Foundation to provide a common format for cloud billing and usage data.

Cloud providers such as AWS and Azure use different billing formats and column names. FOCUS standardizes this information, allowing organizations to compare, analyse and manage cloud costs across multiple providers.

## 2. Project Objective

The objective of FinOpsFlow is to convert AWS and Azure billing datasets into a unified FOCUS-compatible format.

The normalized data will be stored in Parquet format and used for further analytical processing through DuckDB and dbt.

## 3. FOCUS 1.0 Column Categories

FOCUS columns are divided into two main categories.

### A. Dimensions

Dimensions describe billing information and help categorize, filter and group cost data.

Examples:

- Provider – Cloud provider name.
- BillingAccountId – Unique billing account identifier.
- BillingAccountName – Billing account name.
- BillingCurrency – Currency used for billing.
- ServiceName – Name of the cloud service.
- ServiceCategory – Category of the cloud service.
- ResourceId – Unique resource identifier.
- RegionId – Cloud region identifier.
- ChargeCategory – Type of billing charge.
- ChargePeriodStart – Start of the charge period.
- ChargePeriodEnd – End of the charge period.

### B. Metrics

Metrics contain numerical values used for cost calculations and analysis.

Examples:

- BilledCost – Cost used as the basis for invoicing.
- EffectiveCost – Cost allocated to the billing period after applicable discounts and amortization.
- ContractedCost – Cost calculated using contracted pricing.
- ConsumedQuantity – Quantity of resources consumed.
- PricingQuantity – Quantity used for pricing calculations.
- ContractedUnitPrice – Contracted price per unit.

## 4. FOCUS 1.0 Feature Levels

Each FOCUS column has a feature level that defines its implementation requirement.

1. Mandatory – Must be included in a conforming dataset.
2. Conditional – Required when the specified conditions apply.
3. Recommended – Recommended for better consistency and analysis.
4. Optional – May be included when available.

These levels help determine which columns must be populated during normalization.

## 5. FOCUS 1.0 Mandatory Columns

The following 20 columns are classified as Mandatory in FOCUS 1.0.

| FOCUS Column ID | Category | Data Type |
|---|---|---|
| BilledCost | Metric | Decimal |
| BillingAccountId | Dimension | String |
| BillingAccountName | Dimension | String |
| BillingCurrency | Dimension | String |
| BillingPeriodEnd | Dimension | Date/Time |
| BillingPeriodStart | Dimension | Date/Time |
| ChargeCategory | Dimension | String |
| ChargeClass | Dimension | String |
| ChargeDescription | Dimension | String |
| ChargePeriodEnd | Dimension | Date/Time |
| ChargePeriodStart | Dimension | Date/Time |
| ContractedCost | Metric | Decimal |
| EffectiveCost | Metric | Decimal |
| InvoiceIssuer | Dimension | String |
| ListCost | Metric | Decimal |
| PricingQuantity | Metric | Decimal |
| PricingUnit | Dimension | String |
| Provider | Dimension | String |
| Publisher | Dimension | String |
| ServiceCategory | Dimension | String |
| ServiceName | Dimension | String |

Note: The list contains 21 columns, including ListCost, which is also Mandatory.

## 6. Complete FOCUS 1.0 Column Reference

FOCUS 1.0 defines 43 columns in its Cost and Usage dataset.

The columns include:

- AvailabilityZone
- BilledCost
- BillingAccountId
- BillingAccountName
- BillingCurrency
- BillingPeriodEnd
- BillingPeriodStart
- ChargeCategory
- ChargeClass
- ChargeDescription
- ChargeFrequency
- ChargePeriodEnd
- ChargePeriodStart
- CommitmentDiscountCategory
- CommitmentDiscountId
- CommitmentDiscountName
- CommitmentDiscountStatus
- CommitmentDiscountType
- ConsumedQuantity
- ConsumedUnit
- ContractedCost
- ContractedUnitPrice
- EffectiveCost
- InvoiceIssuer
- ListCost
- ListUnitPrice
- PricingCategory
- PricingQuantity
- PricingUnit
- Provider
- Publisher
- RegionId
- RegionName
- ResourceId
- ResourceName
- ResourceType
- ServiceCategory
- ServiceName
- SkuId
- SkuPriceId
- SubAccountId
- SubAccountName
- Tags

## 7. AWS and Azure Source Column Mapping

AWS and Azure billing datasets contain different source column names. These columns must be mapped or transformed into the common FOCUS structure.

| FOCUS Column | AWS Source Column | Azure Source Column |
|---|---|---|
| Provider | Constant: AWS | Constant: Azure |
| BillingAccountId | Requires billing account mapping | BillingAccountId |
| BillingAccountName | Requires billing account mapping | BillingAccountName |
| BillingCurrency | line_item_currency_code | BillingCurrencyCode |
| ServiceName | product_servicecode | ProductName |
| ResourceId | line_item_resource_id | ResourceId |
| ChargePeriodStart | line_item_usage_start_date | Date (subject to validation) |
| ChargePeriodEnd | line_item_usage_end_date | Requires suitable source or derivation |
| EffectiveCost | Requires cost mapping/calculation | Requires cost mapping/calculation |
| ServiceCategory | Requires service categorization | Requires service categorization |

Note: This is a preliminary mapping. Source fields must be checked against the official FOCUS definitions before implementation. Similar column names do not necessarily represent identical billing concepts.

## 8. Source Dataset Availability Check

The existing AWS and Azure datasets contain different billing information.

| FOCUS Column | AWS Availability | Azure Availability |
|---|---|---|
| Provider | Can be assigned | Can be assigned |
| BillingAccountId | Requires verification | Available |
| BillingAccountName | Requires verification | Available |
| BillingCurrency | Available | Available |
| ServiceName | Available | Available |
| ResourceId | Available, some missing | Available, some missing |
| ChargePeriodStart | Available | Candidate: Date |
| ChargePeriodEnd | Available | Requires verification |
| EffectiveCost | Requires transformation | Requires transformation |
| ServiceCategory | Requires mapping | Requires mapping |

The availability check identifies fields that can be directly mapped and fields requiring transformation or additional source information.

## 9. Common FOCUS Schema Design

Both AWS and Azure normalized datasets must follow the same FOCUS column naming conventions and data types.

The common schema will contain:

- FOCUS column ID
- Data type
- Source provider
- Source column
- Transformation rule
- Validation requirement

### Standardization Rules

1. Use exact FOCUS column IDs.
2. Maintain consistent data types across AWS and Azure.
3. Convert dates into the required Date/Time format.
4. Store cost and quantity values using appropriate numeric types.
5. Standardize currency codes.
6. Apply FOCUS-defined allowed values for categorical fields.
7. Handle missing values according to FOCUS null-handling rules.
8. Do not invent values when source information is unavailable.
9. Keep provider-specific custom fields separate from standard FOCUS columns.

## 10. Expected Output

After normalization, the project should generate two datasets:

1. aws_focus.parquet
2. azure_focus.parquet

Both datasets should follow the same FOCUS 1.0 schema so that they can be combined and analysed using DuckDB and dbt.

## 11. References

Official FOCUS 1.0 Specification:
https://focus.finops.org/docs/specification/v1-0/

FOCUS 1.0 Column Reference:
https://focus.finops.org/docs/specification/v1-0/columns/

FOCUS Column Naming and Ordering:
https://focus.finops.org/docs/specification/v1-0/attributes/column-naming-and-ordering/

FinOps Foundation – FOCUS 1.0 Announcement:
https://www.finops.org/insights/focus-1-0-available/