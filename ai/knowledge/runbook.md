# Batch recovery
An identical batch ID and content digest is a safe replay. A changed digest under the same ID is rejected. A failed transaction rolls back all writes; retry the same batch after fixing the cause.

# Data quality
Invalid fields and conflicting duplicates are quarantined. Exact duplicates are counted separately. Raw rows reconcile to accepted plus rejected plus duplicates.

# Historical data
Customer SCD2 history uses batch IDs as validity boundaries. End boundaries are exclusive. Out-of-order batches require a historical rebuild.

# Revenue semantics
The local gold_market view sums all accepted current orders in synthetic common-currency cents. It does not filter paid orders. The separate Databricks phase 1 gold table filters paid orders.
