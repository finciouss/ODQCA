import pandas as pd
from odqca.rules import resolve_field_names
from odqca.ingestion import coerce_types
from odqca.checks import completeness_run, range_logical_run

def test_completeness_scores():
    df = pd.DataFrame({
        "record_id": [1,2],
        "timestamp": ["2024-01-01","2024-01-02"],
        "category": ["A","B"],
        "quantity": [10,None],
        "unit_value": [2.5,5.0],
        "total_value": [25.0, None],
    })
    mapping = resolve_field_names(list(df.columns))
    df2 = coerce_types(df, {k:v for k,v in mapping.items() if v})
    details, summary = completeness_run(df2, {k:v for k,v in mapping.items() if v})
    assert not details.empty
    assert "completeness_score" in details.columns

def test_range_mismatch_and_negative():
    df = pd.DataFrame({
        "record_id": [1,2,3],
        "timestamp": ["2024-01-01","2024-01-02","2024-01-03"],
        "category": ["A","A","A"],
        "quantity": [10,-5,3],
        "unit_value": [2.0,1.0,2.0],
        "total_value": [15.0, -5.0, 7.0],
    })
    mapping = resolve_field_names(list(df.columns))
    df2 = coerce_types(df, {k:v for k,v in mapping.items() if v})
    details = range_logical_run(df2, {k:v for k,v in mapping.items() if v})
    assert "range_negative_quantity" in details["issue_type"].values
    assert "range_negative_total_value" in details["issue_type"].values
    assert "logic_mismatch_unit_times_quantity_total" in details["issue_type"].values

