# Model Development: Machine Learning Engineer (바발리 하얄라 / Khayala, 20231737)

Project: Customer Review Sentiment Analysis for Business Decision Support (Team Review Intelligence)
Positive class: **not recommended** (Recommended IND = 0), because the goal is to detect dissatisfied customers.

## 1. Input from the Data Engineer
Choi Matia's (최마티아) `train.csv`, `validation.csv` and `test.csv` are used exactly as provided and are read only: his split and cleaned rows are not changed. The script re-checks them on every run and writes `results/data_check.txt` (columns, 0/1 labels, 80/10/10 sizes, stratification, no shared review text).

| Check | Result |
|---|---|
| Required columns | `Title`, `Review Text`, `Recommended IND` (only 0 and 1), plus rating, feedback count, Division/Department/Class |
| Sizes | train 18,107 (80.0%), validation 2,263 (10.0%), test 2,264 (10.0%); total 22,634 |
| Stratification | not-recommended share 18.11% / 18.12% / 18.11% |
| Leakage | no row and no review text appears in more than one file |
| Cleaning (from the Data Engineer's `preprocess_data.py`) | 845 reviews without text removed; 7 duplicate review texts removed (keeping the first); missing categories filled with "Unknown"; titles left as is (missing titles become empty text for the model); split with `train_test_split`, `random_state=42`, stratified on `Recommended IND`. The Data Engineer's `preprocess_data.py` (in the Data Engineer's repository, not in this one) rebuilds these three files exactly; they are copied here unchanged so this repository runs on its own. |

## 2. Model architecture
- **Text preprocessing (Khayala's model-input step):** `Title + " " + Review Text`, with a missing title or text treated as empty. This builds the model input only; it does not change Matia's rows or split. The dashboard builds the same text, so model and dashboard agree. The TF-IDF step then lowercases and tokenizes it.
- **Majority-class baseline:** always predicts "recommended" (majority of train). Lower bound; shows why accuracy is misleading.
- **TF-IDF + Logistic Regression:** a scikit-learn `Pipeline` with two named steps:
  - `tfidf`: TF-IDF vectorizer (word 1-2-grams, min_df 3, max_df 0.95, sublinear TF, no stop-word removal so "not" and "too" are kept)
  - `clf`: Logistic Regression (C = 3, no class weights, max_iter 2000)
- Trained on `Recommended IND`; the probability of "not recommended" is the class-0 column of `predict_proba`. A review is flagged when that probability is at or above the decision threshold.

## 3. Training procedure
1. Fit the baseline on `train.csv`.
2. Compare 32 TF-IDF + Logistic Regression configurations (below), each fitted on `train.csv` and scored on `validation.csv`.
3. For each configuration, scan thresholds 0.05 to 0.95 (step 0.01) on validation and keep the one with the best F1 for "not recommended".
4. Select the configuration with the best validation F1. Fit the final model on `train.csv` only, so validation stays untouched.
5. Evaluate once on `test.csv` at the chosen threshold. The test set was not used for any choice.
6. Save the model, settings, predictions and results.

## 4. Configuration comparison (validation only)
Grid: n-grams (1,1) or (1,2); C in 0.3, 1, 3, 10; class weight none or balanced; stop words none or English. Full table: `results/validation_search.csv` (includes precision, recall, F1 and Macro-F1 at 0.5 and at each configuration's best threshold).

| Factor | Best validation F1 (not recommended) |
|---|---|
| n-grams (1,1) / (1,2) | 0.753 / 0.758 |
| C = 0.3 / 1 / 3 / 10 | 0.733 / 0.756 / 0.758 / 0.756 |
| Class weight none / balanced | 0.758 / 0.756 |
| Stop words none / English | 0.758 / 0.733 |

- Across all 32 configurations, validation F1 ranged from 0.702 to 0.758.
- Removing English stop words hurt (it deletes "not" and "too").
- Class weighting barely changed the best F1 but shifted the best threshold (median 0.56 with balanced weights vs 0.29 without), so the threshold matters more than the weighting.
- Selected: n-grams (1,2), C = 3, no class weights, no stop-word removal, threshold 0.29 (validation F1 0.758, Macro-F1 0.849).

## 5. Test results (threshold 0.29)
| Model | Accuracy | Precision | Recall | F1 | Macro-F1 |
|---|---|---|---|---|---|
| Majority-class baseline | 0.819 | 0.000 | 0.000 | 0.000 | 0.450 |
| TF-IDF + Logistic Regression | 0.911 | 0.716 | 0.844 | 0.775 | 0.860 |

Confusion matrix (not recommended = positive; TP / FP / FN / TN): baseline 0 / 0 / 410 / 1,854; Logistic Regression 346 / 137 / 64 / 1,717.

At the default threshold of 0.50 the same model gives Precision 0.854, Recall 0.627, F1 0.723, Macro-F1 0.836.

**Selected model:** TF-IDF + Logistic Regression. It is far better than the baseline on every metric and is the only model that finds unhappy customers (it catches 346 of 410 not-recommended reviews; the baseline catches none). A threshold of 0.29 was chosen to favor recall, so fewer complaints are missed at the cost of more false alarms (137 of 483 flags).

## 6. Limitations
- One women's clothing retailer, so results may not generalize.
- Imbalanced classes (about 18% not recommended).
- Text models struggle with sarcasm and mixed sentiment.
- Labels are self-reported and may not match the review text.
- The threshold was tuned on a validation set of 2,263 reviews (410 not recommended), so a small change in it is within noise.
- The data has no review dates.
- Other model types, such as fine-tuned transformers, were not tried.

## 7. Reproducibility and hand-off
- Run from the repo (script in `src/`, paths follow the same convention as Matia's scripts): `python src/train_team_model.py` (about 1 minute; it rewrites `models/` and `results/`; the shipped model was trained with Python 3.13.0, so a re-run under another Python updates the environment entry in `models/model_settings.json`). Results are deterministic: a re-run gives the same predictions (probabilities agree to about 1e-12), and Matia's CSVs are left untouched.
- Pinned environment (also saved in `models/model_settings.json` and `requirements.txt`): Python 3.13.0, scikit-learn 1.9.1, scipy 1.18.1, pandas 3.0.6, numpy 2.5.4, joblib 1.6.0. Load `team_model.joblib` with the same scikit-learn version.
- **BI Analyst (백학림):** `results/test_predictions.csv` (actual label, probability, prediction, category fields, `row_in_test_csv`), `results/model_comparison.csv`, `results/confusion_matrices.csv`.
- **Application Developer (Sanya):** `models/team_model.joblib` (Pipeline `tfidf` + `clf`, `predict_proba`, classes [0, 1]) and `models/model_settings.json`, which the dashboard loads.
