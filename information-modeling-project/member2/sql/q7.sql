-- Q7: loans and DISTINCT exhibitions per object.
-- Convention: the same exhibition reached through two loans counts once,
-- not once per appearance (COUNT(DISTINCT le.exhibition_id)).
SELECT o.object_id, o.title,
       COUNT(DISTINCT l.event_id) AS loan_count,
       COUNT(DISTINCT le.exhibition_id) AS exhibition_count
FROM museum_object o
LEFT JOIN event e ON e.object_id = o.object_id AND e.event_type = 'LOAN'
LEFT JOIN loan l ON l.event_id = e.event_id
LEFT JOIN loan_exhibition le ON le.loan_event_id = l.event_id
GROUP BY o.object_id, o.title
ORDER BY o.object_id;
