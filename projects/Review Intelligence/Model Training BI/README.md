# Machine Learning Engineer: model training (Khayala)

Customer Review Sentiment Analysis for Business Decision Support (Team Review Intelligence).
Baseline and TF-IDF + Logistic Regression models that predict whether a review is "not recommended" (`Recommended IND = 0`, the positive class).

## Layout

| Path | Contents |
|---|---|
| `src/train_team_model.py` | checks the input files, trains the baseline and the model, chooses settings and the threshold on validation, evaluates once on test |
| `data/` | the Data Engineer's `train.csv`, `validation.csv`, `test.csv`, copied unchanged (18,107 / 2,263 / 2,264 reviews) |
| `models/` | `team_model.joblib` (scikit-learn pipeline with `tfidf` and `clf` steps) and `model_settings.json` (settings, threshold 0.29, environment) |
| `results/` | `model_comparison.csv`, `confusion_matrices.csv`, `validation_search.csv` (32 configurations), `test_predictions.csv` (for the BI Analyst), `data_check.txt` (input-file checks) |
| `docs/MODEL_REPORT.md` | architecture, training procedure, configuration comparison, results, limitations |
| `requirements.txt` | pinned environment the model was trained with |

## Run

The shipped model was trained with Python 3.13.0 and scikit-learn 1.9.1; load `team_model.joblib` with the same scikit-learn version.

Windows (PowerShell):
```
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\train_team_model.py
```
macOS / Linux:
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python src/train_team_model.py
```
The script takes about a minute and rewrites `models/` and `results/`. It reads the CSVs in `data/` and never changes them. A re-run gives the same metrics and predictions.

## Results (held-out test set, 2,264 reviews, threshold 0.29)

| Model | Accuracy | Precision | Recall | F1 | Macro-F1 |
|---|---|---|---|---|---|
| Majority-class baseline | 0.819 | 0.000 | 0.000 | 0.000 | 0.450 |
| TF-IDF + Logistic Regression | 0.911 | 0.716 | 0.844 | 0.775 | 0.860 |

Confusion matrix (TP / FP / FN / TN): baseline 0 / 0 / 410 / 1,854; Logistic Regression 346 / 137 / 64 / 1,717. At threshold 0.50 the model gives Precision 0.854, Recall 0.627, F1 0.723, Macro-F1 0.836.
