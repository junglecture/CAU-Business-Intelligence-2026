"""ROLE B (Leo) - B12: H3 (rider groups) and H4 (unseen districts).

    python -m src.segments       # writes reports/h3_by_group.csv, h4_by_district.csv

H3: does weather help some rider groups more than others? Pass type and age
group are modelled separately rather than as the 32-cell cross, so every
segment keeps enough days to be worth a number.

H4: does the weather-to-demand relationship learned on some districts carry to
districts the model never saw? One district is held out at a time, the model is
trained on the total of the other 24, and its prediction is scaled by the held
out district's share of that total - a share taken from the training period
only, never from the test year.

Both read role A's files from CONTRACTS.md section 4. 2025-02-28 is dropped
from every segment table: its source file was truncated, so its splits are
partial even though its daily total was patched.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config

TRUNCATED_DAY = pd.Timestamp("2025-02-28")
WEATHER_COLUMNS = ["temp_mean", "temp_max", "temp_min", "precip_mm",
                   "wind_mean", "humidity", "weekday", "month", "is_holiday"]


def _with_weather(series: pd.DataFrame, daily: pd.DataFrame) -> pd.DataFrame:
    """Attach the weather and calendar columns to a segment's daily totals."""
    merged = series.merge(daily[["date"] + WEATHER_COLUMNS], on="date", how="inner")
    return merged.sort_values("date").reset_index(drop=True)


def _score(segment: pd.DataFrame) -> dict | None:
    """MAE of the weather model and of baseline B1 on the held-out year."""
    from src import baselines, evaluate, model

    if len(segment) < 400 or segment["rentals"].sum() == 0:
        return None
    train, test = evaluate.time_split(segment)
    if len(test) < 30 or train["rentals"].sum() == 0:
        return None

    y_true = test["rentals"].to_numpy(dtype=float)
    weather_mae = evaluate.mae(y_true, model.predict(model.fit_boosting(train), test))
    baseline_mae = evaluate.mae(
        y_true, baselines.b1_same_weekday_month(train, pd.DatetimeIndex(test["date"])))

    return {
        "days": len(segment),
        "mean_rentals": round(float(segment["rentals"].mean()), 1),
        "b1_mae": round(baseline_mae, 1),
        "model_mae": round(weather_mae, 1),
        "gain_pct": round(100 * (baseline_mae - weather_mae) / baseline_mae, 1),
        "model_mape_pct": round(100 * weather_mae / max(y_true.mean(), 1), 1),
    }


def h3(daily: pd.DataFrame) -> pd.DataFrame:
    """H3: the weather gain per pass type and per age group, separately."""
    groups = pd.read_csv(config.PROCESSED / "rentals_by_group.csv",
                         parse_dates=["date"])
    groups = groups[groups["date"] != TRUNCATED_DAY]

    rows = []
    for dimension in ("pass_type", "age_group"):
        totals = (groups.groupby(["date", dimension], as_index=False)["rentals"].sum())
        for level, part in totals.groupby(dimension):
            scored = _score(_with_weather(part[["date", "rentals"]], daily))
            if scored is None:
                rows.append({"dimension": dimension, "segment": str(level),
                             "days": 0, "note": "too few days or no rentals"})
                continue
            rows.append({"dimension": dimension, "segment": str(level), **scored})

    # The whole network, for reference: H3 is about the spread around this.
    overall = _score(daily[["date", "rentals"] + WEATHER_COLUMNS])
    if overall is not None:
        rows.append({"dimension": "all", "segment": "whole network", **overall})
    return pd.DataFrame(rows)


def h4(daily: pd.DataFrame) -> pd.DataFrame:
    """H4: leave one district out, train on the other 24, predict the held-out one."""
    from src import baselines, evaluate, model

    districts = pd.read_csv(config.PROCESSED / "rentals_by_district.csv",
                            parse_dates=["date"])
    districts = districts[(districts["district"] != "unmapped")
                          & (districts["date"] != TRUNCATED_DAY)]
    names = sorted(districts["district"].unique())

    rows = []
    for held_out in names:
        mine = districts[districts["district"] == held_out][["date", "rentals"]]
        others = (districts[districts["district"] != held_out]
                  .groupby("date", as_index=False)["rentals"].sum())

        mine_frame = _with_weather(mine, daily)
        others_frame = _with_weather(others, daily)
        if len(mine_frame) < 400:
            continue

        others_train, _ = evaluate.time_split(others_frame)
        mine_train, mine_test = evaluate.time_split(mine_frame)

        # Share taken from the training period only.
        share = mine_train["rentals"].sum() / max(others_train["rentals"].sum(), 1)

        fitted = model.fit_boosting(others_train)
        transferred = model.predict(fitted, mine_test) * share
        y_true = mine_test["rentals"].to_numpy(dtype=float)

        own_baseline = baselines.b1_same_weekday_month(
            mine_train, pd.DatetimeIndex(mine_test["date"]))

        transfer_mae = evaluate.mae(y_true, transferred)
        baseline_mae = evaluate.mae(y_true, own_baseline)
        rows.append({
            "district": held_out,
            "share_of_network_pct": round(100 * share / (1 + share), 2),
            "mean_rentals": round(float(mine_frame["rentals"].mean()), 1),
            "own_b1_mae": round(baseline_mae, 1),
            "transferred_mae": round(transfer_mae, 1),
            "gain_pct": round(100 * (baseline_mae - transfer_mae) / baseline_mae, 1),
            "beats_own_baseline": bool(transfer_mae < baseline_mae),
        })
    return pd.DataFrame(rows).sort_values("gain_pct", ascending=False)


def main() -> None:
    from src import model

    daily = model.load_daily()
    if config.daily_path().parent == config.MOCK:
        print("WARNING: reading SYNTHETIC data - these numbers are not results.")

    config.REPORTS.mkdir(parents=True, exist_ok=True)

    table3 = h3(daily)
    table3.to_csv(config.REPORTS / "h3_by_group.csv", index=False)
    print("H3 - weather gain over B1, per rider group:")
    print(table3.to_string(index=False))

    scored = table3[table3["dimension"] != "all"].dropna(subset=["gain_pct"])
    if not scored.empty:
        print(f"\nH3 spread: gain ranges {scored['gain_pct'].min():.1f}% to "
              f"{scored['gain_pct'].max():.1f}% across {len(scored)} segments")

    table4 = h4(daily)
    table4.to_csv(config.REPORTS / "h4_by_district.csv", index=False)
    print("\nH4 - model trained on the other 24 districts, applied to the held-out one:")
    print(table4.to_string(index=False))
    if not table4.empty:
        print(f"\nH4: beats the district's own baseline in "
              f"{int(table4['beats_own_baseline'].sum())} of {len(table4)} districts")
    print(f"\n-> {config.REPORTS / 'h3_by_group.csv'}, "
          f"{config.REPORTS / 'h4_by_district.csv'}")


if __name__ == "__main__":
    main()
