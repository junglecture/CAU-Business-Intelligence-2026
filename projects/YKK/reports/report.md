# Planning maintenance and rebalancing days

**Forecasting Seoul public-bike demand from weather**

Business Intelligence — Fall 2026 · Chung-Ang University · Prof. Jason J. Jung

Gauthier Fagot · Leo Barbier · Thomas Ly Bingler

<!--
Report (C5, #26). Every rubric section is a heading. Every number comes from
reports/*.csv, regenerated from the real data on 18 December 2026; nothing
here comes from data/mock/. The commands that reproduce each table are in
reports/model_card.md section 7.
-->

---

## 1. Question

A Seoul public-bike operator plans its crews two weeks ahead. Two kinds of crew
compete for the same days:

- **maintenance** takes bikes out of service, so it belongs on quiet days;
- **rebalancing** moves bikes between empty and full stations, so it is needed
  most on busy days.

A wrong call has a cost on either side. Maintenance on a busy day removes bikes
when riders want them. A missed rebalancing leaves stations empty or full.
Extra crews on a quiet day are paid hours with nothing to do. The planner
therefore needs to know, for each of the next 14 days, whether it will be
quiet, ordinary or busy.

Demand for Ddareungi swings with the season, the weekday and the weather. The
season and the weekday are known in advance, and a planner can already use
them: "a Tuesday in December is usually quiet". What is not known is whether
the weather adds anything to that.

**Research question.** Does a weather model forecast daily Ddareungi rentals
better than the same-weekday, same-month average of past years?

| | Hypothesis | Test | Version |
| --- | --- | --- | --- |
| **H1** | Weather reduces forecast error against both baselines | MAE on the last 12 months | v1 |
| **H2** | Temperature and rain carry the gain | Ablation and permutation importance | v2 |
| **H3** | The effect differs by age group and pass type | One model per rider group | v2, optional |
| **H4** | It holds on districts left out of training | Leave-districts-out test | v2, optional |

H1 is the question. H2 explains it. H3 and H4 are secondary and are reported
only if they were run.

**What the system delivers.** A 14-day calendar of expected rentals with an
80% interval, each day flagged `MAINTAIN`, `NORMAL` or `REINFORCE`. The tool
ranks the days; the planner decides.

## 2. Data

| Source | What we take | Period | Licence |
| --- | --- | --- | --- |
| Seoul Open Data Plaza — Ddareungi daily usage | rentals per day | 2022 – June 2026 | KOGL type 1 |
| Seoul Open Data Plaza — station list | station district and position, for H4 | 10 snapshots, 2021-12 to 2026-06 | no restriction on use |
| Open-Meteo archive | daily weather for Seoul (37.57 N, 126.98 E) | same as rentals | CC BY 4.0, non-commercial |
| Open-Meteo forecast | the next 16 days of weather | rolling | CC BY 4.0, non-commercial |

The weather variables are the daily mean, maximum and minimum temperature,
total precipitation, mean wind speed and mean relative humidity. Calendar
features are the weekday, the month and a Korean public-holiday flag.

The pipeline reduces everything to **one row per calendar day** with no gaps
(`data/processed/daily.csv`, schema in `CONTRACTS.md`). Daily rather than
hourly, because crews are planned by the day; and city-wide rather than per
station, because the decision is how many crews to send, not where.

Nothing is redistributed: `data/` is not in the repository and every reader
re-downloads from source with `python -m src.data` and `python -m src.features`.

**What we actually downloaded.** The Seoul download was not blocked: 54 monthly
CSV files, one per month from January 2022 to June 2026, 9.4 GB in all. Each
row is one station × day × pass type × gender × age group. We keep the date,
station, pass type, age group and rental count (`대여일자`, `대여소번호`,
`대여구분코드`, `연령대(코드)`, `이용건수`) and drop gender, calories, CO₂,
distance and duration. Summed by day this gives **1,642 days with no missing
and no duplicate date**, 185.1 M rentals, 113 k a day on average (min 482, max
211 k). The files are CP949-encoded with `\N` for missing values, and the
headers and pass-type labels changed over the years (`연령대코드` vs `연령대`,
`정기` → `정기권`); `src/data.py` maps every variant. Open-Meteo returns the
same 1,642 days with no gap. 87 days are public holidays. No plan B was needed,
so the UCI fallback is not used anywhere in this report.

**Data quality (A9).** `python -m src.quality --crosscheck` reruns every check
and writes [`data_quality.md`](data_quality.md). **No day is removed.** The
three findings that matter for the results:

- **One source file is cut at Excel's row limit.** The 2025-02 file has exactly
  1,048,575 rows and loses the second half of 28 February (47,155 rentals). The
  daily total for that date is patched from Seoul's published monthly total;
  its pass, age and district splits stay partial and are excluded from H3.
- **Early 2022 is a COVID tail.** January to March 2022 run at 70–81% of the
  same months in 2023–2025 (Omicron; distancing lifted on 18 April 2022).
  Kept: three months of training data, never in the test year.
- **Duplicate-looking rows are not duplicates.** From July 2022 about a third of
  rows share date, station, pass, gender and age — the files split each group
  by a column Seoul does not publish. Summing them reproduces Seoul's own
  monthly totals (OA-15248) within 0.013% in all 54 months, so they are summed,
  not dropped.

Zero-rental days: none. Very low days: 7 under 10,000 rentals, the lowest 482
on 2022-08-09, the record Seoul flood, when service was suspended. They are
real demand on bad-weather days — exactly what the model must learn — and they
stay in.

## 3. Method

### 3.1 Baselines

A weather model is only useful if it beats what a planner can already do
without one. Two baselines, neither of which sees the weather:

- **B1 — same weekday and month, past years.** The mean of rentals on, say,
  every Tuesday in December in the training years. This is seasonality and the
  weekly cycle, and is the baseline H1 names.
- **B2 — the same day last week.** The rentals seven days earlier. Over a
  14-day horizon the second week has no observed value seven days back, so the
  most recent observed day of the form *date − 7k* is reused. Forecasts are
  never fed back into the baseline.

### 3.2 Models

Both models receive the six weather variables, the weekday, the month and the
holiday flag.

- **Regularized linear model.** Ridge regression. Weather variables are
  standardized; weekday and month are one-hot encoded so the model does not
  read them as magnitudes. The penalty is chosen by cross-validation inside
  the training years only (`RidgeCV`, 13 values from 10⁻³ to 10³).
- **Gradient boosting.** scikit-learn's `HistGradientBoostingRegressor`
  (400 iterations, learning rate 0.05, at least 10 days per leaf), with
  weekday and month declared as categorical. It can learn non-linear effects
  such as demand rising with temperature and falling again in the heat.

### 3.3 Evaluation protocol

- **Time split.** The last 12 months are the test set. Everything before is
  training. The data are never shuffled: shuffling would let the model see
  next week when predicting this week.
- **Nothing is tuned on the test year.** Hyper-parameters are fixed or chosen
  inside the training years.
- **Metric for H1: mean absolute error (MAE)** in rentals per day, for B1, B2,
  ridge and boosting on the same test days. MAE is in the unit the planner
  thinks in, and is not dominated by a few extreme days.
- **Decision-matched metrics (v2).** Average error is not the decision. We
  also measure: the share of days flagged as quietest or busiest 20% that
  really were — precision@K, with K the extreme fifth of each 14-day
  window; whether the 80% interval covers 80% of actual days; and the rank
  correlation of days within each window, since the planner orders days
  rather than reading levels.
- **Where it fails (v2).** MAE split by rain, freezing days, heat and
  holidays.

### 3.4 From prediction to calendar

1. The model with the lower test-year MAE is refitted on all the data.
2. It predicts the next 14 days from the Open-Meteo forecast weather.
3. **80% interval.** On a validation year held out of training — not on the
   test year — each actual is divided by its prediction; the 10th and 90th
   percentiles of these ratios scale each new prediction into a lower and an
   upper bound. Calibrating on the test year would make the coverage figure of
   section 4 a restatement of its own fit. A ratio rather than a fixed
   number of rentals, because errors grow with demand: a fixed band wide
   enough for a summer day would be absurd on a winter one.
4. **Demand index.** `100 × predicted / typical`, where *typical* is the mean
   daily rentals over the last 365 days. 100 is an ordinary day of the past
   year.
5. **Flags.** Index below 85: `MAINTAIN`. Above 115: `REINFORCE`. Otherwise
   `NORMAL`. The thresholds are a starting point for the planner, not a
   finding of this study.

The calendar is a Streamlit dashboard (`app.py`), described in section 6.
Two more views use the same model and the same flag rule, never a second one
(`src/scenario.py`): a **what-if** that shifts the temperature and adds rain on
chosen days and re-flags them, and a **replay** that predicts a past fortnight
of the test year with a model trained only on the years before it, and sets
each predicted flag beside the real one.

## 4. Results

Every number in this section comes from `reports/metrics.csv`, regenerated from
the real data by `python -m src.evaluate` on 18 December 2026. No number here
comes from `data/mock/`.

| Model | Uses weather | Test-year MAE (rentals/day) | vs best baseline |
| --- | --- | --- | --- |
| B1 same weekday and month | no | 21,226 | — |
| B2 same day last week | no | 34,867 | −64.3% |
| Ridge | yes | 20,742 | +2.3% |
| **Gradient boosting** | yes | **16,725** | **+21.2%** |

Test year: 1 July 2025 to 30 June 2026 (365 days). Training: 1,277 days,
1 January 2022 to 30 June 2025. B1 is the better of the two baselines and is
what the percentages compare against.

![Rentals against temperature, coloured by rain](figures/demand_vs_temperature.png)

*Figure 1 — why weather should matter. Each point is one day: rentals against
mean temperature, rainy days in orange. Demand rises with temperature, falls
back in the heat, and rain pushes a day down at any temperature.*

![Test-year MAE by model](figures/mae_comparison.png)

*Figure 2 — the H1 answer. Mean absolute error on the same 365 test days.
Grey bars see no weather, blue bars do.*

**H1 — supported.** Gradient boosting cuts the error by 21.2% against the best
baseline, 16,725 rentals a day against B1's 21,226, on a test year it never
saw. Ridge beats B1 by only 2.3%, so the gain needs a non-linear model: the
effect of temperature reverses in the heat, and a straight line cannot hold
both ends.

**H2 — supported; temperature carries more than rain.** Each row refits the
model without a feature block and re-measures the same test days.

| Features removed | MAE | Worse than full |
| --- | --- | --- |
| none (full model) | 16,725 | — |
| rain | 17,772 | +6.3% |
| temperature (mean, max, min) | 18,547 | +10.9% |
| temperature and rain | 22,273 | +33.2% |
| all weather (calendar only) | 21,149 | +26.5% |

Permutation importance on the test year agrees, in rentals of MAE added when
one column is shuffled: `temp_max` 22,281, `precip_mm` 8,366, `weekday` 5,020,
`humidity` 1,170, `is_holiday` 1,113, `wind_mean` 367, `temp_min` 110,
`temp_mean` −399, `month` −76. The negative values are not a paradox: the three
temperature columns are nearly collinear, so shuffling one leaves the other two
to carry it, and `month` is redundant once temperature is present.

Two checks on the protocol are worth stating. First, **calendar-only scores
21,149 against B1's 21,226, a difference of 0.4%** — a model given only the
weekday, month and holiday flag lands on the baseline, which is what it should
do, and confirms the gain comes from weather rather than from the fitting
machinery. Second, **removing temperature and rain is worse (+33.2%) than
removing all weather (+26.5%)**, even though it keeps more features: with
temperature and rain gone, wind and humidity are left to stand in for them and
actively mislead the model.

**Decision-matched metrics — the gap is wider than MAE suggests.** The planner
does not read levels, it picks days out of a fortnight, so we measure that
directly: the share of the truly quietest and busiest 20% of days in each
14-day window that the model also flags, and the rank correlation of the days
inside the window.

| | Quietest days found | Busiest days found | Median rank correlation |
| --- | --- | --- | --- |
| B1 same weekday and month | 36% | 39% | 0.45 |
| B2 same day last week | 13% | 10% | 0.19 |
| Ridge | 65% | 59% | 0.86 |
| **Gradient boosting** | **68%** | **73%** | **0.86** |

Boosting roughly doubles B1 on the decision itself, a wider margin than the 21%
on MAE, and its rank correlation is above 0.5 in **every** 14-day window of the
test year, against 42% of windows for B1. The same metrics measured over the
whole year instead of per fortnight are higher for every model (boosting 84% /
78%), which is why they are reported per window: a year-long ranking is mostly
seasonality, and seasonality is what the planner already has.

**The 80% interval covers 84% of test days**, slightly conservative, and
averages 38% of the prediction in width. Its misses are not symmetric: 10.7% of
days fall below the lower bound and 5.8% above the upper. It is calibrated on a
validation year (1 July 2024 to 30 June 2025) carved out of the training data,
not on the test year, so the coverage figure is an honest out-of-sample number
rather than a restatement of its own fit.

**Where it fails.** MAE and signed bias by condition, on the test year. A
negative bias means the model predicted more rentals than happened.

| | Days | MAE | Bias | Mean rentals |
| --- | --- | --- | --- | --- |
| dry | 190 | 14,326 | −13,042 | 105,888 |
| rain 0–5 mm | 118 | 17,498 | −15,213 | 112,164 |
| rain 5–20 mm | 34 | 19,669 | −13,280 | 83,879 |
| rain > 20 mm | 23 | 28,226 | −16,014 | 61,732 |
| below 0 °C | 55 | 6,193 | +97 | 52,905 |
| 0–10 °C | 94 | 13,900 | −12,778 | 87,066 |
| 10–20 °C | 79 | 23,001 | −20,609 | 120,369 |
| 20–28 °C | 117 | 19,575 | −16,402 | 125,402 |
| above 28 °C | 20 | 17,500 | −17,500 | 117,533 |
| public holiday | 20 | 21,219 | −20,887 | 77,425 |
| workday | 345 | 16,464 | −13,551 | 104,572 |

Heavy rain is the worst case, at nearly double the dry-day error, and the ten
worst days of the year are all large overpredictions, every one of them with
rain. Freezing days are the most accurate, because there is little demand left
to get wrong. Holidays cost about 29% more error than workdays.

The bias column exposes something the MAE table hides: **the model is too high
in every condition except freezing days.** It predicts the test year 13,953
rentals a day too high on average, and removing that one constant drops MAE
from 16,725 to 11,991 — so **28% of the reported error is a single level
offset, not a weather mistake.** The cause is structural: ridership peaked near
123 k a day in 2023 and the test year averages 99 k, and the model has no trend
feature. Refitting on only the last 12 months of training data gives MAE
**13,070**, and on the last 24 months 15,221. We report this rather than adopt
it — see section 5.

**Forecast-weather realism — the result that most changes how the tool should be
used.** Everything above uses the weather that actually happened. We re-ran the
test year using Open-Meteo's *archived forecasts*, that is, the weather that was
genuinely predicted for each day a given number of days in advance, rather than
noise added to the truth as the plan originally proposed.

| Horizon | MAE | Worse than observed weather |
| --- | --- | --- |
| observed (upper bound) | 16,725 | — |
| 1 day ahead | 17,954 | +7.4% |
| 2 days | 18,295 | +9.4% |
| 3 days | 20,368 | +21.8% |
| 4 days | 20,771 | +24.2% |
| 5 days | 23,219 | +38.8% |
| 6 days | 22,738 | +36.0% |
| 7 days | 23,980 | +43.4% |

**The weather model crosses B1 between day 4 and day 5.** At a 1-day horizon it
keeps most of its advantage; by day 7 it is worse than simply averaging the same
weekday in the same month. Open-Meteo does not archive forecasts beyond 7 days,
so days 8 to 14 cannot be measured and are only extrapolated in
`reports/realism.csv`, clearly labelled as such. The honest reading: **the
14-day calendar is a weather forecast for roughly its first week and
seasonality after that.** Section 5 and the dashboard say so.

**H3 — supported, and it tells us who the model serves worst.** One model per
rider group, each against its own B1 baseline, 1,642 days.

| Group | Mean rentals/day | B1 MAE | Model MAE | Gain |
| --- | --- | --- | --- | --- |
| season pass | 92,775 | 17,152 | 13,778 | +19.7% |
| day pass | 18,634 | 4,926 | 3,107 | +36.9% |
| day pass, guest | 1,008 | 296 | 203 | +31.5% |
| other pass | 295 | 198 | 269 | **−35.4%** |
| under 20 | 6,891 | 1,421 | 1,251 | +12.0% |
| 20s | 34,460 | 11,446 | 10,195 | +10.9% |
| 30s | 28,762 | 6,020 | 2,993 | +50.3% |
| 40s | 17,554 | 4,105 | 1,998 | +51.3% |
| 50s | 11,947 | 2,798 | 1,365 | +51.2% |
| 60s | 4,041 | 1,269 | 786 | +38.0% |
| 70 and over | 671 | 346 | 262 | +24.2% |
| age unknown | 8,385 | 4,033 | 3,637 | +9.8% |

The effect is not uniform, which is what H3 claimed. Weather helps most for the
30s to 50s (+50%) and least for the 20s (+10.9%) — the largest single age group
and the one whose riding is least explained by weather. The one segment where
weather actively hurts is `other` pass types, 0.3% of rentals and a category
whose definition changed mid-period. Pass type and age are modelled separately,
not as the 32-cell cross, which would put too few rentals in most cells.

**H4 — supported; it transfers to 22 of 25 districts.** For each district we
train on the other 24 districts' combined total, scale the prediction by that
district's share of the network during the training period, and compare with
the district's own B1 baseline.

A model that has never seen a district beats that district's own baseline in
**22 of 25**, by up to 47.5% (Gangnam). The three where it does not — Gwanak
(−1.4%), Seongbuk (−1.6%) and Gangbuk (−2.3%) — lose by under 3%, so the honest
statement is that it transfers or draws everywhere, never clearly fails. The
gain is largest in the busiest districts (Yeongdeungpo, 8.5% of the network,
+44.5%), which is where a city-wide model has the most signal to lend. Full
table in `reports/h4_by_district.csv`.

## 5. Limitations

- **The test uses observed weather; the calendar uses forecast weather.** The
  models are trained and tested on the weather that actually happened, but
  the planner gets a forecast, which is less accurate the further ahead it
  looks — and at 14 days, much less. The H1 result is therefore an upper
  bound on what weather adds in use. Section 4 measures that gap against
  Open-Meteo's genuinely archived past forecasts (B11), rather than by adding
  noise to the truth as the proposal planned, and the result is severe enough
  that it has its own bullet below.
- **Rentals are not demand.** We observe trips that happened. A rider who
  found an empty station is not counted, so on busy days the true demand is
  higher than the label, and the model learns that ceiling.
- **The baselines are deliberately simple.** Beating them shows that weather
  adds information over the calendar, not that our models are the best
  possible forecaster.
- **The flag thresholds are not optimized.** 85 and 115 were set by
  judgement. We have no data on crew costs, so we cannot choose them by the
  cost of a wrong call.
- **One city, no events.** Festivals, strikes, marathons or a new metro line
  are not in the features; the model will miss them.
- **Structural change.** The network kept growing and COVID changed habits in
  2020–2022. Training on 2022 onwards and testing on the most recent year
  limits this, but a model fitted on the past assumes the past still holds.
- **A city-wide total hides the stations.** A normal day for the city can
  still be a bad day for one district.

What the results added to this list:

- **The second week is not a weather forecast.** Measured against archived
  Open-Meteo forecasts, the model crosses B1 between day 4 and day 5 and is
  worse than B1 by day 7 (section 4). Beyond day 7 nothing is archived, so we
  cannot measure it at all. The 14-day calendar is therefore honest for about
  its first week; after that it is seasonality with a weather-shaped wrapper.
  This is the single most important limitation in this report, and it was
  invisible until we stopped simulating forecast error and fetched real past
  forecasts instead.
- **The model sits about 14 k rentals a day too high.** Ridership peaked near
  123 k a day in 2023, the test year averages 99 k, and the model has no trend
  feature, so it overpredicts in every condition except freezing days. 28% of
  the reported MAE is that single level offset, and refitting on the last 12
  months alone would cut MAE from 16,725 to 13,070. **We did not adopt that
  change.** It was measured two days before submission, it would move the H1
  headline and every figure with it, and a model trained on 12 months cannot
  be validated on a 12-month test year by the protocol of section 3.3. It is
  reported as a known, quantified defect with a known fix, which is more
  useful than a better number we could not defend.
- **Heavy rain is the worst case.** Above 20 mm the error is 28,226 against
  14,326 on dry days, and the ten worst days of the year are all large
  overpredictions on rainy days. Open-Meteo is a gridded reanalysis sampled at
  one point for the whole city, so a local downpour is smoothed and the model
  is told the day was milder than it was.
- **Holidays cost 29% more error** than workdays (21,219 against 16,464), on
  only 20 test-year days. A holiday flag says a day is special but not how
  people will use it.
- **Weather helps the 20s least** (+10.9%), and they are the largest age group
  at 34 k rentals a day. For `other` pass types weather makes things worse
  (−35.4%), on 0.3% of rentals in a category Seoul renamed mid-period. A
  city-wide gain is not an even gain across riders.
- **Three districts are not improved.** Gwanak, Seongbuk and Gangbuk lose to
  their own baseline by under 3% (section 4, H4).
- **The flags read the season more than the fortnight.** The index compares a
  day with the mean of the last 365 days, so a whole winter sits below 85 and a
  whole summer above 115: across the test year **75.6% of days fall outside the
  `NORMAL` band**, with January averaging an index of 50 and June 131. In
  late December every one of the next fourteen days is flagged `MAINTAIN` or
  `NORMAL`, which is true but tells the planner little about *which* of those
  days to choose. The ranking inside the fortnight carries the information
  (section 4), and the dashboard shows the index on every day, so the planner
  can still order them; but the flag alone, with these thresholds, is close to
  a seasonal thermometer. The one-line fix — score each day against the mean of
  its own fortnight rather than the year — changes the contract between roles B
  and C and was not made this close to submission.

## 6. Implications

**For the planner.** The dashboard replaces "a Tuesday in December is usually
quiet" with a ranked fortnight: which two or three days are the best for
maintenance, which ones need extra rebalancing, and how sure the forecast is
about each. The 80% interval matters as much as the number: a day whose
interval crosses a threshold is a day to keep flexible.

**The gain, in the planner's terms.** Out of the quietest fifth of days in a
fortnight — the days maintenance should go on — the calendar finds 68%, where
planning from the same weekday and month finds 36%. For the busiest days, the
ones needing extra rebalancing, it finds 73% against 39%. Roughly, for a
fortnight with three good maintenance days in it, B1 points at one of them and
the calendar points at two. It also orders the fourteen days better in every
single window of the test year (rank correlation above 0.5 in 100% of windows,
against 42% for B1).

Two caveats carry straight into practice. The gain holds for **about the first
week**; for days 8 to 14 the planner is reading seasonality, so those days
should be treated as provisional and re-read when the window rolls forward.
And because the model runs about 14 k rentals a day high (section 5), the
**ranking is trustworthy while the level is not** — which is exactly why the
product shows an index against a typical day and a flag, rather than a count of
bikes.

**If weather does not beat the baselines.** That is a useful answer too: the
operator can plan from the calendar alone, which is cheaper and needs no
forecast feed.

**The calendar as a recommender.** A weather regression on its own is a
forecast, not a business-intelligence system; what makes this one is that its
output is a recommendation tied to a decision. The **user need** is the
planner's: every two weeks, choose which days receive maintenance crews and
which receive extra rebalancing crews, with limited crews and no way to see
the weather that far ahead. The **system decision** turns data into that
choice: it predicts each day's rentals from the weather forecast and the
calendar, expresses the prediction as an index against a typical day, ranks
the fourteen days, and recommends an action for each — `MAINTAIN`, `NORMAL`
or `REINFORCE` — together with an 80% interval that says how far to trust
it. The **user outcome** is crews on the right days: maintenance done when
few riders are affected, stations rebalanced when they would otherwise run
empty or full, fewer paid hours wasted on quiet days. This framing changes
how the system should be judged. MAE measures the forecast, but the planner
only acts on the ranking, so the measure that matches the recommendation is
whether the days we flag really were among the quietest and busiest of the
fortnight (the extreme-day hit rate and the rank correlation of section 3.3).
And because it recommends rather than decides, the planner keeps the final
say: the system narrows a choice of fourteen days to a few candidates, and
the person accountable for the crews makes the call.

### 6.1 Remaining risks and next steps

Five risks survive this work, and each has a next step attached.

| Risk | Next step |
| --- | --- |
| The model only beats B1 for about four days ahead; beyond that a real forecast is too uncertain (section 5). | A horizon-aware calendar: serve days 1–4 from the model and fall back to B1 from day 5. Not done here — it would mix two scales inside one 14-day ranking, so the flag thresholds and precision@K would have to be redefined first, and on our own numbers it gains only about 2.5% of MAE over a full fortnight against B1 alone (20,689 against 21,226). |
| Rentals are not demand: a rider who finds an empty station is never counted, so the quietest days may be partly unmet demand. | Join station-level occupancy, so a station that sits empty can be told apart from a station nobody wanted. |
| The flags compare a day to the whole past year, so 75.6% of test-year days fall outside the 85–115 band and the flag tracks the season (section 5). | Score each day against its own fortnight instead of the year. One line in `src/model.py`, but it changes the B→C contract, so it is not a last-day change. |
| The model reads about 13,953 rentals a day too high, 28% of its MAE, because ridership has fallen since 2023 and there is no trend feature (section 5). | Retrain on a recent window — the last 12 months alone give MAE 13,070 — and validate it on a test year that does not overlap the fit. |
| One city, no event data, and no district-level reporting of the gain. | Report the benefit district by district, so no neighbourhood is quietly skipped by the rebalancing schedule (section 4, H4). |

## 7. Ethics

- **Privacy.** We use only daily city-wide counts. No trip, rider, card or
  location trace is read or stored, so no person can be identified.
- **Fairness.** A city-wide plan can serve busy central districts at the
  expense of quieter ones, if crews follow the total. The flags say *when*,
  not *where*; deciding where remains the operator's, and it should check
  that rebalancing does not consistently skip the same areas. H3 and H4
  would be the first evidence on who the model serves less well.
- **Workers.** The calendar affects when crews work. It recommends; it does
  not schedule anyone, and staffing decisions stay with people.
- **Licences.** Seoul data under KOGL type 1, which permits reuse with
  attribution. Open-Meteo under CC BY 4.0 for non-commercial use: this
  project is coursework; a commercial deployment would need Open-Meteo's
  paid licence.

## 8. Governance

- **Human in the loop.** The tool ranks days; the planner decides and can
  override any flag. The dashboard says so on its first line.
- **Honest uncertainty.** Every prediction is shown with its 80% interval,
  and the dashboard lists its sources and limits.
- **No synthetic numbers in front of a decision.** Development used generated
  stand-in data. Whenever the dashboard reads any of it, it shows a red
  SYNTHETIC DATA banner. No figure in this report comes from it.
- **Reproducibility.** Code, the commands to run it and the data contracts are
  in the repository; anyone can re-download the sources and regenerate every
  number and figure in this report.
- **Ownership and refresh.** The model card (`reports/model_card.md`) names
  an owner for each part: data (role A), model (role B), product and
  thresholds (role C). The forecast is rerun daily from the latest weather
  forecast; the model is retrained monthly, when Seoul publishes a new month
  of rentals. The planner falls back to the B1 calendar if, after a
  retraining, the model's MAE is no better than B1's, its 80% interval covers
  fewer than 70% of days, or its share of right flags drops below B1's.
- **Use of AI.** Claude Code was used for repository scaffolding, code review
  and drafting. Every generated file was read and tested by its owner before
  it was merged, and every number here comes from code we ran.

## References

- Seoul Open Data Plaza. *Seoul public bike (Ddareungi) usage information*.
  Korea Open Government Licence type 1.
- Open-Meteo. *Historical Weather API* and *Weather Forecast API*. CC BY 4.0.
- Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python.
  *Journal of Machine Learning Research*, 12, 2825–2830.

- Open-Meteo. Previous-runs API (archived forecast runs), used to measure
  forecast-weather degradation by horizon. https://previous-runs-api.open-meteo.com
