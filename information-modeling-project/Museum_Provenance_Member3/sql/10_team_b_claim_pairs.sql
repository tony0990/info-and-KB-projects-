-- Integration check B (team Q3, owned by Member 4): contradictory ownership-claim pairs.
-- Certain core = start_to .. end_from; a same-year handover is not an overlap.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT a.object_id, a.claim_id AS claim_a, pa.name AS owner_a, sa.title AS source_a,
       b.claim_id AS claim_b, pb.name AS owner_b, sb.title AS source_b
FROM claim a
JOIN claim b   ON b.object_id = a.object_id AND a.claim_id < b.claim_id
              AND a.owner_party_id <> b.owner_party_id
              AND a.start_to < b.end_from AND b.start_to < a.end_from
JOIN party pa  ON pa.party_id = a.owner_party_id
JOIN party pb  ON pb.party_id = b.owner_party_id
JOIN [source] sa ON sa.source_id = a.source_id
JOIN [source] sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'OWNERSHIP' AND b.claim_type = 'OWNERSHIP'
ORDER BY a.object_id, a.claim_id, b.claim_id;
