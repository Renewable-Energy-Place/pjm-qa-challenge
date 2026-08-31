-- ============================================================================
-- SQL implementations of the QA rules
-- ============================================================================

-- QA_008
SELECT 
    queue_id, 
    COUNT(*) as current_records_count
FROM pjm_projects
WHERE end_date IS NULL OR end_date = ''
GROUP BY queue_id
HAVING COUNT(*) > 1;


-- QA_009
WITH latest_history AS (
    SELECT queue_id, developer as old_dev,
           ROW_NUMBER() OVER(PARTITION BY queue_id ORDER BY end_date DESC) as rn
    FROM pjm_projects
    WHERE end_date IS NOT NULL AND end_date != ''
),
current_records AS (
    SELECT project_id, queue_id, developer as new_dev
    FROM pjm_projects
    WHERE end_date IS NULL OR end_date = ''
)
SELECT c.project_id, c.queue_id, h.old_dev, c.new_dev
FROM current_records c
JOIN latest_history h ON c.queue_id = h.queue_id AND h.rn = 1
WHERE c.new_dev != h.old_dev
  AND h.old_dev != '' AND c.new_dev != '';


-- QA_011
WITH latest_history AS (
    SELECT queue_id, technology as old_tech,
           ROW_NUMBER() OVER(PARTITION BY queue_id ORDER BY end_date DESC) as rn
    FROM pjm_projects
    WHERE end_date IS NOT NULL AND end_date != ''
),
current_records AS (
    SELECT project_id, queue_id, technology as new_tech
    FROM pjm_projects
    WHERE end_date IS NULL OR end_date = ''
)
SELECT c.project_id, c.queue_id, h.old_tech, c.new_tech
FROM current_records c
JOIN latest_history h ON c.queue_id = h.queue_id AND h.rn = 1
WHERE c.new_tech != h.old_tech
  AND h.old_tech != '' AND c.new_tech != '';


-- QA_012
SELECT 
    project_id, 
    queue_id, 
    status, 
    expected_cod
FROM pjm_projects
WHERE (end_date IS NULL OR end_date = '')
  AND status = 'Active'
  AND expected_cod != ''
  AND CAST(expected_cod AS DATE) < CURRENT_DATE;


-- QA_016
WITH latest_history AS (
    SELECT queue_id, status as old_status,
           ROW_NUMBER() OVER(PARTITION BY queue_id ORDER BY end_date DESC) as rn
    FROM pjm_projects
    WHERE end_date IS NOT NULL AND end_date != ''
),
current_records AS (
    SELECT project_id, queue_id, status as new_status
    FROM pjm_projects
    WHERE end_date IS NULL OR end_date = ''
)
SELECT c.project_id, c.queue_id, h.old_status, c.new_status
FROM current_records c
JOIN latest_history h ON c.queue_id = h.queue_id AND h.rn = 1
WHERE (h.old_status = 'Withdrawn' AND c.new_status = 'Active')
   OR (h.old_status = 'In Service' AND c.new_status = 'Active')
   OR (h.old_status = 'In Service' AND c.new_status = 'Withdrawn');