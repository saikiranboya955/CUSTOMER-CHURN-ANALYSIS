"""Generate original, publication-quality charts and executive dashboard preview.

Author: SAI KIRAN BOYA (saikiranboya955)
License: MIT
"""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd
import seaborn as sns

from src.data_pipeline import CLEANED_DATA_PATH, ROOT_DIR
from src.train_model import METRICS_PATH

IMAGES_DIR = ROOT_DIR / "images"


def _rate_table(df: pd.DataFrame, col: str, order: list[str] | None = None) -> pd.DataFrame:
    g = df.groupby(col)["ChurnFlag"].agg(total="count", churned="sum")
    g["rate"] = g["churned"] / g["total"] * 100
    if order:
        g = g.reindex([k for k in order if k in g.index])
    else:
        g = g.sort_values("rate", ascending=True)
    return g.reset_index()


def build_executive_dashboard(df: pd.DataFrame, metrics: dict) -> Path:
    """Create a dark-themed executive KPI dashboard preview rendered by Matplotlib."""
    plt.rcParams["text.parse_math"] = False
    bg = "#0d1117"
    card = "#161b22"
    border = "#30363d"
    fg = "#e6edf3"
    muted = "#8b949e"
    accent_blue = "#58a6ff"
    accent_red = "#f85149"
    accent_green = "#3fb950"
    accent_amber = "#d29922"
    accent_purple = "#bc8cff"

    fig = plt.figure(figsize=(16, 9), facecolor=bg)
    gs = gridspec.GridSpec(
        3, 4,
        figure=fig,
        height_ratios=[0.95, 1.55, 1.55],
        hspace=0.46,
        wspace=0.45,
        left=0.10, right=0.97, top=0.86, bottom=0.08,
    )

    # Title banner
    fig.text(0.05, 0.935, "Telco Customer Churn Analysis Dashboard", fontsize=22, fontweight="bold", color=fg)
    fig.text(
        0.05, 0.903,
        "IBM Telco Sample Dataset (7,043 Customers)  |  SQL · Python · Scikit-learn · Excel · Power BI Assets  |  SAI KIRAN BOYA",
        fontsize=10.5, color=muted,
    )

    total = len(df)
    churned = int(df["ChurnFlag"].sum())
    retained = total - churned
    churn_rate = churned / total * 100
    rev_lost_mo = df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].sum()
    high_risk = metrics["active_risk_summary"]["high_risk_count"]

    kpis = [
        ("TOTAL CUSTOMERS", f"{total:,}", f"Retained: {retained:,}", accent_blue),
        ("CHURNED CUSTOMERS", f"{churned:,}", f"Monthly Rev Lost: ${rev_lost_mo:,.0f}", accent_red),
        ("OVERALL CHURN RATE", f"{churn_rate:.1f}%", f"Retention Rate: {100 - churn_rate:.1f}%", accent_amber),
        ("ACTIVE HIGH-RISK (>60%)", f"{high_risk:,}", f"Best Model AUC: {metrics['models'][metrics['best_model']]['test_roc_auc']:.3f}", accent_purple),
    ]

    for i, (label, val, sub, color) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, i])
        ax.set_facecolor(card)
        for sp in ax.spines.values():
            sp.set_edgecolor(color)
            sp.set_linewidth(1.8)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.08, 0.72, label, fontsize=9, fontweight="bold", color=muted, transform=ax.transAxes)
        ax.text(0.08, 0.34, val, fontsize=24, fontweight="bold", color=fg, transform=ax.transAxes)
        ax.text(0.08, 0.11, sub, fontsize=9, color=color, fontweight="semibold", transform=ax.transAxes)

    def style_ax(ax, title: str):
        ax.set_facecolor(card)
        for sp in ax.spines.values():
            sp.set_edgecolor(border)
        ax.set_title(title, color=fg, fontsize=11.5, fontweight="bold", loc="left", pad=10)
        ax.tick_params(colors=muted, labelsize=8.8)
        ax.grid(axis="x", color="#21262d", linestyle="--", linewidth=0.7)
        ax.set_axisbelow(True)

    # Row 2 Col 0-1: Churn by Contract
    ax1 = fig.add_subplot(gs[1, 0:2])
    c_tbl = _rate_table(df, "Contract", ["Two year", "One year", "Month-to-month"])
    bars = ax1.barh(c_tbl["Contract"], c_tbl["rate"], color=[accent_green, accent_amber, accent_red], height=0.58)
    style_ax(ax1, "Churn Rate by Contract Type (%)")
    ax1.set_xlim(0, 64)
    for b, row in zip(bars, c_tbl.itertuples()):
        ax1.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{row.rate:.1f}%  ({row.churned:,}/{row.total:,})", va="center", color=fg, fontsize=9)

    # Row 2 Col 2-3: Churn by Internet Service
    ax2 = fig.add_subplot(gs[1, 2:4])
    i_tbl = _rate_table(df, "InternetService", ["No", "DSL", "Fiber optic"])
    bars2 = ax2.barh(i_tbl["InternetService"], i_tbl["rate"], color=[accent_green, accent_blue, accent_red], height=0.58)
    style_ax(ax2, "Churn Rate by Internet Service (%)")
    ax2.set_xlim(0, 64)
    for b, row in zip(bars2, i_tbl.itertuples()):
        ax2.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{row.rate:.1f}%  ({row.churned:,}/{row.total:,})", va="center", color=fg, fontsize=9)

    # Row 3 Col 0-1: Churn by Tenure Group
    ax3 = fig.add_subplot(gs[2, 0:2])
    t_order = ["0-12m", "13-24m", "25-36m", "37-48m", "49-60m", "61-72m"]
    t_tbl = _rate_table(df, "TenureGroup", t_order)
    ax3.set_facecolor(card)
    for sp in ax3.spines.values():
        sp.set_edgecolor(border)
    bars3 = ax3.bar(t_tbl["TenureGroup"], t_tbl["rate"], color=accent_blue, width=0.6)
    ax3.plot(t_tbl["TenureGroup"], t_tbl["rate"], color=accent_amber, marker="o", linewidth=2)
    ax3.set_title("Churn Rate by Tenure Band (%)", color=fg, fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax3.tick_params(colors=muted, labelsize=8.8)
    ax3.grid(axis="y", color="#21262d", linestyle="--", linewidth=0.7)
    ax3.set_axisbelow(True)
    ax3.set_ylim(0, 58)
    for b, val in zip(bars3, t_tbl["rate"]):
        ax3.text(b.get_x() + b.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", color=fg, fontsize=8.5)

    # Row 3 Col 2-3: Churn by Payment Method
    ax4 = fig.add_subplot(gs[2, 2:4])
    p_tbl = _rate_table(df, "PaymentMethod")
    short_lbl = [s.replace(" (automatic)", " (auto)") for s in p_tbl["PaymentMethod"]]
    bars4 = ax4.barh(short_lbl, p_tbl["rate"], color=[accent_green, accent_green, accent_blue, accent_red], height=0.6)
    style_ax(ax4, "Churn Rate by Payment Method (%)")
    ax4.set_xlim(0, 66)
    for b, row in zip(bars4, p_tbl.itertuples()):
        ax4.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{row.rate:.1f}%  ({row.churned:,})", va="center", color=fg, fontsize=9)

    out = IMAGES_DIR / "dashboard_preview.png"
    fig.savefig(out, dpi=150, facecolor=bg)
    plt.close(fig)
    return out


def build_eda_charts(df: pd.DataFrame) -> list[Path]:
    plt.rcParams["text.parse_math"] = False
    sns.set_theme(style="whitegrid")
    outputs = []

    # 1. Churn Drivers (2x2)
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    panels = [
        (axes[0, 0], "Contract", "Churn Rate by Contract (%)", ["Month-to-month", "One year", "Two year"]),
        (axes[0, 1], "InternetService", "Churn Rate by Internet Service (%)", ["Fiber optic", "DSL", "No"]),
        (axes[1, 0], "HasSecurityAddon", "OnlineSecurity / TechSupport Add-on (%)", ["No", "Yes"]),
        (axes[1, 1], "ChargeBand", "Churn Rate by Monthly Charge Band (%)", ["Low (<$35)", "Standard ($35-$70)", "High ($70-$90)", "Premium ($90+)"]),
    ]
    for ax, col, title, order in panels:
        tbl = _rate_table(df, col, order)
        sns.barplot(data=tbl, x=col, y="rate", color="#d64545", ax=ax)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Churn Rate (%)")
        ax.set_ylim(0, tbl["rate"].max() * 1.24)
        ax.tick_params(axis="x", rotation=12)
        for p, val in zip(ax.patches, tbl["rate"]):
            ax.text(p.get_x() + p.get_width() / 2, val + 0.9, f"{val:.1f}%", ha="center", fontsize=9)
    plt.tight_layout()
    p1 = IMAGES_DIR / "eda_churn_drivers.png"
    plt.savefig(p1, dpi=150)
    plt.close(fig)
    outputs.append(p1)

    # 2. Charges & Tenure Distributions
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    palette = {"No": "#2b6cb0", "Yes": "#e53e3e"}
    for ax, col, title in [
        (axes[0], "tenure", "Tenure Distribution (Months)"),
        (axes[1], "MonthlyCharges", "Monthly Charges Distribution ($)"),
        (axes[2], "TotalCharges", "Total Charges Distribution ($)"),
    ]:
        sns.kdeplot(data=df, x=col, hue="Churn", fill=True, common_norm=False, alpha=0.45, palette=palette, ax=ax)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel(col)
    plt.tight_layout()
    p2 = IMAGES_DIR / "eda_charges_and_tenure.png"
    plt.savefig(p2, dpi=150)
    plt.close(fig)
    outputs.append(p2)

    return outputs


def build_ml_charts(metrics: dict) -> list[Path]:
    sns.set_theme(style="whitegrid")
    outputs = []
    best = metrics["best_model"]
    cm = np.array(metrics["models"][best]["confusion_matrix"])

    # 1. Confusion Matrix + ROC Comparison
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues",
        xticklabels=["No Churn (0)", "Churn (1)"],
        yticklabels=["No Churn (0)", "Churn (1)"],
        ax=axes[0],
    )
    axes[0].set_title(f"Confusion Matrix — {best} (Test Set)", fontweight="bold")
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("Actual")

    for name, curve in metrics["roc_curves"].items():
        auc = metrics["models"][name]["test_roc_auc"]
        axes[1].plot(curve["fpr"], curve["tpr"], linewidth=2, label=f"{name} (AUC = {auc:.3f})")
    axes[1].plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=1)
    axes[1].set_title("ROC Curve Comparison (Test Set)", fontweight="bold")
    axes[1].set_xlabel("False Positive Rate")
    axes[1].set_ylabel("True Positive Rate")
    axes[1].legend(loc="lower right")
    plt.tight_layout()
    p1 = IMAGES_DIR / "model_evaluation.png"
    plt.savefig(p1, dpi=150)
    plt.close(fig)
    outputs.append(p1)

    # 2. Top 15 Feature Importances (Random Forest)
    fi = pd.DataFrame(metrics["top_features_rf"]).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(fi["feature"], fi["importance"], color="#2b6cb0")
    ax.set_xlabel("Relative Importance (Random Forest MDI)")
    ax.set_title("Top 15 Predictors of Telco Customer Churn", fontweight="bold")
    plt.tight_layout()
    p2 = IMAGES_DIR / "feature_importance.png"
    plt.savefig(p2, dpi=150)
    plt.close(fig)
    outputs.append(p2)

    return outputs


def generate_all() -> list[Path]:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEANED_DATA_PATH)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    paths = [build_executive_dashboard(df, metrics)]
    paths.extend(build_eda_charts(df))
    paths.extend(build_ml_charts(metrics))
    return paths


if __name__ == "__main__":
    for p in generate_all():
        print("Generated:", p)
