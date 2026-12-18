# Model card — Seoul bike 14-day demand calendar

Business Intelligence, Fall 2026 · Chung-Ang University · team YKK.
Model card (C10, #31). Every number below comes from `python -m src.evaluate`
(`reports/metrics.csv`) and the replay in `src/scenario.py`, run on the real
data on 15 December 2026.

## Purpose

| | |
| --- | --- |
| **What it does** | Predicts total daily Ddareungi rentals in Seoul for the next 14 days, with an 80% interval, and flags each day `MAINTAIN` (index < 85), `NORMAL` or `REINFORCE` (index > 115). The index is 100 × predicted / mean of the last 365 days. |
| **Who uses it** | The operations planner who schedules maintenance and rebalancing crews two weeks ahead. |
| **Decision it supports** | Which days get maintenance (quiet days) and which get extra rebalancing (busy days). It ranks and recommends; the planner decides. |
| **Not for** | Station- or district-level planning, hourly staffing, pricing, judging individual workers, or any use outside Seoul. |

## Model

| | |
| --- | --- |
| **Type** | scikit-learn `HistGradientBoostingRegressor` (400 iterations, learning rate 0.05, at least 10 days per leaf, weekday and month categorical). Chosen over ridge regression by lower test-year MAE; `src/model.py` makes that choice again at every run. |
| **Inputs** | Daily mean, max and min temperature, precipitation, mean wind, mean humidity (Open-Meteo); weekday, month, Korean public-holiday flag. No past rentals, so it can forecast any day the weather forecast covers. |
| **Output** | `data/processed/forecast.csv`: `date, yhat, lo80, hi80, index, flag` (`CONTRACTS.md`). |
| **Interval** | 10th and 90th percentiles of actual / predicted on the held-out year, applied as ratios so the band scales with the day. |
| **Code owner** | Leo Barbier (role B): `src/model.py`, `src/evaluate.py`. |

## Data

| | |
| --- | --- |
| **Rentals** | Seoul Open Data Plaza, Ddareungi daily usage (OA-15246), KOGL type 1. 1,642 days, 1 Jan 2022 to 30 Jun 2026, 185.1 M rentals, no missing day. |
| **Weather** | Open-Meteo archive (training) and forecast (use), CC BY 4.0 non-commercial. One grid point for the whole city. |
| **Split** | Train 1 Jan 2022 – 30 Jun 2025 (1,277 days). Test 1 Jul 2025 – 30 Jun 2026 (365 days). Never shuffled; nothing tuned on the test year. |
| **Kept on purpose** | Storm and flood days (2022-08-09: 482 rentals), the COVID months of early 2022, holidays. See `reports/data_quality.md`. |
| **Pipeline owner** | Gauthier Fagot (role A): `src/data.py`, `src/features.py`. |
| **Privacy** | Aggregated daily city-wide counts only. No trip, rider or card is read. |

## Performance (test year, observed weather)

| Model | Uses weather | MAE (rentals/day) |
| --- | --- | --- |
| B1 same weekday and month, past years | no | 21,242 |
| B2 same day last week | no | 34,862 |
| Ridge | yes | 20,670 |
| **Gradient boosting** | yes | **16,583** (−21.9% vs B1) |

Decision-matched, on the 26 non-overlapping fortnights of the test year
(model trained on the training years only):

| | Gradient boosting | B1 |
| --- | --- | --- |
| Days with the right flag | 78.8% | 68.7% |
| Rank correlation of days within a fortnight (Spearman) | 0.84 | 0.37 |
| 80% interval coverage | 83.0% | — |

## Limits

- **Observed vs forecast weather.** All numbers above use the weather that
  happened. The calendar uses a forecast, which degrades with the horizon;
  the second week is less reliable than the first. These numbers are an
  upper bound.
- **Rentals are not demand.** An empty station hides riders who wanted a bike;
  busy days are underestimated.
- **Level can be off while the order is right.** In the replay of
  30 Aug – 12 Sep 2025 the model predicts indices of 150–180 on days that were
  140–150: the busy days are the right ones, the level is too high. Read the
  index as a ranking first.
- **No events.** Festivals, strikes, marathons and new lines are not in the
  inputs.
- **Thresholds by judgement.** 85 and 115 are not optimised; we have no crew
  cost data.
- **City-wide.** A normal day for the city can be a bad day for one district.
- **Data lag.** Seoul publishes rentals about five months late, so the model is
  always retrained on history that ends months before the forecast window.

## Refresh schedule and ownership

| What | When | Who |
| --- | --- | --- |
| Forecast (`python -m src.model`) | Every morning, and before each planning meeting. Uses the latest Open-Meteo forecast; no retraining of history needed. | Operations planner, or an automated job |
| Data and retraining (`src.data`, `src.features`, `src.evaluate`, `src.model`) | Monthly, when Seoul publishes a new month of rentals | Data owner (role A), then model owner (role B) |
| Review of thresholds and limits | Each quarter, with the planner | Product owner (role C, Thomas Ly Bingler) |
| This card | At each retraining: replace the numbers above | Product owner |

**When to stop trusting it.** Fall back to the B1 calendar (same weekday and
month) and alert the model owner if any of these holds after a retraining or
over the last three months of actuals:

- the model's MAE is no better than B1's;
- the 80% interval covers fewer than 70% of days;
- the share of right flags drops below B1's;
- the network or pricing changes sharply (new pass, large expansion, fare
  change), until three months of data after the change are in training.

## Accountability

The tool ranks days; the planner decides and can override any flag. The
dashboard shows the interval, the sources and the limits on the same screen as
the recommendation, and a red banner whenever any input is synthetic.
Claude Code was used for scaffolding, code review and drafting; every file
was read and tested by its owner before merging.
