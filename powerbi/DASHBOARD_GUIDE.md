# Power BI Dashboard Build Guide

**Author:** SAI KIRAN BOYA (`saikiranboya955`)

Because Power BI `.pbix` files store a proprietary binary data model, this folder supplies the complete original source assets to assemble your own `.pbix` cleanly in **Power BI Desktop**:

- `power_query.m` — Power Query M transformation script (with sort keys)
- `dax_measures.dax` — All KPI, retention, revenue, and ML risk measures
- `theme.json` — Custom dark analytics theme

## Step-by-Step Build Instructions

1. Open **Power BI Desktop**.
2. Import the theme: **View → Themes → Browse for themes** → select `powerbi/theme.json`.
3. Load data via **Get Data → Text/CSV** (or MySQL `db_telco_churn`):
   - `data/processed/telco_churn_cleaned.csv` → rename query to `telco_cleaned` (or paste `power_query.m` into Advanced Editor).
   - `data/processed/churn_risk_predictions.csv` → rename query to `churn_risk_predictions`.
4. Set sort-by columns in **Table View**:
   - `TenureGroup` → Sort by column `TenureSort`.
   - `ChargeBand` → Sort by column `ChargeBandSort`.
5. Create a **1-to-1 relationship** in **Model View**: `telco_cleaned[customerID]` ↔ `churn_risk_predictions[customerID]`.
6. Create a new blank table `_Measures` (**Enter Data**) and add measures from `powerbi/dax_measures.dax`.
7. Build **3 report pages**:
   - **Page 1 — Executive Overview:** KPI cards (`Total Customers`, `Churned Customers`, `Churn Rate`, `Retention Rate`, `Monthly Revenue Lost`), Churn Rate by `Contract`, `InternetService`, `PaymentMethod`, `TenureGroup`, and slicers for `Contract`, `InternetService`, `SeniorCitizenLabel`.
   - **Page 2 — Retention & Drivers:** Clustered bar charts for `HasSecurityAddon`, `ChargeBand`, `ServiceCount`, `PaperlessBilling`, and `IsAutoPay`; scatter plot (`tenure` vs `MonthlyCharges` colored by `Churn`).
   - **Page 3 — ML Risk Scoring:** KPI cards (`Active Customers Scored`, `Active High-Risk Customers`, `Expected Annual Revenue at Risk`), Risk Tier donut/bar, and sorted table of high-risk active customers (`customerID`, `Contract`, `tenure`, `MonthlyCharges`, `ChurnProbability`, `EstimatedAnnualRevenueAtRisk`).
8. Save as `powerbi/Telco_Churn_Dashboard.pbix`, export screenshot to `images/powerbi_dashboard.png`, and update `README.md` with your live dashboard image.
