/*
  Museum Provenance - Member 6 queries Q1-Q10 + Q2b (03_queries.sql)
  Dialect: SQL Server T-SQL. Identical logic and results in both demo folders.
  Each query is adapted from its owner's file (see the comment above it)
  and retargeted at the integrated schema/data. Run after
  01_schema.sql and 02_sample_data.sql.
*/

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- =====================================================================
-- Q1  Ownership gaps of more than 5 years, 1933-1945 (REQUIRED, M3-05)
-- Adapted from Member 3 (04_q1_definite_gaps.sql). DEFINITE gaps only:
-- years no recorded period could cover even at its widest. The running
-- MAX stops overlapping periods (gold pendant) creating a false gap.
-- Convention: gap_years = gap_to - gap_from, listed when > 5.
-- =====================================================================
PRINT '== Q1 ==';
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

-- =====================================================================
-- Q2  Objects whose parts are held by different institutions
--     (REQUIRED, M2-04; adapted from Member 2 q2.sql)
-- Recursive walk from each root object down through parts of parts.
-- COUNT(DISTINCT holder_id) ignores NULL: an unknown holder is not
-- evidence of a different institution.
-- =====================================================================
PRINT '== Q2 ==';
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

-- =====================================================================
-- Q2b  Detail: every part of each Q2 object, with its holder (M2-04;
--      adapted from Member 2 q2b.sql). LEFT JOIN keeps the part whose
--      holder is unknown.
-- =====================================================================
PRINT '== Q2b ==';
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

-- =====================================================================
-- Q3  Pairs of claims that contradict each other about the owner in
--     the same period (REQUIRED, M4-05; adapted from Member 4
--     03_q3_contradicting_claims.sql). Cores (start_to..end_from) must
--     overlap; strict < keeps a same-year handover (plate, 1936) out.
-- =====================================================================
PRINT '== Q3 ==';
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

-- =====================================================================
-- Q4  Full provenance of the Bronze vase, oldest first, with the
--     claims supporting and contradicting each period (M3-06;
--     adapted from Member 3 06_q4_provenance.sql). LEFT JOIN keeps
--     periods that have no evidence rows.
-- =====================================================================
PRINT '== Q4 ==';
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

-- =====================================================================
-- Q5  Weakly documented periods: no CERTAIN or PROBABLE supporting
--     claim (M4-06; adapted from Member 4 04_q5_weakly_documented.sql)
-- =====================================================================
PRINT '== Q5 ==';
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

-- =====================================================================
-- Q6  Confiscated objects: taken from whom, held by whom now (M3-06;
--     adapted from Member 3 07_q6_confiscated.sql). Holder is custody,
--     not ownership.
-- =====================================================================
PRINT '== Q6 ==';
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

-- =====================================================================
-- Q7  Loans and distinct exhibitions per object (M2-05; adapted from
--     Member 2 q7.sql). COUNT(DISTINCT ...) because one touring loan
--     joins to several exhibitions; LEFT JOIN keeps never-loaned
--     objects at 0 and 0.
-- =====================================================================
PRINT '== Q7 ==';
SELECT o.accession_no, o.title,
       COUNT(DISTINCT l.event_id) AS loan_count,
       COUNT(DISTINCT le.exhibition_id) AS exhibition_count
FROM dbo.museum_object o
LEFT JOIN dbo.[event] e ON e.object_id = o.object_id AND e.event_type = 'LOAN'
LEFT JOIN dbo.loan l ON l.event_id = e.event_id
LEFT JOIN dbo.loan_exhibition le ON le.loan_event_id = l.event_id
GROUP BY o.object_id, o.accession_no, o.title
ORDER BY o.object_id;

-- =====================================================================
-- Q8  Objects restored more than once, and how many conservators
--     worked on them (M3-06; adapted from Member 3
--     08_q8_restorations.sql). COUNT(DISTINCT event) stops a
--     two-conservator restoration being counted twice.
-- =====================================================================
PRINT '== Q8 ==';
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

-- =====================================================================
-- Q9  Claims contradicting accepted periods, with source reliability
--     (M4-06; adapted from Member 4 05_q9_contradicting_accepted.sql).
--     Most reliable sources first: those contradictions matter most.
-- =====================================================================
PRINT '== Q9 ==';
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

-- =====================================================================
-- Q10  Two different dates claimed for the same event (M4-06; adapted
--      from Member 4 06_q10_two_dates_one_event.sql). Disjoint year
--      ranges only: "1935" and "1935-1937" can both be true.
-- =====================================================================
PRINT '== Q10 ==';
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
