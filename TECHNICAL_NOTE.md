# Technical Note: Data Quality Before Analytics

## Why Data Quality Precedes Analytics
- Analytics outcomes depend on the integrity and reliability of input data.
- Operational datasets often exhibit missingness, inconsistencies, and logical violations that distort aggregates and trends.
- Early detection reduces downstream rework, prevents misleading KPIs, and stabilizes pipelines.

## Rule-Based Validation Trade-Offs
- Advantages
  - Transparent and explainable checks.
  - Deterministic behavior suitable for operational environments.
  - Easy to audit and tune.
- Trade-offs
  - Domain-agnostic rules may miss context-specific constraints.
  - Static thresholds can under/over-flag edge cases.
  - No automatic correction; requires human triage.

## Integration Upstream of ML/Analytics
- Place ODQCA before feature engineering or metric computation.
- Use the JSON summary to gate pipeline runs, escalate alerts, or annotate records.
- Export the issues table to attach diagnostics for row-level filtering or human review.
- Maintain versioned rule sets and thresholds per data source to evolve checks safely.

