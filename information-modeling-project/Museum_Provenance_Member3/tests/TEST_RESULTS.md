# Test cases and results

Executed on PostgreSQL 16 and MariaDB 10.11 against the test fixture (tests/run_tests.py). These are fixture results, not integration results. Gaps are written (from, to, difference, missing years). Ids ending in p test Q1P.

41 of 41 passed.

| ID | Input scenario | Expected | Actual | Status |
|---|---|---|---|---|
| Q1 | Team Q1 expected rows on base data | [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')] | PG: [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')] / MariaDB: [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')] | Pass |
| Q4 | Vase: one row per period, evidence-less periods kept | ['1', '2', '3', '4', '5', '6'] | PG: ['1', '2', '3', '4', '5', '6'] / MariaDB: ['1', '2', '3', '4', '5', '6'] | Pass |
| Q6 | Confiscations: object and source party | [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')] | PG: [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')] / MariaDB: [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')] | Pass |
| Q8 | Multiple conservators: events counted once (object, events, conservators) | [('CMC-1001', '3', '2')] | PG: [('CMC-1001', '3', '2')] / MariaDB: [('CMC-1001', '3', '2')] | Pass |
| QA | Parts at different institutions: object ids and part count | (['1', '4'], 6) | PG: (['1', '4'], 6) / MariaDB: (['1', '4'], 6) | Pass |
| QB | Contradictory pairs, same-year handover excluded | [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')] | PG: [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')] / MariaDB: [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')] | Pass |
| EV | Acquisition / loan / restoration rows present | [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']] | PG: [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']] / MariaDB: [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']] | Pass |
| T01 | No ownership periods [definite] | [(1933, 1945, 12, 13)] | PG: [(1933, 1945, 12, 13)] / MariaDB: [(1933, 1945, 12, 13)] | Pass |
| T02 | Adjacent periods [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T03 | Exactly 5 missing years (diff 6) [definite] | [(1935, 1941, 6, 5)] | PG: [(1935, 1941, 6, 5)] / MariaDB: [(1935, 1941, 6, 5)] | Pass |
| T04 | Boundary difference 5 (4 missing) [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T05 | 6 missing years (diff 7) [definite] | [(1934, 1941, 7, 6)] | PG: [(1934, 1941, 7, 6)] / MariaDB: [(1934, 1941, 7, 6)] | Pass |
| T06 | Long period covers a short one [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T07 | Multiple overlaps, then a gap [definite] | [(1938, 1945, 7, 6)] | PG: [(1938, 1945, 7, 6)] / MariaDB: [(1938, 1945, 7, 6)] | Pass |
| T08 | Unknown start [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T09 | Unknown end, not ongoing [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T10 | Uncertain date ranges [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T11 | Ongoing ownership [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T12 | All dates unknown [definite] | [] | PG: [] / MariaDB: [] | Pass |
| T01p | No ownership periods [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T02p | Adjacent periods [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T03p | Exactly 5 missing years (diff 6) [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T04p | Boundary difference 5 (4 missing) [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T05p | 6 missing years (diff 7) [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T06p | Long period covers a short one [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T07p | Multiple overlaps, then a gap [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T08p | Unknown start [possible] | [(1933, 1945, 12, 13)] | PG: [(1933, 1945, 12, 13)] / MariaDB: [(1933, 1945, 12, 13)] | Pass |
| T09p | Unknown end, not ongoing [possible] | [(1933, 1945, 12, 13)] | PG: [(1933, 1945, 12, 13)] / MariaDB: [(1933, 1945, 12, 13)] | Pass |
| T10p | Uncertain date ranges [possible] | [(1935, 1943, 8, 7)] | PG: [(1935, 1943, 8, 7)] / MariaDB: [(1935, 1943, 8, 7)] | Pass |
| T11p | Ongoing ownership [possible] | [] | PG: [] / MariaDB: [] | Pass |
| T12p | All dates unknown [possible] | [(1933, 1945, 12, 13)] | PG: [(1933, 1945, 12, 13)] / MariaDB: [(1933, 1945, 12, 13)] | Pass |
| N01 | LOAN as start event | rejected | PG: rejected / MariaDB: rejected | Pass |
| N02 | RESTORATION as end event | rejected | PG: rejected / MariaDB: rejected | Pass |
| N03 | Acquisition row for a LOAN event | rejected | PG: rejected / MariaDB: rejected | Pass |
| N04 | Second, conflicting subtype row | rejected | PG: rejected / MariaDB: rejected | Pass |
| N05 | Start event of another object | rejected | PG: rejected / MariaDB: rejected | Pass |
| N06 | Ongoing period with an end year | rejected | PG: rejected / MariaDB: rejected | Pass |
| N07 | start_from later than start_to | rejected | PG: rejected / MariaDB: rejected | Pass |
| N08 | Period ends before it starts | rejected | PG: rejected / MariaDB: rejected | Pass |
| N09 | RESTORATION event with no subtype row | rejected (MariaDB N09: detected by C1) | PG: rejected / MariaDB: detected by check C1 | Pass |
| N10 | PERSON row for an institution | rejected | PG: rejected / MariaDB: rejected | Pass |
