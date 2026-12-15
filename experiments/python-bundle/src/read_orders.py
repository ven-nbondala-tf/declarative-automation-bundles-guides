# Databricks notebook source
dbutils.widgets.text("catalog", "")
dbutils.widgets.text("schema", "")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")

# COMMAND ----------

rows = spark.table(f"{catalog}.{schema}.orders").count()
assert rows == 3, f"expected 3 rows, found {rows}"
print(f"{catalog}.{schema}.orders has {rows} rows")
