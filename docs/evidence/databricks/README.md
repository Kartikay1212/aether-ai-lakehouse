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

These are transcribed observations from screenshots, not independent automated cloud tests. Incremental notebook execution remains pending. Original screenshots are not published here to protect account identifiers; sanitized images can be uploaded separately.
