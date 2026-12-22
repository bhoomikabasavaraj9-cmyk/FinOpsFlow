## Combined FOCUS Dataset Validation

### Objective

A separate validation script was developed to verify the integrity and consistency of the combined AWS and Azure FOCUS 1.0 dataset.

### Validation Script

`ingestion/validate_combined_focus.py`

### Validation Checks

The script performs the following checks:

1. Reads the AWS, Azure, and combined FOCUS Parquet datasets.
2. Verifies that the combined record count equals the sum of the AWS and Azure source record counts.
3. Checks that the combined dataset contains the expected number of records for each cloud provider.
4. Verifies FOCUS column names and column order.
5. Checks data type consistency across AWS, Azure, and combined datasets.
6. Checks numeric FOCUS fields for invalid values.
7. Runs the common FOCUS 1.0 schema validation function.

### Validation Results

| Metric | Result |
|---|---:|
| AWS records | 1,500 |
| Azure records | 135,253 |
| Combined records | 136,753 |
| FOCUS columns | 43 |
| Invalid numeric values | 0 |
| Provider count check | Passed |
| Column consistency | Passed |
| Data type consistency | Passed |
| Common FOCUS schema validation | Passed |

### Execution

The validation script can be executed using:

`python -m ingestion.validate_combined_focus`

### Outcome

The combined AWS and Azure dataset passed all implemented validation checks. The dataset contains 136,753 records and 43 FOCUS columns, with consistent column order and data types across both cloud providers.

The validation script provides an independent verification step after combining the provider-specific FOCUS datasets.
