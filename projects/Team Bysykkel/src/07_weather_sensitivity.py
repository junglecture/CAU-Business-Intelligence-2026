# Step 7: which stations react most and least to rain?
# The rain/dry ratio per station is from the training months only, compared within the same hour of the day.
# Stations with under 30 rainy hours or under 500 trips are skipped, with few trips the ratio is mostly noise.
# Also shows the MAE drop from model A to B on the test months
from pathlib import Path

import numpy as np
import pandas as pd

from metrics import mae
from model_prep import load_table, split

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
MIN_RAINY_HOURS = 30
MIN_TRIPS = 500
N = 10


# Ratio of mean departures in rain vs dry hours per hour of the day, then a weighted mean per station.
# Hours with 0 departures in dry weather are skipped since the ratio isn't defined there
def rain_dry_ratio(train):
    df = train.assign(rainy=train["precipitation_mm"] > 0)
    per_hour = df.groupby(["station_id", "hour", "rainy"])["departures"].agg(["mean", "size"]).unstack("rainy")
    per_hour.columns = [f"{stat}_{'rain' if r else 'dry'}" for stat, r in per_hour.columns]
    per_hour = per_hour.dropna(subset=["mean_rain", "mean_dry"])
    per_hour = per_hour[per_hour["mean_dry"] > 0]
    per_hour["ratio"] = per_hour["mean_rain"] / per_hour["mean_dry"]

    stations = per_hour.groupby("station_id").apply(
        lambda g: pd.Series({
            "rainy_hours": int(g["size_rain"].sum()),
            "rain_dry_ratio": np.average(g["ratio"], weights=g["size_rain"]),
        }),
        include_groups=False)
    # Rainy hours over all hours of the day, also the ones skipped above
    stations["rainy_hours"] = df[df["rainy"]].groupby("station_id").size().reindex(stations.index)
    stations["trips_train"] = df.groupby("station_id")["departures"].sum().reindex(stations.index)
    return stations


def mae_drop(preds):
    out = preds.groupby("station_id").apply(
        lambda g: pd.Series({"MAE_A": mae(g["actual"], g["pred_A"]), "MAE_B": mae(g["actual"], g["pred_B"])}),
        include_groups=False)
    out["MAE_drop"] = out["MAE_A"] - out["MAE_B"]
    out["MAE_drop_%"] = 100 * out["MAE_drop"] / out["MAE_A"]
    return out


def operator_line(name, ratio):
    change = round(100 * (1 - ratio))
    if change > 0:
        return f"{name}: about {change}% fewer pickups in rainy hours"
    if change < 0:
        return f"{name}: about {-change}% more pickups in rainy hours"
    return f"{name}: about the same number of pickups in rain as in dry weather"


def main():
    train, _ = split(load_table())
    names = train.groupby("station_id")["station_name"].agg(lambda s: s.mode().iat[0])

    ratio = rain_dry_ratio(train)
    few_rain = ratio["rainy_hours"] < MIN_RAINY_HOURS
    few_trips = ratio["trips_train"] < MIN_TRIPS
    no_ratio = train["station_id"].nunique() - len(ratio)
    ratio = ratio[~few_rain & ~few_trips]
    print(f"Stations kept: {len(ratio)}  |  skipped: < {MIN_RAINY_HOURS} rainy hours "
          f"{int(few_rain.sum())}, < {MIN_TRIPS} trips {int((few_trips & ~few_rain).sum())}, "
          f"no ratio {no_ratio}")

    preds = pd.read_csv(RESULTS_DIR / "predictions_test.csv", dtype={"station_id": str})
    stations = ratio.join(mae_drop(preds), how="left")
    stations.insert(0, "station_name", names.reindex(stations.index))
    stations["rain_change_%"] = 100 * (stations["rain_dry_ratio"] - 1)

    ranked = stations.sort_values("rain_dry_ratio")
    most = ranked.head(N).assign(group="most sensitive")
    least = ranked.tail(N).iloc[::-1].assign(group="least sensitive")
    out = pd.concat([most, least])
    out["operator_line"] = [operator_line(n, r) for n, r in zip(out["station_name"], out["rain_dry_ratio"])]

    cols = ["group", "station_name", "trips_train", "rainy_hours", "rain_dry_ratio", "rain_change_%",
            "MAE_A", "MAE_B", "MAE_drop", "MAE_drop_%", "operator_line"]
    out = out[cols].round({"rain_dry_ratio": 3, "rain_change_%": 1, "MAE_A": 4, "MAE_B": 4,
                           "MAE_drop": 4, "MAE_drop_%": 1})
    out.to_csv(RESULTS_DIR / "weather_sensitive_stations.csv", index_label="station_id")

    # Does a big rain effect go together with a big gain from the weather in the model?
    corr = stations["rain_dry_ratio"].corr(stations["MAE_drop_%"], method="spearman")
    print(f"All stations: median rain change {stations['rain_change_%'].median():+.1f}%  |  "
          f"median MAE drop A→B {stations['MAE_drop_%'].median():.1f}%  |  "
          f"Spearman(ratio, MAE drop %) = {corr:.2f}")
    with pd.option_context("display.width", 200):
        print(out.drop(columns="operator_line").to_string())
    print("\nFor the operator:")
    for group, g in out.groupby("group", sort=False):
        print(f"  {group}:")
        for line in g["operator_line"]:
            print(f"    {line}")


if __name__ == "__main__":
    main()
