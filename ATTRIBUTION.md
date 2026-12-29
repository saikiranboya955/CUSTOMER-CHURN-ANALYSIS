# Attribution & Source Credit

This repository is based on the open-source **Customer Churn Analysis & Prediction** project created by **Manjunath G L** and distributed under the **MIT License**.

## Original Source Repository

- **Project Name:** Customer-Churn-Analysis
- **Original Author:** Manjunath G L
- **Author GitHub:** https://github.com/ManjunathGlO
- **Author LinkedIn:** https://www.linkedin.com/in/manjunathgl/
- **Original Repository URL:** https://github.com/ManjunathGlO/Customer-Churn-Analysis
- **License:** MIT License (`Copyright (c) 2026 Manjunath G L`) — preserved verbatim in [LICENSE](LICENSE)

## Original Source Material (Unmodified / Preserved)

The following directories and files originate from the source repository:

- `Dataset/Predictions.csv`
- `Documents/Data/Customer_Data.csv`
- `Documents/Codes, Queries & DAX/*.docx`
- `Excel/Prediction_Data.xlsx`
- `Images/` (Dashboard, Python, and SQL output screenshots)
- `PowerBI/Churn_Analysis.pbix` and `PowerBI/Churn_Analysis.pdf`
- `Python/Churn_Prediction.ipynb` and `Python/Prediction_Model.ipynb`
- `Report/Customer_Churn_Analysis_&_Prediction_Project_Report.pdf` and `Report/Customer_Churn_Analysis_Report.docx`
- `SQL/*.sql`
- `LICENSE`

## Modifications & Additions by SAI KIRAN BOYA (`saikiranboya955`)

In accordance with the MIT License, the following additions and reproducibility updates were made on top of the original project without altering the original author's copyright notice:

- Added `requirements.txt` specifying actual Python dependencies for reproducible virtual environment setup.
- Added `.gitignore` to exclude virtual environments, caches, credentials, and temporary files.
- Added `ATTRIBUTION.md` documenting original authorship and modifications.
- Added `VERIFICATION_REPORT.md` documenting verified execution results, dataset/Excel validation, SQL checks, Power BI status, and known issues in the original scripts.
- Fixed a column-name bug in `SQL/02_Data_Cleaning_Validation.sql` (3 occurrences of `Tenure` updated to `Tenure_in_Months` to match the actual table schema).
- Added `Python/executed/` containing executed/validated notebook copies (`Churn_Prediction_executed.ipynb`, `Prediction_Model_executed.ipynb`) with portable relative paths, `validate_project.py`, `Predictions_verified.csv`, `validation_summary.json`, and verified result charts (while preserving the original source notebooks intact).
- Updated `README.md` with clear source attribution, license notice, reproducible Windows setup instructions, and verified project findings.
- Added a clean Git history on `https://github.com/saikiranboya955/CUSTOMER-CHURN-ANALYSIS`.
