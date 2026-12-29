# Verification Report — Customer Churn Analysis & Prediction

**Author / Maintainer:** SAI KIRAN BOYA (`saikiranboya955`)  
**Verification Date:** 2026-12-29  
**Dataset:** IBM Telco Customer Churn (`data/raw/telco_customer_churn.csv`, Apache License 2.0)

---

## Component Verification Matrix

| Component | Status | Verified Result |
| --- | --- | --- |
| Third-Party Material Removal | PASS | All previous copied source files, screenshots, old `.pbix`, old PDFs/DOCX, old notebooks, old SQL, and unspecified-license CSV removed (`0` lingering references). Backup preserved locally on branch `backup-third-party-reference`. |
| Dataset & License | PASS | Official IBM sample dataset downloaded from `IBM/telco-customer-churn-on-icp4d` (`7,043 × 21`, Apache 2.0). Attribution documented in `DATA_LICENSE.md`. |
| Project License | PASS | New MIT `LICENSE` (`Copyright (c) 2026 SAI KIRAN BOYA`), scoped strictly to original code/assets. |
| Python Modules (`src/`) | PASS | `data_pipeline.py`, `train_model.py`, `generate_visuals.py`, `generate_excel_report.py` executed with `exit code 0`. |
| Jupyter Notebooks (`notebooks/`) | PASS | `01_data_loading_and_cleaning`, `02_eda_and_visualization`, `03_feature_engineering_and_ml`, and `04_churn_risk_scoring` executed end-to-end via `nbclient` with `0` errors. |
| MySQL `8.0.44` (`sql/`) | PASS | All 5 scripts (`01` through `05`) executed cleanly against `db_telco_churn` (`exit code 0`); `telco_raw` (`7,043`), `telco_cleaned` (`7,043`, `11` zero-imputed charges), and 6 views verified. |
| Excel Report (`excel/`) | PASS | `Telco_Churn_Analysis_Report.xlsx` built cleanly (`785,790` bytes, 4 sheets, live Excel formulas, 2 native charts, `276` active high-risk rows). |
| Original Visuals (`images/`) | PASS | 5 charts generated from `src/generate_visuals.py` and visually inspected (zero clipping, zero math-mode text glitches). |
| Power BI Source Assets (`powerbi/`) | READY | `dax_measures.dax`, `power_query.m`, `theme.json`, and `DASHBOARD_GUIDE.md` authored. Binary `.pbix` assembly must be completed interactively in Power BI Desktop. |

---

## Verified Machine Learning Metrics (`data/processed/model_metrics.json`)

- **Split:** Stratified 80/20 (`5,634` train / `1,409` test) + 5-fold Stratified CV on training set.
- **Features:** `6` numeric + `18` categorical (`StandardScaler` + `OneHotEncoder(handle_unknown='ignore')` inside leak-free `Pipeline`).

| Model | CV ROC-AUC | Test Acc | Test Precision | Test Recall | Test F1 | Test ROC-AUC | Confusion Matrix `[[TN, FP], [FN, TP]]` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Gradient Boosting | 0.8484 | 0.8006 | 0.6632 | 0.5053 | 0.5736 | 0.8444 | `[[939, 96], [185, 189]]` |
| Logistic Regression | 0.8476 | 0.8062 | 0.6678 | 0.5374 | 0.5956 | 0.8438 | `[[935, 100], [173, 201]]` |
| Random Forest | 0.8451 | 0.7977 | 0.6529 | 0.5080 | 0.5714 | 0.8399 | `[[934, 101], [184, 190]]` |

- **Active Risk Scoring (`5,174` retained customers, out-of-fold probabilities):**
  - High Risk (`>60%`): **276** customers (**`$21,061.70/month`** recurring)
  - Medium Risk (`30%–60%`): **904** customers
  - Low Risk (`<30%`): **3,994** customers
  - Expected Annual Revenue at Risk: **`$805,554.12`**
