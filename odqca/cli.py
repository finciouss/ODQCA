import argparse
import os
import pandas as pd
from .ingestion import load_dataframe, infer_schema, validate_required_columns, coerce_types
from .checks import completeness_run, type_format_run, range_logical_run, consistency_run, outliers_run
from .scoring import compute_record_score, aggregate_metrics
from .reporting import assemble_details, write_outputs
from .rules import resolve_field_names

def main():
    p = argparse.ArgumentParser(prog="odqca", description="Operational Data Quality and Consistency Analysis")
    p.add_argument("input", help="Path to CSV or Excel file")
    p.add_argument("--out", default="odqca_output", help="Output directory")
    p.add_argument("--outlier_method", choices=["zscore", "iqr"], default="zscore")
    args = p.parse_args()
    df = load_dataframe(args.input)
    schema = infer_schema(df)
    mapping, missing = validate_required_columns(df)
    if missing:
        print("Missing required columns:", ", ".join(missing))
        raise SystemExit(2)
    df2 = coerce_types(df, mapping)
    c_details, c_summary = completeness_run(df2, mapping)
    t_details = type_format_run(df, mapping)
    r_details = range_logical_run(df2, mapping)
    s_details = consistency_run(df2, mapping)
    o_details = outliers_run(df2, mapping, method=args.outlier_method)
    details = assemble_details([c_details, t_details, r_details, s_details, o_details])
    record_scores = {}
    rid_col = mapping.get("record_id")
    if rid_col:
        for rid in df2[rid_col].dropna().unique():
            record_scores[rid] = compute_record_score(details, rid)
    summary = aggregate_metrics(details)
    summary["record_scores"] = {str(k): int(v) for k, v in record_scores.items()}
    summary["missing_pct"] = dict(zip(list(c_summary["column"]), list(c_summary["missing_pct"])))
    paths = write_outputs(details, summary, args.out)
    print("Issues CSV:", paths["issues_csv"])
    print("Report JSON:", paths["report_json"])

if __name__ == "__main__":
    main()
