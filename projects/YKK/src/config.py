"""Shared paths and constants. FROZEN: change only with all three of us agreeing.

Everything else in src/ imports from here, so this file is the one place a role
can break the other two.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
MOCK = DATA / "mock"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

# --- Seoul / weather ------------------------------------------------------
SEOUL_LAT = 37.5665
SEOUL_LON = 126.9780
TZ = "Asia/Seoul"

# --- Evaluation protocol --------------------------------------------------
TEST_MONTHS = 12        # the last 12 months are the test set. Never shuffled.
HORIZON_DAYS = 14       # the planner's window
TYPICAL_WINDOW = 365    # days used to define "typical" = demand index 100

# --- Day flagging ---------------------------------------------------------
# Thresholds on the demand index (100 = typical day).
MAINTAIN_BELOW = 85     # quiet enough to send maintenance crews
REINFORCE_ABOVE = 115   # busy enough to add rebalancing crews

# --- The two contract files (see CONTRACTS.md) ----------------------------
DAILY_COLUMNS = [
    "date", "rentals",
    "temp_mean", "temp_max", "temp_min", "precip_mm", "wind_mean", "humidity",
    "weekday", "month", "is_holiday",
]
FORECAST_COLUMNS = ["date", "yhat", "lo80", "hi80", "index", "flag"]
FLAGS = ["MAINTAIN", "NORMAL", "REINFORCE"]


def daily_path() -> Path:
    """The real feature table if role A has produced it, else the mock one.

    This is why nobody waits: roles B and C code against this and switch to
    real data with no edit.
    """
    real = PROCESSED / "daily.csv"
    return real if real.exists() else MOCK / "daily.csv"


def forecast_path() -> Path:
    """The real forecast if role B has produced it, else the mock one."""
    real = PROCESSED / "forecast.csv"
    return real if real.exists() else MOCK / "forecast.csv"


def using_mock() -> bool:
    return daily_path().parent == MOCK or forecast_path().parent == MOCK
