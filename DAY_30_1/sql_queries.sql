-- 1. INNER JOIN
-- Only matching jobs and applications.

SELECT
    j.job_id,
    j.job_title,
    j.location,
    a.application_id,
    a.applicant_name,
    a.application_status
FROM jobs j
INNER JOIN applications a
    ON j.job_id = a.job_id
WHERE a.application_id <= ?;


-- 2. LEFT OUTER JOIN
-- All jobs, including jobs without applications.

SELECT
    j.job_id,
    j.job_title,
    a.application_id,
    a.applicant_name
FROM jobs j
LEFT OUTER JOIN applications a
    ON j.job_id = a.job_id
    AND a.application_id <= ?;


-- 3. RIGHT OUTER JOIN
-- All applications, including unmatched applications.

SELECT
    j.job_id,
    j.job_title,
    a.application_id,
    a.applicant_name
FROM applications a
LEFT OUTER JOIN jobs j
    ON a.job_id = j.job_id
WHERE a.application_id <= ?;


-- 4. FULL OUTER JOIN
-- All jobs and applications, including unmatched records.

SELECT
    j.job_id,
    j.job_title,
    a.application_id,
    a.applicant_name
FROM jobs j
FULL OUTER JOIN applications a
    ON j.job_id = a.job_id
    AND a.application_id <= ?;
