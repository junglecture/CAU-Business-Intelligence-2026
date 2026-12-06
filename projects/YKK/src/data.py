"""ROLE A (Gauthier) - get the raw files onto disk and into one row per day.

Nobody else imports this module. Its only output is
data/processed/daily_raw.csv with columns: date, rentals.

    python -m src.data
"""
from __future__ import annotations

import pandas as pd

from src import config


def download_rentals() -> None:
    """Fetch the Ddareungi daily usage files into data/raw/.

    Seoul Open Data Plaza serves the file list over AJAX (`fileDownList`), not
    in the dataset page HTML. If this stays blocked, switch to plan B: the UCI
    hourly bike dataset aggregated to days, and say so in the README.
    """
    raise NotImplementedError("A1")


def load_rentals() -> pd.DataFrame:
    """Read whatever download_rentals() left in data/raw/.

    Returns a frame with at least a date column and a rental count. Column
    headers in the Seoul files are Korean - keep the translation in a dict here.
    """
    raise NotImplementedError("A2")


def to_daily(raw: pd.DataFrame) -> pd.DataFrame:
    """Collapse to one row per calendar day: columns date (YYYY-MM-DD), rentals.

    No gaps. Assert that every date between min and max is present.
    """
    raise NotImplementedError("A2")


def main() -> None:
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    daily = to_daily(load_rentals())
    daily.to_csv(config.PROCESSED / "daily_raw.csv", index=False)
    print(f"{len(daily)} days -> {config.PROCESSED / 'daily_raw.csv'}")


if __name__ == "__main__":
    main()
