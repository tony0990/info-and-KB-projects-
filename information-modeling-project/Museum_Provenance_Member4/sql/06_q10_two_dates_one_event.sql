-- =====================================================================
-- Q10  Two different dates claimed for the same event.  (Task M4-06.)
-- Two EVENT claims about the same event disagree when their claimed
-- year ranges are disjoint. Overlapping ranges are compatible
-- uncertainty ("1935" and "1935-1937" can both be true) and are not
-- reported. Example: the vase sale, 1935 in the catalogue, 1937 in
-- the letter.
-- =====================================================================
-- SQL Server (T-SQL) version: converted from the PostgreSQL original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT e.event_id, e.event_type, o.accession_no,
       a.claim_id AS claim_a, sa.title AS source_a,
       a.start_from AS year_a_from, a.start_to AS year_a_to, a.confidence AS confidence_a,
       b.claim_id AS claim_b, sb.title AS source_b,
       b.start_from AS year_b_from, b.start_to AS year_b_to, b.confidence AS confidence_b
FROM claim a
JOIN claim b
  ON b.event_id = a.event_id
 AND a.claim_id < b.claim_id
JOIN [event] e ON e.event_id = a.event_id
JOIN museum_object o ON o.object_id = e.object_id
JOIN [source] sa ON sa.source_id = a.source_id
JOIN [source] sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'EVENT'
  AND b.claim_type = 'EVENT'
  AND (a.start_to < b.start_from OR b.start_to < a.start_from)
ORDER BY e.event_id, a.claim_id, b.claim_id;
