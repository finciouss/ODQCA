from typing import Dict, List, Optional
import os
import json
import pandas as pd

def assemble_details(dfs: List[pd.DataFrame]) -> pd.DataFrame:
    parts = [d for d in dfs if d is not None and not d.empty]
    if not parts:
        return pd.DataFrame(columns=["record_id","issue_type","severity","explanation","affected_fields","category"])
    return pd.concat(parts, ignore_index=True)

def write_outputs(details: pd.DataFrame, summary: Dict[str, object], output_dir: str) -> Dict[str, str]:
    os.makedirs(output_dir, exist_ok=True)
    issues_path = os.path.join(output_dir, "issues.csv")
    summary_path = os.path.join(output_dir, "report.json")
    details.to_csv(issues_path, index=False)
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return {"issues_csv": issues_path, "report_json": summary_path}

