from typing import Dict, List
import pandas as pd

def run(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    critical = [mapping[k] for k in ["record_id", "datetime", "category", "quantity", "unit_value"] if k in mapping]
    rows = []
    missing_pct = {}
    for c in df.columns:
        missing_pct[c] = float(df[c].isna().mean() * 100.0)
    for i, row in df.iterrows():
        rid_col = mapping.get("record_id")
        rid = row[rid_col] if rid_col else None
        present = 0
        for c in critical:
            if pd.notna(row[c]):
                present += 1
        score = int(round(100.0 * present / max(len(critical), 1)))
        if present < len(critical):
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "completeness_missing_critical",
                    "severity": "HIGH",
                    "explanation": "Missing critical fields",
                    "affected_fields": [c for c in critical if pd.isna(row[c])],
                    "completeness_score": score,
                }
            )
        else:
            rows.append(
                {
                    "record_id": rid,
                    "issue_type": "completeness_score",
                    "severity": "LOW",
                    "explanation": "Completeness score",
                    "affected_fields": [],
                    "completeness_score": score,
                }
            )
    summary = pd.DataFrame({"column": list(missing_pct.keys()), "missing_pct": list(missing_pct.values())})
    details = pd.DataFrame(rows)
    details["category"] = "COMPLETENESS"
    details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details, summary

