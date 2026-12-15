# Fabric PySpark notebook: attach a dedicated default Lakehouse before execution.
# Independent deterministic demo; does not require Databricks credentials.
from pyspark.sql import functions as F
raw=spark.range(10000).select(F.col("id").alias("order_id"),F.element_at(F.array(F.lit("India"),F.lit("UK"),F.lit("US")),(F.col("id")%3+1).cast("int")).alias("market"),F.when(F.col("id")%101==0,-1).otherwise(F.col("id")+100).alias("amount_cents"))
raw.write.format("delta").mode("overwrite").saveAsTable("aether_bronze")
silver=raw.filter("amount_cents > 0")
silver.write.format("delta").mode("overwrite").saveAsTable("aether_silver")
raw.filter("amount_cents <= 0").write.format("delta").mode("overwrite").saveAsTable("aether_quarantine")
gold=silver.groupBy("market").agg(F.count("*").alias("orders"),F.sum("amount_cents").alias("revenue_cents"))
gold.write.format("delta").mode("overwrite").saveAsTable("aether_gold_market")
metrics=spark.createDataFrame([(raw.count(),silver.count(),raw.filter("amount_cents <= 0").count())],"raw_rows long, accepted long, rejected long")
metrics.write.format("delta").mode("overwrite").saveAsTable("aether_quality")
assert raw.count()==silver.count()+raw.filter("amount_cents <= 0").count()
display(gold)
