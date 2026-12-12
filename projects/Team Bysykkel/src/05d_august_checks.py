# Step 5d: checks on the August predictions from 05c, no new models.
# Bias per day, a plot of the city total, same rows for all methods, and the holidays.
# Run 05c_lag_features.py first
import datetime as dt
from pathlib import Path

import holidays
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import PROCESSED_DIR
from model_prep import load_table, split_tune

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
METHODS = {
    "Baseline": "pred_baseline",
    "RF A": "pred_RF_A", "RF B": "pred_RF_B",
    "RF A + lag": "pred_RF_A_lag", "RF B + lag": "pred_RF_B_lag",
    "HGB-poisson A": "pred_HGB_A", "HGB-poisson B": "pred_HGB_B",
    "HGB-poisson A + lag": "pred_HGB_A_lag", "HGB-poisson B + lag": "pred_HGB_B_lag",
}


def rain_days(df, rain_mm=1.0):
    per_day = df.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
    return per_day >= rain_mm


def check_bias(val, daily, rain):
    print("(a) Bias: predicted minus actual (negative = predicts too few)")
    rows = []
    for name, col in METHODS.items():
        err = daily[col] - daily["departures"]
        rows.append({
            "method": name,
            "mean_per_hour": val[col].mean(),
            "mean_per_day": daily[col].mean(),
            "bias_per_day": err.mean(),
            "bias_%": 100 * err.mean() / daily["departures"].mean(),
            "bias_rain_days": err[rain].mean(),
            "bias_dry_days": err[~rain].mean(),
            "days_too_low": int((err < 0).sum()),
        })
    table = pd.DataFrame(rows).set_index("method")
    print(f"    Actual: {val['departures'].mean():.4f} per station-hour, "
          f"{daily['departures'].mean():,.0f} per day "
          f"(rainy days {daily.loc[rain, 'departures'].mean():,.0f}, "
          f"dry days {daily.loc[~rain, 'departures'].mean():,.0f})")
    print(table.round({"mean_per_hour": 4, "mean_per_day": 0, "bias_per_day": 0, "bias_%": 1,
                       "bias_rain_days": 0, "bias_dry_days": 0}).to_string())
    table.round(4).to_csv(RESULTS_DIR / "august_bias.csv")


# Real vs predicted city total per day, with the rainy days shaded
def plot_daily(daily, rain):
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    series = [
        ("Baseline", "pred_baseline", "#257de0"),
        ("RF B + lag", "pred_RF_B_lag", "#f47230"),
        ("HGB-poisson B + lag", "pred_HGB_B_lag", "#00b894"),
    ]
    days = pd.to_datetime(daily.index)

    fig, ax = plt.subplots(figsize=(11, 5), dpi=150)
    for d in days[rain.reindex(daily.index).to_numpy()]:
        ax.axvspan(d - pd.Timedelta(hours=12), d + pd.Timedelta(hours=12), color="#eef3f8", zorder=0, lw=0)
    ax.plot(days, daily["departures"], color=ink, lw=2.5, marker="o", ms=4, label="Actual", zorder=4)
    for name, col, color in series:
        ax.plot(days, daily[col], color=color, lw=2, label=name, zorder=3)

    ax.set_title("August 2025: city total departures per day, actual vs predicted",
                 loc="left", color=ink, fontsize=12, pad=24)
    ax.text(0, 1.02, "Shaded = rainy day (≥ 1 mm in opening hours). Trained on Apr–Jul.",
            transform=ax.transAxes, color=ink2, fontsize=9, va="bottom")
    ax.set_ylabel("Departures per day", color=ink2)
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", color=grid, lw=0.8)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.tick_params(colors=ink2, length=0)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="lower left", frameon=False, ncol=4, labelcolor=ink)
    fig.tight_layout()
    path = RESULTS_DIR / "august_daily_totals.png"
    fig.savefig(path, facecolor="white")
    print(f"\n(b) Plot saved: {path.relative_to(RESULTS_DIR.parent)}")


def check_rows(val):
    print("\n(c) Same rows for all methods?")
    _, aug = split_tune(load_table())
    same_keys = (set(zip(val["station_id"], val["hour_utc"]))
                 == set(zip(aug["station_id"], aug["hour_utc"])))
    n_missing = {name: int(val[col].isna().sum()) for name, col in METHODS.items()}
    print(f"    Rows in predictions file: {len(val):,}  |  August rows in table: {len(aug):,}")
    print(f"    Same (station, hour) rows as the table: {same_keys}  |  "
          f"duplicates: {int(val.duplicated(['station_id', 'hour_utc']).sum())}")
    print(f"    Missing predictions per method: {n_missing}")
    print("    All methods are columns in one table, so every measure uses the same rows.")


# The hourly MAE ignores the sign of the errors, while the daily total adds them up
def explain_hour_vs_day(val, daily, rain):
    print("\n(d) Per hour vs city total per day, HGB-poisson A vs B")
    for name, col in [("HGB-poisson A", "pred_HGB_A"), ("HGB-poisson B", "pred_HGB_B")]:
        hour_err = val[col] - val["departures"]
        day_err = daily[col] - daily["departures"]
        print(f"    {name:14} hourly MAE {hour_err.abs().mean():.4f}  |  "
              f"daily total: MAE {day_err.abs().mean():6,.0f}, bias {day_err.mean():+6,.0f}  "
              f"(rainy {day_err[rain].mean():+6,.0f}, dry {day_err[~rain].mean():+6,.0f})")
    diff = daily["pred_HGB_B"] - daily["pred_HGB_A"]
    print(f"    B minus A, predicted trips per day: rainy days {diff[rain].mean():+,.0f}, "
          f"dry days {diff[~rain].mean():+,.0f}")


def check_holidays():
    print("\n(e) Holidays in the period (1 Apr – 31 Oct 2025)")
    table = load_table()
    lib = {d: n for d, n in sorted(holidays.Norway(years=2025).items())
           if dt.date(2025, 4, 1) <= d < dt.date(2025, 11, 1)}
    for d, n in lib.items():
        print(f"    {d}  {d.strftime('%a')}  {n}")
    per_day = table.groupby("date")["is_holiday"].agg(["min", "max"])
    flagged = set(per_day.index[per_day["max"]])
    sundays = {d for d in per_day.index if d.weekday() == 6}
    print(f"    is_holiday is the same for all rows of a day: {(per_day['min'] == per_day['max']).all()}")
    print(f"    Flagged days = the list above: {flagged == set(lib)}  ({len(flagged)} days, "
          f"{int(table['is_holiday'].sum()):,} rows)")
    print(f"    Ordinary Sundays flagged: {len((sundays & flagged) - set(lib))} of {len(sundays)}")
    print(f"    Holidays in Aug–Oct (validation and test): {sum(d.month >= 8 for d in lib)}")


def main():
    val = pd.read_parquet(PROCESSED_DIR / "august_predictions_lag.parquet")
    daily = val.groupby("date")[["departures"] + list(METHODS.values())].sum()
    rain = rain_days(val).reindex(daily.index)

    check_bias(val, daily, rain)
    plot_daily(daily, rain)
    check_rows(val)
    explain_hour_vs_day(val, daily, rain)
    check_holidays()


if __name__ == "__main__":
    main()
