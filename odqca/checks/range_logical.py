from typing import Dict, List
import pandas as pd
import numpy as np
from datetime import datetime, timezone

def run(df: pd.DataFrame, mapping: Dict[str, str], tolerance: float = 1e-6) -> pd.DataFrame:
    rows = []
    rid_col = mapping.get("record_id")
    dt_col = mapping.get("datetime")
    q_col = mapping.get("quantity")
    u_col = mapping.get("unit_value")
    t_col = mapping.get("total_value")
    now = datetime.now(timezone.utc)
    for i, row in df.iterrows():
        rid = row[rid_col] if rid_col else None
        q = row[q_col] if q_col else None
        u = row[u_col] if u_col else None
        tot = row[t_col] if t_col else None
        if q_col and pd.notna(q) and q < 0:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "range_negative_quantity",
                    "severity": "HIGH",
                    "explanation": "Negative quantity",
                    "affected_fields": [q_col],
                }
            )
        if u_col and pd.notna(u) and u < 0:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "range_negative_unit_value",
                    "severity": "HIGH",
                    "explanation": "Negative unit_value",
                    "affected_fields": [u_col],
                }
            )
        if t_col and pd.notna(tot) and tot < 0:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "range_negative_total_value",
                    "severity": "HIGH",
                    "explanation": "Negative total_value",
                    "affected_fields": [t_col],
                }
            )
        if q_col and t_col and pd.notna(q) and q == 0 and pd.notna(tot) and abs(tot) > tolerance:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "logic_zero_quantity_nonzero_total",
                    "severity": "MEDIUM",
                    "explanation": "Zero quantity with non-zero total",
                    "affected_fields": [q_col, t_col],
                }
            )
        if q_col and u_col and t_col and pd.notna(q) and pd.notna(u) and pd.notna(tot):
            expected = float(q) * float(u)
            if abs(expected - float(tot)) > max(tolerance, 1e-6 * max(abs(expected), 1.0)):
                rows.append(
                    {
                        "record_id": rid,
                        "issue_type": "logic_mismatch_unit_times_quantity_total",
                        "severity": "MEDIUM",
                        "explanation": "unit_value × quantity ≠ total_value",
                        "affected_fields": [q_col, u_col, t_col],
                    }
                )
        if dt_col:
            v = row[dt_col]
            if pd.notna(v) and v.tzinfo is None:
                pass
            if pd.notna(v) and v > now:
                rows.append(
                    {
                        "record_id": rid,
                        "issue_type": "logic_future_timestamp",
                        "severity": "LOW",
                        "explanation": "Timestamp in the future",
                        "affected_fields": [dt_col],
                    }
                )
    details = pd.DataFrame(rows)
    if not details.empty:
        details["category"] = "RANGE_LOGICAL"
        details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details

