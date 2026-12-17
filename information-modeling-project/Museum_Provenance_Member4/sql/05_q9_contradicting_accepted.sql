-- =====================================================================
-- Q9  Claims contradicting accepted ownership periods, with the
--     reliability of their source.  (Task M4-06.)
-- Every ownership_period row is the museum's accepted reconstruction
-- (there is no separate acceptance-status column), so the filter is
-- stance = 'CONTRADICTS'. Results are ordered HIGH reliability first,
-- so curators see the most serious contradictions first.
-- =====================================================================
-- SQL Server (T-SQL) version: converted from the PostgreSQL original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT o.accession_no, p.period_id,
       accepted.name AS accepted_owner,
       c.claim_id, claimed.name AS claimed_owner, c.confidence,
       s.title AS source_title, s.reliability
FROM period_evidence pe
JOIN ownership_period p ON p.period_id = pe.period_id
JOIN museum_object o ON o.object_id = p.object_id
JOIN party accepted ON accepted.party_id = p.owner_id
JOIN claim c ON c.claim_id = pe.claim_id
LEFT JOIN party claimed ON claimed.party_id = c.owner_party_id
JOIN [source] s ON s.source_id = c.source_id
WHERE pe.stance = 'CONTRADICTS'
ORDER BY CASE s.reliability
           WHEN 'HIGH' THEN 1
           WHEN 'MEDIUM' THEN 2
           WHEN 'LOW' THEN 3
           ELSE 4
         END,
         o.accession_no, c.claim_id;
