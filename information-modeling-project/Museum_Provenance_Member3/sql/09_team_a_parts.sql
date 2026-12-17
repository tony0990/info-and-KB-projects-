-- Integration check A (team Q2, owned by Member 2): parts held by different institutions.
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

WITH part_tree (root_id, part_id) AS (
    SELECT parent_object_id, object_id FROM museum_object WHERE parent_object_id IS NOT NULL
    UNION ALL
    SELECT t.root_id, m.object_id FROM part_tree t JOIN museum_object m ON m.parent_object_id = t.part_id
),
held AS (
    SELECT r.object_id, t.part_id, p.title AS part_description, p.holder_id
    FROM part_tree t
    JOIN museum_object r ON r.object_id = t.root_id AND r.parent_object_id IS NULL
    JOIN museum_object p ON p.object_id = t.part_id
    WHERE p.holder_id IS NOT NULL
)
SELECT h.object_id, h.part_id, h.part_description, h.holder_id, i.name AS holding_institution
FROM held h
JOIN party i ON i.party_id = h.holder_id
WHERE h.object_id IN (SELECT object_id FROM held GROUP BY object_id HAVING COUNT(DISTINCT holder_id) > 1)
ORDER BY h.object_id, h.part_id;
