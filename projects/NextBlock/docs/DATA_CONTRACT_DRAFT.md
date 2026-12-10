# NextBlock — Data Contract

This document describes the implemented data interfaces between the Data Engineering, Modeling, Evaluation, and Dashboard components of **Should I Open Here?**

It defines the dataset schemas, join keys, temporal alignment, prediction outputs, evaluation metrics, and data usage rules used in the submitted project.

## 1. Objective

Provide a consistent data interface for:

- Historical analysis of Seoul café districts.
- Next-quarter year-over-year per-store sales decline prediction.
- Retrospective model evaluation.
- Interactive Business Intelligence dashboard visualization.

All components use commercial district identifiers, standardized quarterly references, and consistent prediction population definitions.

## 2. Canonical Keys and Data Grain

### Historical Data

- One record per commercial district, reference quarter, and industry.
- Primary key: `(area, quarter, industry)`.
- Fixed industry: `CS100010`.
- Historical period: `2021Q1`–`2025Q4`.
- Total records: 21,516.
- Unique observed district codes: 1,183.

### Prediction Results

Primary key:

```text
(population, area, prediction_quarter, model_name)
```

Each method produces one ranking record per eligible district within each prediction population and reference quarter.

### Evaluation Results

Primary key:

```text
(population, prediction_quarter, model_name, k)
```

Each record represents the evaluation of a specific method, population, reference quarter, and ranking depth.

### Common Identifier Rules

- `area` is a district identifier and must be preserved as a string.
- `area_name` is display text and must not be used as a join key.
- `quarter`, `prediction_quarter`, and `target_quarter` use the `YYYYQn` string format.
- `target_quarter` must be the calendar quarter immediately following `prediction_quarter`.
- District identifiers do not represent geographic coordinates or verified polygon boundaries.

## 3. Dataset Interfaces

| File | Purpose |
| --- | --- |
| `data/public/historical_cafe_dataset_v1_1.csv` | Historical analysis and feature construction |
| `data/public/prediction_candidate_flags_v1.csv` | Prediction-time candidate eligibility |
| `results/predictions_v1.csv` | Full-candidate prediction scores and rankings |
| `results/evaluation_metrics_v1.csv` | Retrospective model evaluation metrics |
| `results/evaluation_summary_v1.csv` | Aggregated evaluation results |
| `results/label_coverage_v1.csv` | Outcome availability and ranking coverage audit |
| `results/prediction_run_v1.json` | Prediction run metadata and reproducibility information |

Historical outcome labels are calculated separately for supervised training and retrospective evaluation.

Outcome-derived fields must not be used as prediction features or to determine eligibility for frozen prediction rankings.

## 4. Historical Data Schema

**File:** `data/public/historical_cafe_dataset_v1_1.csv`

| Column | Type | Meaning and Validation |
| --- | --- | --- |
| `area` | String | Commercial district identifier |
| `area_name` | String | District name recorded for the source quarter |
| `area_type` | String | Commercial district category |
| `quarter` | String | Reference quarter in `YYYYQn` format |
| `industry` | String | Fixed industry code `CS100010` |
| `sales` | Numeric | Nonnegative estimated district sales in KRW |
| `stores` | Integer | Positive store count |
| `per_store_sales` | Numeric | Estimated sales divided by store count, in KRW per store |

The historical dataset retains valid observations regardless of whether the district contains fewer than five stores.

The minimum-store threshold is applied downstream for prediction and evaluation eligibility rather than historical data retention.

See the [Data Dictionary](DATA_DICTIONARY_v1_1.md) for detailed source-field definitions and validation results.

## 5. Prediction Candidate Schema

**File:** `data/public/prediction_candidate_flags_v1.csv`

| Column | Type | Meaning |
| --- | --- | --- |
| `area` | String | Commercial district identifier |
| `prediction_quarter` | String | Historical reference quarter |
| `target_quarter` | String | Immediately following calendar quarter |
| `eligible_at_prediction_min5` | Binary integer | Prediction eligibility indicator: 1 = eligible, 0 = ineligible |

### Prediction-Time Eligibility

For reference quarter `t`, a district is eligible when:

- Historical observations exist at both `t` and `t-4`.
- Store counts are at least five in both quarters.
- Estimated sales are positive in both quarters.

Eligibility must not depend on observations from `t+1`, future outcome labels, or future label availability.

### Prediction Populations

| Population | Definition |
| --- | --- |
| `all` | All districts satisfying prediction-time eligibility |
| `currently_growing` | Eligible districts with `sales(t) > sales(t-4)` |

The `currently_growing` population is a subset of `all`.

## 6. Temporal Alignment and Data Leakage Prevention

### Prediction Features

Features for reference quarter `t` use only current and historical observations.

Typical feature windows include:

- Current quarter: `t`
- Previous quarter: `t-1`
- Same quarter of the previous year: `t-4`

### Outcome Label

The prediction target represents a next-quarter year-over-year decline in estimated sales per store.

```text
actual_down = 1 if per_store_sales(t+1) < per_store_sales(t-3)
actual_down = 0 otherwise, when both observations exist
```

If either required observation is unavailable, the outcome label is missing.

Missing labels must not be replaced with assumed positive or negative outcomes.

### Retrospective Data Eligibility

The original data quality audit identified 11,603 historical records with:

- The required historical and future comparison quarters.
- At least five stores at both `t` and `t-4`.

This count represents the historical audit population and must not be interpreted as the final split-specific training sample size.

### Temporal Training Rule

Training observations must satisfy:

```text
target_quarter < prediction_quarter
```

Here, `prediction_quarter` refers to the reference quarter of the forecast being generated.

Preprocessing operations that require fitting must use training data only.

Historical outcome fields must remain separate from prediction features.

### Forecast Boundary

The latest reference quarter is `2025Q4`, with target quarter `2026Q1`.

The included historical dataset does not contain `2026Q1` outcomes. This forecast is therefore excluded from measured model performance.

## 7. Prediction Result Schema

**File:** `results/predictions_v1.csv`

| Column | Meaning |
| --- | --- |
| `population` | `all` or `currently_growing` |
| `area` | Commercial district identifier |
| `prediction_quarter` | Reference quarter |
| `target_quarter` | Next calendar quarter |
| `model_name` | Prediction method identifier |
| `risk_score` | Method-specific relative decline risk score |
| `risk_rank` | Rank within the same population, reference quarter, and model |
| `candidate_count` | Total number of ranked candidates within the same group |

### Supported Model Identifiers

- `sales_growth_only`
- `per_store_yoy_trend`
- `LogisticRegression`
- `HistGradientBoosting`

### Ranking Rules

- Higher risk scores indicate higher predicted decline risk.
- `risk_rank = 1` represents the highest predicted decline risk.
- Score ties are resolved deterministically using ascending district identifiers.
- Each model ranks all eligible candidates within the selected population.
- `candidate_count` is consistent within each population, reference quarter, and model group.
- Risk scores are not directly comparable across methods.
- Risk scores must not be interpreted as calibrated probabilities.

Full-candidate rankings allow the dashboard to retrieve predictions for individual eligible districts rather than only displaying a predefined Top-K list.

## 8. Evaluation Result Schema

**File:** `results/evaluation_metrics_v1.csv`

| Column | Meaning |
| --- | --- |
| `population` | Evaluation population |
| `prediction_quarter` | Historical reference quarter |
| `target_quarter` | Outcome observation quarter |
| `model_name` | Evaluated prediction method |
| `k` | Ranking depth |
| `frozen_candidates` | Number of eligible candidates in the original prediction ranking |
| `labelable_areas` | Number of candidates with observable outcomes |
| `actual_down` | Number of labelable candidates experiencing a decline |
| `base_decline_rate` | Actual decline rate within the labelable population |
| `hits` | Number of actual declining districts among the top K labelable candidates |
| `precision_at_k` | Precision@K |
| `recall_at_k` | Recall@K |
| `lift_at_k` | Lift@K |

### Metric Definitions

```text
Base Decline Rate = actual_down / labelable_areas

Precision@K = hits / k

Recall@K = hits / actual_down

Lift@K = Precision@K / Base Decline Rate
```

Metrics with undefined denominators must not be interpreted as valid numerical performance values.

Evaluation is performed at:

```text
K = 10, 20, 50
```

### Common Evaluation Population

For retrospective evaluation, only candidates with observable outcomes are included.

All four methods are compared using the same labelable candidate population within each reference quarter and population.

The labelable candidates preserve their predicted risk-score ordering.

This evaluation-stage filtering must not alter the original frozen prediction rankings.

See the [Evaluation Plan](EVALUATION_PLAN.md) for the detailed evaluation protocol and the [Evaluation Report](EVALUATION_REPORT.md) for measured results.

## 9. Dashboard Integration Rules

The dashboard integrates historical observations, prediction rankings, and evaluation outputs using their corresponding identifier and quarter fields.

The following rules apply:

- Preserve district identifiers as strings.
- Use district names and categories for display and filtering.
- Keep reference quarters and target quarters distinct.
- Preserve model and population identifiers when selecting prediction rankings.
- Avoid duplicate records when combining multiple model or population outputs.
- Display missing predictions as unavailable rather than assuming zero risk.
- Distinguish relative risk rankings from measured historical performance.
- Clearly identify the unlabeled `2025Q4 → 2026Q1` forecast.

The dashboard supports preliminary district screening and comparison, not automated business-opening decisions.

## 10. Data Quality and Known Limitations

- Estimated sales represent aggregate district-level estimates rather than actual individual-store revenue or profit.
- Historical sales and store-count definitions may not be fully equivalent across source versions.
- A stable district identifier does not establish geographic boundary stability.
- Missing district-quarter records must not be interpreted as zero sales or zero business activity.
- Historical data-release timing and revision histories have not been independently established.
- Retrospective performance does not establish real-time deployment performance.
- Labelable-only evaluation conditions measured performance on future outcome observability.
- The complete independent candidate-flag generation procedure is not included in the current submission package.

## 11. Validation and Change Management

Run the following commands from the NextBlock project directory:

```bash
python tests/check_public_data.py
python tests/check_dashboard.py
```

Model-specific validation:

```bash
python -m unittest discover -s models -p "test_*.py"
```

Install the corresponding dependencies before running these checks.

Changes to dataset schemas, eligibility thresholds, model identifiers, ranking definitions, or evaluation rules should be documented and accompanied by corresponding updates to dependent components.

Dataset and output versions should be preserved to support reproducibility.

## 12. Related Documentation

| Document | Purpose |
| --- | --- |
| [Main README](../README.md) | Project overview and execution instructions |
| [Data Engineering](DATA_ENGINEERING_README.md) | Data preparation and reconstruction |
| [Data Dictionary](DATA_DICTIONARY_v1_1.md) | Historical dataset definitions |
| [Data Quality and Eligibility](DATA_QUALITY_AND_ELIGIBILITY.md) | Data audit and eligibility rules |
| [Predictive Modeling](../models/README.md) | Model implementation and prediction exports |
| [Evaluation Plan](EVALUATION_PLAN.md) | Evaluation methodology |
| [Evaluation Report](EVALUATION_REPORT.md) | Experimental results |
| [Data License and Attribution](DATA_LICENSE_AND_ATTRIBUTION.md) | Data sources and licensing conditions |

---

Developed by Team NextBlock as part of the Business Intelligence course at Chung-Ang University, Fall 2026.