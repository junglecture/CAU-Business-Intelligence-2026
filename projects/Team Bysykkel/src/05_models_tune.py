# Step 5: first tuning of the Random Forest on August (train Apr-Jul, validate Aug).
# The settings are chosen on model A, and B uses the same. The test months are not used.
import json
import time
from itertools import product
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor

from baseline import fit_baseline, predict_baseline
from metrics import busiest_stations, evaluate, mae
from model_prep import FEATURES_A, FEATURES_B, add_station_features, load_table, split_tune

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"

# Same fixed settings for A and B
BASE_SETTINGS = {"n_estimators": 100, "max_samples": 0.3, "n_jobs": -1, "random_state": 42}
GRID = {"max_depth": [12, 20, None], "min_samples_leaf": [1, 5, 20]}


def fit_predict(train, val, features, settings):
    model = RandomForestRegressor(**BASE_SETTINGS, **settings)
    start = time.time()
    model.fit(train[features], train["departures"])
    pred = model.predict(val[features])
    return pred, time.time() - start


def main():
    df = load_table()
    train, val = split_tune(df)
    print(f"Train (Apr–Jul): {len(train):,} rows  |  Validation (Aug): {len(val):,} rows")
    train, val = add_station_features(train, val)
    busy_ids = busiest_stations(train)

    val["pred_baseline"] = predict_baseline(fit_baseline(train), val)
    print(f"Baseline August MAE: {mae(val['departures'], val['pred_baseline']):.4f}\n")

    # Grid search on model A only
    print("Grid search (model A):")
    results = []
    for depth, leaf in product(GRID["max_depth"], GRID["min_samples_leaf"]):
        settings = {"max_depth": depth, "min_samples_leaf": leaf}
        pred, secs = fit_predict(train, val, FEATURES_A, settings)
        score = mae(val["departures"], pred)
        results.append((score, settings, pred))
        print(f"  max_depth={str(depth):>4}  min_samples_leaf={leaf:>2}  "
              f"MAE={score:.4f}  ({secs:.0f} s)")

    best_score, best, val["pred_A"] = min(results, key=lambda r: r[0])
    print(f"\nChosen settings: {best}  (model A MAE {best_score:.4f})")

    # Model B with the same settings
    val["pred_B"], secs = fit_predict(train, val, FEATURES_B, best)
    print(f"Model B fitted ({secs:.0f} s)\n")

    table = evaluate(val, {"Baseline": "pred_baseline", "Model A": "pred_A", "Model B": "pred_B"}, busy_ids)
    RESULTS_DIR.mkdir(exist_ok=True)
    table.to_csv(RESULTS_DIR / "august_validation.csv")
    with open(RESULTS_DIR / "chosen_settings.json", "w") as f:
        json.dump({**BASE_SETTINGS, **best}, f, indent=2)

    print("August validation (lower is better):")
    print(table.to_string())


if __name__ == "__main__":
    main()
