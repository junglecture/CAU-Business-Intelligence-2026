# ThreePT: Project plan (from the Week 12 proposal)

This file is the single source of truth for what we decided in the proposal.
Update it when a decision changes, and note the date.

## One-line summary

Not the most complaints, but the most likely to be left behind:
we predict which NYC 311 requests will take much longer than usual to be closed,
so the staff in charge can look at them first.

## Problem

- NYC 311 gets over 3 million requests a year. Each request goes to a city department
  (for example housing, sanitation, transportation).
- The staff in charge cannot handle everything at once, so every week they decide what to look at first.
- Common ways: most complaints first, or oldest requests first.
  - Most complaints first misses areas with few complaints that stay open for a long time.
  - Oldest first finds those requests only after they are already late.
- Example used in the proposal (made-up numbers): Area A has 100 noise complaints, most closed in 1 day.
  Area B has 10 heating complaints, 5 still open after 1 month. Area B needs help more.

## BI decision

| | |
| --- | --- |
| Who | Staff in charge at city departments |
| Decision | Which requests and areas to check first each week, and where to send staff |
| Action | Rank by long-delay risk, not only by complaint count |

## Social computing angle

- The data comes from citizens reporting problems online, by phone, or with a mobile app.
- The same problem reported again and again is a social signal. We use it as a model input.

## Data

- Source: NYC 311 Service Requests from 2020 to Present (NYC Open Data, `erm2-nwe9`)
- Period: 2023-01-01 to 2024-12-31
- Complaint types collected: `HEAT/HOT WATER`, `Noise - Residential`, `Street Condition`
- Complaint types used for the model: `HEAT/HOT WATER`, `Street Condition` (noise left out, see status log 2026-11-24)
- No personal information about the reporter. Data files are not committed (see `.gitignore`).
- Fallback if data is too large: one department, six months.

## Method

1. **Define a long delay**: time to close in the top 10% of its complaint type
   (alternative: over the city's official time limit / SLA for that type).
2. **Predict** with information known when the request is created only
   (type, location, time, recent similar reports). No future information.
   - Simple model: logistic regression
   - Main model: LightGBM
3. **Group repeated reports**: same type, within 100 m, within 7 days = one case.
4. **Split by time**: train 2023 → validate 2024 H1 → test 2024 H2.

## Evaluation (the professor marked this as important)

- Baselines: (1) most complaints first, (2) oldest requests first
- Each week, each method picks its top 50 requests.
- Metric: Recall@50 per week = share of real long delays caught in the top 50.
- Success: at least +10 percentage points over the best baseline.
- These numbers are an initial plan and can be adjusted after we see the real data.

## Demo (Week 15, Dec 8)

- Streamlit map dashboard: pick a week and an area → top 50 risky requests on a map, with reasons.
- Option if time allows: hotspot clustering (areas where delays keep happening).

## Hypotheses and limits

- H1: high-count areas and high-risk areas are different.
- H2: our model beats both baselines.
- Limits: "closed" does not always mean fixed; some areas report more than others;
  the data cannot tell us why a delay happens.

## Team

| Name | Role |
| --- | --- |
| 이성재 (Lead) | Schedule and meetings, data collection, proposal presentation |
| 정민교 | Implementation: models and demo, final presentation |
| 윤하울 | Analysis: evaluation and results |
| All | Report, weekly cross-review |

## Schedule

| Week | Task |
| --- | --- |
| Week 1 | Data, baselines, evaluation setup |
| Week 2 | Our model and experiments |
| Week 3 | Finish the demo |
| Week 4 (Dec 8) | Final presentation and demo |
| Week 16 | Submit source code, demo video, report (PR: `[ThreePT] Project Deliverables`) |

## Status log

- 2026-11-24: Data collection started. Type counts for 2023–2024:
  HEAT/HOT WATER 494,259, Noise - Residential 677,749, Street Condition 135,251.
  Sample check: missing values are mostly in Street Condition
  (location_type 65.3%, latitude/longitude 28.5%, closed_date 1.2%).
- 2026-11-24: Data collection done. 1,307,259 rows in 24 monthly files.
  After `clean.py`: 1,307,128 rows (131 closed before created removed). Details in `docs/data_summary.md`.
  Noise - Residential: no open requests, median 0.8 h; monthly count rises from about 25k to 45k from 2024-09.
- 2026-11-24: Model dataset built with `src/build_dataset.py` → `data/processed/dataset.parquet`, 1,298,122 rows.
  Open requests (2+ years open at collection) labeled as long delay. Removed: 104 "Closed" without closed_date,
  8,902 closed in the same second. Rows without a location stay; nearby features are empty for them.
  Train-period top 10% limits: HEAT/HOT WATER 81.5 h, Noise - Residential 3.2 h, Street Condition 186.9 h.
  Long-delay rate in test (2024 H2): HEAT 15.2%, Noise 28.8%, Street 12.4% (train 10% each).
  Details in `docs/dataset_summary.md`.
- 2026-11-24: Decision: Noise - Residential left out of the model. Most noise requests close within an hour,
  none stay open, and its top 10% limit is only 3.2 h, which does not match "left behind" requests.
  It is also half of all rows and would dominate training and evaluation.
  Model dataset rebuilt with HEAT/HOT WATER and Street Condition: 620,458 rows.

## Open questions

- Long-delay label: decided on top 10% per type (2023), see status log 2026-11-24.

## Implementation update 2026-11-30

- Added four model families and a fixed LightGBM history-feature ablation.
- Added validation scores and weekly budget comparisons (10 / 50 / 10 percent).
- Dashboard separates department/type lists and supports monthly/weekly viewing.
- Added native LightGBM prediction contributions and local review notes.
- Existing proposal baselines, top-50 target and success threshold remain proposal
  assumptions for team review; the new historical-delay baseline is exploratory.
- Current demo ranks individual new requests, with no case deduplication. Grouping
  is a same-100m-cell chain with gaps at most seven days, not exact incident identity.
- Final model, review budget, evaluation unit and 2024 H2 test scoring are pending.
- No operational improvement or fairness claim is established by the validation scores.

## Final evaluation 2026-12-06

- 2026-11-29 (meeting 2): primary metric changed from weekly Recall@50 to weekly Recall@10%,
  because weekly volume changes a lot. Precision@K (10, 50, 100, 200) and Recall@N% (5, 10, 20) are reported.
  A third baseline was added: 2023 long-delay rate by type and ZIP.
- 2026-12-03: baseline and final evaluation notebooks and test scoring script added (윤하울).
- Final model: LightGBM, highest validation Recall@10% (30.7%). Evaluation unit: individual request.
- Test (2024 H2), scored once: LightGBM Recall@10% 18.0%; historical delay 13.9%, oldest 9.7%, count 8.1%.
- The proposal success target (+10 points weekly Recall@50 over the better of count and oldest) is not met: +4.4 points.
- Heating long-delay rate moved from 4.0% (2024 H1) to 15.2% (2024 H2); street stayed near 12%.
  This explains most of the drop from validation to test and is reported as a limitation.
- 2026-12-06 (meeting 3): final presentation by 정민교, since the proposal was presented by 이성재.
