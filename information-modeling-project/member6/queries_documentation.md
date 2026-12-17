# Queries documentation (M6-03)

Every query with its question, its SQL Server (T-SQL) code from `03_queries.sql`, the result from the actual SQL Server 2022 run saved in `outputs/query_results.txt` (produced by `verification/run_sqlserver.py`), and one sentence on why the result is correct.


## Q1 — Objects with an ownership gap of more than 5 years between 1933 and 1945 (REQUIRED, Member 3)

```sql
WITH whole_object AS (
    SELECT object_id, accession_no, title FROM dbo.museum_object
    WHERE parent_object_id IS NULL
),
spans AS (
    SELECT object_id, COALESCE(start_from, -9999) AS lo,
           CASE WHEN is_ongoing = 1 THEN 9999
                ELSE COALESCE(end_to, 9999) END AS hi
    FROM dbo.ownership_period
    UNION ALL SELECT object_id, 1932, 1932 FROM whole_object
    UNION ALL SELECT object_id, 1946, 1946 FROM whole_object
),
covered AS (
    SELECT object_id, lo,
           MAX(hi) OVER (PARTITION BY object_id ORDER BY lo, hi
                         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
               AS covered_until
    FROM spans
),
gaps AS (
    SELECT object_id,
           CASE WHEN covered_until > 1933 THEN covered_until ELSE 1933 END
               AS gap_from,
           CASE WHEN lo < 1945 THEN lo ELSE 1945 END AS gap_to,
           (CASE WHEN lo - 1 < 1945 THEN lo - 1 ELSE 1945 END)
             - (CASE WHEN covered_until + 1 > 1933
                     THEN covered_until + 1 ELSE 1933 END) + 1
               AS missing_years
    FROM covered
    WHERE covered_until IS NOT NULL
)
SELECT w.accession_no, w.title, g.gap_from, g.gap_to,
       g.gap_to - g.gap_from AS gap_years, g.missing_years,
       CASE
         WHEN NOT EXISTS (SELECT 1 FROM dbo.ownership_period p
                          WHERE p.object_id = g.object_id)
           THEN 'NO_PERIODS'
         WHEN NOT EXISTS (SELECT 1 FROM dbo.ownership_period p
                          WHERE p.object_id = g.object_id
                            AND COALESCE(p.end_to, p.end_from, p.start_to)
                                <= g.gap_from)
           THEN 'BEFORE_FIRST'
         WHEN NOT EXISTS (SELECT 1 FROM dbo.ownership_period p
                          WHERE p.object_id = g.object_id
                            AND COALESCE(p.start_from, p.start_to, p.end_from)
                                >= g.gap_to)
           THEN 'AFTER_LAST'
         ELSE 'INTERNAL'
       END AS gap_position,
       'DEFINITE' AS gap_status
FROM gaps g
JOIN whole_object w ON w.object_id = g.object_id
WHERE g.gap_to - g.gap_from > 5
ORDER BY gap_years DESC, w.accession_no DESC;
```

Result:

```
accession_no | title                    | gap_from | gap_to | gap_years | missing_years | gap_position | gap_status
-------------+--------------------------+----------+--------+-----------+---------------+--------------+-----------
CMC-1009     | Ink drawing of a harbour | 1933     | 1945   | 12        | 13            | BEFORE_FIRST | DEFINITE  
CMC-1006     | Bronze helmet            | 1933     | 1945   | 12        | 13            | NO_PERIODS   | DEFINITE  
CMC-1002     | Carved ivory panel       | 1938     | 1945   | 7         | 7             | INTERNAL     | DEFINITE  
CMC-1001     | Bronze vase              | 1939     | 1945   | 6         | 6             | INTERNAL     | DEFINITE  
(4 rows)
```

**Why this is correct:** Four objects have a definite gap over 5 years in 1933-1945: the drawing and helmet (12), the panel (7) and the vase (6). The gold pendant is correctly absent because its overlapping Kaufmann/Reich periods cover the window, which the running MAX handles.


## Q2 — Objects whose parts are held by different institutions (REQUIRED, Member 2)

```sql
WITH part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id,
           child.holder_id
    FROM dbo.museum_object root
    JOIN dbo.museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN dbo.museum_object child ON child.parent_object_id = pt.part_id
)
SELECT root.accession_no, root.title,
       COUNT(*) AS number_of_parts,
       COUNT(DISTINCT pt.holder_id) AS institutions_holding_parts
FROM part_tree pt
JOIN dbo.museum_object root ON root.object_id = pt.root_id
GROUP BY root.object_id, root.accession_no, root.title
HAVING COUNT(DISTINCT pt.holder_id) > 1
ORDER BY root.accession_no;
```

Result:

```
accession_no | title                | number_of_parts | institutions_holding_parts
-------------+----------------------+-----------------+---------------------------
CMC-1001     | Bronze vase          | 5               | 3                         
CMC-1004     | Painted wooden chest | 2               | 2                         
STATUE-1     | Statue               | 4               | 3                         
(3 rows)
```

**Why this is correct:** The vase (5 parts, 3 institutions), chest (2 parts, 2) and statue (4 parts, 3) are split across institutions; the silver bowl and Member 2 vase are correctly absent because all their known parts sit in one place.


## Q2b — Detail list: every part of each Q2 object with its holder (Member 2)

```sql
WITH part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id,
           child.holder_id
    FROM dbo.museum_object root
    JOIN dbo.museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN dbo.museum_object child ON child.parent_object_id = pt.part_id
),
qualified_roots AS (
    SELECT root_id FROM part_tree
    GROUP BY root_id
    HAVING COUNT(DISTINCT holder_id) > 1
)
SELECT root.accession_no AS root_accession_no, root.title AS root_title,
       part.accession_no AS part_accession_no, part.title AS part_title,
       holder_party.name AS holder_name
FROM part_tree pt
JOIN qualified_roots qr ON qr.root_id = pt.root_id
JOIN dbo.museum_object root ON root.object_id = pt.root_id
JOIN dbo.museum_object part ON part.object_id = pt.part_id
LEFT JOIN dbo.party holder_party ON holder_party.party_id = pt.holder_id
ORDER BY root.accession_no, part.object_id;
```

Result:

```
root_accession_no | root_title           | part_accession_no | part_title                 | holder_name        
------------------+----------------------+-------------------+----------------------------+--------------------
CMC-1001          | Bronze vase          | CMC-1001-F1       | Vase handle                | City Museum        
CMC-1001          | Bronze vase          | CMC-1001-F2       | Vase lid                   | British Museum     
CMC-1001          | Bronze vase          | CMC-1001-F3       | Vase base                  | Louvre Museum      
CMC-1001          | Bronze vase          | NULL              | Base sherd, holder unknown | NULL               
CMC-1001          | Bronze vase          | CMC-1001-F4       | Vase rim                   | British Museum     
CMC-1004          | Painted wooden chest | CMC-1004-F1       | Chest lid                  | City Museum        
CMC-1004          | Painted wooden chest | CMC-1004-F2       | Chest panel                | Metropolitan Museum
STATUE-1          | Statue               | STATUE-BODY       | Statue body                | Institution A      
STATUE-1          | Statue               | STATUE-HEAD       | Statue head                | Institution B      
STATUE-1          | Statue               | STATUE-EYE        | Statue eye                 | Institution C      
STATUE-1          | Statue               | NULL              | Statue arm                 | NULL               
(11 rows)
```

**Why this is correct:** Eleven parts are listed, including the base sherd and statue arm whose holders are unknown (NULL) and therefore not counted as another institution.


## Q3 — Pairs of claims that contradict each other about the owner in the same period (REQUIRED, Member 4)

```sql
SELECT o.accession_no,
       a.claim_id AS claim_a, pa.name AS owner_a,
       sa.title AS source_a, a.confidence AS confidence_a,
       b.claim_id AS claim_b, pb.name AS owner_b,
       sb.title AS source_b, b.confidence AS confidence_b,
       CASE WHEN COALESCE(a.start_to, a.end_from)
                 > COALESCE(b.start_to, b.end_from)
            THEN COALESCE(a.start_to, a.end_from)
            ELSE COALESCE(b.start_to, b.end_from) END AS overlap_from,
       CASE WHEN COALESCE(a.end_from, a.start_to)
                 < COALESCE(b.end_from, b.start_to)
            THEN COALESCE(a.end_from, a.start_to)
            ELSE COALESCE(b.end_from, b.start_to) END AS overlap_to
FROM dbo.claim a
JOIN dbo.claim b
  ON b.object_id = a.object_id
 AND a.claim_id < b.claim_id
 AND a.owner_party_id <> b.owner_party_id
 AND COALESCE(a.start_to, a.end_from) < COALESCE(b.end_from, b.start_to)
 AND COALESCE(b.start_to, b.end_from) < COALESCE(a.end_from, a.start_to)
JOIN dbo.museum_object o ON o.object_id = a.object_id
JOIN dbo.party pa ON pa.party_id = a.owner_party_id
JOIN dbo.party pb ON pb.party_id = b.owner_party_id
JOIN dbo.[source] sa ON sa.source_id = a.source_id
JOIN dbo.[source] sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'OWNERSHIP'
  AND b.claim_type = 'OWNERSHIP'
ORDER BY o.accession_no, a.claim_id, b.claim_id;
```

Result:

```
accession_no | claim_a | owner_a         | source_a             | confidence_a | claim_b | owner_b         | source_b                  | confidence_b | overlap_from | overlap_to
-------------+---------+-----------------+----------------------+--------------+---------+-----------------+---------------------------+--------------+--------------+-----------
CMC-1001     | 1       | Ludwig Kaufmann | Lepke sale catalogue | PROBABLE     | 2       | Hans Becker     | Kaufmann letter           | POSSIBLE     | 1936         | 1938      
CMC-1001     | 2       | Hans Becker     | Kaufmann letter      | POSSIBLE     | 3       | German Reich    | State inventory           | CERTAIN      | 1938         | 1939      
CMC-1001     | 2       | Hans Becker     | Kaufmann letter      | POSSIBLE     | 4       | Ludwig Kaufmann | Kaufmann letter           | DOUBTFUL     | 1937         | 1938      
CMC-1002     | 5       | Ludwig Kaufmann | Lepke sale catalogue | PROBABLE     | 6       | Hans Becker     | Kaufmann letter           | POSSIBLE     | 1930         | 1935      
CMC-1002     | 5       | Ludwig Kaufmann | Lepke sale catalogue | PROBABLE     | 12      | Weber family    | Anna Weber oral interview | DOUBTFUL     | 1930         | 1930      
CMC-1008     | 7       | Ludwig Kaufmann | Kaufmann letter      | PROBABLE     | 8       | German Reich    | State inventory           | CERTAIN      | 1938         | 1940      
(6 rows)
```

**Why this is correct:** Six contradicting pairs are found, including claim 12 ('until 1930') against claim 5; the ceramic plate same-year handover (claims 9/10, 1936) is correctly absent because the overlap test is strict.


## Q4 — Full provenance of the Bronze vase with supporting and contradicting claims (Member 3)

```sql
SELECT p.period_id, o.name AS owner, p.start_from, p.start_to,
       p.end_from, p.end_to, p.is_ongoing, p.certainty,
       STRING_AGG(CASE WHEN pe.stance = 'SUPPORTS' THEN CONCAT('#', CAST(c.claim_id AS VARCHAR(10)), ' ', s.title, ' (', c.confidence, ')') END, '; ') WITHIN GROUP (ORDER BY c.claim_id) AS supported_by,
       STRING_AGG(CASE WHEN pe.stance = 'CONTRADICTS' THEN CONCAT('#', CAST(c.claim_id AS VARCHAR(10)), ' ', s.title, ' (', c.confidence, ')') END, '; ') WITHIN GROUP (ORDER BY c.claim_id) AS contradicted_by
FROM dbo.museum_object m
JOIN dbo.ownership_period p ON p.object_id = m.object_id
JOIN dbo.party o ON o.party_id = p.owner_id
LEFT JOIN dbo.period_evidence pe ON pe.period_id = p.period_id
LEFT JOIN dbo.claim c ON c.claim_id = pe.claim_id
LEFT JOIN dbo.[source] s ON s.source_id = c.source_id
WHERE m.accession_no = 'CMC-1001'
GROUP BY p.period_id, o.name, p.start_from, p.start_to, p.end_from,
         p.end_to, p.is_ongoing, p.certainty
ORDER BY COALESCE(p.start_from, p.start_to, p.end_from, p.end_to),
         p.period_id;
```

Result:

```
period_id | owner            | start_from | start_to | end_from | end_to | is_ongoing | certainty | supported_by                                                                           | contradicted_by              
----------+------------------+------------+----------+----------+--------+------------+-----------+----------------------------------------------------------------------------------------+------------------------------
1         | Weber family     | NULL       | NULL     | 1915     | 1925   | 0          | PROBABLE  | #11 Weber inventory (CERTAIN)                                                          | NULL                         
2         | Ludwig Kaufmann  | 1935       | 1937     | 1937     | 1937   | 0          | POSSIBLE  | #1 Lepke sale catalogue (PROBABLE)                                                     | #2 Kaufmann letter (POSSIBLE)
3         | Hans Becker      | 1937       | 1937     | 1938     | 1938   | 0          | PROBABLE  | #2 Kaufmann letter (POSSIBLE)                                                          | NULL                         
4         | German Reich     | 1938       | 1938     | 1939     | 1939   | 0          | CERTAIN   | #3 State inventory (CERTAIN)                                                           | NULL                         
5         | Galerie Hartmann | 1952       | 1952     | 1960     | 1960   | 0          | DOUBTFUL  | #13 Anna Weber oral interview (POSSIBLE); #35 Galerie Hartmann invoice copy (POSSIBLE) | NULL                         
6         | City Museum      | 1960       | 1960     | NULL     | NULL   | 1          | CERTAIN   | #18 City Museum accession register (CERTAIN)                                           | NULL                         
(6 rows)
```

**Why this is correct:** The vase has six ownership periods from the Weber family to City Museum; period 2 (Kaufmann) is both supported by claim 1 and contradicted by claim 2, exactly the uncertainty the model is built to keep visible.


## Q5 — Weakly documented periods: no CERTAIN or PROBABLE supporting claim (Member 4)

```sql
SELECT p.period_id, o.accession_no, o.title, owner.name AS owner,
       p.start_from, p.start_to, p.end_from, p.end_to,
       p.is_ongoing, p.certainty
FROM dbo.ownership_period p
JOIN dbo.museum_object o ON o.object_id = p.object_id
JOIN dbo.party owner ON owner.party_id = p.owner_id
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.period_evidence pe
    JOIN dbo.claim c ON c.claim_id = pe.claim_id
    WHERE pe.period_id = p.period_id
      AND pe.stance = 'SUPPORTS'
      AND c.confidence IN ('CERTAIN', 'PROBABLE')
)
ORDER BY p.period_id;
```

Result:

```
period_id | accession_no | title                    | owner            | start_from | start_to | end_from | end_to | is_ongoing | certainty
----------+--------------+--------------------------+------------------+------------+----------+----------+--------+------------+----------
3         | CMC-1001     | Bronze vase              | Hans Becker      | 1937       | 1937     | 1938     | 1938   | 0          | PROBABLE 
5         | CMC-1001     | Bronze vase              | Galerie Hartmann | 1952       | 1952     | 1960     | 1960   | 0          | DOUBTFUL 
17        | CMC-1009     | Ink drawing of a harbour | Anna Weber       | 1946       | 1946     | NULL     | NULL   | 1          | PROBABLE 
(3 rows)
```

**Why this is correct:** Three periods rest only on POSSIBLE support: Becker (period 3), Galerie Hartmann (period 5) and Anna Weber's drawing (period 17); every other period has CERTAIN or PROBABLE evidence.


## Q6 — Confiscated objects: taken from whom, and who holds them now (Member 3)

```sql
SELECT m.accession_no, m.title, e.year_from, e.year_to,
       COALESCE(f.name, '(unknown)') AS taken_from,
       t.name AS taken_by,
       COALESCE(h.name, '(unknown)') AS current_holder
FROM dbo.acquisition a
JOIN dbo.[event] e ON e.event_id = a.event_id
JOIN dbo.museum_object m ON m.object_id = e.object_id
JOIN dbo.party t ON t.party_id = a.to_party_id
LEFT JOIN dbo.party f ON f.party_id = a.from_party_id
LEFT JOIN dbo.party h ON h.party_id = m.holder_id
WHERE a.method = 'CONFISCATION'
ORDER BY m.accession_no, e.year_from;
```

Result:

```
accession_no | title        | year_from | year_to | taken_from      | taken_by     | current_holder
-------------+--------------+-----------+---------+-----------------+--------------+---------------
CMC-1001     | Bronze vase  | 1938      | 1938    | Hans Becker     | German Reich | City Museum   
CMC-1008     | Gold pendant | 1938      | 1938    | Ludwig Kaufmann | German Reich | City Museum   
(2 rows)
```

**Why this is correct:** Both confiscations were in 1938 by the German Reich: the vase from Becker and the pendant from Kaufmann; both are held by City Museum today (holder is custody, not ownership).


## Q7 — Loans and distinct exhibitions per object (Member 2)

```sql
SELECT o.accession_no, o.title,
       COUNT(DISTINCT l.event_id) AS loan_count,
       COUNT(DISTINCT le.exhibition_id) AS exhibition_count
FROM dbo.museum_object o
LEFT JOIN dbo.[event] e ON e.object_id = o.object_id AND e.event_type = 'LOAN'
LEFT JOIN dbo.loan l ON l.event_id = e.event_id
LEFT JOIN dbo.loan_exhibition le ON le.loan_event_id = l.event_id
GROUP BY o.object_id, o.accession_no, o.title
ORDER BY o.object_id;
```

Result:

```
accession_no | title                      | loan_count | exhibition_count
-------------+----------------------------+------------+-----------------
CMC-1001     | Bronze vase                | 4          | 6               
CMC-1002     | Carved ivory panel         | 1          | 1               
CMC-1003     | Marble head                | 0          | 0               
CMC-1004     | Painted wooden chest       | 1          | 1               
CMC-1005     | Silver bowl                | 1          | 1               
CMC-1006     | Bronze helmet              | 0          | 0               
CMC-1007     | Ceramic plate              | 0          | 0               
CMC-1008     | Gold pendant               | 1          | 1               
CMC-1009     | Ink drawing of a harbour   | 1          | 1               
CMC-1001-F1  | Vase handle                | 0          | 0               
CMC-1001-F2  | Vase lid                   | 0          | 0               
CMC-1001-F3  | Vase base                  | 0          | 0               
NULL         | Base sherd, holder unknown | 0          | 0               
CMC-1001-F4  | Vase rim                   | 0          | 0               
CMC-1004-F1  | Chest lid                  | 0          | 0               
CMC-1004-F2  | Chest panel                | 0          | 0               
CMC-1005-F1  | Bowl foot                  | 0          | 0               
CMC-1005-F2  | Bowl handle                | 0          | 0               
CMC-1010     | Mask                       | 2          | 3               
CMC-1011     | Never-loaned tablet        | 0          | 0               
CMC-1012     | Bronze mirror              | 0          | 0               
CMC-1013     | Stone amphora              | 0          | 0               
CMC-1010-F1  | Mask strap fragment        | 0          | 0               
CMC-1014     | Ivory comb                 | 0          | 0               
STATUE-1     | Statue                     | 0          | 0               
STATUE-BODY  | Statue body                | 0          | 0               
STATUE-HEAD  | Statue head                | 0          | 0               
STATUE-EYE   | Statue eye                 | 0          | 0               
NULL         | Statue arm                 | 0          | 0               
M2-VASE-1    | Member 2 vase              | 0          | 0               
M2-VASE-P1   | Member 2 vase part 1       | 0          | 0               
M2-VASE-P2   | Member 2 vase part 2       | 0          | 0               
NULL         | Member 2 vase part 3       | 0          | 0               
(33 rows)
```

**Why this is correct:** The vase has 4 loans but 6 exhibitions because one touring loan visited three venues; the mask has 2 loans and 3 exhibitions (touring plus a research loan with no exhibition), and the never-loaned tablet correctly shows 0/0.


## Q8 — Objects restored more than once, and how many conservators (Member 3)

```sql
SELECT m.accession_no, m.title,
       COUNT(DISTINCT r.event_id) AS restorations,
       COUNT(DISTINCT rc.conservator_id) AS conservators
FROM dbo.restoration r
JOIN dbo.[event] e ON e.event_id = r.event_id
JOIN dbo.museum_object m ON m.object_id = e.object_id
LEFT JOIN dbo.restoration_conservator rc ON rc.event_id = r.event_id
GROUP BY m.object_id, m.accession_no, m.title
HAVING COUNT(DISTINCT r.event_id) > 1
ORDER BY restorations DESC, m.accession_no;
```

Result:

```
accession_no | title       | restorations | conservators
-------------+-------------+--------------+-------------
CMC-1001     | Bronze vase | 3            | 2           
(1 rows)
```

**Why this is correct:** Only the vase was restored more than once: 3 restorations by 2 conservators, with the two-conservator restoration counted once thanks to COUNT(DISTINCT event).


## Q9 — Claims contradicting accepted periods, with source reliability (Member 4)

```sql
SELECT o.accession_no, p.period_id, accepted.name AS accepted_owner,
       c.claim_id, claimed.name AS claimed_owner, c.confidence,
       s.title AS source_title, s.reliability
FROM dbo.period_evidence pe
JOIN dbo.ownership_period p ON p.period_id = pe.period_id
JOIN dbo.museum_object o ON o.object_id = p.object_id
JOIN dbo.party accepted ON accepted.party_id = p.owner_id
JOIN dbo.claim c ON c.claim_id = pe.claim_id
LEFT JOIN dbo.party claimed ON claimed.party_id = c.owner_party_id
JOIN dbo.[source] s ON s.source_id = c.source_id
WHERE pe.stance = 'CONTRADICTS'
ORDER BY CASE s.reliability
           WHEN 'HIGH' THEN 1
           WHEN 'MEDIUM' THEN 2
           WHEN 'LOW' THEN 3
           ELSE 4
         END,
         o.accession_no, c.claim_id;
```

Result:

```
accession_no | period_id | accepted_owner  | claim_id | claimed_owner | confidence | source_title              | reliability
-------------+-----------+-----------------+----------+---------------+------------+---------------------------+------------
CMC-1001     | 2         | Ludwig Kaufmann | 2        | Hans Becker   | POSSIBLE   | Kaufmann letter           | MEDIUM     
CMC-1002     | 7         | Ludwig Kaufmann | 12       | Weber family  | DOUBTFUL   | Anna Weber oral interview | LOW        
(2 rows)
```

**Why this is correct:** Two claims contradict accepted periods, ordered most reliable first: claim 2 (Kaufmann letter, MEDIUM) before claim 12 (oral interview, LOW).


## Q10 — Two different dates claimed for the same event (Member 4)

```sql
SELECT e.event_id, e.event_type, o.accession_no,
       a.claim_id AS claim_a, sa.title AS source_a,
       a.start_from AS year_a_from, a.start_to AS year_a_to,
       a.confidence AS confidence_a,
       b.claim_id AS claim_b, sb.title AS source_b,
       b.start_from AS year_b_from, b.start_to AS year_b_to,
       b.confidence AS confidence_b
FROM dbo.claim a
JOIN dbo.claim b ON b.event_id = a.event_id AND a.claim_id < b.claim_id
JOIN dbo.[event] e ON e.event_id = a.event_id
JOIN dbo.museum_object o ON o.object_id = e.object_id
JOIN dbo.[source] sa ON sa.source_id = a.source_id
JOIN dbo.[source] sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'EVENT'
  AND b.claim_type = 'EVENT'
  AND (a.start_to < b.start_from OR b.start_to < a.start_from)
ORDER BY e.event_id, a.claim_id, b.claim_id;
```

Result:

```
event_id | event_type  | accession_no | claim_a | source_a             | year_a_from | year_a_to | confidence_a | claim_b | source_b        | year_b_from | year_b_to | confidence_b
---------+-------------+--------------+---------+----------------------+-------------+-----------+--------------+---------+-----------------+-------------+-----------+-------------
9        | ACQUISITION | CMC-1001     | 14      | Lepke sale catalogue | 1935        | 1935      | PROBABLE     | 15      | Kaufmann letter | 1937        | 1937      | POSSIBLE    
(1 rows)
```

**Why this is correct:** The vase sale is dated 1935 by the catalogue and 1937 by the letter; claim 16 ('1935-1937') is correctly absent because its range overlaps both and can be true with either.

