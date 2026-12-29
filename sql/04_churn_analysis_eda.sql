-- ============================================================================
-- File    : 04_churn_analysis_eda.sql
-- Project : Telco Customer Churn Analysis & Prediction
-- Author  : SAI KIRAN BOYA (saikiranboya955)
-- Target  : MySQL 8.0+
-- ============================================================================

USE db_telco_churn;

-- 1. Executive KPIs & revenue exposure
SELECT
    COUNT(*)                                                          AS total_customers,
    SUM(churn_flag)                                                   AS churned_customers,
    SUM(1 - churn_flag)                                               AS retained_customers,
    ROUND(AVG(churn_flag) * 100, 2)                                   AS churn_rate_pct,
    ROUND((1 - AVG(churn_flag)) * 100, 2)                             AS retention_rate_pct,
    ROUND(SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost,
    ROUND(AVG(CASE WHEN churn_flag = 1 THEN monthly_charges END), 2)  AS avg_charge_churned,
    ROUND(AVG(CASE WHEN churn_flag = 0 THEN monthly_charges END), 2)  AS avg_charge_retained
FROM telco_cleaned;

-- 2. Churn by contract type
SELECT
    contract_type,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END), 2) AS monthly_rev_lost
FROM telco_cleaned
GROUP BY contract_type
ORDER BY churn_rate_pct DESC;

-- 3. Churn by payment method
SELECT
    payment_method,
    is_autopay,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct
FROM telco_cleaned
GROUP BY payment_method, is_autopay
ORDER BY churn_rate_pct DESC;

-- 4. Churn by internet service & security add-on
SELECT
    internet_service,
    has_security_addon,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct
FROM telco_cleaned
GROUP BY internet_service, has_security_addon
ORDER BY churn_rate_pct DESC;

-- 5. Retention cohort analysis by tenure group
SELECT
    tenure_group,
    COUNT(*)                                AS total_customers,
    SUM(churn_flag)                         AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2)         AS churn_rate_pct,
    ROUND((1 - AVG(churn_flag)) * 100, 2)   AS retention_rate_pct,
    ROUND(AVG(monthly_charges), 2)          AS avg_monthly_charge
FROM telco_cleaned
GROUP BY tenure_group
ORDER BY MIN(tenure_months);

-- 6. High-value customer segmentation (charge band x contract)
SELECT
    contract_type,
    charge_band,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct
FROM telco_cleaned
GROUP BY contract_type, charge_band
ORDER BY churn_rate_pct DESC
LIMIT 10;

-- 7. Top 10 highest-spend retained customers (loyalty accounts)
SELECT
    customer_id,
    contract_type,
    tenure_months,
    monthly_charges,
    total_charges
FROM telco_cleaned
WHERE churn_flag = 0
ORDER BY total_charges DESC
LIMIT 10;
