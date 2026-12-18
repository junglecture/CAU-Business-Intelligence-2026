# YKK — Planning maintenance and rebalancing days

**Forecasting Seoul public-bike demand from weather**

Business Intelligence — Fall 2026 · Chung-Ang University · Prof. Jason J. Jung
Gauthier Fagot · Leo Barbier · Thomas Ly Bingler

---

## What this is

A Seoul public-bike operator schedules crews two weeks ahead. Maintenance on a
busy day costs available bikes; a missed rebalancing leaves stations empty or
full; extra crews on a quiet day is wasted payroll.

**Question.** Does a weather model forecast daily Ddareungi rentals better than
the same-weekday, same-month average of past years?

**Answer: yes, by 21.2%** — and, measured against real archived forecasts, for
about the first four days of the horizon. See "Results" below, in full in
[`reports/report.md`](reports/report.md).

**What it delivers.** A 14-day calendar of expected demand with an 80%
interval, each day flagged `MAINTAIN`, `NORMAL` or `REINFORCE`. The tool ranks
the days; the planner decides.

## Run it in two minutes

Python 3.13, every command from this folder (`projects/YKK/`). No account, API
key or credential is needed anywhere in this project.

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.mockdata          # stand-in data, 1 second
.venv/bin/streamlit run app.py            # the dashboard, http://localhost:8501
```

This opens the real dashboard on **stand-in data**, which is why it shows a red
`SYNTHETIC DATA` banner. It proves the code runs; it is not our result.

**To reproduce the real numbers** — about 20 minutes, 9.4 GB downloaded from
Seoul Open Data Plaza, 10 GB free disk needed:

```bash
.venv/bin/python -m src.data              # rentals, ~15 min, 54 monthly files
.venv/bin/python -m src.features          # + weather and holidays -> daily.csv
.venv/bin/python -m src.stations          # + station -> district, for H4
.venv/bin/python -m src.model             # the 14-day forecast
.venv/bin/python -m src.evaluate          # reports/metrics.csv — the H1 answer
.venv/bin/streamlit run app.py            # same dashboard, no banner
```

`src.data` is resumable: run it again and completed files are skipped. The
remaining commands (`src.realism`, `src.segments`, `src.quality`, `src.figures`)
are listed in [DEVELOPMENT.md](DEVELOPMENT.md) with what each one writes.

**Why the data are not in the repository.** They are 9.4 GB and belong to
Seoul; every reader re-downloads them from the source, and `data/` is
git-ignored. Every result we claim is committed as a CSV under `reports/`, so
nothing below has to be taken on trust.

## Where to look

| To see | Open |
| --- | --- |
| The full report — question, data, method, results, limitations, implications, ethics, governance | [`reports/report.md`](reports/report.md) |
| The headline numbers exactly as the code produced them | [`reports/metrics.csv`](reports/metrics.csv) |
| Purpose, limits, owner, refresh schedule, when to stop trusting it | [`reports/model_card.md`](reports/model_card.md) |
| What we found wrong in the data and what we did about it | [`reports/data_quality.md`](reports/data_quality.md) |
| The two report figures | [`reports/figures/`](reports/figures/) |
| **The demo video** (95 s, no sound, captioned) | [`reports/demo.mp4`](reports/demo.mp4) |
| The demo, live | `streamlit run app.py` — three tabs: the 14-day plan, a what-if on the weather, a replay of a past fortnight against what happened |
| Who did what | "Contributions" below, generated from the issues and the git history |
| How the work was split and tracked | [ROADMAP.md](ROADMAP.md) and the 33 GitHub issues |
| The interfaces between the three roles | [CONTRACTS.md](CONTRACTS.md) |

## Results

Test year: the 365 days from 1 July 2025, never shuffled, never used for
tuning. Training: the 1,277 days before it.

| Model | Uses weather | MAE, rentals/day | vs B1 |
| --- | --- | --- | --- |
| B1 same weekday and month | no | 21,226 | — |
| B2 same day last week | no | 34,867 | −64.3% |
| Ridge | yes | 20,742 | +2.3% |
| **Gradient boosting** | yes | **16,725** | **+21.2%** |

| | Result |
| --- | --- |
| **H1** weather beats the baselines | **supported**, +21.2% against B1 |
| **H2** temperature and rain carry the gain | **supported**: removing rain costs +6.3%, temperature +10.9%, both +33.2% |
| **H3** the effect differs by rider group | **supported**: +51% for the 40s, +10.9% for the 20s, −35% for `other` pass types |
| **H4** it transfers to unseen districts | **supported**: beats the district's own baseline in **22 of 25** |

On the decision itself — picking days out of a fortnight — the model finds
**68%** of the truly quietest days and **73%** of the busiest, against **36%**
and **39%** for B1. Its 80% interval covers 84% of days, calibrated on a
validation year held out of training.

**Three limitations we measured and did not hide.** The model beats B1 for
about four days of the fourteen, not all of them; it predicts about 14k
rentals/day too high, which is 28% of its error; and the flag thresholds track
the season more than the fortnight. All three are in
[`reports/report.md`](reports/report.md) section 5, with the numbers behind them.

## Data and licensing

| Source | What we take | Licence |
| --- | --- | --- |
| Seoul Open Data Plaza — Ddareungi daily usage ([OA-15246](https://data.seoul.go.kr/dataList/OA-15246/F/1/datasetView.do)) | rentals by day, 2022-01-01 to 2026-06-30 | KOGL type 1 |
| Seoul Open Data Plaza — station list ([OA-13252](https://data.seoul.go.kr/dataList/OA-13252/F/1/datasetView.do)) | district and position of each station, 10 snapshots, for H4 | no restriction on use (이용허락범위 제한 없음) |
| Seoul Open Data Plaza — monthly usage ([OA-15248](https://data.seoul.go.kr/dataList/OA-15248/F/1/datasetView.do)) | monthly totals, only to cross-check ours | no restriction on use (이용허락범위 제한 없음) |
| Open-Meteo archive, forecast and previous-runs | daily weather for Seoul, the next 14 days, and genuinely archived past forecast runs | CC BY 4.0, non-commercial |
| [`holidays`](https://pypi.org/project/holidays/) Python package | Korean public holidays, lunar and substitute ones included | MIT |

**What we actually got.** 54 monthly CSV files, January 2022 to June 2026,
9.4 GB, summed to **1,642 days with no missing and no duplicate date**, 185.1 M
rentals. Open-Meteo returns the same 1,642 days with no gap. 87 days are public
holidays.

**Data quality.** `python -m src.quality --crosscheck` reruns every check and
writes [`reports/data_quality.md`](reports/data_quality.md). **No day is
removed.** The three findings that matter: the 2025-02 source file is cut at
Excel's 1,048,575-row limit and loses half of 28 February, patched from Seoul's
published monthly total; January–March 2022 run 19–30% below later years, the
Omicron tail, kept in training and never in the test year; and about a third of
rows from July 2022 look like duplicates but are not — summing them reproduces
Seoul's own monthly totals within 0.013% in all 54 months.

**Privacy.** Aggregated daily counts only. No trip, rider, card or location
trace is read or stored, so no person can be identified.

## Feedback reflection

_One row per improvement asked for in the 25–27 November meeting, with its
status._

| Asked | What we did | Status |
| --- | --- | --- |
| | | |

## Contributions

<!-- contributions:begin -->
_Generated by `python scripts/contributions.py --write` on 2026-12-18 from the GitHub issues and the git history of every branch. Commit and line counts are context, not a measure of contribution: the work is the issues closed._

| Member | Role | Owns | Issues closed (v1 / v2) | Commits | Lines + / − |
| --- | --- | --- | --- | --- | --- |
| Gauthier Fagot (@gauthierfagot) | A | data download and cleaning, weather join -> `daily.csv` | 5/5 / 4/4 | 8 | 988 / 94 |
| Leo Barbier (@laiheau) | B | baselines, models, interval, flags, evaluation -> `forecast.csv`, `metrics.csv` | 7/7 / 5/5 | 18 | 2266 / 147 |
| Thomas Ly Bingler (@terra894) | C | dashboard, figures, README, report, video, slides | 7/7 / 3/5 | 2 | 1162 / 54 |

Issues closed:

- **Gauthier Fagot**: #1 A1 · Download the Ddareungi daily usage files, #2 A2 · Clean the rentals to one row per day, #3 A3 · Fetch Open-Meteo archive and 16-day forecast, #4 A4 · Join weather and emit `daily.csv` — the handoff, #5 A5 · Fill the data-and-licensing table in the README, #6 A6 · Real holiday calendar, lunar holidays included, #7 A7 · Station → district mapping, #8 A8 · Rentals split by age group and pass type, #9 A9 · Data-quality checks.
- **Leo Barbier**: #10 B1 · The two baselines, #11 B2 · Time split and MAE, #12 B3 · Ridge model, #13 B4 · Gradient boosting, #14 B5 · 80% prediction interval, #15 B6 · Flag days and write `forecast.csv` — the handoff to C, #16 B7 · The H1 result table, #17 B8 · Ablation for H2, #18 B9 · Decision-matched metrics, #19 B10 · Where it fails, #20 B11 · Forecast-weather realism, #21 B12 · H3 and H4.
- **Thomas Ly Bingler**: #22 C1 · Take over the dashboard, #23 C2 · README run instructions stay true, #24 C3 · Feedback-reflection table, #25 C4 · Contributions record, #26 C5 · Report skeleton, #27 C6 · The two report figures, #28 C7 · The course-concept link, #29 C8 · What-if weather control, #30 C9 · Replay a past window, #31 C10 · Model card.

Other authors in the history (course staff scaffolding, not team work): junglecture.
<!-- contributions:end -->

## Repository map

```
projects/YKK/
├── README.md             this file
├── DEVELOPMENT.md        how the pipeline works, step by step
├── CONTRACTS.md          the two CSV schemas the three roles hand over
├── ROADMAP.md            the plan, each task linked to its GitHub issue
├── requirements.txt      pinned dependencies
├── app.py                the dashboard (role C)
├── src/
│   ├── config.py         shared paths, thresholds, column lists
│   ├── data.py           download and clean the rentals         (role A)
│   ├── features.py       join weather and holidays -> daily.csv (role A)
│   ├── stations.py       station -> district, for H4            (role A)
│   ├── quality.py        the data-quality checks                (role A)
│   ├── baselines.py      B1 and B2                              (role B)
│   ├── model.py          ridge, boosting, interval, flags       (role B)
│   ├── evaluate.py       the protocol and every metric          (role B)
│   ├── realism.py        archived-forecast degradation          (role B)
│   ├── segments.py       H3 by rider group, H4 by district      (role B)
│   ├── scenario.py       what-if and replay for the dashboard   (role C)
│   ├── figures.py        every report figure                    (role C)
│   └── mockdata.py       stand-in data so no role waits
├── reports/              report, model card, metrics, figures
└── scripts/              contributions record generator
```

## AI use

Claude Code was used for repository scaffolding, code review and drafting.
Every generated file was read and tested by its owner before it was merged, and
every number in this repository comes from code we ran.
