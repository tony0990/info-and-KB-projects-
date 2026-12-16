-- =====================================================================
-- Q3  Pairs of claims that contradict each other about the owner
--     in the same period.  (Required query, task M4-05.)
--
-- Idea: two OWNERSHIP claims about the same object contradict each other
-- when they name different owners and their definite cores overlap.
-- The core of a claim is start_to .. end_from: the span in which the
-- named owner definitely held the object under that claim. Using cores
-- (not the widest possible ranges) stops vague claims creating false
-- contradictions, and the strict < means a same-year handover
-- ("A until 1936", "B from 1936") is not a contradiction.
-- A claim with an unknown start_to or end_from has no definite core,
-- so the comparison is NULL and the pair is not reported: no definite
-- core, no definite contradiction.
-- =====================================================================
SELECT o.accession_no,
       a.claim_id AS claim_a, pa.name AS owner_a,
       sa.title AS source_a, a.confidence AS confidence_a,
       b.claim_id AS claim_b, pb.name AS owner_b,
       sb.title AS source_b, b.confidence AS confidence_b,
       CASE WHEN a.start_to > b.start_to THEN a.start_to ELSE b.start_to END AS overlap_from,
       CASE WHEN a.end_from < b.end_from THEN a.end_from ELSE b.end_from END AS overlap_to
FROM claim a
JOIN claim b
  ON b.object_id = a.object_id
 AND a.claim_id < b.claim_id              -- each pair once, never a claim with itself
 AND a.owner_party_id <> b.owner_party_id -- different owners
 AND a.start_to < b.end_from              -- cores overlap (strict: handover is safe)
 AND b.start_to < a.end_from
JOIN museum_object o ON o.object_id = a.object_id
JOIN party pa ON pa.party_id = a.owner_party_id
JOIN party pb ON pb.party_id = b.owner_party_id
JOIN source sa ON sa.source_id = a.source_id
JOIN source sb ON sb.source_id = b.source_id
WHERE a.claim_type = 'OWNERSHIP'
  AND b.claim_type = 'OWNERSHIP'
ORDER BY o.accession_no, a.claim_id, b.claim_id;
