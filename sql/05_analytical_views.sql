-- ============================================================================
-- File    : 05_analytical_views.sql
-- Project : Telco Customer Churn Analysis & Prediction
-- Author  : SAI KIRAN BOYA (saikiranboya955)
-- Purpose : Reporting views for Excel & Power BI consumption
-- Target  : MySQL 8.0+
-- ============================================================================

USE db_telco_churn;

CREATE OR REPLACE VIEW vw_kpi_overview AS
SELECT
    COUNT(*)                                                                 AS total_customers,
    SUM(churn_flag)                                                          AS churned_customers,
    SUM(1 - churn_flag)                                                      AS retained_customers,
    ROUND(AVG(churn_flag) * 100, 2)                                          AS churn_rate_pct,
    ROUND((1 - AVG(churn_flag)) * 100, 2)                                    AS retention_rate_pct,
    ROUND(SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END), 2)  AS monthly_revenue_lost,
    ROUND(AVG(monthly_charges), 2)                                           AS avg_monthly_charges
FROM telco_cleaned;

CREATE OR REPLACE VIEW vw_churn_by_contract AS
SELECT
    contract_type,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    SUM(1 - churn_flag)             AS retained_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN churn_flag = 1 THEN monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost
FROM telco_cleaned
GROUP BY contract_type;

CREATE OR REPLACE VIEW vw_churn_by_payment AS
SELECT
    payment_method,
    is_autopay,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct
FROM telco_cleaned
GROUP BY payment_method, is_autopay;

CREATE OR REPLACE VIEW vw_churn_by_internet AS
SELECT
    internet_service,
    has_security_addon,
    COUNT(*)                        AS total_customers,
    SUM(churn_flag)                 AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2) AS churn_rate_pct
FROM telco_cleaned
GROUP BY internet_service, has_security_addon;

CREATE OR REPLACE VIEW vw_churn_by_tenure AS
SELECT
    tenure_group,
    MIN(tenure_months)                    AS sort_order,
    COUNT(*)                              AS total_customers,
    SUM(churn_flag)                       AS churned_customers,
    SUM(1 - churn_flag)                   AS retained_customers,
    ROUND(AVG(churn_flag) * 100, 2)       AS churn_rate_pct,
    ROUND((1 - AVG(churn_flag)) * 100, 2) AS retention_rate_pct
FROM telco_cleaned
GROUP BY tenure_group;

CREATE OR REPLACE VIEW vw_active_customers AS
SELECT *
FROM telco_cleaned
WHERE churn_flag = 0;
