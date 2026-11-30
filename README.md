# Mini data lakehouse (demo)

Storage and compute are separate. MinIO holds the Iceberg data files. Nessie is the catalog and versions it like git.
Spark runs the ETL and Trino runs SQL.

```
 raw parquet/csv ──► Spark (master + worker) ──► Iceberg tables ──► MinIO  s3://warehouse
                                │                     ▲
                                └──── Nessie catalog ─┤  (branches: main, dev)
                                                      │
                                   Trino  ────────────┘  catalogs: lakehouse (main), lakehouse_dev (dev)
```

| Service | Image | UI / port |
|---|---|---|
| MinIO | `pgsty/minio` (community fork, because official MinIO images were withdrawn in 2025) | console http://localhost:9001 (admin / password), S3 :9000 |
| Nessie | `ghcr.io/projectnessie/nessie:0.110.1` (RocksDB, persisted) | http://localhost:19120 |
| Spark 3.5.10 | local build: Java 17 + Iceberg 1.10.1 + Nessie extensions 0.104.5 | master UI http://localhost:8081 |
| Trino 484 | `trinodb/trino:484` | http://localhost:8080 (any user name) |

## Run

```bash
make data     # download NYC taxi Jan-2024 (~50 MB) into ./data
make up       # build + start all containers
make etl      # PySpark: raw files -> Iceberg tables nyc.trips (partitioned by day) + nyc.zones on main
make branch   # create Nessie branch dev, DELETE bad rows + add nyc.daily_revenue on dev only; main untouched
make query    # Trino queries comparing main vs dev, joins, partition pruning, snapshots (uses conda env `lakehouse`)
make merge    # same as branch, then MERGE dev INTO main
make trino-cli
make down     # stop (data kept);  make nuke = stop and delete all volumes
```

The `lakehouse_dev` Trino catalog points at branch `dev`. Queries against it fail until `make branch` has created it.

## Things that bit during setup (kept here so nobody repeats them)
- MinIO's official Docker Hub, quay.io and dl.min.io downloads are gone (project archived). We use the `pgsty/minio` fork.
- Nessie Spark SQL extensions (`CREATE BRANCH` and the rest) need Java 17. The default `apache/spark` image is Java 11.
- The extension version must match the Nessie client bundled inside `iceberg-spark-runtime` (0.104.5 for Iceberg 1.10.1).
  A newer extension fails with `API version mismatch (expected: 1, actual: 2)`.
- Credentials (`admin` / `password`) are demo-only and hard-coded.
