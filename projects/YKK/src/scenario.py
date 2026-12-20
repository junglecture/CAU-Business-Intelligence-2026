"""ROLE C (Thomas) - what-if weather (C8) and replay of a past window (C9).

The dashboard calls these. Nothing here invents a model or a flag rule: the
models, the interval and `flag_days` are role B's (src/model.py), called as
they are. This file only changes the inputs (the weather) or the dates.

    python -m src.scenario            # prints a what-if and a replay, as a check
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import baselines, config, evaluate, features, model


@dataclass
class Fitted:
    """What role B's `model.main` builds before it writes forecast.csv."""
    name: str               # "ridge" or "boosting", the lower test-year MAE
    estimator: object       # refitted on all of daily.csv
    ratios: np.ndarray      # test-year actual / predicted, for the interval
    typical: float          # mean rentals of the last TYPICAL_WINDOW days


def fit(daily: pd.DataFrame) -> Fitted:
    """Same choice as `model.main`: best test-year MAE, then refit on all."""
    train, test = evaluate.time_split(daily)
    fits = {"ridge": model.fit_ridge, "boosting": model.fit_boosting}
    scored = {}
    for name, fit_one in fits.items():
        pred = model.predict(fit_one(train), test)
        scored[name] = (evaluate.mae(test["rentals"], pred), pred)
    name = min(scored, key=lambda n: scored[n][0])
    ratios = (test["rentals"].to_numpy(dtype=float)
              / np.clip(scored[name][1], 1.0, None))
    typical = float(daily["rentals"].tail(config.TYPICAL_WINDOW).mean())
    return Fitted(name, fits[name](daily), ratios, typical)


def weather_for(dates: pd.Series, daily: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Weather for the calendar's own dates, with the calendar columns.

    Open-Meteo's forecast endpoint also serves the recent past, so a calendar
    written a few days ago still gets its own days. Offline, falls back to
    climatology (mean of the same calendar day in past years), and says so.
    """
    dates = pd.DatetimeIndex(pd.to_datetime(dates))
    try:
        weather = features._query(features.FORECAST_URL,
                                  start_date=str(dates[0].date()),
                                  end_date=str(dates[-1].date()))
        weather["date"] = pd.to_datetime(weather["date"])
        weather = weather[weather["date"].isin(dates)].reset_index(drop=True)
        if len(weather) != len(dates) or weather.isna().any().any():
            raise RuntimeError("incomplete forecast")
        source = "Open-Meteo forecast"
    except Exception:  # network, API window, gaps: never break the dashboard
        clim = daily.groupby(daily["date"].dt.dayofyear)[model.WEATHER].mean()
        weather = clim.reindex(dates.dayofyear).reset_index(drop=True)
        weather = weather.fillna(daily[model.WEATHER].mean())
        weather.insert(0, "date", dates)
        source = "climatology (Open-Meteo unreachable)"
    weather["weekday"] = dates.weekday
    weather["month"] = dates.month
    weather["is_holiday"] = features.is_holiday(pd.Series(dates)).to_numpy()
    weather["humidity"] = weather["humidity"].astype(float)
    return weather, source


def adjust(weather: pd.DataFrame, temp_shift: float = 0.0, extra_rain: float = 0.0,
           days: list | None = None) -> pd.DataFrame:
    """The what-if: shift the three temperatures, add rain, on `days` (all if None)."""
    out = weather.copy()
    hit = (np.ones(len(out), bool) if days is None
           else out["date"].isin(pd.to_datetime(days)).to_numpy())
    for col in ("temp_mean", "temp_max", "temp_min"):
        out.loc[hit, col] = out.loc[hit, col] + temp_shift
    out.loc[hit, "precip_mm"] = out.loc[hit, "precip_mm"] + extra_rain
    return out


def forecast(fitted: Fitted, weather: pd.DataFrame) -> pd.DataFrame:
    """forecast.csv's columns for any weather, with role B's own functions."""
    yhat = model.predict(fitted.estimator, weather)
    low, high = model.interval(fitted.ratios, yhat)
    index, flag = model.flag_days(yhat, fitted.typical)
    return pd.DataFrame({
        "date": pd.to_datetime(weather["date"]).to_numpy(),
        "yhat": np.round(yhat).astype(int),
        "lo80": np.clip(np.round(low), 0, None).astype(int),
        "hi80": np.round(high).astype(int),
        "index": index,
        "flag": flag,
    })


# --- C9: replay a past window ------------------------------------------------

def replay_window(daily: pd.DataFrame) -> tuple[pd.Timestamp, pd.Timestamp]:
    """First and last allowed start of a replay: inside the test year only."""
    _, test = evaluate.time_split(daily)
    return test["date"].min(), test["date"].max() - pd.Timedelta(days=config.HORIZON_DAYS - 1)


@dataclass
class Replay:
    days: pd.DataFrame      # one row per day: actual vs predicted vs B1
    scores: dict            # MAE, coverage, flag agreement, rank correlation


def replay(daily: pd.DataFrame, start, model_name: str | None = None) -> Replay:
    """A past fortnight in the test year, predicted as the planner would have.

    The model is trained on the training years only, so it never saw the
    window. It uses the weather that actually happened, so this is the best
    case; a real 14-day forecast is less accurate (report, section 5).
    The index of both the forecast and the actual uses the same `typical`:
    the mean of the 365 days before the window, which the planner had.
    """
    start = pd.Timestamp(start)
    dates = pd.date_range(start, periods=config.HORIZON_DAYS, freq="D")
    train, test = evaluate.time_split(daily)
    window = daily[daily["date"].isin(dates)].reset_index(drop=True)
    if len(window) != config.HORIZON_DAYS or window["date"].min() < test["date"].min():
        lo, hi = replay_window(daily)
        raise ValueError(f"start must be between {lo.date()} and {hi.date()}")

    fits = {"ridge": model.fit_ridge, "boosting": model.fit_boosting}
    if model_name is None:
        model_name = min(fits, key=lambda n: evaluate.mae(
            test["rentals"], model.predict(fits[n](train), test)))
    estimator = fits[model_name](train)

    # Interval ratios from the last training year, not from the test year:
    # the window is inside the test year and must stay unseen.
    inner_train, inner_val = evaluate.time_split(train)
    inner_pred = model.predict(fits[model_name](inner_train), inner_val)
    ratios = inner_val["rentals"].to_numpy(float) / np.clip(inner_pred, 1.0, None)

    history = daily[daily["date"] < start]
    typical = float(history["rentals"].tail(config.TYPICAL_WINDOW).mean())

    yhat = model.predict(estimator, window)
    low, high = model.interval(ratios, yhat)
    index, flag = model.flag_days(yhat, typical)
    actual = window["rentals"].to_numpy(float)
    actual_index, actual_flag = model.flag_days(actual, typical)
    b1 = baselines.b1_same_weekday_month(train, pd.DatetimeIndex(window["date"]))
    b1_index, b1_flag = model.flag_days(b1, typical)

    days = pd.DataFrame({
        "date": window["date"], "temp_mean": window["temp_mean"],
        "precip_mm": window["precip_mm"], "is_holiday": window["is_holiday"],
        "actual": actual.astype(int), "yhat": np.round(yhat).astype(int),
        "lo80": np.round(low).astype(int), "hi80": np.round(high).astype(int),
        "b1": np.round(b1).astype(int),
        "index": index, "flag": flag,
        "actual_index": actual_index, "actual_flag": actual_flag,
        "b1_index": b1_index, "b1_flag": b1_flag,
    })
    rank = lambda pred: float(pd.Series(actual).corr(pd.Series(pred), method="spearman"))
    scores = {
        "model": model_name,
        "typical": typical,
        "mae_model": evaluate.mae(actual, yhat),
        "mae_b1": evaluate.mae(actual, b1),
        "coverage": evaluate.interval_coverage(actual, low, high),
        "flags_right_model": int((flag == actual_flag).sum()),
        "flags_right_b1": int((b1_flag == actual_flag).sum()),
        "rank_model": rank(yhat),
        "rank_b1": rank(b1),
    }
    return Replay(days, scores)


def main() -> None:
    daily = model.load_daily()
    fitted = fit(daily)
    calendar = pd.read_csv(config.forecast_path(), parse_dates=["date"])
    weather, source = weather_for(calendar["date"], daily)
    base = forecast(fitted, weather)
    hot = forecast(fitted, adjust(weather, temp_shift=5, extra_rain=10))
    print(f"model {fitted.name}, weather: {source}")
    print(pd.DataFrame({"date": base["date"].dt.date,
                        "csv_index": calendar["index"], "now_index": base["index"],
                        "+5C+10mm": hot["index"], "flag": hot["flag"]}).to_string(index=False))
    lo, _ = replay_window(daily)
    r = replay(daily, lo + pd.Timedelta(days=60))
    print(r.days[["date", "actual_index", "index", "actual_flag", "flag", "b1_flag"]]
          .to_string(index=False))
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.scores.items()})


if __name__ == "__main__":
    main()
