# Step 5b: can another model beat the baseline? Compared on August only (train Apr-Jul).
# Tries HistGradientBoosting with absolute error loss and with poisson loss (made for counts).
# Each is tuned on model A, and B gets the same settings
import json
import time
from itertools import product
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor

from baseline import fit_baseline, predict_baseline
from metrics import mae, mae_rain_dry
from model_prep import FEATURES_A, FEATURES_B, add_station_features, load_table, split_tune

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"

# No early stopping, so it always runs 300 iterations
HGB_BASE = {"max_iter": 300, "random_state": 42, "early_stopping": False}
HGB_GRID = {"max_depth": [6, 10, None], "learning_rate": [0.05, 0.1]}


# Temporary top 20 helper, metrics.py has the final version.
# Average hits per day for all, rainy and dry days (rainy = at least 1 mm over the open hours)
def top20_hits(df, pred_col, rain_mm=1.0):
    daily = df.groupby(["date", "station_id"])[["departures", pred_col]].sum()
    hits = {}
    for day, g in daily.groupby(level="date"):
        top_actual = set(g["departures"].nlargest(20).index.get_level_values("station_id"))
        top_pred = set(g[pred_col].nlargest(20).index.get_level_values("station_id"))
        hits[day] = len(top_actual & top_pred)
    hits = pd.Series(hits)

    rain_per_day = df.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
    is_rain_day = rain_per_day.reindex(hits.index) >= rain_mm
    return hits.mean(), hits[is_rain_day].mean(), hits[~is_rain_day].mean()


def fit_predict(model, train, val, features):
    start = time.time()
    model.fit(train[features], train["departures"])
    return model.predict(val[features]), time.time() - start


# Small grid on model A, then B with the same settings
def tune_hgb(loss, train, val):
    print(f"\nHGB loss={loss} – grid search (model A):")
    results = []
    for depth, lr in product(HGB_GRID["max_depth"], HGB_GRID["learning_rate"]):
        settings = {"max_depth": depth, "learning_rate": lr}
        model = HistGradientBoostingRegressor(loss=loss, **HGB_BASE, **settings)
        pred, secs = fit_predict(model, train, val, FEATURES_A)
        score = mae(val["departures"], pred)
        results.append((score, settings, pred))
        print(f"  max_depth={str(depth):>4}  learning_rate={lr:<4}  MAE={score:.4f}  ({secs:.0f} s)")
    best_score, best, pred_a = min(results, key=lambda r: r[0])
    print(f"  Chosen: {best}  (model A MAE {best_score:.4f})")
    model = HistGradientBoostingRegressor(loss=loss, **HGB_BASE, **best)
    pred_b, secs = fit_predict(model, train, val, FEATURES_B)
    print(f"  Model B fitted ({secs:.0f} s)")
    return best, pred_a, pred_b


def main():
    df = load_table()
    train, val = split_tune(df)
    print(f"Train (Apr–Jul): {len(train):,} rows  |  Validation (Aug): {len(val):,} rows")
    train, val = add_station_features(train, val)

    val["pred_baseline"] = predict_baseline(fit_baseline(train), val)

    # Same Random Forest settings as in step 5
    with open(RESULTS_DIR / "chosen_settings.json") as f:
        rf_settings = json.load(f)
    for name, features in [("A", FEATURES_A), ("B", FEATURES_B)]:
        val[f"pred_RF_{name}"], secs = fit_predict(RandomForestRegressor(**rf_settings), train, val, features)
        print(f"RF {name} fitted ({secs:.0f} s)")

    chosen = {}
    for loss, short in [("absolute_error", "HGB_abs"), ("poisson", "HGB_poisson")]:
        chosen[loss], val[f"pred_{short}_A"], val[f"pred_{short}_B"] = tune_hgb(loss, train, val)

    methods = {
        "Baseline": "pred_baseline",
        "RF A": "pred_RF_A", "RF B": "pred_RF_B",
        "HGB-absolute A": "pred_HGB_abs_A", "HGB-absolute B": "pred_HGB_abs_B",
        "HGB-poisson A": "pred_HGB_poisson_A", "HGB-poisson B": "pred_HGB_poisson_B",
    }
    rows = []
    for name, col in methods.items():
        m_rain, m_dry = mae_rain_dry(val, col)
        t_all, t_rain, t_dry = top20_hits(val, col)
        rows.append({
            "method": name, "MAE": mae(val["departures"], val[col]),
            "MAE_rain": m_rain, "MAE_dry": m_dry,
            "top20_all": t_all, "top20_rain_days": t_rain, "top20_dry_days": t_dry,
        })
    table = pd.DataFrame(rows).set_index("method").round(4)

    rain_per_day = val.groupby(["date", "hour_utc"])["precipitation_mm"].first().groupby("date").sum()
    n_rain = int((rain_per_day >= 1.0).sum())
    print(f"\nAugust days: {len(rain_per_day)}  |  rainy days (≥ 1 mm): {n_rain}  |  "
          f"dry days: {len(rain_per_day) - n_rain}")

    table.to_csv(RESULTS_DIR / "august_model_comparison.csv")
    with open(RESULTS_DIR / "hgb_chosen_settings.json", "w") as f:
        json.dump({loss: {**HGB_BASE, **s} for loss, s in chosen.items()}, f, indent=2)

    print("\nAugust comparison (MAE: lower is better, top 20 hits out of 20: higher is better):")
    print(table.to_string())


if __name__ == "__main__":
    main()
