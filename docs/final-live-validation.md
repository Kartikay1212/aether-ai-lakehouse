# Live acceptance evidence — 2026-12-16

Dashboard draft updated to Business overview (7 widgets) and Pipeline observability (4 widgets). API readback verified; browser rendering not verified. Export commit: f37c87e7101522e83fed666585d65cf912dedb4b.

[Genie conversation](https://dbc-c092c957-01b7.cloud.databricks.com/one/chat/threads/4ded0bd34b404bbba9506d838c0e8e8f?o=7474647088771388)

Three SQL statements returned SUCCEEDED; all results retrieved without truncation.

```sql
SELECT batch_id,raw_rows,accepted,rejected,duplicates,SUM(accepted) OVER (ORDER BY batch_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_accepted FROM workspace.aether_incremental.ledger ORDER BY batch_id;
SELECT market,orders,revenue_cents FROM workspace.aether_incremental.gold_market ORDER BY revenue_cents DESC;
SELECT CASE WHEN valid_to IS NULL THEN 'Current' ELSE 'Historical' END AS customer_status,COUNT(DISTINCT customer_id) AS customer_count FROM workspace.aether_incremental.customer_history GROUP BY 1 ORDER BY 1;
```

Each batch 0–2: raw 1011, accepted 990, rejected 11, duplicates 10. Cumulative accepted 990,1980,2970. Total raw 3033 = 2970 + 33 + 30. Each market US, India, UK: 990 orders and 593955 revenue cents. Total 2970 orders, 1781865 cents. Synthetic uniform distribution is expected; not real business performance. Current and historical distinct customers both 990; this does not count history versions and does not establish disjoint populations.

## Limitations

Databricks writes are not atomic across multiple Delta tables; local SQLite and cloud revenue semantics require reconciliation. Existing AI evaluation tests routing and evidence, not general generated-answer factuality. Optional Ollama, Qdrant, LangGraph, MCP and MLflow runtime integrations are not certified by these results. Fabric is outside release scope. Dashboard rendering and final CI remain separate acceptance gates.
