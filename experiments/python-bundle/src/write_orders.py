import sys

from pyspark.sql import SparkSession

catalog, schema = sys.argv[1], sys.argv[2]
spark = SparkSession.builder.getOrCreate()
spark.sql(
    f"CREATE OR REPLACE TABLE {catalog}.{schema}.orders AS "
    "SELECT * FROM VALUES (1, 'north', 120.0), (2, 'south', 80.5), (3, 'north', 42.0) AS t(order_id, region, amount)"
)
print(f"wrote {catalog}.{schema}.orders")
