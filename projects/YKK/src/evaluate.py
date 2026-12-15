"""ROLE B (Leo) - the evaluation protocol and the H1 result table.

    python -m src.evaluate       # writes reports/metrics.csv

Rule: the last config.TEST_MONTHS months are the test set and are never
shuffled. Anything tuned is tuned inside the training years, never on the test
set - RidgeCV picks its alpha by cross-validation on train only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config


def time_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(train, test) cut at the last config.TEST_MONTHS months. No shuffling."""
    df = df.sort_values("date")
    cutoff = df["date"].max() - pd.DateOffset(months=config.TEST_MONTHS)
    train = df[df["date"] <= cutoff].reset_index(drop=True)
    test = df[df["date"] > cutoff].reset_index(drop=True)
    if train.empty or test.empty:
        raise ValueError(f"split at {cutoff.date()} left train={len(train)} "
                         f"test={len(test)}; not enough history")
    return train, test


def mae(y_true, y_pred) -> float:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs(y_true - y_pred)))


def interval_coverage(y_true, lo, hi) -> float:
    """Share of actuals inside the interval. Should be near 0.80."""
    y_true = np.asarray(y_true, dtype=float)
    inside = (y_true >= np.asarray(lo, dtype=float)) & (y_true <= np.asarray(hi, dtype=float))
    return float(np.mean(inside))


def extreme_day_hit_rate(y_true, y_pred, q: float = 0.2) -> dict:
    """Of the days we predict as the quietest/busiest q, how many really were.

    Measured over whatever slice is passed in. Over a whole year this mostly
    measures seasonality - the quietest days of the year are in January
    whatever the model does - so the headline number is the windowed one
    below, not this.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    k = max(1, int(round(q * len(y_true))))

    true_rank = np.argsort(y_true)
    pred_rank = np.argsort(y_pred)
    quiet = len(set(pred_rank[:k]) & set(true_rank[:k])) / k
    busy = len(set(pred_rank[-k:]) & set(true_rank[-k:])) / k
    return {"quiet": quiet, "busy": busy, "k": k}


def _windows(n: int, window: int):
    """Non-overlapping consecutive blocks of `window` days."""
    for start in range(0, n - window + 1, window):
        yield slice(start, start + window)


def windowed_hit_rate(y_true, y_pred, q: float = 0.2,
                      window: int = config.HORIZON_DAYS) -> dict:
    """extreme_day_hit_rate inside each 14-day block, averaged.

    This is the honest version: the planner only ever sees one fortnight, so
    ranking a whole year is not the decision being made.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    scored = [extreme_day_hit_rate(y_true[s], y_pred[s], q)
              for s in _windows(len(y_true), window)]
    return {
        "quiet": float(np.mean([s["quiet"] for s in scored])),
        "busy": float(np.mean([s["busy"] for s in scored])),
        "n_windows": len(scored),
    }


def windowed_rank_correlation(y_true, y_pred,
                              window: int = config.HORIZON_DAYS) -> dict:
    """Spearman rho of predicted against actual, inside each 14-day block.

    Does the forecast put the fortnight's days in the right order? A constant
    prediction scores nan, which is reported rather than hidden.
    """
    import warnings

    from scipy.stats import ConstantInputWarning, spearmanr

    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    with warnings.catch_warnings():
        # A flat fortnight has no rank order, so rho is undefined. That is a
        # real property of the prediction, not a problem: those windows come
        # back nan, are dropped below, and n_windows says how many survived.
        warnings.simplefilter("ignore", ConstantInputWarning)
        rhos = np.array([spearmanr(y_true[s], y_pred[s]).statistic
                         for s in _windows(len(y_true), window)], dtype=float)
    usable = rhos[~np.isnan(rhos)]
    return {
        "median": float(np.median(usable)) if len(usable) else float("nan"),
        "share_above_0.5": float(np.mean(usable > 0.5)) if len(usable) else float("nan"),
        "n_windows": len(usable),
    }


def errors_by_condition(test: pd.DataFrame, y_pred) -> pd.DataFrame:
    """B10: MAE and signed bias by weather condition. Where the model fails.

    Bias matters more than MAE for this decision: a model that runs low on
    busy days sends too few rebalancing crews, which is the expensive
    direction.
    """
    frame = test.copy()
    frame["pred"] = np.asarray(y_pred, dtype=float)
    frame["abs_error"] = (frame["rentals"] - frame["pred"]).abs()
    frame["error"] = frame["rentals"] - frame["pred"]

    rain = pd.cut(frame["precip_mm"], [-0.01, 0.09, 5, 20, 1e9],
                  labels=["dry", "0-5mm", "5-20mm", ">20mm"])
    temp = pd.cut(frame["temp_mean"], [-100, 0, 10, 20, 28, 100],
                  labels=["<0C", "0-10C", "10-20C", "20-28C", ">28C"])
    groups = {
        "rain": rain,
        "temperature": temp,
        "holiday": frame["is_holiday"].map({0: "workday", 1: "holiday"}),
        "weekend": frame["weekday"].ge(5).map({False: "mon-fri", True: "sat-sun"}),
    }

    rows = []
    for dimension, key in groups.items():
        grouped = frame.groupby(key, observed=True)
        for level, part in grouped:
            rows.append({
                "dimension": dimension,
                "level": str(level),
                "days": len(part),
                "mae": round(float(part["abs_error"].mean()), 1),
                "bias": round(float(part["error"].mean()), 1),
                "mean_rentals": round(float(part["rentals"].mean()), 1),
            })
    return pd.DataFrame(rows)


def worst_days(test: pd.DataFrame, y_pred, n: int = 10) -> pd.DataFrame:
    """B10: the n days the model got most wrong, with the weather that day.

    Role A's A9 flagged 2022-08-09 (the record flood, 482 rentals, service
    suspended) and six other sub-10k rain days. This is where we find out
    whether the model sees days like that coming.
    """
    frame = test.copy()
    frame["pred"] = np.round(np.asarray(y_pred, dtype=float)).astype(int)
    frame["error"] = frame["rentals"] - frame["pred"]
    frame["abs_error"] = frame["error"].abs()
    columns = ["date", "rentals", "pred", "error", "precip_mm", "temp_mean",
               "is_holiday", "weekday"]
    return (frame.nlargest(n, "abs_error")[columns]
            .sort_values("date")
            .reset_index(drop=True))


def bias_decomposition(daily: pd.DataFrame) -> pd.DataFrame:
    """B10: how much of the error is a level offset rather than wrong shape.

    Ridership peaked in 2023 and has fallen since, so a model trained on
    2022-2025 predicts the test year about 14k rentals a day too high. That is
    a structural break, not a weather mistake: the model ranks days correctly
    and sits too high while doing it. Reported because it is the largest single
    component of the error and the cheapest to remove.
    """
    from src import model

    train, test = time_split(daily)
    y_true = test["rentals"].to_numpy(dtype=float)
    predicted = model.predict(model.fit_boosting(train), test)

    full = mae(y_true, predicted)
    offset = float((predicted - y_true).mean())
    debiased = mae(y_true, predicted - offset)

    rows = [
        {"hypothesis": "H1", "model": "boosting", "metric": "mean_bias",
         "value": round(offset, 1)},
        {"hypothesis": "H1", "model": "boosting", "metric": "mae_after_debias",
         "value": round(debiased, 1)},
        {"hypothesis": "H1", "model": "boosting", "metric": "share_of_mae_from_level_pct",
         "value": round(100 * (full - debiased) / full, 1)},
    ]
    for months in (12, 24):
        recent = train[train["date"] >= train["date"].max() - pd.DateOffset(months=months)]
        score = mae(y_true, model.predict(model.fit_boosting(recent), test))
        rows.append({"hypothesis": "H1", "model": f"boosting_last{months}m",
                     "metric": "mae", "value": round(score, 1)})
    return pd.DataFrame(rows)


def ablation(daily: pd.DataFrame) -> pd.DataFrame:
    """B8 / H2: which feature block carries the gain.

    Refits the same model with features removed, on the same split. The
    calendar-only row is the sanity check: it should land near baseline B1,
    because that is essentially what B1 computes.
    """
    from sklearn.inspection import permutation_importance

    from src import model

    train, test = time_split(daily)
    y_true = test["rentals"].to_numpy(dtype=float)
    temperature = ["temp_mean", "temp_max", "temp_min"]

    variants = {
        "full": model.FEATURES,
        "no_temperature": [f for f in model.FEATURES if f not in temperature],
        "no_rain": [f for f in model.FEATURES if f != "precip_mm"],
        "no_temp_no_rain": [f for f in model.FEATURES
                            if f not in temperature + ["precip_mm"]],
        "calendar_only": model.CALENDAR + ["is_holiday"],
    }

    rows = []
    full_mae = None
    for name, features in variants.items():
        fitted = model.fit_boosting(train, features=features)
        predicted = np.asarray(fitted.predict(test[features]), dtype=float)
        score = mae(y_true, predicted)
        if name == "full":
            full_mae = score
        rows.append({"hypothesis": "H2", "model": f"boosting_{name}",
                     "metric": "mae", "value": round(score, 1)})
        rows.append({"hypothesis": "H2", "model": f"boosting_{name}",
                     "metric": "mae_vs_full_pct",
                     "value": round(100 * (score - full_mae) / full_mae, 1)})

    fitted = model.fit_boosting(train)
    importance = permutation_importance(
        fitted, test[model.FEATURES], y_true,
        n_repeats=10, random_state=0, scoring="neg_mean_absolute_error")
    for feature, mean in zip(model.FEATURES, importance.importances_mean):
        rows.append({"hypothesis": "H2", "model": "boosting",
                     "metric": f"permutation_importance_{feature}",
                     "value": round(float(mean), 1)})
    return pd.DataFrame(rows)


def h1_table(daily: pd.DataFrame) -> pd.DataFrame:
    """MAE of both baselines and both weather models on the held-out last year.

    Returns the long format role C puts in the report:
    hypothesis, model, metric, value.
    """
    from src import baselines, model

    train, test = time_split(daily)
    test_dates = pd.DatetimeIndex(test["date"])
    y_true = test["rentals"].to_numpy(dtype=float)

    predictions = {
        "b1_same_weekday_month": baselines.b1_same_weekday_month(train, test_dates),
        "b2_same_day_last_week": baselines.b2_same_day_last_week(train, test_dates),
        "ridge": model.predict(model.fit_ridge(train), test),
        "boosting": model.predict(model.fit_boosting(train), test),
    }

    rows = [{"hypothesis": "H1", "model": name, "metric": "mae",
             "value": round(mae(y_true, pred), 1)}
            for name, pred in predictions.items()]
    rows += [
        {"hypothesis": "H1", "model": "-", "metric": "n_train_days", "value": len(train)},
        {"hypothesis": "H1", "model": "-", "metric": "n_test_days", "value": len(test)},
        {"hypothesis": "H1", "model": "-", "metric": "test_starts",
         "value": str(test["date"].min().date())},
    ]
    return pd.DataFrame(rows)


def decision_table(daily: pd.DataFrame) -> pd.DataFrame:
    """B9: the metrics that match the planner's decision, on the held-out year.

    Reports the hit rate two ways. The 14-day one is the headline: it asks
    whether the forecast ranks the days of one fortnight correctly, which is
    the decision. The whole-year one is reported next to it because it looks
    flattering for the wrong reason - over a year the quiet days are simply
    winter.
    """
    from src import baselines, model

    train, test = time_split(daily)
    test_dates = pd.DatetimeIndex(test["date"])
    y_true = test["rentals"].to_numpy(dtype=float)

    predictions = {
        "b1_same_weekday_month": baselines.b1_same_weekday_month(train, test_dates),
        "b2_same_day_last_week": baselines.b2_same_day_last_week(train, test_dates),
        "ridge": model.predict(model.fit_ridge(train), test),
        "boosting": model.predict(model.fit_boosting(train), test),
    }

    rows = []
    for name, pred in predictions.items():
        windowed = windowed_hit_rate(y_true, pred)
        yearly = extreme_day_hit_rate(y_true, pred)
        rank = windowed_rank_correlation(y_true, pred)
        for metric, value in [
            ("hit_rate_quiet_14d", windowed["quiet"]),
            ("hit_rate_busy_14d", windowed["busy"]),
            ("hit_rate_quiet_year", yearly["quiet"]),
            ("hit_rate_busy_year", yearly["busy"]),
            ("rank_corr_median_14d", rank["median"]),
            ("rank_corr_share_above_0.5", rank["share_above_0.5"]),
        ]:
            rows.append({"hypothesis": "H1", "model": name,
                         "metric": metric, "value": round(float(value), 3)})
    return pd.DataFrame(rows)


def interval_calibration(daily: pd.DataFrame) -> pd.DataFrame:
    """B9: does the 80% band really cover 80%?

    The ratios that set the band have to come from data the model did not
    train on AND that is not the test year, or the coverage number is
    circular. So train is split again: an inner training set and a validation
    year that calibrates the band, then coverage is measured on the real test
    year with a model refitted on all of train.
    """
    from src import model

    train, test = time_split(daily)
    inner_train, validation = time_split(train)

    inner = model.fit_boosting(inner_train)
    held_out = np.clip(model.predict(inner, validation), 1.0, None)
    ratios = validation["rentals"].to_numpy(dtype=float) / held_out

    fitted = model.fit_boosting(train)
    yhat = model.predict(fitted, test)
    low, high = model.interval(ratios, yhat)
    y_true = test["rentals"].to_numpy(dtype=float)

    coverage = interval_coverage(y_true, low, high)
    width = float(np.mean((high - low) / np.clip(yhat, 1.0, None)))
    below = float(np.mean(y_true < low))
    above = float(np.mean(y_true > high))

    return pd.DataFrame([
        {"hypothesis": "H1", "model": "boosting", "metric": "interval_coverage_80",
         "value": round(coverage, 3)},
        {"hypothesis": "H1", "model": "boosting", "metric": "interval_mean_width_pct",
         "value": round(100 * width, 1)},
        {"hypothesis": "H1", "model": "boosting", "metric": "interval_misses_below",
         "value": round(below, 3)},
        {"hypothesis": "H1", "model": "boosting", "metric": "interval_misses_above",
         "value": round(above, 3)},
        {"hypothesis": "H1", "model": "-", "metric": "interval_calibrated_on",
         "value": f"{validation['date'].min().date()}..{validation['date'].max().date()}"},
    ])


def main() -> None:
    from src import model

    daily = model.load_daily()
    if config.daily_path().parent == config.MOCK:
        print("WARNING: reading SYNTHETIC data - these numbers are not results.")

    table = pd.concat([h1_table(daily), decision_table(daily),
                       interval_calibration(daily), ablation(daily),
                       bias_decomposition(daily)], ignore_index=True)
    config.REPORTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(config.REPORTS / "metrics.csv", index=False)

    # B10: the error analysis goes to its own files, it is not one number.
    train, test = time_split(daily)
    from src import model as _model
    predicted = _model.predict(_model.fit_boosting(train), test)
    errors_by_condition(test, predicted).to_csv(
        config.REPORTS / "errors_by_condition.csv", index=False)
    worst_days(test, predicted).to_csv(
        config.REPORTS / "worst_days.csv", index=False)

    # "value" is object dtype because the table also carries a date string.
    scores = table[table["metric"] == "mae"].set_index("model")["value"].astype(float)
    print(scores.to_string())

    print("\n14-day hit rate (the decision) vs whole-year (seasonality):")
    pivot = (table[table["metric"].str.startswith("hit_rate")]
             .pivot(index="model", columns="metric", values="value"))
    print(pivot.to_string())

    cov = table[table["metric"] == "interval_coverage_80"]["value"].iloc[0]
    print(f"\n80% interval actually covers {100 * float(cov):.0f}% of the test year")

    print("\nH2 ablation (MAE change when a feature block is removed):")
    print(table[table["metric"] == "mae_vs_full_pct"]
          .set_index("model")["value"].to_string())

    best_baseline = min(scores["b1_same_weekday_month"], scores["b2_same_day_last_week"])
    best_model = min(scores["ridge"], scores["boosting"])
    verdict = ("weather BEATS both baselines" if best_model < best_baseline
               else "weather does NOT beat the baselines")
    print(f"\nH1: {verdict} "
          f"(best weather MAE {best_model:.1f} vs best baseline {best_baseline:.1f}, "
          f"{100 * (best_baseline - best_model) / best_baseline:+.1f}%)")
    print(f"-> {config.REPORTS / 'metrics.csv'}")


if __name__ == "__main__":
    main()
