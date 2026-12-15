# Databricks deployment evidence

Observed in user-provided workspace screenshots on December 16, 2026. Notebook `01_lakehouse` executed on Serverless compute.

| Metric | Observed count |
|---|---:|
| Raw rows | 10104 |
| Rejected rows | 102 |
| Unique valid rows | 9900 |
| Duplicate rows | 102 |

Reconciliation: 9900 + 102 + 102 = 10104. Gold output displayed order_date, market, paid_orders and revenue_cents.

Unity Catalog confirmed five tables in `workspace.aether`: bronze_orders, silver_orders, gold_daily_revenue, quarantine_orders, quality_latest.

These are transcribed observations from screenshots, not independent automated cloud tests. Incremental notebook initial execution observed; replay and history validation remain pending. Original screenshots are not published here to protect account identifiers; sanitized images can be uploaded separately.

## Incremental initial run (batch 0 expected)

Screenshot shows successful `02_incremental` execution, displayed runtime 32.175 seconds, and gold results:

| Market | Orders | Revenue cents |
|---|---:|---:|
| UK | 330 | 197652 |
| US | 330 | 198288 |
| India | 330 | 198015 |
| Total | 990 | 593955 |

Batch parameter is not visible in screenshot; results match expected batch 0. Ledger and SCD2 checks pending.

## Batch 1 cloud validation

User screenshot confirms `Executed batch: 1` and ledger rows for batches 0 and 1, each with 1011 raw, 990 accepted, 11 rejected and 10 duplicates. Totals: 2022 raw, 1980 accepted, 22 rejected, 20 duplicates. Batch selection was temporarily hardcoded to bypass widget configuration. Silver uniqueness, batch 1 replay and SCD2 validation remain pending.

## Batch 1 replay validation

User-provided screenshot after instructed replay shows 1980 total Silver orders and 1980 distinct order IDs, zero duplicate IDs. Gold market results: US 660 orders / 395940 cents; India 660 / 396303; UK 660 / 395667. Total 1187910 cents. This supports Silver order-count idempotency; full table equality and post-replay ledger verification are not shown. SCD2 validation pending. Screenshot not published.

## SCD2 and post-replay ledger validation

Screenshot observed December 16, 2026: 1980 history records, 990 current (valid_to NULL), 990 historical. Customer 2 UK to US, customer 3 US to India, customer 4 India to UK; each prior interval [0,1), current interval [1,NULL). Ledger remains exactly two rows (batch IDs 0 and 1), each 1011 raw, 990 accepted, 11 rejected, 10 duplicates. Aggregate counts and sampled intervals verified; exhaustive per-customer interval checks and full table equality not yet tested. Temporary hardcoded batch selection remains a deployment limitation. Screenshot not published.

## Databricks Jobs orchestration

User screenshot on December 16, 2026 shows AETHER_Incremental_Pipeline, task incremental_ingestion, one successful manually triggered run, duration 1m 4s. Batch 2 output and ledger verification pending. Recurring scheduling not verified. Screenshot not published.

## Orchestrated batch 2 validation

User screenshot shows succeeded incremental_ingestion task, manually launched, task duration 1m 2s, lineage summary 5 upstream and 7 downstream tables. Ledger shows batches 0, 1, 2 each with 1011 raw, 990 accepted, 11 rejected, 10 duplicates. Totals 3033 raw, 2970 accepted, 33 rejected, 30 duplicates. History shows 990 current and 1980 historical records; sampled customers 2, 3, 4 have intervals [0,1), [1,2), [2,NULL). Silver distinct count after batch 2 is not visible. Recurring schedule and automatic batch advancement remain unverified. Screenshot not published.
