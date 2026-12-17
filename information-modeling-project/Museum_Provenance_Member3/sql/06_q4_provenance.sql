-- Q4  Full provenance of one object. One row per period; periods without evidence are kept.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT p.period_id, o.name AS owner, p.start_from, p.start_to, p.end_from, p.end_to,
       p.is_ongoing, p.certainty,
       STRING_AGG(CASE WHEN pe.stance = 'SUPPORTS' THEN CONCAT('#', c.claim_id, ' ', s.title, ' (', c.confidence, ')') END, '; ') WITHIN GROUP (ORDER BY c.claim_id) AS supported_by,
       STRING_AGG(CASE WHEN pe.stance = 'CONTRADICTS' THEN CONCAT('#', c.claim_id, ' ', s.title, ' (', c.confidence, ')') END, '; ') WITHIN GROUP (ORDER BY c.claim_id) AS contradicted_by
FROM museum_object m
JOIN ownership_period p      ON p.object_id  = m.object_id
JOIN party o                 ON o.party_id   = p.owner_id
LEFT JOIN period_evidence pe ON pe.period_id = p.period_id
LEFT JOIN claim c            ON c.claim_id   = pe.claim_id
LEFT JOIN [source] s           ON s.source_id  = c.source_id
WHERE m.accession_no = 'CMC-1001'
GROUP BY p.period_id, o.name, p.start_from, p.start_to, p.end_from, p.end_to, p.is_ongoing, p.certainty
ORDER BY COALESCE(p.start_from, p.start_to, p.end_from, p.end_to), p.period_id;
