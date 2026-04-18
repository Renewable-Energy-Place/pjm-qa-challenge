-- ============================================================================
-- Optional: SQL implementations of the QA rules
-- ============================================================================
-- If you want to explore the dataset using SQL, write your queries here.
-- You can load pjm_projects.csv into any local database (PostgreSQL, SQLite,
-- DuckDB, etc.) and run these queries against it.
--
-- Focus on the rules that are most naturally expressed in SQL:
--   QA_008 — Duplicate_Queue_ID
--   QA_009 — Developer_Changed
--   QA_011 — Fuel_Type_Mismatch
--   QA_012 — COD_Inconsistency
--   QA_016 — Invalid_Status_Transition
-- ============================================================================

-- i used MySQL but it should work in all databases 

-- QA_008: Duplicate_Queue_ID
SELECT 'QA_008' AS rule_id, MIN(project_id) AS project_id, queue_id, COUNT(*) AS occurrences,
GROUP_CONCAT(project_id) AS conflicting_projects FROM proyectos_energia
WHERE (end_date IS NULL OR end_date = '')
  AND queue_id IS NOT NULL
  AND queue_id <> ''
GROUP BY queue_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;


-- QA_009: Developer_Changed
SELECT 'QA_009' AS rule, curr.project_id, curr.queue_id, curr.developer AS current_developer,
hist.developer AS previous_developer FROM proyectos_energia curr
JOIN proyectos_energia hist ON curr.queue_id = hist.queue_id
WHERE (curr.end_date IS NULL OR curr.end_date = '')
  AND (hist.end_date IS NOT NULL AND hist.end_date <> '')
  AND curr.developer <> hist.developer
  AND hist.end_date = (
        SELECT MAX(end_date)
        FROM proyectos_energia
        WHERE queue_id = curr.queue_id
          AND end_date IS NOT NULL
          AND end_date <> ''
      )
ORDER BY curr.queue_id;


-- QA_011: Fuel_Type_Mismatch
SELECT 'QA_011' AS rule, curr.project_id, curr.queue_id, curr.technology AS current_developer,
hist.technology AS previous_developer FROM proyectos_energia curr
JOIN proyectos_energia hist ON curr.queue_id = hist.queue_id
WHERE (curr.end_date IS NULL OR curr.end_date = '')
  AND (hist.end_date IS NOT NULL AND hist.end_date <> '')
  AND curr.technology <> hist.technology
  AND hist.end_date = (
        SELECT MAX(end_date)
        FROM proyectos_energia
        WHERE queue_id = curr.queue_id
          AND end_date IS NOT NULL
          AND end_date <> ''
      )
ORDER BY curr.queue_id;


-- QA_012: COD_Inconsistency
SELECT 'QA_012' AS rule, project_id, queue_id, status, expected_cod
FROM proyectos_energia
WHERE (end_date IS NULL OR end_date = '')
  AND status = 'Active'
  AND expected_cod IS NOT NULL
  AND expected_cod <> ''
  AND CAST(expected_cod AS DATE) < CURRENT_DATE
ORDER BY expected_cod;


-- QA_016: Invalid_Status_Transition
SELECT 'QA_016' AS rule, curr.project_id, curr.queue_id, hist.status  AS previous_status,
curr.status AS current_status FROM proyectos_energia curr
JOIN proyectos_energia hist ON curr.queue_id = hist.queue_id
WHERE (curr.end_date IS NULL OR curr.end_date = '')
  AND (hist.end_date IS NOT NULL AND hist.end_date <> '')
  AND hist.end_date = (
        SELECT MAX(end_date)
        FROM proyectos_energia
        WHERE queue_id = curr.queue_id
          AND end_date IS NOT NULL
          AND end_date <> ''
      )
  AND (
        (hist.status = 'Withdrawn'  AND curr.status = 'Active')
     OR (hist.status = 'In Service' AND curr.status = 'Active')
     OR (hist.status = 'In Service' AND curr.status = 'Withdrawn')
  )
ORDER BY curr.queue_id;

