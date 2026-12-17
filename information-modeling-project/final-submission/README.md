# Museum Provenance — Information Modeling Project (Idea 4: "Whose Was It?")

A conceptual E-R model and working database that keep what sources say
(**claims**, each with its source and a degree of confidence) apart from
what the museum concludes (**ownership periods**, its current best
reconstruction), linked by evidence — so the museum can answer ownership
questions without pretending to know more than it does.

## Team

| Member | Role | Owns |
|---|---|---|
| Member 1 | Team lead, story, E-R diagram | Problem in own words, client interview, E-R diagram, solution document assembly, design decisions |
| Member 2 | Objects & exhibitions | OBJECT, fragments, LOCATION, LOAN, EXHIBITION, Q2/Q7 |
| Member 3 | Owners, periods & events | PARTY, OWNERSHIP_PERIOD, EVENT subtypes, CONSERVATOR, Q1/Q4/Q6/Q8 |
| Member 4 | Sources & claims | SOURCE, CLAIM, confidence scale, PERIOD_EVIDENCE, Q3/Q5/Q9/Q10 |
| Member 5 | Database designer | Logical model (3NF), normalization, DDL, constraints |
| Member 6 | Data & demo | Integrated sample data, saved query outputs, problems log, live demo |

Names and student IDs are on the cover page of the solution document.

## Database decision

**SQL Server (T-SQL) is the team's one common DBMS**, and the whole package
was executed end to end on **SQL Server 2022**: schema, sample data,
Q1–Q10 + Q2b, 4 integrity checks, the negative cases and the 8 constraint
tests (`verification/run_sqlserver.py`: 30 of 30 checks passed). The saved
outputs are in `04-data-and-queries/outputs/`.

Why SQL Server: Member 5's complete 17-table schema was written and tested
in T-SQL, and SSMS is what the lab and the demo laptop have. The members
had tested their parts in four dialects (SQL Server, PostgreSQL, MariaDB,
SQLite). In the final integration every member's scripts were converted to
T-SQL and re-run with the same results (Member 2: same rows as on SQLite;
Member 3: 42 of 42; Member 4: 21 of 21), so no information was lost. The
earlier PostgreSQL copy of this package gave row-for-row identical query
results; it is kept only in the git history. Conversion rules and the two
real bugs the first SQL Server run found are in the problems log (entries
2, 5, 6, 7).

## Contents — the four core deliverables plus the bonus

| Folder | Deliverable |
|---|---|
| `01-solution-document/` | **Deliverable 1 — Solution document** (DOCX + PDF): problem in own words, client questions and assumptions, difficult cases, entity definitions, relationships in two sentences, design decisions with rejected alternatives, logical model, normalization, data and query results, problems log summary, extras and limits |
| `02-database-design/` | **Deliverable 2 — Database design**: conceptual E-R diagram (Crow's Foot and Chen PNG + editable draw.io), logical model in relational notation (3NF, PK/FK marked), normalization steps for two raw forms, runnable SQL Server DDL with keys and constraints, constraint tests |
| `03-problems-log/` | **Deliverable 3 — Problems faced**: log of 7 real problems (what went wrong, why, how we fixed it, what we learned) |
| `04-data-and-queries/` | **Deliverable 4 — Data and queries**: integrated sample data (main tables 15–38 rows, including awkward and negative cases), 10 SQL queries + Q2b with results, saved outputs, query documentation |
| `05-bonus-system-design/` | **Deliverable 5 — Bonus system design** (DOCX + PDF, 6 pages): five services with table ownership for all 17 tables, architecture diagram, cross-service communication (Q2), six design patterns with class diagrams, critical-flow sequence diagram for adding a claim, roles and security; diagram PNGs included |
| `presentation/` | Unified 8-slide presentation (PPTX + PDF) in the official order, with speaker notes |
| `06-project-report/` | **Full project report** in Word, PDF and PowerPoint (`Museum_Provenance_Project_Report.docx/.pdf` and the 27-slide `..._Slides.pptx/.pdf`): the whole workflow from the idea, client questions and diagrams to each member's work, the database, the queries, the bonus and the problems |
| `verification/` | `run_sqlserver.py`: reproduces and checks the saved SQL Server outputs from this package |
| `run_demo.sh` / `run_demo.ps1` | One-command run scripts |

## Run it

Order is always: **01 schema → 02 sample data → 03 queries → 04 constraint
tests**. Re-running is safe: `01_schema.sql` drops and recreates the 17
tables, so start from 01 every time.

In SSMS: create/select a dedicated database (e.g. `MuseumProvenanceDB`),
then open and execute in order:
`02-database-design/01_schema.sql`,
`04-data-and-queries/02_sample_data.sql`,
`04-data-and-queries/03_queries.sql`,
`02-database-design/04_constraint_tests.sql`.

With sqlcmd (from this folder; `-I` turns QUOTED_IDENTIFIER on, `-b` stops on the first error):

```powershell
sqlcmd -S localhost -E -C -Q "IF DB_ID('MuseumProvenanceDB') IS NULL CREATE DATABASE MuseumProvenanceDB"
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i 02-database-design\01_schema.sql
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i 04-data-and-queries\02_sample_data.sql
sqlcmd -S localhost -E -C -I -b -W -d MuseumProvenanceDB -i 04-data-and-queries\03_queries.sql -o 04-data-and-queries\outputs\query_results_sqlcmd.txt
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i 02-database-design\04_constraint_tests.sql
```

Or one command: `.\run_demo.ps1` (Windows; `-Server` and `-Database` are optional)
or `./run_demo.sh`. Full automatic check with pass/fail per item:
`python verification\run_sqlserver.py` (needs ODBC Driver 17/18 for SQL Server and `pip install pyodbc`).

## Expected results

| Query | Rows | Headline |
|---|---|---|
| Q1 ownership gaps 1933–1945 | 4 | drawing 12, helmet 12, panel 7, vase 6; gold pendant absent (overlapping periods) |
| Q2 parts at different institutions | 3 | vase 5 parts/3 institutions, chest 2/2, statue 4/3; silver bowl absent |
| Q2b part detail | 11 | incl. two parts with unknown holder (NULL) |
| Q3 contradicting claim pairs | 6 | same-year handover absent |
| Q4 vase provenance | 6 | Weber family to City Museum, with supporting/contradicting claims |
| Q5 weakly documented periods | 3 | periods 3, 5, 17 |
| Q6 confiscated objects | 2 | vase from Becker, pendant from Kaufmann |
| Q7 loans/exhibitions per object | 33 | vase 4/6, mask 2/3, never-loaned tablet 0/0 |
| Q8 restored more than once | 1 | vase: 3 restorations, 2 conservators |
| Q9 claims contradicting accepted periods | 2 | MEDIUM reliability before LOW |
| Q10 two dates, one event | 1 | vase sale 1935 vs 1937 |

Row counts: location 24, party 22, person 6, institution 13,
conservator 4, museum_object 33, source 15, event 36, acquisition 15,
loan 11, restoration 10, exhibition 15, ownership_period 26, claim 38,
period_evidence 29, loan_exhibition 14, restoration_conservator 12.
(Main tables are all at least 15 rows; subtype and link tables are
smaller by nature.)

