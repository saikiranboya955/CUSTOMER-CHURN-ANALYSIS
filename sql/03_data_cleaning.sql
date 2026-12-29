-- ============================================================================
-- File    : 03_data_cleaning.sql
-- Project : Telco Customer Churn Analysis & Prediction
-- Author  : SAI KIRAN BOYA (saikiranboya955)
-- Target  : MySQL 8.0+
-- ============================================================================

USE db_telco_churn;

DROP TABLE IF EXISTS telco_cleaned;

CREATE TABLE telco_cleaned AS
SELECT
    TRIM(customerID)                                  AS customer_id,
    TRIM(gender)                                      AS gender,
    SeniorCitizen                                     AS senior_citizen,
    CASE WHEN SeniorCitizen = 1 THEN 'Yes' ELSE 'No' END AS senior_label,
    TRIM(Partner)                                     AS partner,
    TRIM(Dependents)                                  AS dependents,
    tenure                                            AS tenure_months,
    CASE
        WHEN tenure <= 12 THEN '0-12m'
        WHEN tenure <= 24 THEN '13-24m'
        WHEN tenure <= 36 THEN '25-36m'
        WHEN tenure <= 48 THEN '37-48m'
        WHEN tenure <= 60 THEN '49-60m'
        ELSE '61-72m'
    END                                               AS tenure_group,
    TRIM(PhoneService)                                AS phone_service,
    TRIM(MultipleLines)                               AS multiple_lines,
    TRIM(InternetService)                             AS internet_service,
    TRIM(OnlineSecurity)                              AS online_security,
    TRIM(OnlineBackup)                                AS online_backup,
    TRIM(DeviceProtection)                            AS device_protection,
    TRIM(TechSupport)                                 AS tech_support,
    TRIM(StreamingTV)                                 AS streaming_tv,
    TRIM(StreamingMovies)                             AS streaming_movies,
    TRIM(Contract)                                    AS contract_type,
    TRIM(PaperlessBilling)                            AS paperless_billing,
    TRIM(PaymentMethod)                               AS payment_method,
    CASE
        WHEN PaymentMethod LIKE '%automatic%' THEN 'Yes'
        ELSE 'No'
    END                                               AS is_autopay,
    MonthlyCharges                                    AS monthly_charges,
    CASE
        WHEN TotalCharges IS NULL OR TRIM(TotalCharges) = '' THEN 0.00
        ELSE CAST(TRIM(TotalCharges) AS DECIMAL(10,2))
    END                                               AS total_charges,
    (
        (CASE WHEN PhoneService = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN MultipleLines = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN OnlineSecurity = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN OnlineBackup = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN DeviceProtection = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN TechSupport = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN StreamingTV = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN StreamingMovies = 'Yes' THEN 1 ELSE 0 END)
    )                                                 AS service_count,
    CASE
        WHEN OnlineSecurity = 'Yes' OR TechSupport = 'Yes' THEN 'Yes'
        ELSE 'No'
    END                                               AS has_security_addon,
    CASE
        WHEN MonthlyCharges < 35 THEN 'Low (<$35)'
        WHEN MonthlyCharges < 70 THEN 'Standard ($35-$70)'
        WHEN MonthlyCharges < 90 THEN 'High ($70-$90)'
        ELSE 'Premium ($90+)'
    END                                               AS charge_band,
    TRIM(Churn)                                       AS churn,
    CASE WHEN TRIM(Churn) = 'Yes' THEN 1 ELSE 0 END   AS churn_flag
FROM telco_raw;

ALTER TABLE telco_cleaned
    ADD PRIMARY KEY (customer_id);

-- Verify cleaned table
SELECT
    COUNT(*)                              AS cleaned_rows,
    SUM(total_charges = 0)                AS imputed_zero_charges,
    SUM(churn_flag)                       AS churned_customers,
    ROUND(AVG(churn_flag) * 100, 2)       AS churn_rate_pct
FROM telco_cleaned;
