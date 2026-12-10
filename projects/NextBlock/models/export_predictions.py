"""Reproducible expanding-window café district risk ranks from v1.1."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

PREDICTION_FIELDS = ["population", "area", "prediction_quarter",
                     "target_quarter", "model_name", "risk_score",
                     "risk_rank", "candidate_count"]
EVALUATION_FIELDS = ["population", "prediction_quarter", "target_quarter",
                     "model_name", "k", "eligible_areas", "actual_down",
                     "hits", "precision_at_k", "recall_at_k", "lift_at_k"]
METHODS = ["sales_growth_only", "per_store_yoy_trend", "LogisticRegression",
           "HistGradientBoosting"]
FEATURES = ["sales_yoy", "per_store_yoy", "stores_yoy", "log_sales",
            "log_per_store", "log_stores", "sales_qoq", "stores_qoq",
            "per_store_qoq", "q1", "q2", "q3", "q4"]


def feature_table(history: pd.DataFrame) -> pd.DataFrame:
    """Construct features as of t and keep retrospective labels separate."""
    h = history.loc[history["industry"].eq("CS100010"),
                    ["area", "quarter", "sales", "stores"]].copy()
    h["quarter"] = pd.PeriodIndex(h["quarter"], freq="Q")
    if h.empty or h.duplicated(["area", "quarter"]).any() or h["area"].isna().any():
        raise ValueError("Expected unique and non-empty café area-quarter keys")
    sales = pd.to_numeric(h["sales"], errors="raise")
    stores = pd.to_numeric(h["stores"], errors="raise")
    if not (np.isfinite(sales).all() and np.isfinite(stores).all()
            and (sales >= 0).all() and (stores > 0).all()
            and (sales % 1 == 0).all() and (stores % 1 == 0).all()):
        raise ValueError("Expected nonnegative whole-won sales and positive integer store counts")
    for col, values in (("sales", sales), ("stores", stores)):
        h[col] = values.astype("Int64")
    h = h.rename(columns={"quarter": "prediction_quarter"})
    x = h.copy()
    for offset, suffix in ((4, "m4"), (1, "m1"), (3, "m3"), (-1, "p1")):
        lag = h.rename(columns={"sales": f"sales_{suffix}", "stores": f"stores_{suffix}"})
        lag["prediction_quarter"] = lag["prediction_quarter"] + offset
        x = x.merge(lag, on=["area", "prediction_quarter"], how="left", validate="1:1")
    x["target_quarter"] = x["prediction_quarter"] + 1
    eligible = ((x["stores"] >= 5) & (x["stores_m4"] >= 5)
                & (x["sales"] > 0) & (x["sales_m4"] > 0)).fillna(False)
    x = x.loc[eligible].copy()
    x["growing"] = x["sales"] > x["sales_m4"]
    # Cross-products avoid divisions in the label and exact ties at zero growth.
    labelable = x["sales_m3"].notna() & x["sales_p1"].notna()
    x["actual_down"] = pd.Series(pd.NA, index=x.index, dtype="Int64")
    actual = x.loc[labelable]
    # Python integers preserve exact comparison even for large sales × stores.
    x.loc[labelable, "actual_down"] = [int(int(s1)*int(n0) < int(s0)*int(n1))
                                       for s1, n0, s0, n1 in zip(actual["sales_p1"],
                                       actual["stores_m3"], actual["sales_m3"], actual["stores_p1"])]
    for suf, name in (("m4", "yoy"), ("m1", "qoq")):
        current_sales, current_stores = x["sales"].astype(float), x["stores"].astype(float)
        earlier_sales, earlier_stores = x[f"sales_{suf}"].astype(float), x[f"stores_{suf}"].astype(float)
        earlier_sales = earlier_sales.where(earlier_sales > 0)
        x[f"sales_{name}"] = current_sales / earlier_sales - 1
        x[f"stores_{name}"] = current_stores / earlier_stores - 1
        x[f"per_store_{name}"] = (current_sales / current_stores) / (earlier_sales / earlier_stores) - 1
    x["log_sales"] = np.log1p(x["sales"].astype(float))
    x["log_stores"] = np.log1p(x["stores"].astype(float))
    x["log_per_store"] = np.log1p(x["sales"].astype(float) / x["stores"].astype(float))
    for q in range(1, 5):
        x[f"q{q}"] = (x["prediction_quarter"].dt.quarter == q).astype(int)
    return x


def verify_input_flags(x: pd.DataFrame, flags: pd.DataFrame) -> None:
    if flags.duplicated(["area", "prediction_quarter"]).any():
        raise ValueError("Duplicate area-quarter flag rows")
    expected = flags.loc[pd.to_numeric(flags["eligible_at_prediction_min5"]).eq(1)]
    if not all(str(pd.Period(q, freq="Q") + 1) == t for q,t in zip(
            expected["prediction_quarter"], expected["target_quarter"])):
        raise ValueError("Flag target is not the next quarter")
    seen = set(zip(x["area"], x["prediction_quarter"].astype(str)))
    want = set(zip(expected["area"], expected["prediction_quarter"]))
    if seen != want:
        raise ValueError(f"Candidate mismatch: missing={len(want-seen)}, extra={len(seen-want)}")


def fit_predict(x: pd.DataFrame, reference: pd.Period):
    target = x.loc[x["prediction_quarter"].eq(reference)].copy()
    # Strictly earlier outcome quarters to avoid same-quarter fit ambiguity.
    train = x.loc[x["target_quarter"].lt(reference) & x["actual_down"].notna()].copy()
    if target.empty or train["actual_down"].nunique() != 2:
        raise ValueError(f"{reference}: insufficient prediction/fit data")
    models = {
        "LogisticRegression": make_pipeline(SimpleImputer(strategy="median"),
                                              StandardScaler(),
                                              LogisticRegression(max_iter=2000, random_state=42)),
        "HistGradientBoosting": HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=15,
                                                 min_samples_leaf=40, l2_regularization=1.0,
                                                 early_stopping=False, random_state=42),
    }
    scores = {"sales_growth_only": -target["sales_yoy"].to_numpy(),
              "per_store_yoy_trend": -target["per_store_yoy"].to_numpy()}
    for method, model in models.items():
        with threadpool_limits(limits=1):
            model.fit(train[FEATURES], train["actual_down"].astype(int))
            scores[method] = model.predict_proba(target[FEATURES])[:, 1]
    for method in METHODS:
        target[method] = scores[method]
    return target, int(len(train)), str(train["target_quarter"].max())


def ranks(target: pd.DataFrame) -> pd.DataFrame:
    out = []
    for population, method in product(("all", "currently_growing"), METHODS):
        group = target if population == "all" else target.loc[target["growing"]]
        group = group[["area", "prediction_quarter", "target_quarter", method]].rename(
            columns={method: "risk_score"}).copy()
        # Use the exact same eight-decimal values for sorting and exporting.
        group["risk_score"] = group["risk_score"].round(8) + 0.0
        group = group.sort_values(["risk_score", "area"], ascending=[False, True])
        group["population"], group["model_name"] = population, method
        group["risk_rank"] = np.arange(1, len(group) + 1)
        group["candidate_count"] = len(group)
        out.append(group[PREDICTION_FIELDS])
    return pd.concat(out, ignore_index=True)


def evaluate(ranked: pd.DataFrame, target: pd.DataFrame,
             columns=EVALUATION_FIELDS):
    out, coverage = [], []
    labels = target.set_index("area")["actual_down"]
    for (population, t, t1, method), group in ranked.groupby(
            ["population", "prediction_quarter", "target_quarter", "model_name"], sort=True):
        ordered = group.sort_values("risk_rank")["area"].map(labels)
        known, actual_down = int(ordered.notna().sum()), int(ordered.sum())
        for k in (10, 20, 50):
            if k > len(ordered):
                continue
            top = ordered.iloc[:k]
            missing = int(top.isna().sum())
            coverage.append([population, str(t), str(t1), method, k, len(ordered),
                             known, actual_down, int(top.sum()), missing])
            # Keep frozen full ranking. Omit the metric row for an incompletely observed top K;
            # otherwise denominator of Recall/Lift still references labelable candidates only.
            if not known or missing:
                continue
            hits = int(top.sum())
            precision = hits / k
            out.append([population, t, t1, method, k, known, actual_down, hits,
                        precision, hits/actual_down if actual_down else None,
                        precision/(actual_down/known) if actual_down else None])
    return pd.DataFrame(out, columns=columns), coverage


def validate_predictions(p: pd.DataFrame, features: pd.DataFrame) -> None:
    if list(p.columns) != PREDICTION_FIELDS:
        raise ValueError("Unexpected prediction export fields")
    keys = ["population", "area", "prediction_quarter", "model_name"]
    if p.empty or p.duplicated(keys).any() or not np.isfinite(p["risk_score"]).all():
        raise ValueError("Empty or duplicate prediction data or non-finite scores")
    if not p["target_quarter"].eq(p["prediction_quarter"] + 1).all():
        raise ValueError("Wrong target quarter")
    t_index = features.groupby("prediction_quarter")
    for (cohort, time, method), group in p.groupby(
            ["population", "prediction_quarter", "model_name"], sort=False):
        candidates = t_index.get_group(time)
        if cohort == "currently_growing":
            candidates = candidates.loc[candidates["growing"]]
        if (set(group["area"]) != set(candidates["area"])
                or not group["candidate_count"].eq(len(group)).all()
                or group.sort_values(["risk_score", "area"], ascending=[False, True])
                ["risk_rank"].tolist() != list(range(1, len(group)+1))):
            raise ValueError(f"Candidate/rank mismatch for {cohort}/{time}/{method}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path,
                        default=Path("data/public/historical_cafe_dataset_v1_1.csv"))
    parser.add_argument("--flags", type=Path,
                        default=Path("data/public/prediction_candidate_flags_v1.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument("--first-quarter", default="2025Q1")
    args = parser.parse_args()
    h = pd.read_csv(args.history, dtype={"area": str}, encoding="utf-8-sig")
    flags = pd.read_csv(args.flags, dtype={"area": str}, encoding="utf-8-sig")
    x = feature_table(h)
    verify_input_flags(x, flags)
    coverage_columns = ["population", "prediction_quarter", "target_quarter", "model_name",
                        "k", "candidates", "labelable_candidates", "known_declines",
                        "known_hits_in_top_k", "unlabeled_in_top_k"]
    pred, evaluated, coverage, audit = [], [], [], {}
    for q in pd.period_range(args.first_quarter, x["prediction_quarter"].max(), freq="Q"):
        target, rows, cutoff = fit_predict(x, q)
        ranked = ranks(target)
        metrics, data = evaluate(ranked, target)
        pred.append(ranked)
        if not metrics.empty:
            evaluated.append(metrics)
        coverage.extend(data)
        audit[str(q)] = {"training_rows": rows, "max_training_outcome_quarter": cutoff,
                         "eligible": len(target), "growing": int(target["growing"].sum()),
                         "labelable": int(target["actual_down"].notna().sum())}
    p = pd.concat(pred, ignore_index=True)
    validate_predictions(p, x)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    p.to_csv(args.output_dir / "predictions_v1.csv", index=False, float_format="%.8f")
    # Replace stale preview rows even when the requested quarters have no labels.
    preview = (pd.concat(evaluated, ignore_index=True) if evaluated
               else pd.DataFrame(columns=EVALUATION_FIELDS))
    preview.to_csv(args.output_dir / "model_evaluation_preview_v1.csv",
                   index=False, float_format="%.8f")
    pd.DataFrame(coverage, columns=coverage_columns).to_csv(
        args.output_dir / "label_coverage_v1.csv", index=False)
    metadata = {"history_sha256": hashlib.sha256(args.history.read_bytes()).hexdigest(),
                "flags_sha256": hashlib.sha256(args.flags.read_bytes()).hexdigest(),
                "history_rows": len(h), "predictions": len(p), "features": FEATURES,
                "methods": METHODS, "package_versions": {"pandas": pd.__version__,
                 "scikit-learn": sklearn.__version__, "numpy": np.__version__},
                "quarters": audit}
    (args.output_dir / "prediction_run_v1.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
