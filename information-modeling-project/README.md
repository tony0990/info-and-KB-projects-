# Information Modeling project: Museum Provenance

Idea 4, "Whose was it?". A conceptual E-R model and a working SQL Server database that keep what
sources say (claims) apart from what the museum concludes (ownership periods), linked by evidence.

**The submission is in [`final-submission/`](final-submission/)**: solution document, database design,
problems log, data and queries, bonus system design, the full project report and the presentation.

| Folder | Member | Tasks |
|---|---|---|
| [`final-submission/`](final-submission/) | Whole team | The integrated, verified package (SQL Server 2022: 30 of 30 checks passed) and the full project report |
| [`member1/`](member1/) | Member 1 | Team lead, story, client interview, E-R diagram (M1-01 to M1-09) |
| [`member2/`](member2/) | Member 2 | Objects, fragments, locations, loans, exhibitions; Q2, Q2b, Q7 (M2-01 to M2-07) |
| [`Museum_Provenance_Member3/`](Museum_Provenance_Member3/) | Member 3 | Owners, ownership periods, events; Q1, Q4, Q6, Q8 (tests: 42 of 42) |
| [`Museum_Provenance_Member4/`](Museum_Provenance_Member4/) | Member 4 | Sources, claims, uncertainty; Q3, Q5, Q9, Q10 (tests: 21 of 21) |
| [`member5/`](member5/) | Member 5 | Logical model, normalization, T-SQL schema, constraint tests (8 of 8) |
| [`member6/`](member6/) | Member 6 | Integrated sample data, queries, problems log, demo |

## One database: SQL Server

All SQL in this repository is SQL Server T-SQL (2016 or later; verified on SQL Server 2022 Express).
The members first tested in four dialects (SQL Server, PostgreSQL, MariaDB, SQLite); every script was
converted and re-run with the same results. The conversion rules and the two bugs the first SQL Server
run found are in [`final-submission/03-problems-log/problems_log.md`](final-submission/03-problems-log/problems_log.md).

Quick check (needs SQL Server, ODBC Driver 17/18 for SQL Server and `pip install pyodbc`):

    cd final-submission
    python verification/run_sqlserver.py
