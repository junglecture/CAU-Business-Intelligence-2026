# Step 6: the final run. Train on Apr-Aug and predict Sep-Oct once, with the settings from 05c.
# Model A and B are the same Random Forest, B also gets the weather. HGB (poisson) is the robustness check.
# Saves results/predictions_test.csv, results/test_results.csv and results/feature_importance_B.csv
import importlib
import json
import time
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor

from baseline import fit_baseline, predict_baseline
from metrics import busiest_stations, evaluate
from model_prep import (FEATURES_A, FEATURES_B, LAGS, add_lag_features,
                        add_station_features, load_table, split)

# Helpers from 05b and 05c (the file names start with a digit, so we need importlib)
top20_hits = importlib.import_module("05b_compare_models").top20_hits
_lag_script = importlib.import_module("05c_lag_features")
daily_total_mae, rain_days = _lag_script.daily_total_mae, _lag_script.rain_days

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"
FEATURES_A_LAG = FEATURES_A + LAGS
FEATURES_B_LAG = FEATURES_B + LAGS
RF_BASE = {"n_estimators": 100, "max_samples": 0.3, "n_jobs": -1, "random_state": 42}
HGB_BASE = {"loss": "poisson", "max_iter": 300, "random_state": 42, "early_stopping": False}

METHODS = {
    "Baseline": "pred_baseline",
    "RF A": "pred_A", "RF B": "pred_B",
    "HGB-poisson A": "pred_hgb_A", "HGB-poisson B": "pred_hgb_B",
}


# Mean of predicted minus real city total per day, for all, rainy and dry days
def daily_bias(df, pred_col):
    daily = df.groupby("date")[["departures", pred_col]].sum()
    err = daily[pred_col] - daily["departures"]
    rain = rain_days(df).reindex(daily.index)
    return err.mean(), err[rain].mean(), err[~rain].mean()


def fit_predict(model, train, test, features, label):
    start = time.time()
    model.fit(train[features], train["departures"])
    print(f"  {label} fitted ({time.time() - start:.0f} s)")
    return model, model.predict(test[features])


def main():
    with open(RESULTS_DIR / "lag_chosen_settings.json") as f:
        chosen = json.load(f)
    rf_settings = {**RF_BASE, **chosen["random_forest"]}
    hgb_settings = {**HGB_BASE, **chosen["hgb_poisson"]}
    print(f"RF settings:  {rf_settings}\nHGB settings: {hgb_settings}")

    df = add_lag_features(load_table())
    train, test = split(df)
    print(f"Train (Apr–Aug): {len(train):,} rows  |  Test (Sep–Oct): {len(test):,} rows")
    train, test = add_station_features(train, test)
    busy_ids = busiest_stations(train)

    test["pred_baseline"] = predict_baseline(fit_baseline(train), test)
    _, test["pred_A"] = fit_predict(RandomForestRegressor(**rf_settings), train, test, FEATURES_A_LAG, "RF A")
    rf_b, test["pred_B"] = fit_predict(RandomForestRegressor(**rf_settings), train, test, FEATURES_B_LAG, "RF B")
    _, test["pred_hgb_A"] = fit_predict(
        HistGradientBoostingRegressor(**hgb_settings), train, test, FEATURES_A_LAG, "HGB A")
    _, test["pred_hgb_B"] = fit_predict(
        HistGradientBoostingRegressor(**hgb_settings), train, test, FEATURES_B_LAG, "HGB B")

    # All the measures in one table
    table = evaluate(test, METHODS, busy_ids)
    extra = []
    for name, col in METHODS.items():
        t_all, t_rain, t_dry = top20_hits(test, col)
        d_all, d_rain, d_dry = daily_total_mae(test, col)
        b_all, b_rain, b_dry = daily_bias(test, col)
        extra.append({
            "method": name,
            "top20_all": t_all, "top20_rain_days": t_rain, "top20_dry_days": t_dry,
            "daily_MAE_all": d_all, "daily_MAE_rain_days": d_rain, "daily_MAE_dry_days": d_dry,
            "bias_per_day_all": b_all, "bias_per_day_rain_days": b_rain, "bias_per_day_dry_days": b_dry,
        })
    table = table.join(pd.DataFrame(extra).set_index("method")).round(4)
    table.to_csv(RESULTS_DIR / "test_results.csv")

    rain = rain_days(test)
    daily_actual = test.groupby("date")["departures"].sum()
    print(f"\nTest: {len(rain)} days, {int(rain.sum())} rainy (≥ 1 mm), {int((~rain).sum())} dry  |  "
          f"mean trips per day: {daily_actual.mean():,.0f}")
    print("\nTest results, Sep–Oct (MAE lower is better, top 20 hits higher is better):")
    print(table.to_string())

    # Predictions file for the business numbers and the dashboard
    preds = pd.DataFrame({
        "station_id": test["station_id"],
        "station_name": test["station_name"],
        "datetime": test["hour_local"].dt.strftime("%Y-%m-%d %H:%M%z"),  # local time with offset
        "date": test["date"],
        "actual": test["departures"],
        **{col: test[col].round(4) for col in METHODS.values()},
    })
    path = RESULTS_DIR / "predictions_test.csv"
    preds.to_csv(path, index=False)
    print(f"\nSaved {path.name}: {len(preds):,} rows, {path.stat().st_size / 1e6:.1f} MB")

    importance = (pd.Series(rf_b.feature_importances_, index=FEATURES_B_LAG, name="importance")
                  .sort_values(ascending=False).round(4))
    importance.to_csv(RESULTS_DIR / "feature_importance_B.csv", index_label="feature")
    print("\nFeature importance, RF model B:")
    print(importance.to_string())


if __name__ == "__main__":
    main()
