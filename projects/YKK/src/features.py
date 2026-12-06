"""ROLE A (Gauthier) - join weather and produce the contract file.

Reads data/processed/daily_raw.csv, writes data/processed/daily.csv with exactly
config.DAILY_COLUMNS. The moment this file exists, roles B and C stop reading
the mock data automatically - no edit needed on their side.

    python -m src.features
"""
from __future__ import annotations

import pandas as pd

from src import config

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
# Verified reachable from our machines on 2026-12-06.
DAILY_VARS = ("temperature_2m_mean", "temperature_2m_max", "temperature_2m_min",
              "precipitation_sum", "wind_speed_10m_mean",
              "relative_humidity_2m_mean")


def fetch_weather_archive(start: str, end: str) -> pd.DataFrame:
    """Open-Meteo archive for Seoul. Cache the response in data/raw/weather.csv.

    Returns date plus the six DAILY_VARS, renamed to the CONTRACTS.md names.
    """
    raise NotImplementedError("A3")


def fetch_weather_forecast(days: int = config.HORIZON_DAYS) -> pd.DataFrame:
    """Open-Meteo 16-day forecast for Seoul, same columns as the archive.

    Role B needs this to predict the days that have no rentals yet.
    """
    raise NotImplementedError("A3")


def is_holiday(dates: pd.Series) -> pd.Series:
    """Korean public holidays as 0/1. A hardcoded list of fixed dates is fine
    for v1; the lunar holidays (Seollal, Chuseok) move, so list them per year.
    """
    raise NotImplementedError("A4")


def build(rentals: pd.DataFrame, weather: pd.DataFrame) -> pd.DataFrame:
    """Inner join on date, add weekday/month/is_holiday, return DAILY_COLUMNS."""
    raise NotImplementedError("A4")


def main() -> None:
    rentals = pd.read_csv(config.PROCESSED / "daily_raw.csv")
    weather = fetch_weather_archive(rentals["date"].min(), rentals["date"].max())
    out = build(rentals, weather)
    assert list(out.columns) == config.DAILY_COLUMNS, "see CONTRACTS.md"
    out.to_csv(config.PROCESSED / "daily.csv", index=False)
    print(f"{len(out)} days -> {config.PROCESSED / 'daily.csv'}")


if __name__ == "__main__":
    main()
