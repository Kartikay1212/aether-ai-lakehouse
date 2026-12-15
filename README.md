# AETHER — AI-ready enterprise lakehouse

![CI](https://github.com/Kartikay1212/aether-ai-lakehouse/actions/workflows/ci.yml/badge.svg)

A portfolio project exploring reliable data pipelines and governed AI access to enterprise data. All data is synthetic.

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
