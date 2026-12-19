# AWS to FOCUS 1.0 Mapping

## 1. Introduction

This document describes the mapping of AWS billing data into the FinOps Open Cost and Usage Specification (FOCUS) 1.0 common schema.

AWS billing data contains provider-specific column names and billing structures. FOCUS provides a standardized format that allows cloud billing data from different providers to be analyzed consistently.

The AWS-to-FOCUS transformation converts the cleaned AWS billing dataset into the common FOCUS 1.0 schema used by FinOpsFlow.

## 2. AWS Source Dataset Overview

The source dataset is:

`data/processed/aws_billing.parquet`

Dataset details:

| Attribute | Details |
|---|---|
| Cloud Provider | Amazon Web Services (AWS) |
| Billing Period Start | 2026-11-01 |
| Billing Period End | 2026-12-01 |
| Number of Records | 1,500 |
| Number of Source Columns | 28 |
| Currency | USD |
| Source Format | Parquet |

The dataset contains billing information related to services such as Amazon EC2, Amazon S3, Amazon RDS, Amazon EKS, Amazon CloudWatch, and AWS Lambda.

The source dataset includes usage information, pricing details, resource identifiers, account information, billing costs, and resource tags.

## 3. Source-to-FOCUS Column Mapping

The following table describes the implemented mapping of AWS source columns to FOCUS 1.0 fields.

| FOCUS Column | AWS Source Column | Mapping / Transformation |
|---|---|---|
| AvailabilityZone | product_availability_zone | Direct mapping |
| BilledCost | line_item_net_unblended_cost | Net unblended cost; subject to the documented Savings Plan data limitation |
| BillingAccountId | line_item_usage_account_id | Converted to string; used as an account proxy because payer account ID is unavailable |
| BillingAccountName | line_item_usage_account_name | Direct mapping with fallback to account ID |
| BillingCurrency | line_item_currency_code | Direct mapping |
| BillingPeriodStart | bill_billing_period_start_date | Converted to datetime |
| BillingPeriodEnd | bill_billing_period_end_date | Converted to datetime |
| ChargeCategory | line_item_type | Mapped to FOCUS charge categories |
| ChargeClass | Not available | Null |
| ChargeDescription | line_item_description | Direct mapping with fallback to usage type |
| ChargeFrequency | Not available | Null |
| ChargePeriodStart | line_item_usage_start_date | Converted to datetime |
| ChargePeriodEnd | line_item_usage_end_date | Converted to datetime |
| CommitmentDiscountCategory | Not available | Null |
| CommitmentDiscountId | Not available | Null |
| CommitmentDiscountName | Not available | Null |
| CommitmentDiscountStatus | Not available | Null |
| CommitmentDiscountType | Not available | Null |
| ConsumedQuantity | line_item_usage_amount | Converted to numeric |
| ConsumedUnit | line_item_usage_unit | Direct mapping |
| ContractedCost | pricing_rate, line_item_usage_amount, line_item_unblended_cost | Calculated using rate × quantity, with source cost fallback for non-usage adjustment types |
| ContractedUnitPrice | pricing_rate | Converted to numeric |
| EffectiveCost | line_item_unblended_cost, line_item_blended_cost | Unblended cost used by default; blended cost used for Savings Plan covered usage as a provisional approximation |
| InvoiceIssuer | Constant | Amazon Web Services, Inc. |
| ListCost | line_item_unblended_cost | Source unblended cost used as a proxy; not independently verified list cost |
| ListUnitPrice | pricing_rate | Converted to numeric; list-price semantics not independently verified |
| PricingCategory | line_item_type | Standard for ordinary Usage; Committed for SavingsPlanCoveredUsage and RIFee; null for other types |
| PricingQuantity | line_item_usage_amount | Converted to numeric |
| PricingUnit | pricing_unit | Direct mapping |
| Provider | Constant | AWS |
| Publisher | Constant | Amazon Web Services |
| RegionId | product_region | Direct mapping |
| RegionName | Not available | Null |
| ResourceId | line_item_resource_id | Direct mapping |
| ResourceName | Not available | Null |
| ResourceType | Not available | Null |
| ServiceCategory | product_product_family | Direct mapping |
| ServiceName | product_servicecode | Direct mapping |
| SkuId | Not available | Null |
| SkuPriceId | Not available | Null |
| SubAccountId | line_item_usage_account_id | Available usage account identifier |
| SubAccountName | line_item_usage_account_name | Available usage account name |
| Tags | resource_tags_team, resource_tags_environment, resource_tags_application | Combined into a JSON object |

## 4. ChargeCategory Mapping

AWS uses different line item types to identify billing transactions.

The implemented mapping is:

| AWS line_item_type | FOCUS ChargeCategory |
|---|---|
| Usage | Usage |
| SavingsPlanCoveredUsage | Usage |
| RIFee | Purchase |
| Credit | Credit |
| Tax | Tax |
| Discount | Adjustment |
| Refund | Usage (provisional) |

### Mapping Explanation

- **Usage:** Represents ordinary AWS service consumption.
- **SavingsPlanCoveredUsage:** Represents service usage covered by a Savings Plan.
- **RIFee:** Represents a recurring Reserved Instance fee and is mapped to Purchase.
- **Credit:** Represents provider-granted credits.
- **Tax:** Represents tax charges.
- **Discount:** Represents discount adjustments and is mapped to Adjustment.
- **Refund:** The available descriptions identify service billing refunds but do not identify the original charge category. Usage is used provisionally. The original category cannot be verified from the available source.

The transformation preserves all 1,500 source records, including credits, discounts, refunds, and taxes.

## 5. Cost and Pricing Mapping

The AWS dataset contains three cost-related source fields:

- `line_item_unblended_cost`
- `line_item_blended_cost`
- `line_item_net_unblended_cost`

These fields were compared during dataset analysis to understand their differences and determine their use in the FOCUS transformation.

### 5.1 BilledCost

The implemented mapping is:

`BilledCost = line_item_net_unblended_cost`

Net unblended cost is used as the available source cost measure after applicable discounts.

However, the dataset contains 130 SavingsPlanCoveredUsage records with zero net unblended cost.

These records have non-zero unblended costs, and the dataset does not contain corresponding Savings Plan negation records.

Consequently, the resulting BilledCost cannot be considered fully reconciled against an actual AWS invoice.

### 5.2 ContractedCost

The transformation uses the available pricing rate and usage quantity:

`ContractedCost = pricing_rate × line_item_usage_amount`

The calculated value is used for usage and commitment-related records.

For Credit, Tax, Discount, and Refund records, the source unblended cost is retained because the ordinary quantity × rate calculation is not applicable to those adjustment records.

This is a provisional derivation because the dataset does not independently establish negotiated contracted pricing for every record.

### 5.3 ListCost

The implemented mapping is:

`ListCost = line_item_unblended_cost`

The source unblended cost is used as a proxy because a separately verified list-price cost is not available.

This mapping should not be interpreted as proof that the source unblended cost is equivalent to the FOCUS list-price cost.

### 5.4 EffectiveCost

The transformation uses:

- `line_item_unblended_cost` for most records.
- `line_item_blended_cost` for SavingsPlanCoveredUsage records.

Blended cost is used as a provisional approximation for Savings Plan covered usage.

However, blended cost is not necessarily equivalent to fully amortized FOCUS EffectiveCost.

The source dataset does not contain sufficient Savings Plan and Reserved Instance commitment allocation information to calculate fully amortized effective costs reliably.

Therefore, EffectiveCost is provisional and requires more complete commitment data for full semantic accuracy.

### 5.5 Cost Validation Results

The following totals were obtained from the transformed AWS FOCUS dataset.

| FOCUS Cost Field | Total (USD) |
|---|---:|
| BilledCost | 12,697.4698 |
| ContractedCost | 13,922.0121 |
| EffectiveCost | 13,629.8178 |
| ListCost | 13,922.0121 |

The source cost totals were:

| AWS Source Cost Field | Total (USD) |
|---|---:|
| line_item_unblended_cost | 13,922.0121 |
| line_item_net_unblended_cost | 12,697.4698 |
| line_item_blended_cost | 13,299.3134 |

The difference between unblended and net unblended cost occurs in the 130 SavingsPlanCoveredUsage records.

The net unblended cost for these records is zero, while their combined unblended cost is 1,224.5423 USD.

This is an important limitation when interpreting the resulting BilledCost.

## 6. PricingCategory Mapping

PricingCategory is derived from the AWS line item type where the available information supports a classification.

| AWS line_item_type | FOCUS PricingCategory |
|---|---|
| Usage | Standard |
| SavingsPlanCoveredUsage | Committed |
| RIFee | Committed |
| Credit | Null |
| Discount | Null |
| Tax | Null |
| Refund | Null |

The resulting pricing-category distribution is:

| PricingCategory | Number of Records |
|---|---:|
| Standard | 1,110 |
| Committed | 200 |
| Null | 190 |
| Total | 1,500 |

The 200 Committed records consist of 130 Savings Plan covered-usage records and 70 Reserved Instance recurring-fee records.

The remaining 190 records are adjustment, credit, tax, and refund records for which a pricing category is not assigned.

## 7. Commitment Discount Mapping

The AWS source dataset contains the following billing types:

- SavingsPlanCoveredUsage
- RIFee

However, it does not contain separate commitment identifiers, commitment names, reservation identifiers, or Savings Plan identifiers.

Consequently, the following FOCUS fields cannot be reliably populated:

- CommitmentDiscountId
- CommitmentDiscountName
- CommitmentDiscountCategory
- CommitmentDiscountStatus
- CommitmentDiscountType

These fields are left null rather than assigning fabricated commitment information.

Although SavingsPlanCoveredUsage and RIFee are identified through their source line item types, this does not provide the detailed commitment information required to populate the corresponding FOCUS fields.

## 8. Resource and Tag Mapping

### 8.1 Resource Information

AWS provides the following resource-related fields:

| AWS Column | FOCUS Column |
|---|---|
| line_item_resource_id | ResourceId |
| product_region | RegionId |
| product_availability_zone | AvailabilityZone |

ResourceName and ResourceType are not directly available as separate source columns.

Some records also have missing resource identifiers or availability-zone values.

### 8.2 Resource Tags

The source dataset contains three resource tag columns:

- `resource_tags_team`
- `resource_tags_environment`
- `resource_tags_application`

These fields are combined into a JSON object under the FOCUS Tags column.

Example:

```json
{
  "team": "Platform",
  "environment": "Development",
  "application": "FinOpsFlow"
}
```

Missing tag values are excluded from the generated JSON object.

If all three tag values are missing, the Tags field is left null.

## 9. Missing and Unavailable Source Information

Some FOCUS fields cannot be populated directly because the cleaned AWS dataset does not contain corresponding source information.

Examples include:

- Separate payer account identifiers.
- Separate resource names.
- Commitment identifiers and names.
- Commitment allocation and amortization details.
- Separate region display names.
- Dedicated SKU identifiers and price identifiers.
- Independently verified list-price information.

These fields are handled using null values or documented derivations where appropriate.

The transformation does not invent missing source information.

## 10. Transformation and Validation

The AWS-to-FOCUS transformation is implemented in:

`ingestion/aws_to_focus.py`

The transformed dataset is saved to:

`data/processed/aws_focus.parquet`

The transformation process includes:

1. Reading the cleaned AWS billing Parquet dataset.
2. Mapping available AWS source columns to FOCUS 1.0 fields.
3. Applying charge-category and pricing-category transformations.
4. Converting account identifiers and other fields to appropriate data types.
5. Mapping available cost and pricing information.
6. Combining resource tags into JSON.
7. Handling unavailable and missing source information.
8. Validating the resulting dataset against the common FOCUS schema.
9. Saving the transformed dataset in Parquet format.

### Validation Results

The transformation was executed successfully.

| Validation Check | Result |
|---|---|
| AWS source records | 1,500 |
| FOCUS output records | 1,500 |
| FOCUS output columns | 43 |
| Record count preservation | Passed |
| Mandatory columns present | Passed |
| Mandatory values populated | Passed |
| Common schema validation | Passed |

The schema validation confirms that the output follows the structural checks implemented in the FinOpsFlow common schema validator.

It does not independently establish complete FOCUS 1.0 semantic or financial conformance.

## 11. Known Limitations

The AWS source dataset does not provide all information required to populate every FOCUS field.

The following limitations are identified:

1. The payer account identifier is unavailable. The available usage account identifier is used as an account proxy.
2. Commitment identifiers and allocation details are unavailable.
3. Fully amortized EffectiveCost cannot be reliably calculated from the available fields.
4. ListCost is based on unblended cost as a proxy and is not independently verified against list pricing.
5. ResourceName and some resource metadata are unavailable.
6. Region display names and dedicated SKU identifiers are unavailable.
7. Savings Plan covered-usage records contain zero net unblended cost values.
8. Corresponding Savings Plan negation records are not present in the dataset, preventing reliable reconciliation of covered usage against the complete billing transaction.
9. Refund records do not identify the original charge category, so their Usage classification is provisional.
10. The resulting cost fields require additional source information for complete semantic and invoice-level validation.

These limitations are documented to maintain transparency and prevent incorrect financial interpretations.

## 12. Conclusion

The AWS-to-FOCUS transformation standardizes the available AWS billing information into the FinOpsFlow common FOCUS 1.0 schema.

The transformation preserves the source record count, standardizes provider-specific fields, maps charge and pricing categories, converts resource tags into JSON, and validates the resulting dataset against the common schema.

Fields that cannot be reliably derived from the source data are documented rather than populated with unsupported assumptions.

The resulting AWS FOCUS dataset can be integrated with the Azure-to-FOCUS output for multi-cloud analysis, with the documented cost-field limitations taken into account.