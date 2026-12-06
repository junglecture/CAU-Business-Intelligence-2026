"""ROLE B (Leo) - the two weather models, and the 14-day forecast file.

    python -m src.model          # writes data/processed/forecast.csv

That file is the handoff to role C. Its columns are frozen: see CONTRACTS.md.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config

# Weather features only; weekday/month/is_holiday carry the seasonality.
FEATURES = ["temp_mean", "temp_max", "temp_min", "precip_mm", "wind_mean",
            "humidity", "weekday", "month", "is_holiday"]


def load_daily() -> pd.DataFrame:
    """The feature table - real if role A has it, mock otherwise."""
    df = pd.read_csv(config.daily_path(), parse_dates=["date"])
    return df.sort_values("date").reset_index(drop=True)


def fit_ridge(train: pd.DataFrame):
    """Regularized linear model. StandardScaler + RidgeCV in a Pipeline.

    One-hot weekday and month, or the model reads them as numbers.
    """
    raise NotImplementedError("B3")


def fit_boosting(train: pd.DataFrame):
    """sklearn.ensemble.HistGradientBoostingRegressor - no extra dependency."""
    raise NotImplementedError("B4")


def predict(model, frame: pd.DataFrame) -> np.ndarray:
    raise NotImplementedError("B3")


def interval(residuals: np.ndarray, yhat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """80% prediction interval from validation residual quantiles (10th, 90th).

    Simplest honest option. Report the coverage you actually measure.
    """
    raise NotImplementedError("B5")


def flag_days(yhat: np.ndarray, typical: float) -> tuple[np.ndarray, np.ndarray]:
    """Return (index, flag) using config.MAINTAIN_BELOW / REINFORCE_ABOVE."""
    raise NotImplementedError("B6")


def main() -> None:
    raise NotImplementedError("B6: write data/processed/forecast.csv")


if __name__ == "__main__":
    main()
