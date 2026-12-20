# Review Intelligence

**Customer Review Sentiment Analysis for Business Decision Support**  
Business Intelligence · Fall 2026 · Chung-Ang University

## Team and responsibilities

| Member | Student ID | Responsibility |
|---|---|---|
| 최마티아 | 20246469 | Data collection, inspection, cleaning, and preprocessing |
| 바발리 하얄라 | 20231737 | Baseline, TF-IDF/Logistic Regression training, and model selection |
| 백학림 | 20221658 | Model evaluation, category analysis, and business insights |
| 싼야 | 20222987 | Streamlit dashboard development, integration, and testing |

Each member owns a primary technical component. The integrated project, documentation, and final delivery are shared team responsibilities.

## Project overview

Review Intelligence is a **business-to-business (B2B) decision-support prototype** for e-commerce retailers. It analyzes written customer feedback and helps product managers and customer-experience teams decide **which reviews, products, or categories warrant closer investigation**.

The system predicts whether a customer would recommend a product (`Recommended IND = 1`) or **not recommend** it (`Recommended IND = 0`). The latter is the *target/positive class for evaluation* because the business objective is to detect dissatisfied customers. This is technically review-based **recommendation classification**, used here as a measurable proxy for customer sentiment; recommendation and emotional sentiment are not identical.

The prototype combines a reproducible data-preparation pipeline, a majority-class baseline, a TF-IDF + Logistic Regression classifier, business-focused evaluation and analysis, and an interactive Streamlit dashboard. Its output is intended to **support human review**, not automatically determine the cause of a complaint or make product decisions.

**Research question:** Can written customer reviews predict negative recommendation behavior more effectively than a majority-class baseline, and can the resulting analysis support prioritization of product-management actions?

## Data source and preprocessing

**Dataset:** [Women's E-Commerce Clothing Reviews (Kaggle)](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews). The source contains customer review titles and text, ratings, recommendation indicators, clothing/product identifiers, category fields, age, and positive-feedback counts.

| Data-preparation stage | Review count |
|---|---:|
| Original dataset | 23,486 |
| Removed: missing/unusable review text | 845 |
| Removed: repeated review texts | 7 |
| **Cleaned dataset** | **22,634** |

The preprocessing scripts strip leading/trailing whitespace, fill missing division/department/class values with `Unknown`, remove an unnecessary index column, and preserve records with missing titles (treated as empty text at model-input time). The source data and reproducible preprocessing script are retained.

Data is stratified by recommendation label and split with `random_state=42`:

| Partition | Reviews | Usage |
|---|---:|---|
| Training | 18,107 | Fit classifier |
| Validation | 2,263 | Select settings and decision threshold |
| Test | 2,264 | Final held-out evaluation |

The cleaned data contains **18,534 recommended** reviews (81.89%) and **4,100 not-recommended** reviews (18.11%). The test set contains 410 not-recommended reviews.

## Methodology

1. **Baseline:** A majority-class classifier always predicts `recommended`, the most common training label. It provides a simple reference and shows why accuracy alone can be misleading.
2. **Features:** Combine `Title` and `Review Text`, using empty text for missing titles. Convert the resulting text into word-level **TF-IDF unigrams and bigrams**.
3. **Main classifier:** Train **Logistic Regression** using scikit-learn. The selected settings are documented in `models/model_settings.json`: `C=3`, `min_df=3`, `max_df=0.95`, sublinear term frequency, no stop-word removal, and no class weighting.
4. **Threshold:** Select the cutoff for `P(not recommended)` using the validation set. The selected threshold is **0.29**; a comparison with the standard **0.50** cutoff is provided.
5. **Evaluation:** Measure accuracy, negative-class precision/recall/F1, Macro-F1, confusion matrices, threshold tradeoffs, and error patterns on the held-out test set.
6. **Business analysis:** Compare actual recommendation labels and ratings across product categories; examine review counts, model-associated words, exploratory complaint themes, and product-level signals. Use predictions chiefly for new reviews without known recommendation labels.

## Key results

**Held-out test set:** 2,264 reviews. **Positive class for the metrics:** `not recommended` (`Recommended IND = 0`).

| Model | Accuracy | Precision | Recall | F1 | Macro-F1 |
|---|---:|---:|---:|---:|---:|
| Majority-class baseline | 81.89% | 0.00% | 0.00% | 0.000 | 0.450 |
| TF-IDF + Logistic Regression, threshold 0.50 | 91.30% | 85.38% | 62.68% | 0.723 | 0.836 |
| **TF-IDF + Logistic Regression, threshold 0.29** | **91.12%** | **71.64%** | **84.39%** | **0.775** | **0.860** |

At the selected threshold of 0.29, the model **correctly identifies 346 of 410 not-recommended test reviews**, misses 64, and incorrectly flags 137 recommended reviews. The threshold improves negative-class recall compared with 0.50, at the cost of more false alarms. The scores above are drawn from the team's recorded test predictions and were independently checked against those predictions; they are not claims of real-world business improvement.

### Business insights from the supplied analysis

- Overall not-recommended rate: approximately **18.1%** of the cleaned reviews.
- The **Trend** department has a **25.4%** not-recommended rate, but only **118 reviews**; results for small categories warrant caution.
- **Dresses** (19.5%) and **Tops** (18.9%) represent large review volumes and account for many negative recommendations in absolute numbers.
- Terms associated with not-recommended reviews include *disappointed*, *unflattering*, *cheap*, and *returning*. These are exploratory associations, **not proof of a product defect or its cause**.

The dashboard supports investigation of category and product signals. Managers should read representative reviews and consider sample sizes before acting.

## Repository structure

The current submission retains the four teammates' component folders. **Some inputs and results are intentionally present in more than one folder**; use the integrated `Dashboard setup BI` package to run the full system, rather than mixing files from separate copies.

```text
Review Intelligence/
├── README.md                         # This overview and entry point
├── BI_Sentiment_Project/             # Original data inspection/preprocessing and data splits
├── Model Training BI/                # Training code, saved model, settings, predictions, metrics
├── Model Evaluation BI/              # Analysis script/notebook, tables, evaluation figures
└── Dashboard setup BI/               # Integrated runnable package (see README inside)
    ├── app.py                        # Streamlit entry point
    ├── dashboard_core.py             # Data/model integration
    ├── charts.py, theme.py           # Visualizations and styling
    ├── data/                          # Source and prepared splits
    ├── src/                           # Inspection, preprocessing, training scripts
    ├── models/                        # team_model.joblib, model_settings.json
    ├── results/                       # Metrics and predictions
    ├── evaluation_analysis.py         # Business and model analysis
    ├── evaluation_output/             # Tables and figures
    ├── docs/                          # Model and test reports, demo video 
    ├── tests/                         # Automated tests
    ├── Report.md                      # Detailed project report
    └── requirements.txt               # Python dependencies
```

GitHub does not display empty folders. If a folder is absent from the online repository, verify that the associated files were committed.

## Installation and running the dashboard

**Prerequisites:** Python 3.13 is recommended to match the recorded model-training environment. The dashboard's `requirements.txt` specifies the package versions used with the saved model. Internet access is needed to install dependencies; no paid API service is required.

Start in the **`Review Intelligence/Dashboard setup BI`** directory (the quotes below account for spaces in folder names).

### macOS / Linux

```bash
cd "Dashboard setup BI"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

### Windows PowerShell

```powershell
cd "Dashboard setup BI"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address Streamlit displays (normally `http://localhost:8501`). The dashboard contains **Dashboard**, **Reviews Analysis**, **Model Performance**, **Business Insights**, **Try a Review**, and **About Project** pages. The default threshold is 0.50, with a control for the selected 0.29 threshold.

**Note:** These commands assume you are initially at the root `Review Intelligence` directory. If your terminal is already inside `Dashboard setup BI`, skip the `cd` command.

### Reproducing the analysis

With the environment installed and the terminal inside `Dashboard setup BI`, run these commands **in order**:

```bash
.venv/bin/python src/inspect_data.py
.venv/bin/python src/preprocess_data.py
.venv/bin/python src/train_team_model.py
.venv/bin/python evaluation_analysis.py
.venv/bin/python tests/test_dashboard.py
```

On Windows, replace `.venv/bin/python` with `.venv\Scripts\python.exe`. These scripts may **overwrite generated outputs** in `data/`, `models/`, `results/`, and `evaluation_output/`; preserve the submitted results if you want to compare them against a fresh run. For additional details consult [`Dashboard setup BI/README.md`](Dashboard%20setup%20BI/README.md), [`Dashboard setup BI/docs/MODEL_REPORT.md`](Dashboard%20setup%20BI/docs/MODEL_REPORT.md), and [`Dashboard setup BI/docs/TEST_REPORT.md`](Dashboard%20setup%20BI/docs/TEST_REPORT.md).

The dashboard package's own test report records 66/66 successful automated checks in its tested environment. An earlier independent audit verified the core prediction metrics and code syntax, but **did not fully reproduce all dashboard tests or a live browser session**. Before final delivery, perform a fresh installation, run the tests, and manually check the dashboard pages.

## Deliverables and documentation

- Source code for data preparation, model training, evaluation, and dashboard.
- Executed evaluation notebook, saved model, test predictions, figures, and tables.
- Detailed report: [`Dashboard setup BI/Report.md`](Dashboard%20setup%20BI/Report.md).
- Component documentation: individual READMEs in the training/evaluation/dashboard folders.
- Team presentation, project proposal, and demonstration video: **include or link the final versions in this team folder when submitted**. They were not present in the previously inspected ZIP and are not claimed as included here.
- Team responsibilities are documented above.

## Limitations, responsible use, and licensing

- The data comes from a specific women's clothing retail context; results may not generalize to other stores or markets.
- The class distribution is imbalanced, and the lower threshold increases false positives.
- Written recommendations are an imperfect proxy for sentiment; sarcastic, mixed, and ambiguous reviews can be misclassified.
- Category/product comparisons can be unstable when there are few reviews. Word associations do not establish root causes.
- **No standard review-date field** is present, so the dataset does not support authentic historical monthly review trends.
- The dashboard is a **decision-support prototype**, not a validated production service. Product or customer-service action requires human review.
- Do not commit credentials, API keys, personal information, or data that cannot be publicly redistributed. Confirm the Kaggle dataset's current distribution terms before publishing the raw CSV in this public repository. If redistribution is not permitted, provide source/download instructions instead.

**Dataset attribution:** [Women's E-Commerce Clothing Reviews — Kaggle](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews).
