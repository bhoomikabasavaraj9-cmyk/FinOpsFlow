
# AWS Billing Configuration

AWS_CONFIG = {
    "required_columns": [
        "bill_invoice_id",
        "bill_billing_period_start_date",
        "line_item_id",
        "line_item_usage_start_date",
        "line_item_usage_type",
        "product_servicecode",
        "line_item_usage_amount",
        "line_item_unblended_cost",
        "line_item_currency_code"
    ],

    "date_columns": [
        "bill_billing_period_start_date",
        "bill_billing_period_end_date",
        "line_item_usage_start_date",
        "line_item_usage_end_date"
    ],

    "numeric_columns": [
        "line_item_usage_amount",
        "pricing_rate",
        "line_item_unblended_cost",
        "line_item_blended_cost",
        "line_item_net_unblended_cost"
    ]
}

# Azure Billing Configuration

AZURE_CONFIG = {
    "required_columns": [
        "SubscriptionId",
        "Date",
        "ProductName",
        "MeterCategory",
        "Quantity",
        "CostInBillingCurrency",
        "BillingCurrencyCode"
    ],

    "date_columns": [
        "Date",
        "BillingPeriodStartDate",
        "BillingPeriodEndDate"
    ],

    "numeric_columns": [
        "Quantity",
        "EffectivePrice",
        "CostInBillingCurrency",
        "UnitPrice",
        "PayGPrice"
    ]
}