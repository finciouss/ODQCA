from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from .rules import resolve_field_names, required_fields_present

def load_dataframe(path: str) -> pd.DataFrame:
    ext = path.strip().lower()
    if ext.endswith(".csv"):
        return pd.read_csv(path)
    if ext.endswith(".xlsx") or ext.endswith(".xls"):
        return pd.read_excel(path)
    raise ValueError("Unsupported file format")

def infer_schema(df: pd.DataFrame) -> Dict[str, str]:
    schema: Dict[str, str] = {}
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_datetime64_any_dtype(s):
            schema[c] = "datetime"
        elif pd.api.types.is_numeric_dtype(s):
            if pd.api.types.is_integer_dtype(s):
                schema[c] = "integer"
            else:
                schema[c] = "float"
        else:
            try:
                pd.to_datetime(s, errors="raise")
                schema[c] = "datetime"
            except Exception:
                try:
                    pd.to_numeric(s, errors="raise")
                    schema[c] = "float"
                except Exception:
                    schema[c] = "string"
    return schema

def validate_required_columns(df: pd.DataFrame) -> Tuple[Dict[str, str], List[str]]:
    resolved = resolve_field_names(list(df.columns))
    ok, missing = required_fields_present(resolved)
    if not ok:
        return {}, missing
    mapping = {k: v for k, v in resolved.items() if v is not None}
    return mapping, []

def coerce_types(df: pd.DataFrame, mapping: Dict[str, str]) -> pd.DataFrame:
    out = df.copy()
    dt = mapping.get("datetime")
    if dt:
        out[dt] = pd.to_datetime(out[dt], errors="coerce", utc=True)
    for k in ["quantity", "unit_value", "total_value"]:
        col = mapping.get(k)
        if col and col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out

