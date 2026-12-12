# Step 8: weather ablation. Which weather column gives model B its gain?
# Same setup and settings as step 6, with one weather column at a time added to model A.
# The Baseline, A and B rows are checked against results/test_results.csv
import importlib
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from baseline import fit_baseline, predict_baseline
from metrics import mae, mae_rain_dry, rmse
from model_prep import FEATURES_A, LAGS, add_lag_features, add_station_features, load_table, split

# Reuse the helpers and settings from step 6
_final = importlib.import_module("06_models_final")
RESULTS_DIR, RF_BASE, fit_predict = _final.RESULTS_DIR, _final.RF_BASE, _final.fit_predict
daily_total_mae, daily_bias, rain_days = _final.daily_total_mae, _final.daily_bias, _final.rain_days

FEATURES_A_LAG = FEATURES_A + LAGS
# Same column order as in step 6
VARIANTS = {
    "A": FEATURES_A_LAG,
    "A + temperature": FEATURES_A + ["temperature_c"] + LAGS,
    "A + precipitation": FEATURES_A + ["precipitation_mm"] + LAGS,
    "A + wind": FEATURES_A + ["wind_speed_ms"] + LAGS,
    "B": _final.FEATURES_B_LAG,
}
# These rows must match test_results.csv exactly
CHECK = {"Baseline": "Baseline", "A": "RF A", "B": "RF B"}


def measures(df, col):
    mae_rain, mae_dry = mae_rain_dry(df, col)
    d_all, d_rain, d_dry = daily_total_mae(df, col)
    b_all, b_rain, b_dry = daily_bias(df, col)
    return {
        "MAE": mae(df["departures"], df[col]), "RMSE": rmse(df["departures"], df[col]),
        "MAE_rain": mae_rain, "MAE_dry": mae_dry,
        "daily_MAE_all": d_all, "daily_MAE_rain_days": d_rain, "daily_MAE_dry_days": d_dry,
        "bias_per_day_all": b_all, "bias_per_day_rain_days": b_rain, "bias_per_day_dry_days": b_dry,
    }


def main():
    with open(RESULTS_DIR / "lag_chosen_settings.json") as f:
        rf_settings = {**RF_BASE, **json.load(f)["random_forest"]}
    print(f"RF settings: {rf_settings}")

    df = add_lag_features(load_table())
    train, test = split(df)
    print(f"Train (Apr–Aug): {len(train):,} rows  |  Test (Sep–Oct): {len(test):,} rows")
    train, test = add_station_features(train, test)

    test["pred_baseline"] = predict_baseline(fit_baseline(train), test)
    rows = [{"method": "Baseline", **measures(test, "pred_baseline")}]
    for name, features in VARIANTS.items():
        col = "pred_" + name
        _, test[col] = fit_predict(RandomForestRegressor(**rf_settings), train, test, features, name)
        rows.append({"method": name, **measures(test, col)})

    table = pd.DataFrame(rows).set_index("method").round(4)
    table.to_csv(RESULTS_DIR / "ablation_results.csv")

    rain = rain_days(test)
    print(f"\nTest: {len(rain)} days, {int(rain.sum())} rainy (≥ 1 mm), {int((~rain).sum())} dry")
    print("\nWeather ablation, Sep–Oct (lower is better; bias = predicted − actual per day):")
    print(table.to_string())

    # Baseline, A and B should give exactly the same numbers as step 6
    final = pd.read_csv(RESULTS_DIR / "test_results.csv", index_col="method")
    ok = True
    for ours, theirs in CHECK.items():
        a, b = table.loc[ours], final.loc[theirs, table.columns]
        same = np.allclose(a.to_numpy(float), b.to_numpy(float), rtol=0, atol=1e-9)
        ok &= same
        print(f"  {ours:<9} vs test_results '{theirs}': {'same' if same else 'DIFFERENT'}")
        if not same:
            print(pd.DataFrame({"ablation": a, "test_results": b})[a != b].to_string())
    print("Check passed." if ok else "Check FAILED: rows differ from test_results.csv.")


if __name__ == "__main__":
    main()
