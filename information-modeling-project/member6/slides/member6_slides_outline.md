# Member 6 slides — demo (presentation parts 7 and 8, ~3–4 minutes)

The team deck plan is 6–8 slides total. Members 1–5 already have
5 + 3 + 4 + 4 + 5 = 21 slides between them, so Member 6 adds **2 slides**
and spends the time on the live demo instead of more slides. If the team
insists on 6–8 total, everyone else must cut — see REVIEW.md.

## Slide 1 — "The database proves itself" (part 7, live demo)

On screen (keep it almost empty; the terminal is the slide):

- 17 tables · 33 objects · 38 claims · 26 ownership periods
- Q1 gaps · Q2 fragments · Q3 contradictions
- "Watch what does **not** appear."

Speaker script (~2.5 minutes, while running the scripts):

> "I am Member 6, data and demo. Everything you saw is one database:
> 17 tables, and the sample data is one coherent story — the Bronze
> vase — plus the awkward cases each member designed. I will run the
> three required queries live.
>
> Q1 asks for ownership gaps over five years between 1933 and 1945.
> Four objects come back: the drawing and the helmet at twelve years,
> the panel at seven, the vase at six. Notice the gold pendant is
> **not** here: its Kaufmann and Reich periods overlap, so there is no
> definite gap. A naive query would invent one; ours tracks the
> furthest year covered so far.
>
> Q2 asks whose parts are held by different institutions. The vase has
> five parts at three institutions, the chest two parts at two, the
> statue four parts at three — including an eye that is part of the
> head, found by the recursive walk. The silver bowl is absent because
> all its parts are in one place, and parts with unknown holder are
> listed but never counted as another institution.
>
> Q3 asks for claims that contradict each other. Six pairs. The
> ceramic plate is absent: Becker until 1936, the museum from 1936 is
> a handover, not a contradiction, because the overlap test is strict.
> And claim 12, 'the panel stayed with us until 1930', is caught even
> though its start year is unknown.
>
> The full run — all ten queries, row counts and the negative-case
> checks — is saved in outputs/query_results.txt, from a real run on
> SQL Server, our one common database."

Demo checklist before entering the room:

- [ ] Database created and loaded (01 → 02) on the demo laptop
- [ ] `03_queries.sql` open, Q1/Q2/Q3 easy to reach
- [ ] `outputs/query_results.txt` open as backup if the laptop fails
- [ ] One full run on the demo laptop's SQL Server
      (`python verification/run_sqlserver.py` → ALL 30 CHECKS PASSED)
- [ ] Constraint tests ready if asked (8 PASS lines)

## Slide 2 — "Two problems we actually hit" (part 8, with Member 1)

On screen:

- **Four dialects, no integration.** Fixtures passed; nothing ran
  together. → One dataset, one DBMS (SQL Server), generated from a single source.
- **Plan numbers ≠ executed numbers.** Q3 was 6 pairs, not 5.
  → Only saved output is quoted.

Speaker script (~1 minute):

> "Two problems from our log. First, every member tested on a different
> database — SQL Server, PostgreSQL, MariaDB, SQLite — so each part
> passed alone and nothing ran together. We fixed it by merging into
> one dataset from a single source and converting every script to SQL
> Server, our one common database. Second, the
> numbers in our plan document were stale: Q3 returns six contradicting
> pairs, not five, because fixing a NULL-start bug revealed a real
> contradiction. Since then we only quote numbers from saved output.
> The lesson of both: a part passing its own tests is not the project
> working."

## Backup slide (only if asked) — expected results table

| Query | Rows | Must NOT appear |
|---|---|---|
| Q1 | 4 | gold pendant (overlap), marble head (continuous) |
| Q2 | 3 | silver bowl, Member 2 vase (one place) |
| Q3 | 6 | plate handover 1936, same-owner claims |
| Q7 | vase 4/6, mask 2/3 | never-loaned tablet stays 0/0 |
| Q10 | 1 | overlapping range claim 16 |
