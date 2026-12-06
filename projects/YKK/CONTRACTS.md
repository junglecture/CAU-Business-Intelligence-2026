# Contracts

Two CSV files are the only interfaces between the three roles. They are frozen.
Change them only in a pull request that all three of us approve.

Column names and order are checked by `src/config.py` (`DAILY_COLUMNS`,
`FORECAST_COLUMNS`). `data/mock/` holds a valid example of each from day one, so
roles B and C never wait for role A.

## 1. `data/processed/daily.csv` — role A produces, role B consumes

One row per calendar day, sorted by date, no gaps.

| column | type | meaning |
| --- | --- | --- |
| `date` | `YYYY-MM-DD` | the day |
| `rentals` | int | total Ddareungi rentals that day (the label) |
| `temp_mean` | float, °C | daily mean temperature |
| `temp_max` | float, °C | daily max |
| `temp_min` | float, °C | daily min |
| `precip_mm` | float, mm | daily precipitation total |
| `wind_mean` | float, m/s | daily mean wind |
| `humidity` | int, % | daily mean relative humidity |
| `weekday` | int 0–6 | 0 = Monday |
| `month` | int 1–12 | calendar month |
| `is_holiday` | 0/1 | Korean public holiday |

## 2. `data/processed/forecast.csv` — role B produces, role C consumes

Exactly `HORIZON_DAYS` rows, the next 14 days, sorted by date.

| column | type | meaning |
| --- | --- | --- |
| `date` | `YYYY-MM-DD` | the day |
| `yhat` | int | predicted rentals |
| `lo80` | int | lower bound of the 80% interval |
| `hi80` | int | upper bound of the 80% interval |
| `index` | int | `100 * yhat / typical`, where typical is the mean of the last 365 days |
| `flag` | str | `MAINTAIN`, `NORMAL` or `REINFORCE` |

Role C reads `index` and `flag` only. It never recomputes them.

## 3. `reports/metrics.csv` — role B produces, role C puts in the report

Free-form long format: `hypothesis,model,metric,value`. Not frozen.
