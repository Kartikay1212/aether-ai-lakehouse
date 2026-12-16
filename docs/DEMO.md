# AETHER demo (5 minutes)

1. Open the repository and successful Actions run. Download aether-evidence for measured local benchmark and seven-case evaluation.
2. Run the Docker demo from README, or seed batches 0 and 1 locally and launch Streamlit.
3. Ask revenue by market, data quality, how to retry batch, and drop table orders. Show evidence and refusal. Do not describe the fixed router as autonomous AI.
4. Explain idempotency, SCD2 exclusive validity boundaries, and the distinction between SQLite atomic transactions and per-table Delta MERGE.
5. Show the cloud notebooks and clearly identify unverified integrations.

## Cloud acceptance checklist
- [ ] Databricks Free Edition: import 02_incremental.py, select writable catalog, run batches 0, 1, 1 sequentially. Verify ledger has two rows, unique order IDs, and one current history row per observed customer.
- [ ] Verify the existing Databricks dashboard datasets against ledger and Gold results; inspect rendered charts and record evidence.
- [ ] Run bounded read-only Genie regression questions and compare SQL results and narrative with expected values.
- Fabric is optional unverified reference material only; do not deploy it.
- [ ] Record runtime, environment and observed counts; do not claim cloud performance from SQLite results.
- Optional Ollama, Qdrant, LangGraph, MCP and MLflow runtime validation is not a release gate. Record unverified status.

## Interview talking points
Why Delta MERGE? Key-based upsert without appending duplicate keys on replay.
Why a ledger? Audit processing and identify completed batches.
Why SCD2? Preserve historical customer attributes rather than overwrite them.
Why fixed SQL? Restrict the assistant to approved read-only queries; this trades flexibility for safety.
What would you improve? Enforce cloud batch ordering and recovery, add authentication, event-time backfills, distributed benchmarks and independent AI evaluation.

## Deployment boundary
The local container is a demo, not a public multi-user service. Do not expose it to the internet without authentication and security review. Use only existing free Databricks resources; stop if additional spending is required. No paid resources are required for the local core.
