-- Q8  Objects restored more than once. DISTINCT stops two conservators double-counting an event.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT m.accession_no, m.title,
       COUNT(DISTINCT r.event_id) AS restorations,
       COUNT(DISTINCT rc.conservator_id) AS conservators,
       -- T-SQL has no STRING_AGG(DISTINCT ...): the distinct values are listed in a subquery.
       (SELECT STRING_AGG(x.id_text, ', ') WITHIN GROUP (ORDER BY x.id_text)
          FROM (SELECT DISTINCT CAST(r2.event_id AS VARCHAR(10)) AS id_text
                  FROM restoration r2 JOIN [event] e2 ON e2.event_id = r2.event_id
                 WHERE e2.object_id = m.object_id) x) AS event_ids,
       (SELECT STRING_AGG(x.name, ', ') WITHIN GROUP (ORDER BY x.name)
          FROM (SELECT DISTINCT c2.name
                  FROM restoration r2 JOIN [event] e2 ON e2.event_id = r2.event_id
                  JOIN restoration_conservator rc2 ON rc2.event_id = r2.event_id
                  JOIN party c2 ON c2.party_id = rc2.conservator_id
                 WHERE e2.object_id = m.object_id) x) AS conservator_names
FROM restoration r
JOIN [event] e         ON e.event_id  = r.event_id
JOIN museum_object m ON m.object_id = e.object_id
LEFT JOIN restoration_conservator rc ON rc.event_id = r.event_id
LEFT JOIN party c    ON c.party_id  = rc.conservator_id
GROUP BY m.object_id, m.accession_no, m.title
HAVING COUNT(DISTINCT r.event_id) > 1
ORDER BY restorations DESC, m.accession_no;
