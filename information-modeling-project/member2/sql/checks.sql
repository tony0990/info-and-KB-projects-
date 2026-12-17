-- Fixture sanity checks: every violation_count should be 0 on the fixture.
-- SQL Server (T-SQL) version: converted from the SQLite original for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

SELECT 'loan_without_loan_event' AS check_name, COUNT(*) AS violation_count
FROM loan l LEFT JOIN [event] e ON e.event_id=l.event_id AND e.event_type='LOAN'
WHERE e.event_id IS NULL
UNION ALL
SELECT 'borrower_not_institution', COUNT(*) FROM loan l
LEFT JOIN institution i ON i.party_id=l.borrower_id WHERE i.party_id IS NULL
UNION ALL
SELECT 'holder_not_institution', COUNT(*) FROM museum_object o
LEFT JOIN institution i ON i.party_id=o.holder_id
WHERE o.holder_id IS NOT NULL AND i.party_id IS NULL
UNION ALL
SELECT 'exhibition_without_venue', COUNT(*) FROM exhibition WHERE venue_location_id IS NULL
UNION ALL
SELECT 'object_is_own_parent', COUNT(*) FROM museum_object WHERE parent_object_id=object_id
UNION ALL
SELECT 'location_is_own_parent', COUNT(*) FROM location WHERE parent_location_id=location_id
UNION ALL
SELECT 'location_parent_not_higher_level', COUNT(*)
FROM location child JOIN location parent ON parent.location_id=child.parent_location_id
WHERE (CASE child.location_type WHEN 'COUNTRY' THEN 1 WHEN 'CITY' THEN 2 WHEN 'SITE' THEN 3 WHEN 'BUILDING' THEN 4 WHEN 'ROOM' THEN 5 ELSE 99 END)
   <= (CASE parent.location_type WHEN 'COUNTRY' THEN 1 WHEN 'CITY' THEN 2 WHEN 'SITE' THEN 3 WHEN 'BUILDING' THEN 4 WHEN 'ROOM' THEN 5 ELSE 99 END)
UNION ALL
SELECT 'duplicate_loan_exhibition_link', COUNT(*) FROM (
  SELECT loan_event_id, exhibition_id FROM loan_exhibition
  GROUP BY loan_event_id, exhibition_id HAVING COUNT(*) > 1
) duplicates;
