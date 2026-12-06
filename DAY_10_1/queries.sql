
-- 1. INNER JOIN
-- Returns appointments with matching patients and doctors.

SELECT
    a.appointment_id,
    p.patient_name,
    d.doctor_name,
    d.department,
    a.appointment_date,
    a.status
FROM appointments AS a
INNER JOIN patients AS p
    ON a.patient_id = p.patient_id
INNER JOIN doctors AS d
    ON a.doctor_id = d.doctor_id;


-- 2. LEFT OUTER JOIN
-- Returns all patients, even if they have no appointments.

SELECT
    p.patient_id,
    p.patient_name,
    a.appointment_id,
    a.status
FROM patients AS p
LEFT OUTER JOIN appointments AS a
    ON p.patient_id = a.patient_id;


-- 3. RIGHT OUTER JOIN
-- Returns all doctors, even if they have no appointments.

SELECT
    d.doctor_id,
    d.doctor_name,
    a.appointment_id,
    a.status
FROM appointments AS a
RIGHT OUTER JOIN doctors AS d
    ON a.doctor_id = d.doctor_id;


-- 4. FULL OUTER JOIN
-- Returns matching and unmatched patient records.

SELECT
    p.patient_id,
    p.patient_name,
    a.appointment_id,
    a.status
FROM patients AS p
FULL OUTER JOIN appointments AS a
    ON p.patient_id = a.patient_id;


-- 5. JOIN WITH AGGREGATION
-- Counts appointments for every doctor.

SELECT
    d.doctor_name,
    d.department,
    COUNT(a.appointment_id) AS total_appointments
FROM doctors AS d
LEFT JOIN appointments AS a
    ON d.doctor_id = a.doctor_id
GROUP BY
    d.doctor_id,
    d.doctor_name,
    d.department
ORDER BY total_appointments DESC;


-- 6. JOIN WITH FILTERING
-- Finds completed cardiology appointments.

SELECT
    p.patient_name,
    d.doctor_name,
    a.appointment_date
FROM appointments AS a
INNER JOIN patients AS p
    ON a.patient_id = p.patient_id
INNER JOIN doctors AS d
    ON a.doctor_id = d.doctor_id
WHERE
    a.status = 'Completed'
    AND d.department = 'Cardiology';
