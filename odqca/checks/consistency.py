from typing import Dict, List
import pandas as pd

def run(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    rows = []
    rid_col = mapping.get("record_id")
    cat_col = mapping.get("category")
    status_col = mapping.get("status")
    if not rid_col:
        return pd.DataFrame([])
    grouped = df.groupby(rid_col)
    for rid, g in grouped:
        if cat_col and g[cat_col].nunique(dropna=True) > 1:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "consistency_conflicting_category",
                    "severity": "MEDIUM",
                    "explanation": "Conflicting category for same record_id",
                    "affected_fields": [cat_col],
                }
            )
        if status_col and g[status_col].nunique(dropna=True) > 1:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "consistency_conflicting_status",
                    "severity": "LOW",
                    "explanation": "Conflicting status for same record_id",
                    "affected_fields": [status_col],
                }
            )
        if g.drop(columns=[c for c in [cat_col, status_col] if c]).duplicated().any():
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "consistency_repeated_inconsistent_records",
                    "severity": "MEDIUM",
                    "explanation": "Repeated records with inconsistent values",
                    "affected_fields": [],
                }
            )
    details = pd.DataFrame(rows)
    if not details.empty:
        details["category"] = "CONSISTENCY"
        details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details

