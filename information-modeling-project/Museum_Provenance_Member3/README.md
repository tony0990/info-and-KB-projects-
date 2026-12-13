# Member 3: owners, ownership periods and events

| Folder | Contents |
|---|---|
| docs/ | Technical documentation (PDF) and solution sections (Word) |
| presentation/ | Slides (PPTX and PDF) |
| diagrams/ | Conceptual (Chen, Crow's Foot), logical (PARTY, period, EVENT), timeline, draw.io, Mermaid |
| sql/postgresql/, sql/mariadb/ | Numbered scripts: schema, trigger, test data, queries, checks |
| tests/ | Test runner, results and raw query output |
| tools/ | Scripts that rebuild diagrams and documents |

## Run the SQL
The test schema and data are invented. Use an empty database, never the team database.

PostgreSQL 16:

    createdb m3_test
    for f in sql/postgresql/*.sql; do psql -v ON_ERROR_STOP=1 -d m3_test -f "$f"; done

MariaDB 10.11:

    mariadb -e "CREATE DATABASE m3_test"
    cat sql/mariadb/*.sql | mariadb -t m3_test

Against the team database, run only the query files (04-11).

## Tests and rebuild
`python tests/run_tests.py` needs local PostgreSQL and MariaDB servers (run as root; it drops and recreates pg_m3 and my_m3).
`python tools/logical.py`, `python tools/diagrams.py`, then `python tools/build.py` (Graphviz, Playwright, python-docx, python-pptx).
MySQL itself was not tested.
