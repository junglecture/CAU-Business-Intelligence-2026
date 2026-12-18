# Model card — Seoul bike 14-day demand calendar

Business Intelligence, Fall 2026 · Chung-Ang University · team YKK.
Model card (C10, #31). Every number below comes from `python -m src.evaluate`
(`reports/metrics.csv`), `python -m src.realism` and the replay in
`src/scenario.py`, run on the real data on 18 December 2026.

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
| B1 same weekday and month, past years | no | 21,226 |
| B2 same day last week | no | 34,867 |
| Ridge | yes | 20,742 |
| **Gradient boosting** | yes | **16,725** (−21.2% vs B1) |

Decision-matched, on the 26 non-overlapping fortnights of the test year
(model trained on the training years only):

| | Gradient boosting | B1 |
| --- | --- | --- |
| Days with the right flag | 78.8% | 68.4% |
| Rank correlation of days within a fortnight (Spearman) | 0.86 | 0.44 |
| Quietest fifth of the fortnight found | 68% | 36% |
| Busiest fifth of the fortnight found | 73% | 39% |
| 80% interval coverage | 83.5% | — |

## Limits

- **Observed vs forecast weather — the model is only better than the baseline
  for about four days.** All numbers above use the weather that happened.
  Re-run against Open-Meteo's genuinely archived past forecasts, MAE degrades
  +7.4% at a 1-day horizon, +24.2% at 4 days and +43.4% at 7 days, **crossing
  B1 between day 4 and day 5**. Open-Meteo archives nothing beyond 7 days, so
  days 8 to 14 cannot be measured at all. Read the calendar's first week as a
  weather forecast and its second week as seasonality.
- **It predicts about 14 k rentals a day too high.** Ridership peaked near
  123 k a day in 2023 and the test year averages 99 k; with no trend feature
  the model overpredicts in every condition except freezing days. That single
  level offset is 28% of its MAE — removing it drops MAE from 16,725 to
  11,991, and refitting on the last 12 months alone gives 13,070. Not applied
  in this version: measured too late to re-validate under the protocol, and
  recorded as a known defect with a known fix.
- **Heavy rain is the worst case.** Above 20 mm of rain MAE is 28,226 against
  14,326 on dry days, and the ten worst days of the test year are all large
  overpredictions, every one of them with rain. Open-Meteo is gridded at one
  point for the whole city, so local downpours are smoothed. Public holidays
  cost 29% more error than workdays (21,219 against 16,464).
- **The gain is uneven across riders.** Weather helps the 30s–50s most (+50%)
  and the 20s least (+10.9%), and makes `other` pass types worse (−35.4%).
  Three of 25 districts are not improved, each by under 3%.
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
- **The flags track the season.** The index is relative to the last 365 days,
  so 75.6% of test-year days fall outside the 85–115 band (January averages 50,
  June 131) and a whole winter fortnight reads `MAINTAIN`. Use the index order
  within the fortnight, not the flag alone, to choose between days.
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
