# Development notes

How the pipeline fits together, for anyone reading or extending the code.
The short version — what to run to see results — is in [README.md](README.md).

---

## Roles

| | Owner | Owns | Delivers |
| --- | --- | --- | --- |
| **A** | Gauthier Fagot | `src/data.py`, `src/features.py` | `data/processed/daily.csv` |
| **B** | Leo Barbier | `src/baselines.py`, `src/model.py`, `src/evaluate.py` | `data/processed/forecast.csv`, `reports/metrics.csv` |
| **C** | Thomas Ly Bingler | `app.py`, `src/scenario.py`, `src/figures.py`, README, report, model card, video, slides | the demo and the submission |

No two roles edit the same file. The interfaces between them are two CSV files,
frozen in [CONTRACTS.md](CONTRACTS.md). `src/config.py` is shared and changes
only by agreement of all three.

## Why nobody waits

`src/mockdata.py` writes a synthetic but schema-valid `daily.csv` and
`forecast.csv` into `data/mock/`. `config.daily_path()` and
`config.forecast_path()` return the real file if it exists and the mock one
otherwise, so **role B can model and role C can build the dashboard before role
A has downloaded anything**, and both switch to real data with no code change.

The mock numbers are plausible, not true. No figure from `data/mock/` may appear
in the report, the slides or the demo video. The dashboard prints a red
synthetic-data warning whenever it is reading one.

## Run

Steps in order. Each one reads the previous one's file; when that file does not
exist yet, `config.daily_path()` / `config.forecast_path()` fall back to
`data/mock/`, which is why the mock step comes first.

| # | Command | Role | Reads | Writes | Status |
| --- | --- | --- | --- | --- | --- |
| 0 | `.venv/bin/python -m src.mockdata` | — | — | `data/mock/daily.csv`, `data/mock/forecast.csv` | works |
| 1 | `.venv/bin/python -m src.data` | A | Seoul Open Data Plaza | `data/raw/`, `data/processed/daily_raw.csv` | works; downloads 9.4 GB the first time (about 15 min), then `--no-download` reuses it |
| 2 | `.venv/bin/python -m src.features` | A | `daily_raw.csv`, Open-Meteo | `data/processed/daily.csv` | works |
| 2b | `.venv/bin/python -m src.stations` | A | step 1's cache, Seoul station list | `data/processed/stations.csv`, `rentals_by_district.csv` | works; only needed for H4 |
| 2c | `.venv/bin/python -m src.quality` | A | `data/processed/` | `reports/data_quality.md` | works; `--crosscheck` adds Seoul's monthly totals |
| 3 | `.venv/bin/python -m src.model` | B | `daily.csv` (or mock) | `data/processed/forecast.csv` | works |
| 4 | `.venv/bin/python -m src.evaluate` | B | `daily.csv` (or mock) | `reports/metrics.csv` | works |
| 4b | `.venv/bin/python -m src.realism` | B | `daily.csv`, Open-Meteo previous-runs | `reports/realism.csv`, `realism_weather.csv` | works; fetches a year of archived forecasts the first time (about 1 min), then reuses `data/raw/archived_forecasts.csv` |
| 4c | `.venv/bin/python -m src.segments` | B | `rentals_by_group.csv`, `rentals_by_district.csv` | `reports/h3_by_group.csv`, `h4_by_district.csv` | works; needs steps 1 and 2b |
| 5 | `.venv/bin/python -m src.figures` | C | `daily.csv`, `metrics.csv` | `reports/figures/*.png` | works; figure 2 needs step 4 first |
| 6 | `.venv/bin/streamlit run app.py` | C | `forecast.csv` (or mock), `daily.csv` | the dashboard, on http://localhost:8501: the 14-day plan, a what-if on the weather, a replay of a past fortnight | works; the what-if fetches the weather of the plan's days from Open-Meteo, climatology if offline |

Steps 1 and 2 need network access. A step marked "not yet" stops with
`NotImplementedError` and the issue number; the steps after it still run on the
mock data.

### Getting the real data

The data are not in the repository: everyone downloads them from source. Two
commands, from `projects/YKK/`, with the virtualenv of [README.md](README.md)
installed:

```bash
.venv/bin/python -m src.data        # rentals: ~15 min, 9.4 GB on disk
.venv/bin/python -m src.features    # weather + holidays: a few seconds
.venv/bin/python -m src.stations    # optional, for H4: station -> district
.venv/bin/python -m src.quality     # optional: data-quality report
```

What they do:

- `src.data` reads the file list on the Seoul Open Data Plaza page of dataset
  [OA-15246](https://data.seoul.go.kr/dataList/OA-15246/F/1/datasetView.do)
  and downloads the 54 monthly files (January 2022 to June 2026) into
  `data/raw/rentals/`. No account or API key is needed. If it is interrupted,
  run it again: files already complete are skipped. It then sums them into
  `data/processed/daily_raw.csv`, and into `data/processed/rentals_by_group.csv`
  (per pass type and age group, for H3). Each raw file is parsed once; small
  aggregates are cached in `data/raw/rentals_agg/`. To rebuild from files
  already downloaded, add `--no-download`.
- `src.features` fetches the daily weather for Seoul from the Open-Meteo
  archive (no key needed; cached in `data/raw/weather.csv`), adds weekday,
  month and the Korean holiday flag, and writes `data/processed/daily.csv`.
- `src.stations` downloads Seoul's station list (10 half-yearly snapshots,
  dataset [OA-13252](https://data.seoul.go.kr/dataList/OA-13252/F/1/datasetView.do))
  and writes `stations.csv` and `rentals_by_district.csv` for H4.
- `src.quality` runs the checks of the "Data quality" section of
  [README.md](README.md) and
  writes `reports/data_quality.md`. With `--crosscheck` it also downloads
  Seoul's monthly totals (dataset
  [OA-15248](https://data.seoul.go.kr/dataList/OA-15248/F/1/datasetView.do),
  0.5 GB) and compares them with ours.

You need about 10 GB free and network access to `data.seoul.go.kr`,
`datafile.seoul.go.kr` and `archive-api.open-meteo.com` (plus
`api.open-meteo.com` for the 14-day forecast in step 3). The last line of each
command should read `1642 days, 2022-01-01 to 2026-06-30` and
`1642 days -> .../data/processed/daily.csv`; anything else means a download
went wrong. Once `daily.csv` exists, steps 3 to 6 use it automatically.

**Today, the shortest path to something on screen:**

```bash
.venv/bin/python -m src.mockdata
.venv/bin/streamlit run app.py
```

**Mock data leaks forward. Read this before using any number.** Until step 2
has produced `data/processed/daily.csv`, steps 3 and 4 train on
`data/mock/daily.csv` but still write to `data/processed/` and `reports/`.
Those files look real and are not. The dashboard checks both inputs
(`config.using_mock()`) and shows a red SYNTHETIC DATA banner in either case.
Delete `data/processed/forecast.csv` and `reports/metrics.csv` after every run
on mock data, and rerun steps 3 to 5 once `daily.csv` exists.

### Dashboard

- **14-day plan.** The calendar from `forecast.csv`, read as is.
- **What-if weather (C8).** Sliders shift the temperature (°C) and add rain
  (mm/day) on the days you pick; the same model and the same thresholds
  re-flag them, and a changed flag is ringed in yellow. `forecast.csv` is not
  touched.
- **Replay a past fortnight (C9).** Any 14 days of the test year, predicted by
  a model trained on the years before only, set against what happened: flags
  right, MAE, rank correlation and interval coverage, each against B1.

`python -m src.scenario` prints one what-if and one replay without the
dashboard. The model card is [`reports/model_card.md`](reports/model_card.md).

