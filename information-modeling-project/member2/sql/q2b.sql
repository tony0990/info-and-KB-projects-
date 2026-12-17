-- Q2b: every part of each Q2 root, with current holder.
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
), qualified_roots AS (
    SELECT root_id FROM part_tree GROUP BY root_id
    HAVING COUNT(DISTINCT holder_id) > 1
)
SELECT root.object_id AS root_object_id, root.title AS root_title,
       part.object_id AS part_object_id, part.title AS part_title,
       part.holder_id, holder_party.name AS holder_name
FROM part_tree pt
JOIN qualified_roots qr ON qr.root_id = pt.root_id
JOIN museum_object root ON root.object_id = pt.root_id
JOIN museum_object part ON part.object_id = pt.part_id
LEFT JOIN institution holder_institution ON holder_institution.party_id = part.holder_id
LEFT JOIN party holder_party ON holder_party.party_id = holder_institution.party_id
ORDER BY root.object_id, part.object_id;
