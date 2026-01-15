from typing import Dict, List, Optional, Tuple

DEFAULT_REQUIRED_FIELDS = ["record_id", "category", "quantity", "unit_value"]
DATETIME_FIELDS = ["timestamp", "date"]
OPTIONAL_FIELDS = ["total_value", "status"]

def resolve_field_names(columns: List[str]) -> Dict[str, Optional[str]]:
    resolved = {k: None for k in DEFAULT_REQUIRED_FIELDS + OPTIONAL_FIELDS + ["datetime"]}
    for c in columns:
        lc = c.strip().lower()
        if lc in DEFAULT_REQUIRED_FIELDS:
            resolved[lc] = c
        if lc in OPTIONAL_FIELDS:
            resolved[lc] = c
        if lc in DATETIME_FIELDS:
            resolved["datetime"] = c
    return resolved

def required_fields_present(resolved: Dict[str, Optional[str]]) -> Tuple[bool, List[str]]:
    missing = []
    for f in DEFAULT_REQUIRED_FIELDS + ["datetime"]:
        if resolved.get(f) is None:
            missing.append(f)
    return len(missing) == 0, missing

