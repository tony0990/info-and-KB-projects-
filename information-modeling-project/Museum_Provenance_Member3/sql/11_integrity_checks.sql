-- Application-level rules. Each query must return 0 rows.
-- C1 event without its subtype row (also enforced by trigger on PostgreSQL)
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT e.event_id, e.event_type FROM [event] e
LEFT JOIN acquisition a ON a.event_id = e.event_id
LEFT JOIN loan l        ON l.event_id = e.event_id
LEFT JOIN restoration r ON r.event_id = e.event_id
WHERE a.event_id IS NULL AND l.event_id IS NULL AND r.event_id IS NULL;
-- C2 a FAMILY recorded as conservator (business rule: person or studio only)
SELECT c.party_id FROM conservator c JOIN party p ON p.party_id = c.party_id WHERE p.party_type = 'FAMILY';
