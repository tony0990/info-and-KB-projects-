# Member 4: sources, claims and uncertainty

Member 4 owns SOURCE, CLAIM, the confidence scale, PERIOD_EVIDENCE and uncertain
dates (tasks M4-01 to M4-07), relationships #1-#5, and queries Q3, Q5, Q9, Q10.
The idea: what sources say (claims) is stored apart from what the museum concludes
(ownership periods), so contradictions stay visible instead of being deleted.

| Folder | Contents |
|---|---|
| docs/ | Technical documentation (PDF) and solution sections (Word, for Member 1 to merge) |
| presentation/ | Slides (PPTX, 4 slides incl. Q3 backup) |
| diagrams/ | Conceptual (Chen, Crow's Foot), logical model, vase claims, core overlap (PNG), plus editable draw.io source |
| sql/ | Numbered PostgreSQL scripts: test schema, test data, Q3/Q5/Q9/Q10, integrity checks |
| tests/ | Test runner, results (21 of 21 passed) and raw query output |
| tools/ | content.py (single text source), diagrams.py, build.py - rebuild everything |

## Run the SQL

The test schema and data are invented. Use an empty database, never the team database.
It reuses Member 3's test rows so both parts tell the same vase story, and it is complete for Member 4 (source reliability, claim wording/page_ref,
target constraint), so Q9 and Q10 can actually run on it.

PostgreSQL:

    createdb m4_test
    for f in sql/*.sql; do psql -v ON_ERROR_STOP=1 -d m4_test -f "$f"; done

PostgreSQL only, matching the team's logical model. No second dialect copy.

Against the team database, run only the query files (03-07). Column names follow the
team's logical model (`claim.owner_party_id`, `ownership_period.owner_id`).

## Tests and rebuild

`python tests/run_tests.py` needs `pip install pgserver psycopg2-binary`; it starts a
throwaway PostgreSQL instance, loads the fixture and checks the queries, the negative
cases and 12 inserts that must be rejected. Executed on PostgreSQL 16: 21 of 21
passed.

Rebuild documents, diagrams and slides:

    pip install python-docx reportlab python-pptx matplotlib pillow
    python tools/diagrams.py
    python tools/build.py

AI tools were used as drafting and review aids during preparation; see the citation
note in the technical documentation.
