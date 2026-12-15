from pyspark import pipelines as dp


@dp.table(name="configured_value")
def configured_value():
    value = spark.conf.get("example.greeting")
    return spark.sql(f"SELECT '{value}' AS greeting")
