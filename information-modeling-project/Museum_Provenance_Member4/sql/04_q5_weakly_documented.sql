-- =====================================================================
-- Q5  Weakly documented ownership periods.  (Task M4-06.)
-- A period is weakly documented when no supporting claim is CERTAIN or
-- PROBABLE: either it has no evidence at all, or its only support is
-- POSSIBLE / DOUBTFUL. NOT EXISTS keeps periods with no evidence rows.
-- =====================================================================
-- SQL Server (T-SQL) version: converted from the PostgreSQL original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT p.period_id, o.accession_no, o.title,
       owner.name AS owner, p.start_from, p.start_to,
       p.end_from, p.end_to, p.is_ongoing, p.certainty
FROM ownership_period p
JOIN museum_object o ON o.object_id = p.object_id
JOIN party owner ON owner.party_id = p.owner_id
WHERE NOT EXISTS (
  SELECT 1
  FROM period_evidence pe
  JOIN claim c ON c.claim_id = pe.claim_id
  WHERE pe.period_id = p.period_id
    AND pe.stance = 'SUPPORTS'
    AND c.confidence IN ('CERTAIN','PROBABLE')
)
ORDER BY p.period_id;
