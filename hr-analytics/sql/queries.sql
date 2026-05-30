-- ============================================================
-- HR Analytics & Employee Attrition — SQL Queries
-- Database: SQLite (hr.db)  |  Table: employees
-- ============================================================

-- 1. Overall Attrition Rate
SELECT
    attrition,
    COUNT(*)                               AS employee_count,
    ROUND(COUNT(*)*100.0/SUM(COUNT(*)) OVER(), 1) AS percentage
FROM employees
GROUP BY attrition;

-- 2. Attrition by Department
SELECT
    department,
    COUNT(*)                                           AS total_employees,
    SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)  AS attrited,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_rate_pct
FROM employees
GROUP BY department
ORDER BY attrition_rate_pct DESC;

-- 3. Attrition by Overtime (key predictor)
SELECT
    overtime,
    COUNT(*)                                                     AS employees,
    SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)            AS attrited,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 0)                                AS avg_income
FROM employees
GROUP BY overtime;

-- 4. Salary Band Analysis (CTE — tenure buckets)
WITH salary_bands AS (
    SELECT *,
        CASE
            WHEN monthly_income < 3000  THEN 'Low (<3K)'
            WHEN monthly_income < 6000  THEN 'Mid (3K-6K)'
            WHEN monthly_income < 10000 THEN 'High (6K-10K)'
            ELSE 'Very High (>10K)'
        END AS salary_band,
        CASE
            WHEN years_at_company <= 2  THEN '0-2 yrs'
            WHEN years_at_company <= 5  THEN '3-5 yrs'
            WHEN years_at_company <= 10 THEN '6-10 yrs'
            ELSE '10+ yrs'
        END AS tenure_bucket
    FROM employees
)
SELECT
    salary_band,
    tenure_bucket,
    COUNT(*) AS employees,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_rate_pct
FROM salary_bands
GROUP BY salary_band, tenure_bucket
ORDER BY salary_band, tenure_bucket;

-- 5. Age Group Attrition Pattern
SELECT
    CASE
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 55 THEN '46-55'
        ELSE '55+'
    END AS age_group,
    COUNT(*) AS employees,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_pct,
    ROUND(AVG(monthly_income), 0) AS avg_income
FROM employees
GROUP BY age_group
ORDER BY age_group;

-- 6. Satisfaction Analysis — Attrition vs Non-Attrition (window function)
SELECT
    attrition,
    ROUND(AVG(job_satisfaction), 2)          AS avg_job_satisfaction,
    ROUND(AVG(environment_satisfaction), 2)  AS avg_env_satisfaction,
    ROUND(AVG(work_life_balance), 2)         AS avg_wlb,
    ROUND(AVG(relationship_satisfaction), 2) AS avg_relationship_sat,
    ROUND(AVG(job_involvement), 2)           AS avg_job_involvement,
    COUNT(*) AS employees
FROM employees
GROUP BY attrition;

-- 7. Job Role Attrition with Avg Income (ranked)
SELECT
    job_role,
    department,
    COUNT(*)                                                     AS employees,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_pct,
    ROUND(AVG(monthly_income), 0)                                AS avg_income,
    RANK() OVER (ORDER BY SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*) DESC) AS attrition_rank
FROM employees
GROUP BY job_role, department
ORDER BY attrition_pct DESC;

-- 8. Travel Impact on Attrition
SELECT
    business_travel,
    COUNT(*)                                                     AS employees,
    ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) AS attrition_pct,
    ROUND(AVG(work_life_balance), 2)                             AS avg_wlb
FROM employees
GROUP BY business_travel
ORDER BY attrition_pct DESC;

-- 9. High Risk Employees (multiple risk factors) — actionable output
SELECT
    employee_id, department, job_role, age,
    monthly_income, overtime, years_at_company,
    job_satisfaction, work_life_balance, attrition
FROM employees
WHERE
    overtime = 'Yes'
    AND job_satisfaction <= 2
    AND years_at_company <= 3
    AND monthly_income < 4000
ORDER BY monthly_income ASC
LIMIT 20;

-- 10. Gender Pay Gap Analysis
SELECT
    department,
    gender,
    COUNT(*) AS employees,
    ROUND(AVG(monthly_income), 0) AS avg_income,
    ROUND(AVG(percent_salary_hike), 1) AS avg_hike_pct,
    ROUND(AVG(years_at_company), 1) AS avg_tenure
FROM employees
GROUP BY department, gender
ORDER BY department, gender;
