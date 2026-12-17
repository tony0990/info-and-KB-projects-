# Test cases and results

Executed on Microsoft SQL Server 2022 (RTM-GDR) (KB5136059) - 16.0.1230.4 (X64) against the test fixture (tests/run_tests.py). These are fixture results, not integration results. Gaps are written (from, to, difference, missing years). Ids ending in p test Q1P.

42 of 42 passed.

| ID | Input scenario | Expected | Actual (SQL Server) | Status |
|---|---|---|---|---|
| Q1 | Team Q1 expected rows on base data | [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')] | [('CMC-1009', '12'), ('CMC-1006', '12'), ('CMC-1002', '7'), ('CMC-1001', '6')] | Pass |
| Q4 | Vase: one row per period, evidence-less periods kept | ['1', '2', '3', '4', '5', '6'] | ['1', '2', '3', '4', '5', '6'] | Pass |
| Q6 | Confiscations: object and source party | [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')] | [('CMC-1001', 'Becker'), ('CMC-1008', 'Ludwig Kaufmann')] | Pass |
| Q8 | Multiple conservators: events counted once (object, events, conservators) | [('CMC-1001', '3', '2')] | [('CMC-1001', '3', '2')] | Pass |
| QA | Parts at different institutions: object ids and part count | (['1', '4'], 6) | (['1', '4'], 6) | Pass |
| QB | Contradictory pairs, same-year handover excluded | [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')] | [('1', '2'), ('2', '3'), ('2', '4'), ('5', '6'), ('7', '8')] | Pass |
| EV | Acquisition / loan / restoration rows present | [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']] | [['ACQUISITION', '3'], ['LOAN', '1'], ['RESTORATION', '4']] | Pass |
| T01 | No ownership periods [definite] | [(1933, 1945, 12, 13)] | [(1933, 1945, 12, 13)] | Pass |
| T02 | Adjacent periods [definite] | [] | [] | Pass |
| T03 | Exactly 5 missing years (diff 6) [definite] | [(1935, 1941, 6, 5)] | [(1935, 1941, 6, 5)] | Pass |
| T04 | Boundary difference 5 (4 missing) [definite] | [] | [] | Pass |
| T05 | 6 missing years (diff 7) [definite] | [(1934, 1941, 7, 6)] | [(1934, 1941, 7, 6)] | Pass |
| T06 | Long period covers a short one [definite] | [] | [] | Pass |
| T07 | Multiple overlaps, then a gap [definite] | [(1938, 1945, 7, 6)] | [(1938, 1945, 7, 6)] | Pass |
| T08 | Unknown start [definite] | [] | [] | Pass |
| T09 | Unknown end, not ongoing [definite] | [] | [] | Pass |
| T10 | Uncertain date ranges [definite] | [] | [] | Pass |
| T11 | Ongoing ownership [definite] | [] | [] | Pass |
| T12 | All dates unknown [definite] | [] | [] | Pass |
| T01p | No ownership periods [possible] | [] | [] | Pass |
| T02p | Adjacent periods [possible] | [] | [] | Pass |
| T03p | Exactly 5 missing years (diff 6) [possible] | [] | [] | Pass |
| T04p | Boundary difference 5 (4 missing) [possible] | [] | [] | Pass |
| T05p | 6 missing years (diff 7) [possible] | [] | [] | Pass |
| T06p | Long period covers a short one [possible] | [] | [] | Pass |
| T07p | Multiple overlaps, then a gap [possible] | [] | [] | Pass |
| T08p | Unknown start [possible] | [(1933, 1945, 12, 13)] | [(1933, 1945, 12, 13)] | Pass |
| T09p | Unknown end, not ongoing [possible] | [(1933, 1945, 12, 13)] | [(1933, 1945, 12, 13)] | Pass |
| T10p | Uncertain date ranges [possible] | [(1935, 1943, 8, 7)] | [(1935, 1943, 8, 7)] | Pass |
| T11p | Ongoing ownership [possible] | [] | [] | Pass |
| T12p | All dates unknown [possible] | [(1933, 1945, 12, 13)] | [(1933, 1945, 12, 13)] | Pass |
| N01 | LOAN as start event | rejected | rejected | Pass |
| N02 | RESTORATION as end event | rejected | rejected | Pass |
| N03 | Acquisition row for a LOAN event | rejected | rejected | Pass |
| N04 | Second, conflicting subtype row | rejected | rejected | Pass |
| N05 | Start event of another object | rejected | rejected | Pass |
| N06 | Ongoing period with an end year | rejected | rejected | Pass |
| N07 | start_from later than start_to | rejected | rejected | Pass |
| N08 | Period ends before it starts | rejected | rejected | Pass |
| N09 | RESTORATION event with no subtype row | detected by check C1 | detected by check C1 | Pass |
| N10 | PERSON row for an institution | rejected | rejected | Pass |
| N11 | Delete the subtype row of an existing event | rejected | rejected | Pass |
