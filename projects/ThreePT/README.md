# ThreePT: NYC 311 Long-Delay Prediction

Business Intelligence, Fall 2026, Chung-Ang University

We predict, when a NYC 311 request arrives, whether it will take much longer than usual to be closed,
so staff can check those requests first instead of ranking by complaint count or age.

## Team

| Name | Role |
| --- | --- |
| 이성재 (Lead) | Data collection and model dataset, schedule, code review |
| 정민교 | Models, review dashboard, final presentation |
| 윤하울 | Baselines, evaluation, error analysis |

## Data

- NYC 311 Service Requests (NYC Open Data, `erm2-nwe9`), heating and street condition requests, 2023 to 2024
- 620,458 requests: train 2023, validation 2024 H1, test 2024 H2
- No personal information. Data files are not on GitHub; the scripts below rebuild them from the source.

## Approach

- **Inputs known at arrival only**: type, location, time, channel and report history
  (recent same-type reports nearby, same-type requests still open in the ZIP), computed as of each request's creation time
- **Label**: long delay = top 10% of 2023 resolution time within each type (heating 81.5 h, street 186.9 h)
- **Models**: Logistic Regression, Decision Tree, Random Forest, LightGBM (final, chosen on validation)
- **Evaluation**: each week, rank that week's new requests and check the top 10%,
  against three rules staff could use: most reports, oldest first, last year's delay rate

## Results (test, 2024 H2)

| Method | Recall@10% | Precision@10 |
| --- | ---: | ---: |
| Most reports | 8.1% | 13.0% |
| Oldest first | 9.7% | 9.6% |
| Last year's delay rate | 13.9% | 26.3% |
| LightGBM | **18.0%** | **88.1%** |

- Recall@10%: share of the week's real long delays found in the top 10%. Precision@10: share of the top 10 that are real long delays.
- Street condition: the model finds 27.2% of long delays (best baseline 11.5%). Heating: about equal to last year's delay rate.
- Validation Recall@10% was 30.7%. Full tables are in `notebooks/final_evaluation.ipynb`.

## Limitations

- The heating long-delay rate moved from 4.0% (2024 H1) to 15.2% (2024 H2). The model learned from 2023 only,
  which explains most of the drop from validation to test.
- The proposal target (weekly Recall@50 at least 10 points above the baselines) was not met: +4.4 points.
- A closed request is not always a fixed problem, and some areas report more than others.

## How to run

From `projects/ThreePT`:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# data: put the shared dataset.parquet in data/processed/, or rebuild it
python src/collect.py && python src/clean.py && python src/build_dataset.py

# models and evaluation
python src/train_baseline.py
python src/train_lightgbm.py
python src/train_experiments.py
python src/prepare_handoff.py
python src/evaluate_budgets.py
python src/generate_test_predictions.py

# review dashboard
python run_demo.py
```

Evaluation notebooks are in `notebooks/` (`pip install notebook`). On macOS, LightGBM may need `brew install libomp`.
Models and results are written to `outputs/`, which is not on GitHub.

## Folders

- `src/`: data, model and evaluation scripts
- `notebooks/`: baseline and final evaluation
- `docs/`: project plan, data spec, slides, final report
- `app.py`: review dashboard

## Deliverables

- Proposal slides: `docs/proposal_slides.pdf`
- Final slides (open in a browser, arrow keys to move): `docs/final_slides.html`,
  with the progress page: `docs/final_slides_with_progress.html`
- Final presentation slides in Korean (Dec 20): `docs/final_slides_ko.html`
- Final report: `docs/final_report.docx`, PDF: `docs/final_report.pdf`
- Demo video: to be added
