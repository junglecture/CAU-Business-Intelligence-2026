"""ROLE B (Leo) - B11: what the forecast weather costs us.

The models learn from *observed* weather and are run on *forecast* weather,
which is less accurate. This measures the gap instead of assuming it.

Open-Meteo's previous-runs archive returns what a forecast issued N days
earlier actually said. For our test year it carries N = 1..7; days 8..14 are
not archived that far back, so they are extrapolated from the measured growth
and labelled as extrapolated wherever they appear.

    python -m src.realism        # writes reports/realism.csv

The headline: the MAE reported in reports/metrics.csv is measured on observed
weather and is therefore an upper bound on real performance.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

from src import config

PREVIOUS_RUNS_URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
MEASURED_HORIZONS = range(1, 8)         # 8..14 are not in the archive
CACHE = config.RAW / "archived_forecasts.csv"

# hourly variable -> (contract column, how to aggregate to a day)
HOURLY = {
    "temperature_2m": ("temp", ("mean", "max", "min")),
    "precipitation": ("precip_mm", ("sum",)),
    "relative_humidity_2m": ("humidity", ("mean",)),
    "wind_speed_10m": ("wind_mean", ("mean",)),
}


def _fetch_horizon(start: str, end: str, horizon: int) -> pd.DataFrame:
    """One horizon's archived forecast, aggregated from hourly to daily."""
    import requests

    names = [f"{v}_previous_day{horizon}" for v in HOURLY]
    response = requests.get(PREVIOUS_RUNS_URL, params={
        "latitude": config.SEOUL_LAT, "longitude": config.SEOUL_LON,
        "start_date": start, "end_date": end, "timezone": config.TZ,
        "hourly": ",".join(names), "wind_speed_unit": "ms",
    }, timeout=120)
    response.raise_for_status()
    hourly = pd.DataFrame(response.json()["hourly"])
    hourly["date"] = pd.to_datetime(hourly.pop("time")).dt.normalize()

    daily = pd.DataFrame({"date": sorted(hourly["date"].unique())}).set_index("date")
    grouped = hourly.groupby("date")
    for variable, (_, aggregations) in HOURLY.items():
        column = f"{variable}_previous_day{horizon}"
        series = grouped[column]
        if variable == "temperature_2m":
            daily["temp_mean"] = series.mean()
            daily["temp_max"] = series.max()
            daily["temp_min"] = series.min()
        elif variable == "precipitation":
            daily["precip_mm"] = series.sum(min_count=1)
        elif variable == "relative_humidity_2m":
            daily["humidity"] = series.mean()
        else:
            daily["wind_mean"] = series.mean()

    daily["horizon"] = horizon
    return daily.reset_index()


def fetch_archived(start: str, end: str, refresh: bool = False) -> pd.DataFrame:
    """Archived forecasts for every measured horizon, cached on disk."""
    if CACHE.exists() and not refresh:
        cached = pd.read_csv(CACHE, parse_dates=["date"])
        if (cached["date"].min() <= pd.Timestamp(start)
                and cached["date"].max() >= pd.Timestamp(end)):
            return cached

    config.RAW.mkdir(parents=True, exist_ok=True)
    frames = []
    for horizon in MEASURED_HORIZONS:
        print(f"  archived forecast, {horizon} day(s) ahead", flush=True)
        frames.append(_fetch_horizon(start, end, horizon))
        time.sleep(1.0)
    archived = pd.concat(frames, ignore_index=True)
    archived = archived.dropna(subset=["temp_mean"])
    archived.to_csv(CACHE, index=False)
    return archived


def weather_error(observed: pd.DataFrame, archived: pd.DataFrame) -> pd.DataFrame:
    """How wrong the weather forecast itself was, per horizon and variable."""
    columns = ["temp_mean", "temp_max", "temp_min", "precip_mm", "wind_mean", "humidity"]
    rows = []
    for horizon, part in archived.groupby("horizon"):
        merged = observed.merge(part, on="date", suffixes=("_obs", "_fc"))
        for column in columns:
            error = (merged[f"{column}_fc"] - merged[f"{column}_obs"]).abs()
            rows.append({"horizon": int(horizon), "variable": column,
                         "mae": round(float(error.mean()), 3), "days": len(merged)})
        rain_obs = merged["precip_mm_obs"] > 0.1
        rain_fc = merged["precip_mm_fc"] > 0.1
        rows.append({"horizon": int(horizon), "variable": "rain_day_agreement",
                     "mae": round(float((rain_obs == rain_fc).mean()), 3),
                     "days": len(merged)})
    return pd.DataFrame(rows)


def demand_error(daily: pd.DataFrame, archived: pd.DataFrame) -> pd.DataFrame:
    """Model MAE when the test year is re-predicted from forecast weather.

    Same fitted model throughout - only the weather it is fed changes - so the
    difference is attributable to the forecast and nothing else.
    """
    from src import evaluate, model

    train, test = evaluate.time_split(daily)
    fitted = model.fit_boosting(train)
    y_true = test["rentals"].to_numpy(dtype=float)
    clean = evaluate.mae(y_true, model.predict(fitted, test))

    rows = [{"horizon": 0, "mae": round(clean, 1), "vs_observed_pct": 0.0,
             "days": len(test), "source": "observed weather (upper bound)"}]

    for horizon, part in archived.groupby("horizon"):
        swapped = test.drop(columns=[c for c in part.columns
                                     if c not in ("date", "horizon")])
        swapped = swapped.merge(part.drop(columns="horizon"), on="date")
        if swapped.empty:
            continue
        actual = swapped["rentals"].to_numpy(dtype=float)
        score = evaluate.mae(actual, model.predict(fitted, swapped))
        rows.append({"horizon": int(horizon), "mae": round(score, 1),
                     "vs_observed_pct": round(100 * (score - clean) / clean, 1),
                     "days": len(swapped), "source": "archived forecast (measured)"})
    return pd.DataFrame(rows)


def extrapolate(measured: pd.DataFrame, through: int = config.HORIZON_DAYS) -> pd.DataFrame:
    """Extend the measured degradation curve to day 14.

    A straight line through the measured horizons. Clearly marked, because the
    archive does not cover days 8 to 14 and we are not pretending it does.
    """
    usable = measured[measured["horizon"] > 0]
    if len(usable) < 2:
        return pd.DataFrame()
    slope, intercept = np.polyfit(usable["horizon"], usable["vs_observed_pct"], 1)
    rows = [{"horizon": h, "mae": None,
             "vs_observed_pct": round(float(slope * h + intercept), 1),
             "days": 0, "source": "EXTRAPOLATED, not measured"}
            for h in range(int(usable["horizon"].max()) + 1, through + 1)]
    return pd.DataFrame(rows)


def main() -> None:
    from src import model

    daily = model.load_daily()
    if config.daily_path().parent == config.MOCK:
        print("WARNING: reading SYNTHETIC data - these numbers are not results.")

    from src import evaluate
    _, test = evaluate.time_split(daily)
    start = str(test["date"].min().date())
    end = str(test["date"].max().date())
    print(f"test year {start} .. {end}")

    archived = fetch_archived(start, end)
    errors = weather_error(daily, archived)
    demand = demand_error(daily, archived)
    demand = pd.concat([demand, extrapolate(demand)], ignore_index=True)

    config.REPORTS.mkdir(parents=True, exist_ok=True)
    errors.to_csv(config.REPORTS / "realism_weather.csv", index=False)
    demand.to_csv(config.REPORTS / "realism.csv", index=False)

    print("\nHow wrong the weather forecast was:")
    print(errors[errors["variable"].isin(["temp_mean", "precip_mm", "rain_day_agreement"])]
          .pivot(index="horizon", columns="variable", values="mae").to_string())
    print("\nWhat that costs the demand model:")
    print(demand.to_string(index=False))
    print(f"\n-> {config.REPORTS / 'realism.csv'}")


if __name__ == "__main__":
    main()
