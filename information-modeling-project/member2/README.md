# Member 2: objects, locations, loans and exhibitions

Museum Provenance (Idea 4). Tasks M2-01 to M2-07.

| File | What it is | Tasks |
|---|---|---|
| [`Member2_Solution_Sections.md`](Member2_Solution_Sections.md) / `.docx` | Definitions, relationships, diagrams, decisions, queries, awkward cases | M2-01 to M2-06 |
| [`diagrams/`](diagrams/) | Crow's Foot and Chen (PNG, SVG, editable draw.io), Q2 and Q7 examples | M2-01 to M2-03 |
| [`sql/`](sql/) | Q2, Q2b, Q7, sample rows, test schema, checks | M2-04 to M2-06 |
| [`outputs/query_results.txt`](outputs/query_results.txt) | Saved query results | M2-04, M2-05 |
| `Member2_Slides.pptx` / `.pdf` | Presentation part 3, with speaker notes | M2-07 |
| [`notes/`](notes/) | Script, defence notes, problems-log entry, review checklist | M2-07, T-02, T-03 |

![E-R diagram](diagrams/er_crowsfoot.png)

## Run the tests

```
python tools/run_tests.py
```

`sql/00_fixture_schema.sql` is a small test schema, not the team's `01_schema.sql`. All SQL is SQL Server T-SQL (the team's common DBMS); the runner needs SQL Server, ODBC Driver 17/18 for SQL Server and `pip install pyodbc`, and recreates a test database `m2_test`. The current results come from SQL Server 2022 and match the first SQLite run row for row. Q2, Q2b and Q7 also run on the team's schema and sample data in `../final-submission/` (verified there).

To redraw the figures: `python tools/build_figures.py` (needs Playwright with Chromium).

AI assistance is cited in section 9 of the solution sections.
