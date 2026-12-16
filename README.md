# AETHER — AI-ready enterprise lakehouse

![CI](https://github.com/Kartikay1212/aether-ai-lakehouse/actions/workflows/ci.yml/badge.svg)

AETHER is an AI-ready enterprise lakehouse prototype that turns unreliable raw business data into trusted analytics and evidence-backed AI answers. All data is synthetic.

## Purpose and business problem

Enterprises collect transactional data and operational documentation across multiple systems. Duplicate records, invalid values, inconsistent reporting, lost customer history and manual SQL analysis make it difficult to trust business metrics. Natural-language AI introduces another challenge: answers can be unsupported or inaccurate.

AETHER demonstrates how a unified data engineering and AI platform can address these problems, from ingestion to governed consumption.

## How AETHER solves the problem

| Business problem | AETHER approach | Intended benefit |
|---|---|---|
| Raw, inconsistent data | Bronze/Silver/Gold architecture with PySpark and Delta Lake | Reliable, business-ready datasets |
| Invalid or duplicate transactions | Validation, quarantine, deduplication and reconciliation | Traceable data quality |
| Repeated ingestion and failures | Batch ledger, idempotent replay and bounded retries | Recoverable pipelines without duplicate processing |
| Lost customer history | SCD Type 2 | Historical customer analysis |
| Manual reporting | Gold aggregations and Databricks AI/BI dashboard | Accessible business metrics |
| SQL barriers for business users | Databricks Genie and bounded local AI tools | Natural-language analytics |
| Unsupported AI answers | Retrieved evidence, abstention and deterministic evaluation | More transparent answers |
| Unsafe AI database access | Local SQL allowlist and read-only connections | Reduced risk of unauthorized writes |
| Regression risk | GitHub Actions, automated tests and Docker health checks | Repeatable validation |

### Example business use case

A finance analyst wants revenue by market and the latest ingestion quality metrics. AETHER ingests synthetic transactions, validates and deduplicates records, maintains customer history, calculates Gold metrics and exposes those metrics through dashboards and AI tools. Retrieved evidence lets the analyst inspect the underlying results. The combined workflow is the target use case; individual components have been verified, while comprehensive live LLM evaluation remains pending.

### Current verified status

The Databricks incremental workflow processed three synthetic batches: 3,033 raw records, 2,970 accepted, 33 rejected and 30 duplicates (97.92% acceptance). Each market contains 990 orders and 593,955 synthetic currency cents. The dashboard definition has two pages for business metrics and pipeline observability; both pages were visually confirmed after correcting categorical axes. Fresh Genie SQL results are recorded in [live validation](docs/final-live-validation.md). [CI run #55](https://github.com/Kartikay1212/aether-ai-lakehouse/actions/runs/49796949219) passed all 23 tests, deterministic AI evaluation and Docker health checks.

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
 F --> H[Databricks Genie analytics]
 F --> I[Databricks AI/BI dashboard]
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

Bronze is a replaceable snapshot, not immutable history. Silver merges by order ID; absent keys are not deleted. Gold is rebuilt from Silver. The standalone Python generator is a separate local fixture. CI does not execute Spark. Databricks execution has since been verified; Spark performance is not benchmarked.

## Release scope and acceptance

The release target is Databricks only. Incremental ingestion, batch ledger, SCD2 and bounded local AI are implemented; dashboard refinement and Genie regression are implemented and verified at the API/query level; visual confirmation is complete; release handover remains pending. Microsoft Fabric is retained solely as an optional, unverified reference, not a release requirement. No cross-cloud deployment is planned.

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

This local reference is separate from the Phase 1 Databricks notebook. The batch ledger and SCD2 logic have since been ported to Delta and executed in Databricks. The local gold view sums all accepted orders, not just paid orders.

## Phase 3 — governed AI assistant

```bash
python aether_incremental.py --batch 0
pip install -r requirements-ai.txt
python -m streamlit run ai/app.py
```

Ask "revenue by market", "data quality", "quarantine reasons" or "how to retry a batch". The assistant routes to fixed read-only SQL templates or retrieves runbook sections. Evidence is always displayed. Optional Ollama summaries require a running local Ollama server and `ollama pull qwen2.5:3b`. Model summaries are not independently verified.

The default retrieval is lexical. Optional semantic retrieval uses Sentence Transformers and in-memory Qdrant; pass SemanticRetriever() as the retriever to answer or build_graph. The optional LangGraph wrapper executes one bounded node, not an autonomous multi-step agent. Model downloads require connectivity. Core tests use no external services.

Security boundary: no arbitrary SQL, fixed query allowlist, read-only SQLite connection, bounded result sizes. This is not a production authorization system. The keyword router is limited, retrieval relevance is imperfect, and prompt injection resistance is not guaranteed. Optional local MCP and MLflow entry points exist; Databricks Genie connectivity has been validated separately. Fabric AI connectivity and optional dependency runtime validation remain pending.

## Phase 4 — cloud notebooks

- Databricks: import databricks/02_incremental.py and run batches 0, 1, then 1 again in a writable catalog. Inspect aether_incremental.ledger, silver_orders, customer_history and gold_market.
- Optional, unverified reference only: [Fabric notes](fabric/README.md). Do not deploy as part of AETHER acceptance.
- Databricks uses deterministic per-table MERGE operations and a final ledger write. This is not a multi-table atomic transaction. Retry the same batch after failure before advancing; run with one writer only. The notebook does not enforce that operational rule, detect changed generator content, or support late backfills. Gold and history are rebuilt.
- Fabric and Databricks are independent synthetic demos; automated cross-cloud synchronization and cloud AI connectivity remain pending. The Databricks notebook has been executed successfully; Fabric execution remains unverified.

## Phase 5 — reproducible portfolio demo

Run from repository root with Python 3.11:

```bash
python -m unittest discover -s tests -v
python evaluation.py
python benchmark.py --size 10000 --batches 3
```

CI publishes JSON evaluation and benchmark artifacts. The seven hand-authored evaluation cases measure routing and evidence correctness, not generalization, generated answer factuality or LLM accuracy. Benchmark measures local SQLite ingestion, including generation and transaction time; it is not a Spark performance benchmark.

Optional operations: install requirements-ops.txt, run `python evaluation.py --mlflow` for local experiment tracking or `python -m ai.mcp_server` for a local stdio MCP server. The server exposes fixed analytics and runbook search only. These optional integrations require separate runtime validation.

Docker demo: `docker build -t aether .` then `docker run --rm -p 127.0.0.1:8501:8501 aether`. Open localhost:8501. The image seeds two synthetic batches and runs as a non-root user. Docker build and health check have passed CI; local Ollama is not available inside this container by default.

### Portfolio summary
AETHER is a synthetic-data engineering prototype with PySpark/Delta cloud notebooks, transactional local incremental ingestion, SCD2, quality reconciliation, read-only analytics and document retrieval. GitHub Actions exercises the local core. It is not a deployed production system. Cross-cloud sync and production authentication are outside this prototype's release scope. Optional dependency integrations remain unverified. Bounded AI regression and recorded Databricks fixture parity passed CI #55.


## Phase 6 — container and continuous integration

The Docker image runs as a non-root user and seeds two local batches. CI builds the image and checks Streamlit startup. Bounded retries and diagnostic logs address the observed startup connection-reset failure.

## Phase 7 — Databricks workflow and dashboard

[Open AETHER — Lakehouse Intelligence dashboard](https://dbc-c092c957-01b7.cloud.databricks.com/sql/dashboardsv3/01f1f8d901c5123d81502045978fee1f?o=7474647088771388) (Databricks workspace access required; draft dashboard).

The incremental notebook ran successfully as a Databricks job. The dashboard separates business overview from pipeline observability and includes cumulative accepted records, market metrics and quality charts. Its [exported definition](databricks/aether_dashboard.lvdash.json) is version controlled. Both dashboard pages were visually checked in the workspace after correcting categorical axis encodings. The dashboard remains a draft.

## Phase 8 — Genie analytics

Live read-only SQL requests through Genie returned batch reconciliation, cumulative accepted counts, market totals and distinct current/historical customer counts. See [initial validation](docs/genie-validation.md), [integration notes](docs/genie-integration.md) and [fresh live validation](docs/final-live-validation.md). Distinct historical customers are not the same as historical versions.

## Phase 9 — regression and handover

The [release regression tests](tests/test_release_regression.py) verify local parity with recorded cloud fixture results, database state preservation under selected adversarial prompts and abstention on an unrelated topic. CI #55 passed all 23 tests. These checks do not establish general LLM factuality or comprehensive prompt-injection resistance.

For implementation walkthroughs and reproducible commands, see the [technical learning guide](docs/LEARNING_GUIDE.md). The release remains a synthetic prototype; optional integrations and production authorization are outside verified scope.
