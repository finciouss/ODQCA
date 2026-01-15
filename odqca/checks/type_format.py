from typing import Dict, List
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
            v = row[c]
            if pd.isna(v):
                continue
            if not isinstance(v, (int, float, np.integer, np.floating)):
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
            v = row[dt_col]
            if pd.isna(v):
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
                if not pd.api.types.is_datetime64_any_dtype(df[dt_col]):
                    pass
                else:
                    pass
    details = pd.DataFrame(rows)
    if not details.empty:
        details["category"] = "TYPE_FORMAT"
        details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details

