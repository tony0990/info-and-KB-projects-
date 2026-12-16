# Member 4 test cases and results

Executed on PostgreSQL 16 against the Member 4 test fixture (`tests/run_tests.py`,
throwaway database). These are fixture results, not integration results
on the team database. PostgreSQL only, matching the team's logical model.

**21 of 21 passed.**

| ID | Scenario | Expected | Actual | Status |
|---|---|---|---|---|
| Q3 | Contradicting pairs (claim_a, claim_b) | [(1, 2), (2, 3), (2, 4), (5, 6), (5, 12), (7, 8)] | [(1, 2), (2, 3), (2, 4), (5, 6), (5, 12), (7, 8)] | Pass |
| Q3-N1 | Same-year handover (claims 9/10, plate 1936) excluded | absent | absent | Pass |
| Q3-N2 | Claim 11 (until about 1920) excluded; claim 12 (until 1930) paired with claim 5 | 11 absent, (5, 12) present | 11 absent, (5, 12) present | Pass |
| Q3-N3 | Same-owner claims 1/4 not paired | absent | absent | Pass |
| Q5 | Weak periods: 3 and 5 POSSIBLE-only, the rest have no evidence | [3, 5, 6, 8, 9, 10, 11, 16, 17] | [3, 5, 6, 8, 9, 10, 11, 16, 17] | Pass |
| Q9 | Contradicting claims ordered MEDIUM before LOW | [(2, 'MEDIUM'), (12, 'LOW')] | [(2, 'MEDIUM'), (12, 'LOW')] | Pass |
| Q10 | Vase sale 1935 vs 1937 reported | [(14, 15)] | [(14, 15)] | Pass |
| Q10-N1 | Overlapping range claim 16 (1935-1937) excluded | absent | absent | Pass |
| INT | Integrity checks C1-C5 (6 statements) return 0 rows | all zero | all zero | Pass |
| N01 | OWNERSHIP claim with an event_id as well | rejected | rejected | Pass |
| N02 | EVENT claim with an owner as well | rejected | rejected | Pass |
| N03 | OWNERSHIP claim with no owner | rejected | rejected | Pass |
| N04 | Confidence outside the 4-level scale | rejected | rejected | Pass |
| N05 | Reliability outside HIGH/MEDIUM/LOW | rejected | rejected | Pass |
| N06 | Inverted claim start range (start_from > start_to) | rejected | rejected | Pass |
| N07 | Impossible core (start_to > end_from) | rejected | rejected | Pass |
| N08 | EVENT claim dating an event of a different object | rejected | rejected | Pass |
| N09 | Duplicate period_evidence row | rejected | rejected | Pass |
| N10 | Evidence stance outside SUPPORTS/CONTRADICTS | rejected | rejected | Pass |
| N11 | Claim from a source that does not exist | rejected | rejected | Pass |
| N12 | Ongoing period with an end year | rejected | rejected | Pass |

Negative cases matter as much as positive ones: the same-year handover (Q3-N1),
claim 11 (Q3-N2), the same-owner pair (Q3-N3) and the overlapping
date range (Q10-N1) must NOT appear, and they do not.
Raw query output is saved in `query_output_postgresql.txt`.
