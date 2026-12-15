# Databricks notebook source
# Run sequentially in a dedicated synthetic schema; no concurrent writers.
from pyspark.sql import functions as F
from delta.tables import DeltaTable
import re
dbutils.widgets.text("catalog","workspace")
dbutils.widgets.text("batch","0")
catalog=dbutils.widgets.get("catalog")
batch=int(dbutils.widgets.get("batch"))
assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",catalog) and 0<=batch<1000000
schema=f"{catalog}.aether_incremental"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {schema}")
def table(name): return f"{schema}.{name}"
def upsert(name,frame,condition):
    target=table(name)
    if not spark.catalog.tableExists(target):
        frame.write.format("delta").mode("error").saveAsTable(target)
    else:
        DeltaTable.forName(spark,target).alias("t").merge(frame.alias("s"),condition).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
spark.sql(f"CREATE TABLE IF NOT EXISTS {table('ledger')} (batch_id LONG, raw_rows LONG, accepted LONG, rejected LONG, duplicates LONG) USING DELTA")
latest=spark.table(table("ledger")).agg(F.max("batch_id")).first()[0]
if latest is not None and batch<latest:
    raise ValueError("Historical batch replay not supported")
# Fixed deterministic batch size and generator version.
raw=spark.range(1000).select(F.lit(batch).cast("long").alias("batch_id"),F.col("id").alias("seq"),(F.col("id")+batch*1000).alias("order_id"),(F.col("id")+1).alias("customer_id"),F.when(F.col("id")%101==0,-1).otherwise(F.col("id")+100).alias("amount_cents"),F.element_at(F.array(F.lit("India"),F.lit("UK"),F.lit("US")),((F.col("id")+batch)%3+1).cast("int")).alias("market"))
raw=raw.unionByName(raw.filter(F.col("seq")%97==0).withColumn("seq",F.col("seq")+1000))
upsert("bronze",raw,"t.batch_id=s.batch_id AND t.seq=s.seq")
accepted=raw.filter("amount_cents > 0")
clean=accepted.dropDuplicates(["order_id"]).drop("seq")
rejected=raw.filter("amount_cents <= 0").withColumn("reason",F.lit("nonpositive amount"))
upsert("quarantine",rejected,"t.batch_id=s.batch_id AND t.seq=s.seq")
upsert("silver_orders",clean,"t.order_id=s.order_id")
# Derive SCD2 history from observed customer changes, rather than mutating intervals in place.
from pyspark.sql.window import Window
observations=clean.select("customer_id","market","batch_id").distinct()
upsert("customer_observations",observations,"t.customer_id=s.customer_id AND t.batch_id=s.batch_id")
w=Window.partitionBy("customer_id").orderBy("batch_id")
changes=spark.table(table("customer_observations")).withColumn("previous",F.lag("market").over(w)).filter("previous IS NULL OR previous <> market").drop("previous")
history=changes.withColumn("valid_to",F.lead("batch_id").over(w)).withColumnRenamed("batch_id","valid_from")
history.write.format("delta").mode("overwrite").saveAsTable(table("customer_history"))
gold=spark.table(table("silver_orders")).groupBy("market").agg(F.count("*").alias("orders"),F.sum("amount_cents").alias("revenue_cents"))
gold.write.format("delta").mode("overwrite").saveAsTable(table("gold_market"))
a=clean.count(); b=rejected.count(); c=accepted.count()-a; total=raw.count()
assert total==a+b+c
upsert("ledger",spark.createDataFrame([(batch,total,a,b,c)],"batch_id long, raw_rows long, accepted long, rejected long, duplicates long"),"t.batch_id=s.batch_id")
display(gold)
