# Error measures and business numbers used by the whole team.
# MAE is the main measure: how many pickups the forecast is off by, per station and hour
import numpy as np
import pandas as pd


def mae(y, pred):
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(pred))))


def rmse(y, pred):
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(pred)) ** 2)))


# MAE in rainy hours (precipitation above 0) and in dry hours
def mae_rain_dry(df, pred_col):
    rain = df["precipitation_mm"] > 0
    dry = df["precipitation_mm"] == 0
    return (mae(df.loc[rain, "departures"], df.loc[rain, pred_col]),
            mae(df.loc[dry, "departures"], df.loc[dry, pred_col]))


# The n busiest stations, counted in the training rows
def busiest_stations(train, n=50):
    return set(train.groupby("station_id")["departures"].sum().nlargest(n).index)


def mae_busy_quiet(df, pred_col, busy_ids):
    busy = df["station_id"].isin(busy_ids)
    return (mae(df.loc[busy, "departures"], df.loc[busy, pred_col]),
            mae(df.loc[~busy, "departures"], df.loc[~busy, pred_col]))


# One row per method. pred_cols is like {"Baseline": "pred_baseline"}
def evaluate(df, pred_cols, busy_ids):
    rows = []
    for name, col in pred_cols.items():
        mae_rain, mae_dry = mae_rain_dry(df, col)
        mae_busy, mae_quiet = mae_busy_quiet(df, col, busy_ids)
        rows.append({
            "method": name,
            "MAE": mae(df["departures"], df[col]),
            "RMSE": rmse(df["departures"], df[col]),
            "MAE_rain": mae_rain, "MAE_dry": mae_dry,
            "MAE_busy": mae_busy, "MAE_quiet": mae_quiet,
        })
    return pd.DataFrame(rows).set_index("method").round(4)


# Business numbers for Tomorrow's refill plan.
# The plan is made per day (date in Oslo time), so the hours are summed first.

WEATHER_COLS = ["temperature_c", "precipitation_mm", "wind_speed_ms"]


# Adds the hourly weather and the station position to the saved predictions.
# Joined on the UTC hour, so the summer time change on 26 Oct is no problem
def add_weather(preds, table):
    out = preds.copy()
    out["station_id"] = out["station_id"].astype(str)
    out["hour_utc"] = pd.to_datetime(out["datetime"], utc=True)
    weather = table.groupby("hour_utc")[WEATHER_COLS].first()
    stations = (table.assign(station_id=table["station_id"].astype(str))
                .groupby("station_id")[["latitude", "longitude"]].first())
    out = out.join(weather, on="hour_utc").join(stations, on="station_id")
    missing = out[WEATHER_COLS + ["latitude"]].isna().any(axis=1).sum()
    if missing:
        raise ValueError(f"{missing} rows got no weather or position")
    return out


# Rainy day = at least 1 mm summed over the open hours. The rain is the same for
# the whole city, so we sum over the hours and not over every station row
def rain_day(df, rain_mm=1.0):
    per_day = df.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
    return per_day >= rain_mm


def _per_station_day(df, pred_col, actual_col="departures"):
    return df.groupby(["date", "station_id"])[[actual_col, pred_col]].sum()


# Per day: how many of the plan's k stations are also in the real top k (Precision@k = this / k)
def right_stops_per_day(df, pred_col, k=20, actual_col="departures"):
    daily = _per_station_day(df, pred_col, actual_col)
    hits = {}
    for day, g in daily.groupby(level="date"):
        real = set(g[actual_col].nlargest(k).index.get_level_values("station_id"))
        plan = set(g[pred_col].nlargest(k).index.get_level_values("station_id"))
        hits[day] = len(real & plan)
    return pd.Series(hits, name="right_stops")


# Per day: real pickups at the plan's k stations divided by real pickups at the real top k
def demand_covered(df, pred_col, k=20, actual_col="departures"):
    daily = _per_station_day(df, pred_col, actual_col)
    share = {}
    for day, g in daily.groupby(level="date"):
        plan_real = g.loc[g[pred_col].nlargest(k).index, actual_col].sum()
        best_real = g[actual_col].nlargest(k).sum()
        share[day] = plan_real / best_real if best_real else float("nan")
    return pd.Series(share, name="demand_covered")


# Real and predicted city total per day. error = predicted - real, so positive means too many
def daily_total_error(df, pred_col, actual_col="departures"):
    daily = df.groupby("date")[[actual_col, pred_col]].sum()
    err = daily[pred_col] - daily[actual_col]
    return pd.DataFrame({
        "actual_total": daily[actual_col], "pred_total": daily[pred_col],
        "error": err, "abs_error": err.abs(),
    })


def all_rain_dry(per_day, rain):
    rain = rain.reindex(per_day.index)
    return per_day.mean(), per_day[rain].mean(), per_day[~rain].mean()


# Returns a summary with one row per method, and a table with one row per method and day
def business_numbers(df, pred_cols, k=20):
    rain = rain_day(df)
    rows, per_day = [], []
    for name, col in pred_cols.items():
        stops = right_stops_per_day(df, col, k)
        covered = demand_covered(df, col, k)
        total = daily_total_error(df, col)
        row = {"method": name}
        for label, series in [
            ("right_stops", stops),
            ("precision_at_20", stops / k),
            ("demand_covered_pct", 100 * covered),
            ("daily_total_error", total["abs_error"]),
            ("bias_per_day", total["error"]),
        ]:
            a, r, d = all_rain_dry(series, rain)
            row.update({f"{label}_all": a, f"{label}_rain_days": r, f"{label}_dry_days": d})
        rows.append(row)
        per_day.append(total.assign(method=name, right_stops=stops, demand_covered=covered,
                                    rain_day=rain.reindex(total.index)))
    summary = pd.DataFrame(rows).set_index("method").round(4)
    per_day = pd.concat(per_day).rename_axis("date").reset_index().round(4)
    return summary, per_day
