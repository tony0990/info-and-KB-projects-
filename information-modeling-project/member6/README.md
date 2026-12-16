# Member 6 — Data & demo (Museum Provenance, Idea 4)

**Quick decision (read this first):** if the demo laptop has **SSMS / SQL
Server**, run the `sqlserver/` folder; if it has **pgAdmin / PostgreSQL**,
run the `postgresql/` folder. The schema, sample data, query logic and
expected results are identical in both — only the SQL dialect differs.

Why two folders? The team never settled the final DBMS: Member 5's
complete 17-table schema is SQL Server T-SQL (and was actually run),
while Members 1/3/4 worked in PostgreSQL. Rather than gamble on the demo
laptop, this package ships both, generated from one canonical dataset
(`verification/build_data_and_queries.py`), so the demo works either way.

## What's inside

| Path | What it is |
|---|---|
| `REVIEW.md` | Review of Members 1–5, integration gaps, brief checklist, decisions for the team |
| `sqlserver/` | `01_schema.sql` + `04_constraint_tests.sql` (Member 5's originals, unchanged), `02_sample_data.sql`, `03_queries.sql` (Q1–Q10 + Q2b in T-SQL) |
| `postgresql/` | Same four files in PostgreSQL (schema faithfully translated from Member 5's) |
| `outputs/query_results.txt` | Saved results from an actual PostgreSQL 16.2 run, with row counts and negative-case checks |
| `outputs/constraint_tests.txt` | The 8 must-fail constraint tests, actual run output |
| `queries_documentation.md` | Every query: question, SQL, result, one sentence on why it is right (M6-03) |
| `problems_log.md` | Problems log (M6-04): Member 2's entry + real integration problems + slots for the other members |
| `slides/` | Member 6 demo slides outline + speaker script (parts 7–8) |
| `run_demo.ps1` / `run_demo.sh` | One-command run scripts (see below) |
| `verification/` | How the outputs were produced and how to reproduce them |
| `Member6_Guide_AR.pdf` | Arabic (Egyptian dialect) guide for Sarah: her tasks, the data case by case, queries, demo script, expected TA questions |

## Run it

Order is always: **01 schema → 02 sample data → 03 queries → 04 constraint
tests**. Re-running is safe: `01_schema.sql` drops and recreates the 17
tables, so start from 01 every time.

### SQL Server (SSMS or sqlcmd)

In SSMS: create/select a dedicated database (e.g. `MuseumProvenanceDB`),
then open and execute the four files in `sqlserver/` in order. The query
results must match `outputs/query_results.txt` row for row
(`is_ongoing` shows as `1/0` instead of `true/false`).

With sqlcmd (from this folder):

```powershell
sqlcmd -S localhost -E -d MuseumProvenanceDB -i sqlserver\01_schema.sql
sqlcmd -S localhost -E -d MuseumProvenanceDB -i sqlserver\02_sample_data.sql
sqlcmd -S localhost -E -d MuseumProvenanceDB -i sqlserver\03_queries.sql -o outputs\query_results_sqlserver.txt
sqlcmd -S localhost -E -d MuseumProvenanceDB -i sqlserver\04_constraint_tests.sql
```

Or one command: `.\run_demo.ps1 -Dialect sqlserver`

### PostgreSQL (pgAdmin or psql)

In pgAdmin: create a database (e.g. `museum_provenance`), open the Query
Tool, and execute the four files in `postgresql/` in order.

With psql (from this folder):

```bash
createdb museum_provenance
psql -v ON_ERROR_STOP=1 -d museum_provenance -f postgresql/01_schema.sql
psql -v ON_ERROR_STOP=1 -d museum_provenance -f postgresql/02_sample_data.sql
psql -v ON_ERROR_STOP=1 -d museum_provenance -f postgresql/03_queries.sql -o outputs/query_results_postgresql.txt
psql -d museum_provenance -f postgresql/04_constraint_tests.sql
```

Or one command: `./run_demo.sh postgresql`

## Expected results (both dialects)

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

## Verification status — read before quoting numbers

- The saved outputs come from an **actual PostgreSQL 16.2 run** of the
  `postgresql/` folder (throwaway server via the pip package `pgserver`;
  no PostgreSQL or SQL Server is installed on the build machine).
  Reproduce with `verification/run_postgresql.py`.
- The `sqlserver/` folder was **not** executed here (no SQL Server
  available). Its schema and constraint tests are Member 5's originals,
  which Member 5 did run (8/8 PASS, saved output in the repo). The
  sample data and queries are generated from the same canonical source
  as the PostgreSQL versions and use widely compatible T-SQL (no
  GREATEST/LEAST, `is_ongoing = 1`, T-SQL recursive CTE without the
  RECURSIVE keyword), but the team should still do one full run on the
  demo laptop before the discussion and compare against
  `outputs/query_results.txt`.

## AI citation (Rule 3)

AI assistance (Muse) was used to review the team repository, merge the
members' test fixtures into the integrated sample data, adapt each
member's queries to the integrated schema in both dialects, translate
the schema to PostgreSQL, run the verification, and draft this package's
documentation, slides outline and Arabic guide. Every query is credited
to its owner in `03_queries.sql`; the data story is the team's own
(Members 2/3/4 fixtures). The team must rewrite explanations in its own
words and every member must be able to explain the whole model at the
discussion.
