# Roadmap

Submission **14 December 2026**. Code freeze **12 December**.

Two versions. **v1 is the whole submission in its simplest honest form** — if
only v1 exists on the 14th, we submit v1 and every rubric line has an answer.
v2 is depth, and nothing in v2 is a prerequisite for anything in v1.

| | | Target |
| --- | --- | --- |
| **v0** | scaffold, contracts, mock data | done, 6 Dec |
| **v1** | the core: H1 answered, calendar runs, report written | **10 Dec** |
| **v2** | details and options | 12 Dec |
| | report, figures, video, slides | 13 Dec |
| | submit | 14 Dec |

Each task below is one GitHub issue (linked), labelled `role:A` / `role:B` /
`role:C` and `v1` / `v2`. The id (A1, B3, …) is the issue title prefix and
appears in the `NotImplementedError` of the function it belongs to.

---

## v1 — the core

### Role A — Gauthier · data and pipeline
*Rubric: data quality (10). The only role on the critical path for real data.*

- **A1** ([#1](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/1)) Download the Ddareungi daily usage files into `data/raw/`. Seoul Open
  Data Plaza serves the file list over AJAX (`fileDownList`), not in the page
  HTML — that is what blocked us in November. **Decide by 8 Dec:** if it is
  still blocked, switch to plan B (UCI hourly, aggregated to days) and move on.
- **A2** ([#2](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/2)) `load_rentals` + `to_daily`: one row per calendar day, no gaps, Korean
  headers translated. Output `data/processed/daily_raw.csv`.
- **A3** ([#3](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/3)) `fetch_weather_archive` and `fetch_weather_forecast` from Open-Meteo,
  cached in `data/raw/`. Both endpoints verified reachable on 6 Dec.
- **A4** ([#4](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/4)) `is_holiday` + `build`: join, derive `weekday` / `month`, output
  `data/processed/daily.csv` matching `CONTRACTS.md`. **This is the handoff.**
- **A5** ([#5](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/5)) Fill the data-and-licensing table in the README with what you actually
  downloaded: row counts, date range, columns dropped, known gaps.

### Role B — Leo · models and evaluation
*Rubric: implementation (20) + experimental evaluation (15). The heaviest role.*

- **B1** ([#10](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/10)) `b1_same_weekday_month` and `b2_same_day_last_week`. Do these first —
  they are what H1 is measured against.
- **B2** ([#11](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/11)) `time_split` (last 12 months, no shuffle) and `mae`. The protocol
  before the models, so no result is ever computed the wrong way.
- **B3** ([#12](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/12)) `fit_ridge` + `predict`: StandardScaler and RidgeCV, weekday and month
  one-hot.
- **B4** ([#13](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/13)) `fit_boosting`: `HistGradientBoostingRegressor`. No new dependency.
- **B5** ([#14](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/14)) `interval`: 80% bounds from validation residual quantiles.
- **B6** ([#15](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/15)) `flag_days` + `src/model.py:main` → `data/processed/forecast.csv`.
  **This is the handoff to C.**
- **B7** ([#16](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/16)) `src/evaluate.py:main` → `reports/metrics.csv`: MAE of B1, B2, ridge
  and boosting on the test year. This table is the answer to H1.

### Role C — Thomas · product, documentation, submission
*Rubric: documentation and presentation (5) + collaboration (10) + feedback
reflection (10), plus the demo video. 25 points of non-code work.*

- **C1** ([#22](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/22)) Take over `app.py`: check the calendar renders, the colours read at a
  glance, and the synthetic-data warning shows. The skeleton already runs on
  the mock forecast.
- **C2** ([#23](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/23)) README: keep the run instructions true as A and B land. A grader must
  reproduce us from this file alone.
- **C3** ([#24](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/24)) Feedback-reflection table in the README — one row per improvement the
  instructor asked for on 25–27 November, with its status. **Ask Gauthier and
  Leo for their notes on 7 Dec; this is 10 points and nobody wrote it down.**
- **C4** ([#25](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/25)) Contributions record: roles, issue assignments, git history.
- **C5** ([#26](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/26)) Report skeleton with every rubric section as a heading: question, data,
  method, results, limitations, implications, ethics, governance. Write the
  sections that do not need results now.
- **C6** ([#27](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/27)) `src/figures.py`: demand-vs-temperature scatter, MAE comparison bar.
  Build them against mock data, rerun on real data when B7 lands.
- **C7** ([#28](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/28)) The course-concept link, one paragraph in the report: the calendar
  *recommends* a crew-deployment plan — user need → system decision → user
  outcome. Course relevance is 15 points and the proposal does not claim them.

---

## v2 — details and options

Take these in order. Stop when 12 December arrives.

### Role A
- **A6** ([#6](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/6)) Real holiday calendar including the lunar holidays (Seollal, Chuseok).
- **A7** ([#7](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/7)) Station → district mapping from the station list, for H4.
- **A8** ([#8](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/8)) Rentals split by age group and pass type, for H3.
- **A9** ([#9](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/9)) Data-quality checks: duplicate dates, zero-rental days, the COVID years.

### Role B
- **B8** ([#17](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/17)) Ablation for **H2**: drop temperature, drop rain, drop both; plus
  permutation importance.
- **B9** ([#18](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/18)) `interval_coverage` and `extreme_day_hit_rate` — the metric that
  matches the decision, not just average error. Rank correlation per 14-day
  window.
- **B10** ([#19](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/19)) `errors_by_condition`: MAE by rain, freezing, heat, holiday. Where it
  fails.
- **B11** ([#20](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/20)) Forecast-weather realism: refit on observed weather, predict with
  noise added to simulate a real 14-day forecast. Report it as an upper bound.
- **B12** ([#21](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/21)) **H3** (needs A8) and **H4** (needs A7), in that order. Drop both
  without apology if 12 December arrives first — the proposal lists them as
  secondary.

### Role C
- **C8** ([#29](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/29)) What-if weather control in the dashboard: a temperature and rain slider
  that re-flags the days.
- **C9** ([#30](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/30)) Replay a past two-week window against what actually happened.
- **C10** ([#31](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/31)) Model card: purpose, data, limits, owner, refresh schedule.
- **C11** ([#32](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/32)) Demo video: the calendar, the what-if, the backtest, the repository.
- **C12** ([#33](https://github.com/laiheau/CAU-Business-Intelligence-2026/issues/33)) Final slides.

---

## Dependencies

Only three, and the mock data removes all of them for v1 development:

```
A4 ──> B6 ──> C1        (removed by data/mock/)
A7 ──> B12
A8 ──> B12
```

Everything else can be worked on simultaneously from 6 December.
