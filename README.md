<p align="center">
  <img src="images/dashboard_preview.png" alt="Telco Customer Churn Analysis Dashboard" width="100%" />
</p>
<h1 align="center">📊 Customer Churn Analysis &amp; Prediction</h1>
<h3 align="center">SAI KIRAN BOYA — End-to-End Data Analytics &amp; Machine Learning Project</h3>

<p align="center">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn">
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge" alt="Matplotlib">
  <img src="https://img.shields.io/badge/Seaborn-4C72B0?style=for-the-badge" alt="Seaborn">
  <img src="https://img.shields.io/badge/Microsoft%20Excel-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white" alt="Microsoft Excel">
  <img src="https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI">
  <img src="https://img.shields.io/badge/DAX-FFB000?style=for-the-badge&logoColor=black" alt="DAX">
  <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git">
</p>

## 📑 Table of Contents

[Overview](#project-overview) · [Business Problem](#business-problem) · [Dataset](#dataset-information) · [Workflow](#project-workflow) · [SQL](#sql-analysis) · [Python & ML](#python-eda--machine-learning) · [Excel & Power BI](#excel--power-bi) · [Results](#key-results) · [Installation](#installation) · [License](#license)

---

<a id="project-overview"></a>
## 📊 Project Overview

An independently built end-to-end telecommunications customer churn analytics and prediction project by **SAI KIRAN BOYA**. It covers automated data cleaning, MySQL schema & analytical views, Python EDA, leak-free Scikit-learn model comparison (Logistic Regression, Random Forest, Gradient Boosting), probability-based retention risk scoring, a formula-driven Excel executive report, and Power BI source assets (`dax_measures.dax`, `power_query.m`, `theme.json`).

<a id="business-problem"></a>
## 🎯 Business Problem

Subscription telecom providers lose significant recurring revenue when customers cancel. This project quantifies revenue exposure (`$139,130.85/month` lost among churned customers), isolates key churn drivers, and prioritizes currently retained accounts at highest churn risk for proactive retention outreach.

<a id="dataset-information"></a>
## 📂 Dataset Information

| Source | File | Rows | Cols | License |
| --- | --- | ---: | ---: | --- |
| Official IBM Telco Sample | [`data/raw/telco_customer_churn.csv`](data/raw/telco_customer_churn.csv) | 7,043 | 21 | Apache 2.0 ([`DATA_LICENSE.md`](DATA_LICENSE.md)) |
| Cleaned & Engineered | [`data/processed/telco_churn_cleaned.csv`](data/processed/telco_churn_cleaned.csv) | 7,043 | 29 | Project MIT |
| Scored Risk Output | [`data/processed/churn_risk_predictions.csv`](data/processed/churn_risk_predictions.csv) | 7,043 | 16 | Project MIT |

- **Data Quality:** `0` duplicate IDs, `11` blank `TotalCharges` strings (all `tenure == 0`, imputed to `$0.00`).
- **Target Balance:** `1,869` churned (**26.54%**) vs. `5,174` retained (**73.46%**).

<a id="project-workflow"></a>
## 🔄 Project Workflow

```mermaid
flowchart LR
    A["IBM Telco CSV<br/>(7,043 rows)"] --> B["MySQL 8.0<br/>sql/01..05"]
    A --> C["Python Pipeline<br/>src/data_pipeline.py"]
    C --> D["EDA & Notebooks<br/>notebooks/01..04"]
    C --> E["3-Model ML CV<br/>src/train_model.py"]
    E --> F["Risk Scoring CSV<br/>(276 high-risk active)"]
    C --> G["Excel Report<br/>Live Formulas + Charts"]
    F --> G
    C --> H["Power BI Assets<br/>DAX · M · Theme"]
    F --> H
```

<a id="sql-analysis"></a>
## 🗄️ SQL Analysis (MySQL 8.0)

Original SQL scripts in [`sql/`](sql/) executed end-to-end against `db_telco_churn`:
- `01_database_and_schema.sql` — Database creation and typed `telco_raw` staging table
- `02_data_quality_checks.sql` — Uniqueness, blank/NULL audit, domain & range validation
- `03_data_cleaning.sql` — Builds `telco_cleaned` with tenure bands, charge bands, autopay & security add-on flags
- `04_churn_analysis_eda.sql` — Revenue loss, contract, payment, internet × security, retention cohorts & top accounts
- `05_analytical_views.sql` — 6 reusable views (`vw_kpi_overview`, `vw_churn_by_contract`, `vw_churn_by_payment`, `vw_churn_by_internet`, `vw_churn_by_tenure`, `vw_active_customers`)

<a id="python-eda--machine-learning"></a>
## 🐍 Python EDA & Machine Learning

| Notebook | Purpose |
| --- | --- |
| [`01_data_loading_and_cleaning.ipynb`](notebooks/01_data_loading_and_cleaning.ipynb) | Raw loading, quality audit, feature engineering, cleaned CSV export |
| [`02_eda_and_visualization.ipynb`](notebooks/02_eda_and_visualization.ipynb) | Churn breakdowns across contracts, internet, add-ons, payments, and tenure |
| [`03_feature_engineering_and_ml.ipynb`](notebooks/03_feature_engineering_and_ml.ipynb) | Leak-free `Pipeline` comparison (5-fold Stratified CV + 80/20 test split) |
| [`04_churn_risk_scoring.ipynb`](notebooks/04_churn_risk_scoring.ipynb) | Out-of-fold risk scoring of `5,174` active customers & outreach prioritization |

| Churn Drivers EDA | Charges & Tenure Distributions |
| :---: | :---: |
| <img src="images/eda_churn_drivers.png" alt="Churn Drivers EDA" width="100%" /> | <img src="images/eda_charges_and_tenure.png" alt="Charges and Tenure" width="100%" /> |

<a id="excel--power-bi"></a>
## 📈 Excel Report & Power BI Assets

- **Excel Executive Report:** [`excel/Telco_Churn_Analysis_Report.xlsx`](excel/Telco_Churn_Analysis_Report.xlsx) — 4 sheets (`Executive Dashboard`, `Cleaned Data`, `High-Risk Customers`, `Model Summary`) powered by live Excel formulas (`COUNTIF`, `COUNTIFS`, `SUMIF`, `AVERAGEIF`) and native bar charts.
- **Power BI Source Assets:** [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax), [`powerbi/power_query.m`](powerbi/power_query.m), [`powerbi/theme.json`](powerbi/theme.json), and [`powerbi/DASHBOARD_GUIDE.md`](powerbi/DASHBOARD_GUIDE.md) to build and save a custom `.pbix` in Power BI Desktop.

<a id="key-results"></a>
## 💡 Key Results

- **Contract:** Month-to-month **42.71%** (`1,655 / 3,875`) · One year **11.27%** · Two year **2.83%**
- **Internet × Security Add-on:** Fiber optic **without** OnlineSecurity/TechSupport = **55.01%** churn vs. **with** add-on = **24.49%**
- **Payment Method:** Electronic check **45.29%** vs. Credit card auto-pay **15.24%**
- **Retention Cohort:** `0-12m` **47.44%** churn (`52.56%` retained) → `61-72m` **6.61%** churn (`93.39%` retained)
- **Active Customer Risk (5,174 retained):** **276 High-Risk** (`>60%` prob., **`$21,061.70/mo`** recurring), **904 Medium-Risk**, **$805,554.12** expected annual revenue at risk

| Model (Leak-Free Pipeline, 24 features) | CV ROC-AUC | Test Acc | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Gradient Boosting** *(selected)* | **0.8484** | 0.8006 | 0.6632 | 0.5053 | 0.5736 | **0.8444** |
| **Logistic Regression** | 0.8476 | **0.8062** | **0.6678** | **0.5374** | **0.5956** | 0.8438 |
| **Random Forest** | 0.8451 | 0.7977 | 0.6529 | 0.5080 | 0.5714 | 0.8399 |

| Confusion Matrix & ROC Curves | Top 15 Feature Importances |
| :---: | :---: |
| <img src="images/model_evaluation.png" alt="Model Evaluation" width="100%" /> | <img src="images/feature_importance.png" alt="Feature Importance" width="100%" /> |

<a id="installation"></a>
## ⚙️ Installation & Execution

```powershell
git clone https://github.com/saikiranboya955/CUSTOMER-CHURN-ANALYSIS.git
cd CUSTOMER-CHURN-ANALYSIS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m src.data_pipeline
python -m src.train_model
python -m src.generate_visuals
python -m src.generate_excel_report
```

See [`VERIFICATION_REPORT.md`](VERIFICATION_REPORT.md) for full execution logs across Python, MySQL, Excel, and Power BI setup.

<a id="license"></a>
## 📜 License

Code, SQL, notebooks, Excel generators, charts, and documentation are © 2026 **SAI KIRAN BOYA** under the **MIT License** ([`LICENSE`](LICENSE)).  
The IBM Telco Customer Churn sample dataset is governed by the **Apache License 2.0** ([`DATA_LICENSE.md`](DATA_LICENSE.md)).
