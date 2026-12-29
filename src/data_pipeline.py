"""Data loading, cleaning, and feature engineering pipeline for Telco churn.

Author: SAI KIRAN BOYA (saikiranboya955)
License: MIT
Dataset: IBM Telco Customer Churn (Apache 2.0 — see DATA_LICENSE.md)
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "telco_customer_churn.csv"
CLEANED_DATA_PATH = ROOT_DIR / "data" / "processed" / "telco_churn_cleaned.csv"

SERVICE_FLAG_COLS = [
    "PhoneService",
    "MultipleLines",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]

TENURE_BINS = [-1, 12, 24, 36, 48, 60, 120]
TENURE_LABELS = ["0-12m", "13-24m", "25-36m", "37-48m", "49-60m", "61-72m"]

CHARGE_BINS = [0, 35, 70, 90, 200]
CHARGE_LABELS = ["Low (<$35)", "Standard ($35-$70)", "High ($70-$90)", "Premium ($90+)"]


def load_raw_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw IBM Telco Customer Churn CSV."""
    return pd.read_csv(path, dtype={"customerID": str})


def audit_raw_data(df: pd.DataFrame) -> dict:
    """Compute basic quality metrics before cleaning."""
    blank_total_charges = int((df["TotalCharges"].astype(str).str.strip() == "").sum())
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "unique_customer_ids": int(df["customerID"].nunique()),
        "duplicate_ids": int(df["customerID"].duplicated().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "null_cells": int(df.isna().sum().sum()),
        "blank_total_charges": blank_total_charges,
        "churn_counts": {str(k): int(v) for k, v in df["Churn"].value_counts().items()},
    }


def clean_and_engineer(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Clean raw records and add analytical/ML features.

    Key cleaning decisions:
    - Strip whitespace from string columns.
    - Parse TotalCharges as numeric; the 11 blank entries all correspond to
      brand-new customers (tenure == 0), so TotalCharges is imputed to 0.0.
    - Map SeniorCitizen (0/1) to readable label SeniorCitizenLabel ('No'/'Yes').
    - Derive TenureGroup, ChargeBand, ServiceCount, HasSecurityAddon,
      AvgMonthlyCharge, and IsAutoPay.
    - Map Churn ('Yes'/'No') to binary integer target ChurnFlag (1/0).
    """
    df = df_raw.copy()

    # Trim whitespace in text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.strip()

    # Convert TotalCharges to float; impute tenure==0 blanks with 0.0
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].replace("", np.nan), errors="coerce")
    zero_tenure_mask = df["TotalCharges"].isna() & (df["tenure"] == 0)
    df.loc[zero_tenure_mask, "TotalCharges"] = 0.0
    if df["TotalCharges"].isna().any():
        # Fallback for any unexpected non-zero tenure missingness
        df["TotalCharges"] = df["TotalCharges"].fillna(df["MonthlyCharges"] * df["tenure"])

    df["SeniorCitizen"] = df["SeniorCitizen"].astype(int)
    df["SeniorCitizenLabel"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["tenure"] = df["tenure"].astype(int)
    df["MonthlyCharges"] = df["MonthlyCharges"].astype(float).round(2)
    df["TotalCharges"] = df["TotalCharges"].astype(float).round(2)

    # Engineered analytical features
    df["TenureGroup"] = pd.cut(df["tenure"], bins=TENURE_BINS, labels=TENURE_LABELS).astype(str)
    df["ChargeBand"] = pd.cut(df["MonthlyCharges"], bins=CHARGE_BINS, labels=CHARGE_LABELS).astype(str)
    df["ServiceCount"] = sum((df[c] == "Yes").astype(int) for c in SERVICE_FLAG_COLS)
    df["HasSecurityAddon"] = np.where(
        (df["OnlineSecurity"] == "Yes") | (df["TechSupport"] == "Yes"), "Yes", "No"
    )
    df["IsAutoPay"] = np.where(df["PaymentMethod"].str.contains("automatic", case=False), "Yes", "No")
    df["AvgMonthlyCharge"] = np.where(
        df["tenure"] > 0, (df["TotalCharges"] / df["tenure"]).round(2), df["MonthlyCharges"]
    )
    df["ChurnFlag"] = df["Churn"].map({"No": 0, "Yes": 1}).astype(int)

    return df


def save_cleaned_data(df_clean: pd.DataFrame, path: Path = CLEANED_DATA_PATH) -> Path:
    """Persist cleaned dataset to CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(path, index=False)
    return path


def get_model_features(df_clean: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, list[str], list[str]]:
    """Return (X, y, numeric_cols, categorical_cols) excluding ID & target columns."""
    numeric_cols = [
        "SeniorCitizen",
        "tenure",
        "MonthlyCharges",
        "TotalCharges",
        "ServiceCount",
        "AvgMonthlyCharge",
    ]
    categorical_cols = [
        "gender",
        "Partner",
        "Dependents",
        "PhoneService",
        "MultipleLines",
        "InternetService",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
        "Contract",
        "PaperlessBilling",
        "PaymentMethod",
        "TenureGroup",
        "HasSecurityAddon",
        "IsAutoPay",
    ]
    X = df_clean[numeric_cols + categorical_cols].copy()
    y = df_clean["ChurnFlag"].copy()
    return X, y, numeric_cols, categorical_cols


if __name__ == "__main__":
    raw = load_raw_data()
    print("Raw Audit:", audit_raw_data(raw))
    cleaned = clean_and_engineer(raw)
    out = save_cleaned_data(cleaned)
    print(f"Saved cleaned dataset: {out} | shape={cleaned.shape} | nulls={int(cleaned.isna().sum().sum())}")
