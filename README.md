<p align="center">
  <img src="Images/README_Dashboard_Preview.png" alt="Customer Churn Analysis Power BI Dashboard" width="100%" />
</p>
<h1 align="center">📊 Customer Churn Analysis &amp; Prediction</h1>
<h3 align="center">An End-to-End Data Analytics &amp; Machine Learning Project</h3>
<p align="center"><strong>Repository Maintainer:</strong> SAI KIRAN BOYA</p>

<p align="center">
  <img src="https://img.shields.io/badge/Microsoft%20Excel-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white" alt="Microsoft Excel">
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge" alt="Matplotlib">
  <img src="https://img.shields.io/badge/Seaborn-4C72B0?style=for-the-badge" alt="Seaborn">
  <img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI">
  <img src="https://img.shields.io/badge/Power%20Query-217346?style=for-the-badge" alt="Power Query">
  <img src="https://img.shields.io/badge/DAX-FFB000?style=for-the-badge&logoColor=black" alt="DAX">
  <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git">
  <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">
</p>

## 📑 Table of Contents

- [Project Overview](#project-overview) · [Business Problem](#business-problem) · [Technologies Used](#technologies-used) · [Dataset Information](#dataset-information)
- [Project Workflow](#project-workflow) · [Power BI Dashboard](#power-bi-dashboard) · [Key Results](#key-results) · [Installation & Execution](#installation-and-execution) · [License](#license)

---

<a id="project-overview"></a>
## 📊 Project Overview

An end-to-end telecom customer churn analytics solution covering **MySQL data cleaning and views**, **Excel validation**, **Random Forest churn prediction in Python**, and an **interactive 3-page Power BI dashboard**. This repository includes local environment setup, SQL validation fixes, portable notebook execution, leak-free model checks, and full documentation in [`VERIFICATION_REPORT.md`](VERIFICATION_REPORT.md).

<a id="business-problem"></a>
## 🎯 Business Problem

Customer churn reduces recurring revenue and increases acquisition costs. The goal is to identify high-risk segments, uncover top churn drivers (contract, service, payment, and reason categories), and score newly joined customers so retention teams can act proactively.

<a id="technologies-used"></a>
## 🛠️ Technologies Used

| Layer | Tools |
| --- | --- |
| **Database** | MySQL `8.0.44` (`db_churn`, cleaning scripts, summary & reporting views) |
| **Spreadsheets** | Microsoft Excel, OpenPyXL `3.1.5` |
| **Data & ML** | Python `3.11`, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, Joblib, Jupyter |
| **BI & Reporting** | Power BI Desktop (`2.161.851.0`), Power Query, DAX |
| **Version Control** | Git & GitHub |

<a id="dataset-information"></a>
## 📂 Dataset Information

| File | Rows | Cols | Purpose |
| --- | ---: | ---: | --- |
| [`Documents/Data/Customer_Data.csv`](Documents/Data/Customer_Data.csv) | 6,418 | 32 | Raw customer data (`Stayed`: 4,275 · `Churned`: 1,732 · `Joined`: 411) |
| [`Excel/Prediction_Data.xlsx`](Excel/Prediction_Data.xlsx) | 6,007 + 411 | 32 | Split sheets: `db_churn vw_churndata` and `db_churn vw_joindata` |
| [`Dataset/Predictions.csv`](Dataset/Predictions.csv) | 381 | 33 | New joiners predicted to churn (`Customer_Status_Predicted = 1`) |

- **Unique IDs:** 6,418 unique `Customer_ID` values (0 duplicates, 0 SQL NULLs).
- **Churn Rate:** **26.99% (`27.0%`)** overall (`1,732 / 6,418` all customers); **28.83%** on the historical `Stayed`/`Churned` cohort (`1,732 / 6,007`).

<a id="project-workflow"></a>
## 🔄 Project Workflow

```mermaid
flowchart LR
    A["Customer_Data.csv"] --> B["MySQL 8.0<br/>db_churn"]
    B --> C["Cleaning & Views<br/>prod_churn"]
    C --> D["Prediction_Data.xlsx"]
    D --> E["Random Forest<br/>(Python / sklearn)"]
    E --> F["Predictions.csv<br/>(381 joiners)"]
    C --> G["Power BI<br/>Dashboard"]
    F --> G
```

<a id="power-bi-dashboard"></a>
## 📈 Power BI Dashboard

<p align="center">
  <img src="Images/Dashboard%20Images/KPIs.png" alt="Power BI Executive KPIs" width="85%" />
</p>
<p align="center">
  <img src="Images/Dashboard%20Images/Churn_Prediction.png" alt="Power BI Churn Prediction Page" width="90%" />
</p>

Full 3-page export (`Summary`, `Churn_Reason`, `Churn_Prediction`): **[`PowerBI/Churn_Analysis.pdf`](PowerBI/Churn_Analysis.pdf)** · Model file: **[`PowerBI/Churn_Analysis.pbix`](PowerBI/Churn_Analysis.pbix)**.

<a id="key-results"></a>
## 💡 Key Results

- **Contract:** Month-to-Month **46.53%** · One Year **11.04%** · Two Year **2.73%**
- **Internet Type:** Fiber Optic **41.10%** · Cable **25.72%** · DSL **19.37%** · None **7.84%**
- **Payment Method:** Mailed Check **37.82%** · Bank Withdrawal **34.43%** · Credit Card **14.80%**
- **Top Churn Categories:** Competitor (**761**), Attitude (**301**), Dissatisfaction (**300**), Price (**196**), Other (**174**)
- **Highest Churn-Rate States:** Jammu & Kashmir (**57.19%**), Assam (**38.13%**), Jharkhand (**34.51%**)

| Model Evaluation (`RandomForestClassifier`, 28 features) | Accuracy | Precision (`1`) | Recall (`1`) | F1 (`1`) | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original Notebooks *(re-executed, 381/381 ID match)* | **0.85** | 0.83 | 0.65 | 0.73 | — |
| Leak-Free Stratified 80/20 *(`keep_default_na=False`)* | **0.8444** | 0.8030 | 0.6110 | 0.6939 | **0.8938** |
| 5-Fold Stratified Cross-Validation | **0.8530 ± 0.0119** | — | — | 0.7144 ± 0.0328 | **0.8962 ± 0.0135** |

| Confusion Matrix (Stratified Leak-Free) | Top Feature Importances |
| :---: | :---: |
| <img src="Python/executed/confusion_matrix_verified.png" alt="Confusion Matrix" width="100%" /> | <img src="Python/executed/feature_importance_verified.png" alt="Feature Importances" width="100%" /> |

<a id="installation-and-execution"></a>
## ⚙️ Installation and Execution

```powershell
git clone https://github.com/saikiranboya955/CUSTOMER-CHURN-ANALYSIS.git
cd CUSTOMER-CHURN-ANALYSIS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python Python/executed/validate_project.py
```

- **Notebooks:** Open [`Python/executed/`](Python/executed/) in Jupyter for portable relative-path execution (original notebooks in `Python/` are preserved).
- **MySQL (`db_churn`):** Import `Documents/Data/Customer_Data.csv` into `churn`, then run scripts in `SQL/` (`Churn.sql` → `null_replace_with_no_yes_others.sql` → `02_Data_Cleaning_Validation.sql` → `03_EDA_Queries.sql` → `04_Create_Views.sql` → `churndata_view.sql` / `joindata_view.sql`).
- **Verification:** See [`VERIFICATION_REPORT.md`](VERIFICATION_REPORT.md) for test outputs, Excel checks, and Power BI notes.

<a id="license"></a>
## 📜 License
License: MIT. See [`LICENSE`](LICENSE) and [`ATTRIBUTION.md`](ATTRIBUTION.md).
