# Operational Data Quality and Consistency Analysis (ODQCA)

## Problem Definition
- Structured operational datasets often contain missing values, inconsistencies, logical violations, and silent corruption that undermine downstream analytics and decision-making.
- ODQCA provides rule-based validation and reporting to proactively surface data quality risks.
- Scope is strictly data quality; no machine learning, predictions, or CRUD/user management.

## Assumptions
- Input data is CSV or Excel.
- Generic operational schema with columns such as: record_id, timestamp or date, category, quantity, unit_value, total_value (optional), status (optional).
- Field names may vary in case; timestamp or date is treated as the datetime field.

## Validation Rules
- Completeness
  - Missing values per column (%).
  - Missing critical fields per record: record_id, datetime, category, quantity, unit_value.
  - Per-record completeness score (0–100) based on presence of critical fields.
- Type & Format
  - Non-numeric values in quantity, unit_value, total_value.
  - Datetime parsing; missing datetime flagged as high severity.
- Range & Logical
  - Negative values in quantity, unit_value, total_value.
  - Quantity = 0 with non-zero total_value.
  - unit_value × quantity ≠ total_value using tolerance.
  - Timestamp in the future.
- Consistency
  - Same record_id with conflicting category.
  - Same record_id with conflicting status.
  - Repeated records with inconsistent values.
- Statistical Outliers
  - Z-score ≥ 3 (LOW) and ≥ 4.5 (MEDIUM).
  - IQR rule with 1.5×IQR whiskers.
  - Labeled as statistical outliers only.

## Scoring Logic
- Severity weights: LOW=1, MEDIUM=3, HIGH=6.
- Additional penalty for missing critical fields.
- Per-record Data Quality Score = 100 − sum(penalties), clamped to [0,100].
- Dataset-level metrics:
  - Total issues.
  - Issues by category.
  - High-severity records.
  - Missing percentage per column.

## Outputs
- Data Quality Report (JSON): summary metrics and record scores.
- Detailed Issues Table (CSV): record_id, issue_type, severity, explanation, affected_fields, category.
- Optional Streamlit UI for upload and visualization.

## Usage
### CLI
```bash
python -m odqca.cli path/to/data.csv --out odqca_output --outlier_method zscore
```
Outputs are written to `odqca_output/issues.csv` and `odqca_output/report.json`.

### Streamlit
```bash
streamlit run ui_streamlit.py
```
Upload a CSV or Excel file and view summary and flagged records.

## Installation
- Python 3.9+ recommended.
- Dependencies: pandas, numpy, streamlit (optional), openpyxl for Excel.
```bash
pip install pandas numpy openpyxl streamlit
```

## Limitations
- Rules are domain-agnostic and may require tuning for specific contexts.
- Statistical outliers are not necessarily errors.
- The system diagnoses issues; it does not correct data.
- Human review is required for final decisions.

