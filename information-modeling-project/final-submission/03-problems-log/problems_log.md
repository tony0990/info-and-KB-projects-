# Problems faced — log (Deliverable 3, task M6-04)

Requirement: at least 5 real problems; for each, what went wrong, why,
how we fixed it, and what we learned. An unsolved problem is welcome if
we explain why.

> The entries below are the team's documented problems log. Entry 5
> (no SQL Server to verify the T-SQL version) was open at first and is
> now closed; entries 6 and 7 are the problems that final run found.

---

## 1. Member 2 — Crow's Foot diagram drawn without the notation

*(Member 2's own entry, from `member2/notes/problems_log_entry.md`.)*

**What went wrong:** our first Crow's Foot diagram for this part had
plain lines with cardinality written as text. It had no crow's foot
symbols, and some lines and labels ran into the boxes.

**Why:** the figure was generated automatically with AI help and we
checked the text more carefully than the drawing.

**How we fixed it:** we redrew it with the real symbols (two bars,
circle and bar, circle and crow's foot), added a legend, and routed the
lines so that none cross.

**What we learned:** a diagram must be reviewed by reading it in its
own notation, end by end, against the two relationship sentences.

## 2. Member 6 — Every member tested on a different database dialect

**What went wrong:** when the parts were merged, the team had four SQL
dialects in play: Member 5's complete 17-table schema is SQL Server
T-SQL, Members 1/3/4 worked in PostgreSQL (Member 3 also MariaDB), and
Member 2 tested on SQLite. Member 2's Q2/Q2b start with
`WITH RECURSIVE`, which SQL Server rejects, and his sample rows insert
into `institution` positionally with 3 values where Member 5's table
has 4 columns (the added `party_type`). Nothing had ever run together.

**Why:** each member built a small test fixture to prove their own part
while the final sample data — Member 6's task — did not exist yet, and
the team never recorded a decision on the final DBMS. The fixtures
were the right way to work in parallel, but nobody owned the seam
between them until integration.

**How we fixed it:** Member 6 merged all fixtures into one integrated
dataset on Member 5's schema (the only complete one), generated from a
single canonical source. Queries were rewritten in widely compatible
form (CASE instead of GREATEST/LEAST, plain recursive CTE). At first the
package shipped two dialects (T-SQL and a PostgreSQL translation); in
the final integration the team made **SQL Server the one common DBMS**:
every member's scripts (Member 2's SQLite, Member 3's PostgreSQL and
MariaDB, Member 4's PostgreSQL, Member 6's PostgreSQL copy) were
converted to T-SQL and re-run, with the same results as before. The
saved outputs in `04-data-and-queries/outputs/` come from SQL Server 2022.

**What we learned:** "my part passes its tests" is not "the project
runs". The DBMS decision belongs in week 1, and integration needs an
owner and a date, not just goodwill.

## 3. Member 6 — Expected results in the plan did not match the members' actual results

**What went wrong:** the team plan document quotes Q3 = 5 contradicting
pairs, Q5 = 7 weak periods, Q9 = 3 claims. Member 4's executed fixture
returns Q3 = 6 pairs, Q5 = 9 periods, Q9 = 2 claims. Quoting the plan
in the discussion would have been wrong on three numbers.

**Why:** the plan was written against an earlier starter dataset.
Member 4 then fixed a real bug (claim 12, "until 1930" with unknown
start, was silently dropped by NULL comparison) which added the sixth
Q3 pair, and the fixture's evidence links differ from the starter's,
which moves Q5 and Q9.

**How we fixed it:** we treat executed output as the only source of
truth. The integrated package re-runs everything and saves the output;
the numbers quoted in the README and slides come from that run
(Q3 = 6, Q5 = 3 on the richer integrated data, Q9 = 2), with the
negative cases asserted in the verification script.

**What we learned:** never copy expected results from a plan into a
submission. If a number is not in a saved output file, it is a guess.

## 4. Member 6 — Two different "vases" with opposite roles

**What went wrong:** in Members 3/4's story the Bronze vase is the
positive Q2 case (parts at three institutions). In Member 2's fixture
"Vase" is the negative case (parts all in one place, must NOT appear).
Merging the rows naively would have produced one object that both must
and must not appear in Q2.

**Why:** fixtures invented independently reuse natural names for
different test roles.

**How we fixed it:** Member 2's rows were merged with new IDs and a
distinct identity (`M2-VASE-1`, "Member 2 vase", objects 35–38), keeping
its negative-case role, while the Bronze vase keeps its story role.
The Statue (objects 30–34) and the Mask's research loan (event 56)
were merged the same way, adapted to Member 5's column shapes.

**What we learned:** when merging test data, identity is part of the
test. Renumber and rename deliberately, and write down which role each
row plays.

## 5. Member 6 — No SQL Server available to verify the T-SQL folder (closed)

**What went wrong:** the build machine has no SQL Server, PostgreSQL or
Docker installed, so the `sqlserver/` folder could not be executed
here, even though it is the folder most likely to be used if the demo
laptop has SSMS.

**Why:** Member 5 ran the schema and constraint tests on their own
machine (8/8 PASS, output saved in the repo), but that environment was
not available during integration.

**How we fixed it:** first the PostgreSQL twin was executed (throwaway
server via `pip install pgserver`) while the T-SQL waited. Then the
whole package was run on **SQL Server 2022** (`verification/run_sqlserver.py`):
17 row counts, Q1–Q10 + Q2b, 4 integrity checks, 12 negative-case checks
and the 8 constraint tests — **30 of 30 checks passed**, and every result
row is identical to the earlier PostgreSQL run (only `is_ongoing` shows
1/0 instead of true/false). That run found problem 6 below.

**What we learned:** a dual-dialect package is only as verified as its
least-tested side; say so in the README instead of implying both ran.

## 6. Integration — The schema failed under sqlcmd (QUOTED_IDENTIFIER)

**What went wrong:** the first real run of the T-SQL schema with
`sqlcmd` stopped at `CREATE UNIQUE INDEX ux_museum_object_accession ...
WHERE accession_no IS NOT NULL` with error 1934 ("SET options have
incorrect settings: 'QUOTED_IDENTIFIER'"), so every later table was
missing and the sample data failed with "Invalid object name 'dbo.source'".

**Why:** filtered unique indexes need `QUOTED_IDENTIFIER ON`. SSMS turns
it on by default, but `sqlcmd` does not. Member 5 had run the schema in
SSMS, so the problem never showed.

**How we fixed it:** every T-SQL file now starts with
`SET ANSI_NULLS ON; SET QUOTED_IDENTIFIER ON; GO`, and the run scripts
call `sqlcmd -I`. The same files now run identically in SSMS, sqlcmd and
Python (pyodbc).

**What we learned:** "it ran on my machine" depends on the tool's hidden
defaults; test the exact command the demo will use.

## 7. Integration — UNIQUE on a nullable column behaves differently

**What went wrong:** converting Member 2's and Member 3's test schemas,
`accession_no VARCHAR(20) UNIQUE` failed on SQL Server as soon as a
second fragment without an accession number was inserted (the statue
arm and the vase part 3 both have none), and `start_event_id INT UNIQUE`
would block a second period with an unknown start event.

**Why:** PostgreSQL, MariaDB and SQLite allow many NULLs in a UNIQUE
column; SQL Server treats NULL as a value and allows only one.

**How we fixed it:** these became filtered unique indexes
(`CREATE UNIQUE INDEX ... WHERE col IS NOT NULL`) — the pattern Member 5
had already used in the team schema. Member 2's tests then gave the same
results as on SQLite, Member 3 passed 42 of 42 and Member 4 21 of 21.

**What we learned:** the meaning of a constraint can change between
DBMSs even when the syntax is accepted; the business rule ("unique when
known") has to be written down and tested with two unknowns.

