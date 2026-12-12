# Step 5c: do the two lag features help? Compared on August only, the test months are not used.
# Runs RF and HGB-poisson without lags (saved settings) and with lags (tuned again on model A).
# Also saves the chosen settings in results/lag_chosen_settings.json, which step 6 uses
import importlib
import json
import time
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor

from baseline import fit_baseline, predict_baseline
from config import PROCESSED_DIR
from metrics import mae, mae_rain_dry
from model_prep import (FEATURES_A, FEATURES_B, LAGS, add_lag_features,
                        add_station_features, load_table, split_tune)

# The file name starts with a digit, so it has to be imported like this
top20_hits = importlib.import_module("05b_compare_models").top20_hits

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
FEATURES_A_LAG = FEATURES_A + LAGS
FEATURES_B_LAG = FEATURES_B + LAGS

RF_BASE = {"n_estimators": 100, "max_samples": 0.3, "n_jobs": -1, "random_state": 42}
RF_GRID = {"max_depth": [12, 20, None], "min_samples_leaf": [1, 5, 20]}
HGB_BASE = {"loss": "poisson", "max_iter": 300, "random_state": 42, "early_stopping": False}
HGB_GRID = {"max_depth": [6, 10, None], "learning_rate": [0.05, 0.1]}


def rain_days(df, rain_mm=1.0):
    per_day = df.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
    return per_day >= rain_mm


# Temporary: MAE of the city's total departures per day, for all, rainy and dry days
def daily_total_mae(df, pred_col):
    daily = df.groupby("date")[["departures", pred_col]].sum()
    err = (daily["departures"] - daily[pred_col]).abs()
    rain = rain_days(df).reindex(daily.index)
    return err.mean(), err[rain].mean(), err[~rain].mean()


def fit_predict(model, train, val, features):
    start = time.time()
    model.fit(train[features], train["departures"])
    return model.predict(val[features]), time.time() - start


# Grid on model A with the lag features, then B with the same settings
def tune(make_model, grid, train, val, label):
    print(f"\n{label} with lag features – grid search (model A):")
    results = []
    for values in product(*grid.values()):
        settings = dict(zip(grid.keys(), values))
        pred, secs = fit_predict(make_model(settings), train, val, FEATURES_A_LAG)
        score = mae(val["departures"], pred)
        results.append((score, settings, pred))
        print(f"  {settings}  MAE={score:.4f}  ({secs:.0f} s)")
    best_score, best, pred_a = min(results, key=lambda r: r[0])
    print(f"  Chosen: {best}  (model A MAE {best_score:.4f})")
    pred_b, _ = fit_predict(make_model(best), train, val, FEATURES_B_LAG)
    return best, pred_a, pred_b


def main():
    df = add_lag_features(load_table())
    train, val = split_tune(df)
    print(f"Train (Apr–Jul): {len(train):,} rows  |  Validation (Aug): {len(val):,} rows")
    missing = train[LAGS].isna().sum().to_dict()
    train, val = add_station_features(train, val)
    print(f"  Lag values filled with station_hour_mean (train): {missing}")

    val["pred_baseline"] = predict_baseline(fit_baseline(train), val)

    # Old version without the lags, with the saved settings
    with open(RESULTS_DIR / "chosen_settings.json") as f:
        rf_old = json.load(f)
    with open(RESULTS_DIR / "hgb_chosen_settings.json") as f:
        hgb_old = {"loss": "poisson", **json.load(f)["poisson"]}
    for name, feats in [("A", FEATURES_A), ("B", FEATURES_B)]:
        val[f"pred_RF_{name}"], _ = fit_predict(RandomForestRegressor(**rf_old), train, val, feats)
        val[f"pred_HGB_{name}"], _ = fit_predict(HistGradientBoostingRegressor(**hgb_old), train, val, feats)
    print("Previous version refitted.")

    # New version with the lags, tuned again
    chosen = {}
    chosen["random_forest"], val["pred_RF_A_lag"], val["pred_RF_B_lag"] = tune(
        lambda s: RandomForestRegressor(**RF_BASE, **s), RF_GRID, train, val, "Random Forest")
    chosen["hgb_poisson"], val["pred_HGB_A_lag"], val["pred_HGB_B_lag"] = tune(
        lambda s: HistGradientBoostingRegressor(**HGB_BASE, **s), HGB_GRID, train, val, "HGB-poisson")

    methods = {
        "Baseline": "pred_baseline",
        "RF A": "pred_RF_A", "RF B": "pred_RF_B",
        "RF A + lag": "pred_RF_A_lag", "RF B + lag": "pred_RF_B_lag",
        "HGB-poisson A": "pred_HGB_A", "HGB-poisson B": "pred_HGB_B",
        "HGB-poisson A + lag": "pred_HGB_A_lag", "HGB-poisson B + lag": "pred_HGB_B_lag",
    }
    rows, daily_rows = [], []
    for name, col in methods.items():
        m_rain, m_dry = mae_rain_dry(val, col)
        t_all, t_rain, t_dry = top20_hits(val, col)
        rows.append({
            "method": name, "MAE": mae(val["departures"], val[col]),
            "MAE_rain": m_rain, "MAE_dry": m_dry,
            "top20_all": t_all, "top20_rain_days": t_rain, "top20_dry_days": t_dry,
        })
        d_all, d_rain, d_dry = daily_total_mae(val, col)
        daily_rows.append({"method": name, "daily_MAE_all": d_all,
                           "daily_MAE_rain_days": d_rain, "daily_MAE_dry_days": d_dry})
    table = pd.DataFrame(rows).set_index("method").round(4)
    daily = pd.DataFrame(daily_rows).set_index("method").round(1)

    rain = rain_days(val)
    mean_trips = val.groupby("date")["departures"].sum()
    print(f"\nAugust: {len(rain)} days, {int(rain.sum())} rainy (≥ 1 mm), "
          f"{int((~rain).sum())} dry  |  mean trips per day: {mean_trips.mean():,.0f}")

    # The August predictions for 05d. Saved in data/, so they are not on GitHub
    keep = ["station_id", "hour_utc", "date", "hour", "month", "is_holiday",
            "departures", "precipitation_mm"] + list(methods.values())
    val[keep].to_parquet(PROCESSED_DIR / "august_predictions_lag.parquet", index=False)

    table.to_csv(RESULTS_DIR / "august_lag_comparison.csv")
    daily.to_csv(RESULTS_DIR / "august_daily_total_mae.csv")
    with open(RESULTS_DIR / "lag_chosen_settings.json", "w") as f:
        json.dump(chosen, f, indent=2, default=str)

    print("\nAugust, per station and hour (MAE lower is better, top 20 hits higher is better):")
    print(table.to_string())
    print("\nAugust, the city's total departures per day (MAE in trips per day):")
    print(daily.to_string())


if __name__ == "__main__":
    main()
