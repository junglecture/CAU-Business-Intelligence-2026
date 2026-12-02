# ThreePT · NYC 311 Long-Delay Prediction

Business Intelligence — Fall 2026 · Chung-Ang University

## Project overview

We predict which NYC 311 requests are likely to take much longer than usual to be closed,
so the staff in charge can look at them first.

### Team

| Name | Role |
| --- | --- |
| 이성재 (Lead) | Schedule, data collection, presentation |
| 정민교 | Implementation: models and demo |
| 윤하울 | Analysis: evaluation and results |
| All | Report, weekly cross-review |

## Code and reproducibility

### Folder structure

```
src/
  config.py     settings: period, complaint types, columns
  collect.py    download NYC 311 data month by month
  clean.py      merge, clean, and write a summary
  build_dataset.py  label, features, and time split for modeling
notebooks/      analysis and modeling notebooks
docs/           data spec and data summary
data/raw/       monthly CSV files (not on GitHub)
data/processed/ cleaned data (not on GitHub)
```

### Setup

Run all commands from this folder (`projects/ThreePT`).

```bash
cd projects/ThreePT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional: get a free app token at NYC Open Data and set it for higher rate limits.

```bash
export NYC_APP_TOKEN=your_token
```

### Data collection

```bash
python src/collect.py --list-types   # 1. check exact complaint_type names, then edit src/config.py
python src/collect.py --sample 1000  # 2. small test download -> data/raw/sample.csv
python src/collect.py                # 3. full download, month by month (safe to stop and rerun)
python src/clean.py                  # 4. clean -> data/processed/requests.parquet + docs/data_summary.md
python src/build_dataset.py          # 5. label, features, split -> data/processed/dataset.parquet + docs/dataset_summary.md
```

## Deliverables

- Proposal
- Source code / notebooks
- Presentation
- Final report

## Data and licensing

Only include data and materials that may be shared in this repository. Do not commit credentials or sensitive personal information.

- Source: NYC 311 Service Requests from 2020 to Present (NYC Open Data, dataset id `erm2-nwe9`)
- Data files are not stored on GitHub. The model dataset (`dataset.parquet`) is shared on the team Notion page; the scripts above rebuild every file from the source.

## Schedule

| Week | Task |
| --- | --- |
| Week 1 | Data, baselines, evaluation setup |
| Week 2 | Our model and experiments |
| Week 3 | Finish the demo |
| Week 4 (Dec 8) | Final presentation and demo |

## Models and review dashboard

The implementation adds Logistic Regression, Decision Tree, Random Forest,
LightGBM and a LightGBM experiment without the three report-history features.
All preprocessing is fitted on 2023 training rows. Validation uses 2024 H1;
2024 H2 final test scoring is pending.

With the shared `dataset.parquet` in `data/processed/`, run:

```bash
python src/train_baseline.py
python src/train_lightgbm.py
python src/train_experiments.py
python src/prepare_handoff.py
python src/evaluate_budgets.py
python run_demo.py
```

For PyCharm, run `run_demo.py` with this project's virtual environment.
On macOS, LightGBM may require `brew install libomp`.

The dashboard has separate heating and street-condition review lists, monthly/weekly
filters, a map, Korean complaint labels, LightGBM prediction explanations and CSV export.
Staff can record review status, next action and a memo locally. Notes are stored in
`outputs/review_workspace.sqlite3`, not sent to NYC and not used for model training.
This is a retrospective new-request demonstration, not a current open-request queue.
Assignment, inspection appointments and coordination status require staff confirmation.

Model artifacts, predictions, evaluation data and notes stay in ignored `outputs/`.
Nothing in that directory should be committed. See `docs/model_comparison.md` and
`docs/evaluation_handoff.md` for evaluation scope and limitations.

### Validation snapshot

| Model | Overall AP | Heating AP | Street AP |
| --- | ---: | ---: | ---: |
| Logistic Regression | 0.1632 | 0.0860 | 0.2686 |
| Decision Tree | 0.1511 | 0.0759 | 0.2555 |
| Random Forest | 0.1990 | 0.0976 | 0.3200 |
| LightGBM | 0.2082 | 0.0926 | 0.3447 |
| LightGBM (without history features) | 0.1962 | 0.0797 | 0.3411 |

These are validation results, not final test results or measured improvements in
actual processing time. The evaluation scripts compare weekly top 10, top 50 and
top 10%; monthly viewing has not been evaluated as a separate monthly policy.
For the same weekly combined top-50 budget, Random Forest finds 706 delayed requests
and LightGBM 671 out of 1,300 selections. Per-type budgets are separate scenarios.

```bash
python -m unittest discover -s tests -v
```

Run the checks after generating predictions and evaluation outputs.
