#!/usr/bin/env bash
# Run the Museum Provenance demo end to end.
# Usage: ./run_demo.sh postgresql   (submitted version, needs psql)
#        ./run_demo.sh sqlserver    (needs sqlcmd)
set -euo pipefail
cd "$(dirname "$0")"
DIALECT="${1:-postgresql}"

if [ "$DIALECT" = "postgresql" ]; then
  DB="${PGDATABASE:-museum_provenance}"
  createdb "$DB" 2>/dev/null || true
  psql -v ON_ERROR_STOP=1 -d "$DB" -f 02-database-design/postgresql/01_schema.sql
  psql -v ON_ERROR_STOP=1 -d "$DB" -f 04-data-and-queries/postgresql/02_sample_data.sql
  psql -v ON_ERROR_STOP=1 -d "$DB" -f 04-data-and-queries/postgresql/03_queries.sql \
    -o 04-data-and-queries/outputs/query_results_postgresql.txt
  psql -d "$DB" -f 02-database-design/postgresql/04_constraint_tests.sql
  echo "Done. Compare 04-data-and-queries/outputs/query_results_postgresql.txt"
  echo "with the saved outputs/query_results.txt - they must match row for row."
elif [ "$DIALECT" = "sqlserver" ]; then
  DB="${SQLSERVER_DB:-MuseumProvenanceDB}"
  sqlcmd -S localhost -E -d "$DB" -i 02-database-design/sqlserver/01_schema.sql
  sqlcmd -S localhost -E -d "$DB" -i 04-data-and-queries/sqlserver/02_sample_data.sql
  sqlcmd -S localhost -E -d "$DB" -i 04-data-and-queries/sqlserver/03_queries.sql \
    -o 04-data-and-queries/outputs/query_results_sqlserver.txt
  sqlcmd -S localhost -E -d "$DB" -i 02-database-design/sqlserver/04_constraint_tests.sql
  echo "Done. Compare 04-data-and-queries/outputs/query_results_sqlserver.txt"
  echo "with the saved outputs/query_results.txt - they must match row for row."
else
  echo "Usage: ./run_demo.sh [postgresql|sqlserver]" >&2
  exit 1
fi
