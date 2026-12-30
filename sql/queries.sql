-- Useful reporting queries.
-- Pipeline counts by current stage:
SELECT stage, COUNT(*) AS applications FROM applications GROUP BY stage ORDER BY stage;
-- Applications with deadlines in the next 7 days:
SELECT a.id, j.company, j.title, a.stage, a.deadline
FROM applications a JOIN jobs j ON j.id = a.job_id
WHERE a.deadline BETWEEN date('now') AND date('now', '+7 days')
ORDER BY a.deadline;
-- Response rate by role type (reached screening or beyond, from stage history):
SELECT j.role_type, COUNT(DISTINCT a.id) AS applications
FROM applications a JOIN jobs j ON j.id = a.job_id GROUP BY j.role_type;
-- Resume version usage:
SELECT resume_version, COUNT(*) AS applications FROM applications
WHERE resume_version <> '' GROUP BY resume_version ORDER BY applications DESC;
-- Stage history for one application:
SELECT event_date, from_stage, to_stage, note FROM stage_events
WHERE application_id = 1 ORDER BY event_date, id;
