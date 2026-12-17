-- Q2: root objects whose parts are held by different institutions.
-- SQL Server (T-SQL) version: converted from the SQLite original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

WITH part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id, child.holder_id
    FROM museum_object root
    JOIN museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN museum_object child ON child.parent_object_id = pt.part_id
)
SELECT root.object_id, root.title, COUNT(DISTINCT pt.holder_id) AS holder_count
FROM part_tree pt
JOIN museum_object root ON root.object_id = pt.root_id
GROUP BY root.object_id, root.title
HAVING COUNT(DISTINCT pt.holder_id) > 1
ORDER BY root.object_id;
