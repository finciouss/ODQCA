from typing import Dict, List, Tuple
import pandas as pd

SEVERITY_WEIGHTS = {"LOW": 1, "MEDIUM": 3, "HIGH": 6}

def compute_record_score(issues: pd.DataFrame, record_id) -> int:
    base = 100
    if issues.empty:
        return base
    rid_issues = issues[issues["record_id"] == record_id]
    penalty = 0
    for _, r in rid_issues.iterrows():
        penalty += SEVERITY_WEIGHTS.get(str(r["severity"]), 0)
        if r.get("issue_type") == "completeness_missing_critical":
            penalty += 10
    score = max(0, base - penalty)
    return int(score)

def aggregate_metrics(issues: pd.DataFrame) -> Dict[str, object]:
    if issues.empty:
        return {
            "total_issues": 0,
            "issues_by_category": {},
            "high_severity_records": [],
        }
    by_cat = issues.groupby("category")["issue_type"].count().to_dict()
    hi = issues[issues["severity"] == "HIGH"]["record_id"].dropna().unique().tolist()
    return {
        "total_issues": int(len(issues)),
        "issues_by_category": {str(k): int(v) for k, v in by_cat.items()},
        "high_severity_records": hi,
    }

