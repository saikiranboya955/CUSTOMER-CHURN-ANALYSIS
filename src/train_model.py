"""Model training, leak-free cross-validation, comparison, and risk scoring.

Author: SAI KIRAN BOYA (saikiranboya955)
License: MIT
"""
from __future__ import annotations

import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data_pipeline import (
    CLEANED_DATA_PATH,
    ROOT_DIR,
    clean_and_engineer,
    get_model_features,
    load_raw_data,
    save_cleaned_data,
)

PROCESSED_DIR = ROOT_DIR / "data" / "processed"
METRICS_PATH = PROCESSED_DIR / "model_metrics.json"
PREDICTIONS_PATH = PROCESSED_DIR / "churn_risk_predictions.csv"
BEST_MODEL_PATH = PROCESSED_DIR / "best_churn_model.joblib"


def build_preprocessor(numeric_cols: list[str], categorical_cols: list[str]) -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_cols),
        ]
    )


def build_candidates(numeric_cols: list[str], categorical_cols: list[str]) -> dict[str, Pipeline]:
    return {
        "Logistic Regression": Pipeline(
            [
                ("prep", build_preprocessor(numeric_cols, categorical_cols)),
                ("model", LogisticRegression(max_iter=1000, random_state=42)),
            ]
        ),
        "Random Forest": Pipeline(
            [
                ("prep", build_preprocessor(numeric_cols, categorical_cols)),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=200,
                        max_depth=10,
                        min_samples_leaf=4,
                        random_state=42,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "Gradient Boosting": Pipeline(
            [
                ("prep", build_preprocessor(numeric_cols, categorical_cols)),
                (
                    "model",
                    GradientBoostingClassifier(
                        n_estimators=150,
                        learning_rate=0.05,
                        max_depth=3,
                        random_state=42,
                    ),
                ),
            ]
        ),
    }


def train_and_evaluate() -> dict:
    """Train, cross-validate, compare 3 models, and export risk scores."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    if CLEANED_DATA_PATH.exists():
        df_clean = pd.read_csv(CLEANED_DATA_PATH)
    else:
        df_clean = clean_and_engineer(load_raw_data())
        save_cleaned_data(df_clean)

    X, y, num_cols, cat_cols = get_model_features(df_clean)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    candidates = build_candidates(num_cols, cat_cols)

    model_results: dict[str, dict] = {}
    roc_curves: dict[str, dict] = {}
    best_name = ""
    best_auc = -1.0
    best_pipe: Pipeline | None = None

    for name, pipe in candidates.items():
        cv_scores = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring=["accuracy", "precision", "recall", "f1", "roc_auc"],
            n_jobs=-1,
        )
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]
        cm = confusion_matrix(y_test, y_pred)
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        test_auc = float(roc_auc_score(y_test, y_prob))

        model_results[name] = {
            "cv_accuracy_mean": round(float(cv_scores["test_accuracy"].mean()), 4),
            "cv_accuracy_std": round(float(cv_scores["test_accuracy"].std()), 4),
            "cv_f1_mean": round(float(cv_scores["test_f1"].mean()), 4),
            "cv_roc_auc_mean": round(float(cv_scores["test_roc_auc"].mean()), 4),
            "cv_roc_auc_std": round(float(cv_scores["test_roc_auc"].std()), 4),
            "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "test_precision": round(float(precision_score(y_test, y_pred)), 4),
            "test_recall": round(float(recall_score(y_test, y_pred)), 4),
            "test_f1": round(float(f1_score(y_test, y_pred)), 4),
            "test_roc_auc": round(test_auc, 4),
            "confusion_matrix": cm.tolist(),
        }
        roc_curves[name] = {
            "fpr": [round(float(v), 4) for v in fpr[:: max(1, len(fpr) // 100)]],
            "tpr": [round(float(v), 4) for v in tpr[:: max(1, len(tpr) // 100)]],
        }
        if test_auc > best_auc:
            best_auc = test_auc
            best_name = name
            best_pipe = pipe

    # Random Forest feature importance (for interpretable business driver chart)
    rf_pipe = candidates["Random Forest"]
    feature_names = rf_pipe.named_steps["prep"].get_feature_names_out()
    clean_names = [n.replace("num__", "").replace("cat__", "") for n in feature_names]
    rf_imp = rf_pipe.named_steps["model"].feature_importances_
    fi_df = (
        pd.DataFrame({"feature": clean_names, "importance": rf_imp})
        .sort_values("importance", ascending=False)
        .head(15)
    )

    # Save best model locally (ignored by git via .gitignore *.joblib)
    assert best_pipe is not None
    joblib.dump(best_pipe, BEST_MODEL_PATH)

    # Out-of-fold leak-free churn probability scoring for ALL customers
    oof_probs = cross_val_predict(
        build_candidates(num_cols, cat_cols)[best_name],
        X,
        y,
        cv=cv,
        method="predict_proba",
        n_jobs=-1,
    )[:, 1]
    scored = df_clean[
        [
            "customerID",
            "gender",
            "SeniorCitizenLabel",
            "tenure",
            "TenureGroup",
            "Contract",
            "InternetService",
            "PaymentMethod",
            "MonthlyCharges",
            "TotalCharges",
            "ServiceCount",
            "Churn",
        ]
    ].copy()
    scored["ChurnProbability"] = np.round(oof_probs, 4)
    scored["PredictedChurn"] = np.where(scored["ChurnProbability"] >= 0.50, "Yes", "No")
    scored["RiskTier"] = pd.cut(
        scored["ChurnProbability"],
        bins=[-0.01, 0.30, 0.60, 1.01],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    ).astype(str)
    scored["EstimatedAnnualRevenueAtRisk"] = np.round(
        scored["MonthlyCharges"] * 12 * scored["ChurnProbability"], 2
    )
    scored = scored.sort_values("ChurnProbability", ascending=False)
    scored.to_csv(PREDICTIONS_PATH, index=False)

    # Active customer risk summary (customers who have not churned yet)
    active = scored[scored["Churn"] == "No"]
    summary = {
        "dataset_rows": int(len(df_clean)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "numeric_features": len(num_cols),
        "categorical_features": len(cat_cols),
        "best_model": best_name,
        "models": model_results,
        "roc_curves": roc_curves,
        "top_features_rf": [
            {"feature": r["feature"], "importance": round(float(r["importance"]), 4)}
            for _, r in fi_df.iterrows()
        ],
        "active_risk_summary": {
            "active_customers": int(len(active)),
            "high_risk_count": int((active["RiskTier"] == "High Risk").sum()),
            "medium_risk_count": int((active["RiskTier"] == "Medium Risk").sum()),
            "low_risk_count": int((active["RiskTier"] == "Low Risk").sum()),
            "high_risk_monthly_revenue": round(
                float(active.loc[active["RiskTier"] == "High Risk", "MonthlyCharges"].sum()), 2
            ),
            "expected_annual_rev_at_risk": round(
                float(active["EstimatedAnnualRevenueAtRisk"].sum()), 2
            ),
        },
    }
    METRICS_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = train_and_evaluate()
    print(f"Best model: {res['best_model']}")
    for m, vals in res["models"].items():
        print(
            f"  {m:22s} | CV AUC={vals['cv_roc_auc_mean']:.4f} | "
            f"Test Acc={vals['test_accuracy']:.4f} | F1={vals['test_f1']:.4f} | "
            f"AUC={vals['test_roc_auc']:.4f}"
        )
    print("Active Risk Summary:", res["active_risk_summary"])
