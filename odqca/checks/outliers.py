from typing import Dict, List
import pandas as pd
import numpy as np

def zscore(series: pd.Series) -> pd.Series:
    s = series.astype(float)
    m = s.mean()
    sd = s.std(ddof=0)
    if sd == 0 or np.isnan(sd):
        return pd.Series([0.0] * len(s), index=s.index)
    return (s - m) / sd

def iqr_flags(series: pd.Series) -> pd.Series:
    s = series.astype(float)
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0 or np.isnan(iqr):
        return pd.Series([False] * len(s), index=s.index)
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    return (s < lower) | (s > upper)

def run(df: pd.DataFrame, mapping: Dict[str, str], method: str = "zscore") -> pd.DataFrame:
    rows = []
    rid_col = mapping.get("record_id")
    fields = [mapping.get("quantity"), mapping.get("unit_value"), mapping.get("total_value")]
    cols = [c for c in fields if c]
    if not cols:
        return pd.DataFrame([])
    for c in cols:
        s = pd.to_numeric(df[c], errors="coerce")
        if method == "iqr":
            flags = iqr_flags(s)
            for i, flag in flags.items():
                if flag:
                    rid = df.iloc[i][rid_col] if rid_col else None
                    rows.append(
                        {
                            "record_id": rid,
                            "issue_type": "outlier_iqr",
                            "severity": "LOW",
                            "explanation": "Statistical outlier (IQR)",
                            "affected_fields": [c],
                        }
                    )
        else:
            zs = zscore(s)
            for i, z in zs.items():
                if abs(z) >= 3.0:
                    rid = df.iloc[i][rid_col] if rid_col else None
                    sev = "LOW" if abs(z) < 4.5 else "MEDIUM"
                    rows.append(
                        {
                            "record_id": rid,
                            "issue_type": "outlier_zscore",
                            "severity": sev,
                            "explanation": "Statistical outlier (Z-score)",
                            "affected_fields": [c],
                        }
                    )
    details = pd.DataFrame(rows)
    if not details.empty:
        details["category"] = "OUTLIERS"
        details["affected_fields"] = details["affected_fields"].apply(lambda x: list(x) if isinstance(x, list) else [])
    return details

