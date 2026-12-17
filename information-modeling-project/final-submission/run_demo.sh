#!/usr/bin/env bash
# Run the Museum Provenance demo end to end on SQL Server (Git Bash / Linux with mssql-tools).
# Usage: ./run_demo.sh [server] [database]     default: localhost MuseumProvenanceDB
# -I turns QUOTED_IDENTIFIER on, -b stops on the first error, -C trusts the local certificate.
set -euo pipefail
cd "$(dirname "$0")"
SERVER="${1:-localhost}"
DB="${2:-MuseumProvenanceDB}"
sqlcmd -S "$SERVER" -E -C -b -Q "IF DB_ID(N'$DB') IS NULL CREATE DATABASE [$DB];"
run() { sqlcmd -S "$SERVER" -E -C -I -b -W -d "$DB" -i "$@"; }
run 02-database-design/01_schema.sql
run 04-data-and-queries/02_sample_data.sql
run 04-data-and-queries/03_queries.sql -o 04-data-and-queries/outputs/query_results_sqlcmd.txt
run 02-database-design/04_constraint_tests.sql
echo "Done. 04-data-and-queries/outputs/query_results_sqlcmd.txt must match outputs/query_results.txt row for row."
echo "Full automatic check: python verification/run_sqlserver.py"
