# Member 3: owners, ownership periods and events

| Folder | Contents |
|---|---|
| docs/ | Technical documentation (PDF) and solution sections (Word) |
| presentation/ | Slides (PPTX and PDF) |
| diagrams/ | Conceptual (Chen, Crow's Foot), logical (PARTY, period, EVENT), timeline, draw.io, Mermaid |
| sql/ | Numbered SQL Server (T-SQL) scripts: schema, totality triggers, test data, queries, checks |
| tests/ | Test runner, results and raw query output |
| tools/ | Scripts that rebuild diagrams and documents |

## Run the SQL
All scripts are SQL Server T-SQL (the team's common DBMS, SQL Server 2016 or later).
The test schema and data are invented. Use an empty database, never the team database.

In SSMS: create a database `m3_test`, then open and execute `sql/01_schema.sql`,
`02_event_totality_trigger.sql`, `03_test_data.sql`, then any query file (04-11). With sqlcmd:

    sqlcmd -S localhost -E -C -Q "CREATE DATABASE m3_test"
    for f in sql/*.sql; do sqlcmd -S localhost -E -C -I -b -d m3_test -i "$f"; done

Against the team database, run only the query files (04-11).

## Tests and rebuild
`python tests/run_tests.py` needs SQL Server, ODBC Driver 17/18 for SQL Server and `pip install pyodbc`;
it drops and recreates `m3_test`. Executed on SQL Server 2022: 42 of 42 passed (tests/TEST_RESULTS.md).
`python tools/logical.py`, `python tools/diagrams.py`, then `python tools/build.py` (Graphviz, Playwright, python-docx, python-pptx).
The PDF/Word/slides in docs/ and presentation/ were built before the switch to SQL Server; their SQL text
still shows the earlier PostgreSQL syntax. The scripts in sql/ are the current version.
