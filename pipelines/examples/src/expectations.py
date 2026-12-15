from pyspark import pipelines as dp


@dp.table(name="python_regions")
@dp.expect_or_drop("valid_region", "region IN ('north', 'south')")
def python_regions():
    return spark.sql("SELECT * FROM VALUES ('north', 1), ('west', 2), ('south', 3) AS t(region, n)")
