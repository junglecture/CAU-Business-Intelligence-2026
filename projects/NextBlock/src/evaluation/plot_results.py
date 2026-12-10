"""Generate comparison charts for presentation slides and Streamlit dashboard."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

LABELS = {
    "sales_growth_only": "Baseline 1:\nTotal Sales Growth",
    "per_store_yoy_trend": "Baseline 2:\nPer-Store YoY Trend",
    "LogisticRegression": "ML 1:\nLogistic Regression",
    "HistGradientBoosting": "ML 2 (Tree):\nHistGradientBoosting",
}
COLORS = ["#94a3b8", "#64748b", "#3b82f6", "#1d4ed8"]
ORDER = ["sales_growth_only", "per_store_yoy_trend", "LogisticRegression", "HistGradientBoosting"]

def make_charts() -> None:
    out_dir = Path("results")
    summary = pd.read_csv(out_dir / "evaluation_summary_v1.csv")
    metrics = pd.read_csv(out_dir / "evaluation_metrics_v1.csv")

    # Chart 1: Mean Precision@K and Lift@K on Currently Growing Districts (K=10, 20, 50)
    grow = summary.loc[summary["population"].eq("currently_growing")].copy()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), dpi=160)
    x = np.arange(len(K_LIST := [10, 20, 50]))
    width = 0.19

    for idx, m in enumerate(ORDER):
        sub = grow.loc[grow["model_name"].eq(m)].set_index("k").loc[K_LIST]
        axes[0].bar(x + (idx - 1.5) * width, sub["mean_precision_at_k"] * 100, width, label=LABELS[m].replace("\n", " "), color=COLORS[idx])
        axes[1].bar(x + (idx - 1.5) * width, sub["mean_lift_at_k"], width, label=LABELS[m].replace("\n", " "), color=COLORS[idx])

    base_pct = grow["mean_base_decline_rate"].iloc[0] * 100
    axes[0].axhline(base_pct, color="#ef4444", linestyle="--", linewidth=1.2, label=f"Random Base Rate ({base_pct:.1f}%)")
    axes[1].axhline(1.0, color="#ef4444", linestyle="--", linewidth=1.2, label="Random Baseline (1.0x)")

    axes[0].set_title("Currently Growing Districts: Mean Precision@K (%)", fontweight="bold")
    axes[0].set_xticks(x, [f"Top-{k}" for k in K_LIST])
    axes[0].set_ylabel("Precision@K (%)")
    axes[0].set_ylim(0, 80)
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].set_title("Currently Growing Districts: Mean Lift@K (vs. Random)", fontweight="bold")
    axes[1].set_xticks(x, [f"Top-{k}" for k in K_LIST])
    axes[1].set_ylabel("Lift@K (x)")
    axes[1].set_ylim(0, 2.8)
    axes[1].grid(axis="y", alpha=0.25)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=9)
    plt.tight_layout(rect=[0, 0.12, 1, 1])
    fig.savefig(out_dir / "chart_growing_precision_lift.png")
    plt.close(fig)

    # Chart 2: Quarter-by-Quarter Precision@20 Stability (All vs. Currently Growing)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=160)
    quarters = ["2025Q1", "2025Q2", "2025Q3"]
    for ax, (pop, title) in zip(axes, [("all", "All Eligible Districts (Precision@20)"), ("currently_growing", "Currently Growing Districts (Precision@20)")]):
        for idx, m in enumerate(ORDER):
            sub = metrics.loc[metrics["population"].eq(pop) & metrics["k"].eq(20) & metrics["model_name"].eq(m)].set_index("prediction_quarter").loc[quarters]
            ax.plot(quarters, sub["precision_at_k"] * 100, marker="o", linewidth=2.2, color=COLORS[idx], label=LABELS[m].replace("\n", " "))
        ax.set_title(title, fontweight="bold")
        ax.set_ylabel("Precision@20 (%)")
        ax.set_ylim(0, 105)
        ax.grid(True, alpha=0.25)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=9)
    plt.tight_layout(rect=[0, 0.12, 1, 1])
    fig.savefig(out_dir / "chart_quarterly_stability_k20.png")
    plt.close(fig)
    print("Saved charts to results/chart_growing_precision_lift.png and results/chart_quarterly_stability_k20.png")

make_charts()