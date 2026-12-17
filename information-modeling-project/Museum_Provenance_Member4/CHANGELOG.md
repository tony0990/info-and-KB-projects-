# Changelog - problems found and fixed while building Member 4's part

| Problem | Why it matters | Correction |
|---|---|---|
| Reliability and confidence were easy to merge into one "trust" value. | Q5 filters by claim confidence, Q9 orders by source reliability; merging breaks both. | Reliability (HIGH/MEDIUM/LOW) lives on SOURCE, confidence (CERTAIN..DOUBTFUL) on CLAIM, with the distinction written into the documentation and Q&A. |
| The owner column had two names in team material: `claimed_owner_id` in the explanation guide, `owner_party_id` in Anthony's logical model. | Queries written against the wrong name fail on the team schema. | Followed Anthony's logical model (`owner_party_id`) everywhere and noted that `ownership_period.owner_id` is the same party role in another table. |
| A claim could name an owner and date an event at the same time, or neither. | Nobody could tell what the statement asserts. | `chk_claim_target`: exactly one target, chosen by claim_type. Negative tests N01-N03 prove it. |
| An EVENT claim could date an event belonging to a different object. | A claim about the vase could date the panel's acquisition and Q10 would mix objects. | Composite FK `(event_id, object_id)` to `event(event_id, object_id)`. Negative test N08. |
| Same-year handover looked like a contradiction with `<=`. | "Hartmann until 1936, Becker from 1936" is a normal sale, not a disagreement. | Q3 overlaps definite cores with strict `<`. The plate claims 9/10 are the negative test. |
| A claim with an unknown start (Weber family, until about 1920) has no definite core. | Treating unknown as "since forever" makes it contradict every later claim. | Compare on the year that is known: COALESCE falls back from the unknown bound to the known year, so "until 1930" still proves ownership in 1930. |
| Q3 missed a real contradiction: claim 12 (Weber panel, until 1930, start unknown) against claim 5 (Kaufmann, 1920-1938). | The NULL start made the overlap comparison NULL, so a genuine disagreement was silently dropped - while Q9 already flagged claim 12. | COALESCE on both overlap conditions and on overlap_from/overlap_to, as in the team guide's Q3. Q3 now returns 6 pairs including (5,12); the same-year handover stays excluded by strict `<`. |
| Reduced test fixtures (source = id + title only) cannot run Q9 or Q10. | Q9 needs source reliability; Q10 needs EVENT claims. Passing tests on such a fixture would prove nothing about those queries. | Built a complete Member 4 fixture: full SOURCE and CLAIM, 17 claims incl. EVENT claims, evidence links, and near-miss rows for every query. |
| Evidence could link a claim to a period of a different object. | No single-table CHECK can see both objects. | Integrity check C1 in `07_integrity_checks.sql` (must return 0 rows), alongside target/range/scale checks. |
| Overlapping date ranges looked like disagreement in Q10. | "1935" and "1935-1937" can both be true; reporting them cries wolf. | Q10 reports only disjoint ranges. Claim 16 is the negative test. |

Evidence: `tests/run_tests.py` on SQL Server 2022, 21 of 21 passed, including the
negative cases above (first run on PostgreSQL 16, also 21 of 21).

| The team used several SQL dialects (SQL Server, PostgreSQL, MariaDB, SQLite). | One common DBMS is needed for the demo and the final package. | All scripts converted to SQL Server T-SQL: `[source]`/`[event]` quoted, BOOLEAN -> BIT, GREATEST/LEAST -> CASE (works on SQL Server 2016+), UNIQUE on nullable columns -> filtered unique indexes (SQL Server allows only one NULL in a UNIQUE constraint). Re-run: 21 of 21 passed. |

## Alignment with Members 1-3

- Test data now reuses Member 3's rows (same vase owners and periods, claims 1-10). Claim 4 alone differs:
  1937-1938 instead of 1935-1937, so the Kaufmann letter does not contradict its own 1937 sale date.
- Entity definitions follow Member 1's wording.
- 3NF note records the event_id -> object_id dependency that Member 3 pointed out.
- Crow's Foot diagram redrawn without foreign keys; Chen diagram lines and "must" lines fixed.
- Known limit recorded: Q3 cannot compare two current owners who started in different years (neither has an end year).

