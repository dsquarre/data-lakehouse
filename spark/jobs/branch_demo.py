"""Nessie branching: change data on `dev` without touching `main`, then optionally merge.

    spark-submit branch_demo.py          # create dev, modify it, compare
    spark-submit branch_demo.py --merge  # also merge dev -> main
"""
import sys
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("branch-demo").getOrCreate()
q = lambda s: spark.sql(s)

def counts(label):
    print(f"\n== {label}")
    for ref in ("main", "dev"):
        n = q(f"SELECT count(*) FROM nessie.nyc.`trips@{ref}`").first()[0]
        print(f"   trips@{ref:<4} rows = {n:,}")

# Branch creation is a metadata-only commit in Nessie: no data files are copied.
q("DROP BRANCH IF EXISTS dev IN nessie")   # start fresh each run
q("CREATE BRANCH dev IN nessie FROM main")
counts("right after CREATE BRANCH (zero-copy: same snapshot)")

q("USE REFERENCE dev IN nessie")
# 1) row-level delete (Iceberg ACID, merge-on-read delete files)
q("DELETE FROM nessie.nyc.trips WHERE total_amount <= 0 OR trip_distance = 0")
# 2) a new derived table that exists only on dev for now
q("""CREATE OR REPLACE TABLE nessie.nyc.daily_revenue USING iceberg AS
     SELECT date(pickup_ts) AS day, count(*) AS trips,
            round(sum(total_amount), 2) AS revenue
     FROM nessie.nyc.trips GROUP BY 1""")
counts("after DELETE on dev (main untouched)")
q("SHOW TABLES IN nessie.nyc").show()

q("USE REFERENCE main IN nessie")
print("tables visible on main:")
q("SHOW TABLES IN nessie.nyc").show()

if "--merge" in sys.argv:
    q("MERGE BRANCH dev INTO main IN nessie").show(truncate=False)
    counts("after MERGE dev -> main")

q("LIST REFERENCES IN nessie").show(truncate=False)
spark.stop()
