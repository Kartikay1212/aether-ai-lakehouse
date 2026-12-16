# AETHER interview preparation

## 60-second project pitch
I built AETHER, a synthetic enterprise lakehouse prototype using Databricks, PySpark, Delta Lake, Python and SQL. It validates and deduplicates transactions, preserves customer history using SCD2, and exposes trusted metrics through Gold tables, dashboards and Genie. Three incremental batches reconciled 3033 raw records into 2970 accepted, 33 rejected and 30 duplicates. A separate local SQLite reference demonstrates transactional replay and a bounded read-only AI assistant. GitHub Actions verified 23 tests and Docker startup. It is a portfolio prototype, not a production deployment.

## Technical questions and answers
1. Why medallion architecture? Separate raw ingestion, validated records and consumption-ready aggregates so each stage has a clear contract.
2. Why Delta? Transaction log, table-level ACID and MERGE support. Not multi-table atomicity.
3. What is idempotency? Reprocessing the same input has the same logical effect. SQLite verifies a digest; cloud uses deterministic keys and latest-batch replay.
4. How do you handle duplicates? Validate first, then deduplicate valid order IDs. SQLite also quarantines conflicting duplicates; cloud fixture assumes identical duplicates.
5. Why quarantine? Preserve rejected data and reasons for investigation instead of silently dropping it.
6. How do you reconcile? raw = accepted + rejected + duplicates; assert before writing ledger.
7. What is SCD2? Preserve versions with inclusive start and exclusive end; NULL end denotes current.
8. Why use window functions? lag identifies changes; lead derives next version boundary.
9. Why rebuild Gold? Simpler correctness for small fixtures; incremental aggregates would reduce full scans at scale.
10. What if a cloud batch fails midway? Partial table state can exist. Retry same batch before advancing, one writer; production needs recovery and publication controls.
11. Why SQLite? Portable transactional reference for fast tests; not a distributed compute substitute.
12. What does Genie do? Natural-language SQL analytics on cloud data; verify returned SQL and rows.
13. What is RAG here? Retrieve relevant runbook text and expose evidence; optional model summarizes. Default retrieval is lexical.
14. How is AI access constrained? Fixed SQL templates, read-only SQLite URI and query_only. Keyword routing is not a complete security boundary.
15. How do you measure AI quality? Seven deterministic route/evidence cases plus guardrail tests. Not a general LLM factuality benchmark.
16. What is hallucination? Unsupported generated content; evidence display helps inspection but does not prevent inaccurate model summaries.
17. How did you test? Unit tests, recorded cloud fixture parity, adversarial prompt state checks, CI, Docker health check, live Genie SQL results.
18. What CI problem occurred? Startup connection reset; bounded curl retries and diagnostics fixed observed race.
19. What would you improve? Multi-table recovery, schema contracts, workload-scale benchmarks, authentication and generated-answer evaluation.
20. What did you personally verify? Distinguish executed workspace notebooks, CI and live SQL from AI-assisted code creation and optional unverified integrations. Explain only work you understand.

## SQL practice
Use only the synthetic workspace.aether_incremental schema or a fresh local fixture.
- Reconcile ledger per batch and compute acceptance percentage.
- Compute running accepted totals with SUM OVER ORDER BY batch_id.
- Find duplicate Silver order IDs using GROUP BY order_id HAVING count(*) > 1.
- Count current versions per customer and identify counts other than one.
- Compare count(*) versus count(distinct customer_id) for historical versions.
- Aggregate Gold market revenue and compute percentage contribution.
- Explain why a JOIN between orders and all customer history versions can multiply revenue; propose an as-of join using batch_id >= valid_from and (valid_to IS NULL OR batch_id < valid_to).

## PySpark practice
Implement validation with filter, deduplication with dropDuplicates, market aggregation with groupBy, and SCD2 with Window.partitionBy/orderBy and lag/lead. Explain lazy evaluation, shuffle cost, skew, partitioning, broadcast joins and why count triggers execution. Do not claim performance optimizations were benchmarked in AETHER.

## System design practice
Design ingestion for a million daily orders with retries, schema evolution, late data and monitoring. Start with requirements and keys; choose storage and compute; explain checkpointing, deduplication, replay, transaction boundaries, alerting and cost. Extend the prototype on paper only. Discuss how to prevent an AI assistant from seeing unauthorized data using identity-aware authorization, scoped views and audited tools.

## Mock interview rubric
Score each answer 0–2: correctness, concrete project evidence, limitations, clarity. Rebuild a small module without assistance before claiming mastery. Practice explaining the difference between a verified test, an assumption and a future improvement.
