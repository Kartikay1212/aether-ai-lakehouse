# AETHER — AI-ready enterprise lakehouse

![CI](https://github.com/Kartikay1212/aether-ai-lakehouse/actions/workflows/ci.yml/badge.svg)

A portfolio project exploring reliable data pipelines and governed AI access to enterprise data. All data is synthetic.

## Quickstart

```bash
git clone https://github.com/Kartikay1212/aether-ai-lakehouse.git
cd aether-ai-lakehouse
python aether_incremental.py --batch 0
python aether_incremental.py --batch 1
python -m unittest discover -s tests -v
python evaluation.py
python benchmark.py
```

See [demo and cloud acceptance checklist](docs/DEMO.md). [Verified Phase 5 CI run](https://github.com/Kartikay1212/aether-ai-lakehouse/actions/runs/49635835059) passed the 13 core tests and published benchmark and evaluation artifacts. Phase 6 adds container health-check CI; see the latest Actions run for its status.

## Architecture

```mermaid
flowchart TD
 A[Synthetic orders] --> B[Bronze Delta snapshot]
 B --> C[PySpark validation]
 C --> D[Silver Delta MERGE]
 C --> E[Quarantine]
 D --> F[Gold daily revenue]
 C --> G[Quality metrics]
 F -. Planned .-> H[Governed AI agent]
 F -. Planned .-> I[Microsoft Fabric]
```

## Phase 1: lakehouse foundation

- Deterministic synthetic transactions with injected invalid and duplicate records.
- Delta Lake key-based upserts and reconciliation checks.
- Daily paid revenue by market, in synthetic common-currency cents.
- Local generator tests and CI syntax checks.

## Run

1. In Databricks Free Edition, check your writable catalog.
2. Import `databricks/01_lakehouse.py` as a source notebook.
3. Set the catalog widget and rows to 10000, then run all cells.
4. Inspect the aether schema and quality_latest. Repeat with identical parameters and verify Silver row counts remain unchanged.

Local smoke tests: `python -m unittest discover -s tests -v`.

## Limitations

Bronze is a replaceable snapshot, not immutable history. Silver merges by order ID; absent keys are not deleted. Gold is rebuilt from Silver. The standalone Python generator is a separate local fixture. CI does not execute Spark. Cloud execution and performance are not yet verified.

## Roadmap

- Metadata-driven incremental ingestion and batch ledger.
- Orchestration, data lineage and failure recovery.
- Governed SQL tools, document retrieval, agentic AI and evaluation.
- Microsoft Fabric integration, semantic model and measured benchmarks.

## Phase 2 — transactional incremental reference

Run locally with Python 3.11 (standard library only):

```bash
python aether_incremental.py --batch 0
python aether_incremental.py --batch 1
python aether_incremental.py --batch 1
python -m unittest discover -s tests -v
```

Configuration: configs/orders.json. SQLite stores raw payloads, quarantine, current orders, SCD2 customer market history, batch digests and a gold market view. Batch IDs are monotonically increasing; identical replays are no-ops and changed payloads under the same ID are rejected. A single transaction rolls back all writes on failure. SCD2 validity is expressed in batch IDs with exclusive end bounds. Late batches require a rebuild; no event-time backfill is implemented.

Optional orchestration: install Prefect with `pip install prefect`, then run `python orchestration/flow.py 2`. Retries are bounded; permanent errors still fail. Use the same database path for successive batches.

This local reference is separate from the Phase 1 Databricks notebook. Porting the batch ledger and SCD2 logic to Delta, cloud execution, lineage and AI integration remain pending. The local gold view sums all accepted orders, not just paid orders.

## Phase 3 — governed AI assistant

```bash
python aether_incremental.py --batch 0
pip install -r requirements-ai.txt
python -m streamlit run ai/app.py
```

Ask "revenue by market", "data quality", "quarantine reasons" or "how to retry a batch". The assistant routes to fixed read-only SQL templates or retrieves runbook sections. Evidence is always displayed. Optional Ollama summaries require a running local Ollama server and `ollama pull qwen2.5:3b`. Model summaries are not independently verified.

The default retrieval is lexical. Optional semantic retrieval uses Sentence Transformers and in-memory Qdrant; pass SemanticRetriever() as the retriever to answer or build_graph. The optional LangGraph wrapper executes one bounded node, not an autonomous multi-step agent. Model downloads require connectivity. Core tests use no external services.

Security boundary: no arbitrary SQL, fixed query allowlist, read-only SQLite connection, bounded result sizes. This is not a production authorization system. The keyword router is limited, retrieval relevance is imperfect, and prompt injection resistance is not guaranteed. MCP, MLflow evaluation, Databricks/Fabric AI connectivity and optional dependency integration testing remain pending.

## Phase 4 — cloud notebooks

- Databricks: import databricks/02_incremental.py and run batches 0, 1, then 1 again in a writable catalog. Inspect aether_incremental.ledger, silver_orders, customer_history and gold_market.
- Fabric: follow [deployment instructions](fabric/README.md) and use the supplied DAX measures.
- Databricks uses deterministic per-table MERGE operations and a final ledger write. This is not a multi-table atomic transaction. Retry the same batch after failure before advancing; run with one writer only. The notebook does not enforce that operational rule, detect changed generator content, or support late backfills. Gold and history are rebuilt.
- Fabric and Databricks are independent synthetic demos; automated cross-cloud synchronization and cloud AI connectivity remain pending. Neither notebook has been executed in a cloud workspace.

## Phase 5 — reproducible portfolio demo

Run from repository root with Python 3.11:

```bash
python -m unittest discover -s tests -v
python evaluation.py
python benchmark.py --size 10000 --batches 3
```

CI publishes JSON evaluation and benchmark artifacts. The seven hand-authored evaluation cases measure routing and evidence correctness, not generalization, generated answer factuality or LLM accuracy. Benchmark measures local SQLite ingestion, including generation and transaction time; it is not a Spark performance benchmark.

Optional operations: install requirements-ops.txt, run `python evaluation.py --mlflow` for local experiment tracking or `python -m ai.mcp_server` for a local stdio MCP server. The server exposes fixed analytics and runbook search only. These optional integrations require separate runtime validation.

Docker demo: `docker build -t aether .` then `docker run --rm -p 127.0.0.1:8501:8501 aether`. Open localhost:8501. The image seeds two synthetic batches and runs as a non-root user. Docker build is not yet verified; local Ollama is not available inside this container by default.

### Portfolio summary
AETHER is a synthetic-data engineering prototype with PySpark/Delta cloud notebooks, transactional local incremental ingestion, SCD2, quality reconciliation, read-only analytics and document retrieval. GitHub Actions exercises the local core. It is not a deployed production system. Cloud execution, cross-cloud sync, full AI integration, dependency integration testing and authentication remain outstanding.
