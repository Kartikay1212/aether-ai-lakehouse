# AETHER | Databricks Deployment & Validation

**Validation date:** December 16, 2026  
**Environment:** Databricks Free Edition, Serverless compute  
**Stack:** PySpark, Delta Lake, Unity Catalog, Databricks Jobs  
**Dataset:** Deterministic synthetic orders and customer attributes

## 1. Medallion architecture

Executed `01_lakehouse` and deployed five Delta tables in `workspace.aether`: bronze_orders, silver_orders, gold_daily_revenue, quarantine_orders and quality_latest.

| Quality metric | Count |
|---|---:|
| Raw records | 10,104 |
| Unique valid records | 9,900 |
| Rejected records | 102 |
| Duplicates | 102 |

Reconciliation: 9,900 + 102 + 102 = 10,104. The Gold layer exposes order_date, market, paid_orders and revenue_cents.

## 2. Incremental ingestion

Executed `02_incremental` in the dedicated `workspace.aether_incremental` schema. Validated three deterministic batches using the persisted batch ledger.

| Batch | Raw | Accepted | Rejected | Duplicates |
|---|---:|---:|---:|---:|
| 0 | 1011 | 990 | 11 | 10 |
| 1 | 1011 | 990 | 11 | 10 |
| 2 | 1011 | 990 | 11 | 10 |
| **Total** | **3033** | **2970** | **33** | **30** |

Initial execution runtime: 32.175 seconds. Initial Gold revenue: 593,955 cents (UK 197652, US 198288, India 198015), with 330 orders per market.

## 3. Idempotency and Delta MERGE

Replayed batch 1 and verified 1,980 Silver rows, 1,980 distinct order IDs, zero duplicate order IDs and two ledger entries.

| Market | Orders | Revenue (cents) |
|---|---:|---:|
| US | 660 | 395940 |
| India | 660 | 396303 |
| UK | 660 | 395667 |
| **Total** | **1980** | **1187910** |

This validates order-count idempotency and ledger key uniqueness for the tested replay.

## 4. Slowly Changing Dimension Type 2

Validated customer market history using batch-based validity intervals. After batch 1, history contained 990 current and 990 historical records. After batch 2, history contained 990 current and 1,980 historical records.

| Customer | Batch 0 market | Batch 1 market | Batch 2 market |
|---|---|---|---|
| 2 | UK | US | India |
| 3 | US | India | UK |
| 4 | India | UK | US |

Sampled intervals: [0,1), [1,2), [2,NULL). A NULL valid_to identifies the active record.

## 5. Job orchestration and lineage

| Configuration | Result |
|---|---|
| Job | AETHER_Incremental_Pipeline |
| Task | incremental_ingestion |
| Compute | Serverless |
| Trigger | Manual |
| Batch parameter | 2 |
| Status | Succeeded |
| Job duration | 1m 4s |
| Task duration | 1m 2s |
| Reported upstream tables | 5 |
| Reported downstream tables | 7 |

Restored widget-based parameterization after temporary hardcoding during interactive testing. The successful job processed batch 2 and persisted the third ledger entry.

## 6. Validation scope and next steps

The results above are recorded from interactive notebook and job execution outputs. Full cross-table replay equality, exhaustive SCD2 interval checks and the Silver distinct count after batch 2 remain to be validated. Recurring scheduling and automatic batch advancement are not yet implemented or verified. The pipeline assumes sequential execution without concurrent writers.

Execution images are omitted from this report to avoid publishing workspace and account identifiers.
