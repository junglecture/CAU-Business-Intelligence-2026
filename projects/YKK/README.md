# Planning maintenance and rebalancing days

**Forecasting Seoul public-bike demand from weather**

Business Intelligence — Fall 2026 · Chung-Ang University · Prof. Jason J. Jung
Team YKK — Gauthier Fagot · Leo Barbier · Thomas Ly Bingler

---

## The project

A Seoul public-bike operator schedules crews two weeks ahead. **Maintenance**
takes bikes out of service, so it belongs on quiet days; **rebalancing** moves
bikes between empty and full stations, so it is needed most on busy days.
Getting it wrong costs either available bikes or paid hours.

The planner already knows the season and the weekday — *"a Tuesday in December
is usually quiet"*. What they cannot see two weeks out is the weather.

> **Our question.** Does a weather model forecast daily Ddareungi rentals
> better than the same-weekday, same-month average of past years?
>
> **Our answer. Yes, by 21.2%** — for about the first four days of the
> fortnight.

**What we built.** A 14-day calendar. Each day carries an index (100 = a
typical day of the past year), an 80% interval and a flag — `MAINTAIN`,
`NORMAL` or `REINFORCE`. The tool ranks the days; the planner decides. A
**what-if** re-runs the model on different weather, and a **replay** scores a
past fortnight against what actually happened.

**▶ [Watch the 95-second demo](reports/demo.mp4)** · the full write-up is
[`reports/report.md`](reports/report.md)

### What we found

On the 365 days from 1 July 2025, held out of training and never used for tuning.

| Model | Uses weather | Error, rentals/day | vs baseline |
| --- | --- | --- | --- |
| B1 same weekday and month | no | 21,226 | — |
| B2 same day last week | no | 34,867 | −64.3% |
| Ridge | yes | 20,742 | +2.3% |
| **Gradient boosting** | yes | **16,725** | **+21.2%** |

| | |
| --- | --- |
| **H1** weather beats the baselines | **supported** — 21.2% less error |
| **H2** temperature and rain carry it | **supported** — removing both costs +33.2% |
| **H3** the effect differs by rider | **supported** — +51% for the 40s, +11% for the 20s |
| **H4** it transfers to unseen districts | **supported** — beats the local baseline in 22 of 25 |

On the decision itself — picking days out of a fortnight — it finds **68%** of
the truly quietest days and **73%** of the busiest, against **36%** and **39%**
for the baseline.

**Three limits we measured and did not hide:** against real archived weather
forecasts the gain lasts about four days, not fourteen; the model predicts
roughly 14k rentals/day too high, 28% of its error; and the flag thresholds
track the season more than the fortnight. All three are in
[section 5 of the report](reports/report.md).

---

## How to run it

Python 3.13, everything from this folder (`projects/YKK/`). No account, API key
or credential is needed anywhere in this project.

**1. Install.**

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**2. See the dashboard straight away**, on stand-in data (one second, no
download). It shows a red `SYNTHETIC DATA` banner, because these are not our
results — it is there to prove the code runs.

```bash
.venv/bin/python -m src.mockdata
.venv/bin/streamlit run app.py            # http://localhost:8501
```

**3. Reproduce the real numbers.** About 20 minutes, 9.4 GB downloaded from
Seoul Open Data Plaza, 10 GB of free disk. `src.data` is resumable — run it
again and finished files are skipped.

```bash
.venv/bin/python -m src.data              # the rentals, ~15 min
.venv/bin/python -m src.features          # + weather and holidays -> daily.csv
.venv/bin/python -m src.stations          # + station -> district, for H4
.venv/bin/python -m src.model             # the 14-day forecast
.venv/bin/python -m src.evaluate          # reports/metrics.csv — the H1 answer
.venv/bin/streamlit run app.py            # the same dashboard, no banner
```

Four more rebuild the rest of the report — `src.realism` (the horizon curve),
`src.segments` (H3 and H4), `src.quality` and `src.figures`.
[DEVELOPMENT.md](DEVELOPMENT.md) says what each one reads and writes.

**Why the data are not in the repository.** They are 9.4 GB and belong to
Seoul, so every reader re-downloads them from the source and `data/` is
git-ignored. Every result we claim is committed as a CSV under `reports/`.

## Where to look

| To see | Open |
| --- | --- |
| The demo video — 95 s, captioned, no sound | [`reports/demo.mp4`](reports/demo.mp4) |
| The final slides — 16 slides, ~10 min, with speaker notes | [`reports/slides.pptx`](reports/slides.pptx) · [PDF](reports/slides.pdf) |
| The full report | [`reports/report.md`](reports/report.md) |
| The headline numbers, as the code produced them | [`reports/metrics.csv`](reports/metrics.csv) |
| Purpose, limits, owner, when to stop trusting it | [`reports/model_card.md`](reports/model_card.md) |
| What we found wrong in the data, and what we did | [`reports/data_quality.md`](reports/data_quality.md) |
| The two report figures | [`reports/figures/`](reports/figures/) |
| Who did what | "Contributions" below |
| How the work was split and tracked | [ROADMAP.md](ROADMAP.md) and the 33 GitHub issues |
| The interfaces between the three roles | [CONTRACTS.md](CONTRACTS.md) |
| How the pipeline works, step by step | [DEVELOPMENT.md](DEVELOPMENT.md) |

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

### Asked in the 25–27 November meeting

_Three improvements were requested. All three are in the running tool, not on a
plan: open the dashboard and you are looking at the changed version._

| Asked | What we changed | Where to check it | Status |
| --- | --- | --- | --- |
| The demand index was unclear — what does `100` mean? | Every day now shows the expected rentals under the index; the page states that `100` is the mean of the last 365 days, and the legend gives both thresholds. | The 14-day plan in the dashboard; `app.py`, the `cell` function and the caption under the title | Done |
| The calendar was hard to read on a projector | Dashboard colours throughout, every flag written as a word and not only a colour — `NORMAL` days had none before — and text contrast measured at 5.3:1 or better on all three flags. | Any calendar view; `COLOUR` and `LABEL` in `app.py` | Done |
| Add a service scenario | One planning morning end to end: user need → system decision → user outcome. | [`reports/report.md`](reports/report.md) §6, and slide 15 of the deck | Done |

The three requests come from the 25–27 November online meeting and were recorded
with their status in our 8 December checkpoint deck. Slide 14 of
[`reports/slides.pptx`](reports/slides.pptx) carries the same three rows.

### Asked of every team in the 1 December review

| Asked | Where it is |
| --- | --- |
| Tie the service to a course concept | Recommendation as shared experience — report §6, deck slide 15 |
| Compare against an existing service or baseline | Two baselines, one of them the planner's own rule — report §3.1 and §4, deck slides 4, 7 and 8 |
| Show the full user journey | Report §6, deck slide 15 |
| State remaining risks and next steps | Report §6.1 (five risks, each with its next step), deck slides 10 and 16 |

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
