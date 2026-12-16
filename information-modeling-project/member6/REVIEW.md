# Review of the team repository — Museum Provenance (Idea 4)

Scope: `information-modeling-project/` as cloned (read-only). Folders for
Members 1, 2, 3, 4, 5 exist; **there was no Member 6 folder** — this
package is it. Each member worked on a small test fixture to prove
their own part, because the final integrated sample data is Member 6's
task (M6-01). That was a reasonable way to work in parallel; the cost is
that **nothing had ever run together** before this package.

## Member by member

### Member 1 — team lead, story, E-R diagram (M1-01…M1-09)

Present: `Member1_Guide.pdf` (24 pp.: tasks, solution-document text,
diagram explained in both notations, word-for-word presentation script
for parts 1/2/8, 18 expected questions, 7 surprise-change drills, query
review table, checklist); `Member1_Slides.pdf` (5 pp.: parts 1, 2, 8 +
backup — **PDF only, no editable PPTX**);
`Member1_Solution_Sections.docx` (problem, 16 client questions with
assumptions, 18 difficult cases, 14 entity + 3 associative definitions,
relationships 1–22 in two sentences each, 11 design decisions,
citation note); diagrams in draw.io (Crow's Foot + Chen pages), PNG,
Mermaid, and `logical_model.dbml` (17 tables, declares
`database_type: 'PostgreSQL'`, "if the two differ, the schema wins");
generation tools.

Gaps: the docx contains literal placeholders —
`[Insert the E-R diagram image here.]` and an unfilled citation-source
placeholder; no image is embedded. M1-08 (review every query result)
has an excellent expected-results table but the OK column is empty and
there is no sign-off, because it depends on Member 6's
`outputs/query_results.txt`, which did not exist. Section numbering
(1–7) will collide with Member 2's (1–9) when merging. The citation
says AI was used "while planning" only, which understates the AI use
Member 2 documents (see gaps table).

### Member 2 — objects & exhibitions (M2-01…M2-07)

Present: solution sections (.md + .docx with 4 embedded images:
definitions, two-sentence relationships incl. an extra #22, diagrams,
7 design decisions, Q2/Q2b/Q7 with results, 6 awkward cases, AI-use
note); 3 slides (PPTX + PDF, speaker notes); diagrams both notations
+ Q2/Q7 figures; SQL fixture (8 tables, SQLite), `q2/q2b/q7/checks`,
saved results; defence notes with script and surprise-change drills;
one honest problems-log entry; cross-review checklist for Member 3
marked **"not yet done"**.

Key point: `sql/01_member2_sample_rows.sql` says in its header that the
rows are *for Member 6 to merge into 02_sample_data.sql* (renumber IDs
if they clash) — Statue parts at 3 institutions + unknown-holder arm,
Vase parts in one place (negative case), Mask touring loan over 3
exhibitions + research loan with no exhibition, never-loaned Tablet.
This package merges them (objects 30–38, event 56). Gaps: queries were
only ever run on his SQLite fixture, never on the team schema/data
(he says so himself); his positional `INSERT INTO institution` has 3
values where Member 5's table has 4 columns; Q2/Q2b use
`WITH RECURSIVE`, which SQL Server rejects as written.

### Member 3 — owners, periods & events (M3-01…M3-07)

Present: technical documentation (21 pp. PDF) + solution sections
docx; 4 slides (PPTX + PDF); conceptual + logical diagrams, vase
timeline, draw.io/Mermaid; SQL in **two dialects** (PostgreSQL 16 and
MariaDB 10.11): 15-table test fixture (no exhibition/loan_exhibition),
event-totality trigger, test data telling the vase story, Q1 (+ Q1P
possible gaps), Q4, Q6, Q8, integration queries for Q2/Q3 shapes,
integrity checks; test runner with **41/41 passed** on both engines;
a frank CHANGELOG of problems found and fixed.

Gaps: fixture, not the team database (he says so); MySQL itself not
tested; his SOURCE/CLAIM tables are reduced (no reliability, wording,
page_ref or claim-target check); his Q3 copy is the older logic
(5 pairs, no COALESCE) superseded by Member 4's; a few relationship
sentences are worded loosely ("may be started by exactly one event"
for an optional at-most-one link); slides have no speaker notes. The
trigger that enforces "every event has a subtype row" exists only in
his fixture — Member 5's schema does not have it, so that guarantee
disappears in the integrated database unless the team adds it (known
limit; this package's verification script checks it returns 0).

### Member 4 — sources & claims (M4-01…M4-07)

Present: technical documentation (13 pp.) + solution sections docx;
4 slides PPTX (incl. Q3 backup); diagrams + draw.io; PostgreSQL
fixture (7 tables, but SOURCE/CLAIM complete with reliability, wording,
page_ref, target constraint), test data reusing Member 3's vase rows
plus claims 11–17, Q3/Q5/Q9/Q10, integrity checks; **21/21 tests
passed** on PostgreSQL 16 via `pgserver`; CHANGELOG documenting real
bugs (claim-12 NULL-start hiding a contradiction, `<=` handover false
positive, column-name clash `claimed_owner_id` vs `owner_party_id`).

Gaps: PostgreSQL only, by design ("matching the team's logical
model") — but Member 5's schema is T-SQL, so that assumption is exactly
what is unsettled. His fixture's period start/end FKs point at any
event of the same object, weaker than Members 3/5 (acquisition only).
Q3 cannot compare two current owners with no end year, and Q10 assumes
event dates live in the start range. Actual fixture results differ
from the plan document: **Q3 = 6 pairs (plan: 5), Q5 = 9 periods
(plan: 7), Q9 = 2 claims (plan: 3)**.

### Member 5 — database designer (M5-01…M5-07)

Present: `01_schema.sql` — the **only complete 17-table schema**, SQL
Server T-SQL (`dbo.`, NVARCHAR, filtered unique indexes), with
composite FKs enforcing subtype/type and same-object rules
(`claim.owner_party_id`, `ownership_period.owner_id`, period
start/end events FK to `acquisition(event_id, object_id)`);
`03_logical_model.md` (17 relations, PK/FK marked, differences from the
DBML explained); `02_normalization.md` (1NF/2NF/3NF review + both raw
forms worked UNF→3NF); `04_constraint_tests.sql` (8 must-fail inserts)
with saved output showing **8/8 PASS on SQL Server**; 5 slides
(PPTX + PDF) and a schema diagram image.

Gaps: no README, no solution-sections document (normalization and
logical model are .md only, not yet in the merged document), folder
name `digram/` and `outputs for constraint_tests/` are untidy (the plan
expects `outputs/constraint_tests.txt`), and the schema's dialect
contradicts the PostgreSQL assumption in Members 1/3/4's material.
His slide example for normalization is a generic bridge table, not one
of the two required raw forms, and the "2 FK / 5 CHECK / 1 UNIQUE" slide
wording describes only the 8 tested cases, not the schema's 34 FKs and
34 CHECKs. The DDL also cannot enforce event/party subtype totality,
evidence linking the same object, or "no FAMILY conservator" — this
package checks those four rules return 0 in verification. No sample
data or queries — correctly, that is Member 6's job, but it means the
schema had only ever run its own constraint tests.

### Member 6 — data & demo (M6-01…M6-06) — this package

Was: nothing in the repo. Now: integrated sample data + Q1–Q10/Q2b in
both dialects, saved outputs from an actual PostgreSQL run, problems
log, 2 demo slides + backup, run scripts, Arabic guide. Still open:
one executed run of the `sqlserver/` folder on a real SQL Server, and
problems-log entries from Members 1/3/4/5 in their own words.

## Integration gaps and contradictions

| # | Gap | Evidence | Impact / fix in this package |
|---|---|---|---|
| 1 | **Final DBMS never decided** | M1 DBML declares PostgreSQL; M5 schema is T-SQL; M2 SQLite; M3 PG+MariaDB; M4 PG only | Demo could fail on the wrong laptop. Fixed by shipping both dialects from one canonical source; team should still pick one for the submission text |
| 2 | Fixtures ≠ integrated database | Every member's SQL says "test fixture, not the team database" | Passing member tests proved parts, not the project. Fixed: one dataset on the 17-table schema, all queries re-run |
| 3 | Plan numbers ≠ executed numbers | Plan Q3=5/Q5=7/Q9=3 vs M4 actual 6/9/2 | Quoting the plan in discussion would be wrong. Fixed: only saved output quoted (integrated: Q3=6, Q5=3, Q9=2) |
| 4 | Member 2's data isolated + incompatible inserts | Statue/Mask story vs vase story; institution insert 3 values vs 4 columns; `WITH RECURSIVE` | Fixed: rows merged renumbered (objects 30–38), adapted to M5 column shapes, recursive CTE per dialect |
| 5 | Two "vases", opposite Q2 roles | M3/M4 vase must appear in Q2; M2 vase must not | Fixed: M2 vase kept as distinct `M2-VASE-1` negative case |
| 6 | Top-level README stale | Lists only Members 1/2/4; no run instructions, no dialect, no Member 6 | Team must update it when this package lands (suggested table in the Arabic guide / report) |
| 7 | No merged final solution document | Four docx section files, colliding numbering, M1 placeholders, M5 sections only in .md | Member 1 to assemble; insert ER image, fill citation, renumber once |
| 8 | Slide count vs plan | Plan: 6–8 slides total. Actual: M1 5 + M2 3 + M3 4 + M4 4 + M5 5 = 21, plus M6 2 = 23; M1 has no PPTX | Either cut hard to 8 or present ~15 min with 23 lean slides; get M1's PPTX or rebuild his slides |
| 9 | AI citation scope inconsistent | M1: AI "while planning"; M2: AI drafted sections/diagrams/queries | One honest team citation (Rule 3); this package's README has a draft |
| 10 | Event-totality guarantee lost | M3 fixture trigger; M5 schema has no equivalent | Decide: add trigger (dialect-specific) or document as known limit with integrity check |
| 11 | Cross-reviews not done | M2→M3 checklist unchecked; no sign-offs anywhere (T-03) | Schedule the ring; everyone must explain the whole model (5 marks) |
| 12 | Folder naming inconsistent | `member1/2/5` vs `Museum_Provenance_Member3/4`, `digram/` | Cosmetic; rename only if links are updated too |
| 13 | Q6 story detail | Vase confiscated **from Becker**, pendant from Kaufmann (M3 data) — easy to misquote as "from Kaufmann" for both | Integrated data keeps M3's version; slides/guide state it correctly |

## Checklist against the brief (tasks doc, section 8)

| Requirement | Status after this package |
|---|---|
| Difficult cases hidden in the story found (M1-03) | ✅ 18 cases documented; all present in sample data |
| E-R approach → normalized tables → database with test data → queries prove it | ✅ now actually integrated and executed (PostgreSQL); SQL Server run still to do |
| Every member can explain the whole model (T-03) | ⚠️ cross-review ring not evidenced; Arabic guide helps Member 6 only |
| Solution document: problem in own words (M1-01) | ✅ written |
| Client questions + assumptions (M1-02) | ✅ 16 questions |
| Entity definitions (M1-05) | ✅ written, not yet merged into one document |
| Relationships in two sentences (M1-05, M2-03, M3-04, M4-04) | ✅ written (22 relationships) |
| Design decisions + rejected alternatives (M1-06) | ✅ 11 decisions |
| Conceptual E-R diagram (M1-04) | ✅ both notations; image not yet embedded in docx |
| Logical model in relational notation, 3NF, PK/FK (M5-01) | ✅ `03_logical_model.md` |
| Normalization steps, ≥2 raw forms (M5-02/03) | ✅ provenance card + exhibition sheet |
| Runnable SQL DDL with keys/constraints (M5-04) | ✅ both dialects; PG executed, T-SQL executed by M5 (schema+tests) |
| Problems log ≥5 real problems (M6-04, T-02) | ⚠️ 5 real entries written; Members 1/3/4/5 slots still to fill in own words |
| Sample data ≥15 rows main tables + awkward cases (M6-01) | ✅ main tables 15–38 rows; subtype/link tables smaller by nature |
| ≥8 queries with results incl. required Q1/Q2/Q3 (M6-03) | ✅ Q1–Q10 + Q2b executed, results saved and documented |
| Code quality: clean SQL, keys/constraints, 3NF | ✅ named constraints; 8/8 constraint tests pass in both dialects' saved outputs |
| Correct functionality on test data | ✅ negative cases asserted in verification script |
| Features & completeness, extras | ✅ recursive fragments, touring loans, Q1P/Q2b extras exist in member folders; list them in the document (T-06) |
| Individual work / discussion (5 marks) | ⚠️ scripts exist per member; rehearsal (T-05) and surprise-change drill (T-04) not evidenced |
| Input/output & logging (M6-02) | ✅ run scripts + saved outputs |
| Report & documentation | ⚠️ pieces complete, merged document not assembled |
| Rule 1 client interview | ✅ |
| Rule 2 surprise change | ⚠️ drills written (M1 guide, M2 notes); team drill not evidenced |
| Rule 3 everything explained/cited | ⚠️ citations exist but inconsistent in scope; unify |

## Decisions the team must make

1. **Final DBMS for the submission and demo laptop** — the package
   works either way, but the solution document, slides and README must
   name one. If SSMS is on the demo laptop, run `sqlserver/` once and
   save the output before the discussion.
2. **Slide deck**: cut 23 slides to the planned 6–8, or keep them and
   rehearse to 15 minutes. Get an editable PPTX from Member 1.
3. **Merged solution document**: Member 1 assembles, embeds the ER
   diagram, fills the citation placeholder, renumbers sections once,
   and folds in Member 5's normalization/logical model and Member 6's
   queries documentation.
4. **Problems log**: Members 1/3/4/5 fill their slots in their own
   words (hints provided); do not submit invented entries.
5. **Event totality**: add a trigger per dialect, or document the
   limit and keep an integrity check that returns 0 rows.
6. **Cross-review + rehearsal + surprise-change drill** (T-03/04/05):
   schedule them; they protect the 5 individual marks.
7. **Top-level README**: add Members 3, 5, 6, the dialect decision and
   run instructions.
