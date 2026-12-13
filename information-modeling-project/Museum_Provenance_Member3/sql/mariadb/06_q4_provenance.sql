-- Q4  Full provenance of one object. One row per period; periods without evidence are kept.
SELECT p.period_id, o.name AS owner, p.start_from, p.start_to, p.end_from, p.end_to,
       p.is_ongoing, p.certainty,
       GROUP_CONCAT(CASE WHEN pe.stance = 'SUPPORTS' THEN CONCAT('#', c.claim_id, ' ', s.title, ' (', c.confidence, ')') END
                    ORDER BY c.claim_id SEPARATOR '; ') AS supported_by,
       GROUP_CONCAT(CASE WHEN pe.stance = 'CONTRADICTS' THEN CONCAT('#', c.claim_id, ' ', s.title, ' (', c.confidence, ')') END
                    ORDER BY c.claim_id SEPARATOR '; ') AS contradicted_by
FROM museum_object m
JOIN ownership_period p      ON p.object_id  = m.object_id
JOIN party o                 ON o.party_id   = p.owner_id
LEFT JOIN period_evidence pe ON pe.period_id = p.period_id
LEFT JOIN claim c            ON c.claim_id   = pe.claim_id
LEFT JOIN source s           ON s.source_id  = c.source_id
WHERE m.accession_no = 'CMC-1001'
GROUP BY p.period_id, o.name, p.start_from, p.start_to, p.end_from, p.end_to, p.is_ongoing, p.certainty
ORDER BY COALESCE(p.start_from, p.start_to, p.end_from, p.end_to), p.period_id;
