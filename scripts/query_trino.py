"""Query the lakehouse through Trino (compute) reading Iceberg files from MinIO (storage).
Catalog `lakehouse` = Nessie branch main, `lakehouse_dev` = branch dev.
Run:  conda run -n lakehouse python scripts/query_trino.py
"""
import trino

conn = trino.dbapi.connect(host="localhost", port=8080, user="demo")
cur = conn.cursor()

def show(title, sql):
    print(f"\n== {title}\n{sql.strip()}")
    try:
        cur.execute(sql)
        cols = [d[0] for d in cur.description]
        print("   " + " | ".join(cols))
        for row in cur.fetchall():
            print("   " + " | ".join(str(v) for v in row))
    except trino.exceptions.TrinoUserError as e:
        print("   (skipped)", e.message)

show("row counts per branch", """
SELECT 'main' AS branch, count(*) AS trips FROM lakehouse.nyc.trips
UNION ALL
SELECT 'dev', count(*) FROM lakehouse_dev.nyc.trips""")

show("top pickup boroughs (join fact + dimension)", """
SELECT z.borough, count(*) AS trips, round(avg(t.total_amount), 2) AS avg_total
FROM lakehouse.nyc.trips t JOIN lakehouse.nyc.zones z ON t.pu_location_id = z.location_id
GROUP BY 1 ORDER BY 2 DESC LIMIT 5""")

show("partition pruning: one day only", """
SELECT count(*) AS trips, round(sum(total_amount), 2) AS revenue
FROM lakehouse.nyc.trips
WHERE pickup_ts >= TIMESTAMP '2024-01-15 00:00' AND pickup_ts < TIMESTAMP '2024-01-16 00:00'""")

show("Iceberg snapshots of trips (main)", """
SELECT committed_at, snapshot_id, operation FROM lakehouse.nyc."trips$snapshots" ORDER BY committed_at""")

show("daily_revenue (only on dev until merged)", """
SELECT * FROM lakehouse_dev.nyc.daily_revenue ORDER BY day LIMIT 5""")
