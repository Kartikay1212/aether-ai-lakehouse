# Databricks notebook source
# MAGIC %md
# MAGIC AETHER: deterministic batch ingestion, quality quarantine and gold metrics.
# COMMAND ----------
from pyspark.sql import functions as F
from delta.tables import DeltaTable

dbutils.widgets.text('catalog','workspace')
dbutils.widgets.text('rows','10000')
catalog=dbutils.widgets.get('catalog')
n=int(dbutils.widgets.get('rows'))
assert catalog.replace('_','').isalnum() and 1 <= n <= 1000000
schema=f'{catalog}.aether'
spark.sql(f'CREATE SCHEMA IF NOT EXISTS {schema}')
# COMMAND ----------
raw=(spark.range(n).select(F.col('id').alias('order_id'),(F.col('id')%1000+1).alias('customer_id'),F.date_add(F.lit('2026-01-01').cast('date'),(F.col('id')%330).cast('int')).alias('order_date'),F.element_at(F.array(F.lit('India'),F.lit('UK'),F.lit('US')),(F.col('id')%3+1).cast('int')).alias('market'),F.when(F.col('id')%101==0,-100).otherwise(F.col('id')%99900+100).alias('amount_cents'),F.when(F.col('id')%7==0,'PENDING').otherwise('PAID').alias('status')))
raw=raw.unionByName(raw.filter(F.col('order_id')%97==0))
raw.write.format('delta').mode('overwrite').saveAsTable(f'{schema}.bronze_orders')
# COMMAND ----------
bronze=spark.table(f'{schema}.bronze_orders')
valid=F.col('order_id').isNotNull() & F.col('customer_id').isNotNull() & F.col('order_date').isNotNull() & (F.col('amount_cents')>0) & F.col('status').isin('PAID','PENDING')
accepted=bronze.filter(F.coalesce(valid,F.lit(False)))
rejected=bronze.filter(~F.coalesce(valid,F.lit(False)))
clean=accepted.dropDuplicates(['order_id'])
rejected.withColumn('reason',F.lit('invalid required field or amount/status')).write.format('delta').mode('overwrite').saveAsTable(f'{schema}.quarantine_orders')
target=f'{schema}.silver_orders'
if not spark.catalog.tableExists(target):
    clean.write.format('delta').saveAsTable(target)
else:
    DeltaTable.forName(spark,target).alias('t').merge(clean.alias('s'),'t.order_id = s.order_id').whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
# COMMAND ----------
silver=spark.table(target)
gold=(silver.filter(F.col('status')=='PAID').groupBy('order_date','market').agg(F.count('*').alias('paid_orders'),F.sum('amount_cents').alias('revenue_cents')))
gold.write.format('delta').mode('overwrite').saveAsTable(f'{schema}.gold_daily_revenue')
raw_count=bronze.count(); rejected_count=rejected.count(); unique_count=clean.count(); duplicates=accepted.count()-unique_count
assert raw_count==rejected_count+unique_count+duplicates
assert silver.count()==silver.select('order_id').distinct().count()
metrics=spark.createDataFrame([(raw_count,rejected_count,unique_count,duplicates)],'raw_rows long, rejected_rows long, unique_valid_rows long, duplicate_rows long')
metrics.write.format('delta').mode('overwrite').saveAsTable(f'{schema}.quality_latest')
display(metrics)
display(gold)
