# Model Evaluation and Business Analysis

Team Review Intelligence · Business Intelligence, Fall 2026 · Chung-Ang University

This folder evaluates the team's "not recommended" review classifier (TF-IDF + Logistic Regression from [`Model Training BI`](../Model%20Training%20BI/)) and turns the results into business insights about product categories, complaint themes and problem products.

## Contents

| Path | What it is |
|---|---|
| `notebooks/model_evaluation_and_business_analysis.ipynb` | Executed notebook with all figures and tables; open it to read the analysis without re-running. |
| `src/evaluation_analysis.py` | The same code as a plain Python script. |
| `results/figures/` | 10 figures (PNG) for the report and presentation. |
| `results/tables/` | CSV tables behind every number in this README. |

## Inputs (read only, nothing is modified)

- Data: `../BI_Sentiment_Project/data/train.csv`, `validation.csv`, `test.csv` (the Data Engineer's stratified 80/10/10 split).
- Model: `../Model Training BI/models/model_settings.json` and `../Model Training BI/results/test_predictions.csv` (the ML Engineer's outputs).

The notebook does not load `team_model.joblib`. It rebuilds the same TF-IDF + LR pipeline from `model_settings.json` on `train.csv` (as `train_team_model.py` does) and checks its test predictions row by row against `test_predictions.csv`; they match exactly.

## How to re-run

From the repository root:

```bash
pip install -r "projects/Review Intelligence/Model Training BI/requirements.txt" matplotlib jupyter

# script version
python "projects/Review Intelligence/Model Evaluation BI/src/evaluation_analysis.py"

# or notebook version: open it from the notebooks/ folder and Run All
cd "projects/Review Intelligence/Model Evaluation BI/notebooks"
jupyter notebook model_evaluation_and_business_analysis.ipynb
```

Paths are resolved relative to this folder, so no setup is needed as long as the three project folders stay side by side under `projects/Review Intelligence/`. Outputs are written to `results/figures/` and `results/tables/`.

---

# Results Section

Team Review Intelligence · Customer Review Sentiment Analysis for Business Decision Support

All numbers come from [`notebooks/model_evaluation_and_business_analysis.ipynb`](notebooks/model_evaluation_and_business_analysis.ipynb). Figures are in [`results/figures/`](results/figures/), tables in [`results/tables/`](results/tables/).

## 1. Evaluation setup

**Positive class = "not recommended" (Recommended IND = 0)**, because the goal is to detect dissatisfied customers.

| | Predicted not recommended | Predicted recommended |
|---|---|---|
| **Actually not recommended** | TP | FN |
| **Actually recommended** | FP | TN |

- Accuracy = (TP + TN) / (TP + TN + FP + FN)
- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1 = 2 × Precision × Recall / (Precision + Recall)
- Macro-F1 = (F1 of class 0 + F1 of class 1) / 2

**Why accuracy is not enough.** 81.9% of test reviews are "recommended". A model that always predicts "recommended" reaches 81.9% accuracy but catches none of the unhappy customers (recall = 0). F1 (for "not recommended") and Macro-F1 are therefore the main metrics; accuracy is reported only as a reference.

**Data.** The Data Engineer's stratified 80/10/10 split was used unchanged: 18,107 train, 2,263 validation, 2,264 test reviews (410 "not recommended" in test). Settings and the decision threshold were chosen on the validation set only; the test set was used once for the final numbers.

**Models.**

| Model | Purpose |
|---|---|
| Majority-class baseline | Lower bound; always predicts "recommended". Shows why accuracy is misleading. |
| TF-IDF + Logistic Regression | Main model. Input = Title + Review Text; word 1–2-grams, C = 3, no class weighting. Threshold on P(not recommended) = 0.29, chosen on validation to maximise F1. The default 0.5 threshold is shown for comparison. |

## 2. Results

### 2.1 Final model comparison (test set, n = 2,264)

| Model | TP | FP | FN | TN | Accuracy | Precision | Recall | **F1** | **Macro-F1** |
|---|---|---|---|---|---|---|---|---|---|
| Majority-class baseline | 0 | 0 | 410 | 1,854 | 0.819 | 0.000 | 0.000 | 0.000 | 0.450 |
| TF-IDF + LR (threshold 0.5) | 257 | 44 | 153 | 1,810 | 0.913 | 0.854 | 0.627 | 0.723 | 0.836 |
| **TF-IDF + LR (threshold 0.29)** | **346** | **137** | **64** | **1,717** | **0.911** | **0.716** | **0.844** | **0.775** | **0.860** |

Figures: `1_confusion_matrices.png`, `2_model_comparison.png`.

- The baseline's 81.9% accuracy looks acceptable but it finds 0 of 410 unhappy customers, which confirms that accuracy alone is misleading on this imbalanced data.
- TF-IDF + LR raises F1 from 0 to 0.775 and Macro-F1 from 0.450 to 0.860.
- Moving the threshold from 0.5 to 0.29 barely changes accuracy (0.913 → 0.911) but catches **89 more unhappy customers** (recall 0.627 → 0.844), at the cost of 93 more false alarms.

**Selected model: TF-IDF + Logistic Regression with threshold 0.29.** It has the best F1 and Macro-F1 and the highest recall, which matters most for the goal of not missing dissatisfied customers. It is also fast, cheap to run, and explainable: each word's coefficient can be read directly (section 4.1).

### 2.2 Threshold analysis

Figure: `3_threshold_analysis.png`; table: `threshold_table_test.csv`.

| Threshold | Caught (TP) | False alarms (FP) | Missed (FN) | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| 0.20 | 372 | 209 | 38 | 0.640 | 0.907 | 0.751 |
| 0.25 | 356 | 159 | 54 | 0.691 | 0.868 | 0.770 |
| **0.29** | **346** | **137** | **64** | **0.716** | **0.844** | **0.775** |
| 0.35 | 323 | 108 | 87 | 0.749 | 0.788 | 0.768 |
| 0.40 | 305 | 85 | 105 | 0.782 | 0.744 | 0.762 |
| 0.50 | 257 | 44 | 153 | 0.854 | 0.627 | 0.723 |

F1 is flat between about 0.25 and 0.40, so the threshold can be set by business need without losing much overall quality:

- **Customer-service alerting (miss as few complaints as possible):** use about 0.20–0.22. Recall is about 0.89–0.91; roughly 1 in 3 flagged reviews is a false alarm.
- **Balanced (recommended default):** 0.29.
- **Low-staff setting (only flag reviews we are confident about):** 0.40–0.50. Precision is 0.78–0.85, but 26–37% of unhappy customers are missed.

## 3. Customer satisfaction across product categories

All 22,634 cleaned reviews (train + validation + test). Overall not-recommended rate = **18.1%**. Tables: `category_division.csv`, `category_department.csv`, `category_class.csv`.

| Department | Reviews | Not-recommended rate | Avg rating |
|---|---|---|---|
| Trend | 118 | **25.4%** | 3.84 |
| Dresses | 6,144 | 19.5% | 4.14 |
| Tops | 10,046 | 18.9% | 4.16 |
| Jackets | 1,002 | 16.7% | 4.25 |
| Intimate | 1,650 | 15.4% | 4.27 |
| Bottoms | 3,661 | 15.1% | 4.28 |

Highest and lowest classes with at least 100 reviews: Trend 25.4%, Swim 20.6%, Sweaters 20.3%, Dresses 19.5%, Blouses 19.3% versus Jeans 12.1% and Layering 12.1%.
Division: General 18.6%, General Petite 17.8%, Intimates 15.2%.
Flagged as unreliable (< 50 reviews): Chemises (1), Casual bottoms (1), and "Unknown" (13 reviews with a missing category, filled during preprocessing).

Figures: `4_not_recommended_rate_by_category.png`, `5_rating_distribution_by_department.png`.

- **Trend** is the clear outlier: one review in four is not recommended, and it has the most 1–2★ ratings (17%). The sample is small (118), so this should be monitored rather than treated as final.
- **Dresses and Tops** are only slightly above average in rate, but together they hold 72% of all reviews. In absolute numbers they produce most complaints (1,196 + 1,902 = 3,098 of 4,100 not-recommended reviews).
- **Bottoms, especially Jeans**, are the most satisfied category.
- The differences between the large departments are fairly small (15–20%). Dissatisfaction is driven more by individual products than by whole categories (section 4.4).

**Does the model work equally well across categories?** (`6_actual_vs_predicted_by_category.png`, `actual_vs_predicted_*_test.csv`)
For the large departments (Dresses, Tops, Bottoms, Jackets) the model's predicted rate is within 1–5 percentage points of the actual rate, with recall of 0.82–0.87. The model **over-predicts** dissatisfaction in categories with few unhappy customers: Intimate (actual 10.8% vs predicted 15.6%), Lounge (7.9% vs 14.5%), Shorts (3.3% vs 13.3%), and Blouses (16.9% vs 24.5%). This happens because the decision threshold of 0.29 is tuned to catch as many complaints as possible. Category-level rates from the model should therefore be read as an upper estimate for low-complaint categories, and very small test groups (Trend n = 14, Intimates n = 14) are not reliable.

## 4. Business insights from the reviews

### 4.1 Words that push the model toward "not recommended"

Figure: `7_lr_top_terms.png`; table: `lr_top_negative_terms.csv`.

Strongest "not recommended" terms (largest LR coefficients): *disappointed, not, to love / wanted to* (as in "I wanted to love it"), *unflattering, not flattering, cheap, huge, poor, returning / returned / going back, bad, weird, odd, strange, shapeless, meh, horrible, awful*.
Strongest "recommended" terms: *love, perfect, great, comfortable, beautiful, soft, fits, comfy, unique*.

These fall into clear themes:

- **Fit and shape:** huge, unflattering, shapeless, not flattering
- **Quality and fabric:** cheap, poor
- **Unmet expectations:** wanted to love, disappointed, looked (different on me)
- **Returns:** returning, returned, going back

### 4.2 Word frequency in negative vs positive reviews

Figure: `8_word_frequency_comparison.png`; tables: `word_freq_*.csv`, `complaint_themes.csv`.

| Word | In not-recommended reviews | In recommended reviews |
|---|---|---|
| fabric | 25.4% | 17.2% |
| material | 16.1% | 10.3% |
| quality | 14.5% | 9.6% |
| huge | 7.9% | 1.4% |
| unflattering | 6.5% | 0.6% |
| cheap | 5.5% | 0.5% |
| disappointed | 10.8% | 1.2% |
| model (as in "on the model") | 9.4% | 4.8% |

Keyword themes (share of reviews mentioning the theme):

| Theme | Not-recommended | Recommended | Times more likely in negative |
|---|---|---|---|
| Unflattering shape | 15.7% | 3.0% | 5.2× |
| Return intent | 24.2% | 5.1% | 4.7× |
| Quality / construction | 22.1% | 12.7% | 1.7× |
| Looks different from photo | 26.2% | 16.5% | 1.6× |
| Fabric / material | 48.6% | 32.3% | 1.5× |
| Size / fit (general words) | 70.6% | 71.4% | 1.0× |

Size words appear in almost every review, happy or not, because customers routinely report what size they bought. The words that actually separate unhappy customers are about **shape (unflattering, huge, boxy)**, **fabric and quality**, and **the item not looking like the photo**.

### 4.3 High-feedback negative reviews

Table: `high_feedback_negative_reviews.csv`. These are not-recommended reviews that many other shoppers marked as helpful. They describe concrete, shared problems:

| Clothing ID | Class | Helpful votes | Problem described |
|---|---|---|---|
| 986 | Jackets | 108 | Fabric ripping on every item on the store rack; quality does not match price |
| 1091 | Dresses | 82 | Runs large; thin material |
| 1110 | Dresses | 77, 51, 51 | Arrives badly wrinkled; not as pictured; poor execution of embroidery |
| 1060 | Pants | 71 | Not lined |
| 854 | Knits | 65 | Sheer fabric |
| 1081 | Dresses | 57, 48 | Runs very small; cheap material |

Products that appear more than once here (1110, 1081, 986) are strong candidates for a product-quality review.

### 4.4 Problem products (Clothing IDs)

Figures: `9_problem_products.png` (by count), `10_problem_products_by_rate.png` (by rate); tables: `problem_products_by_count.csv`, `problem_products_by_rate_min30.csv`.

- **By count:** 1078 (Dresses, 180 not-recommended reviews), 862 (Knits, 142), 1094 (Dresses, 132), 868 (Knits, 105), 829 (Blouses, 88). These are mostly best-sellers with an average rate. They matter for customer-service workload, not because they are unusually bad. The exception is **868 (Knits)**: 25% not recommended across 414 reviews.
- **By rate (≥ 30 reviews):** 986 (Jackets, 39%, avg 3.4★), 844 (Blouses, 38%), 937 (Sweaters, 37%), 1088 (Dresses, 37%), 818 (Blouses, 37%), 1079 (Dresses, 36%), and **1087 (Dresses, 34% of 124 reviews)**. These are about twice the overall rate and are the clearest targets for design, sizing, or supplier review.

### 4.5 Error analysis

Table: `misclassified_reviews_test.csv` (all 201 test errors with tags); summary in `error_analysis_summary.csv`. The most confident mistakes were read by hand.

**Missed unhappy customers (FN = 64).**

- **Label does not match the text (about 17%).** Several reviews are clearly positive and rated 4–5★, e.g. *"Love this dress… it can be dressed up or down"* (5★), yet are labelled "not recommended". These are most likely customer input mistakes; no text model can get them right.
- **Mixed opinion with soft wording (most common).** The review praises the item and mentions one problem politely, e.g. *"I love this tank, it is so comfortable but it does have its flaws. It rolls up every time I walk"* (2★), or *"First, the good parts: these are adorable…"* before the problem. Positive words outweigh the single complaint.
- Half of the missed reviews have a 3★ rating, the most ambiguous rating.

**False alarms (FP = 137).**

- **"Recommended, but…" reviews.** 79 of 137 false alarms are rated 4–5★ and 50 are 3★. The customer describes a real problem (*"I will be returning it… sleeves are huge… not flattering"*, 4★) but still ticks "recommend", often because the problem is about their own body shape and not the product.
- These are not useless alerts. They still contain specific product feedback (fit, fabric, construction) that is valuable to the business.

**Model weaknesses:** mixed sentiment, polite or indirect complaints, problems tied to body type ("not flattering on *me*"), and noisy labels. Sarcasm was rare in this dataset. A bag-of-words model cannot follow "but" or "first the good parts" structure; a context-aware model (e.g. a fine-tuned transformer) could reduce these errors.

## 5. Limitations

- **Single retailer and product type.** The data covers one women's clothing e-commerce retailer, so results may not generalise to other product types or stores.
- **Class imbalance.** Only about 18% of reviews are "not recommended", which makes the minority class harder to learn. We addressed this with F1-based evaluation and threshold tuning, but precision for that class is still 0.72.
- **Missing data.** Reviews without text were removed during preprocessing, and missing titles were treated as empty text. 13 reviews have no category ("Unknown") and some classes have only 1 review, so category-level results for those groups are not reliable.
- **Sarcasm and mixed sentiment.** TF-IDF + LR ignores word order beyond two-word phrases, so mixed or indirect reviews are its main error source (section 4.5).
- **Self-reported labels.** Recommended IND is a customer's tick box. It can contradict the text (positive 5★ text labelled "not recommended", or "recommended" with a complaint), which limits the achievable accuracy.
- **No review dates.** Trends over time, seasonality, or the effect of product changes cannot be analysed.
- **Correlation, not causation.** Reviews show what customers complain about, not the root cause (e.g. a fabric word does not prove a supplier defect). Problem products need follow-up with returns data or product inspection.
- **Keyword themes are approximate.** The complaint themes in 4.2 use simple keyword lists and can include unrelated mentions (e.g. "short" as a length description).

## 6. Business recommendations

1. **Prioritise the categories and products with the highest not-recommended rates.** Investigate the Trend department (25.4%) and the Sweaters, Swim, and Blouses classes. At product level, start with IDs 986, 844, 937, 1088, 818, 1079, and 1087 (30–39% not recommended, about twice the 18% average), plus the high-volume knit 868 (25% of 414 reviews).
2. **Fix the main complaint themes.**
   - **Fit and shape** ("huge", "unflattering", "boxy", "runs small/large") is the biggest driver. Add body-measurement-based size guidance and "fits large/small" notes on the product page, and review patterns for items with repeated "huge" or "unflattering" complaints.
   - **Fabric and quality** ("cheap", "thin", "sheer", "poor", ripping seams) suggests supplier quality checks for the flagged IDs. State fabric weight and lining clearly in the description; one high-feedback complaint was simply "not lined".
   - **"Not as pictured"** complaints point to product photos that hide fit or transparency. Add photos on different body types and close-ups of the fabric.
3. **Use the model to flag new negative reviews for customer service automatically.** At threshold 0.29 the model catches 84% of unhappy customers, and about 7 in 10 flagged reviews are real complaints. If the team wants to miss fewer complaints, lower the threshold to about 0.20–0.22 (recall about 0.90) and accept more false alarms. Flagged reviews with a high Positive Feedback Count should go to product teams first, because they represent shared problems.
4. **Monitor not-recommended rates by category regularly** (e.g. monthly once dates are collected) to see whether fixes work and to spot new problem areas early. Report model-based rates for low-complaint categories (Intimate, Lounge, Shorts) with care, because the model over-estimates them.
5. **Improve the data.** Store review dates and return reasons, and prompt customers when their rating and their recommendation disagree. This would reduce label noise and allow time-based and causal analysis.
