# Step 13: error analysis, where does model B fail? Uses the saved test predictions (Sep-Oct).
# Biggest misses, stations with the biggest errors, possibly empty stations, busy vs quiet and
# centre vs outer stations, and the days where B's city total is closest.
# Saved in results/error_analysis/ and reports/error_analysis.md
from pathlib import Path

import numpy as np
import pandas as pd

from metrics import add_weather, busiest_stations, rain_day

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
OUT_DIR = RESULTS_DIR / "error_analysis"
TABLE = ROOT / "data" / "processed" / "station_hour_weather.parquet"
TRAIN_MONTHS = [4, 5, 6, 7, 8]
CENTRE = (59.9111, 10.7503)  # Oslo Central Station
BUSY_EXPECTED = 3  # model B expected at least this many pickups


# Straight-line distance in km, good enough inside one city
def km_from_centre(lat, lon):
    dy = (lat - CENTRE[0]) * 111.0
    dx = (lon - CENTRE[1]) * 111.0 * np.cos(np.radians(CENTRE[0]))
    return np.sqrt(dx ** 2 + dy ** 2)


def markdown(df, floatfmt="{:,.2f}"):
    cols = [df.index.name or ""] + list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for idx, row in zip(df.index, df.astype(object).itertuples(index=False)):
        cells = [floatfmt.format(v) if isinstance(v, float) else (f"{v:,}" if isinstance(v, int) else str(v))
                 for v in row]
        lines.append("| " + " | ".join([str(idx)] + cells) + " |")
    return "\n".join(lines)


def group_errors(df, col):
    rows = []
    for name, g in df.groupby(col, observed=True):
        mean = g["departures"].mean()
        rows.append({
            col: name, "stations": g["station_id"].nunique(),
            "mean_pickups_per_hour": mean,
            "MAE_baseline": (g["departures"] - g["pred_baseline"]).abs().mean(),
            "MAE_B": g["abs_err_B"].mean(),
            "MAE_B_relative": g["abs_err_B"].mean() / mean,
            "bias_B": (g["pred_B"] - g["departures"]).mean(),
        })
    return pd.DataFrame(rows).set_index(col).round(3)


def main():
    OUT_DIR.mkdir(exist_ok=True)
    preds = pd.read_csv(RESULTS_DIR / "predictions_test.csv")
    table = pd.read_parquet(TABLE)
    df = add_weather(preds, table).rename(columns={"actual": "departures"})
    df["is_holiday"] = df["hour_utc"].map(table.groupby("hour_utc")["is_holiday"].first())
    local = df["hour_utc"].dt.tz_convert("Europe/Oslo")
    df["hour"], df["weekday"] = local.dt.hour, local.dt.day_name()
    df["err_B"] = df["departures"] - df["pred_B"]
    df["abs_err_B"] = df["err_B"].abs()
    rain = rain_day(df)
    df["rain_day"] = df["date"].map(rain)

    train = table[table["month"].isin(TRAIN_MONTHS)]
    busy_ids = {str(s) for s in busiest_stations(train, n=50)}
    df["busy"] = np.where(df["station_id"].isin(busy_ids), "50 busiest", "other stations")
    df["km_from_centre"] = km_from_centre(df["latitude"], df["longitude"])
    df["distance"] = pd.cut(df["km_from_centre"], [0, 2, 4, 100], labels=["under 2 km", "2–4 km", "over 4 km"])

    # 1. The 10 biggest misses
    misses = (df.nlargest(10, "abs_err_B")
              [["station_name", "date", "weekday", "hour", "departures", "pred_B", "pred_baseline",
                "precipitation_mm", "temperature_c", "is_holiday", "rain_day"]]
              .round(1).reset_index(drop=True))
    misses.index = misses.index + 1
    misses.index.name = "rank"
    misses.to_csv(OUT_DIR / "biggest_misses.csv")

    # 2. Stations with the biggest errors
    stations = (df.groupby("station_name")
                .agg(mean_pickups_per_hour=("departures", "mean"), MAE_B=("abs_err_B", "mean"),
                     MAE_baseline=("pred_baseline", lambda s: (df.loc[s.index, "departures"] - s).abs().mean()))
                .assign(MAE_B_relative=lambda t: t["MAE_B"] / t["mean_pickups_per_hour"])
                .sort_values("MAE_B", ascending=False).round(3))
    stations.to_csv(OUT_DIR / "station_errors.csv")

    # 3. Maybe empty: 0 pickups at a busy station in daytime while B expected 3 or more
    daytime_busy = df[(df["busy"] == "50 busiest") & df["hour"].between(7, 21)]
    zero = daytime_busy[daytime_busy["departures"] == 0]
    suspicious = zero[zero["pred_B"] >= BUSY_EXPECTED]
    empty_summary = pd.DataFrame({
        "daytime_hours_at_50_busiest": [len(daytime_busy)],
        "hours_with_0_pickups": [len(zero)],
        "share_with_0_pickups_pct": [round(100 * len(zero) / len(daytime_busy), 1)],
        f"hours_with_0_while_B_expected_{BUSY_EXPECTED}_or_more": [len(suspicious)],
    })
    empty_summary.to_csv(OUT_DIR / "possibly_empty_summary.csv", index=False)
    empty_by_station = suspicious.groupby("station_name").size().sort_values(ascending=False).rename("hours")
    empty_by_station.to_csv(OUT_DIR / "possibly_empty_by_station.csv")

    # 4. Busy vs quiet, and centre vs outer areas
    by_busy = group_errors(df, "busy")
    by_distance = group_errors(df, "distance")
    by_busy.to_csv(OUT_DIR / "errors_busy_quiet.csv")
    by_distance.to_csv(OUT_DIR / "errors_by_distance.csv")

    # 5. Days where B is closest on the city total
    daily = df.groupby("date")[["departures", "pred_baseline", "pred_A", "pred_B"]].sum()
    err = {c: (daily[c] - daily["departures"]).abs() for c in ["pred_baseline", "pred_A", "pred_B"]}
    is_rain = rain.reindex(daily.index)
    days_won = pd.DataFrame({
        "B closer than": ["baseline", "model A"],
        "all days": [f"{(err['pred_B'] < err[c]).sum()} of {len(daily)}" for c in ["pred_baseline", "pred_A"]],
        "rainy days": [f"{(err['pred_B'] < err[c])[is_rain].sum()} of {int(is_rain.sum())}" for c in ["pred_baseline", "pred_A"]],
        "dry days": [f"{(err['pred_B'] < err[c])[~is_rain].sum()} of {int((~is_rain).sum())}" for c in ["pred_baseline", "pred_A"]],
    }).set_index("B closer than")
    days_won.to_csv(OUT_DIR / "days_won.csv")

    md = [
        "# Error analysis – test months September–October 2025", "",
        "Model B (Random Forest with weather) unless stated. Made by `src/13_error_analysis.py` "
        "from `results/predictions_test.csv`.", "",
        "## 1. The 10 biggest misses (station and hour)", "",
        "departures = real pickups that hour. precipitation_mm is the rain in that hour; rain_day is whether "
        "the whole day had at least 1 mm. We can only see the weekday, the hour, the weather and "
        "public holidays; events are not in our data.", "", markdown(misses, "{:,.1f}"), "",
        "## 2. Stations with the biggest errors (top 10)", "",
        "MAE_B_relative = MAE divided by the station's mean pickups per hour.", "",
        markdown(stations.head(10)), "",
        "## 3. Possibly empty stations", "",
        f"Daytime hours (07–21) at the 50 busiest stations with 0 pickups, and the hours where model B "
        f"expected {BUSY_EXPECTED} or more. Trips only show met demand, so 0 pickups at a busy station may "
        "mean it was empty. This is a sign, not proof.", "",
        markdown(pd.DataFrame({"value": [f"{v:,}" if isinstance(v, (int, np.integer)) else f"{v}"
                                         for v in (empty_summary[c].iloc[0] for c in empty_summary.columns)]},
                              index=pd.Index(empty_summary.columns, name="measure"))), "",
        "Stations with the most such hours:", "",
        markdown(empty_by_station.head(10).to_frame()), "",
        "## 4. Busy vs quiet stations, centre vs outer areas", "",
        "Distance in a straight line from Oslo Central Station.", "",
        markdown(by_busy, "{:,.3f}"), "", markdown(by_distance, "{:,.3f}"), "",
        "## 5. Days won on the city's daily total", "",
        "The day's forecast of the city's total pickups is closer to the real total.", "",
        markdown(days_won), "",
    ]
    (ROOT / "reports" / "error_analysis.md").write_text("\n".join(md), encoding="utf-8")

    print("\n".join(md))


if __name__ == "__main__":
    main()
