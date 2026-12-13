-- Q8  Objects restored more than once. DISTINCT stops two conservators double-counting an event.
SELECT m.accession_no, m.title,
       COUNT(DISTINCT r.event_id) AS restorations,
       COUNT(DISTINCT rc.conservator_id) AS conservators,
       GROUP_CONCAT(DISTINCT r.event_id ORDER BY r.event_id SEPARATOR ', ') AS event_ids,
       GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR ', ') AS conservator_names
FROM restoration r
JOIN event e         ON e.event_id  = r.event_id
JOIN museum_object m ON m.object_id = e.object_id
LEFT JOIN restoration_conservator rc ON rc.event_id = r.event_id
LEFT JOIN party c    ON c.party_id  = rc.conservator_id
GROUP BY m.object_id, m.accession_no, m.title
HAVING COUNT(DISTINCT r.event_id) > 1
ORDER BY restorations DESC, m.accession_no;
