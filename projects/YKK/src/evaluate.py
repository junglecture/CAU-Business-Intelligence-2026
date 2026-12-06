"""ROLE B (Leo) - the evaluation protocol and the H1 result table.

    python -m src.evaluate       # writes reports/metrics.csv

Rule: the last config.TEST_MONTHS months are the test set and are never
shuffled. Anything tuned is tuned on a validation slice carved out of the
training years, never on the test set.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config


def time_split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(train, test) cut at the last config.TEST_MONTHS months. No shuffling."""
    raise NotImplementedError("B2")


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    raise NotImplementedError("B2")


def interval_coverage(y_true: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> float:
    """Share of actuals inside the interval. Should be near 0.80."""
    raise NotImplementedError("B9")


def extreme_day_hit_rate(y_true: np.ndarray, y_pred: np.ndarray, q: float = 0.2) -> dict:
    """The metric that matches the decision, not just average error.

    Of the days we flag as the quietest/busiest q, how many really were?
    Return {"quiet": ..., "busy": ...}.
    """
    raise NotImplementedError("B9")


def errors_by_condition(test: pd.DataFrame, y_pred: np.ndarray) -> pd.DataFrame:
    """MAE split by rain / no rain, freezing / hot, holiday / not. Where it fails."""
    raise NotImplementedError("B10")


def main() -> None:
    """Build reports/metrics.csv: hypothesis,model,metric,value."""
    raise NotImplementedError("B7")


if __name__ == "__main__":
    main()
