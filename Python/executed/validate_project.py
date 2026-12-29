"""Comprehensive validation for Customer Churn Analysis project.

Validates:
1. Excel workbook (Excel/Prediction_Data.xlsx) via OpenPyXL and pandas.
2. Cross-check against Documents/Data/Customer_Data.csv and Dataset/Predictions.csv.
3. Missing values, duplicates, data types, and preprocessing checks.
4. Original Random Forest model replication vs leak-free train-only encoding.
5. Generates genuine EDA, confusion matrix, and feature importance charts.
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
OUT_DIR.mkdir(parents=True, exist_ok=True)

CSV_DATA = ROOT / "Documents" / "Data" / "Customer_Data.csv"
CSV_PRED = ROOT / "Dataset" / "Predictions.csv"
XLSX_PATH = ROOT / "Excel" / "Prediction_Data.xlsx"

results = {}

# 1. Excel Validation via OpenPyXL
print("=== 1. EXCEL VALIDATION ===")
wb = openpyxl.load_workbook(XLSX_PATH, read_only=True, data_only=True)
sheet_info = {}
for name in wb.sheetnames:
    ws = wb[name]
    rows_iter = ws.iter_rows(values_only=True)
    header = next(rows_iter, None)
    row_count = sum(1 for _ in rows_iter)
    sheet_info[name] = {
        "rows": row_count,
        "columns": len(header) if header else 0,
        "header": list(header) if header else [],
    }
    print(f"Sheet '{name}': rows={row_count}, cols={len(header) if header else 0}")
wb.close()
results["excel_sheets"] = sheet_info

# Load via pandas (preserve literal 'None' strings using keep_default_na=False)
df_csv = pd.read_csv(CSV_DATA, keep_default_na=False)
df_pred_orig = pd.read_csv(CSV_PRED, keep_default_na=False)
df_churn_xl = pd.read_excel(XLSX_PATH, sheet_name="db_churn vw_churndata", keep_default_na=False)
df_join_xl = pd.read_excel(XLSX_PATH, sheet_name="db_churn vw_joindata", keep_default_na=False)

# Also check default pandas read (na handling)
df_churn_xl_default = pd.read_excel(XLSX_PATH, sheet_name="db_churn vw_churndata")
nan_cols_default = df_churn_xl_default.isna().sum()
nan_cols_default = nan_cols_default[nan_cols_default > 0].to_dict()
print("Default read_excel NaN columns (caused by literal 'None' parsed as NaN):", nan_cols_default)
results["excel_default_nan_cols"] = {k: int(v) for k, v in nan_cols_default.items()}

# 2. Cross-check Excel vs CSV
print("\n=== 2. DATA INTEGRITY & CROSS-CHECK ===")
csv_ids = set(df_csv["Customer_ID"])
xl_churn_ids = set(df_churn_xl["Customer_ID"])
xl_join_ids = set(df_join_xl["Customer_ID"])
xl_all_ids = xl_churn_ids | xl_join_ids
overlap = xl_churn_ids & xl_join_ids

integrity = {
    "csv_rows": int(len(df_csv)),
    "csv_unique_ids": int(df_csv["Customer_ID"].nunique()),
    "csv_duplicate_ids": int(df_csv["Customer_ID"].duplicated().sum()),
    "csv_duplicate_rows": int(df_csv.duplicated().sum()),
    "csv_status_counts": {k: int(v) for k, v in df_csv["Customer_Status"].value_counts().items()},
    "excel_churndata_rows": int(len(df_churn_xl)),
    "excel_churndata_status_counts": {k: int(v) for k, v in df_churn_xl["Customer_Status"].value_counts().items()},
    "excel_joindata_rows": int(len(df_join_xl)),
    "excel_joindata_status_counts": {k: int(v) for k, v in df_join_xl["Customer_Status"].value_counts().items()},
    "excel_union_rows": int(len(xl_all_ids)),
    "excel_churn_join_overlap": int(len(overlap)),
    "ids_match_csv_exactly": bool(csv_ids == xl_all_ids),
    "columns_match_csv_exactly": bool(list(df_csv.columns) == list(df_churn_xl.columns) == list(df_join_xl.columns)),
    "predictions_csv_rows": int(len(df_pred_orig)),
    "predictions_csv_unique_ids": int(df_pred_orig["Customer_ID"].nunique()),
    "predictions_all_in_joindata": bool(set(df_pred_orig["Customer_ID"]).issubset(xl_join_ids)),
}
print(json.dumps(integrity, indent=2))
results["data_integrity"] = integrity

# 3. EDA Stats (genuine values from Customer_Data.csv)
print("\n=== 3. EXPLORATORY DATA ANALYSIS ===")
total = len(df_csv)
churned = int((df_csv["Customer_Status"] == "Churned").sum())
stayed = int((df_csv["Customer_Status"] == "Stayed").sum())
joined = int((df_csv["Customer_Status"] == "Joined").sum())
churn_rate = churned / total * 100

def churn_rate_by(col, series_override=None):
    tmp = df_csv.copy()
    key = series_override if series_override is not None else tmp[col]
    tmp["_k"] = key.replace("", "None") if isinstance(key, pd.Series) else key
    g = tmp.groupby("_k")["Customer_Status"].agg(
        total="count",
        churned=lambda s: int((s == "Churned").sum()),
    )
    g["churn_rate_pct"] = (g["churned"] / g["total"] * 100).round(2)
    return g.sort_values("churn_rate_pct", ascending=False)

eda = {
    "total_customers": total,
    "stayed": stayed,
    "churned": churned,
    "joined": joined,
    "overall_churn_rate_pct": round(churn_rate, 2),
    "churn_by_contract": churn_rate_by("Contract").to_dict(orient="index"),
    "churn_by_payment_method": churn_rate_by("Payment_Method").to_dict(orient="index"),
    "churn_by_internet_type": churn_rate_by("Internet_Type").to_dict(orient="index"),
    "churn_by_gender": churn_rate_by("Gender").to_dict(orient="index"),
    "churn_category_counts": {
        k: int(v) for k, v in df_csv.loc[df_csv["Customer_Status"] == "Churned", "Churn_Category"].value_counts().items()
    },
    "top_5_states_churn_rate": churn_rate_by("State").head(5).to_dict(orient="index"),
}
print(f"Total={total}, Stayed={stayed}, Churned={churned}, Joined={joined}, ChurnRate={churn_rate:.2f}%")
print("By Contract:\n", churn_rate_by("Contract"))
print("By Internet_Type:\n", churn_rate_by("Internet_Type"))
print("By Payment_Method:\n", churn_rate_by("Payment_Method"))
results["eda"] = eda

# 4. Leak-Free Random Forest Pipeline Evaluation
print("\n=== 4. MACHINE LEARNING VALIDATION (LEAK-FREE PIPELINE) ===")
drop_cols = ["Customer_ID", "Churn_Category", "Churn_Reason", "Customer_Status"]
feature_cols = [c for c in df_churn_xl.columns if c not in drop_cols]
cat_cols = [c for c in feature_cols if df_churn_xl[c].dtype == "object" or str(df_churn_xl[c].dtype) == "str"]
num_cols = [c for c in feature_cols if c not in cat_cols]

X = df_churn_xl[feature_cols].copy()
y = df_churn_xl["Customer_Status"].map({"Stayed": 0, "Churned": 1})

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Also run non-stratified split to compare directly with original notebook
X_train_ns, X_test_ns, y_train_ns, y_test_ns = train_test_split(
    X, y, test_size=0.2, random_state=42
)

def build_pipeline():
    pre = ColumnTransformer(
        transformers=[
            ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), cat_cols),
            ("num", "passthrough", num_cols),
        ]
    )
    return Pipeline([
        ("preprocess", pre),
        ("model", RandomForestClassifier(n_estimators=100, random_state=42)),
    ])

# Non-stratified (matches original notebook split seed)
pipe_ns = build_pipeline()
pipe_ns.fit(X_train_ns, y_train_ns)
y_pred_ns = pipe_ns.predict(X_test_ns)
y_prob_ns = pipe_ns.predict_proba(X_test_ns)[:, 1]
cm_ns = confusion_matrix(y_test_ns, y_pred_ns)
print("\n--- Non-Stratified 80/20 Split (seed=42, leak-free encoder fit on train only) ---")
print("Confusion Matrix:\n", cm_ns)
print(classification_report(y_test_ns, y_pred_ns))

# Stratified (recommended best practice for imbalanced classes)
pipe_st = build_pipeline()
pipe_st.fit(X_train, y_train)
y_pred_st = pipe_st.predict(X_test)
y_prob_st = pipe_st.predict_proba(X_test)[:, 1]
cm_st = confusion_matrix(y_test, y_pred_st)
print("\n--- Stratified 80/20 Split (seed=42, leak-free encoder fit on train only) ---")
print("Confusion Matrix:\n", cm_st)
print(classification_report(y_test, y_pred_st))

# 5-fold Stratified CV
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_acc = cross_val_score(build_pipeline(), X, y, cv=cv, scoring="accuracy")
cv_f1 = cross_val_score(build_pipeline(), X, y, cv=cv, scoring="f1")
cv_roc = cross_val_score(build_pipeline(), X, y, cv=cv, scoring="roc_auc")
print(f"5-Fold Stratified CV Accuracy: {cv_acc.mean():.4f} +/- {cv_acc.std():.4f}")
print(f"5-Fold Stratified CV F1 (Churned=1): {cv_f1.mean():.4f} +/- {cv_f1.std():.4f}")
print(f"5-Fold Stratified CV ROC-AUC: {cv_roc.mean():.4f} +/- {cv_roc.std():.4f}")

# Feature importances from stratified model
ordered_features = cat_cols + num_cols
importances = pipe_st.named_steps["model"].feature_importances_
fi = pd.DataFrame({"feature": ordered_features, "importance": importances}).sort_values("importance", ascending=False)

# Predict on Joiner data using non-stratified model & compare with original Predictions.csv
X_join = df_join_xl[feature_cols].copy()
join_preds_ns = pipe_ns.predict(X_join)
join_pred_ids_ns = set(df_join_xl.loc[join_preds_ns == 1, "Customer_ID"])
orig_pred_ids = set(df_pred_orig["Customer_ID"])
overlap_preds = len(join_pred_ids_ns & orig_pred_ids)

join_preds_st = pipe_st.predict(X_join)
join_pred_ids_st = set(df_join_xl.loc[join_preds_st == 1, "Customer_ID"])

ml_metrics = {
    "train_shape": list(X_train_ns.shape),
    "test_shape": list(X_test_ns.shape),
    "categorical_features": len(cat_cols),
    "numeric_features": len(num_cols),
    "non_stratified_leak_free": {
        "accuracy": round(float(accuracy_score(y_test_ns, y_pred_ns)), 4),
        "precision_churn": round(float(precision_score(y_test_ns, y_pred_ns)), 4),
        "recall_churn": round(float(recall_score(y_test_ns, y_pred_ns)), 4),
        "f1_churn": round(float(f1_score(y_test_ns, y_pred_ns)), 4),
        "roc_auc": round(float(roc_auc_score(y_test_ns, y_prob_ns)), 4),
        "confusion_matrix": cm_ns.tolist(),
        "predicted_churners_in_joindata": int(len(join_pred_ids_ns)),
        "overlap_with_orig_predictions_csv": int(overlap_preds),
    },
    "stratified_leak_free": {
        "accuracy": round(float(accuracy_score(y_test, y_pred_st)), 4),
        "precision_churn": round(float(precision_score(y_test, y_pred_st)), 4),
        "recall_churn": round(float(recall_score(y_test, y_pred_st)), 4),
        "f1_churn": round(float(f1_score(y_test, y_pred_st)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob_st)), 4),
        "confusion_matrix": cm_st.tolist(),
        "predicted_churners_in_joindata": int(len(join_pred_ids_st)),
    },
    "cv_5fold_stratified": {
        "accuracy_mean": round(float(cv_acc.mean()), 4),
        "accuracy_std": round(float(cv_acc.std()), 4),
        "f1_mean": round(float(cv_f1.mean()), 4),
        "f1_std": round(float(cv_f1.std()), 4),
        "roc_auc_mean": round(float(cv_roc.mean()), 4),
        "roc_auc_std": round(float(cv_roc.std()), 4),
    },
    "top_10_features": [
        {"feature": r["feature"], "importance": round(float(r["importance"]), 4)}
        for _, r in fi.head(10).iterrows()
    ],
}
results["ml_metrics"] = ml_metrics
print("\nPredicted churners (non-strat leak-free):", len(join_pred_ids_ns), "| Overlap w/ orig Predictions.csv:", overlap_preds)
print("Predicted churners (strat leak-free):", len(join_pred_ids_st))
print("Top 10 features:\n", fi.head(10).to_string(index=False))

# 5. Generate Genuine Verified Charts
sns.set_theme(style="whitegrid")

# Chart 1: Confusion Matrix (Stratified Leak-Free)
fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(
    cm_st, annot=True, fmt="d", cmap="Blues",
    xticklabels=["Stayed (0)", "Churned (1)"],
    yticklabels=["Stayed (0)", "Churned (1)"],
    ax=ax,
)
ax.set_xlabel("Predicted Label")
ax.set_ylabel("Actual Label")
ax.set_title("Random Forest Confusion Matrix (Stratified 80/20, Leak-Free)")
plt.tight_layout()
plt.savefig(OUT_DIR / "confusion_matrix_verified.png", dpi=150)
plt.close(fig)

# Chart 2: Feature Importance (Top 15)
fig, ax = plt.subplots(figsize=(10, 6))
top15 = fi.head(15).iloc[::-1]
ax.barh(top15["feature"], top15["importance"], color="#2b6cb0")
ax.set_xlabel("Relative Feature Importance")
ax.set_title("Top 15 Random Forest Features Predicting Churn (Verified Run)")
plt.tight_layout()
plt.savefig(OUT_DIR / "feature_importance_verified.png", dpi=150)
plt.close(fig)

# Chart 3: Churn Rate EDA Summary (Contract, Internet Type, Payment Method)
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, col, title in [
    (axes[0], "Contract", "Churn Rate by Contract (%)"),
    (axes[1], "Internet_Type", "Churn Rate by Internet Type (%)"),
    (axes[2], "Payment_Method", "Churn Rate by Payment Method (%)"),
]:
    summary = churn_rate_by(col).reset_index()
    sns.barplot(data=summary, x="_k", y="churn_rate_pct", color="#e53e3e", ax=ax)
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("Churn Rate (%)")
    ax.tick_params(axis="x", rotation=20)
    for patch, val in zip(ax.patches, summary["churn_rate_pct"]):
        ax.text(patch.get_x() + patch.get_width() / 2, val + 0.8, f"{val:.1f}%", ha="center", fontsize=9)
    ax.set_ylim(0, summary["churn_rate_pct"].max() * 1.2)
plt.tight_layout()
plt.savefig(OUT_DIR / "churn_eda_verified.png", dpi=150)
plt.close(fig)

# Save JSON summary
(OUT_DIR / "validation_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print("\nSaved validation_summary.json and 3 verified PNG charts to", OUT_DIR)
