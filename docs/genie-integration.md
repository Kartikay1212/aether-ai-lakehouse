# AETHER — Databricks Genie integration

## Architecture

```mermaid
flowchart TD
 A[ChatGPT natural-language prompt] --> B[Databricks connector / MCP]
 B --> C[Genie]
 C --> D[Unity Catalog metadata and permissions]
 C --> E[Generated SQL]
 E --> F[SQL execution against Delta tables]
 F --> G[Grounded natural-language answer]
```

## Implementation

The connected Databricks integration was used to submit a natural-language question, poll the response until completion, and retrieve both SQL result sets. No SQL was supplied in the initial prompt.

### Reproduce the test

Open Genie in your Databricks workspace (or connect the Databricks integration to ChatGPT), authenticate with an authorized account, and submit:

> For the AETHER project only, identify accessible tables in workspace.aether_incremental and workspace.aether, and verify batch ledger totals (raw, accepted, rejected, duplicates) using a read-only SQL query. Do not use unrelated data.

Inspect the generated SQL, execution results and final narrative. Compare the results with the pipeline ledger.

## Metadata discovery

Genie identified 12 tables across two schemas in the workspace catalog:

- `aether`: bronze_orders, silver_orders, gold_daily_revenue, quality_latest, quarantine_orders.
- `aether_incremental`: bronze, silver_orders, gold_market, ledger, quarantine, customer_observations, customer_history.

The ledger was selected for batch reconciliation.

## Generated SQL

```sql
SELECT batch_id, raw_rows, accepted, rejected, duplicates,
       accepted + rejected + duplicates AS calculated_total,
       raw_rows - accepted - rejected - duplicates AS difference
FROM workspace.aether_incremental.ledger
ORDER BY batch_id;
```

```sql
SELECT COUNT(*) AS total_batches, SUM(raw_rows) AS total_raw_rows,
       SUM(accepted) AS total_accepted, SUM(rejected) AS total_rejected,
       SUM(duplicates) AS total_duplicates,
       SUM(accepted + rejected + duplicates) AS sum_of_categories,
       ROUND(100.0 * SUM(accepted) / NULLIF(SUM(raw_rows), 0), 2) AS acceptance_pct
FROM workspace.aether_incremental.ledger;
```

Both queries succeeded. The results were 3 batches, 3033 raw records, 2970 accepted, 33 rejected, 30 duplicates and 97.92% acceptance. Every batch reconciled with zero difference. All six expected metrics matched (6/6), which is metric-level accuracy for one request, not overall model accuracy.

See [live validation evidence](genie-validation.md).

## Concepts demonstrated

| Concept | Application |
|---|---|
| LLM | Natural-language intent understanding |
| MCP | Application connectivity |
| Text-to-SQL | Automatic SQL generation |
| Metadata discovery | Relevant table and column identification |
| Grounding | Answers supported by actual query results |
| Unity Catalog | Metadata and permission governance |
| AI evaluation | Expected versus observed metrics |
| Conversational BI | Natural-language analytics |

## Further evaluation prompts

- What percentage of records were rejected?
- Which market generates the highest revenue?
- How many historical customer records exist?
- Explain ingestion data quality.

These follow-up prompts have not yet been validated.

## Limitations and next steps

A dedicated AETHER Genie Space has not yet been created or verified. Configure selected tables, business definitions, example SQL and benchmark questions in a dedicated space where supported. A read-only prompt is not a security boundary; enforce least-privilege permissions and validate access controls separately. Broader accuracy, ambiguity and hallucination tests remain pending. This integration uses synthetic project data; no credentials or private workspace URLs are included.
