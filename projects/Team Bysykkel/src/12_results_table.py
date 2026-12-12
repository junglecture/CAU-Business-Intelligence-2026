# Step 12: Table 1 and Table 2 for the slides, the report and the README, from the saved result files.
# The measures are grouped as on the 1 Dec slides: prediction, ranking and task success
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
REPORTS_DIR = ROOT / "reports"

METHODS = {
    "Baseline": "Baseline", "RF A": "Model A", "RF B": "Model B",
    "HGB-poisson A": "HGB A*", "HGB-poisson B": "HGB B*",
}

# (group, label, source, column, format)
MEASURES = [
    ("Prediction", "MAE (main measure)", "test", "MAE", "{:.3f}"),
    ("Prediction", "RMSE", "test", "RMSE", "{:.3f}"),
    ("Prediction", "MAE, rainy hours", "test", "MAE_rain", "{:.3f}"),
    ("Prediction", "MAE, dry hours", "test", "MAE_dry", "{:.3f}"),
    ("Prediction", "MAE, 50 busiest stations", "test", "MAE_busy", "{:.3f}"),
    ("Prediction", "MAE, other stations", "test", "MAE_quiet", "{:.3f}"),
    ("Ranking", "Right stops of 20, all days", "biz", "right_stops_all", "{:.1f}"),
    ("Ranking", "Right stops of 20, rainy days", "biz", "right_stops_rain_days", "{:.1f}"),
    ("Ranking", "Right stops of 20, dry days", "biz", "right_stops_dry_days", "{:.1f}"),
    ("Ranking", "Precision@20, all days", "biz", "precision_at_20_all", "{:.2f}"),
    ("Task success", "Demand covered, all days", "biz", "demand_covered_pct_all", "{:.1f} %"),
    ("Task success", "Demand covered, rainy days", "biz", "demand_covered_pct_rain_days", "{:.1f} %"),
    ("Task success", "Demand covered, dry days", "biz", "demand_covered_pct_dry_days", "{:.1f} %"),
    ("Task success", "Daily total error, all days", "biz", "daily_total_error_all", "{:,.0f}"),
    ("Task success", "Daily total error, rainy days", "biz", "daily_total_error_rain_days", "{:,.0f}"),
    ("Task success", "Daily total error, dry days", "biz", "daily_total_error_dry_days", "{:,.0f}"),
    ("Task success", "Bias per day, all days", "biz", "bias_per_day_all", "{:+,.0f}"),
    ("Task success", "Bias per day, rainy days", "biz", "bias_per_day_rain_days", "{:+,.0f}"),
    ("Task success", "Bias per day, dry days", "biz", "bias_per_day_dry_days", "{:+,.0f}"),
]

ABLATION = [
    ("MAE", "{:.3f}"), ("MAE_rain", "{:.3f}"), ("MAE_dry", "{:.3f}"),
    ("daily_MAE_all", "{:,.0f}"), ("daily_MAE_rain_days", "{:,.0f}"), ("bias_per_day_all", "{:+,.0f}"),
]
ABLATION_NAMES = {
    "MAE": "MAE", "MAE_rain": "MAE rainy hours", "MAE_dry": "MAE dry hours",
    "daily_MAE_all": "Daily total error", "daily_MAE_rain_days": "Daily total error, rainy days",
    "bias_per_day_all": "Bias per day",
}


# A simple Markdown table, so we don't need extra packages
def markdown(df):
    cols = [df.index.name or ""] + list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] + ["---:"] * len(df.columns)) + "|"]
    for idx, row in df.iterrows():
        lines.append("| " + " | ".join([str(idx)] + [str(v) for v in row]) + " |")
    return "\n".join(lines)


def main():
    src = {
        "test": pd.read_csv(RESULTS_DIR / "test_results.csv", index_col=0),
        "biz": pd.read_csv(RESULTS_DIR / "business_results.csv", index_col=0),
    }
    ablation = pd.read_csv(RESULTS_DIR / "ablation_results.csv", index_col=0)

    # Table 1, both as numbers (csv) and as text (markdown)
    numbers, text = {}, {}
    for group, label, source, col, fmt in MEASURES:
        values = src[source].loc[list(METHODS), col]
        numbers[(group, label)] = values.values
        text[(group, label)] = [fmt.format(v) for v in values]
    table = pd.DataFrame(numbers, index=list(METHODS.values())).T
    table.index.names = ["group", "measure"]
    table.round(4).to_csv(RESULTS_DIR / "results_table.csv")

    md_parts = [
        "# Results – test months September–October 2025", "",
        "Run once with settings locked on August. Lower is better for MAE, RMSE, the daily "
        "total error and the size of the bias; higher is better for right stops, "
        "Precision@20 and demand covered. Bias: positive = the plan expected too many pickups. "
        "\\* HGB-Poisson is the robustness check, not the chosen model. "
        "Rainy day = at least 1 mm of rain over the open hours (19 of 61 days).", "",
        "## Table 1. Baseline, model A and model B", "",
    ]
    shown = pd.DataFrame(text, index=list(METHODS.values())).T
    for group in ["Prediction", "Ranking", "Task success"]:
        part = shown.loc[group]
        part.index.name = f"**{group}**"
        md_parts += [markdown(part), ""]

    # Table 2, the weather ablation
    abl = ablation[[c for c, _ in ABLATION]]
    abl.round(4).to_csv(RESULTS_DIR / "ablation_table.csv")
    abl_text = pd.DataFrame(
        {ABLATION_NAMES[c]: [f.format(v) for v in abl[c]] for c, f in ABLATION},
        index=abl.index.map(lambda m: {"A": "Model A (no weather)", "B": "Model B (all three)"}.get(m, m)))
    abl_text.index.name = "Method"
    md_parts += [
        "## Table 2. Weather ablation: the weather signals one by one", "",
        "Same Random Forest and settings as model A, with one weather signal added at a time. "
        "Model B has all three.", "", markdown(abl_text), "",
    ]

    (REPORTS_DIR / "results_table.md").write_text("\n".join(md_parts), encoding="utf-8")
    print("\n".join(md_parts))


if __name__ == "__main__":
    main()
