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

**PostgreSQL is the submitted and verified version.** The team's logical
model declares PostgreSQL, Members 3 and 4 built and tested their queries
on it, and the integrated database in this package was executed end to end
on PostgreSQL 16.2 (schema, sample data, Q1–Q10 + Q2b, and the 8
constraint tests), with the saved outputs in
`04-data-and-queries/outputs/`.

An equivalent **SQL Server (T-SQL)** version is included alongside
(`sqlserver/` folders) because Member 5's original 17-table schema was
written and run in T-SQL (8/8 constraint tests passed on SQL Server). The
schema, sample data, query logic and expected results are identical; only
the dialect differs. If the demo laptop has SSMS instead of pgAdmin, run
the `sqlserver/` files and compare against the saved PostgreSQL outputs
row for row (`is_ongoing` shows as `1/0` instead of `true/false`). The
T-SQL folder still needs that one confirmation run on a real SQL Server;
this is documented openly in the problems log (entry 5).

## Contents — the four core deliverables plus the bonus

| Folder | Deliverable |
|---|---|
| `01-solution-document/` | **Deliverable 1 — Solution document** (DOCX + PDF): problem in own words, client questions and assumptions, difficult cases, entity definitions, relationships in two sentences, design decisions with rejected alternatives, logical model, normalization, data and query results, problems log summary, extras and limits, AI citation |
| `02-database-design/` | **Deliverable 2 — Database design**: conceptual E-R diagram (Crow's Foot and Chen PNG + editable draw.io), logical model in relational notation (3NF, PK/FK marked), normalization steps for two raw forms, runnable DDL with keys and constraints (PostgreSQL + SQL Server), constraint tests |
| `03-problems-log/` | **Deliverable 3 — Problems faced**: log of 5 real problems (what went wrong, why, how we fixed it, what we learned; entry 5 still open with the reason explained) |
| `04-data-and-queries/` | **Deliverable 4 — Data and queries**: integrated sample data (main tables 15–38 rows, including awkward and negative cases), 10 SQL queries + Q2b with results, saved outputs, query documentation |
| `05-bonus-system-design/` | **Deliverable 5 — Bonus system design** (DOCX + PDF, 6 pages): five services with table ownership for all 17 tables, architecture diagram, cross-service communication (Q2), six design patterns with class diagrams, critical-flow sequence diagram for adding a claim, roles and security; diagram PNGs included |
| `presentation/` | Unified 8-slide presentation (PPTX + PDF) in the official order, with speaker notes |
| `verification/` | Script that reproduces the saved PostgreSQL outputs from this package |
| `run_demo.sh` / `run_demo.ps1` | One-command run scripts |

## Run it

Order is always: **01 schema → 02 sample data → 03 queries → 04 constraint
tests**. Re-running is safe: `01_schema.sql` drops and recreates the 17
tables, so start from 01 every time.

### PostgreSQL (submitted version — pgAdmin or psql)

In pgAdmin: create a database (e.g. `museum_provenance`), open the Query
Tool, and execute in order:
`02-database-design/postgresql/01_schema.sql`,
`04-data-and-queries/postgresql/02_sample_data.sql`,
`04-data-and-queries/postgresql/03_queries.sql`,
`02-database-design/postgresql/04_constraint_tests.sql`.

With psql (from this folder):

```bash
createdb museum_provenance
psql -v ON_ERROR_STOP=1 -d museum_provenance -f 02-database-design/postgresql/01_schema.sql
psql -v ON_ERROR_STOP=1 -d museum_provenance -f 04-data-and-queries/postgresql/02_sample_data.sql
psql -v ON_ERROR_STOP=1 -d museum_provenance -f 04-data-and-queries/postgresql/03_queries.sql -o 04-data-and-queries/outputs/query_results_postgresql.txt
psql -d museum_provenance -f 02-database-design/postgresql/04_constraint_tests.sql
```

Or one command: `./run_demo.sh postgresql`

### SQL Server (equivalent alternative — SSMS or sqlcmd)

In SSMS: create/select a dedicated database (e.g. `MuseumProvenanceDB`),
then open and execute in order:
`02-database-design/sqlserver/01_schema.sql`,
`04-data-and-queries/sqlserver/02_sample_data.sql`,
`04-data-and-queries/sqlserver/03_queries.sql`,
`02-database-design/sqlserver/04_constraint_tests.sql`.

With sqlcmd (from this folder):

```powershell
sqlcmd -S localhost -E -d MuseumProvenanceDB -i 02-database-design\sqlserver\01_schema.sql
sqlcmd -S localhost -E -d MuseumProvenanceDB -i 04-data-and-queries\sqlserver\02_sample_data.sql
sqlcmd -S localhost -E -d MuseumProvenanceDB -i 04-data-and-queries\sqlserver\03_queries.sql -o 04-data-and-queries\outputs\query_results_sqlserver.txt
sqlcmd -S localhost -E -d MuseumProvenanceDB -i 02-database-design\sqlserver\04_constraint_tests.sql
```

Or one command: `.\run_demo.ps1 -Dialect sqlserver`

## Expected results (both dialects)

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

## AI citation (Rule 3)

AI assistance was used during this project for planning, drafting and
rewriting explanations, generating and redrawing diagrams, drafting and
adapting SQL queries, merging the members' test fixtures into the
integrated sample data, translating the schema between dialects, running
the verification, and assembling this final package (merged document,
unified slides, README). The business story, model decisions and data
cases are the team's own. Every number quoted in this package comes from
saved output of an actual run. Each member is responsible for explaining
their own part and the whole model at the discussion; anything a member
cannot explain should be removed or rewritten in their own words before
submission.
