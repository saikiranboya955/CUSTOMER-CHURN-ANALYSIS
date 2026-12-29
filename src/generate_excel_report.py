"""Generate a formula-driven executive Excel workbook with native charts.

Author: SAI KIRAN BOYA (saikiranboya955)
License: MIT
"""
from __future__ import annotations

import json
from pathlib import Path
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

from src.data_pipeline import CLEANED_DATA_PATH, ROOT_DIR
from src.train_model import METRICS_PATH, PREDICTIONS_PATH

EXCEL_OUT = ROOT_DIR / "excel" / "Telco_Churn_Analysis_Report.xlsx"

NAVY = "1B365D"
BLUE = "2B6CB0"
LIGHT_BLUE = "EBF3FA"
LIGHT_GRAY = "F5F7FA"
BORDER_COLOR = "CBD5E0"
RED = "C53030"
GREEN = "2F855A"

THIN_BORDER = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)


def _style_header(ws, row: int, start_col: int, end_col: int, bg: str = NAVY):
    fill = PatternFill("solid", fgColor=bg)
    font = Font(bold=True, color="FFFFFF", size=11)
    for c in range(start_col, end_col + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def _autofit(ws, max_width: int = 34):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        width = 0
        for cell in col[:80]:
            if cell.value is not None:
                width = max(width, len(str(cell.value)))
        ws.column_dimensions[letter].width = min(max(width + 3, 12), max_width)


def build_excel_report(out_path: Path = EXCEL_OUT) -> Path:
    df = pd.read_csv(CLEANED_DATA_PATH)
    preds = pd.read_csv(PREDICTIONS_PATH)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()

    # Tab 1: Executive Dashboard (created first so it opens as default sheet)
    ws_dash = wb.active
    ws_dash.title = "Executive Dashboard"
    ws_dash.views.sheetView[0].showGridLines = False

    # Tab 2: Cleaned Data (formula source)
    ws_data = wb.create_sheet("Cleaned Data")
    data_cols = [
        "customerID", "gender", "SeniorCitizenLabel", "Partner", "Dependents",
        "tenure", "TenureGroup", "PhoneService", "MultipleLines", "InternetService",
        "OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport",
        "StreamingTV", "StreamingMovies", "Contract", "PaperlessBilling",
        "PaymentMethod", "MonthlyCharges", "TotalCharges", "ServiceCount",
        "HasSecurityAddon", "IsAutoPay", "Churn", "ChurnFlag",
    ]
    ws_data.append(data_cols)
    _style_header(ws_data, 1, 1, len(data_cols))
    for row in df[data_cols].itertuples(index=False, name=None):
        ws_data.append(list(row))
    n_rows = len(df) + 1
    ws_data.freeze_panes = "A2"
    ws_data.auto_filter.ref = f"A1:{get_column_letter(len(data_cols))}{n_rows}"

    # Column letter mapping in 'Cleaned Data'
    col_map = {c: get_column_letter(i + 1) for i, c in enumerate(data_cols)}
    data_sheet = "'Cleaned Data'"

    # Build Executive Dashboard title & KPI formula cards
    ws_dash.merge_cells("B2:I2")
    title = ws_dash["B2"]
    title.value = "Telco Customer Churn Analysis — Executive Report"
    title.font = Font(bold=True, size=18, color="FFFFFF")
    title.fill = PatternFill("solid", fgColor=NAVY)
    title.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[2].height = 36

    ws_dash.merge_cells("B3:I3")
    sub = ws_dash["B3"]
    sub.value = "Author: SAI KIRAN BOYA  |  Source: IBM Telco Customer Churn (Apache 2.0)  |  Live Excel Formulas"
    sub.font = Font(italic=True, size=10, color="4A5568")
    sub.fill = PatternFill("solid", fgColor=LIGHT_BLUE)
    sub.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[3].height = 22

    # KPI Row (B5:I6) — all live formulas pointing to 'Cleaned Data'
    kpis = [
        ("B", "C", "Total Customers", f"=COUNTA({data_sheet}!${col_map['customerID']}$2:${col_map['customerID']}${n_rows})", "#,##0"),
        ("D", "E", "Churned Customers", f"=COUNTIF({data_sheet}!${col_map['Churn']}$2:${col_map['Churn']}${n_rows},\"Yes\")", "#,##0"),
        ("F", "G", "Churn Rate", "=D6/B6", "0.0%"),
        ("H", "I", "Monthly Rev Lost", f"=SUMIF({data_sheet}!${col_map['Churn']}$2:${col_map['Churn']}${n_rows},\"Yes\",{data_sheet}!${col_map['MonthlyCharges']}$2:${col_map['MonthlyCharges']}${n_rows})", "$#,##0.00"),
    ]
    ws_dash.row_dimensions[5].height = 20
    ws_dash.row_dimensions[6].height = 34
    for c1, c2, lbl, formula, num_fmt in kpis:
        ws_dash.merge_cells(f"{c1}5:{c2}5")
        ws_dash.merge_cells(f"{c1}6:{c2}6")
        lc = ws_dash[f"{c1}5"]
        lc.value = lbl
        lc.font = Font(bold=True, size=10, color="FFFFFF")
        lc.fill = PatternFill("solid", fgColor=BLUE)
        lc.alignment = Alignment(horizontal="center", vertical="center")
        vc = ws_dash[f"{c1}6"]
        vc.value = formula
        vc.font = Font(bold=True, size=16, color=NAVY)
        vc.fill = PatternFill("solid", fgColor=LIGHT_GRAY)
        vc.alignment = Alignment(horizontal="center", vertical="center")
        vc.number_format = num_fmt
        for r in (5, 6):
            for col_l in (c1, c2):
                ws_dash[f"{col_l}{r}"].border = THIN_BORDER

    # Helper to write formula-driven segment tables on Executive Dashboard
    def write_segment_table(start_row: int, col_name: str, categories: list[str], title_txt: str):
        ws_dash.cell(row=start_row, column=2, value=title_txt).font = Font(bold=True, size=12, color=NAVY)
        hdr_row = start_row + 1
        headers = [col_name, "Customers", "Churned", "Retained", "Churn Rate", "Avg Monthly ($)"]
        for idx, h in enumerate(headers, start=2):
            ws_dash.cell(row=hdr_row, column=idx, value=h)
        _style_header(ws_dash, hdr_row, 2, 7)

        src_col = f"{data_sheet}!${col_map[col_name]}$2:${col_map[col_name]}${n_rows}"
        ch_col = f"{data_sheet}!${col_map['Churn']}$2:${col_map['Churn']}${n_rows}"
        mc_col = f"{data_sheet}!${col_map['MonthlyCharges']}$2:${col_map['MonthlyCharges']}${n_rows}"

        for offset, cat in enumerate(categories, start=1):
            r = hdr_row + offset
            ws_dash.cell(row=r, column=2, value=cat).alignment = Alignment(horizontal="left")
            ws_dash.cell(row=r, column=3, value=f"=COUNTIF({src_col},B{r})").number_format = "#,##0"
            ws_dash.cell(row=r, column=4, value=f"=COUNTIFS({src_col},B{r},{ch_col},\"Yes\")").number_format = "#,##0"
            ws_dash.cell(row=r, column=5, value=f"=C{r}-D{r}").number_format = "#,##0"
            ws_dash.cell(row=r, column=6, value=f"=IF(C{r}>0,D{r}/C{r},0)").number_format = "0.0%"
            ws_dash.cell(row=r, column=7, value=f"=AVERAGEIF({src_col},B{r},{mc_col})").number_format = "$#,##0.00"
            for cc in range(2, 8):
                ws_dash.cell(row=r, column=cc).border = THIN_BORDER
                if offset % 2 == 0:
                    ws_dash.cell(row=r, column=cc).fill = PatternFill("solid", fgColor=LIGHT_GRAY)
        end_row = hdr_row + len(categories)
        return hdr_row, end_row

    # Table 1: Contract
    h1, e1 = write_segment_table(8, "Contract", ["Month-to-month", "One year", "Two year"], "Churn Breakdown by Contract Type")
    ch1 = BarChart()
    ch1.type = "col"
    ch1.title = "Churn Rate by Contract"
    ch1.y_axis.number_format = "0%"
    ch1.add_data(Reference(ws_dash, min_col=6, min_row=h1, max_row=e1), titles_from_data=True)
    ch1.set_categories(Reference(ws_dash, min_col=2, min_row=h1 + 1, max_row=e1))
    ch1.series[0].graphicalProperties.solidFill = RED
    ch1.legend = None
    ch1.width = 13
    ch1.height = 7.2
    ws_dash.add_chart(ch1, "I8")

    # Table 2: Internet Service
    h2, e2 = write_segment_table(15, "InternetService", ["Fiber optic", "DSL", "No"], "Churn Breakdown by Internet Service")

    # Table 3: Payment Method
    h3, e3 = write_segment_table(22, "PaymentMethod", ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"], "Churn Breakdown by Payment Method")
    ch2 = BarChart()
    ch2.type = "bar"
    ch2.title = "Churn Rate by Payment Method"
    ch2.x_axis.number_format = "0%"
    ch2.add_data(Reference(ws_dash, min_col=6, min_row=h3, max_row=e3), titles_from_data=True)
    ch2.set_categories(Reference(ws_dash, min_col=2, min_row=h3 + 1, max_row=e3))
    ch2.series[0].graphicalProperties.solidFill = BLUE
    ch2.legend = None
    ch2.width = 13
    ch2.height = 7.5
    ws_dash.add_chart(ch2, "I20")

    # Table 4: Tenure Group
    h4, e4 = write_segment_table(30, "TenureGroup", ["0-12m", "13-24m", "25-36m", "37-48m", "49-60m", "61-72m"], "Churn Breakdown by Tenure Band")

    for col_l, w in [("A", 3), ("B", 27), ("C", 12), ("D", 12), ("E", 12), ("F", 13), ("G", 16), ("H", 3), ("I", 20)]:
        ws_dash.column_dimensions[col_l].width = w

    # Tab 3: High-Risk Active Customers
    ws_risk = wb.create_sheet("High-Risk Customers")
    active_high = preds[(preds["Churn"] == "No") & (preds["RiskTier"] == "High Risk")].copy()
    risk_cols = [
        "customerID", "tenure", "TenureGroup", "Contract", "InternetService",
        "PaymentMethod", "MonthlyCharges", "TotalCharges", "ChurnProbability",
        "RiskTier", "EstimatedAnnualRevenueAtRisk",
    ]
    ws_risk.append(risk_cols)
    _style_header(ws_risk, 1, 1, len(risk_cols), bg=RED)
    for row in active_high[risk_cols].itertuples(index=False, name=None):
        ws_risk.append(list(row))
    for r in range(2, len(active_high) + 2):
        ws_risk.cell(row=r, column=7).number_format = "$#,##0.00"
        ws_risk.cell(row=r, column=8).number_format = "$#,##0.00"
        ws_risk.cell(row=r, column=9).number_format = "0.0%"
        ws_risk.cell(row=r, column=11).number_format = "$#,##0.00"
    ws_risk.freeze_panes = "A2"
    ws_risk.auto_filter.ref = f"A1:{get_column_letter(len(risk_cols))}{len(active_high)+1}"
    _autofit(ws_risk)

    # Tab 4: Model Summary
    ws_ml = wb.create_sheet("Model Summary")
    ml_hdr = ["Model", "CV Accuracy", "CV ROC-AUC", "Test Accuracy", "Test Precision", "Test Recall", "Test F1", "Test ROC-AUC"]
    ws_ml.append(ml_hdr)
    _style_header(ws_ml, 1, 1, len(ml_hdr), bg=GREEN)
    for name, m in metrics["models"].items():
        ws_ml.append([
            name,
            m["cv_accuracy_mean"],
            m["cv_roc_auc_mean"],
            m["test_accuracy"],
            m["test_precision"],
            m["test_recall"],
            m["test_f1"],
            m["test_roc_auc"],
        ])
    for r in range(2, len(metrics["models"]) + 2):
        for c in range(2, 9):
            ws_ml.cell(row=r, column=c).number_format = "0.0000"
            ws_ml.cell(row=r, column=c).border = THIN_BORDER
    _autofit(ws_ml)
    _autofit(ws_data, max_width=24)

    wb.save(out_path)
    return out_path


if __name__ == "__main__":
    p = build_excel_report()
    print(f"Saved Excel report: {p} ({p.stat().st_size:,} bytes)")
