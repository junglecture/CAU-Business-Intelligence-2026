# Step 11: the five result figures, made from the saved result files only.
# Saved in results/figures/
from pathlib import Path

import matplotlib
import matplotlib.dates
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
FIG_DIR = RESULTS_DIR / "figures"

# Same color for each method in every figure
METHODS = {
    "Baseline": ("Baseline (old plan)", "#9c9c9c"),
    "RF A": ("Model A (no weather)", "#257de0"),
    "RF B": ("Model B (with weather)", "#ff4b4b"),
}
INK, INK_2, GRID = "#191919", "#666666", "#e5e5e5"

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": INK_2,
    "xtick.color": INK_2, "ytick.color": INK_2, "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200,
})


# values = {method: [one value per group]}
def grouped_bars(ax, groups, values):
    x = np.arange(len(groups))
    width = 0.26
    for i, (method, vals) in enumerate(values.items()):
        name, color = METHODS[method]
        ax.bar(x + (i - 1) * width, vals, width * 0.92, color=color, label=name)
    ax.set_xticks(x, groups)
    ax.tick_params(axis="x", length=0)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.08), ncol=3, fontsize=10)


# Bold title with a grey subtitle under it
def titles(ax, title, subtitle):
    ax.set_title(subtitle, fontsize=10.5, fontweight="normal", color=INK_2, pad=8)
    ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, 26), textcoords="offset points",
                fontsize=13, fontweight="bold", color=INK, ha="left", va="bottom")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG_DIR / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


def main():
    FIG_DIR.mkdir(exist_ok=True)
    test = pd.read_csv(RESULTS_DIR / "test_results.csv", index_col=0).loc[list(METHODS)]
    biz = pd.read_csv(RESULTS_DIR / "business_results.csv", index_col=0).loc[list(METHODS)]
    per_day = pd.read_csv(RESULTS_DIR / "business_per_day.csv", parse_dates=["date"])

    # 1. MAE per method
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar([METHODS[m][0] for m in METHODS], test["MAE"], 0.55, color=[METHODS[m][1] for m in METHODS])
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("MAE (pickups per station and hour)")
    titles(ax, "Model B has the lowest error", "Test months Sep–Oct 2025, lower is better")
    save(fig, "fig1_mae.png")

    # 2. MAE in rainy and dry hours
    fig, ax = plt.subplots(figsize=(7, 4.4))
    grouped_bars(ax, ["Dry hours", "Rainy hours"],
                 {m: [test.loc[m, "MAE_dry"], test.loc[m, "MAE_rain"]] for m in METHODS})
    ax.set_ylabel("MAE (pickups per station and hour)")
    titles(ax, "The weather helps most in rainy hours", "MAE per station and hour, lower is better")
    save(fig, "fig2_mae_rain_dry.png")

    # 3. Error in the city's total per day
    fig, ax = plt.subplots(figsize=(7, 4.4))
    grouped_bars(ax, ["All days", "Dry days", "Rainy days"], {
        m: [biz.loc[m, f"daily_total_error_{s}"] for s in ("all", "dry_days", "rain_days")] for m in METHODS})
    ax.set_ylabel("Error in pickups per day")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    titles(ax, "With weather, tomorrow's city total is much closer", "Average error per day, lower is better")
    save(fig, "fig3_daily_total_error.png")

    # 4. The city's total pickups per day
    fig, ax = plt.subplots(figsize=(10, 4.6))
    b = per_day[per_day["method"] == "Baseline"].set_index("date")
    rf_b = per_day[per_day["method"] == "RF B"].set_index("date")
    for day in b.index[b["rain_day"]]:
        ax.axvspan(day - pd.Timedelta(hours=12), day + pd.Timedelta(hours=12), color="#dbeafb", lw=0, zorder=0)
    ax.plot(b.index, b["actual_total"], color=INK, lw=2, label="Real pickups")
    ax.plot(b.index, b["pred_total"], color=METHODS["Baseline"][1], lw=2, label=METHODS["Baseline"][0])
    ax.plot(rf_b.index, rf_b["pred_total"], color=METHODS["RF B"][1], lw=2, label=METHODS["RF B"][0])
    ax.fill_between([], [], color="#dbeafb", label="Rainy day (≥ 1 mm)")
    ax.set_ylabel("Pickups per day")
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
    titles(ax, "Model B follows the real total; the old plan expects too many on rainy days",
           "Pickups in the whole city per day, September–October 2025")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=4, fontsize=10)
    save(fig, "fig4_daily_totals.png")

    # 5. Right stops per day
    fig, ax = plt.subplots(figsize=(7, 4.4))
    grouped_bars(ax, ["All days", "Dry days", "Rainy days"], {
        m: [biz.loc[m, f"right_stops_{s}"] for s in ("all", "dry_days", "rain_days")] for m in METHODS})
    ax.set_ylim(0, 20)
    ax.set_ylabel("Right stations (of 20)")
    ax.set_yticks([0, 5, 10, 15, 20])
    titles(ax, "Where to refill: about the same with or without weather",
           "How many of the plan's 20 stations were in the day's real top 20")
    save(fig, "fig5_right_stops.png")


if __name__ == "__main__":
    main()
