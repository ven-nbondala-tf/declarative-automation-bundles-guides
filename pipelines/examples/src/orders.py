from pyspark import pipelines as dp


@dp.table(name="python_orders")
def python_orders():
    return spark.sql("SELECT id, id % 2 AS is_odd FROM range(10)")
