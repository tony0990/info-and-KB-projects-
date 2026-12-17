-- Q6  Confiscated objects: taken from whom, and who holds them now (holder = custody, not ownership)
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT m.accession_no, m.title, e.year_from, e.year_to,
       COALESCE(f.name, '(unknown)') AS taken_from, t.name AS taken_by,
       COALESCE(h.name, '(unknown)') AS current_holder
FROM acquisition a
JOIN [event] e         ON e.event_id  = a.event_id
JOIN museum_object m ON m.object_id = e.object_id
JOIN party t         ON t.party_id  = a.to_party_id
LEFT JOIN party f    ON f.party_id  = a.from_party_id
LEFT JOIN party h    ON h.party_id  = m.holder_id
WHERE a.method = 'CONFISCATION'
ORDER BY m.accession_no, e.year_from;
