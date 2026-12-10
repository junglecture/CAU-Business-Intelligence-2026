import argparse
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd

METHODS = ["sales_growth_only", "per_store_yoy_trend", "LogisticRegression", "HistGradientBoosting"]
POPULATIONS = ("all", "currently_growing")
K_VALUES = (10, 20, 50)
HOLDOUT_QUARTERS = ("2025Q1", "2025Q2", "2025Q3")
FORECAST_QUARTER = "2025Q4"


def load_ground_truth(history_path: Path, flags_path: Path) -> pd.DataFrame:
    h = pd.read_csv(history_path, dtype={"area": str}, encoding="utf-8-sig")
    flags = pd.read_csv(flags_path, dtype={"area": str}, encoding="utf-8-sig")
    cafe = h.loc[h["industry"].eq("CS100010"), ["area", "area_name", "area_type", "quarter", "sales", "stores"]].copy()
    cafe["quarter"] = pd.PeriodIndex(cafe["quarter"], freq="Q")
    cafe = cafe.rename(columns={"quarter": "prediction_quarter"})
    df = cafe.copy()
    for offset, suffix in ((4, "m4"), (1, "m1"), (3, "m3"), (-1, "p1")):
        lag = cafe[["area", "prediction_quarter", "sales", "stores"]].rename(
            columns={"sales": f"sales_{suffix}", "stores": f"stores_{suffix}"}
        )
        lag["prediction_quarter"] = lag["prediction_quarter"] + offset
        df = df.merge(lag, on=["area", "prediction_quarter"], how="left", validate="1:1")
    df["target_quarter"] = df["prediction_quarter"] + 1
    eligible = ((df["stores"] >= 5) & (df["stores_m4"] >= 5) & (df["sales"] > 0) & (df["sales_m4"] > 0)).fillna(False)
    df = df.loc[eligible].copy()
    exp_flags = flags.loc[pd.to_numeric(flags["eligible_at_prediction_min5"]).eq(1)]
    if set(zip(df["area"], df["prediction_quarter"].astype(str))) != set(zip(exp_flags["area"], exp_flags["prediction_quarter"])):
        raise ValueError("Eligibility mismatch with prediction_candidate_flags_v1.csv")
    df["growing"] = df["sales"] > df["sales_m4"]
    df["sales_yoy"] = df["sales"] / df["sales_m4"] - 1.0
    df["per_store_yoy"] = (df["sales"] / df["stores"]) / (df["sales_m4"] / df["stores_m4"]) - 1.0
    labelable = df["sales_m3"].notna() & df["sales_p1"].notna()
    df["actual_down"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    obs = df.loc[labelable]
    df.loc[labelable, "actual_down"] = [
        int(int(s1) * int(n0) < int(s0) * int(n1))
        for s1, n0, s0, n1 in zip(obs["sales_p1"], obs["stores_m3"], obs["sales_m3"], obs["stores_p1"])
    ]
    df["target_per_store_yoy"] = np.where(
        labelable, (df["sales_p1"] / df["stores_p1"]) / (df["sales_m3"] / df["stores_m3"]) - 1.0, np.nan
    )
    return df

def compute_metrics(preds: pd.DataFrame, truth: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    preds = preds.assign(prediction_quarter=preds["prediction_quarter"].astype(str), target_quarter=preds["target_quarter"].astype(str))
    truth_lookup = truth.assign(prediction_quarter=truth["prediction_quarter"].astype(str))
    cols = ["area", "area_name", "area_type", "prediction_quarter", "growing", "actual_down", "sales_yoy", "per_store_yoy", "target_per_store_yoy", "stores", "stores_p1"]
    merged = preds.merge(truth_lookup[cols], on=["area", "prediction_quarter"], how="left", validate="many_to_one")
    if merged.loc[merged["prediction_quarter"].eq(FORECAST_QUARTER), "actual_down"].notna().sum() != 0:
        raise ValueError(f"Expected 0 observed labels for {FORECAST_QUARTER}")
    rows = []
    for pop, q, method in product(POPULATIONS, HOLDOUT_QUARTERS, METHODS):
        sub = merged.loc[merged["population"].eq(pop) & merged["prediction_quarter"].eq(q) & merged["model_name"].eq(method)].sort_values(["risk_rank", "area"])
        labelable_sub = sub.loc[sub["actual_down"].notna()].copy()
        n_labelable, total_down = len(labelable_sub), int(labelable_sub["actual_down"].sum())
        base_rate = total_down / n_labelable if n_labelable else np.nan
        for k in K_VALUES:
            if k <= n_labelable:
                hits = int(labelable_sub.iloc[:k]["actual_down"].sum())
                precision = hits / k
                rows.append({
                    "population": pop, "prediction_quarter": q, "target_quarter": sub["target_quarter"].iloc[0],
                    "model_name": method, "k": k, "frozen_candidates": len(sub), "labelable_areas": n_labelable,
                    "actual_down": total_down, "base_decline_rate": round(base_rate, 6), "hits": hits,
                    "precision_at_k": round(precision, 6),
                    "recall_at_k": round(hits / total_down, 6) if total_down > 0 else np.nan,
                    "lift_at_k": round(precision / base_rate, 6) if base_rate > 0 else np.nan,
                })
    metrics_df = pd.DataFrame(rows)
    summary_df = metrics_df.groupby(["population", "model_name", "k"], as_index=False).agg(
        quarters_evaluated=("prediction_quarter", "count"), mean_labelable_areas=("labelable_areas", "mean"),
        mean_actual_down=("actual_down", "mean"), mean_base_decline_rate=("base_decline_rate", "mean"),
        total_hits=("hits", "sum"), mean_precision_at_k=("precision_at_k", "mean"),
        mean_recall_at_k=("recall_at_k", "mean"), mean_lift_at_k=("lift_at_k", "mean"),
    ).sort_values(["population", "k", "mean_precision_at_k"], ascending=[True, True, False])
    for c in ("mean_base_decline_rate", "mean_precision_at_k", "mean_recall_at_k", "mean_lift_at_k"):
        summary_df[c] = summary_df[c].round(6)
    return metrics_df, summary_df


def run_evaluation() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", type=Path, default=Path("results/predictions_v1.csv"))
    parser.add_argument("--history", type=Path, default=Path("data/public/historical_cafe_dataset_v1_1.csv"))
    parser.add_argument("--flags", type=Path, default=Path("data/public/prediction_candidate_flags_v1.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    preds = pd.read_csv(args.predictions, dtype={"area": str}, encoding="utf-8-sig")
    truth = load_ground_truth(args.history, args.flags)
    metrics_df, summary_df = compute_metrics(preds, truth)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    metrics_df.to_csv(args.output_dir / "evaluation_metrics_v1.csv", index=False, float_format="%.6f")
    summary_df.to_csv(args.output_dir / "evaluation_summary_v1.csv", index=False, float_format="%.6f")
    # Save top-20 currently_growing case candidates with district names
    truth_q = truth.assign(prediction_quarter=truth["prediction_quarter"].astype(str))
    cases = preds.assign(prediction_quarter=preds["prediction_quarter"].astype(str)).loc[
        preds["population"].eq("currently_growing") & preds["prediction_quarter"].isin(HOLDOUT_QUARTERS) & preds["model_name"].eq("HistGradientBoosting") & (preds["risk_rank"] <= 20)
    ].merge(truth_q[["area", "area_name", "area_type", "prediction_quarter", "actual_down", "sales_yoy", "per_store_yoy", "target_per_store_yoy", "stores", "stores_p1"]], on=["area", "prediction_quarter"], how="left")
    cases.to_csv(args.output_dir / "case_studies_v1.csv", index=False, float_format="%.6f")
    print("=== MEAN HOLDOUT PERFORMANCE (2025Q1 - 2025Q3) ===")
    print(summary_df.to_string(index=False))
    print("\n=== TOP-10 CURRENTLY GROWING CASE CANDIDATES (2025Q3 -> 2025Q4) ===")
    print(cases.loc[cases["prediction_quarter"].eq("2025Q3"), ["area", "area_name", "area_type", "risk_rank", "sales_yoy", "per_store_yoy", "target_per_store_yoy", "actual_down"]].head(10).to_string(index=False))


run_evaluation()