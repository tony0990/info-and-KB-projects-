# Member 6 — Data & demo (Museum Provenance, Idea 4)

**Database: SQL Server (T-SQL)** — the team's one common DBMS. Run the
four files in `sqlserver/` in SSMS or with sqlcmd. An earlier PostgreSQL
copy of the same files was removed when the team settled on SQL Server
(same schema, data, logic and results; it remains in the git history).

## What's inside

| Path | What it is |
|---|---|
| `REVIEW.md` | Review of Members 1–5, integration gaps, brief checklist, decisions for the team (written before the SQL Server decision) |
| `sqlserver/` | `01_schema.sql` + `04_constraint_tests.sql` (Member 5's, with the `QUOTED_IDENTIFIER` header), `02_sample_data.sql`, `03_queries.sql` (Q1–Q10 + Q2b) |
| `outputs/query_results.txt` | Saved results from an actual SQL Server 2022 run, with row counts and negative-case checks |
| `outputs/constraint_tests.txt` | The 8 must-fail constraint tests, actual run output |
| `queries_documentation.md` | Every query: question, SQL, result, one sentence on why it is right (M6-03) |
| `problems_log.md` | Problems log (M6-04): Member 2's entry + real integration problems + slots for the other members |
| `slides/` | Member 6 demo slides outline + speaker script (parts 7–8) |
| `run_demo.ps1` / `run_demo.sh` | One-command run scripts (see below) |
| `verification/` | `run_sqlserver.py` (reproduces the outputs), `build_data_and_queries.py` (generates the data and queries) |

## Run it

Order is always: **01 schema → 02 sample data → 03 queries → 04 constraint
tests**. Re-running is safe: `01_schema.sql` drops and recreates the 17
tables, so start from 01 every time.

In SSMS: create/select a dedicated database (e.g. `MuseumProvenanceDB`),
then open and execute the four files in `sqlserver/` in order. The query
results must match `outputs/query_results.txt` row for row.

With sqlcmd (from this folder; `-I` = QUOTED_IDENTIFIER on, `-b` = stop on error):

```powershell
sqlcmd -S localhost -E -C -Q "CREATE DATABASE MuseumProvenanceDB"
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i sqlserver\01_schema.sql
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i sqlserver\02_sample_data.sql
sqlcmd -S localhost -E -C -I -b -W -d MuseumProvenanceDB -i sqlserver\03_queries.sql -o outputs\query_results_sqlcmd.txt
sqlcmd -S localhost -E -C -I -b -d MuseumProvenanceDB -i sqlserver\04_constraint_tests.sql
```

Or one command: `.\run_demo.ps1` (Windows) / `./run_demo.sh`, or the full
automatic check: `python verification\run_sqlserver.py`.

## Expected results

| Query | Rows | Headline |
|---|---|---|
| Q1 ownership gaps 1933–1945 | 4 | drawing 12, helmet 12, panel 7, vase 6; gold pendant absent (overlapping periods) |
| Q2 parts at different institutions | 3 | vase 5 parts/3 institutions, chest 2/2, statue 4/3; silver bowl and Member 2 vase absent |
| Q2b part detail | 11 | incl. two parts with unknown holder (NULL) |
| Q3 contradicting claim pairs | 6 | incl. (5,12); same-year handover (9,10) absent |
| Q4 vase provenance | 6 | Weber family → City Museum, with supporting/contradicting claims |
| Q5 weakly documented periods | 3 | periods 3 (Becker), 5 (Hartmann), 17 (Anna Weber) |
| Q6 confiscated objects | 2 | vase from Becker, pendant from Kaufmann, both held by City Museum now |
| Q7 loans/exhibitions per object | 33 | vase 4/6, mask 2/3, never-loaned tablet 0/0 |
| Q8 restored more than once | 1 | vase: 3 restorations, 2 conservators |
| Q9 claims contradicting accepted periods | 2 | claim 2 (MEDIUM) before claim 12 (LOW) |
| Q10 two dates, one event | 1 | vase sale 1935 vs 1937; overlapping claim 16 absent |

Row counts: location 24, party 22, person 6, institution 13,
conservator 4, museum_object 33, source 15, event 36, acquisition 15,
loan 11, restoration 10, exhibition 15, ownership_period 26, claim 38,
period_evidence 29, loan_exhibition 14, restoration_conservator 12.
(Main tables are all ≥ 15 rows; subtype and link tables are smaller by
nature — they only hold rows for parties/events that have that subtype
or link.)

## Verification status

- The saved outputs in `outputs/` come from an **actual SQL Server 2022 run**
  of the `sqlserver/` folder: `python verification/run_sqlserver.py`
  (needs SQL Server, ODBC Driver 17/18 for SQL Server and `pip install pyodbc`).
  30 of 30 checks passed: row counts, Q1–Q10 + Q2b row counts, negative
  cases, integrity checks and the 8 constraint tests.
- Every result row is identical to the earlier PostgreSQL 16.2 run of the
  former `postgresql/` folder (removed when the team chose SQL Server as the
  one common DBMS; it is still in the git history). Only `is_ongoing` shows
  `1/0` instead of `true/false`.
- `verification/build_data_and_queries.py` regenerates `02_sample_data.sql`
  and `03_queries.sql` from the canonical dataset; its output is identical to
  the files in `../final-submission/`.
