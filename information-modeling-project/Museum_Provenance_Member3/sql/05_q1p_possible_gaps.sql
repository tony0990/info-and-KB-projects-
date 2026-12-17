-- =====================================================================
-- Q1P  Ownership gaps of more than 5 years, 1933-1945
-- POSSIBLE gaps: years not CERTAINLY covered (certain core = start_to .. end_from),
--   excluding gaps already reported as definite by Q1.
-- Adopted team convention: gap_years = gap_to - gap_from, listed when > 5.
-- missing_years = calendar years inside the window with no coverage (information only).
-- =====================================================================
-- SQL Server (T-SQL) version: converted from the PostgreSQL/MariaDB originals for the team's common DBMS.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

WITH whole_object AS (
    SELECT object_id, accession_no, title FROM museum_object
    WHERE parent_object_id IS NULL          -- parts share the parent's history
),
spans AS (
    SELECT object_id, start_to AS lo,
           CASE WHEN is_ongoing = 1 THEN 9999 ELSE end_from END AS hi
    FROM ownership_period
    WHERE start_to IS NOT NULL AND (is_ongoing = 1 OR end_from IS NOT NULL)
      AND start_to <= CASE WHEN is_ongoing = 1 THEN 9999 ELSE end_from END
    UNION ALL SELECT object_id, 1932, 1932 FROM whole_object   -- before-window marker
    UNION ALL SELECT object_id, 1946, 1946 FROM whole_object   -- after-window marker
),
covered AS (
    -- furthest year covered by all EARLIER spans (current row excluded)
    SELECT object_id, lo,
           MAX(hi) OVER (PARTITION BY object_id ORDER BY lo, hi
                         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS covered_until
    FROM spans
),
gaps AS (
    SELECT object_id,
           (CASE WHEN covered_until > 1933 THEN covered_until ELSE 1933 END) AS gap_from,
           (CASE WHEN lo < 1945 THEN lo ELSE 1945 END) AS gap_to,
           (CASE WHEN lo - 1 < 1945 THEN lo - 1 ELSE 1945 END) - (CASE WHEN covered_until + 1 > 1933 THEN covered_until + 1 ELSE 1933 END) + 1 AS missing_years
    FROM covered
    WHERE covered_until IS NOT NULL
),
spans_def AS (
    SELECT object_id, COALESCE(start_from, -9999) AS lo,
           CASE WHEN is_ongoing = 1 THEN 9999 ELSE COALESCE(end_to, 9999) END AS hi
    FROM ownership_period
    UNION ALL SELECT object_id, 1932, 1932 FROM whole_object   -- before-window marker
    UNION ALL SELECT object_id, 1946, 1946 FROM whole_object   -- after-window marker
),
covered_def AS (
    -- furthest year covered by all EARLIER spans (current row excluded)
    SELECT object_id, lo,
           MAX(hi) OVER (PARTITION BY object_id ORDER BY lo, hi
                         ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS covered_until
    FROM spans_def
),
gaps_def AS (
    SELECT object_id,
           (CASE WHEN covered_until > 1933 THEN covered_until ELSE 1933 END) AS gap_from,
           (CASE WHEN lo < 1945 THEN lo ELSE 1945 END) AS gap_to,
           (CASE WHEN lo - 1 < 1945 THEN lo - 1 ELSE 1945 END) - (CASE WHEN covered_until + 1 > 1933 THEN covered_until + 1 ELSE 1933 END) + 1 AS missing_years
    FROM covered_def
    WHERE covered_until IS NOT NULL
)
SELECT w.accession_no, w.title, g.gap_from, g.gap_to,
       g.gap_to - g.gap_from AS gap_years, g.missing_years,
       CASE
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p WHERE p.object_id = g.object_id)
           THEN 'NO_PERIODS'
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p WHERE p.object_id = g.object_id
                          AND COALESCE(p.end_to, p.end_from, p.start_to) <= g.gap_from)
           THEN 'BEFORE_FIRST'
         WHEN NOT EXISTS (SELECT 1 FROM ownership_period p WHERE p.object_id = g.object_id
                          AND COALESCE(p.start_from, p.start_to, p.end_from) >= g.gap_to)
           THEN 'AFTER_LAST'
         ELSE 'INTERNAL'
       END AS gap_position,
       'POSSIBLE' AS gap_status
FROM gaps g
JOIN whole_object w ON w.object_id = g.object_id
WHERE g.gap_to - g.gap_from > 5
  AND NOT EXISTS (SELECT 1 FROM gaps_def d WHERE d.object_id = g.object_id
                  AND d.gap_from = g.gap_from AND d.gap_to = g.gap_to
                  AND d.gap_to - d.gap_from > 5)
ORDER BY gap_years DESC, w.accession_no DESC;
