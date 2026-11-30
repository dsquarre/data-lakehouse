#!/usr/bin/env bash
# NYC TLC yellow-taxi trips for one month (~50 MB parquet) + zone lookup CSV.
set -euo pipefail
cd "$(dirname "$0")/../data"
MONTH=${1:-2024-01}
B=https://d37ci6vzurychx.cloudfront.net
[ -f yellow_tripdata_$MONTH.parquet ] || curl -fL -o yellow_tripdata_$MONTH.parquet $B/trip-data/yellow_tripdata_$MONTH.parquet
[ -f taxi_zone_lookup.csv ] || curl -fL -o taxi_zone_lookup.csv $B/misc/taxi_zone_lookup.csv
ls -lh
