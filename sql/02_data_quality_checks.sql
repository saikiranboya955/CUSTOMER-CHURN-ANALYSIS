-- ============================================================================
-- File    : 02_data_quality_checks.sql
-- Project : Telco Customer Churn Analysis & Prediction
-- Author  : SAI KIRAN BOYA (saikiranboya955)
-- Target  : MySQL 8.0+
-- ============================================================================

USE db_telco_churn;

-- 1. Row count & primary key uniqueness
SELECT
    COUNT(*)                   AS total_rows,
    COUNT(DISTINCT customerID) AS distinct_customers,
    COUNT(*) - COUNT(DISTINCT customerID) AS duplicate_ids
FROM telco_raw;

-- 2. Blank or NULL check on key columns
SELECT
    SUM(customerID IS NULL OR TRIM(customerID) = '')     AS bad_customer_id,
    SUM(gender IS NULL OR TRIM(gender) = '')             AS bad_gender,
    SUM(Contract IS NULL OR TRIM(Contract) = '')         AS bad_contract,
    SUM(PaymentMethod IS NULL OR TRIM(PaymentMethod)='') AS bad_payment,
    SUM(TotalCharges IS NULL OR TRIM(TotalCharges) = '') AS blank_total_charges,
    SUM(Churn IS NULL OR TRIM(Churn) = '')               AS bad_churn
FROM telco_raw;

-- 3. Inspect records with blank TotalCharges (expected: tenure = 0)
SELECT customerID, tenure, MonthlyCharges, TotalCharges, Contract, Churn
FROM telco_raw
WHERE TotalCharges IS NULL OR TRIM(TotalCharges) = '';

-- 4. Categorical domain verification
SELECT Contract, COUNT(*) AS rows_cnt FROM telco_raw GROUP BY Contract ORDER BY rows_cnt DESC;
SELECT InternetService, COUNT(*) AS rows_cnt FROM telco_raw GROUP BY InternetService ORDER BY rows_cnt DESC;
SELECT PaymentMethod, COUNT(*) AS rows_cnt FROM telco_raw GROUP BY PaymentMethod ORDER BY rows_cnt DESC;
SELECT Churn, COUNT(*) AS rows_cnt FROM telco_raw GROUP BY Churn;

-- 5. Numeric range checks
SELECT
    MIN(tenure)         AS min_tenure,
    MAX(tenure)         AS max_tenure,
    MIN(MonthlyCharges) AS min_monthly,
    MAX(MonthlyCharges) AS max_monthly,
    MIN(SeniorCitizen)  AS min_senior,
    MAX(SeniorCitizen)  AS max_senior
FROM telco_raw;
