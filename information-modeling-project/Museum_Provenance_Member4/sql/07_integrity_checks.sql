-- Application-level integrity checks. Each query must return 0 rows.
-- They catch rules a single-table CHECK cannot express, and double as
-- proof on databases where a constraint was not created.
-- SQL Server (T-SQL) version: converted from the PostgreSQL original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- C1: evidence linking a claim to a period of a DIFFERENT object.
SELECT pe.period_id, pe.claim_id
FROM period_evidence pe
JOIN ownership_period p ON p.period_id = pe.period_id
JOIN claim c ON c.claim_id = pe.claim_id
WHERE c.object_id <> p.object_id;

-- C2: a claim whose target does not match its type (both or neither).
SELECT claim_id FROM claim
WHERE (claim_type = 'OWNERSHIP' AND (owner_party_id IS NULL OR event_id IS NOT NULL))
   OR (claim_type = 'EVENT' AND (event_id IS NULL OR owner_party_id IS NOT NULL));

-- C3: an EVENT claim dating an event of a different object.
SELECT c.claim_id, c.event_id
FROM claim c JOIN [event] e ON e.event_id = c.event_id
WHERE c.object_id <> e.object_id;

-- C4: inverted or impossible year ranges on claims.
SELECT claim_id FROM claim
WHERE start_from > start_to OR end_from > end_to
   OR start_from > end_to OR start_to > end_from;

-- C5: confidence / reliability values outside the agreed scales.
SELECT claim_id FROM claim
WHERE confidence NOT IN ('CERTAIN','PROBABLE','POSSIBLE','DOUBTFUL');
SELECT source_id FROM [source]
WHERE reliability IS NOT NULL AND reliability NOT IN ('HIGH','MEDIUM','LOW');
