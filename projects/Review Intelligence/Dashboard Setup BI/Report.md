# Customer Review Sentiment Analysis for Business Decision Support

**Team:** Review Intelligence  
**Course deliverable:** Final project report  
**Project package:** `Dashboard setup BI`

## Abstract

This project combines customer review data preparation, sentiment classification, business analysis, and an interactive Streamlit dashboard. It uses the Women's E-Commerce Clothing Reviews dataset to identify reviews associated with a “not recommended” label and to help e-commerce teams prioritize product and category feedback for human investigation.

The final model is a TF-IDF and Logistic Regression pipeline. On the held-out test set of 2,264 reviews, it achieved an F1 score of 0.775 and Macro-F1 of 0.860 for the selected not-recommended class at a threshold of 0.29. At this threshold it detected 346 of 410 not-recommended reviews. The dashboard opens at threshold 0.50 for comparison and provides a control to select 0.29. Business findings include category and product-level complaint rates and exploratory review-text patterns. These findings are signals for follow-up; they do not establish causes.

The integrated project repository contains the dashboard, data and preparation scripts, saved model, evaluation outputs, tests, setup instructions, and this report. Dashboard results documented here refer to the implemented application and included analysis outputs.

## 1. Business problem and objective

Online retailers receive more customer reviews than staff can efficiently read one by one. Aggregate ratings can hide dissatisfied customers and do not show which products or categories may warrant investigation.

The project objective is to predict whether a review has a “not recommended” label and present predictions and customer-satisfaction patterns in an interactive dashboard. Intended users include e-commerce product managers and customer-experience teams. The dashboard supports prioritization of reviews and products for examination. It does not diagnose root causes or make business changes automatically; staff should review flagged text before acting.

## 2. Data and preparation

### 2.1 Source and fields

The source is the [Women's E-Commerce Clothing Reviews dataset on Kaggle](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews). The raw file contains 23,486 records and 11 columns, including review title and text, rating, recommendation label, product category, clothing ID, reviewer age, and positive feedback count.

### 2.2 Cleaning and split

The Data Engineer's preprocessing script removes records without usable review text and removes duplicate review texts, then fills missing Division, Department, and Class values with `Unknown`. Missing titles are retained and treated as empty text by the model input step.

| Preparation step | Records |
|---|---:|
| Source records | 23,486 |
| Removed for missing or empty review text | 845 |
| Duplicate review texts removed | 7 |
| Cleaned records | 22,634 |

The cleaned records were split with stratified sampling using `random_state = 42`:

| Split | Reviews | Share |
|---|---:|---:|
| Training | 18,107 | 80% |
| Validation | 2,263 | 10% |
| Test | 2,264 | 10% |
| **Total** | **22,634** | **100%** |

The not-recommended share is approximately 18.1% in each split. Model configuration and the decision threshold were selected using training and validation data. The test set was held out for final evaluation. The source dataset's Division value `Initmates` is retained as supplied; it is a source-data spelling and is not silently relabeled in this project.

The raw data and prepared splits are in `data/`. Preparation and inspection code are in `src/preprocess_data.py` and `src/inspect_data.py`.

## 3. Modeling approach

### 3.1 Target and baseline

The target is `Recommended IND`. Label 0 (“not recommended”) is treated as the positive class because the project aims to detect dissatisfied customers. The majority-class baseline always predicts “recommended.” It illustrates why accuracy alone is insufficient when the target class is less frequent.

### 3.2 TF-IDF and Logistic Regression

The model is a scikit-learn pipeline that combines `Title` and `Review Text` (with missing parts treated as empty text), converts the text to TF-IDF features, and fits Logistic Regression. The selected configuration uses word unigrams and bigrams, `min_df = 3`, `max_df = 0.95`, sublinear term frequency, no stop-word removal, `C = 3`, no class weighting, and `max_iter = 2000`.

The ML Engineer's validation search compared 32 configurations across n-gram choice, regularization, class weighting, and English stop-word removal. Validation F1 for the not-recommended class ranged from 0.702 to 0.758. The selected configuration achieved 0.758. English stop-word removal reduced the best validation F1 in this search; retaining terms such as “not” preserves potentially meaningful negation.

### 3.3 Decision threshold

The model estimates the probability that a review is not recommended. A review is flagged when the estimated probability is greater than or equal to the selected threshold. Threshold 0.29 maximized validation F1 for the not-recommended class. The dashboard's initial threshold is 0.50; its threshold control and team-selected button allow comparison with 0.29. Lower thresholds catch more not-recommended reviews and also produce more false alarms.

## 4. Test-set evaluation

All metrics below are from the held-out test set (`n = 2,264`), containing 410 not-recommended and 1,854 recommended reviews. For the confusion matrix, not recommended is the positive class.

| Model / threshold | TP | FP | FN | TN | Accuracy | Precision | Recall | F1 | Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Majority-class baseline | 0 | 0 | 410 | 1,854 | 0.819 | 0.000 | 0.000 | 0.000 | 0.450 |
| TF-IDF + Logistic Regression / 0.50 | 257 | 44 | 153 | 1,810 | 0.913 | 0.854 | 0.627 | 0.723 | 0.836 |
| **TF-IDF + Logistic Regression / 0.29** | **346** | **137** | **64** | **1,717** | **0.911** | **0.716** | **0.844** | **0.775** | **0.860** |

The baseline's accuracy is 0.819 because it predicts the majority class, but it detects none of the 410 not-recommended reviews. Compared with threshold 0.50, threshold 0.29 detects 89 more not-recommended reviews (346 versus 257) and produces 93 additional false alarms (137 versus 44). The selected threshold is appropriate when reducing missed complaints is prioritized, with the understanding that flagged reviews require human review.

The saved model and settings are in `models/`; validation search, model comparison, confusion matrices, test predictions, and data checks are in `results/`. Additional evaluation details are in `docs/MODEL_REPORT.md` and `docs/evaluation_results_section.md`.

## 5. Business analysis and findings

The analysis covers all 22,634 cleaned reviews. There are 4,100 not-recommended reviews (18.1%), and the average rating is 4.18. Rates should be interpreted alongside review counts, particularly for smaller groups.

### 5.1 Department and class patterns

| Department | Reviews | Not-recommended rate | Average rating |
|---|---:|---:|---:|
| Trend | 118 | 25.4% | 3.84 |
| Dresses | 6,144 | 19.5% | 4.14 |
| Tops | 10,046 | 18.9% | 4.16 |
| Jackets | 1,002 | 16.7% | 4.25 |
| Intimate | 1,650 | 15.4% | 4.27 |
| Bottoms | 3,661 | 15.1% | 4.28 |
| Unknown | 13 | 0.0% | 5.00 |
| **Total** | **22,634** | — | — |

Trend has the highest department rate in this table, with 118 reviews; it warrants monitoring rather than a conclusion based on rate alone. Dresses and Tops contain the largest review volumes. At the class level, the higher reported rates include Trend (25.4%), Swim (20.6%), and Sweaters (20.3%).

### 5.2 Review text and product signals

The included analysis uses word frequencies, Logistic Regression coefficients, keyword-based themes, helpful-review counts, and product-level complaint rates. It surfaces fit and shape, fabric and construction, and differences between product images and received items as areas for examination. The keyword table also includes a `Return intent` theme. “Disappointed” appears among model-associated words; it is not a separate coded theme in the included complaint-theme table. These text patterns are exploratory and do not prove why a customer was dissatisfied.

The product rate list uses the documented selection rule of at least 30 reviews and not-recommended rate of at least 33.9%, sorted by rate descending:

| Clothing ID | Department / class label in analysis | Reviews | Not recommended | Rate |
|---:|---|---:|---:|---:|
| 986 | Jackets | 31 | 12 | 38.7% |
| 844 | Tops / Blouses | 50 | 19 | 38.0% |
| 937 | Tops / Sweaters | 43 | 16 | 37.2% |
| 1088 | Dresses | 30 | 11 | 36.7% |
| 818 | Tops / Blouses | 52 | 19 | 36.5% |
| 1079 | Dresses | 59 | 21 | 35.6% |
| 870 | Tops / Knits | 51 | 18 | 35.3% |
| 838 | Tops / Blouses | 37 | 13 | 35.1% |
| 1087 | Dresses | 124 | 42 | 33.9% |

These are candidates for review, not confirmed product defects. Product 868 is a high-volume example: 105 of 414 reviews are not recommended (25.4%).

### 5.3 Recommendations

1. Review products with higher complaint rates alongside their review counts, return reasons, product details, and quality records.
2. Where reviews repeatedly describe fit or shape issues, compare garment measurements and size guidance with customer feedback.
3. Examine recurring fabric or construction complaints against supplier and quality-control records.
4. Check product descriptions and photography when customers report that an item differs from its image or stated expectations.
5. Use predictions to prioritize a human review queue. Adjust the threshold to available staff capacity and review flagged text before taking action.
6. Collect dates and structured return reasons in future data collection if time-based monitoring and more specific cause analysis are needed.

## 6. Implemented dashboard

The Streamlit application has six pages, as named in `app.py`:

1. **Dashboard** — project summary, review and recommendation indicators, charts, and review examples.
2. **Reviews Analysis** — Division, Department, and Class analysis with counts, rates, rating distributions, and actual-versus-predicted comparisons.
3. **Model Performance** — model metrics, confusion matrices, and threshold comparison.
4. **Business Insights** — model terms, word frequencies, themes, helpful negative reviews, product signals, and misclassified examples.
5. **Try a Review** — accepts review text and displays a prediction and probability.
6. **About Project** — project objective, dataset, method, and limitations.

The dashboard is published on Streamlit Community Cloud at <https://review-intelligence-business-intelligence.streamlit.app/> and can also be run locally (see `README.md`). The threshold control opens at 0.50 and includes access to the selected 0.29 threshold. The automated test record in `docs/TEST_REPORT.md` reports 66 of 66 checks passed on Python 3.12.16, covering the app pages, threshold behavior, model metrics, user inputs, and fallback behavior. The record also documents a separate browser walkthrough.

## 7. Team contributions

The names and roles below follow the final project role sheet. The folder locations identify each member’s original contribution. The reproducible `Dashboard setup BI/` package also contains copies of team files needed to run the integrated dashboard; those copies do not change who created the original work.

### Choi Matia (최마티아) — Data Engineer

Choi Matia examined and cleaned the customer review data, handled missing values and duplicates, performed exploratory analysis, and prepared the training, validation, and test splits. His original files are in `BI_Sentiment_Project/data/` and `BI_Sentiment_Project/src/`, including `inspect_data.py` and `preprocess_data.py`.

### Khayala (바발리 하얄라) — Machine Learning Engineer

Khayala developed the baseline and TF-IDF + Logistic Regression models, trained and compared configurations, selected the model settings and threshold using validation data, and documented the model and training procedure. Her original files are in `Model Training BI/`: `src/train_team_model.py`, the saved model and settings in `models/`, and the comparison, validation-search, confusion-matrix, and test-prediction files in `results/`.

### Baixuelin (백학림) — BI Analyst

Baixuelin evaluated model performance, created confusion matrices and visualizations, analyzed customer satisfaction across product categories, and documented business insights, limitations, and recommendations. Her original files are in `Model Evaluation BI/`, including `model_evaluation_and_business_analysis.ipynb`, `evaluation_analysis.py`, `evaluation_results_section.md`, and the generated figures and tables.

### Sanya (싼야) — Application Developer

Sanya developed the interactive Streamlit dashboard, integrated the trained model, visualized customer satisfaction and business insights, tested the system, and prepared execution instructions and final project materials. Her dashboard files are in `Dashboard setup BI/`, including `app.py`, `dashboard_core.py`, `charts.py`, `theme.py`, `requirements.txt`, the launchers `run_dashboard.bat` and `run_dashboard.sh`, and the setup checker `check_setup.py`; the folder also contains the dashboard tests and test record.

## 8. Reproducibility and sharing

The ZIP includes the raw dataset, prepared data splits, analysis and training scripts, saved model, results, dashboard source, tests, and dependency file. The virtual environment is not included. To run the dashboard, extract the whole ZIP into one folder and double-click `run_dashboard.bat` (Windows) or run `bash run_dashboard.sh` (macOS / Linux); each launcher selects Python 3.13 or 3.12, creates a local environment, installs `requirements.txt`, runs `check_setup.py`, and starts the app. Manual commands and troubleshooting are in `README.md`. The scripts can regenerate the data splits, model outputs, and business-analysis outputs.

The dashboard is deployed on Streamlit Community Cloud: <https://review-intelligence-business-intelligence.streamlit.app/>. It is hosted from a separate copy of this folder, because the spaces in the class repository folder names caused the installation to fail. `README.md` explains how to run it locally or deploy another copy.

The included automated test record reports 66/66 checks passed, and the same 66/66 after the setup and sharing update. The saved-model and retraining comparisons are documented in `docs/TEST_REPORT.md`. The launchers and a cloud deployment were not run as part of that update. Floating-point probabilities may differ slightly across environments; reported metrics are rounded to three decimals, and the test record compares predictions at its stated precision. This report does not claim bit-for-bit identity across every software environment.

## 9. Limitations and responsible interpretation

- The data represents one women's clothing retailer and may not generalize to other retailers or product types.
- The not-recommended class is the minority class. At threshold 0.29, precision is 0.716, so some flagged reviews are false positives.
- Recommendation labels are customer-provided and may not perfectly correspond to review text or ratings.
- TF-IDF and Logistic Regression rely on word patterns and may miss context, sarcasm, or mixed opinions.
- The dataset has no review dates; the dashboard cannot support review-time trend analysis.
- The dashboard is not hosted by default: others need to run it locally or use a deployment the team publishes.
- Small category and product counts make rates less stable. The listed product-rate candidates have at least 30 reviews, but their rates still need contextual review.
- Keyword themes are exploratory matches and can include irrelevant mentions.
- Review associations do not establish causal product, supplier, or listing problems. Staff should review evidence before action.

## References

- Kaggle dataset: [Women's E-Commerce Clothing Reviews](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews)
- Model development: `docs/MODEL_REPORT.md`
- Business-analysis results: `docs/evaluation_results_section.md`
- System checks: `docs/TEST_REPORT.md`
- Setup, run, and sharing instructions: `README.md`
