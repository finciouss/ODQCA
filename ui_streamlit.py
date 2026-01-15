import streamlit as st
import pandas as pd
from odqca.ingestion import infer_schema, validate_required_columns, coerce_types
from odqca.rules import resolve_field_names
from odqca.checks import completeness_run, type_format_run, range_logical_run, consistency_run, outliers_run
from odqca.scoring import compute_record_score, aggregate_metrics

st.set_page_config(page_title="Operational Data Quality", layout="wide")
st.title("Operational Data Quality and Consistency Analysis")
uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
method = st.selectbox("Outlier method", ["zscore", "iqr"])
if uploaded:
    if uploaded.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)
    schema = infer_schema(df)
    mapping, missing = validate_required_columns(df)
    if missing:
        st.error("Missing required columns: " + ", ".join(missing))
    else:
        df2 = coerce_types(df, mapping)
        c_details, c_summary = completeness_run(df2, mapping)
        t_details = type_format_run(df2, mapping)
        r_details = range_logical_run(df2, mapping)
        s_details = consistency_run(df2, mapping)
        o_details = outliers_run(df2, mapping, method=method)
        details = pd.concat([d for d in [c_details, t_details, r_details, s_details, o_details] if not d.empty], ignore_index=True) if any([not d.empty for d in [c_details, t_details, r_details, s_details, o_details]]) else pd.DataFrame(columns=["record_id","issue_type","severity","explanation","affected_fields","category"])
        rid_col = mapping.get("record_id")
        scores = {}
        if rid_col:
            for rid in df2[rid_col].dropna().unique():
                scores[rid] = compute_record_score(details, rid)
        summary = aggregate_metrics(details)
        summary["record_scores"] = scores
        summary["missing_pct"] = dict(zip(list(c_summary["column"]), list(c_summary["missing_pct"])))
        st.subheader("Summary")
        st.json(summary)
        st.subheader("Flagged Records")
        st.dataframe(details)

