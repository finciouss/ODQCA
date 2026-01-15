from typing import Dict
import pandas as pd
import numpy as np

def run(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    rows = []
    rid_col = mapping.get("record_id")
    dt_col = mapping.get("datetime")
    for i, row in df.iterrows():
        rid = row[rid_col] if rid_col else None
        numeric_fields = [mapping.get("quantity"), mapping.get("unit_value"), mapping.get("total_value")]
        nf = [c for c in numeric_fields if c]
        invalid_numeric = []
        for c in nf:
            raw = row[c]
            if pd.isna(raw):
                continue
            if isinstance(raw, str):
                if raw.strip() == "":
                    continue
                coerced = pd.to_numeric(pd.Series([raw]), errors="coerce").iloc[0]
                if pd.isna(coerced):
                    invalid_numeric.append(c)
            else:
                if not isinstance(raw, (int, float, np.integer, np.floating)):
                    coerced = pd.to_numeric(pd.Series([raw]), errors="coerce").iloc[0]
                    if pd.isna(coerced):
                        invalid_numeric.append(c)
        if invalid_numeric:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "type_non_numeric",
                    "severity": "MEDIUM",
                    "explanation": "Non-numeric value in numeric field",
                    "affected_fields": invalid_numeric,
                }
            )
        if dt_col:
            raw_dt = row[dt_col]
            if pd.isna(raw_dt) or (isinstance(raw_dt, str) and raw_dt.strip() == ""):
                rows.append(
                    {
                        "record_id": rid,
                        "issue_type": "type_datetime_missing",
                        "severity": "HIGH",
                        "explanation": "Missing datetime",
                        "affected_fields": [dt_col],
                    }
                )
            else:
                coerced_dt = pd.to_datetime(pd.Series([raw_dt]), errors="coerce", utc=True).iloc[0]
                if pd.isna(coerced_dt):
                    rows.append(
                        {
                            "record_id": rid,
                            "issue_type": "type_invalid_datetime_format",
                            "severity": "MEDIUM",
                            "explanation": "Invalid datetime format",
                            "affected_fields": [dt_col],
                        }
                    )
    details = pd.DataFrame(rows)
    if not details.empty:
        details["category"] = "TYPE_FORMAT"
        details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details
