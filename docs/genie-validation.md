# AETHER — Databricks Genie validation

Date: 2026-12-16

## Live smoke test

Prompt: For the AETHER project only, identify accessible tables in workspace.aether_incremental and workspace.aether, and verify batch ledger totals (raw, accepted, rejected, duplicates) using a read-only SQL query. Do not use unrelated data.

Genie completed the response and both SQL statements returned SUCCEEDED with non-truncated results.

```sql
SELECT batch_id, raw_rows, accepted, rejected, duplicates,
       accepted + rejected + duplicates AS calculated_total,
       raw_rows - accepted - rejected - duplicates AS difference
FROM workspace.aether_incremental.ledger ORDER BY batch_id;
```

| Batch | Raw | Accepted | Rejected | Duplicates | Difference |
|---|---:|---:|---:|---:|---:|
| 0 | 1011 | 990 | 11 | 10 | 0 |
| 1 | 1011 | 990 | 11 | 10 | 0 |
| 2 | 1011 | 990 | 11 | 10 | 0 |

```sql
SELECT COUNT(*) AS total_batches, SUM(raw_rows) AS total_raw_rows,
       SUM(accepted) AS total_accepted, SUM(rejected) AS total_rejected,
       SUM(duplicates) AS total_duplicates,
       SUM(accepted + rejected + duplicates) AS sum_of_categories,
       ROUND(100.0 * SUM(accepted) / NULLIF(SUM(raw_rows),0),2) AS acceptance_pct
FROM workspace.aether_incremental.ledger;
```

| Metric | Expected from prior pipeline runs | Observed | Result |
|---|---:|---:|---|
| Batches | 3 | 3 | Pass |
| Raw | 3033 | 3033 | Pass |
| Accepted | 2970 | 2970 | Pass |
| Rejected | 33 | 33 | Pass |
| Duplicates | 30 | 30 | Pass |
| Acceptance % | 97.92 | 97.92 | Pass |

All three batches reconcile exactly. The AI narrative matches the retrieved SQL results. This is one live smoke test, not a general accuracy benchmark. Dedicated Genie space configuration, broader question coverage, adversarial/read-only enforcement tests and dashboard redesign remain unverified. No private workspace links or credentials are included in this public evidence file.
