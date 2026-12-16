# AETHER engineering masterclass

## 1. Business problem and architecture
AETHER is a synthetic prototype for turning unreliable orders into trusted analytics. Bronze preserves incoming records (Phase 1 replaces a snapshot; incremental Bronze uses batch/sequence keys). Silver validates and deduplicates. Quarantine records rejected inputs. Gold aggregates business metrics. Databricks Genie and the dashboard consume cloud tables; the local assistant independently consumes SQLite. Do not describe them as one live connected application.

## 2. Reproduce the local core
Use Python 3.11 and Git. Work in a fresh clone to avoid reusing a database from a previous experiment.
```bash
git clone https://github.com/Kartikay1212/aether-ai-lakehouse.git
cd aether-ai-lakehouse
python aether_incremental.py --batch 0
python aether_incremental.py --batch 1
python aether_incremental.py --batch 2
python aether_incremental.py --batch 2
python -m unittest discover -s tests -v
python evaluation.py
python benchmark.py --size 10000 --batches 3
```
Expected: three committed batches, then replayed; 23 tests passed in CI #55. The seven evaluation cases check route and evidence accuracy. Benchmark timings depend on hardware and are not Spark throughput. Use a separate fresh database via --db for repeated experiments.

## 3. Python generators and configuration
Read generator.py and configs/orders.json. The standalone orders() generator uses seeded randomness and yield, so rows are produced lazily. The incremental generate() uses deterministic arithmetic: 1000 base rows, every 101st index invalid, every 97th duplicated, rotating markets. Index zero satisfies both rules. Count invalid rows before deduplicating valid rows. Each batch has 1011 raw, 990 accepted, 11 rejected, 10 valid duplicates. Exercise: change batch size in an isolated local fixture and predict counts before running. Never change the generator for an existing cloud batch.

## 4. SQL, transactions and idempotency
Read aether_incremental.py DDL and ingest(). Primary keys identify batches, orders and observations. JSON canonicalization plus SHA-256 identifies batch content. BEGIN IMMEDIATE serializes SQLite writers; the context manager commits or rolls back. A matching batch digest returns replayed, changed content raises ValueError. Parameterized SQL binds values rather than concatenating user input. UPSERT updates existing order keys. Exercise: ingest a batch with fail=True in a temporary database and assert all tables remain unchanged. Compare at-least-once delivery with idempotent processing; do not claim distributed exactly-once semantics.

## 5. PySpark and Delta Lake
Read databricks/01_lakehouse.py. spark.range creates distributed rows; select builds expressions; filter separates valid and invalid; dropDuplicates removes repeated order IDs; groupBy/agg computes metrics. Transformations are lazy; count, writes and display trigger execution. Delta MERGE matches keys and updates or inserts. Delta provides table-level transactions, not an atomic transaction across this notebook's tables. In a fresh writable synthetic catalog/schema, import the notebook, set catalog and rows=10000, run all cells. Historical observed counts: 10104 raw, 102 rejected, 9900 unique valid, 102 duplicates. Gold filters PAID status. Do not rerun against unrelated or shared data.

## 6. Incremental cloud ingestion
Read databricks/02_incremental.py. Batch/sequence keys preserve raw rows; order IDs identify Silver; customer/batch keys identify observations. The ledger is written last. Run batches 0,1,2 in order in a fresh synthetic schema; replay latest batch only. The existing workspace already contains those batches, so do not replay historical batches there. No concurrent writers. If a write fails, retry the same batch before advancing. A crash can expose partial state; production would require explicit orchestration state, recovery tests and publication gating. Unlike SQLite, cloud code does not check a payload digest or enforce the single-writer rule.

## 7. SCD Type 2
SQLite closes the current interval when market changes and inserts a new version. Delta derives history from observations using lag and lead over customer_id ordered by batch_id. valid_from is inclusive and valid_to exclusive; NULL means current. For three fixture batches, 990 current and 1980 historical versions are expected. Distinct historical customers are 990, not 1980. Exercise: explain why a customer can appear in both distinct-current and distinct-historical counts.

## 8. SQL analytics and reconciliation
```sql
SELECT batch_id, raw_rows, accepted, rejected, duplicates,
       raw_rows-accepted-rejected-duplicates AS difference
FROM workspace.aether_incremental.ledger ORDER BY batch_id;
SELECT market, orders, revenue_cents FROM workspace.aether_incremental.gold_market;
SELECT CASE WHEN valid_to IS NULL THEN 'Current' ELSE 'Historical' END AS version_type,
       count(*) AS versions
FROM workspace.aether_incremental.customer_history GROUP BY 1;
```
Verified ledger totals: 3033 raw = 2970 accepted + 33 rejected + 30 duplicates. Each market has 990 orders and 593955 cents. Acceptance rate = 2970/3033. Incremental revenue sums accepted orders, whereas Phase 1 filters paid orders. CI #55 confirms local/cloud fixture parity, not arbitrary input equivalence.

## 9. Orchestration
Databricks job AETHER_Incremental_Pipeline (657395421764970) ran batch 2 successfully. Job run 522551985501666. A job schedules a notebook and records execution; it does not make all writes atomic. Optional local Prefect flow uses @task(retries=2,retry_delay_seconds=5), closes the connection in finally and reads the config. To experiment in a fresh local environment install prefect, then run python orchestration/flow.py 2 after batches 0 and 1. Optional Prefect runtime is not certified by CI.

## 10. Dashboard and Genie
The saved dashboard JSON defines SQL datasets, widget queries, encodings and layout. Business overview has KPIs, market charts and cumulative ingestion; Pipeline observability has batch quality and SCD2 charts. API readback verified, visual rendering pending. Genie translates natural language into SQL and returns evidence. Read docs/final-live-validation.md for exact queries and live results. The Genie prompt requested read-only SQL; this is not proof of production authorization. Exercise: compare Genie results with independently written SELECT queries.

## 11. AI assistant and retrieval
Read ai/agent.py. route() uses keyword patterns to choose fixed revenue, quality, quarantine, history or docs tools, or refuse. query_tool() rejects unknown tool names, opens SQLite mode=ro and enables query_only. retrieve() tokenizes Markdown chunks and ranks by token overlap; this is lexical retrieval, not embeddings. answer() returns evidence JSON by default and abstains if retrieval returns no evidence. Optional Ollama receives evidence and a summarization prompt; its text is not independently checked. A malicious prompt may bypass keyword refusal, but cannot supply arbitrary SQL to the fixed tool path. Exercise: trace revenue by market from input to returned rows; compare with astronomy nebula. Optional Qdrant, LangGraph, MCP and MLflow are not certified runtime integrations.

## 12. UI, Docker and CI
```bash
pip install -r requirements-ai.txt
python -m streamlit run ai/app.py
docker build -t aether .
docker run --rm -p 127.0.0.1:8501:8501 aether
```
Streamlit displays answer and evidence separately. Docker uses Python 3.11 slim, non-root user and two seeded batches. CI runs unittest, compileall, evaluation, benchmark and uploads artifacts; a separate job builds and checks container health. Historical failure: curl exit 56 during startup. Fix: retry all errors with bounded timeouts and always collect container logs. Verified successful run #55: https://github.com/Kartikay1212/aether-ai-lakehouse/actions/runs/49796949219. Health checks do not prove every UI interaction works.

## 13. Learning checkpoints
Rebuild in this order: generator, SQL schema, transaction and replay, Spark transformations, Delta MERGE, SCD2, Gold queries, job, dashboard, AI routing, retrieval, evaluation, Docker, CI. For each module explain input/output, failure modes and alternatives, then implement independently without copying. Compare SQLite vs Delta, full refresh vs incremental, lexical vs semantic retrieval, deterministic checks vs LLM judging, and batch vs streaming. Keep a notebook of your own commands and observed outputs.

## 14. Evidence and scope
Dashboard export commit f37c87e7101522e83fed666585d65cf912dedb4b; live evidence commit 6fa6ac3b47042ee0eefd697d088cf26e03d7ba29; regression commit 06cf30b782324d0a946d25892b97456b8b8777d4. CI #55 passed 23 tests in 0.205 seconds (test suite only). This guide is a source-grounded reconstruction, not a complete historical terminal transcript. No paid services, employer data, Fabric deployment or production readiness claims. See INTERVIEW_GUIDE.md for practice.
