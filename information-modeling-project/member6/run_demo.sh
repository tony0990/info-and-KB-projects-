#!/usr/bin/env bash
# Member 6 demo runner (Linux/macOS).
# Usage: ./run_demo.sh [postgresql|sqlserver]
# Runs 01 schema -> 02 sample data -> 03 queries -> 04 constraint tests
# and saves the query output under outputs/.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p outputs
DIALECT="${1:-postgresql}"

if [ "$DIALECT" = "postgresql" ]; then
  DB="${PGDATABASE:-museum_provenance}"
  createdb "$DB" 2>/dev/null || true
  for f in 01_schema.sql 02_sample_data.sql; do
    echo "Running postgresql/$f ..."
    psql -v ON_ERROR_STOP=1 -d "$DB" -f "postgresql/$f"
  done
  echo "Running postgresql/03_queries.sql ..."
  psql -v ON_ERROR_STOP=1 -d "$DB" -f postgresql/03_queries.sql \
    -o outputs/query_results_postgresql.txt
  cat outputs/query_results_postgresql.txt
  echo "Running postgresql/04_constraint_tests.sql (8 PASS lines expected)..."
  psql -d "$DB" -f postgresql/04_constraint_tests.sql
elif [ "$DIALECT" = "sqlserver" ]; then
  DB="${MSSQL_DB:-MuseumProvenanceDB}"
  SERVER="${MSSQL_SERVER:-localhost}"
  sqlcmd -S "$SERVER" -E -Q \
    "IF DB_ID(N'$DB') IS NULL CREATE DATABASE [$DB];"
  for f in 01_schema.sql 02_sample_data.sql; do
    echo "Running sqlserver/$f ..."
    sqlcmd -S "$SERVER" -E -d "$DB" -b -i "sqlserver/$f"
  done
  echo "Running sqlserver/03_queries.sql ..."
  sqlcmd -S "$SERVER" -E -d "$DB" -b -i sqlserver/03_queries.sql \
    -o outputs/query_results_sqlserver.txt
  cat outputs/query_results_sqlserver.txt
  echo "Running sqlserver/04_constraint_tests.sql (8 PASS lines expected)..."
  sqlcmd -S "$SERVER" -E -d "$DB" -i sqlserver/04_constraint_tests.sql
else
  echo "Usage: ./run_demo.sh [postgresql|sqlserver]" >&2
  exit 1
fi
echo "Done. Compare the query output with outputs/query_results.txt."
