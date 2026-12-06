"""ROLE C (Thomas) - every figure in the report, from one script.

    python -m src.figures        # writes reports/figures/*.png

Reads reports/metrics.csv and the contract files. No figure is drawn by hand.
"""
from __future__ import annotations

from src import config


def fig_demand_vs_temperature() -> None:
    """Scatter: daily rentals against mean temperature. The motivation figure."""
    raise NotImplementedError("C6")


def fig_mae_comparison() -> None:
    """Bar chart: MAE of B1, B2, ridge, boosting on the test year. The H1 figure."""
    raise NotImplementedError("C6")


def main() -> None:
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    fig_demand_vs_temperature()
    fig_mae_comparison()


if __name__ == "__main__":
    main()
