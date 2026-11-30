SUBMIT = docker compose exec spark-master /opt/spark/bin/spark-submit

up:        ; docker compose up -d --build
down:      ; docker compose down
nuke:      ; docker compose down -v          # also deletes MinIO + Nessie volumes
data:      ; ./scripts/download_data.sh
etl:       ; $(SUBMIT) /opt/jobs/etl.py
branch:    ; $(SUBMIT) /opt/jobs/branch_demo.py
merge:     ; $(SUBMIT) /opt/jobs/branch_demo.py --merge
query:     ; conda run -n lakehouse python scripts/query_trino.py
trino-cli: ; docker compose exec trino trino --catalog lakehouse --schema nyc
.PHONY: up down nuke data etl branch merge query trino-cli
