# Experiment log – models

All model choices were made on the validation month (August, trained on April–July). The method was locked on 30 Nov 2026, before the test months (September–October) were used. Each test run was done once, with locked settings.

## Experiments on August (30 Nov)
MAE is per station and hour. The baseline MAE on August is 0.855.

| # | Experiment | Result | Decision |
|---|---|---|---|
| 1 | Random Forest with basic features, including `month` | A 0.883, B 0.862. B beats A, most in rainy hours (0.80 → 0.68), but A is worse than the baseline | Starting point |
| 2 | Baseline value as a feature in A and B | No gain. On training rows the average included the row's own value (leakage). With an out-of-fold fix per month it was slightly worse | Dropped |
| 3 | HistGradientBoosting, absolute-error loss | Predicts 0 for every row, because the median hour has 0 pickups | Dropped |
| 4 | HistGradientBoosting, Poisson loss | About the same as Random Forest (B 0.859) | Kept as robustness check |
| 5 | Error in the city-wide total per day as an extra measure | All models beat the baseline on this measure | Kept, added before the test run |
| 6 | Lag features: `lag_week` (7 days earlier) and `recent_station_hour_mean` (days −29 to −2) | Small gain for all models | Kept |
| 7 | Checks: bias per day, same rows for all methods, holiday dates | All methods were 18–25% too low in August, which is busier than any training month. Rows and holidays were correct | Led to #8 |
| 8 | Removed `month` as a feature | Trees treat an unseen month like the last month in training. Without `month`, all models beat the baseline (RF B 0.846, HGB B 0.841), and the daily total error fell from 1,575 to about 1,000 | Kept. Method locked |

## Changes to the data table
- Night hours 01–04 were removed, because the system is closed. There were 19 trips in those hours in the whole season, and the hours made up about 17% of the rows.
- `is_holiday` was added: 9 Norwegian public holidays, all in April–June.

## Bugs found and fixed
- `predict_baseline` assumed row numbers 0, 1, 2… This did not affect earlier results.
- One comparison run used the wrong HGB loss, because the settings file did not store it. It was re-run.
- The 28-day window first included the day before, which is not fully known the evening before. It was changed to days −29 to −2.

## Locked method
- Random Forest with `max_depth=20`, `min_samples_leaf=20`, 100 trees and `max_samples=0.3`. A and B use the same settings (`results/lag_chosen_settings.json`).
- Model A uses hour, weekday, weekend, holiday, latitude, longitude, station mean, station-hour mean, `lag_week` and `recent_station_hour_mean`.
- Model B uses A's features plus temperature, precipitation and wind.
- The robustness check is HGB-Poisson (`max_depth=None`, `learning_rate=0.05`) with the same features.

## Test run (September–October, 30 Nov)
| Method | MAE | MAE rain | Daily total error | Bias per day |
|---|---|---|---|---|
| Baseline | 0.721 | 0.666 | 970 | +650 |
| Model A | 0.716 | 0.679 | 1,026 | +859 |
| Model B | 0.663 | 0.508 | 397 | +168 |

Full table: `results/test_results.csv` (`src/06_models_final.py`).

## Weather-sensitive stations (30 Nov)
Stations with fewer than 500 trips in the training months were left out, because the rain/dry ratio is unreliable for small counts. This is analysis only, and the models were not changed. Results: `results/weather_sensitive_stations.csv` (`src/07_weather_sensitivity.py`).

## Weather ablation (2 Dec)
The variants were defined before running. Each was run once on September–October with the same locked settings. The A and B rows match `test_results.csv` exactly.

| Method | MAE | MAE rain | Daily total error | Bias per day |
|---|---|---|---|---|
| A (no weather) | 0.716 | 0.679 | 1,026 | +859 |
| A + temperature | 0.672 | 0.597 | 510 | +211 |
| A + precipitation | 0.697 | 0.519 | 851 | +708 |
| A + wind | 0.711 | 0.674 | 942 | +749 |
| B (all three) | 0.663 | 0.508 | 397 | +168 |

Temperature mainly captures the season level: on its own it halves the daily total error. Precipitation captures the rainy-day effect and helps mainly in rainy hours. Wind adds almost nothing. Full table: `results/ablation_results.csv` (`src/08_weather_ablation.py`).
