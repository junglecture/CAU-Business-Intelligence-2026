# YKK — Planning maintenance and rebalancing days

Business Intelligence — Fall 2026 · Chung-Ang University · Prof. Jason J. Jung

Gauthier Fagot · Leo Barbier · Thomas Ly Bingler

## Project overview

A Seoul public-bike operator schedules crews two weeks ahead. Maintenance on a
busy day costs available bikes; a missed rebalancing leaves stations empty or
full; extra crews on a quiet day is wasted payroll. The planner needs to know
which of the next 14 days will be quiet and which will be busy.

**Research question.** Does a weather model forecast daily Ddareungi rentals
better than the same-weekday, same-month average of past years?

**Output.** A 14-day calendar of expected demand with an 80% interval, flagging
each day `MAINTAIN`, `NORMAL` or `REINFORCE`. The tool ranks days; the planner
decides.

| | Hypothesis | Version |
| --- | --- | --- |
| **H1** | Weather reduces forecast error against both baselines | v1 |
| **H2** | Temperature and rain carry the gain (ablation) | v2 |
| **H3** | The effect differs by age group and pass type | v2, optional |
| **H4** | It holds on districts left out of training | v2, optional |

Baselines: **B1** same weekday and month in past years, **B2** the same day last
week. Models: a regularized linear model and gradient boosting. Tested on the
last 12 months, never shuffled.

## Roles

| | Owner | Owns | Delivers |
| --- | --- | --- | --- |
| **A** | Gauthier Fagot | `src/data.py`, `src/features.py` | `data/processed/daily.csv` |
| **B** | Leo Barbier | `src/baselines.py`, `src/model.py`, `src/evaluate.py` | `data/processed/forecast.csv`, `reports/metrics.csv` |
| **C** | Thomas Ly Bingler | `app.py`, `src/figures.py`, README, report, video | the demo and the submission |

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

## Environment

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
.venv/bin/python -m src.mockdata     # stand-in data, so anything below runs today
.venv/bin/python -m src.data         # A: download and clean    -> daily_raw.csv
.venv/bin/python -m src.features     # A: join weather          -> daily.csv
.venv/bin/python -m src.model        # B: fit and forecast      -> forecast.csv
.venv/bin/python -m src.evaluate     # B: H1 results            -> reports/metrics.csv
.venv/bin/python -m src.figures      # C: report figures        -> reports/figures/
.venv/bin/streamlit run app.py       # C: the demo
```

## Data and licensing

| Source | What we take | Licence |
| --- | --- | --- |
| Seoul Open Data Plaza — Ddareungi daily usage | rentals by day, 2022–Jun 2026 | KOGL type 1 |
| Seoul Open Data Plaza — station list | station position, for H4 | to confirm |
| Open-Meteo | daily weather since 1940, 16-day forecast | CC BY 4.0, non-commercial |

`data/` is git-ignored and nothing is redistributed here; every reader
re-downloads from source. Aggregated data only — no rider is identifiable. If
the Seoul download stays blocked, plan B is the UCI hourly bike dataset
aggregated to days, and this table says so.

## Feedback reflection

_Role C: one row per improvement the instructor asked for in the 25–27 November
meeting, with its status. 10 of the 100 rubric points._

| Asked | What we did | Status |
| --- | --- | --- |
| | | |

## Contributions

_Role C: filled at submission from the git history and the issue assignments._

## AI use

Claude Code was used for repository scaffolding and code review. Every
generated file was read and tested by its owner before merging.
