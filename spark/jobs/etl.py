"""Load raw NYC taxi files into Iceberg tables on the Nessie `main` branch."""
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("taxi-etl").getOrCreate()
spark.sql("CREATE NAMESPACE IF NOT EXISTS nessie.nyc")

# --- zones (small dimension table) ---
zones = (spark.read.option("header", True).option("inferSchema", True)
         .csv("/data/taxi_zone_lookup.csv")
         .toDF("location_id", "borough", "zone", "service_zone"))
zones.writeTo("nessie.nyc.zones").using("iceberg").createOrReplace()

# --- trips (fact table, partitioned by pickup day) ---
raw = spark.read.parquet("/data/yellow_tripdata_*.parquet")
trips = (raw.select(
            F.col("VendorID").cast("int").alias("vendor_id"),
            F.col("tpep_pickup_datetime").alias("pickup_ts"),
            F.col("tpep_dropoff_datetime").alias("dropoff_ts"),
            F.col("passenger_count").cast("int"),
            "trip_distance",
            F.col("PULocationID").cast("int").alias("pu_location_id"),
            F.col("DOLocationID").cast("int").alias("do_location_id"),
            F.col("payment_type").cast("int"),
            "fare_amount", "tip_amount", "total_amount")
         # basic cleaning: the raw month file has a few rows with bogus years
         .where(F.year("pickup_ts").between(2024, 2024))
         .where(F.col("dropoff_ts") >= F.col("pickup_ts")))

(trips.writeTo("nessie.nyc.trips").using("iceberg")
      .partitionedBy(F.days("pickup_ts"))
      .tableProperty("format-version", "2")
      .tableProperty("write.delete.mode", "merge-on-read")
      .createOrReplace())

spark.sql("SELECT count(*) AS trips FROM nessie.nyc.trips").show()
spark.sql("SELECT snapshot_id, committed_at, operation FROM nessie.nyc.trips.snapshots").show(truncate=False)
spark.stop()
