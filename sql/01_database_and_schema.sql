-- ============================================================================
-- File    : 01_database_and_schema.sql
-- Project : Telco Customer Churn Analysis & Prediction
-- Author  : SAI KIRAN BOYA (saikiranboya955)
-- License : MIT (Dataset: IBM Telco Customer Churn, Apache 2.0)
-- Target  : MySQL 8.0+
-- ============================================================================

CREATE DATABASE IF NOT EXISTS db_telco_churn
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE db_telco_churn;

DROP TABLE IF EXISTS telco_raw;

CREATE TABLE telco_raw (
    customerID       VARCHAR(20)  NOT NULL,
    gender           VARCHAR(10)  NOT NULL,
    SeniorCitizen    TINYINT      NOT NULL,
    Partner          VARCHAR(5)   NOT NULL,
    Dependents       VARCHAR(5)   NOT NULL,
    tenure           INT          NOT NULL,
    PhoneService     VARCHAR(5)   NOT NULL,
    MultipleLines    VARCHAR(25)  NOT NULL,
    InternetService  VARCHAR(20)  NOT NULL,
    OnlineSecurity   VARCHAR(25)  NOT NULL,
    OnlineBackup     VARCHAR(25)  NOT NULL,
    DeviceProtection VARCHAR(25)  NOT NULL,
    TechSupport      VARCHAR(25)  NOT NULL,
    StreamingTV      VARCHAR(25)  NOT NULL,
    StreamingMovies  VARCHAR(25)  NOT NULL,
    Contract         VARCHAR(20)  NOT NULL,
    PaperlessBilling VARCHAR(5)   NOT NULL,
    PaymentMethod    VARCHAR(35)  NOT NULL,
    MonthlyCharges   DECIMAL(8,2) NOT NULL,
    TotalCharges     VARCHAR(20)  NULL,     -- Loaded as text to catch blank strings
    Churn            VARCHAR(5)   NOT NULL,
    PRIMARY KEY (customerID)
);

-- Example bulk load (enable local_infile or use MySQL Workbench Import Wizard):
-- LOAD DATA LOCAL INFILE 'data/raw/telco_customer_churn.csv'
-- INTO TABLE telco_raw
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS;
