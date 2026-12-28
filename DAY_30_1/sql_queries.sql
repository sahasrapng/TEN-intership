
-- INNER JOIN: jobs with matching companies
SELECT
    j.job_id,
    j.job_title,
    c.company_name,
    c.location
FROM jobs AS j
INNER JOIN companies AS c
    ON j.company_id = c.company_id;

-- LEFT JOIN: all jobs, including jobs without applications
SELECT
    j.job_id,
    j.job_title,
    a.application_id,
    a.status
FROM jobs AS j
LEFT JOIN applications AS a
    ON j.job_id = a.job_id;

-- RIGHT JOIN equivalent in SQLite
SELECT
    c.company_id,
    c.company_name,
    j.job_id,
    j.job_title
FROM jobs AS j
RIGHT JOIN companies AS c
    ON j.company_id = c.company_id;

-- FULL OUTER JOIN: preserve unmatched rows from both tables
SELECT
    j.job_id,
    j.job_title,
    a.application_id,
    a.status
FROM jobs AS j
FULL OUTER JOIN applications AS a
    ON j.job_id = a.job_id;

-- Aggregation: applications per job
SELECT
    j.job_id,
    j.job_title,
    COUNT(a.application_id) AS total_applications
FROM jobs AS j
LEFT JOIN applications AS a
    ON j.job_id = a.job_id
GROUP BY j.job_id, j.job_title;

-- Company-level recruitment summary
SELECT
    c.company_id,
    c.company_name,
    COUNT(DISTINCT j.job_id) AS total_jobs,
    COUNT(a.application_id) AS total_applications
FROM companies AS c
LEFT JOIN jobs AS j
    ON c.company_id = j.company_id
LEFT JOIN applications AS a
    ON j.job_id = a.job_id
GROUP BY c.company_id, c.company_name;
