
# Cloud Cost Anomaly Detection

## Overview
FinOpsFlow uses two methods to identify unusual daily AWS cloud spending:

1. Median Absolute Deviation (MAD)
2. Isolation Forest (Machine Learning)

## 1. MAD Detection
MAD identifies unusually high costs using the median daily cost and median absolute deviation.

Anomaly threshold:

`Median + (3 × 1.4826 × MAD)`

## 2. Isolation Forest
Isolation Forest identifies unusual spending patterns using machine learning.

Configuration:
- Estimators: 100
- Contamination: 5%
- Random state: 42

## 3. Detection Results

Dataset: 30 days of AWS billing data (November 2026).

- MAD anomalies: 1
- Isolation Forest anomalies: 2
- Combined anomalies: 2

Detected dates:
- November 1, 2026: $3,104.17
- November 15, 2026: $578.10

## 4. Output
Results are saved to:

`data/processed/cost_anomalies.parquet`

The output includes separate detection flags for MAD and Isolation Forest.

## 5. Limitations
- Detection is based on 30 days of billing data.
- Isolation Forest uses an assumed contamination rate of 5%.
- Detected anomalies are statistical flags and require further investigation.
- More historical data is needed to evaluate detection reliability.

## Conclusion
Combining MAD and Isolation Forest provides two complementary approaches to identifying unusual cloud spending patterns in FinOpsFlow.
