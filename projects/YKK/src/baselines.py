"""ROLE B (Leo) - the two baselines H1 has to beat.

Both take the training history and the dates to predict, and return one
prediction per date. No weather is used here, on purpose.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def b1_same_weekday_month(train: pd.DataFrame, dates: pd.DatetimeIndex) -> np.ndarray:
    """Mean rentals on the same weekday and the same month in past years.

    Fall back to the same-month mean, then the global mean, when a combination
    never occurred in train.
    """
    raise NotImplementedError("B1")


def b2_same_day_last_week(train: pd.DataFrame, dates: pd.DatetimeIndex) -> np.ndarray:
    """Rentals 7 days earlier. For a 14-day horizon the second week has to reuse
    the last observed week, not its own prediction - say which you did.
    """
    raise NotImplementedError("B1")
