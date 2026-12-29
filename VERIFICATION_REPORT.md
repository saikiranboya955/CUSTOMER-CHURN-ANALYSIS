# Verification Report — Customer Churn Analysis

**Verification Date:** 2026-12-29  
**Local Directory:** `D:\CUSTOMER CHURN ANALYSIS`  
**Original Source:** https://github.com/ManjunathGlO/Customer-Churn-Analysis (MIT License, Copyright (c) 2026 Manjunath G L)  
**Destination Repository:** https://github.com/saikiranboya955/CUSTOMER-CHURN-ANALYSIS  
**Verified By:** SAI KIRAN BOYA (`saikiranboya955`)

---

## Summary Matrix

| Component | Status | Notes |
| --- | --- | --- |
| Local Directory & Source Clone | PASS | 94 original files (16.01 MB) copied cleanly into root; zero nested folders; zero imported source `.git` history; all binary files preserved. |
| Git & GitHub Identity | PASS | Git `2.53.0.windows.1`; `user.name=saikiranboya955`; Git Credential Manager authenticated for `saikiranboya955`. Note: `gh` CLI is not installed; Git operations use `http.sslBackend=openssl` for valid TLS verification. |
| Python Environment (`.venv`) | PASS | Python `3.11.9` virtual environment created inside `.venv/`; all dependencies in `requirements.txt` installed cleanly (`pandas 3.1.2`, `numpy 2.4.6`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `scikit-learn 1.9.1`, `joblib 1.6.0`, `openpyxl 3.1.5`, `jupyter 1.1.1`, `ipykernel 7.4.0`, `nbconvert 7.18.0`). |
| Original Notebook Execution | PASS | Both `Churn_Prediction.ipynb` and `Prediction_Model.ipynb` executed end-to-end via `nbclient` into `Python/executed/` with 0 errors using portable relative paths (original notebooks left intact). |
| Predictions Reproduction | PASS | `Python/executed/Predictions_verified.csv` contains **381** rows with **381 / 381 (100%)** exact `Customer_ID` overlap with `Dataset/Predictions.csv`. |
| Leak-Free ML Validation | PASS | Train-only `OrdinalEncoder` + `RandomForestClassifier` pipeline evaluated on both non-stratified & stratified 80/20 splits and 5-fold Stratified CV. |
| MySQL 8.0 (`db_churn`) | PASS | MySQL Server `8.0.44` (`MySQL80`) connected; `db_churn` created; 6,418 rows imported; all scripts executed; column-name bug fixed in `SQL/02_Data_Cleaning_Validation.sql`. |
| Excel Workbook Validation | PASS | `Excel/Prediction_Data.xlsx` opened cleanly with OpenPyXL and Pandas; 0 corruption; union of sheets matches `Customer_Data.csv` exactly (6,418 IDs, 32 columns). |
| Power BI Desktop Install | PASS | Official Microsoft Store package (`9NTXR16HNW1T`, `Microsoft.MicrosoftPowerBIDesktop 2.161.851.0`) installed cleanly (`Status: Ok`). |
| Power BI PBIX Package & Launch | PARTIAL | Zip integrity check passed (`testzip() = None`), layout metadata verified (3 pages, 47 visual containers, 6 model tables), PDF export cross-checked against MySQL/Python KPIs, and `PBIDesktop.exe` launched with `Churn_Analysis.pbix` (`Responding: True`). **Interactive GUI canvas review, DAX measure inspection, and live MySQL/CSV data refresh require manual confirmation inside the open Power BI Desktop window.** |
| Secret Scan | PASS | Checked before commit; no passwords, API keys, tokens, `.env`, or credential files exist in the repository. |

---

## Detailed Verification Results

### 1. Dataset & Excel Cross-Check

- `Documents/Data/Customer_Data.csv`: **6,418** rows × **32** columns, **6,418** unique `Customer_ID` values, **0** duplicate rows/IDs.
  - `Stayed`: **4,275**
  - `Churned`: **1,732** (**26.99%**, shown as **27.0%** in Power BI PDF)
  - `Joined`: **411**
- `Excel/Prediction_Data.xlsx`:
  - `db_churn vw_churndata`: **6,007** rows × **32** columns (`Stayed`: 4,275; `Churned`: 1,732)
  - `db_churn vw_joindata`: **411** rows × **32** columns (`Joined`: 411)
  - `Sheet1`: empty (**0** rows × **0** columns)
  - Overlap between churn and join sheets: **0**; exact ID and column match against `Customer_Data.csv`: **True**.
- `Dataset/Predictions.csv`: **381** unique rows, all in `db_churn vw_joindata` (`Customer_Status = Joined`, `Customer_Status_Predicted = 1`).
  - Breakdown: Female **249**, Male **132**; Month-to-Month **357**, One Year **18**, Two Year **6**; Credit Card **194**, Bank Withdrawal **150**, Mailed Check **37**.

### 2. Python Notebook Execution & ML Metrics

Both notebooks ran inside `.venv` via `nbclient` with outputs saved to `Python/executed/`:

- `Python/executed/Churn_Prediction_executed.ipynb`: **0 errors**
- `Python/executed/Prediction_Model_executed.ipynb`: **0 errors**

| Run | Accuracy | Precision (1) | Recall (1) | F1 (1) | ROC-AUC | Confusion Matrix |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Original notebooks (re-executed) | 0.85 | 0.83 | 0.65 | 0.73 | — | `[[791, 50], [125, 236]]` |
| Non-stratified 80/20 (leak-free encoder) | 0.8453 | 0.8136 | 0.6288 | 0.7094 | 0.8982 | `[[789, 52], [134, 227]]` |
| Stratified 80/20 (leak-free encoder) | 0.8444 | 0.8030 | 0.6110 | 0.6939 | 0.8938 | `[[803, 52], [135, 212]]` |
| 5-Fold Stratified CV | 0.8530 ± 0.0119 | — | — | 0.7144 ± 0.0328 | 0.8962 ± 0.0135 | — |

### 3. MySQL 8.0.44 Execution (`db_churn`)

- Imported `Customer_Data.csv` into `db_churn.churn`: **6,418** rows.
- `SQL/Churn.sql` (`ALTER TABLE` column typing): **PASS** (exit code 0; verified all `VARCHAR` widths accommodate maximum CSV string lengths — e.g., `Churn_Reason` max 41 vs `VARCHAR(50)`).
- `SQL/null_check.sql` (blank counts): **PASS** — `Value_Deal`: 3,548; `Multiple_Lines`: 622; internet add-on columns: 1,390 each; `Churn_Category`/`Churn_Reason`: 4,686 each.
- `SQL/null_replace_01.sql` (SQL NULL counts): **PASS** — 0 SQL NULLs.
- `SQL/null_replace_with_no_yes_others.sql` (create `prod_churn`): **PASS** (`Stayed`: 4,275; `Churned`: 1,732; `Joined`: 411).
- `SQL/02_Data_Cleaning_Validation.sql`:
  - **Initial run failed** with `ERROR 1054 (42S22) at line 114: Unknown column 'Tenure' in 'field list'` (also lines 181–182).
  - **Fixed** 3 occurrences of `Tenure` → `Tenure_in_Months` and re-ran cleanly: **PASS** (exit code 0).
  - Tenure churn breakdown: `0-12 Months`: 693, `13-24 Months`: 507, `25-48 Months`: 532 (max tenure in data is 36 months).
- `SQL/03_EDA_Queries.sql`: **PASS** (exit code 0).
- `SQL/04_Create_Views.sql`: **PASS** (exit code 0; created 7 views).
- `SQL/churndata_view.sql` & `SQL/joindata_view.sql` (from cleaned `prod_churn`): **PASS** (`vw_ChurnData`: 6,007 rows, 3,297 `'None'` `Value_Deal`; `vw_JoinData`: 411 rows, 251 `'None'` `Value_Deal`).
- Numeric ranges in `prod_churn`: `Age` 18–85, `Tenure_in_Months` 1–36, `Monthly_Charge` −10.00 to 118.75, `Total_Revenue` 21.36–11,979.34.

### 4. Power BI Verification

- **Installed Package:** `Microsoft.MicrosoftPowerBIDesktop` v`2.161.851.0` via official Microsoft Store (`9NTXR16HNW1T`), `Status: Ok`.
- **PBIX Structural Verification:**
  - `PowerBI/Churn_Analysis.pbix` (1,211,521 bytes), zip integrity check: **PASS** (`testzip() = None`).
  - Pages: `Summary` (34 visuals), `Churn_Reason` (1 visual), `Churn_Prediction` (12 visuals).
  - Model diagram tables: `db_churn prod_churn`, `tbl_Measures`, `mapping_AgeGrp`, `mapping_TenureGrp`, `prod_Services`, `Predictions`.
- **PDF Preview Cross-Check:** `PowerBI/Churn_Analysis.pdf` KPIs match MySQL and Python exactly (`Total Customers`: 6,418; `New Joiners`: 411; `Total Churn`: 1,732; `Churn Rate`: 27.0%; `Predicted Churners`: 381).
- **GUI Launch:** Launched `Churn_Analysis.pbix` in `PBIDesktop.exe` (PID running, `Responding: True`).

---

## Warnings & Known Issues in Original Source Files

1. **Hardcoded paths in original notebooks:** Both `Python/Churn_Prediction.ipynb` and `Python/Prediction_Model.ipynb` reference `D:\Data_Analyst\Churn_Analysis\...` (preserved verbatim; use `Python/executed/` for portable execution).
2. **`Pandas4Warning` on `select_dtypes(include=['object'])`:** Raised under Pandas 3.1.2 when encoding string columns in both notebooks; execution still succeeds.
3. **Default `NaN` parsing of literal `"None"`:** `pd.read_excel()` parses `"None"` in `Value_Deal` (3,297 rows) and `Internet_Type` (1,223 rows) as `NaN` unless `keep_default_na=False` is passed.
4. **Pre-split `LabelEncoder` fitting:** Original notebooks fit `LabelEncoder` before `train_test_split`. Leak-free train-only fitting results are reported alongside original results above.
5. **Template text artifact:** `Python/Churn_Prediction.ipynb` markdown cells occasionally mention "HR Analytics / employee attrition" despite modeling telecom churn.
6. **Unused `joblib` import:** Both notebooks import `joblib` without calling `joblib.dump()`.
7. **Negative `Monthly_Charge` values:** Minimum `Monthly_Charge` in `Customer_Data.csv` is `-10.00` (source dataset billing adjustments/credits).
8. **Empty/incomplete SQL file:** `SQL/Total Customers.sql` contains only `use db_churn;`.
9. **View source discrepancy:** `SQL/04_Create_Views.sql` builds `vw_ChurnData` / `vw_JoinData` from raw `churn`, whereas `SQL/churndata_view.sql` / `SQL/joindata_view.sql` build them from cleaned `prod_churn`.
10. **Power Query DAX doc typo:** `Documents/Codes, Queries & DAX/Power Query Transformations & Measures.docx` writes `TenureGrpSorting` referencing `[Tenure_in_Months]` instead of `[Tenure Group]`.
11. **GitHub CLI / TLS note:** `gh` CLI is not installed on this machine; Git's default `schannel` backend reported `SEC_E_UNTRUSTED_ROOT` for GitHub's Let's Encrypt certificate chain, whereas `git -c http.sslBackend=openssl` verifies the TLS certificate cleanly.

---

## Remaining Manual Verification Steps

1. **Interactive Power BI Desktop check:** In the open Power BI Desktop window displaying `PowerBI/Churn_Analysis.pbix`, review all 3 report pages interactively, inspect DAX measures in `tbl_Measures`, and (if refreshing data) update the data source paths to point to your local MySQL `db_churn` database and `Dataset/Predictions.csv`.
2. **Optional GitHub CLI install:** Install GitHub CLI (`winget install GitHub.cli`) if you want `gh` commands in future workflows.
