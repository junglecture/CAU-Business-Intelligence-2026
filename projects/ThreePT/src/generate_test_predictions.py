"""ThreePT: reproduce held-out prediction scores without training.

Run from projects/ThreePT using the original model-development virtual env:
    python src/generate_test_predictions.py
To also compare against the previously delivered CSV:
    python src/generate_test_predictions.py --reference test_predictions.csv

The team ZIP's data/ and outputs/ must already be in the project folder.
This is the native Pipeline.predict_proba reproduction, not the original
environment-specific manual inference implementation.
"""
import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MODELS = {
    "lightgbm_score": "lightgbm_pipeline.joblib",
    "random_forest_score": "random_forest_pipeline.joblib",
    "logistic_score": "logistic_pipeline.joblib",
    "decision_tree_score": "decision_tree_pipeline.joblib",
    "lightgbm_without_history_score": "lightgbm_without_history_pipeline.joblib",
}
ID = "unique_key"


def model_input(frame, pipeline):
    preprocess = pipeline.named_steps["preprocess"]
    X = frame.loc[:, list(preprocess.feature_names_in_)].copy()
    # The stored encoders were fitted on string-valued categories; missing
    # categories were represented by MISSING. Numeric missing values stay NaN
    # for the already-fitted imputer. Never fit or refit any transformer.
    for name, transformer, columns in preprocess.transformers_:
        if name == "categories":
            for col in columns:
                X[col] = X[col].fillna("MISSING").astype(str)
        elif name == "numbers":
            for col in columns:
                X[col] = pd.to_numeric(X[col], errors="raise").astype("float64")
    return X


def predict(pipeline, frame):
    positive = np.flatnonzero(np.asarray(pipeline.classes_) == 1)
    if len(positive) != 1:
        raise ValueError("The fitted model must contain positive class 1.")
    scores = pipeline.predict_proba(model_input(frame, pipeline))[:, positive[0]]
    if not np.isfinite(scores).all() or not ((scores >= 0) & (scores <= 1)).all():
        raise ValueError("Invalid probability scores.")
    return scores


def check_ids(frame):
    if frame[ID].isna().any() or frame[ID].duplicated().any():
        raise ValueError("Missing or duplicated unique_key.")


def compare(pred, reference, columns, label):
    check_ids(pred)
    check_ids(reference)
    if set(pred[ID]) != set(reference[ID]):
        raise ValueError(f"{label}: unique_key set differs.")
    a = pred.set_index(ID)
    b = reference.set_index(ID).loc[a.index]
    for col in columns:
        error = np.max(np.abs(a[col].to_numpy() - b[col].to_numpy()))
        print(f"{label} / {col}: max absolute difference = {error:.3g}")
        np.testing.assert_allclose(
            a[col].to_numpy(), b[col].to_numpy(), rtol=0, atol=1e-8,
            err_msg=f"{label}: score mismatch for {col}",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("outputs/test_predictions.csv"))
    parser.add_argument("--reference", type=Path, default=None,
                        help="Previously delivered test_predictions.csv, if available")
    args = parser.parse_args()
    root = args.root
    output = root / args.output
    if output.exists():
        raise FileExistsError(f"{output} already exists. Choose another --output.")

    data = pd.read_parquet(root / "data/processed/dataset.parquet")
    valid = data.loc[data["split"].eq("valid")].copy()
    test = data.loc[data["split"].eq("test")].copy()
    for frame, expected in [(valid, 171016), (test, 160474)]:
        check_ids(frame)
        if len(frame) != expected:
            raise ValueError(f"Expected {expected} rows; found {len(frame)}.")
        frame[ID] = frame[ID].astype(str)

    valid_ref = pd.read_parquet(
        root / "outputs/evaluation_handoff/validation_candidates.parquet"
    )
    check_ids(valid_ref)
    valid_ref[ID] = valid_ref[ID].astype(str)

    valid_pred = valid[[ID]].copy()
    test_pred = test[[ID, "split"]].copy()

    # Verify the existing validation scores before generating held-out scores.
    for col, filename in MODELS.items():
        pipeline = joblib.load(root / "outputs" / filename)
        valid_pred[col] = predict(pipeline, valid)
    compare(valid_pred, valid_ref, MODELS, "Validation")

    for col, filename in MODELS.items():
        pipeline = joblib.load(root / "outputs" / filename)
        test_pred[col] = predict(pipeline, test)

    # Optional: compare all five score columns to the already delivered CSV.
    if args.reference is not None:
        previous = pd.read_csv(root / args.reference, dtype={ID: str})
        compare(test_pred, previous, MODELS, "Previous test CSV")

    output.parent.mkdir(parents=True, exist_ok=True)
    test_pred.to_csv(output, index=False, encoding="utf-8-sig")
    print(f"Saved {len(test_pred):,} test predictions to {output}")


if __name__ == "__main__":
    main()
