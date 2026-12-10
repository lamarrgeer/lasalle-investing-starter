"""Cuenta filas y claves (ticker, date) únicas del Parquet de clean."""
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").appName("check-duplicados").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
prices = spark.read.parquet("/workspace/lake/clean/prices")
total = prices.count()
unique = prices.select("ticker", "date").distinct().count()
print(f"RESULTADO Filas: {total} · Claves únicas: {unique} · Duplicados: {total - unique}")
spark.stop()
